"""Ask a question to the RAG assistant.

Usage:
    python scripts/ask.py "Can invoices exist on blocks?"
"""

import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.retrieval.retrieval_pipeline import RetrievalPipeline
from app.generation.answer_generator import AnswerGenerator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(name)-30s  %(levelname)-7s  %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description="Ask the RAG assistant a question")
    parser.add_argument("question", type=str, help="The question to ask")
    args = parser.parse_args()

    question = args.question.strip()
    if not question:
        print("Please provide a question.")
        sys.exit(1)

    print(f"\nQuestion: {question}\n")
    print("=" * 60)

    # Retrieve + generate
    pipeline = RetrievalPipeline()
    generator = AnswerGenerator()

    chunks = pipeline.retrieve(question)
    result = generator.generate(question, chunks)

    # Display
    print(f"\nAnswer:\n{result.answer}\n")

    if result.sources:
        print("Sources:")
        for s in result.sources:
            print(f"  - {s}")

    if result.notes:
        print("\nNotes:")
        for n in result.notes:
            print(f"  - {n}")

    print()

    # Also dump as JSON for programmatic use
    print("--- JSON output ---")
    output = {
        "answer": result.answer,
        "sources": result.sources,
        "notes": result.notes,
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
