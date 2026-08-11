from unittest.mock import MagicMock

import numpy as np
import pytest

from app.services.embedding_service import EmbeddingService, resolve_fastembed_model_name


@pytest.fixture
def mock_text_embedding() -> MagicMock:
    model = MagicMock()
    model.embedding_size = 8

    def embed(texts: list[str] | str, **_kwargs: object):
        items = [texts] if isinstance(texts, str) else list(texts)
        for index, text in enumerate(items):
            yield np.array(
                [float(len(text)), float(index), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                dtype=np.float32,
            )

    model.embed.side_effect = embed
    return model


@pytest.fixture
def embedding_service(mock_text_embedding: MagicMock) -> EmbeddingService:
    return EmbeddingService(model=mock_text_embedding)


def test_resolve_fastembed_model_name_short_name() -> None:
    assert resolve_fastembed_model_name("all-MiniLM-L6-v2") == (
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def test_resolve_fastembed_model_name_full_name() -> None:
    assert resolve_fastembed_model_name("sentence-transformers/all-MiniLM-L6-v2") == (
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def test_generate_embedding_returns_model_dimension(
    embedding_service: EmbeddingService,
) -> None:
    vector = embedding_service.generate_embedding("  Hello   world  ")

    assert len(vector) == 8
    assert vector[0] == pytest.approx(11.0)


def test_generate_embeddings_batch(embedding_service: EmbeddingService) -> None:
    vectors = embedding_service.generate_embeddings(["first comment", "second comment"])

    assert len(vectors) == 2
    assert len(vectors[0]) == 8
    assert vectors[1][1] == pytest.approx(1.0)


def test_generate_embedding_empty_text_returns_zero_vector(
    embedding_service: EmbeddingService,
    mock_text_embedding: MagicMock,
) -> None:
    vector = embedding_service.generate_embedding("   ")

    assert vector == [0.0] * 8
    mock_text_embedding.embed.assert_not_called()


def test_dimension_from_config_override(
    mock_text_embedding: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EMBEDDING_DIMENSION", "16")
    from app.core.config import get_settings

    get_settings.cache_clear()

    service = EmbeddingService(model=mock_text_embedding)
    assert service.dimension == 16

    get_settings.cache_clear()


def test_dimension_inferred_from_model(
    embedding_service: EmbeddingService,
    mock_text_embedding: MagicMock,
) -> None:
    assert embedding_service.dimension == 8
    assert mock_text_embedding.embedding_size == 8


def test_generate_embeddings_empty_list(embedding_service: EmbeddingService) -> None:
    assert embedding_service.generate_embeddings([]) == []
