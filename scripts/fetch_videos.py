"""Fetch + cache the product's YouTube captions and preview cleaning (no embedding, no DB).

Usage: python scripts/fetch_videos.py [product] [--show N]
"""
import argparse
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag.config import CACHE_DIR, load_product
from rag.loaders.youtube import load_youtube

ap = argparse.ArgumentParser()
ap.add_argument("product", nargs="?", default="cclas")
ap.add_argument("--show", type=int, default=2, help="print the first N segments")
args = ap.parse_args()

cfg = load_product(args.product)
docs = []
for src in cfg["sources"]:
    if src["type"] == "youtube_playlist":
        docs += list(load_youtube(cfg["product"], src, CACHE_DIR, cfg.get("glossary")))

per_video = collections.Counter(d.doc_title for d in docs)
print(f"{len(per_video)} videos -> {len(docs)} segments, {sum(len(d.text) for d in docs)} chars")
for d in docs[: args.show]:
    print("-" * 70, f"\n{d.doc_title} | {d.section_title} | {d.source}\n{d.text[:600]}")
