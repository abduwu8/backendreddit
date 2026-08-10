from __future__ import annotations

import time
from typing import Any

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger

logger = get_logger(__name__)

GROQ_CHAT_COMPLETIONS_URL = "https://api.groq.com/openai/v1/chat/completions"


class LLMError(Exception):
    """Base error for LLM operations."""


class LLMUnavailableError(LLMError):
    """Raised when the LLM provider cannot be reached or times out."""


class LLMResponseError(LLMError):
    """Raised when the LLM provider returns an error response."""

    def __init__(self, message: str, *, status_code: int) -> None:
        super().__init__(message)
        self.status_code = status_code


class LLMService:
    """
    Groq API client for chat completions.

    API keys are loaded from server-side environment variables only.
    """

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model: str | None = None,
        timeout: float | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        settings = get_settings()
        self.api_key = api_key if api_key is not None else settings.llm_api_key
        self.model = model or settings.llm_model
        self.timeout = (
            timeout if timeout is not None else settings.llm_timeout_seconds
        )
        self._client = client

    async def generate_chat_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 1024,
    ) -> str:
        if not self.api_key:
            raise LLMUnavailableError("LLM_API_KEY is not configured")

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        start = time.perf_counter()
        response = await self._request("POST", GROQ_CHAT_COMPLETIONS_URL, json=payload)
        body = self._parse_json(response)
        elapsed_ms = (time.perf_counter() - start) * 1000

        try:
            content = body["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMResponseError(
                "Groq returned an unexpected response shape",
                status_code=response.status_code,
            ) from exc

        answer = str(content).strip()
        if not answer:
            raise LLMResponseError(
                "Groq returned an empty completion",
                status_code=response.status_code,
            )

        logger.info(
            "generate_chat_completion completed in %.1fms model=%s chars=%d",
            elapsed_ms,
            self.model,
            len(answer),
        )
        return answer

    async def answer_from_context(
        self,
        question: str,
        context_chunks: list[dict[str, str]],
        *,
        thread_title: str = "",
    ) -> str:
        if not context_chunks:
            return (
                "I couldn't find any indexed comments for this thread yet. "
                "Try analyzing the thread first, then ask your question again."
            )

        context_block = self._format_rag_context(context_chunks, thread_title)
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a retrieval-grounded assistant for a single Reddit thread. "
                    "Your knowledge for this task is LIMITED to the comment excerpts "
                    "provided in the user message — treat them as your only source of truth.\n\n"
                    "Grounding rules (strict):\n"
                    "1. Answer ONLY from the supplied excerpts. Do not use outside knowledge, "
                    "assumptions, or general Reddit culture.\n"
                    "2. If the excerpts do not contain enough information, say clearly: "
                    "\"The indexed comments don't contain enough information to answer that.\" "
                    "Do not guess or fill gaps.\n"
                    "3. Never invent comments, authors, scores, quotes, or consensus.\n"
                    "4. When stating a fact, attribute it (e.g. \"u/author mentioned…\").\n"
                    "5. Distinguish one person's opinion from patterns supported by multiple comments.\n"
                    "6. Do not claim community consensus unless several excerpts agree.\n"
                    "7. Prefer direct paraphrase of what commenters wrote over vague summaries.\n"
                    "8. Keep answers concise, factual, and useful."
                ),
            },
            {
                "role": "user",
                "content": (
                    f"Question:\n{question}\n\n"
                    f"{context_block}\n\n"
                    "Using ONLY the excerpts above, answer the question. "
                    "If the answer is not supported by these excerpts, say so explicitly."
                ),
            },
        ]
        return await self.generate_chat_completion(
            messages,
            temperature=0.1,
            max_tokens=768,
        )

    async def generate_thread_analysis(self, thread_context: str) -> str:
        messages = [
            {
                "role": "system",
                "content": (
                    "You analyze Reddit threads. Use ONLY the provided post and comments. "
                    "Return valid JSON with this exact shape:\n"
                    "{\n"
                    '  "summary": "concise overview",\n'
                    '  "keyPoints": ["point 1", "point 2"],\n'
                    '  "discussionSummary": "what people discuss",\n'
                    '  "consensus": "areas of broad agreement or none",\n'
                    '  "disagreements": ["topic A vs B"],\n'
                    '  "bestComments": [{"commentId": "id", "reason": "why useful"}]\n'
                    "}\n"
                    "Never invent comment IDs — bestComments must reference IDs from the input."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Analyze this Reddit thread:\n\n"
                    f"{thread_context}\n\n"
                    "Respond with JSON only."
                ),
            },
        ]
        return await self.generate_chat_completion(messages, max_tokens=2048)

    @staticmethod
    def _format_rag_context(
        context_chunks: list[dict[str, str]],
        thread_title: str,
    ) -> str:
        lines: list[str] = []
        if thread_title:
            lines.append(f"Reddit Thread:\n{thread_title}\n")
        lines.append("Relevant Discussion:\n")
        for chunk in context_chunks:
            comment_id = chunk.get("comment_id") or "unknown"
            author = chunk.get("author") or "unknown"
            score = chunk.get("score") or "?"
            text = chunk.get("text") or chunk.get("text_preview") or ""
            lines.append(
                f"[Comment ID: {comment_id}]\n"
                f"Author: u/{author}\n"
                f"Score: {score}\n"
                f"Comment:\n{text}"
            )
        return "\n\n".join(lines)

    @staticmethod
    def _format_context(context_chunks: list[dict[str, str]]) -> str:
        lines: list[str] = []
        for index, chunk in enumerate(context_chunks, start=1):
            author = chunk.get("author") or "unknown"
            score = chunk.get("score") or "?"
            comment_id = chunk.get("comment_id") or chunk.get("id") or "unknown"
            text = chunk.get("text") or chunk.get("text_preview") or ""
            lines.append(
                f"[{index}] u/{author} (score={score}, id={comment_id})\n{text}"
            )
        return "\n\n".join(lines)

    async def _request(
        self,
        method: str,
        url: str,
        **kwargs: Any,
    ) -> httpx.Response:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        try:
            if self._client is not None:
                response = await self._client.request(
                    method,
                    url,
                    headers=headers,
                    **kwargs,
                )
            else:
                async with httpx.AsyncClient(timeout=self.timeout) as client:
                    response = await client.request(
                        method,
                        url,
                        headers=headers,
                        **kwargs,
                    )
        except httpx.TimeoutException as exc:
            logger.error("Groq request timed out: %s", url)
            raise LLMUnavailableError(
                f"LLM request timed out after {self.timeout}s"
            ) from exc
        except httpx.RequestError as exc:
            logger.error("Groq request failed: %s (%s)", url, exc)
            raise LLMUnavailableError("LLM provider is unavailable") from exc

        if response.status_code >= 400:
            message = self._extract_error_message(response)
            logger.error("Groq error %s: %s", response.status_code, message)
            raise LLMResponseError(message, status_code=response.status_code)

        return response

    @staticmethod
    def _parse_json(response: httpx.Response) -> dict[str, Any]:
        data = response.json()
        if not isinstance(data, dict):
            raise LLMResponseError(
                "LLM provider returned an invalid JSON object",
                status_code=response.status_code,
            )
        return data

    @staticmethod
    def _extract_error_message(response: httpx.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            return response.text or f"HTTP {response.status_code}"

        if isinstance(body, dict):
            error = body.get("error")
            if isinstance(error, dict) and error.get("message"):
                return str(error["message"])
            if isinstance(error, str):
                return error
        return response.text or f"HTTP {response.status_code}"
