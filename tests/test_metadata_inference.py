"""Tests for metadata inference logic."""

import pytest
from pathlib import Path, PurePosixPath
from unittest.mock import patch

from app.ingestion.metadata_inference import infer_metadata


def _fake_path(name: str) -> Path:
    """Create a Path-like object with the given filename."""
    p = Path(f"/fake/docs/{name}")
    return p


class TestFilenameHeuristics:
    def test_archived_file(self):
        meta = infer_metadata(_fake_path("archived_specs_2019.md"), "Some content here")
        assert meta.is_archived is True
        assert meta.source_group == "archived"
        assert meta.authority_score <= 0.4

    def test_historical_file(self):
        meta = infer_metadata(_fake_path("historical_changes.md"), "Some content here")
        assert meta.is_historical is True
        assert meta.source_group == "historical"

    def test_internal_notes_file(self):
        meta = infer_metadata(_fake_path("engeneering_notes.txt"), "Some content here")
        assert meta.is_internal_note is True
        assert meta.authority_score < 1.0

    def test_slack_dump_file(self):
        meta = infer_metadata(_fake_path("engeneering_slack_dump.txt"), "Some content here")
        assert meta.is_internal_note is True
        assert meta.source_group == "internal"

    def test_rules_file(self):
        meta = infer_metadata(
            _fake_path("finance_rules.txt"),
            "Invoices belong to units. Financial administration always occurs on units.",
        )
        assert meta.is_official_assumed is True
        assert meta.source_group == "official"
        assert meta.authority_score >= 0.9

    def test_matrix_file(self):
        meta = infer_metadata(
            _fake_path("permission_matrix.txt"),
            "Only approved invoices may be sent. Financial administration rules.",
        )
        assert meta.source_group == "official"
        assert meta.authority_score >= 0.9


class TestContentDisclaimers:
    def test_disclaimer_detected(self):
        content = "Do not treat this document as official specification. Just notes."
        meta = infer_metadata(_fake_path("some_doc.md"), content)
        assert meta.contains_disclaimer is True
        assert meta.is_internal_note is True  # disclaimer → treated as internal

    def test_archived_disclaimer(self):
        content = "ARCHIVED DOCUMENT — Do not rely on this specification for current system behavior."
        meta = infer_metadata(_fake_path("archived_specs.md"), content)
        assert meta.contains_disclaimer is True
        assert meta.is_archived is True

    def test_no_disclaimer(self):
        content = "Financial administration always occurs on units, not on blocks."
        meta = infer_metadata(_fake_path("finance_rules.txt"), content)
        assert meta.contains_disclaimer is False


class TestAuthorityScoreOrdering:
    def test_official_higher_than_internal(self):
        official = infer_metadata(
            _fake_path("finance_rules.txt"),
            "Invoices belong to units. Financial administration.",
        )
        internal = infer_metadata(
            _fake_path("engeneering_notes.txt"),
            "Do not treat this document as official specification.",
        )
        assert official.authority_score > internal.authority_score

    def test_internal_higher_than_archived(self):
        internal = infer_metadata(_fake_path("engeneering_notes.txt"), "Some notes here")
        archived = infer_metadata(_fake_path("archived_specs.md"), "Old stuff")
        assert internal.authority_score >= archived.authority_score
