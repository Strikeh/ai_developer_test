"""Anti-hallucination guards: retrieval confidence + output validation."""

from __future__ import annotations

import logging
from typing import List

from app.config import MIN_RETRIEVAL_CONFIDENCE
from app.schemas import RetrievedChunk, AnswerResponse

logger = logging.getLogger(__name__)

REFUSAL_MESSAGE = (
    "The provided documentation does not contain enough reliable "
    "information to answer this question."
)


def check_retrieval_confidence(
    chunks: List[RetrievedChunk],
    threshold: float = MIN_RETRIEVAL_CONFIDENCE,
) -> bool:
    """Return True if retrieval is confident enough to proceed.

    Checks:
    - At least one chunk above threshold
    - More than zero chunks total
    """
    if not chunks:
        logger.warning("No chunks retrieved – refusing to answer")
        return False

    best = max(c.final_score for c in chunks)
    if best < threshold:
        logger.warning(
            "Best retrieval score %.3f < threshold %.3f – refusing",
            best,
            threshold,
        )
        return False

    return True


def make_refusal_response() -> AnswerResponse:
    """Return a safe refusal response."""
    return AnswerResponse(
        answer=REFUSAL_MESSAGE,
        sources=[],
        notes=["Retrieval confidence was too low to generate a grounded answer."],
        retrieved_chunks=[],
    )


def validate_answer(response: AnswerResponse) -> AnswerResponse:
    """Post-generation validation: ensure sources are present."""
    if not response.sources and REFUSAL_MESSAGE not in response.answer:
        logger.warning("Answer generated without sources – adding caveat")
        response.notes.append(
            "Warning: the model did not cite specific sources for this answer."
        )
    return response
