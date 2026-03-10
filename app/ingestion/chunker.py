"""Structure-aware document chunking with overlap."""

from __future__ import annotations

import re
import logging
from typing import List

from app.schemas import Document, Chunk, ChunkMeta
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, MIN_CHUNK_SIZE

logger = logging.getLogger(__name__)

_HEADING_RE = re.compile(r"^(#{1,4})\s+(.+)", re.MULTILINE)


def _split_by_headings(text: str) -> list[tuple[str | None, str]]:
    """Split text into (section_title, section_body) pairs.

    Falls back to paragraph-based splitting when no headings exist.
    """
    matches = list(_HEADING_RE.finditer(text))
    if not matches:
        # No headings – split on double newline
        paragraphs = re.split(r"\n{2,}", text)
        return [(None, p.strip()) for p in paragraphs if p.strip()]

    sections: list[tuple[str | None, str]] = []

    # Text before first heading
    preamble = text[: matches[0].start()].strip()
    if preamble:
        sections.append((None, preamble))

    for i, m in enumerate(matches):
        title = m.group(2).strip()
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        body = text[start:end].strip()
        if body:
            sections.append((title, body))
        elif title:
            sections.append((title, title))  # heading-only section

    return sections


def _merge_small_sections(
    sections: list[tuple[str | None, str]],
    min_size: int = MIN_CHUNK_SIZE,
) -> list[tuple[str | None, str]]:
    """Merge consecutive tiny sections into their neighbor."""
    if not sections:
        return sections

    merged: list[tuple[str | None, str]] = []
    buffer_title, buffer_text = sections[0]

    for title, text in sections[1:]:
        if len(buffer_text) < min_size:
            # merge into buffer
            combined_title = buffer_title or title
            buffer_text = buffer_text + "\n\n" + text
            buffer_title = combined_title
        else:
            merged.append((buffer_title, buffer_text))
            buffer_title, buffer_text = title, text

    merged.append((buffer_title, buffer_text))
    return merged


def _split_large_section(
    text: str,
    max_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """Split a large block of text into overlapping character chunks."""
    if len(text) <= max_size:
        return [text]

    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + max_size

        # Try to break at a newline or sentence boundary
        if end < len(text):
            # Look for a newline in the last 20% of the chunk
            search_start = max(start + int(max_size * 0.8), start)
            nl = text.rfind("\n", search_start, end)
            if nl > start:
                end = nl + 1

        chunks.append(text[start:end].strip())
        start = end - overlap

    return chunks


def chunk_documents(documents: List[Document]) -> List[Chunk]:
    """Convert a list of Documents into retrieval-ready Chunks."""
    all_chunks: List[Chunk] = []

    for doc in documents:
        sections = _split_by_headings(doc.content)
        sections = _merge_small_sections(sections)

        doc_chunks: list[Chunk] = []
        char_offset = 0

        for section_title, section_text in sections:
            sub_texts = _split_large_section(section_text)

            for sub in sub_texts:
                # Find position in original content
                pos = doc.content.find(sub[:60], char_offset)
                if pos == -1:
                    pos = char_offset
                char_start = pos
                char_end = char_start + len(sub)

                chunk_index = len(doc_chunks)

                chunk = Chunk(
                    chunk_id=f"{doc.doc_id}_{chunk_index:03d}",
                    doc_id=doc.doc_id,
                    file_name=doc.file_name,
                    text=sub,
                    metadata=ChunkMeta(
                        file_name=doc.file_name,
                        doc_id=doc.doc_id,
                        section_title=section_title,
                        chunk_index=chunk_index,
                        char_start=char_start,
                        char_end=char_end,
                        source_group=doc.metadata.source_group,
                        authority_score=doc.metadata.authority_score,
                        doc_type=doc.metadata.doc_type,
                        is_archived=doc.metadata.is_archived,
                        is_internal_note=doc.metadata.is_internal_note,
                        contains_disclaimer=doc.metadata.contains_disclaimer,
                    ),
                )
                doc_chunks.append(chunk)
                char_offset = char_end

        # Back-fill total_chunks_in_doc
        total = len(doc_chunks)
        for c in doc_chunks:
            c.metadata.total_chunks_in_doc = total

        all_chunks.extend(doc_chunks)
        logger.info(
            "Chunked %-35s → %d chunks", doc.file_name, total,
        )

    logger.info("Total chunks: %d", len(all_chunks))
    return all_chunks
