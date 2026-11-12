"""Dry-run of the Flare loader on a few pages (no embedding, no DB)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import tomllib
from rag.loaders.flare_web import load_flare

cfg = tomllib.loads((ROOT / "products" / "cclas.toml").read_text())
src = next(s for s in cfg["sources"] if s["type"] == "flare")
limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
n = 0
for doc in load_flare(cfg["product"], src, ROOT / "data" / "cache", limit):
    n += 1
    if limit and limit <= 5 or n <= 3:
        print("-" * 70)
        print(doc.source, "|", doc.section_title, "|", doc.doc_title)
        print(doc.text[:500])
print("documents:", n)
