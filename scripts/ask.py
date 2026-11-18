"""Usage:
  python scripts/ask.py                       interactive
  python scripts/ask.py "question" [--debug]  one-shot
  python scripts/ask.py "question" --no-llm   retrieval only (inspect chunks/scores)
  --product CCLAS | Centric | Fusion | all    products named in the question take precedence,
                                              e.g. "What is the difference between CCLAS and Fusion?"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag import cli
from rag.config import TOP_K, load_env
from rag.products import canonical
from rag.store import PostgresStore

ap = argparse.ArgumentParser()
ap.add_argument("question", nargs="?")
ap.add_argument("--product", default="CCLAS")
ap.add_argument("--debug", action="store_true")
ap.add_argument("--no-llm", action="store_true")
ap.add_argument("-k", type=int, default=TOP_K)
a = ap.parse_args()

load_env()
product = canonical(a.product) or sys.exit(f"unknown product {a.product!r}")
if a.question:
    cli.answer(PostgresStore(), a.question, product, a.debug, not a.no_llm, a.k)
else:
    cli.run(product, not a.no_llm)
