from app.core.logging import get_logger
from app.schemas.thread import RedditThreadSchema
from app.utils.text_processing import clean_comment_body, normalize_whitespace

logger = get_logger(__name__)


class RedditService:
    """Abstraction for Reddit data retrieval and normalization (no OAuth yet)."""

    def normalize_thread(self, thread: RedditThreadSchema) -> RedditThreadSchema:
        return thread.model_copy(
            update={
                "subreddit": thread.subreddit.strip(),
                "title": normalize_whitespace(thread.title),
                "body": normalize_whitespace(thread.body),
                "comments": [
                    c.model_copy(update={"body": clean_comment_body(c.body)})
                    for c in thread.comments
                ],
            },
        )

    def fetch_thread_by_url(self, url: str) -> RedditThreadSchema:
        # TODO: Implement Reddit public JSON / official API fetch when OAuth is added.
        logger.warning("fetch_thread_by_url not implemented; url=%s", url)
        raise NotImplementedError(
            "Reddit fetch is not implemented. Pass thread payload from the extension.",
        )
