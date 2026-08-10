import pytest
from unittest.mock import AsyncMock, MagicMock

from app.services.summary_service import SummaryService
from app.schemas.thread import RedditCommentSchema, RedditThreadSchema


@pytest.fixture
def sample_thread() -> RedditThreadSchema:
    return RedditThreadSchema(
        id="t3_test",
        subreddit="python",
        title="Test thread",
        author="op",
        body="Post body",
        url="https://reddit.com/test",
        score=10,
        commentCount=2,
        comments=[
            RedditCommentSchema(
                id="c1", author="a1", body="Great advice here.", score=50
            ),
            RedditCommentSchema(
                id="c2", author="a2", body="[deleted]", score=0
            ),
        ],
    )


@pytest.mark.asyncio
async def test_summary_filters_deleted(sample_thread: RedditThreadSchema) -> None:
    mock_llm = AsyncMock()
    mock_llm.generate_thread_analysis.return_value = (
        '{"summary":"s","keyPoints":["p"],"discussionSummary":"d",'
        '"consensus":"c","disagreements":[],"bestComments":[]}'
    )
    service = SummaryService(llm_service=mock_llm)

    await service.generate_summary(sample_thread)

    context = mock_llm.generate_thread_analysis.await_args.args[0]
    assert "c1" in context
    assert "[deleted]" not in context


@pytest.mark.asyncio
async def test_summary_no_comments() -> None:
    thread = RedditThreadSchema(
        id="t3_empty",
        subreddit="test",
        title="Empty",
        author="op",
        url="https://reddit.com",
        comments=[],
    )
    service = SummaryService(llm_service=AsyncMock())
    result = await service.generate_summary(thread)
    assert "no usable comments" in result.summary.lower()
