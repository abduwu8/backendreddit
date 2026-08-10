import re

_DELETED_PATTERNS = frozenset(
    {"[deleted]", "[removed]", "[deleted by user]", "[removed by moderator]"}
)
_MEANINGLESS_PATTERN = re.compile(r"^[\W_]+$")


def normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def clean_comment_body(body: str) -> str:
    cleaned = normalize_whitespace(body)
    return cleaned[:8000]


def is_useful_comment(body: str, *, min_length: int = 3) -> bool:
    """Return False for empty, deleted, or obviously useless comments."""
    cleaned = normalize_whitespace(body)
    if not cleaned:
        return False
    if cleaned.lower() in _DELETED_PATTERNS:
        return False
    if len(cleaned) < min_length:
        return False
    if _MEANINGLESS_PATTERN.match(cleaned):
        return False
    return True


def chunk_comment_text(
    comment_id: str,
    thread_id: str,
    body: str,
    *,
    author: str = "",
    score: int = 0,
    parent_id: str | None = None,
    max_chars: int = 500,
) -> list[dict[str, str | int | None]]:
    """Split long comments into chunks for embedding."""
    cleaned = clean_comment_body(body)
    if not cleaned:
        return []

    chunks: list[dict[str, str | int | None]] = []
    for index, start in enumerate(range(0, len(cleaned), max_chars)):
        chunks.append(
            {
                "comment_id": comment_id,
                "thread_id": thread_id,
                "text": cleaned[start : start + max_chars],
                "chunk_index": index,
                "author": author,
                "score": score,
                "parent_id": parent_id or "",
            },
        )
    return chunks
