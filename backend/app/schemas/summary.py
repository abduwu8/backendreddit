from pydantic import BaseModel, ConfigDict, Field


class ThreadSummaryResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True, ser_json_by_alias=True)

    thread_id: str = Field(alias="threadId")
    summary: str
    key_points: list[str] = Field(default_factory=list, alias="keyPoints")
    discussion_summary: str = Field(alias="discussionSummary")
    consensus: str
