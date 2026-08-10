from pydantic import BaseModel, ConfigDict, Field

from app.schemas.thread import RedditCommentSchema


class CommentCreateSchema(BaseModel):
    reddit_id: str
    author: str
    body: str
    score: int = 0
    parent_id: str | None = None
    depth: int = 0


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    reddit_id: str
    thread_id: int
    author: str
    body: str
    score: int
    parent_id: str | None
    depth: int


class CommentChunk(BaseModel):
    """Text chunk prepared for embedding (not stored in PostgreSQL)."""

    comment_id: str
    thread_id: str
    text: str
    metadata: dict[str, str | int] = Field(default_factory=dict)


# Re-export for convenience
RedditComment = RedditCommentSchema
