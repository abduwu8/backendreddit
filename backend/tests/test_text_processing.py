import pytest

from app.utils.text_processing import is_useful_comment


def test_is_useful_comment_rejects_empty() -> None:
    assert is_useful_comment("") is False
    assert is_useful_comment("   ") is False


def test_is_useful_comment_rejects_deleted() -> None:
    assert is_useful_comment("[deleted]") is False
    assert is_useful_comment("[removed]") is False


def test_is_useful_comment_rejects_short() -> None:
    assert is_useful_comment("ok") is False


def test_is_useful_comment_accepts_normal() -> None:
    assert is_useful_comment("This is a helpful comment.") is True
