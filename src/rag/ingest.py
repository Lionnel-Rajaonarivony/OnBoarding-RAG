"""Ingestion pipeline: sources -> documents -> chunks -> embeddings -> store.

Unchanged documents (same content hash) are skipped, so re-running is cheap.
Documents that disappeared from the source are removed from the store.
"""
import time

from . import usage
from .chunking import chunk_document, doc_hash, doc_key
from .config import CACHE_DIR, ROOT, load_product
from .embeddings import embed_documents
from .loaders.flare_web import load_flare
from .loaders.pdf import load_pdf
from .loaders.web_page import load_web_page
from .loaders.youtube import load_youtube
from .store import PostgresStore


def iter_documents(product_cfg: dict, web_limit: int | None = None):
    name = product_cfg["product"]
    for src in product_cfg["sources"]:
        if src["type"] == "pdf":
            yield from load_pdf(name, src, ROOT, CACHE_DIR)
        elif src["type"] == "web_page":
            yield from load_web_page(name, src, CACHE_DIR)
        elif src["type"] == "flare":
            yield from load_flare(name, src, CACHE_DIR, web_limit)
        elif src["type"] == "youtube_playlist":
            yield from load_youtube(name, src, CACHE_DIR, product_cfg.get("glossary"))
        else:
            raise ValueError(f"unknown source type {src['type']!r}")


def ingest_product(product: str, store: PostgresStore, web_limit: int | None = None) -> None:
    """Ingest one product and report the embedding tokens used (only for new or changed
    documents: unchanged ones are skipped and cost nothing)."""
    with usage.meter() as m:
        stats = _ingest_product(product, store, web_limit)
    s = m.summary()
    print(f"{stats['product']}: tokens embedded this run: {s['total_tokens']:,}"
          + (f" ({s['total_tokens'] / stats['chunks_written']:,.0f} per chunk)" if stats["chunks_written"] else ""))
    usage.log_run("ingest", m, **stats)


def _ingest_product(product: str, store: PostgresStore, web_limit: int | None = None) -> dict:
    cfg = load_product(product)
    name = cfg["product"]
    known = store.doc_hashes(name)
    seen: set[str] = set()
    new = changed = skipped = chunks_written = 0
    t0 = time.time()

    for doc in iter_documents(cfg, web_limit):
        key, h = doc_key(doc), doc_hash(doc)
        seen.add(key)
        if known.get(key) == h:
            skipped += 1
            continue
        chunks = chunk_document(doc)
        if not chunks:
            continue                      # landing page with no real content
        vectors = embed_documents([c.text for c in chunks])
        store.replace_document(key, name, doc.source_type, doc.source, h, chunks, vectors)
        chunks_written += len(chunks)
        new, changed = (new + 1, changed) if key not in known else (new, changed + 1)
        if (new + changed) % 25 == 0:
            print(f"  embedded {new + changed} docs, {chunks_written} chunks "
                  f"({time.time() - t0:.0f}s)", flush=True)

    # only prune when we processed the full source (not a limited test run)
    stale = [k for k in known if k not in seen] if web_limit is None else []
    store.delete_documents(stale)
    if new or changed or stale:
        store.refresh_keyword_stats()     # word frequencies for keyword-search IDF
    print(f"{name}: new={new} changed={changed} unchanged={skipped} "
          f"removed={len(stale)} chunks_written={chunks_written} ({time.time() - t0:.0f}s)")
    return {"product": name, "new": new, "changed": changed, "unchanged": skipped,
            "removed": len(stale), "chunks_written": chunks_written,
            "seconds": round(time.time() - t0, 1)}
