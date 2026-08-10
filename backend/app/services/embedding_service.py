from __future__ import annotations

import time
from typing import TYPE_CHECKING

import numpy as np

from app.core.config import get_settings
from app.core.logging import get_logger
from app.utils.text_processing import clean_comment_body

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer

logger = get_logger(__name__)


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


class EmbeddingService:
    """
    Generates text embeddings using a local sentence-transformers model.

    Embeddings are used only for vector search — they are never sent to an LLM.
    """

    def __init__(self, model: SentenceTransformer | None = None) -> None:
        self.settings = get_settings()
        self._model = model
        self._resolved_dimension: int | None = None

    @property
    def model_name(self) -> str:
        return self.settings.embedding_model

    @property
    def dimension(self) -> int:
        if self.settings.embedding_dimension is not None:
            return self.settings.embedding_dimension
        if self._resolved_dimension is None:
            self._resolved_dimension = self._get_model().get_sentence_embedding_dimension()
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
            self.model_name,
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
            self.model_name,
            self.dimension,
            len(texts),
        )
        return vectors

    def _get_model(self) -> SentenceTransformer:
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            logger.info("Loading embedding model: %s", self.model_name)
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def _encode_batch(self, texts: list[str]) -> list[list[float]]:
        embeddings = self._get_model().encode(
            texts,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        array = np.asarray(embeddings, dtype=np.float32)
        if array.ndim == 1:
            array = array.reshape(1, -1)
        return [vector.tolist() for vector in array]
