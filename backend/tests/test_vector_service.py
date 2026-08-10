import httpx
import pytest

from app.services.vector_service import (
    VectorDBResponseError,
    VectorDBUnavailableError,
    VectorRecord,
    VectorService,
)


def _make_record(
    record_id: str = "thread1:comment1:0",
    *,
    thread_id: str = "thread1",
    vector: list[float] | None = None,
) -> VectorRecord:
    return VectorRecord(
        id=record_id,
        thread_id=thread_id,
        comment_id="comment1",
        vector=vector or [0.1, 0.2, 0.3],
        metadata={"chunk_index": 0, "text_preview": "hello"},
    )


def _build_service(handler) -> VectorService:
    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(transport=transport, base_url="http://vector-db.test")
    return VectorService(base_url="http://vector-db.test", client=client)


@pytest.mark.asyncio
async def test_insert_vector_success() -> None:
    record = _make_record()

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        assert request.method == "POST"
        assert request.url.path == "/vectors"
        payload = json.loads(request.content.decode())
        assert payload["id"] == record.id
        assert payload["values"] == record.vector
        assert payload["metadata"]["thread_id"] == "thread1"
        assert payload["metadata"]["chunk_index"] == "0"
        return httpx.Response(
            201,
            json={
                "id": record.id,
                "values": record.vector,
                "metadata": payload["metadata"],
            },
        )

    service = _build_service(handler)
    inserted_id = await service.insert_vector(record)
    assert inserted_id == record.id


@pytest.mark.asyncio
async def test_batch_insert_success() -> None:
    records = [_make_record("a"), _make_record("b", thread_id="thread2")]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path == "/batch"
        return httpx.Response(201, json={"inserted": 2})

    service = _build_service(handler)
    inserted = await service.insert_vectors(records)
    assert inserted == 2


@pytest.mark.asyncio
async def test_search_vectors_filters_by_thread() -> None:
    query = [1.0, 0.0, 0.0]

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        assert request.method == "POST"
        assert request.url.path == "/search"
        payload = json.loads(request.content.decode())
        assert payload["filter"] == {"thread_id": "thread1"}
        return httpx.Response(
            200,
            json={
                "results": [
                    {
                        "id": "other-thread:1:0",
                        "score": 0.99,
                        "metadata": {"thread_id": "other-thread"},
                    },
                    {
                        "id": "thread1:1:0",
                        "score": 0.95,
                        "metadata": {"thread_id": "thread1"},
                    },
                    {
                        "id": "thread1:2:0",
                        "score": 0.90,
                        "metadata": {"thread_id": "thread1"},
                    },
                ]
            },
        )

    service = _build_service(handler)
    results = await service.search_vectors("thread1", query, top_k=2)

    assert len(results) == 2
    assert results[0].id == "thread1:1:0"
    assert results[1].id == "thread1:2:0"


@pytest.mark.asyncio
async def test_delete_vector_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "DELETE"
        assert request.url.path == "/vectors/to-delete"
        return httpx.Response(204)

    service = _build_service(handler)
    await service.delete_vector("to-delete")


@pytest.mark.asyncio
async def test_delete_vectors_batch() -> None:
    deleted_ids: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "DELETE"
        deleted_ids.append(request.url.path.rsplit("/", 1)[-1])
        return httpx.Response(204)

    service = _build_service(handler)
    count = await service.delete_vectors(["a", "b"])
    assert count == 2
    assert deleted_ids == ["a", "b"]


@pytest.mark.asyncio
async def test_unavailable_error_on_connection_failure() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=_request)

    service = _build_service(handler)

    with pytest.raises(VectorDBUnavailableError, match="unavailable"):
        await service.insert_vector(_make_record())


@pytest.mark.asyncio
async def test_timeout_error() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=_request)

    service = _build_service(handler)

    with pytest.raises(VectorDBUnavailableError, match="timed out"):
        await service.search_vectors("thread1", [0.1, 0.2, 0.3])


@pytest.mark.asyncio
async def test_response_error_from_vector_db() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(400, json={"error": "dimension mismatch"})

    service = _build_service(handler)

    with pytest.raises(VectorDBResponseError, match="dimension mismatch") as exc:
        await service.insert_vector(_make_record())

    assert exc.value.status_code == 400


@pytest.mark.asyncio
async def test_health_check() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/health"
        return httpx.Response(200, json={"status": "ok"})

    service = _build_service(handler)
    assert await service.health_check() is True
