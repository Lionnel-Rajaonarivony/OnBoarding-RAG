"""Run a fixed set of real questions end to end, so data/logs/usage.jsonl has token figures
for every kind of question. Then run scripts/token_report.py.

Usage: python -I scripts/token_benchmark.py            (~20 min on the dev laptop)
       python -I scripts/token_benchmark.py --quick    (first 4 questions)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag import pipeline                      # noqa: E402
from rag.config import load_env               # noqa: E402
from rag.store import PostgresStore           # noqa: E402
from rag.usage import format_summary          # noqa: E402

QUESTIONS = [   # (selected product, question)
    ("CCLAS", "How do I register samples by sample type?"),
    ("Reconcilor", "What are reconciliation metrics and comparison values?"),
    ("Fusion", "How do I install Fusion XI?"),
    ("CCLAS", "What is the difference between CCLAS and Fusion?"),
    ("CCLAS", "I'm new to CCLAS. Where should I start learning?"),
    ("CCLAS", "What is the CCLAS Historical Database (CHD) used for?"),
    ("Centric", "What is new in Centric 2.22?"),
    ("Reconcilor", "How do I create a stockpile in Reconcilor?"),
    ("Fusion", "How do I create sample standards for QAQC?"),
    ("Reconcilor", "What is the difference between Reconcilor and Centric?"),
    ("CCLAS", "What is the capital of France?"),
    ("Fusion", "How much does a Fusion licence cost?"),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    load_env()
    store = PostgresStore()
    qs = QUESTIONS[:4] if a.quick else QUESTIONS
    for i, (product, q) in enumerate(qs, 1):
        res = pipeline.run_scoped(store, q, product)
        state = "refused by gate" if res.refused_by_gate else "answered"
        print(f"[{i}/{len(qs)}] {q} [{'+'.join(res.products)}] {state} in {res.seconds:.0f}s\n"
              f"      {format_summary(res.usage)}", flush=True)


if __name__ == "__main__":
    main()
