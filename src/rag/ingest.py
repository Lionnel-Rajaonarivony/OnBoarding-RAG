"""Ingestion pipeline: sources -> documents -> chunks -> embeddings -> store.

Unchanged documents (same content hash) are skipped, so re-running is cheap.
Documents that disappeared from a source are removed from the store, but only when that source was
read completely: if a page could not be downloaded, nothing of the source is removed.

Used by scripts/ingest.py (a whole product) and by the admin panel (one source, see jobs.py).
"""
import time
from collections.abc import Callable

from . import usage
from .chunking import chunk_document, doc_hash, doc_key
from .config import CACHE_DIR, ROOT, load_product
from .embeddings import embed_documents
from .loaders.flare_web import load_flare
from .loaders.pdf import load_pdf
from .loaders.report import Report
from .loaders.web_page import load_web_page
from .loaders.youtube import load_youtube
from .sources import location, source_id
from .store import PostgresStore


class Cancelled(Exception):
    """The run was stopped; what was already indexed is kept."""


def iter_documents(product_cfg: dict, src: dict, limit: int | None = None, refresh: bool = False,
                   report: Report | None = None):
    """Documents of one source. refresh: download again instead of reading data/cache/."""
    name = product_cfg["product"]
    if src["type"] == "pdf":
        yield from load_pdf(name, src, ROOT, CACHE_DIR, refresh)
    elif src["type"] == "web_page":
        yield from load_web_page(name, src, CACHE_DIR, refresh)
    elif src["type"] == "flare":
        yield from load_flare(name, src, CACHE_DIR, limit, refresh, report)
    elif src["type"] == "youtube_playlist":
        yield from load_youtube(name, src, CACHE_DIR, product_cfg.get("glossary"), refresh, report)
    else:
        raise ValueError(f"unknown source type {src['type']!r}")


def assign_sources(cfg: dict, store: PostgresStore) -> None:
    """Fill in documents.source_id for pages indexed before that column existed."""
    for src in cfg["sources"]:
        loc = location(src)
        if src["type"] == "flare":
            where, args = "starts_with(source, %s)", [loc]
        elif src["type"] == "web_page":
            where, args = "(source = %s OR starts_with(source, %s))", [loc, loc + "#"]
        elif src["type"] == "youtube_playlist":
            if sum(s["type"] == "youtube_playlist" for s in cfg["sources"]) > 1:
                continue                      # can't tell which playlist: the next ingest says
            where, args = "source_type = 'video'", []
        else:
            where, args = "source = %s", [loc]
        store.conn.execute(f"UPDATE documents SET source_id=%s WHERE product=%s AND source_id IS NULL "
                           f"AND {where}", [source_id(src), cfg["product"], *args])


def ingest_source(cfg: dict, src: dict, store: PostgresStore, *, limit: int | None = None,
                  refresh: bool = False, report: Report | None = None,
                  cancelled: Callable[[], bool] = lambda: False,
                  embed: Callable = embed_documents) -> dict:
    """Bring one source up to date. Raises if the source can't be read at all.
    `report.problems` lists what was left out."""
    report = report or Report()
    name, sid = cfg["product"], source_id(src)
    known = store.doc_index(name)
    seen: set[str] = set()
    new = changed = skipped = chunks_written = 0
    n_problems = len(report.problems)
    removed: list[str] = []
    t0 = time.time()
    try:
        for doc in iter_documents(cfg, src, limit, refresh, report):
            if cancelled():
                raise Cancelled
            key, h = doc_key(doc), doc_hash(doc)
            if key in known and known[key][0] == h:
                seen.add(key)
                if known[key][1] != sid:
                    store.set_source(key, sid)
                skipped += 1
                continue
            chunks = chunk_document(doc)
            if not chunks:
                continue                      # landing page with no real content
            vectors = embed([c.text for c in chunks])
            store.replace_document(key, name, doc.source_type, doc.source, h, chunks, vectors, sid)
            seen.add(key)
            chunks_written += len(chunks)
            new, changed = (new + 1, changed) if key not in known else (new, changed + 1)
            if (new + changed) % 25 == 0:
                report.log(f"  embedded {new + changed} docs, {chunks_written} chunks "
                           f"({time.time() - t0:.0f}s)")
        if not seen:
            raise ValueError("no text was found in it")
        # only prune when the whole source was read (not a limited test run, no page missed)
        if limit is None and len(report.problems) == n_problems:
            removed = [k for k, (_, s) in known.items() if s == sid and k not in seen]
            store.delete_documents(removed)
    finally:
        if new or changed or removed:
            store.refresh_keyword_stats()     # word frequencies for keyword-search IDF
    return {"new": new, "changed": changed, "unchanged": skipped, "removed": len(removed),
            "chunks_written": chunks_written, "seconds": round(time.time() - t0, 1)}


def ingest_product(product: str, store: PostgresStore, web_limit: int | None = None,
                   refresh: bool = False) -> list[str]:
    """Ingest every source of one product and report the embedding tokens used (only for new or
    changed documents: unchanged ones are skipped and cost nothing). Returns the problems met."""
    cfg = load_product(product)
    name = cfg["product"]
    report = Report()
    stats = dict.fromkeys(("new", "changed", "unchanged", "removed", "chunks_written", "seconds"), 0)
    assign_sources(cfg, store)
    with usage.meter() as m:
        for src in cfg["sources"]:
            try:
                res = ingest_source(cfg, src, store, limit=web_limit, refresh=refresh, report=report)
            except Exception as e:            # the other sources can still be ingested
                report.problem(f"{src.get('title') or location(src)} not indexed: {e}")
                continue
            stats = {k: round(stats[k] + res[k], 1) for k in stats}
    if web_limit is None and not report.problems:      # pages of sources deleted from the config
        ids = {source_id(s) for s in cfg["sources"]}
        orphans = [k for k, (_, s) in store.doc_index(name).items() if s not in ids]
        if orphans:
            store.delete_documents(orphans)
            store.refresh_keyword_stats()
            stats["removed"] += len(orphans)
    s = m.summary()
    print(f"{name}: new={stats['new']} changed={stats['changed']} unchanged={stats['unchanged']} "
          f"removed={stats['removed']} chunks_written={stats['chunks_written']} ({stats['seconds']:.0f}s)")
    print(f"{name}: tokens embedded this run: {s['total_tokens']:,}"
          + (f" ({s['total_tokens'] / stats['chunks_written']:,.0f} per chunk)" if stats["chunks_written"] else ""))
    if report.problems:
        print(f"{name}: {len(report.problems)} problem(s); nothing was removed from the sources concerned")
    usage.log_run("ingest", m, product=name, problems=len(report.problems), **stats)
    return report.problems
