from __future__ import annotations

import json
import re
from typing import Any

from app.core.logging import get_logger
from app.schemas.thread import (
    AnalyzeThreadResponse,
    BestCommentHighlightSchema,
    RedditCommentSchema,
    RedditThreadSchema,
)
from app.services.llm_service import LLMError, LLMService
from app.utils.text_processing import is_useful_comment

logger = get_logger(__name__)

# MVP comment selection strategy (documented in README):
# 1. Drop deleted/empty/low-value comments
# 2. Rank by Reddit score
# 3. Take top scorers plus a few mid-ranked for diversity
# 4. Cap total comments sent to the LLM
MAX_COMMENTS_FOR_SUMMARY = 40
TOP_BY_SCORE = 25
DIVERSITY_PICK = 15


class SummaryService:
    """
    Thread summarization via Groq LLM.

    Uses a score-ranked comment sample — not mathematically perfect, but keeps
    prompts bounded while representing the discussion.
    """

    def __init__(self, llm_service: LLMService | None = None) -> None:
        self.llm_service = llm_service or LLMService()

    async def generate_summary(self, thread: RedditThreadSchema) -> AnalyzeThreadResponse:
        useful = self._filter_comments(thread.comments)
        selected = self._select_representative_comments(useful)

        if not useful:
            return AnalyzeThreadResponse(
                threadId=thread.id,
                summary=(
                    f'"{thread.title}" in r/{thread.subreddit} has no usable comments '
                    "in the scraped payload. Try expanding collapsed threads and "
                    "re-analyzing."
                ),
                keyPoints=[
                    f"Post by u/{thread.author} ({thread.score} score)",
                    "No indexable comments were found",
                ],
                discussionSummary="No comment data available for discussion analysis.",
                consensus="Insufficient comment data to determine consensus.",
                disagreements=[],
                bestComments=[],
            )

        context = self._build_thread_context(thread, selected)
        raw = await self.llm_service.generate_thread_analysis(context)
        parsed = self._parse_analysis(raw, thread, useful)

        logger.info(
            "generate_summary completed thread_id=%s comments=%d selected=%d",
            thread.id,
            len(useful),
            len(selected),
        )
        return parsed

    @staticmethod
    def _filter_comments(
        comments: list[RedditCommentSchema],
    ) -> list[RedditCommentSchema]:
        return [c for c in comments if is_useful_comment(c.body)]

    @staticmethod
    def _select_representative_comments(
        comments: list[RedditCommentSchema],
    ) -> list[RedditCommentSchema]:
        if len(comments) <= MAX_COMMENTS_FOR_SUMMARY:
            return sorted(comments, key=lambda c: c.score, reverse=True)

        ranked = sorted(comments, key=lambda c: c.score, reverse=True)
        top = ranked[:TOP_BY_SCORE]
        remainder = ranked[TOP_BY_SCORE:]
        step = max(1, len(remainder) // DIVERSITY_PICK) if remainder else 1
        diverse = remainder[::step][:DIVERSITY_PICK]
        combined = {c.id: c for c in top}
        for c in diverse:
            combined.setdefault(c.id, c)
        return sorted(combined.values(), key=lambda c: c.score, reverse=True)[
            :MAX_COMMENTS_FOR_SUMMARY
        ]

    @staticmethod
    def _build_thread_context(
        thread: RedditThreadSchema,
        comments: list[RedditCommentSchema],
    ) -> str:
        lines = [
            f"Subreddit: r/{thread.subreddit}",
            f"Title: {thread.title}",
            f"Author: u/{thread.author}",
            f"Post score: {thread.score}",
        ]
        if thread.body:
            lines.append(f"Post body:\n{thread.body[:1500]}")
        lines.append("\nComments:")
        for comment in comments:
            lines.append(
                f"[Comment ID: {comment.id}]\n"
                f"Author: u/{comment.author}\n"
                f"Score: {comment.score}\n"
                f"Comment:\n{comment.body[:800]}"
            )
        return "\n\n".join(lines)

    def _parse_analysis(
        self,
        raw: str,
        thread: RedditThreadSchema,
        useful_comments: list[RedditCommentSchema],
    ) -> AnalyzeThreadResponse:
        try:
            data = self._extract_json(raw)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.warning("LLM returned non-JSON summary, using fallback: %s", exc)
            return self._fallback_analysis(thread, useful_comments, raw)

        comment_by_id = {c.id: c for c in useful_comments}
        best_comments: list[BestCommentHighlightSchema] = []
        for item in data.get("bestComments", [])[:5]:
            cid = str(item.get("commentId") or item.get("comment_id") or "")
            reason = str(item.get("reason") or "Notable contribution")
            comment = comment_by_id.get(cid)
            if comment is None and useful_comments:
                comment = useful_comments[0]
            if comment is not None:
                best_comments.append(
                    BestCommentHighlightSchema(comment=comment, reason=reason)
                )

        if not best_comments:
            for c in sorted(useful_comments, key=lambda x: x.score, reverse=True)[:3]:
                best_comments.append(
                    BestCommentHighlightSchema(
                        comment=c,
                        reason="High-scored comment from thread sample",
                    )
                )

        key_points = [str(p) for p in data.get("keyPoints", [])[:8]]
        disagreements = [str(d) for d in data.get("disagreements", [])[:6]]

        return AnalyzeThreadResponse(
            threadId=thread.id,
            summary=str(data.get("summary") or f'Summary of "{thread.title}"'),
            keyPoints=key_points or [f"Discussion in r/{thread.subreddit}"],
            discussionSummary=str(
                data.get("discussionSummary")
                or data.get("discussion_summary")
                or "Discussion themes could not be parsed."
            ),
            consensus=str(
                data.get("consensus") or "No clear consensus identified."
            ),
            disagreements=disagreements,
            bestComments=best_comments,
        )

    @staticmethod
    def _extract_json(raw: str) -> dict[str, Any]:
        text = raw.strip()
        fence = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
        if fence:
            text = fence.group(1)
        else:
            start = text.find("{")
            end = text.rfind("}")
            if start >= 0 and end > start:
                text = text[start : end + 1]
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("Expected JSON object")
        return data

    @staticmethod
    def _fallback_analysis(
        thread: RedditThreadSchema,
        comments: list[RedditCommentSchema],
        raw: str,
    ) -> AnalyzeThreadResponse:
        top = sorted(comments, key=lambda c: c.score, reverse=True)[:3]
        return AnalyzeThreadResponse(
            threadId=thread.id,
            summary=raw[:1200] if raw else f'Summary of "{thread.title}"',
            keyPoints=[f"Post in r/{thread.subreddit} with {len(comments)} comments"],
            discussionSummary="See summary above.",
            consensus="Could not parse structured consensus from LLM output.",
            disagreements=[],
            bestComments=[
                BestCommentHighlightSchema(
                    comment=c,
                    reason="High-scored comment",
                )
                for c in top
            ],
        )
