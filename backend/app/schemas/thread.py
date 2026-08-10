from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class RedditCommentSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    id: str
    author: str
    body: str
    score: int = 0
    parent_id: str | None = Field(default=None, alias="parentId")
    depth: int = 0
    created_at: datetime | None = Field(default=None, alias="createdAt")


class RedditThreadSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    id: str
    subreddit: str
    title: str
    author: str
    body: str = ""
    url: str
    score: int = 0
    comment_count: int = Field(default=0, alias="commentCount")
    comments: list[RedditCommentSchema] = Field(default_factory=list)


class AnalyzeThreadRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread: RedditThreadSchema
    force_refresh: bool = Field(default=False, alias="forceRefresh")


class BestCommentHighlightSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    comment: RedditCommentSchema
    reason: str


class AnalyzeThreadResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread_id: str = Field(alias="threadId")
    summary: str
    key_points: list[str] = Field(alias="keyPoints")
    discussion_summary: str = Field(alias="discussionSummary")
    consensus: str
    disagreements: list[str] = Field(default_factory=list)
    best_comments: list[BestCommentHighlightSchema] = Field(alias="bestComments")
    cached: bool = False
    analyzed_at: datetime | None = Field(default=None, alias="analyzedAt")


class IndexThreadRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread: RedditThreadSchema


class IndexThreadResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread_id: str = Field(alias="threadId")
    status: str
    chunks_indexed: int = Field(alias="chunksIndexed")
    message: str
