"""Tests for document chunking."""

import pytest
from app.schemas import Document, DocumentMeta
from app.ingestion.chunker import chunk_documents
from app.config import CHUNK_SIZE


def _make_doc(content: str, file_name: str = "test.md") -> Document:
    return Document(
        doc_id="test001",
        file_name=file_name,
        file_path=f"/fake/{file_name}",
        content=content,
        metadata=DocumentMeta(
            file_name=file_name,
            file_path=f"/fake/{file_name}",
            source_group="official",
            authority_score=1.0,
        ),
    )


class TestChunking:
    def test_chunks_not_empty(self):
        doc = _make_doc("# Title\n\nSome paragraph content here.\n\n## Section 2\n\nMore text.")
        chunks = chunk_documents([doc])
        assert len(chunks) > 0
        for c in chunks:
            assert len(c.text.strip()) > 0

    def test_metadata_preserved(self):
        doc = _make_doc("# Test\n\nContent here.")
        chunks = chunk_documents([doc])
        for c in chunks:
            assert c.metadata.source_group == "official"
            assert c.metadata.authority_score == 1.0
            assert c.metadata.file_name == "test.md"
            assert c.metadata.doc_id == "test001"

    def test_chunk_index_sequence(self):
        doc = _make_doc("# A\n\nParagraph one.\n\n# B\n\nParagraph two.\n\n# C\n\nParagraph three.")
        chunks = chunk_documents([doc])
        indices = [c.metadata.chunk_index for c in chunks]
        assert indices == list(range(len(chunks)))

    def test_total_chunks_set(self):
        doc = _make_doc("# A\n\nParagraph one.\n\n# B\n\nParagraph two.")
        chunks = chunk_documents([doc])
        for c in chunks:
            assert c.metadata.total_chunks_in_doc == len(chunks)

    def test_large_section_is_split(self):
        # Create content larger than CHUNK_SIZE
        big_content = "# Big Section\n\n" + ("This is a test sentence. " * 200)
        doc = _make_doc(big_content)
        chunks = chunk_documents([doc])
        assert len(chunks) >= 2

    def test_section_title_captured(self):
        doc = _make_doc("# Financial Rules\n\nInvoices belong to units.")
        chunks = chunk_documents([doc])
        titles = [c.metadata.section_title for c in chunks]
        assert any(t and "Financial Rules" in t for t in titles)

    def test_small_doc_single_chunk(self):
        doc = _make_doc("Just a small note.")
        chunks = chunk_documents([doc])
        assert len(chunks) == 1
