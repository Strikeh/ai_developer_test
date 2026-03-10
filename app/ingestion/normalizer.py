"""Normalise raw document text without losing meaning."""

from __future__ import annotations

import re


def normalize_text(raw: str) -> str:
    """Clean up raw text while preserving structure and key terms.

    Rules
    -----
    - Trim leading/trailing whitespace
    - Normalise line-endings to ``\\n``
    - Collapse 3+ consecutive blank lines into 2
    - Remove non-printable control chars (keep \\n, \\t)
    - Preserve headings, lists, status codes, exact terms
    """
    text = raw

    # Normalise line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove non-printable control characters (keep \n and \t)
    text = re.sub(r"[^\S\n\t]", " ", text)          # other whitespace → space
    text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)  # control chars

    # Collapse runs of spaces (not newlines) into single space
    text = re.sub(r" {2,}", " ", text)

    # Collapse 3+ blank lines into 2
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Trim each line
    lines = [line.rstrip() for line in text.split("\n")]
    text = "\n".join(lines)

    # Trim document
    text = text.strip()

    return text
