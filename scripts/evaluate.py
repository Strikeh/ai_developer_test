"""Evaluate the RAG pipeline against a set of test questions.

Usage:
    python scripts/evaluate.py
"""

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

EVAL_PATH = Path(__file__).resolve().parent.parent / "eval" / "evaluation_set.json"


def main():
    if not EVAL_PATH.exists():
        print(f"Evaluation set not found at {EVAL_PATH}")
        sys.exit(1)

    with open(EVAL_PATH, "r", encoding="utf-8") as f:
        eval_set = json.load(f)

    pipeline = RetrievalPipeline()
    generator = AnswerGenerator()

    results = []
    total = len(eval_set)
    passed = 0
    source_hits = 0

    print(f"\nRunning evaluation on {total} questions\n")
    print("=" * 70)

    for i, item in enumerate(eval_set, 1):
        question = item["question"]
        expected_sources = item.get("expected_source_files", [])
        should_refuse = item.get("should_refuse", False)
        expected_summary = item.get("expected_summary", "")

        print(f"\n[{i}/{total}] {question}")

        chunks = pipeline.retrieve(question)
        result = generator.generate(question, chunks)

        # Check refusal accuracy
        is_refusal = (
            "does not contain" in result.answer.lower()
            or "not contain enough" in result.answer.lower()
            or "not available" in result.answer.lower()
            or "not mentioned" in result.answer.lower()
            or "no information" in result.answer.lower()
        )

        refusal_correct = (should_refuse == is_refusal)

        # Check source overlap
        actual_sources = set(s.lower() for s in result.sources)
        expected_set = set(s.lower() for s in expected_sources)
        source_overlap = actual_sources & expected_set
        source_hit = len(source_overlap) > 0 if expected_sources else True

        test_passed = refusal_correct and source_hit
        if test_passed:
            passed += 1
        if source_hit:
            source_hits += 1

        status = "PASS" if test_passed else "FAIL"
        print(f"  Status: {status}")
        print(f"  Refusal expected: {should_refuse}, actual: {is_refusal} → {'OK' if refusal_correct else 'MISMATCH'}")
        if expected_sources:
            print(f"  Expected sources: {expected_sources}")
            print(f"  Actual sources:   {result.sources}")
            print(f"  Source overlap:    {source_overlap or 'none'}")
        print(f"  Answer preview:   {result.answer[:120]}...")

        results.append({
            "question": question,
            "passed": test_passed,
            "refusal_correct": refusal_correct,
            "source_hit": source_hit,
            "answer_preview": result.answer[:200],
            "sources": result.sources,
            "notes": result.notes,
        })

    # Summary
    print("\n" + "=" * 70)
    print(f"EVALUATION SUMMARY")
    print(f"  Total questions : {total}")
    print(f"  Passed          : {passed}/{total} ({100*passed/total:.0f}%)")
    print(f"  Source hits      : {source_hits}/{total} ({100*source_hits/total:.0f}%)")
    print("=" * 70)

    # Save results
    out_path = EVAL_PATH.parent / "evaluation_results.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\nDetailed results saved to {out_path}")


if __name__ == "__main__":
    main()
