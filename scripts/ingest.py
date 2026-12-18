"""Usage: python scripts/ingest.py [product] [--limit N] [--refresh]   (default product: cclas)

Exit code 1 if part of a source could not be read."""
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
ap.add_argument("--refresh", action="store_true", help="download web sources again instead of using data/cache/")
args = ap.parse_args()

load_env()
store = PostgresStore()
store.init_schema()
problems = ingest_product(args.product, store, args.limit, args.refresh)
print(store.stats())
sys.exit(1 if problems else 0)
