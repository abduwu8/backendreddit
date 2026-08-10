import httpx
import pytest

from app.services.llm_service import (
    LLMResponseError,
    LLMService,
    LLMUnavailableError,
)


def _build_service(handler) -> LLMService:
    transport = httpx.MockTransport(handler)
    client = httpx.AsyncClient(transport=transport)
    return LLMService(
        api_key="test-groq-key",
        model="llama-3.3-70b-versatile",
        client=client,
    )


@pytest.mark.asyncio
async def test_generate_chat_completion_success() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-groq-key"
        return httpx.Response(
            200,
            json={
                "choices": [
                    {"message": {"content": "Use the official docs first."}}
                ]
            },
        )

    service = _build_service(handler)
    answer = await service.generate_chat_completion(
        [{"role": "user", "content": "How do I start?"}]
    )

    assert answer == "Use the official docs first."


@pytest.mark.asyncio
async def test_answer_from_context_builds_prompt() -> None:
    captured: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        import json

        captured["payload"] = json.loads(request.content.decode())
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Start with FastAPI docs."}}]},
        )

    service = _build_service(handler)
    answer = await service.answer_from_context(
        "What should I read?",
        [
            {
                "comment_id": "c1",
                "author": "helper",
                "score": "10",
                "text_preview": "Read the official FastAPI docs.",
            }
        ],
    )

    assert answer == "Start with FastAPI docs."
    payload = captured["payload"]
    assert isinstance(payload, dict)
    messages = payload["messages"]
    assert messages[0]["role"] == "system"
    assert "What should I read?" in messages[1]["content"]
    assert "u/helper" in messages[1]["content"]


@pytest.mark.asyncio
async def test_answer_from_context_without_chunks() -> None:
    service = LLMService(api_key="test-groq-key")
    answer = await service.answer_from_context("Hello?", [])

    assert "indexed comments" in answer.lower()


@pytest.mark.asyncio
async def test_missing_api_key_raises() -> None:
    service = LLMService(api_key="")

    with pytest.raises(LLMUnavailableError, match="LLM_API_KEY"):
        await service.generate_chat_completion([{"role": "user", "content": "Hi"}])


@pytest.mark.asyncio
async def test_groq_error_response() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            401,
            json={"error": {"message": "Invalid API Key"}},
        )

    service = _build_service(handler)

    with pytest.raises(LLMResponseError, match="Invalid API Key") as exc:
        await service.generate_chat_completion([{"role": "user", "content": "Hi"}])

    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_unavailable_on_connection_error() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("connection refused", request=_request)

    service = _build_service(handler)

    with pytest.raises(LLMUnavailableError, match="unavailable"):
        await service.generate_chat_completion([{"role": "user", "content": "Hi"}])
