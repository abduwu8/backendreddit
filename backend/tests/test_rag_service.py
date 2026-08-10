import pytest

from app.services.rag_service import RAGService
from app.services.retrieval_service import RetrievedComment, RetrievalService
from app.services.vector_service import VectorSearchResult


@pytest.mark.asyncio
async def test_rag_service_answer_question(
    mock_embedding_service,
    mock_vector_service,
    mock_llm_service,
) -> None:
    mock_vector_service.search_vectors.return_value = [
        VectorSearchResult(
            id="t1:c1:0",
            score=0.91,
            metadata={
                "thread_id": "t1",
                "comment_id": "c1",
                "author": "helper",
                "score": "12",
                "parent_id": "t1",
                "text": "Use the official docs.",
            },
        )
    ]
    mock_llm_service.answer_from_context.return_value = "Start with the official docs."

    service = RAGService(
        retrieval_service=RetrievalService(
            embedding_service=mock_embedding_service,
            vector_service=mock_vector_service,
        ),
        llm_service=mock_llm_service,
    )

    response = await service.answer_question("t1", "How do I begin?")

    assert response.answer == "Start with the official docs."
    assert response.sources[0].author == "helper"
    assert response.sources[0].similarity == 0.91
    mock_llm_service.answer_from_context.assert_awaited_once()


@pytest.mark.asyncio
async def test_retrieval_thread_isolation(
    mock_embedding_service,
    mock_vector_service,
) -> None:
    mock_vector_service.search_vectors.return_value = [
        VectorSearchResult(
            id="t1:c1:0",
            score=0.95,
            metadata={"thread_id": "t1", "comment_id": "c1", "text": "A"},
        ),
        VectorSearchResult(
            id="t2:c9:0",
            score=0.99,
            metadata={"thread_id": "t2", "comment_id": "c9", "text": "B"},
        ),
    ]

    service = RetrievalService(
        embedding_service=mock_embedding_service,
        vector_service=mock_vector_service,
    )

    await service.retrieve_relevant_comments("t1", "query", top_k=8)

    call_kwargs = mock_vector_service.search_vectors.await_args.kwargs
    assert call_kwargs["thread_id"] == "t1"


@pytest.mark.asyncio
async def test_retrieval_maps_results(
    mock_embedding_service,
    mock_vector_service,
) -> None:
    mock_vector_service.search_vectors.return_value = [
        VectorSearchResult(
            id="t1:c1:0",
            score=0.88,
            metadata={
                "thread_id": "t1",
                "comment_id": "c1",
                "author": "dev",
                "score": "5",
                "text": "hello world",
            },
        )
    ]

    service = RetrievalService(
        embedding_service=mock_embedding_service,
        vector_service=mock_vector_service,
    )
    results = await service.retrieve_relevant_comments("t1", "hello")

    assert len(results) == 1
    assert isinstance(results[0], RetrievedComment)
    assert results[0].comment_id == "c1"
    assert results[0].similarity == 0.88
