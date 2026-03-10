"""ChromaDB vector store wrapper."""

from __future__ import annotations

import logging
from typing import List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.config import CHROMA_DIR, CHROMA_COLLECTION
from app.schemas import Chunk

logger = logging.getLogger(__name__)


class VectorStore:
    """Persistent ChromaDB-backed vector store for chunks."""

    def __init__(self, persist_dir: str = CHROMA_DIR, collection_name: str = CHROMA_COLLECTION):
        self.client = chromadb.PersistentClient(
            path=persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info(
            "ChromaDB collection '%s' – %d existing records",
            collection_name,
            self.collection.count(),
        )

    # ── upsert ─────────────────────────────────────────────────────────
    def upsert_chunks(
        self,
        chunks: List[Chunk],
        embeddings: List[List[float]],
    ) -> None:
        """Store chunks with their embeddings and metadata."""
        ids = [c.chunk_id for c in chunks]
        documents = [c.text for c in chunks]
        metadatas = [
            {
                "file_name": c.metadata.file_name,
                "doc_id": c.metadata.doc_id,
                "source_group": c.metadata.source_group,
                "authority_score": c.metadata.authority_score,
                "doc_type": c.metadata.doc_type,
                "section_title": c.metadata.section_title or "",
                "chunk_index": c.metadata.chunk_index,
                "is_archived": c.metadata.is_archived,
                "is_internal_note": c.metadata.is_internal_note,
                "contains_disclaimer": c.metadata.contains_disclaimer,
            }
            for c in chunks
        ]

        # Chroma has a batch-size limit; upsert in slices
        batch = 500
        for i in range(0, len(ids), batch):
            self.collection.upsert(
                ids=ids[i : i + batch],
                documents=documents[i : i + batch],
                embeddings=embeddings[i : i + batch],
                metadatas=metadatas[i : i + batch],
            )

        logger.info("Upserted %d chunks into ChromaDB", len(ids))

    # ── query ──────────────────────────────────────────────────────────
    def query(
        self,
        query_embedding: List[float],
        top_k: int = 10,
        where: Optional[dict] = None,
    ) -> list[dict]:
        """Return top-k results as list of dicts with id, text, metadata, distance."""
        kwargs: dict = dict(
            query_embeddings=[query_embedding],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )
        if where:
            kwargs["where"] = where

        results = self.collection.query(**kwargs)

        items: list[dict] = []
        for idx in range(len(results["ids"][0])):
            items.append(
                {
                    "chunk_id": results["ids"][0][idx],
                    "text": results["documents"][0][idx],
                    "metadata": results["metadatas"][0][idx],
                    "distance": results["distances"][0][idx],
                }
            )
        return items

    # ── reset ──────────────────────────────────────────────────────────
    def reset(self) -> None:
        """Delete and recreate the collection."""
        self.client.delete_collection(self.collection.name)
        self.collection = self.client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
        logger.info("Collection reset")
