from unittest.mock import MagicMock

import numpy as np
import pytest

from app.services.embedding_service import EmbeddingService


@pytest.fixture
def mock_sentence_transformer() -> MagicMock:
    model = MagicMock()
    model.get_sentence_embedding_dimension.return_value = 8

    def encode(texts: list[str] | str, **_kwargs: object) -> np.ndarray:
        items = [texts] if isinstance(texts, str) else list(texts)
        return np.array(
            [[float(len(text)), float(index), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0] for index, text in enumerate(items)],
            dtype=np.float32,
        )

    model.encode.side_effect = encode
    return model


@pytest.fixture
def embedding_service(mock_sentence_transformer: MagicMock) -> EmbeddingService:
    return EmbeddingService(model=mock_sentence_transformer)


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
    mock_sentence_transformer: MagicMock,
) -> None:
    vector = embedding_service.generate_embedding("   ")

    assert vector == [0.0] * 8
    mock_sentence_transformer.encode.assert_not_called()


def test_dimension_from_config_override(
    mock_sentence_transformer: MagicMock,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("EMBEDDING_DIMENSION", "16")
    from app.core.config import get_settings

    get_settings.cache_clear()

    service = EmbeddingService(model=mock_sentence_transformer)
    assert service.dimension == 16

    get_settings.cache_clear()


def test_dimension_inferred_from_model(
    embedding_service: EmbeddingService,
    mock_sentence_transformer: MagicMock,
) -> None:
    assert embedding_service.dimension == 8
    mock_sentence_transformer.get_sentence_embedding_dimension.assert_called_once()


def test_generate_embeddings_empty_list(embedding_service: EmbeddingService) -> None:
    assert embedding_service.generate_embeddings([]) == []
