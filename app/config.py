"""Central configuration for the RAG assistant."""

import os
from pathlib import Path
from dotenv import load_dotenv

# ── Paths ──────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _read_env_fallback(name: str, default: str = "") -> str:
	"""Read a value from .env manually when standard env loading fails."""
	env_path = BASE_DIR / ".env"
	if not env_path.exists():
		return default

	prefix = f"{name}="
	for line in env_path.read_text(encoding="utf-8-sig").splitlines():
		line = line.strip().lstrip("\ufeff")
		if not line or line.startswith("#"):
			continue
		if line.startswith(prefix):
			return line[len(prefix):].strip().strip('"').strip("'")
	return default

RAW_DOCS_PATH = BASE_DIR / "data" / "raw_docs"
CHROMA_DIR = str(BASE_DIR / "data" / "chroma")
BM25_INDEX_PATH = str(BASE_DIR / "data" / "bm25" / "bm25_index.pkl")
PROCESSED_DIR = BASE_DIR / "data" / "processed"

# ── Models ─────────────────────────────────────────────────────────────
OPENAI_API_KEY = (os.getenv("OPENAI_API_KEY", "") or _read_env_fallback("OPENAI_API_KEY", "")).strip()
EMBEDDING_MODEL = (os.getenv("EMBEDDING_MODEL", "") or _read_env_fallback("EMBEDDING_MODEL", "text-embedding-3-small")).strip() or "text-embedding-3-small"
CHAT_MODEL = (os.getenv("CHAT_MODEL", "") or _read_env_fallback("CHAT_MODEL", "gpt-4o-mini")).strip() or "gpt-4o-mini"

# ── Chunking ───────────────────────────────────────────────────────────
CHUNK_SIZE = 1500          # characters
CHUNK_OVERLAP = 250        # characters
MIN_CHUNK_SIZE = 200       # merge chunks smaller than this

# ── Retrieval ──────────────────────────────────────────────────────────
TOP_K_SEMANTIC = 10
TOP_K_BM25 = 10
TOP_K_FINAL = 5
MIN_RETRIEVAL_CONFIDENCE = 0.30

# ── Scoring weights ───────────────────────────────────────────────────
SEMANTIC_WEIGHT = 0.55
KEYWORD_WEIGHT = 0.25
AUTHORITY_WEIGHT = 0.20

# ── Penalties applied to final_score ───────────────────────────────────
ARCHIVED_PENALTY = 0.15
INTERNAL_PENALTY = 0.10
DISCLAIMER_PENALTY = 0.10

# ── Context building ──────────────────────────────────────────────────
MAX_CONTEXT_CHARS = 6000   # approximate cap for prompt context

# ── Collection name ───────────────────────────────────────────────────
CHROMA_COLLECTION = "rag_chunks"
