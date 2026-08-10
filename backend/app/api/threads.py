from fastapi import APIRouter, HTTPException

from app.core.logging import get_logger
from app.schemas.thread import (
    AnalyzeThreadRequest,
    AnalyzeThreadResponse,
    IndexThreadRequest,
    IndexThreadResponse,
)
from app.services.embedding_service import EmbeddingError, EmbeddingService
from app.services.llm_service import LLMError
from app.services.reddit_service import RedditService
from app.services.summary_service import SummaryService
from app.services.vector_service import (
    VectorDBError,
    VectorRecord,
    VectorService,
)
from app.utils.text_processing import chunk_comment_text, is_useful_comment

logger = get_logger(__name__)

router = APIRouter(prefix="/api/v1/threads", tags=["threads"])

reddit_service = RedditService()
summary_service = SummaryService()
embedding_service = EmbeddingService()
vector_service = VectorService()


def _filter_useful_comments(thread):
    useful = [c for c in thread.comments if is_useful_comment(c.body)]
    return thread.model_copy(update={"comments": useful})


async def _index_thread_vectors(thread) -> int:
    """Embed useful comments and upsert vectors (comment_id is logical identity)."""
    chunks: list[dict[str, str | int | None]] = []
    for comment in thread.comments:
        chunks.extend(
            chunk_comment_text(
                comment.id,
                thread.id,
                comment.body,
                author=comment.author,
                score=comment.score,
                parent_id=comment.parent_id,
            )
        )

    if not chunks:
        return 0

    texts = [str(c["text"]) for c in chunks]
    try:
        vectors = embedding_service.generate_embeddings(texts)
    except EmbeddingError as exc:
        logger.exception("Embedding generation failed")
        raise HTTPException(status_code=502, detail="Embedding generation failed") from exc

    records = [
        VectorRecord(
            id=f"{chunk['thread_id']}:{chunk['comment_id']}:{chunk['chunk_index']}",
            thread_id=str(chunk["thread_id"]),
            comment_id=str(chunk["comment_id"]),
            vector=vector,
            metadata={
                "chunk_index": int(chunk["chunk_index"]),
                "text": str(chunk["text"])[:500],
                "text_preview": str(chunk["text"])[:120],
                "score": int(chunk["score"]),
                "author": str(chunk["author"]),
                "parent_id": str(chunk["parent_id"] or ""),
            },
        )
        for chunk, vector in zip(chunks, vectors, strict=True)
    ]

    try:
        return await vector_service.insert_vectors(records)
    except VectorDBError as exc:
        logger.exception("Vector indexing failed")
        raise HTTPException(status_code=502, detail="Vector indexing failed") from exc


@router.post("/analyze", response_model=AnalyzeThreadResponse)
async def analyze_thread(payload: AnalyzeThreadRequest) -> AnalyzeThreadResponse:
    thread = reddit_service.normalize_thread(payload.thread)
    thread = _filter_useful_comments(thread)

    logger.info("Analyze requested for thread_id=%s", thread.id)

    if not thread.comments and not thread.body:
        raise HTTPException(
            status_code=400,
            detail="No usable content found in thread payload",
        )

    indexed = await _index_thread_vectors(thread)
    logger.info("Indexed %d chunks for thread_id=%s", indexed, thread.id)

    try:
        return await summary_service.generate_summary(thread)
    except LLMError as exc:
        logger.exception("Summary LLM request failed")
        raise HTTPException(status_code=502, detail="Analysis generation failed") from exc


@router.post("/index", response_model=IndexThreadResponse)
async def index_thread(payload: IndexThreadRequest) -> IndexThreadResponse:
    thread = reddit_service.normalize_thread(payload.thread)
    thread = _filter_useful_comments(thread)

    if not thread.comments:
        raise HTTPException(
            status_code=400,
            detail="No usable comments found to index",
        )

    inserted = await _index_thread_vectors(thread)

    return IndexThreadResponse(
        threadId=thread.id,
        status="accepted",
        chunksIndexed=inserted,
        message=(
            f"Indexed {inserted} comment chunk(s) with embeddings. "
            "Re-indexing the same comment IDs upserts existing vectors."
        ),
    )
