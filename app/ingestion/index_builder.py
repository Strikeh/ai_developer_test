"""Orchestrate the full ingestion pipeline: load → chunk → embed → index."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import List

from app.config import RAW_DOCS_PATH
from app.schemas import Chunk
from app.ingestion.loader import load_documents
from app.ingestion.chunker import chunk_documents
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_store import BM25Store
from app.retrieval.embedder import Embedder

logger = logging.getLogger(__name__)


def copy_source_docs(src: str | Path, dst: str | Path = RAW_DOCS_PATH) -> None:
    """Copy source documents into the data/raw_docs folder."""
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    count = 0
    for f in sorted(src.iterdir()):
        if f.is_file():
            shutil.copy2(f, dst / f.name)
            count += 1
    logger.info("Copied %d files from %s → %s", count, src, dst)


def run_ingestion(docs_dir: str | Path | None = None) -> List[Chunk]:
    """Full ingestion: load docs, chunk, embed, store in Chroma + BM25.

    Returns the list of Chunk objects that were indexed.
    """
    docs_dir = Path(docs_dir) if docs_dir else RAW_DOCS_PATH

    # 1. Load documents
    logger.info("=" * 60)
    logger.info("STEP 1: Loading documents from %s", docs_dir)
    documents = load_documents(docs_dir)

    # Log metadata distribution
    groups = {}
    for d in documents:
        g = d.metadata.source_group
        groups[g] = groups.get(g, 0) + 1
    logger.info("Metadata distribution: %s", groups)

    # 2. Chunk documents
    logger.info("=" * 60)
    logger.info("STEP 2: Chunking %d documents", len(documents))
    chunks = chunk_documents(documents)

    # 3. Generate embeddings & store in Chroma
    logger.info("=" * 60)
    logger.info("STEP 3: Embedding %d chunks", len(chunks))
    embedder = Embedder()
    texts = [c.text for c in chunks]
    embeddings = embedder.embed_texts(texts)
    logger.info("Generated %d embeddings", len(embeddings))

    vs = VectorStore()
    vs.upsert_chunks(chunks, embeddings)
    logger.info("Stored chunks in ChromaDB")

    # 4. Build BM25 index
    logger.info("=" * 60)
    logger.info("STEP 4: Building BM25 index")
    bm25 = BM25Store()
    bm25.build_index(chunks)
    bm25.save()
    logger.info("BM25 index saved")

    # Summary
    logger.info("=" * 60)
    logger.info("INGESTION COMPLETE")
    logger.info("  Documents : %d", len(documents))
    logger.info("  Chunks    : %d", len(chunks))
    logger.info("  Embeddings: %d", len(embeddings))
    logger.info("  Groups    : %s", groups)
    archived = sum(1 for d in documents if d.metadata.is_archived)
    internal = sum(1 for d in documents if d.metadata.is_internal_note)
    logger.info("  Archived  : %d", archived)
    logger.info("  Internal  : %d", internal)

    return chunks
