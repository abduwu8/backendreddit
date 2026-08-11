from __future__ import annotations

import time
from typing import TYPE_CHECKING

import numpy as np

from app.core.config import get_settings
from app.core.logging import get_logger
from app.utils.text_processing import clean_comment_body

if TYPE_CHECKING:
    from fastembed import TextEmbedding

logger = get_logger(__name__)

DEFAULT_FASTEMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
EMBED_BATCH_SIZE = 32
EMBED_THREADS = 1


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


def resolve_fastembed_model_name(model_name: str) -> str:
    """Map short sentence-transformers names to FastEmbed registry names."""
    normalized = model_name.strip()
    if not normalized:
        return DEFAULT_FASTEMBED_MODEL
    if "/" in normalized:
        return normalized
    return f"sentence-transformers/{normalized}"


class EmbeddingService:
    """
    Generates text embeddings using a local FastEmbed ONNX model.

    Embeddings are used only for vector search — they are never sent to an LLM.
    """

    def __init__(self, model: TextEmbedding | None = None) -> None:
        self.settings = get_settings()
        self._model = model
        self._resolved_dimension: int | None = None
        self._resolved_model_name: str | None = None

    @property
    def model_name(self) -> str:
        return self.settings.embedding_model

    @property
    def fastembed_model_name(self) -> str:
        if self._resolved_model_name is None:
            self._resolved_model_name = resolve_fastembed_model_name(self.model_name)
        return self._resolved_model_name

    @property
    def dimension(self) -> int:
        if self.settings.embedding_dimension is not None:
            return self.settings.embedding_dimension
        if self._resolved_dimension is None:
            self._resolved_dimension = self._get_model().embedding_size
        return self._resolved_dimension

    def generate_embedding(self, text: str) -> list[float]:
        cleaned = clean_comment_body(text)
        if not cleaned:
            logger.warning("generate_embedding called with empty text after cleaning")
            return [0.0] * self.dimension

        start = time.perf_counter()
        vector = self._encode_batch([cleaned])[0]
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "generate_embedding completed in %.1fms model=%s dim=%d chars=%d",
            elapsed_ms,
            self.fastembed_model_name,
            self.dimension,
            len(cleaned),
        )
        return vector

    def generate_embeddings(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []

        cleaned_texts = [clean_comment_body(text) for text in texts]
        start = time.perf_counter()
        vectors = self._encode_batch(cleaned_texts)
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            "generate_embeddings completed in %.1fms model=%s dim=%d batch=%d",
            elapsed_ms,
            self.fastembed_model_name,
            self.dimension,
            len(texts),
        )
        return vectors

    def _get_model(self) -> TextEmbedding:
        if self._model is None:
            from fastembed import TextEmbedding

            model_name = self.fastembed_model_name
            logger.info("Loading embedding model: %s", model_name)
            try:
                self._model = TextEmbedding(
                    model_name=model_name,
                    threads=EMBED_THREADS,
                )
            except Exception as exc:
                raise EmbeddingError(f"Failed to load embedding model: {model_name}") from exc
        return self._model

    def _encode_batch(self, texts: list[str]) -> list[list[float]]:
        try:
            embeddings = list(
                self._get_model().embed(texts, batch_size=EMBED_BATCH_SIZE),
            )
        except Exception as exc:
            raise EmbeddingError("Embedding generation failed") from exc

        array = np.asarray(embeddings, dtype=np.float32)
        if array.ndim == 1:
            array = array.reshape(1, -1)
        return [vector.tolist() for vector in array]
