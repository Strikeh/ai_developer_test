"""Local embedding fallback with no external API dependency.

This uses deterministic hashed bag-of-words vectors so ingestion and retrieval
can run locally when no remote embedding provider is available.
"""

from __future__ import annotations

import hashlib
import math
import re
from typing import Iterable, List

_TOKEN_RE = re.compile(r"[\w_\-]+", re.UNICODE)


class LocalEmbedder:
    """Simple deterministic local embedder.

    It is not as strong as a real semantic model, but it is sufficient as a
    fallback for small corpora and exact/near-exact matching.
    """

    def __init__(self, dimension: int = 512):
        self.dimension = dimension

    def _tokenize(self, text: str) -> list[str]:
        return _TOKEN_RE.findall(text.lower())

    def _embed(self, text: str) -> list[float]:
        vec = [0.0] * self.dimension
        tokens = self._tokenize(text)
        if not tokens:
            return vec

        for token in tokens:
            digest = hashlib.md5(token.encode("utf-8")).digest()
            index = int.from_bytes(digest[:4], "big") % self.dimension
            sign = 1.0 if digest[4] % 2 == 0 else -1.0
            weight = 1.0 + min(len(token), 12) / 12.0
            vec[index] += sign * weight

        norm = math.sqrt(sum(v * v for v in vec))
        if norm > 0:
            vec = [v / norm for v in vec]
        return vec

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> List[float]:
        return self._embed(text)
