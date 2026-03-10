"""Tests for retrieval components."""

import pytest
from app.schemas import RetrievedChunk
from app.retrieval.hybrid_search import merge_results
from app.retrieval.reranker import rerank


class TestHybridMerge:
    def _make_semantic(self, chunk_id, distance, **meta_overrides):
        meta = {
            "file_name": "test.md",
            "source_group": "official",
            "authority_score": 1.0,
            "doc_type": "general",
            "section_title": "",
            "is_archived": False,
            "is_internal_note": False,
            "contains_disclaimer": False,
        }
        meta.update(meta_overrides)
        return {"chunk_id": chunk_id, "text": f"Text for {chunk_id}", "metadata": meta, "distance": distance}

    def _make_bm25(self, chunk_id, score, **meta_overrides):
        meta = {
            "file_name": "test.md",
            "source_group": "official",
            "authority_score": 1.0,
            "doc_type": "general",
            "section_title": "",
            "is_archived": False,
            "is_internal_note": False,
            "contains_disclaimer": False,
        }
        meta.update(meta_overrides)
        return {"chunk_id": chunk_id, "text": f"Text for {chunk_id}", "metadata": meta, "score": score}

    def test_deduplication(self):
        """Same chunk from both sources should appear once."""
        sem = [self._make_semantic("c1", 0.2)]
        bm25 = [self._make_bm25("c1", 5.0)]
        merged = merge_results(sem, bm25)
        assert len(merged) == 1
        # Should have both scores
        assert merged[0].semantic_score > 0
        assert merged[0].keyword_score > 0

    def test_merge_different_chunks(self):
        sem = [self._make_semantic("c1", 0.3)]
        bm25 = [self._make_bm25("c2", 4.0)]
        merged = merge_results(sem, bm25)
        assert len(merged) == 2
        ids = {c.chunk_id for c in merged}
        assert ids == {"c1", "c2"}

    def test_archived_penalty(self):
        official = self._make_semantic("c1", 0.2, authority_score=1.0, is_archived=False)
        archived = self._make_semantic("c2", 0.2, authority_score=0.3, is_archived=True)
        merged = merge_results([official, archived], [])
        scores = {c.chunk_id: c.final_score for c in merged}
        assert scores["c1"] > scores["c2"]

    def test_official_ranks_higher(self):
        official = self._make_semantic("c1", 0.2, authority_score=1.0, source_group="official")
        internal = self._make_semantic("c2", 0.2, authority_score=0.5, source_group="internal", is_internal_note=True)
        merged = merge_results([official, internal], [])
        scores = {c.chunk_id: c.final_score for c in merged}
        assert scores["c1"] > scores["c2"]


class TestReranker:
    def test_term_overlap_boost(self):
        c1 = RetrievedChunk(
            chunk_id="a", file_name="f.md", text="invoices belong to units",
            final_score=0.5, source_group="official", authority_score=1.0,
        )
        c2 = RetrievedChunk(
            chunk_id="b", file_name="f.md", text="project manager approves proposals",
            final_score=0.5, source_group="official", authority_score=1.0,
        )
        result = rerank("invoices units", [c1, c2], top_k=2)
        # c1 should rank higher due to term overlap
        assert result[0].chunk_id == "a"

    def test_top_k_respected(self):
        chunks = [
            RetrievedChunk(
                chunk_id=f"c{i}", file_name="f.md", text=f"text {i}",
                final_score=0.5 - i * 0.01, source_group="official", authority_score=1.0,
            )
            for i in range(10)
        ]
        result = rerank("query", chunks, top_k=3)
        assert len(result) == 3
