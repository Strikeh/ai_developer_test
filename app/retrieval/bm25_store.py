"""BM25 keyword search index over chunks."""

from __future__ import annotations

import logging
import os
import pickle
import re
from pathlib import Path
from typing import List, Optional

from rank_bm25 import BM25Okapi

from app.config import BM25_INDEX_PATH
from app.schemas import Chunk

logger = logging.getLogger(__name__)

_SPLIT_RE = re.compile(r"[\w]+", re.UNICODE)


def _tokenize(text: str) -> List[str]:
    """Simple whitespace + punctuation tokeniser, lowercased."""
    return _SPLIT_RE.findall(text.lower())


class BM25Store:
    """BM25 keyword search over the chunk corpus."""

    def __init__(self, index_path: str = BM25_INDEX_PATH):
        self.index_path = index_path
        self.bm25: Optional[BM25Okapi] = None
        self.chunk_ids: List[str] = []
        self.chunk_texts: List[str] = []
        self.chunk_metadatas: List[dict] = []

    # ── build ──────────────────────────────────────────────────────────
    def build_index(self, chunks: List[Chunk]) -> None:
        """Build a BM25 index from a list of Chunk objects."""
        self.chunk_ids = [c.chunk_id for c in chunks]
        self.chunk_texts = [c.text for c in chunks]
        self.chunk_metadatas = [
            {
                "file_name": c.metadata.file_name,
                "source_group": c.metadata.source_group,
                "authority_score": c.metadata.authority_score,
                "doc_type": c.metadata.doc_type,
                "section_title": c.metadata.section_title or "",
                "is_archived": c.metadata.is_archived,
                "is_internal_note": c.metadata.is_internal_note,
                "contains_disclaimer": c.metadata.contains_disclaimer,
            }
            for c in chunks
        ]

        tokenized = [_tokenize(t) for t in self.chunk_texts]
        self.bm25 = BM25Okapi(tokenized)
        logger.info("BM25 index built with %d documents", len(chunks))

    # ── query ──────────────────────────────────────────────────────────
    def query(self, question: str, top_k: int = 10) -> List[dict]:
        """Return top-k BM25 results as dicts."""
        if self.bm25 is None:
            raise RuntimeError("BM25 index not loaded – call build_index or load first")

        tokens = _tokenize(question)
        scores = self.bm25.get_scores(tokens)

        # Top-k indices
        ranked = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

        results: List[dict] = []
        for idx in ranked:
            if scores[idx] <= 0:
                continue
            results.append(
                {
                    "chunk_id": self.chunk_ids[idx],
                    "text": self.chunk_texts[idx],
                    "metadata": self.chunk_metadatas[idx],
                    "score": float(scores[idx]),
                }
            )
        return results

    # ── persistence ────────────────────────────────────────────────────
    def save(self) -> None:
        Path(self.index_path).parent.mkdir(parents=True, exist_ok=True)
        data = {
            "chunk_ids": self.chunk_ids,
            "chunk_texts": self.chunk_texts,
            "chunk_metadatas": self.chunk_metadatas,
            "bm25": self.bm25,
        }
        with open(self.index_path, "wb") as f:
            pickle.dump(data, f)
        logger.info("BM25 index saved to %s", self.index_path)

    def load(self) -> None:
        if not os.path.exists(self.index_path):
            raise FileNotFoundError(f"BM25 index not found at {self.index_path}")
        with open(self.index_path, "rb") as f:
            data = pickle.load(f)
        self.chunk_ids = data["chunk_ids"]
        self.chunk_texts = data["chunk_texts"]
        self.chunk_metadatas = data["chunk_metadatas"]
        self.bm25 = data["bm25"]
        logger.info("BM25 index loaded – %d documents", len(self.chunk_ids))
