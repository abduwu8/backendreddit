from fastapi import APIRouter, HTTPException

from app.core.logging import get_logger
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.embedding_service import EmbeddingError
from app.services.llm_service import LLMError, LLMUnavailableError, LLMResponseError
from app.services.rag_service import RAGService
from app.services.vector_service import VectorDBError, VectorDBUnavailableError

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1", tags=["chat"])

rag_service = RAGService()


@router.post("/chat", response_model=ChatResponse)
async def chat(payload: ChatRequest) -> ChatResponse:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question cannot be empty")

    logger.info("Chat requested for thread_id=%s", payload.thread_id)

    try:
        return await rag_service.answer_question(
            thread_id=payload.thread_id,
            question=question,
            top_k=payload.top_k,
        )
    except VectorDBUnavailableError as exc:
        logger.exception("Vector DB unavailable during chat")
        raise HTTPException(
            status_code=503,
            detail="Search service is temporarily unavailable",
        ) from exc
    except VectorDBError as exc:
        logger.exception("Vector search failed during chat")
        raise HTTPException(status_code=502, detail="Search failed") from exc
    except EmbeddingError as exc:
        logger.exception("Embedding failed during chat")
        raise HTTPException(status_code=502, detail="Embedding generation failed") from exc
    except LLMUnavailableError as exc:
        logger.exception("LLM unavailable during chat")
        raise HTTPException(
            status_code=503,
            detail="AI service is temporarily unavailable",
        ) from exc
    except LLMResponseError as exc:
        logger.exception("LLM returned invalid response during chat")
        raise HTTPException(status_code=502, detail="AI response was invalid") from exc
    except LLMError as exc:
        logger.exception("Chat LLM request failed")
        raise HTTPException(status_code=502, detail="AI request failed") from exc
