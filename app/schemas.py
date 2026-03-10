"""Pydantic models used across the RAG pipeline."""

from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional


# ── Document (output of ingestion) ────────────────────────────────────
class DocumentMeta(BaseModel):
    file_name: str
    file_path: str
    source_group: str = "unknown"           # official / internal / archived / historical
    doc_type: str = "general"               # rules / matrix / workflow / model / overview / notes / slack / specs
    authority_label: str = "medium"          # very_high / high / medium / low / very_low
    authority_score: float = 0.5
    freshness: str = "current_assumed"       # current_assumed / historical / archived
    is_archived: bool = False
    is_historical: bool = False
    is_internal_note: bool = False
    is_official_assumed: bool = False
    contains_disclaimer: bool = False
    disclaimer_type: Optional[str] = None


class Document(BaseModel):
    doc_id: str
    file_name: str
    file_path: str
    content: str
    metadata: DocumentMeta


# ── Chunk (output of chunking) ────────────────────────────────────────
class ChunkMeta(BaseModel):
    file_name: str
    doc_id: str
    section_title: Optional[str] = None
    chunk_index: int = 0
    total_chunks_in_doc: int = 1
    char_start: int = 0
    char_end: int = 0
    source_group: str = "unknown"
    authority_score: float = 0.5
    doc_type: str = "general"
    is_archived: bool = False
    is_internal_note: bool = False
    contains_disclaimer: bool = False


class Chunk(BaseModel):
    chunk_id: str
    doc_id: str
    file_name: str
    text: str
    metadata: ChunkMeta


# ── Retrieved chunk (output of retrieval) ─────────────────────────────
class RetrievedChunk(BaseModel):
    chunk_id: str
    file_name: str
    text: str
    semantic_score: float = 0.0
    keyword_score: float = 0.0
    authority_score: float = 0.5
    final_score: float = 0.0
    source_group: str = "unknown"
    section_title: Optional[str] = None


# ── Answer (final output) ─────────────────────────────────────────────
class AnswerResponse(BaseModel):
    answer: str
    sources: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    retrieved_chunks: list[RetrievedChunk] = Field(default_factory=list)
    history_id: Optional[str] = None


# ── API request ────────────────────────────────────────────────────────
class QuestionRequest(BaseModel):
    question: str


# ── History ────────────────────────────────────────────────────────────
class HistoryItem(BaseModel):
    id: str
    question: str
    answer_preview: str
    sources: list[str]
    created_at: str
    is_pinned: bool = False
    confidence: str = "unknown"

class HistoryDetail(BaseModel):
    id: str
    question: str
    answer: str
    sources: list[str]
    notes: list[str]
    retrieved_chunks: list[RetrievedChunk]
    created_at: str
    is_pinned: bool = False
    confidence: str = "unknown"

class HistoryListResponse(BaseModel):
    items: list[HistoryItem]
    total: int


# ── Document & Index Status ────────────────────────────────────────────
class DocumentInfo(BaseModel):
    file_name: str
    source_group: str
    authority_label: str
    authority_score: float
    chunk_count: int
    is_archived: bool
    is_internal_note: bool
    contains_disclaimer: bool

class IndexStatus(BaseModel):
    document_count: int
    chunk_count: int
    indexed: bool
    last_indexed: Optional[str] = None
    groups: dict[str, int] = Field(default_factory=dict)

class IngestRequest(BaseModel):
    docs_dir: Optional[str] = None

class IngestProgressEvent(BaseModel):
    step: str
    detail: str
    progress: float

