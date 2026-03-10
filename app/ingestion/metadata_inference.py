"""Infer metadata for a document based on its filename and content."""

from __future__ import annotations

import re
from pathlib import Path

from app.schemas import DocumentMeta
from app.constants import (
    DISCLAIMER_PHRASES,
    FILENAME_ARCHIVED_KEYWORDS,
    FILENAME_HISTORICAL_KEYWORDS,
    FILENAME_INTERNAL_KEYWORDS,
    FILENAME_OFFICIAL_KEYWORDS,
    OFFICIAL_CONTENT_SIGNALS,
)


def _name_lower(path: Path) -> str:
    return path.stem.lower()


def _detect_disclaimer(content: str) -> tuple[bool, str | None]:
    """Return (has_disclaimer, disclaimer_type) by scanning content."""
    lower = content.lower()
    for phrase in DISCLAIMER_PHRASES:
        if phrase in lower:
            return True, phrase
    return False, None


def _count_official_signals(content: str) -> int:
    lower = content.lower()
    return sum(1 for sig in OFFICIAL_CONTENT_SIGNALS if sig in lower)


def infer_metadata(path: Path, content: str) -> DocumentMeta:
    """Build a DocumentMeta from filename heuristics + content inspection."""
    name = _name_lower(path)

    # ── Flags from filename ────────────────────────────────────────────
    is_archived = any(kw in name for kw in FILENAME_ARCHIVED_KEYWORDS)
    is_historical = any(kw in name for kw in FILENAME_HISTORICAL_KEYWORDS)
    is_internal = any(kw in name for kw in FILENAME_INTERNAL_KEYWORDS)
    is_official = any(kw in name for kw in FILENAME_OFFICIAL_KEYWORDS)

    # ── Disclaimer from content ────────────────────────────────────────
    has_disclaimer, disclaimer_type = _detect_disclaimer(content)

    # If content has a disclaimer, treat as internal even if filename
    # looks official (edge case safety)
    if has_disclaimer and not is_archived:
        is_internal = True

    # ── Source group ───────────────────────────────────────────────────
    if is_archived:
        source_group = "archived"
    elif is_historical:
        source_group = "historical"
    elif is_internal:
        source_group = "internal"
    elif is_official:
        source_group = "official"
    else:
        source_group = "official"  # default assumption for unknown

    # ── Doc type ───────────────────────────────────────────────────────
    doc_type = "general"
    type_map = {
        "rules": "rules",
        "matrix": "matrix",
        "workflow": "workflow",
        "model": "model",
        "overview": "overview",
        "contracts": "contracts",
        "contract": "contracts",
        "edge_case": "edge_cases",
        "cost": "cost_tracking",
        "notes": "notes",
        "slack": "slack",
        "specs": "specs",
        "permission": "permissions",
        "invoice": "invoicing",
        "finance": "finance",
        "change": "changelog",
    }
    for keyword, dtype in type_map.items():
        if keyword in name:
            doc_type = dtype
            break

    # ── Authority score ────────────────────────────────────────────────
    official_signals = _count_official_signals(content)

    if is_archived:
        authority_score = 0.30
        authority_label = "very_low"
    elif "slack" in name:
        authority_score = 0.40
        authority_label = "low"
    elif is_internal or has_disclaimer:
        authority_score = 0.50
        authority_label = "medium"
    elif is_historical:
        authority_score = 0.50
        authority_label = "medium"
    elif is_official and official_signals >= 2:
        authority_score = 1.00
        authority_label = "very_high"
    elif is_official:
        authority_score = 0.90
        authority_label = "high"
    else:
        authority_score = 0.85
        authority_label = "high"

    # ── Freshness ──────────────────────────────────────────────────────
    if is_archived:
        freshness = "archived"
    elif is_historical:
        freshness = "historical"
    else:
        freshness = "current_assumed"

    return DocumentMeta(
        file_name=path.name,
        file_path=str(path.resolve()),
        source_group=source_group,
        doc_type=doc_type,
        authority_label=authority_label,
        authority_score=authority_score,
        freshness=freshness,
        is_archived=is_archived,
        is_historical=is_historical,
        is_internal_note=is_internal,
        is_official_assumed=is_official and not is_internal,
        contains_disclaimer=has_disclaimer,
        disclaimer_type=disclaimer_type,
    )
