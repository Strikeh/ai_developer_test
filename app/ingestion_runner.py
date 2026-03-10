"""Wrapper for the ingestion pipeline to support progress streaming (SSE)."""

import threading
import queue
import logging
from typing import Callable, Optional
from pathlib import Path
from dataclasses import dataclass

from app.ingestion.index_builder import copy_source_docs
from app.ingestion.loader import load_documents
from app.ingestion.chunker import chunk_documents
from app.retrieval.embedder import Embedder
from app.retrieval.vector_store import VectorStore
from app.retrieval.bm25_store import BM25Store
from app.config import RAW_DOCS_PATH

logger = logging.getLogger(__name__)

# Global queue to broadcast ingestion progress events
progress_queue = queue.Queue()


@dataclass
class ProgressEvent:
    step: str
    detail: str
    progress: float
    is_complete: bool = False
    is_error: bool = False


class IngestionProgressTracker:
    def __init__(self, broadcast_queue: queue.Queue):
        self.queue = broadcast_queue

    def emit(self, step: str, detail: str, progress: float, is_complete: bool = False, is_error: bool = False):
        event = ProgressEvent(
            step=step,
            detail=detail,
            progress=max(0.0, min(1.0, progress)),
            is_complete=is_complete,
            is_error=is_error
        )
        self.queue.put(event)


def _run_ingestion_with_progress(docs_dir: Optional[str | Path], tracker: IngestionProgressTracker):
    """Executes the ingestion pipeline step by step, emitting progress."""
    try:
        docs_dir = Path(docs_dir) if docs_dir else RAW_DOCS_PATH

        tracker.emit("Reading files", f"Loading documents from {docs_dir}", 0.1)
        documents = load_documents(docs_dir)
        num_docs = len(documents)
        if num_docs == 0:
            tracker.emit("Complete", "No documents found to index.", 1.0, is_complete=True)
            return

        tracker.emit("Chunking documents", f"Chunking {num_docs} documents", 0.3)
        chunks = chunk_documents(documents)
        num_chunks = len(chunks)

        tracker.emit("Generating embeddings", f"Embedding {num_chunks} chunks", 0.5)
        embedder = Embedder()
        texts = [c.text for c in chunks]
        embeddings = embedder.embed_texts(texts)

        tracker.emit("Storing vectors", "Saving to ChromaDB", 0.7)
        vs = VectorStore()
        # Ensure we start fresh if rebuilding
        # In a full app, we might delete the collection first, handled by the caller or here.
        vs.upsert_chunks(chunks, embeddings)

        tracker.emit("Building search index", "Building BM25 keyword index", 0.9)
        bm25 = BM25Store()
        bm25.build_index(chunks)
        bm25.save()

        tracker.emit("Complete", f"Successfully indexed {num_docs} documents and {num_chunks} chunks.", 1.0, is_complete=True)
        
    except Exception as e:
        logger.exception("Ingestion failed")
        tracker.emit("Error", str(e), 1.0, is_complete=True, is_error=True)


def start_ingestion_background(docs_dir: Optional[str | Path] = None) -> bool:
    """Starts ingestion in a background thread."""
    if is_ingestion_running():
        return False
        
    # Create thread
    tracker = IngestionProgressTracker(progress_queue)
    thread = threading.Thread(
        target=_run_ingestion_with_progress, 
        args=(docs_dir, tracker),
        daemon=True
    )
    thread.start()
    return True


def is_ingestion_running() -> bool:
    """Check if an ingestion thread is currently active."""
    for thread in threading.enumerate():
        if thread.name == "IngestionThread" and thread.is_alive():
            return True
        # For our simple approach, checking if there's any active non-daemon background work 
        # or checking via a lock might be better, but typically we can trust the queue/state.
    return False

