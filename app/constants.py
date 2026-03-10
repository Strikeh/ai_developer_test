"""Shared constants and keyword lists."""

# Disclaimer phrases that reduce document authority
DISCLAIMER_PHRASES = [
    "do not treat this document as official specification",
    "do not treat this as official specification",
    "these messages may not represent final specifications",
    "archived document",
    "do not rely on this specification for current system behavior",
    "this is outdated",
    "older documentation may still reference this",
    "random notes copied from engineering discussions",
]

# Filename keywords → classification
FILENAME_ARCHIVED_KEYWORDS = ["archived", "archive"]
FILENAME_HISTORICAL_KEYWORDS = ["historical", "history", "changes"]
FILENAME_INTERNAL_KEYWORDS = ["notes", "slack", "internal", "dump"]
FILENAME_OFFICIAL_KEYWORDS = [
    "rules", "matrix", "workflow", "model", "overview",
    "contracts", "edge_cases", "cost_tracking",
]

# Official content signals (boost authority)
OFFICIAL_CONTENT_SIGNALS = [
    "lifecycle states",
    "must be attached to",
    "financial administration",
    "only approved invoices",
    "invoices belong to units",
    "permission matrix",
    "the current system",
]
