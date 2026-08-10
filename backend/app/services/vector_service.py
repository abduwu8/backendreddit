from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class VectorDBError(Exception):
    """Base error for vector database operations."""


class VectorDBUnavailableError(VectorDBError):
    """Raised when the vector database cannot be reached or times out."""


class VectorDBResponseError(VectorDBError):
    """Raised when the vector database returns an error response."""

    def __init__(self, message: str, *, status_code: int) -> None:
        super().__init__(message)
        self.status_code = status_code


@dataclass
class VectorRecord:
    id: str
    thread_id: str
    comment_id: str
    vector: list[float]
    metadata: dict[str, Any]


@dataclass
class VectorSearchResult:
    id: str
    score: float
    metadata: dict[str, Any]


class VectorService:
    """
    HTTP client for the Go vector database at VECTOR_DB_URL.

    All vector DB communication is isolated here; route handlers should not
    call the Go service directly.
    """

    def __init__(
        self,
        *,
        base_url: str | None = None,
        timeout: float | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        settings = get_settings()
        self.base_url = (base_url or settings.vector_db_url).rstrip("/")
        self.timeout = (
            timeout
            if timeout is not None
            else settings.vector_db_timeout_seconds
        )
        self._client = client

    async def insert_vector(self, record: VectorRecord) -> str:
        payload = self._record_to_payload(record)
        response = await self._request("POST", "/vectors", json=payload)
        body = self._parse_json(response)
        return str(body["id"])

    async def insert_vectors(self, records: list[VectorRecord]) -> int:
        if not records:
            return 0
        if len(records) == 1:
            await self.insert_vector(records[0])
            return 1

        payload = {
            "vectors": [self._record_to_payload(record) for record in records],
        }
        response = await self._request("POST", "/batch", json=payload)
        body = self._parse_json(response)
        return int(body["inserted"])

    async def batch_insert(self, records: list[VectorRecord]) -> int:
        return await self.insert_vectors(records)

    async def search_vectors(
        self,
        thread_id: str,
        query_vector: list[float],
        *,
        top_k: int = 5,
    ) -> list[VectorSearchResult]:
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        payload = {"vector": query_vector, "top_k": top_k, "filter": {"thread_id": thread_id}}
        try:
            response = await self._request("POST", "/search", json=payload)
        except VectorDBResponseError as exc:
            if exc.status_code != 400 or "filter" not in str(exc).lower():
                raise
            # Fallback for vector DB builds without native thread filtering.
            logger.warning("Vector DB does not support filter; using client-side thread isolation")
            search_top_k = min(max(top_k * 20, top_k), 1000)
            fallback_payload = {"vector": query_vector, "top_k": search_top_k}
            response = await self._request("POST", "/search", json=fallback_payload)
        body = self._parse_json(response)

        results: list[VectorSearchResult] = []
        for item in body.get("results", []):
            metadata = dict(item.get("metadata") or {})
            # Defense in depth: never return vectors from other threads.
            if metadata.get("thread_id") != thread_id:
                continue
            results.append(
                VectorSearchResult(
                    id=str(item["id"]),
                    score=float(item["score"]),
                    metadata=metadata,
                )
            )
            if len(results) >= top_k:
                break

        return results

    async def delete_vector(self, vector_id: str) -> None:
        await self._request("DELETE", f"/vectors/{vector_id}")

    async def delete_vectors(self, vector_ids: list[str]) -> int:
        deleted = 0
        for vector_id in vector_ids:
            try:
                await self.delete_vector(vector_id)
            except VectorDBResponseError as exc:
                if exc.status_code == 404:
                    logger.warning("Vector %s not found during delete", vector_id)
                    continue
                raise
            deleted += 1
        return deleted

    async def health_check(self) -> bool:
        try:
            response = await self._request("GET", "/health")
        except VectorDBUnavailableError:
            return False
        return response.status_code == 200

    def _record_to_payload(self, record: VectorRecord) -> dict[str, Any]:
        metadata = {
            "thread_id": record.thread_id,
            "comment_id": record.comment_id,
        }
        for key, value in record.metadata.items():
            metadata[key] = str(value)

        return {
            "id": record.id,
            "values": record.vector,
            "metadata": metadata,
        }

    async def _request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ) -> httpx.Response:
        url = f"{self.base_url}{path}"
        try:
            if self._client is not None:
                response = await self._client.request(method, url, **kwargs)
            else:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.request(method, url, **kwargs)
        except httpx.TimeoutException as exc:
            logger.error("Vector DB request timed out: %s %s", method, path)
            raise VectorDBUnavailableError(
                f"Vector database request timed out after {self.timeout}s"
            ) from exc
        except httpx.RequestError as exc:
            logger.error("Vector DB request failed: %s %s (%s)", method, path, exc)
            raise VectorDBUnavailableError(
                "Vector database is unavailable"
            ) from exc

        if response.status_code >= 400:
            message = self._extract_error_message(response)
            logger.error(
                "Vector DB error %s for %s %s: %s",
                response.status_code,
                method,
                path,
                message,
            )
            raise VectorDBResponseError(message, status_code=response.status_code)

        return response

    @staticmethod
    def _parse_json(response: httpx.Response) -> dict[str, Any]:
        if not response.content:
            return {}
        data = response.json()
        if not isinstance(data, dict):
            raise VectorDBResponseError(
                "Vector database returned an invalid JSON object",
                status_code=response.status_code,
            )
        return data

    @staticmethod
    def _extract_error_message(response: httpx.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            return response.text or f"HTTP {response.status_code}"

        if isinstance(body, dict) and body.get("error"):
            return str(body["error"])
        return response.text or f"HTTP {response.status_code}"
