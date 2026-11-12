"""Usage: python scripts/ingest.py [product] [--limit N]   (default product: cclas)"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag.config import load_env
from rag.ingest import ingest_product
from rag.store import PostgresStore

ap = argparse.ArgumentParser()
ap.add_argument("product", nargs="?", default="cclas")
ap.add_argument("--limit", type=int, help="only the first N web topics (testing)")
args = ap.parse_args()

load_env()
store = PostgresStore()
store.init_schema()
ingest_product(args.product, store, args.limit)
print(store.stats())
