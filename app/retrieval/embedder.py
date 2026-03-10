"""Embedding abstraction – wraps OpenAI or other providers."""

from __future__ import annotations

import logging
from typing import List

from openai import OpenAI

from app.config import OPENAI_API_KEY, EMBEDDING_MODEL
from app.utils.local_embeddings import LocalEmbedder

logger = logging.getLogger(__name__)

_BATCH_SIZE = 100


class Embedder:
    """Generate embeddings for texts and queries.

    Uses the same model for both so that similarity scores are consistent.
    """

    def __init__(
        self,
        model: str = EMBEDDING_MODEL,
        api_key: str = OPENAI_API_KEY,
    ):
        self.model = model
        self.api_key = api_key.strip()
        self.local = LocalEmbedder()
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def _use_local(self, reason: str) -> None:
        logger.warning("Falling back to local embeddings: %s", reason)

    # ── batch embedding ────────────────────────────────────────────────
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Embed a list of texts in batches."""
        if not self.client:
            self._use_local("no OpenAI API key configured")
            return self.local.embed_texts(texts)

        all_embeddings: List[List[float]] = []

        try:
            for i in range(0, len(texts), _BATCH_SIZE):
                batch = texts[i : i + _BATCH_SIZE]
                resp = self.client.embeddings.create(
                    input=batch,
                    model=self.model,
                )
                batch_embs = [item.embedding for item in resp.data]
                all_embeddings.extend(batch_embs)
                logger.debug("Embedded batch %d–%d", i, i + len(batch))
        except Exception as exc:
            self._use_local(str(exc))
            return self.local.embed_texts(texts)

        return all_embeddings

    # ── single query embedding ─────────────────────────────────────────
    def embed_query(self, text: str) -> List[float]:
        """Embed a single query string."""
        if not self.client:
            self._use_local("no OpenAI API key configured")
            return self.local.embed_query(text)

        try:
            resp = self.client.embeddings.create(
                input=[text],
                model=self.model,
            )
            return resp.data[0].embedding
        except Exception as exc:
            self._use_local(str(exc))
            return self.local.embed_query(text)
