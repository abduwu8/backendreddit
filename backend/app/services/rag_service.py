from app.core.logging import get_logger
from app.schemas.chat import ChatResponse, ChatSourceSchema
from app.services.llm_service import LLMError, LLMService
from app.services.retrieval_service import DEFAULT_TOP_K, RetrievalService

logger = get_logger(__name__)


class RAGService:
    """
    Retrieval-Augmented Generation orchestration.

    question -> embedding -> retrieval -> context builder -> LLM -> answer + sources
    """

    def __init__(
        self,
        retrieval_service: RetrievalService | None = None,
        llm_service: LLMService | None = None,
    ) -> None:
        self.retrieval_service = retrieval_service or RetrievalService()
        self.llm_service = llm_service or LLMService()

    async def answer_question(
        self,
        thread_id: str,
        question: str,
        *,
        top_k: int = DEFAULT_TOP_K,
        thread_title: str = "",
    ) -> ChatResponse:
        logger.info("answer_question thread_id=%s top_k=%d", thread_id, top_k)

        retrieved = await self.retrieval_service.retrieve_relevant_comments(
            thread_id=thread_id,
            query=question,
            top_k=top_k,
        )

        context_chunks = [
            {
                "comment_id": item.comment_id,
                "author": item.author,
                "score": str(item.score),
                "parent_id": item.parent_id,
                "text": item.text,
            }
            for item in retrieved
        ]

        answer = await self.llm_service.answer_from_context(
            question,
            context_chunks,
            thread_title=thread_title,
        )
        sources = self._sources_from_retrieval(retrieved)

        return ChatResponse(
            threadId=thread_id,
            question=question,
            answer=answer,
            sources=sources,
        )

    @staticmethod
    def _sources_from_retrieval(
        retrieved: list,
    ) -> list[ChatSourceSchema]:
        seen: set[str] = set()
        sources: list[ChatSourceSchema] = []
        for item in retrieved:
            if item.comment_id in seen:
                continue
            seen.add(item.comment_id)
            sources.append(
                ChatSourceSchema(
                    commentId=item.comment_id,
                    author=item.author,
                    score=item.score,
                    text=item.text,
                    similarity=item.similarity,
                )
            )
        return sources
