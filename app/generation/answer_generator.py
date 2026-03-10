"""Generate grounded answers using an LLM."""

from __future__ import annotations

import logging
import re
from typing import List

from openai import OpenAI

from app.config import OPENAI_API_KEY, CHAT_MODEL
from app.schemas import AnswerResponse, RetrievedChunk
from app.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE
from app.generation.context_builder import build_context
from app.generation.guards import (
    check_retrieval_confidence,
    make_refusal_response,
    validate_answer,
)

logger = logging.getLogger(__name__)


def _has_conflict(chunks: List[RetrievedChunk]) -> bool:
    groups = {chunk.source_group for chunk in chunks}
    return "official" in groups and ("archived" in groups or "internal" in groups or "historical" in groups)


def _local_answer(question: str, chunks: List[RetrievedChunk]) -> AnswerResponse:
    """Simple extractive fallback when no chat model is available."""
    ordered_sources = list(dict.fromkeys(chunk.file_name for chunk in chunks))
    top = chunks[:3]
    snippet_lines = []
    for chunk in top:
        text = " ".join(chunk.text.split())
        snippet_lines.append(text[:280] + ("..." if len(text) > 280 else ""))

    notes: list[str] = []
    if _has_conflict(chunks):
        notes.append(
            "Potential conflict detected across sources; official/current documents were ranked above archived or internal notes."
        )

    answer = "Based on the retrieved documentation, the most relevant evidence is:\n- " + "\n- ".join(snippet_lines)
    return AnswerResponse(
        answer=answer,
        sources=ordered_sources,
        notes=notes,
        retrieved_chunks=chunks,
    )


def _extract_sources(text: str, available_files: List[str]) -> List[str]:
    """Extract source filenames mentioned in the LLM output."""
    sources: list[str] = []
    # Look in a "Sources:" section
    match = re.search(r"Sources?:\s*\n(.*?)(\n\n|Notes?:|$)", text, re.DOTALL | re.IGNORECASE)
    if match:
        block = match.group(1)
        for line in block.strip().split("\n"):
            line = line.strip().lstrip("-•* ")
            if line:
                # Match against known filenames
                for fn in available_files:
                    if fn.lower() in line.lower():
                        if fn not in sources:
                            sources.append(fn)
                        break
                else:
                    # Accept the line as-is if it looks like a filename
                    cleaned = line.strip()
                    if cleaned and ("." in cleaned or "_" in cleaned):
                        if cleaned not in sources:
                            sources.append(cleaned)
    return sources


def _extract_notes(text: str) -> List[str]:
    """Extract notes from the LLM output."""
    notes: list[str] = []
    match = re.search(r"Notes?:\s*\n(.*)", text, re.DOTALL | re.IGNORECASE)
    if match:
        block = match.group(1).strip()
        for line in block.split("\n"):
            line = line.strip().lstrip("-•* ")
            if line:
                notes.append(line)
    return notes


def _extract_answer_body(text: str) -> str:
    """Extract just the answer portion (before Sources/Notes)."""
    # Remove "Answer:" prefix if present
    body = re.sub(r"^Answer:\s*\n?", "", text, flags=re.IGNORECASE).strip()
    # Cut at Sources: section
    cut = re.search(r"\n\s*Sources?:", body, re.IGNORECASE)
    if cut:
        body = body[: cut.start()].strip()
    return body


class AnswerGenerator:
    """Generate an answer from retrieved context using an LLM."""

    def __init__(
        self,
        model: str = CHAT_MODEL,
        api_key: str = OPENAI_API_KEY,
    ):
        self.model = model
        self.api_key = api_key.strip()
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None

    def generate(
        self,
        question: str,
        chunks: List[RetrievedChunk],
    ) -> AnswerResponse:
        """Run the full generation pipeline with guards."""

        # Pre-generation guard
        if not check_retrieval_confidence(chunks):
            return make_refusal_response()

        # Build context
        context = build_context(chunks)
        if not context.strip():
            return make_refusal_response()

        # Build prompt
        user_msg = USER_PROMPT_TEMPLATE.format(
            question=question,
            context=context,
        )

        if not self.client:
            logger.warning("No OpenAI API key configured, using local extractive answer fallback")
            return validate_answer(_local_answer(question, chunks))

        # Call LLM
        logger.info("Calling %s for answer generation", self.model)
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_msg},
                ],
                temperature=0.1,
                max_tokens=1000,
            )
        except Exception as exc:
            logger.warning("LLM generation failed, using local extractive answer fallback: %s", exc)
            return validate_answer(_local_answer(question, chunks))

        raw_answer = response.choices[0].message.content or ""
        logger.debug("Raw LLM output:\n%s", raw_answer)

        # Parse output
        available_files = list({c.file_name for c in chunks})
        sources = _extract_sources(raw_answer, available_files)
        notes = _extract_notes(raw_answer)
        answer_body = _extract_answer_body(raw_answer)

        # If no sources were extracted from the LLM output, use chunk sources
        if not sources:
            sources = list(dict.fromkeys(c.file_name for c in chunks))

        result = AnswerResponse(
            answer=answer_body,
            sources=sources,
            notes=notes,
            retrieved_chunks=chunks,
        )

        # Post-generation guard
        result = validate_answer(result)

        return result
