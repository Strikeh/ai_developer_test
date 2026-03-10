"""Ingest documents: load, chunk, embed, and index.

Usage:
    python scripts/ingest.py [--docs-dir PATH]

By default, copies files from ai_developer_test/files/ into data/raw_docs/
and then runs the full ingestion pipeline.
"""

import argparse
import logging
import sys
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.config import RAW_DOCS_PATH
from app.ingestion.index_builder import copy_source_docs, run_ingestion

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(name)-30s  %(levelname)-7s  %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Ingest documents into the RAG index")
    parser.add_argument(
        "--docs-dir",
        type=str,
        default=None,
        help="Path to the source documents folder. "
             "If omitted, defaults to ../ai_developer_test/files/",
    )
    args = parser.parse_args()

    # Resolve source directory
    if args.docs_dir:
        src = Path(args.docs_dir)
    else:
        # Default: look for ai_developer_test/files/ relative to project
        project_root = Path(__file__).resolve().parent.parent
        candidates = [
            project_root.parent / "ai_developer_test" / "files",
            project_root / "data" / "raw_docs",
        ]
        src = None
        for c in candidates:
            if c.is_dir() and any(c.iterdir()):
                src = c
                break
        if src is None:
            logger.error("Could not find source documents. Use --docs-dir to specify.")
            sys.exit(1)

    # Copy into raw_docs if needed
    raw = Path(RAW_DOCS_PATH)
    if src.resolve() != raw.resolve():
        logger.info("Copying source docs from %s", src)
        copy_source_docs(src, raw)
    else:
        logger.info("Source docs already in %s", raw)

    # Run ingestion
    chunks = run_ingestion(raw)
    logger.info("Done – %d chunks indexed.", len(chunks))


if __name__ == "__main__":
    main()
