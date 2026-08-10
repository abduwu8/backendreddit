from dataclasses import dataclass

from app.core.logging import get_logger
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorSearchResult, VectorService

logger = get_logger(__name__)

DEFAULT_TOP_K = 8


@dataclass
class RetrievedComment:
    comment_id: str
    author: str
    text: str
    score: int
    parent_id: str
    similarity: float
    chunk_index: int = 0


class RetrievalService:
    """
    Semantic retrieval over indexed Reddit comment chunks.

    query -> embedding -> vector search -> thread-filtered top-K results
    """

    def __init__(
        self,
        embedding_service: EmbeddingService | None = None,
        vector_service: VectorService | None = None,
    ) -> None:
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_service = vector_service or VectorService()

    async def retrieve_relevant_comments(
        self,
        thread_id: str,
        query: str,
        *,
        top_k: int = DEFAULT_TOP_K,
    ) -> list[RetrievedComment]:
        if top_k <= 0:
            raise ValueError("top_k must be greater than zero")

        logger.info(
            "retrieve_relevant_comments thread_id=%s top_k=%d",
            thread_id,
            top_k,
        )

        query_vector = self.embedding_service.generate_embedding(query)
        search_results = await self.vector_service.search_vectors(
            thread_id=thread_id,
            query_vector=query_vector,
            top_k=top_k,
        )

        return [self._result_to_comment(result) for result in search_results]

    @staticmethod
    def _result_to_comment(result: VectorSearchResult) -> RetrievedComment:
        metadata = result.metadata
        text = str(
            metadata.get("text")
            or metadata.get("text_preview")
            or ""
        )
        return RetrievedComment(
            comment_id=str(metadata.get("comment_id") or result.id),
            author=str(metadata.get("author") or "unknown"),
            text=text,
            score=int(metadata.get("score") or 0),
            parent_id=str(metadata.get("parent_id") or ""),
            similarity=round(result.score, 4),
            chunk_index=int(metadata.get("chunk_index") or 0),
        )
