"""Hybrid search: merge semantic and keyword results with authority weighting."""

from __future__ import annotations

import logging
from typing import List

from app.config import (
    SEMANTIC_WEIGHT,
    KEYWORD_WEIGHT,
    AUTHORITY_WEIGHT,
    ARCHIVED_PENALTY,
    INTERNAL_PENALTY,
    DISCLAIMER_PENALTY,
)
from app.schemas import RetrievedChunk

logger = logging.getLogger(__name__)


def _normalise_scores(items: List[dict], score_key: str) -> List[dict]:
    """Min-max normalise the score_key to [0, 1]."""
    if not items:
        return items
    scores = [it[score_key] for it in items]
    lo, hi = min(scores), max(scores)
    rng = hi - lo
    for it in items:
        if rng > 0:
            it[score_key + "_norm"] = (it[score_key] - lo) / rng
        else:
            # Single item or all equal → assign 1.0 (full confidence)
            it[score_key + "_norm"] = 1.0
    return items


def merge_results(
    semantic_results: List[dict],
    bm25_results: List[dict],
) -> List[RetrievedChunk]:
    """Fuse semantic + BM25 results into a single ranked list.

    Parameters
    ----------
    semantic_results : list of dicts from VectorStore.query()
        keys: chunk_id, text, metadata, distance
    bm25_results : list of dicts from BM25Store.query()
        keys: chunk_id, text, metadata, score
    """

    # Convert Chroma cosine distance → similarity (distance ∈ [0,2] for cosine)
    for r in semantic_results:
        r["sim_score"] = 1.0 - r["distance"]  # higher is better

    # Normalise
    _normalise_scores(semantic_results, "sim_score")
    _normalise_scores(bm25_results, "score")

    # Merge by chunk_id
    merged: dict[str, dict] = {}

    for r in semantic_results:
        cid = r["chunk_id"]
        merged[cid] = {
            "chunk_id": cid,
            "text": r["text"],
            "metadata": r["metadata"],
            "semantic_score": r.get("sim_score_norm", 0.0),
            "keyword_score": 0.0,
        }

    for r in bm25_results:
        cid = r["chunk_id"]
        if cid in merged:
            merged[cid]["keyword_score"] = r.get("score_norm", 0.0)
        else:
            merged[cid] = {
                "chunk_id": cid,
                "text": r["text"],
                "metadata": r["metadata"],
                "semantic_score": 0.0,
                "keyword_score": r.get("score_norm", 0.0),
            }

    # Compute final scores
    results: List[RetrievedChunk] = []
    for item in merged.values():
        meta = item["metadata"]
        auth = float(meta.get("authority_score", 0.5))

        final = (
            SEMANTIC_WEIGHT * item["semantic_score"]
            + KEYWORD_WEIGHT * item["keyword_score"]
            + AUTHORITY_WEIGHT * auth
        )

        # Penalties
        if meta.get("is_archived"):
            final -= ARCHIVED_PENALTY
        if meta.get("is_internal_note"):
            final -= INTERNAL_PENALTY
        if meta.get("contains_disclaimer"):
            final -= DISCLAIMER_PENALTY

        results.append(
            RetrievedChunk(
                chunk_id=item["chunk_id"],
                file_name=meta.get("file_name", ""),
                text=item["text"],
                semantic_score=round(item["semantic_score"], 4),
                keyword_score=round(item["keyword_score"], 4),
                authority_score=auth,
                final_score=round(max(final, 0.0), 4),
                source_group=meta.get("source_group", "unknown"),
                section_title=meta.get("section_title", None),
            )
        )

    # Sort descending
    results.sort(key=lambda c: c.final_score, reverse=True)

    logger.debug("Hybrid merge: %d unique chunks", len(results))
    return results
