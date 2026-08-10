from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas.thread import AnalyzeThreadResponse, BestCommentHighlightSchema
from app.services.vector_service import VectorSearchResult


@pytest.fixture
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def sample_thread_payload() -> dict:
    return {
        "id": "t3_abc123",
        "subreddit": "python",
        "title": "How do I learn FastAPI?",
        "author": "dev_user",
        "body": "Looking for resources.",
        "url": "https://www.reddit.com/r/python/comments/abc123/example/",
        "score": 42,
        "commentCount": 2,
        "comments": [
            {
                "id": "c1",
                "author": "helper",
                "body": "Start with the official docs.",
                "score": 10,
                "parentId": None,
                "depth": 0,
            },
            {
                "id": "c2",
                "author": "troll",
                "body": "[deleted]",
                "score": 0,
                "parentId": None,
                "depth": 0,
            },
        ],
    }


@pytest.fixture
def mock_analysis() -> AnalyzeThreadResponse:
    from app.schemas.thread import RedditCommentSchema

    comment = RedditCommentSchema(
        id="c1",
        author="helper",
        body="Start with the official docs.",
        score=10,
    )
    return AnalyzeThreadResponse(
        threadId="t3_abc123",
        summary="Mock summary of the thread.",
        keyPoints=["Point 1", "Point 2"],
        discussionSummary="People discuss learning resources.",
        consensus="Docs are recommended.",
        disagreements=["Some prefer video courses"],
        bestComments=[
            BestCommentHighlightSchema(
                comment=comment,
                reason="Clear actionable advice",
            )
        ],
    )


@pytest.fixture(autouse=True)
def mock_llm_service(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    mock = AsyncMock()
    mock.answer_from_context.return_value = "Mock LLM answer based on retrieved comments."
    mock.generate_chat_completion.return_value = (
        '{"summary":"Mock","keyPoints":["p1"],"discussionSummary":"d",'
        '"consensus":"c","disagreements":[],"bestComments":[]}'
    )
    mock.generate_thread_analysis.return_value = (
        '{"summary":"Mock","keyPoints":["p1"],"discussionSummary":"d",'
        '"consensus":"c","disagreements":[],"bestComments":[]}'
    )

    monkeypatch.setattr("app.api.chat.rag_service.llm_service", mock)
    monkeypatch.setattr("app.api.threads.summary_service.llm_service", mock)
    monkeypatch.setattr("app.services.summary_service.SummaryService.llm_service", mock, raising=False)
    return mock


@pytest.fixture(autouse=True)
def mock_summary_generate(monkeypatch: pytest.MonkeyPatch, mock_analysis: AnalyzeThreadResponse) -> AsyncMock:
    mock = AsyncMock(return_value=mock_analysis)
    monkeypatch.setattr("app.api.threads.summary_service.generate_summary", mock)
    return mock


@pytest.fixture(autouse=True)
def mock_embedding_service(monkeypatch: pytest.MonkeyPatch) -> MagicMock:
    mock = MagicMock()
    mock.generate_embeddings.return_value = [[0.1, 0.2, 0.3]]
    mock.generate_embedding.return_value = [0.1, 0.2, 0.3]
    mock.dimension = 3
    mock.model_name = "test-model"

    monkeypatch.setattr("app.api.threads.embedding_service", mock)
    monkeypatch.setattr("app.api.chat.rag_service.retrieval_service.embedding_service", mock)
    return mock


@pytest.fixture(autouse=True)
def mock_vector_service(monkeypatch: pytest.MonkeyPatch) -> AsyncMock:
    mock = AsyncMock()
    mock.insert_vectors.return_value = 1
    mock.search_vectors.return_value = [
        VectorSearchResult(
            id="thread1:c1:0",
            score=0.9,
            metadata={
                "thread_id": "thread1",
                "comment_id": "c1",
                "author": "helper",
                "score": "10",
                "text": "Use the official docs.",
                "text_preview": "Use the official docs.",
            },
        )
    ]
    mock.delete_vectors.return_value = 1

    monkeypatch.setattr("app.api.threads.vector_service", mock)
    monkeypatch.setattr(
        "app.api.chat.rag_service.retrieval_service.vector_service",
        mock,
    )
    return mock
