"""Tests for generation guards."""

import pytest
from app.schemas import RetrievedChunk, AnswerResponse
from app.generation.guards import (
    check_retrieval_confidence,
    make_refusal_response,
    validate_answer,
    REFUSAL_MESSAGE,
)


class TestRetrievalConfidence:
    def test_no_chunks_fails(self):
        assert check_retrieval_confidence([]) is False

    def test_low_scores_fail(self):
        chunks = [
            RetrievedChunk(
                chunk_id="c1", file_name="f.md", text="text",
                final_score=0.1, source_group="official",
            )
        ]
        assert check_retrieval_confidence(chunks, threshold=0.3) is False

    def test_good_scores_pass(self):
        chunks = [
            RetrievedChunk(
                chunk_id="c1", file_name="f.md", text="text",
                final_score=0.8, source_group="official",
            )
        ]
        assert check_retrieval_confidence(chunks, threshold=0.3) is True


class TestRefusalResponse:
    def test_refusal_content(self):
        resp = make_refusal_response()
        assert "does not contain" in resp.answer.lower()
        assert len(resp.sources) == 0

    def test_refusal_has_note(self):
        resp = make_refusal_response()
        assert len(resp.notes) > 0


class TestValidateAnswer:
    def test_no_sources_adds_caveat(self):
        resp = AnswerResponse(answer="Some answer", sources=[], notes=[])
        validated = validate_answer(resp)
        assert any("sources" in n.lower() for n in validated.notes)

    def test_with_sources_no_caveat(self):
        resp = AnswerResponse(answer="Some answer", sources=["file.md"], notes=[])
        validated = validate_answer(resp)
        assert len(validated.notes) == 0

    def test_refusal_not_flagged(self):
        resp = AnswerResponse(answer=REFUSAL_MESSAGE, sources=[], notes=[])
        validated = validate_answer(resp)
        # Refusal answer without sources should NOT get the "no sources" caveat
        assert not any("sources" in n.lower() for n in validated.notes)
