"""Build LLM-ready context from retrieved chunks."""

from __future__ import annotations

import logging
from typing import List

from app.config import MAX_CONTEXT_CHARS
from app.schemas import RetrievedChunk

logger = logging.getLogger(__name__)


def _deduplicate(chunks: List[RetrievedChunk], threshold: float = 0.85) -> List[RetrievedChunk]:
    """Remove near-duplicate chunks based on text overlap ratio."""
    kept: List[RetrievedChunk] = []
    for c in chunks:
        is_dup = False
        for existing in kept:
            # Quick Jaccard-like overlap check on character sets
            set_a = set(c.text.lower().split())
            set_b = set(existing.text.lower().split())
            if not set_a or not set_b:
                continue
            overlap = len(set_a & set_b) / len(set_a | set_b)
            if overlap > threshold:
                is_dup = True
                break
        if not is_dup:
            kept.append(c)
    return kept


def build_context(
    chunks: List[RetrievedChunk],
    max_chars: int = MAX_CONTEXT_CHARS,
) -> str:
    """Format retrieved chunks into a context string for the LLM.

    Each chunk is labelled with source metadata so the model can
    weigh authority and cite correctly.
    """
    # Deduplicate near-identical chunks
    unique = _deduplicate(chunks)
    logger.debug("Chunks after dedup: %d (was %d)", len(unique), len(chunks))

    parts: list[str] = []
    total = 0

    for c in unique:
        header = (
            f"[Source: {c.file_name} | {c.source_group} | "
            f"authority={c.authority_score:.1f}"
        )
        if c.section_title:
            header += f" | section={c.section_title}"
        header += "]"

        block = f"{header}\n{c.text}"

        if total + len(block) > max_chars:
            # Include partial if we have room for at least 200 chars
            remaining = max_chars - total
            if remaining > 200:
                parts.append(block[:remaining] + " …")
            break

        parts.append(block)
        total += len(block) + 2  # +2 for separator newlines

    context = "\n\n---\n\n".join(parts)
    logger.info("Context built: %d chars from %d chunks", len(context), len(parts))
    return context
