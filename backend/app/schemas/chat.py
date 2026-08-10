from pydantic import BaseModel, ConfigDict, Field


class ChatSourceSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    comment_id: str = Field(alias="commentId")
    author: str
    score: int = 0
    text: str
    similarity: float = 0.0


class ChatRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread_id: str = Field(alias="threadId")
    question: str = Field(min_length=1, max_length=2000)
    top_k: int = Field(default=8, ge=1, le=50, alias="topK")


class ChatResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread_id: str = Field(alias="threadId")
    question: str
    answer: str
    sources: list[ChatSourceSchema] = Field(default_factory=list)
