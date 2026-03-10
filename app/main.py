"""FastAPI application – minimal API for the RAG assistant."""

from __future__ import annotations

import logging
import asyncio
import os
import shutil
import time
import queue
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from app.schemas import (
    QuestionRequest, AnswerResponse, 
    HistoryListResponse, HistoryDetail, DocumentInfo, 
    IndexStatus, IngestRequest, IngestProgressEvent
)
from app.retrieval.retrieval_pipeline import RetrievalPipeline
from app.generation.answer_generator import AnswerGenerator
from app.history import HistoryStore
from app.ingestion_runner import start_ingestion_background, progress_queue, ProgressEvent
from app.retrieval.vector_store import VectorStore
from app.config import CHROMA_DIR, BM25_INDEX_PATH

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(name)-30s  %(levelname)-7s  %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="RAG Documentation Assistant",
    description="Ask questions grounded in internal documentation.",
    version="1.0.0",
)

# Allow CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For development; restrict to specific domains in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Lazy-loaded singletons
_pipeline: RetrievalPipeline | None = None
_generator: AnswerGenerator | None = None
_history_store: HistoryStore | None = None


def _get_pipeline(force_reload: bool = False) -> RetrievalPipeline:
    global _pipeline
    if _pipeline is None or force_reload:
        _pipeline = RetrievalPipeline()
    return _pipeline


def _get_generator(force_reload: bool = False) -> AnswerGenerator:
    global _generator
    if _generator is None or force_reload:
        _generator = AnswerGenerator()
    return _generator

def _get_history() -> HistoryStore:
    global _history_store
    if _history_store is None:
        _history_store = HistoryStore()
    return _history_store


def reset_singletons():
    """Forces the pipeline to reload indices on next request."""
    logger.info("Resetting singletons to pick up new indices.")
    global _pipeline, _generator
    _pipeline = None
    _generator = None



@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AnswerResponse)
def ask(req: QuestionRequest):
    """Answer a question using the RAG pipeline."""
    logger.info("Question: %s", req.question)

    try:
        pipeline = _get_pipeline()
        generator = _get_generator()
        history_store = _get_history()

        chunks = pipeline.retrieve(req.question)
        result = generator.generate(req.question, chunks)

        history_id = history_store.save(req.question, result)
        result.history_id = history_id

        logger.info("Answer length: %d chars, sources: %s, history: %s", 
                    len(result.answer), result.sources, history_id)
        return result
    except Exception as e:
        logger.exception("Error processing question")
        return JSONResponse(
            status_code=500,
            content={"error": str(e)},
        )

# ── Documents & Indexing ──────────────────────────────────────────────────

@app.get("/documents", response_model=list[DocumentInfo])
def get_documents():
    """Get a list of indexed documents from metadata."""
    try:
        vs = VectorStore()
        col = vs.collection.get(include=["metadatas"])
        if not col or not col["metadatas"]:
            return []
        
        # Deduplicate to find unique files
        docs_map = {}
        for meta in col["metadatas"]:
            if not meta: continue
            fname = meta.get("file_name")
            if not fname: continue
                
            if fname not in docs_map:
                docs_map[fname] = DocumentInfo(
                    file_name=fname,
                    source_group=meta.get("source_group", "unknown"),
                    authority_label=meta.get("authority_label", "medium"),
                    authority_score=float(meta.get("authority_score", 0.5)),
                    chunk_count=1,
                    is_archived=meta.get("is_archived", False) == True,
                    is_internal_note=meta.get("is_internal_note", False) == True,
                    contains_disclaimer=meta.get("contains_disclaimer", False) == True
                )
            else:
                docs_map[fname].chunk_count += 1
                
        return list(docs_map.values())
    except Exception as e:
        logger.error(f"Error fetching documents: {e}")
        return []

@app.get("/documents/status", response_model=IndexStatus)
def get_index_status():
    """Get statistics about the current index."""
    try:
        # Check BM25 file
        bm25_path = Path(BM25_INDEX_PATH)
        bm25_exists = bm25_path.exists()
        last_indexed = datetime.fromtimestamp(bm25_path.stat().st_mtime).isoformat() if bm25_exists else None
        
        # Check ChromaDB
        vs = VectorStore()
        count = vs.collection.count()
        
        # Determine source groups
        groups = {}
        docs = get_documents() # Reuse the deduplication logic
        for d in docs:
            groups[d.source_group] = groups.get(d.source_group, 0) + 1
            
        return IndexStatus(
            document_count=len(docs),
            chunk_count=count,
            indexed=count > 0 and bm25_exists,
            last_indexed=last_indexed,
            groups=groups
        )
    except Exception as e:
        logger.error(f"Error fetching index status: {e}")
        return IndexStatus(document_count=0, chunk_count=0, indexed=False)

@app.post("/documents/ingest")
def start_ingestion(req: IngestRequest = None):
    """Start the ingestion pipeline in the background."""
    docs_dir = req.docs_dir if req else None
    
    # We clear the queue if there's any stale info
    while not progress_queue.empty():
        try:
            progress_queue.get_nowait()
        except asyncio.QueueEmpty:
            break
            
    success = start_ingestion_background(docs_dir)
    if not success:
        return {"status": "already_running"}
    return {"status": "started"}

@app.post("/documents/rebuild")
def force_rebuild(req: IngestRequest = None):
    """Clear everything and completely rebuild."""
    logger.warning("Clearing complete index for rebuild")
    try:
        # 1. Clear ChromaDB
        chroma_path = Path(CHROMA_DIR)
        if chroma_path.exists():
            shutil.rmtree(chroma_path, ignore_errors=True)
            
        # 2. Clear BM25
        bm25_path = Path(BM25_INDEX_PATH)
        if bm25_path.exists():
            bm25_path.unlink(missing_ok=True)
            
        # 3. Clear singletons
        reset_singletons()
        
        # 4. Start ingestion
        docs_dir = req.docs_dir if req else None
        success = start_ingestion_background(docs_dir)
        return {"status": "started", "cleared": True}
        
    except Exception as e:
        logger.exception("Error rebuilding")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/{filename}/content")
def get_document_content(filename: str):
    """Return the raw text content of a document file."""
    from app.config import RAW_DOCS_PATH
    safe_name = Path(filename).name  # strip any path traversal
    file_path = RAW_DOCS_PATH / safe_name
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        content = file_path.read_text(encoding="utf-8", errors="replace")
        return {"file_name": safe_name, "content": content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/documents/ingest/progress")
async def get_ingestion_progress(request: Request):
    """SSE endpoint for streaming ingestion progress."""
    async def event_generator() -> AsyncGenerator[dict, None]:
        while True:
            if await request.is_disconnected():
                break
                
            try:
                # Use thread-safe blocking non-blocking
                event: ProgressEvent = progress_queue.get(timeout=0.1)
                
                # yield SSE format
                yield {
                    "event": "message",
                    "data": IngestProgressEvent(
                        step=event.step,
                        detail=event.detail,
                        progress=event.progress
                    ).model_dump_json()
                }
                
                if event.is_complete or event.is_error:
                    # Reset singletons fully to pick up the newly built database files!
                    reset_singletons()
                    break
                    
            except queue.Empty:
                # No messages right now
                await asyncio.sleep(0.1)
                continue
                
    return EventSourceResponse(event_generator())


# ── History ───────────────────────────────────────────────────────────────

@app.get("/history", response_model=HistoryListResponse)
def list_history(
    limit: int = 20, 
    offset: int = 0, 
    search: str = "",
    filter: str = "all",
    source: str = ""
):
    try:
        store = _get_history()
        items, total = store.list(limit=limit, offset=offset, search=search, filter_type=filter, source=source)
        return HistoryListResponse(items=items, total=total)
    except Exception as e:
        logger.exception("Failed to fetch history")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history/{item_id}", response_model=HistoryDetail)
def get_history_item(item_id: str):
    store = _get_history()
    item = store.get(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.patch("/history/{item_id}/pin")
def toggle_history_pin(item_id: str, is_pinned: bool):
    store = _get_history()
    success = store.toggle_pin(item_id, is_pinned)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "success"}

@app.delete("/history/{item_id}")
def delete_history_item(item_id: str):
    store = _get_history()
    success = store.delete(item_id)
    if not success:
        raise HTTPException(status_code=404, detail="Item not found")
    return {"status": "success"}
