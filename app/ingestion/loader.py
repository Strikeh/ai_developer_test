"""Load raw document files from a directory."""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import List

from app.schemas import Document, DocumentMeta
from app.ingestion.metadata_inference import infer_metadata
from app.ingestion.normalizer import normalize_text

logger = logging.getLogger(__name__)

# Extensions we consider as text
TEXT_EXTENSIONS = {".md", ".txt", ".csv", ".json", ".yaml", ".yml", ".rst", ""}

# Binary-like extensions to skip
SKIP_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".zip", ".exe", ".bin"}


def _is_text_file(path: Path) -> bool:
    """Decide whether a file should be read as text."""
    suffix = path.suffix.lower()
    if suffix in SKIP_EXTENSIONS:
        return False
    if suffix in TEXT_EXTENSIONS:
        return True
    # Files without extension – try to read (like supplier_workflow)
    if suffix == "":
        return True
    # Unknown extension – attempt read
    return True


def _read_text(path: Path) -> str | None:
    """Read a file as UTF-8 with latin-1 fallback."""
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return path.read_text(encoding=encoding)
        except (UnicodeDecodeError, ValueError):
            continue
    logger.warning("Could not decode %s – skipping", path.name)
    return None


def _make_doc_id(path: Path) -> str:
    return hashlib.md5(str(path.resolve()).encode()).hexdigest()[:12]


def load_documents(docs_dir: str | Path) -> List[Document]:
    """Scan *docs_dir* and return a list of Document objects.

    Each document has normalised content and inferred metadata.
    """
    docs_dir = Path(docs_dir)
    if not docs_dir.is_dir():
        raise FileNotFoundError(f"Documents directory not found: {docs_dir}")

    documents: List[Document] = []

    for path in sorted(docs_dir.iterdir()):
        if path.is_dir():
            continue
        if not _is_text_file(path):
            logger.info("Skipping non-text file: %s", path.name)
            continue

        raw = _read_text(path)
        if raw is None:
            continue

        content = normalize_text(raw)
        if not content.strip():
            logger.warning("Empty after normalisation: %s", path.name)
            continue

        doc_id = _make_doc_id(path)
        meta = infer_metadata(path, content)

        doc = Document(
            doc_id=doc_id,
            file_name=path.name,
            file_path=str(path.resolve()),
            content=content,
            metadata=meta,
        )
        documents.append(doc)
        logger.info(
            "Loaded %-35s  group=%-12s authority=%.2f",
            path.name,
            meta.source_group,
            meta.authority_score,
        )

    logger.info("Total documents loaded: %d", len(documents))
    return documents
