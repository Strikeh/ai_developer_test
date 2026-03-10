"""Full retrieval pipeline: query → semantic + BM25 → hybrid → rerank → top-k."""

from __future__ import annotations

import logging
from typing import List

from app.config import TOP_K_SEMANTIC, TOP_K_BM25, TOP_K_FINAL
from app.schemas import RetrievedChunk
from app.retrieval.embedder import Embedder
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_store import BM25Store
from app.retrieval.hybrid_search import merge_results
from app.retrieval.reranker import rerank

logger = logging.getLogger(__name__)


class RetrievalPipeline:
    """End-to-end retrieval: embed query → vector + BM25 → merge → rerank."""

    def __init__(
        self,
        embedder: Embedder | None = None,
        vector_store: VectorStore | None = None,
        bm25_store: BM25Store | None = None,
    ):
        self.embedder = embedder or Embedder()
        self.vector_store = vector_store or VectorStore()
        self.bm25 = bm25_store or BM25Store()
        # Ensure BM25 index is loaded
        if self.bm25.bm25 is None:
            self.bm25.load()

    def retrieve(
        self,
        question: str,
        top_k_semantic: int = TOP_K_SEMANTIC,
        top_k_bm25: int = TOP_K_BM25,
        top_k_final: int = TOP_K_FINAL,
    ) -> List[RetrievedChunk]:
        """Return the best chunks for a given question."""

        # 1. Embed query
        q_emb = self.embedder.embed_query(question)

        # 2. Semantic search
        sem_results = self.vector_store.query(q_emb, top_k=top_k_semantic)
        logger.info("Semantic search returned %d results", len(sem_results))

        # 3. BM25 keyword search
        bm25_results = self.bm25.query(question, top_k=top_k_bm25)
        logger.info("BM25 search returned %d results", len(bm25_results))

        # 4. Hybrid merge
        merged = merge_results(sem_results, bm25_results)
        logger.info("Hybrid merge: %d unique candidates", len(merged))

        # 5. Rerank
        top_chunks = rerank(question, merged, top_k=top_k_final)

        # Log top results
        for i, c in enumerate(top_chunks):
            logger.info(
                "  #%d  score=%.3f  file=%-30s  group=%-10s  section=%s",
                i + 1,
                c.final_score,
                c.file_name,
                c.source_group,
                c.section_title or "(none)",
            )

        return top_chunks
