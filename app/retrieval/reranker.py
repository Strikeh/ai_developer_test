"""Heuristic reranker — boosts query-term overlap and authority."""

from __future__ import annotations

import re
import logging
from typing import List

from app.schemas import RetrievedChunk

logger = logging.getLogger(__name__)

_WORD_RE = re.compile(r"[\w]+", re.UNICODE)


def _term_overlap(query: str, text: str) -> float:
    """Fraction of query terms found in text (case-insensitive)."""
    q_terms = set(_WORD_RE.findall(query.lower()))
    t_terms = set(_WORD_RE.findall(text.lower()))
    if not q_terms:
        return 0.0
    return len(q_terms & t_terms) / len(q_terms)


def rerank(
    query: str,
    candidates: List[RetrievedChunk],
    top_k: int = 5,
) -> List[RetrievedChunk]:
    """Re-score candidates with extra signals and return top-k.

    Adds a small bonus for:
    - Query-term overlap with chunk text
    - Official/current sources

    Adds a small penalty for:
    - Archived sources
    - Internal notes with disclaimers
    """
    scored: list[tuple[float, RetrievedChunk]] = []

    for c in candidates:
        bonus = 0.0

        # Term overlap bonus (max +0.10)
        overlap = _term_overlap(query, c.text)
        bonus += overlap * 0.10

        # Official source bonus
        if c.source_group == "official":
            bonus += 0.05
        elif c.source_group in ("archived", "historical"):
            bonus -= 0.03

        adjusted = c.final_score + bonus
        scored.append((adjusted, c))

    scored.sort(key=lambda x: x[0], reverse=True)

    result = []
    for adj_score, chunk in scored[:top_k]:
        chunk.final_score = round(adj_score, 4)
        result.append(chunk)

    logger.debug("Reranked → top %d of %d candidates", len(result), len(candidates))
    return result
