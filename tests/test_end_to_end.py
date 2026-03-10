"""End-to-end integration test (requires indexed data + OpenAI key)."""

import pytest
import os
import sys
from pathlib import Path

# Skip if no API key or no index
pytestmark = pytest.mark.skipif(
    not os.getenv("OPENAI_API_KEY"),
    reason="OPENAI_API_KEY not set – skipping integration tests",
)


def _index_exists() -> bool:
    base = Path(__file__).resolve().parent.parent
    chroma = base / "data" / "chroma"
    bm25 = base / "data" / "bm25" / "bm25_index.pkl"
    return chroma.is_dir() and bm25.exists()


@pytest.mark.skipif(not _index_exists(), reason="Index not built – run ingest first")
class TestEndToEnd:
    @pytest.fixture(scope="class")
    def pipeline_and_generator(self):
        from app.retrieval.retrieval_pipeline import RetrievalPipeline
        from app.generation.answer_generator import AnswerGenerator
        return RetrievalPipeline(), AnswerGenerator()

    def test_in_scope_question(self, pipeline_and_generator):
        pipeline, generator = pipeline_and_generator
        chunks = pipeline.retrieve("Can invoices exist on blocks?")
        result = generator.generate("Can invoices exist on blocks?", chunks)
        assert result.answer
        assert len(result.sources) > 0
        # Should not refuse
        assert "does not contain" not in result.answer.lower()

    def test_out_of_scope_question(self, pipeline_and_generator):
        pipeline, generator = pipeline_and_generator
        chunks = pipeline.retrieve("Does the platform integrate with Stripe?")
        result = generator.generate("Does the platform integrate with Stripe?", chunks)
        # Should refuse or indicate information is not available
        answer_lower = result.answer.lower()
        assert (
            "does not contain" in answer_lower
            or "does not mention" in answer_lower
            or "not available" in answer_lower
            or "no information" in answer_lower
            or "not mentioned" in answer_lower
        )

    def test_answer_has_sources(self, pipeline_and_generator):
        pipeline, generator = pipeline_and_generator
        chunks = pipeline.retrieve("What are addendums used for?")
        result = generator.generate("What are addendums used for?", chunks)
        assert len(result.sources) > 0
