"""HTTP API over the question-answering pipeline (FastAPI), plus the web UI.

Endpoints (interactive docs at /docs):
  GET  /api/health            models, database counts
  GET  /api/products          products that have a config file
  POST /api/search            retrieval only (no LLM unless the planner is asked for)
  POST /api/ask               full answer, as one JSON response
  POST /api/ask/stream        full answer, streamed as Server-Sent Events:
                                status    {"stage": "queued"|"planning"|"generating"}
                                retrieval {"standalone", "queries", "gate_score", "sufficient", "hits"}
                                token     {"text"}
                                done      {"answer", "refused", "refused_by_gate", "cited", "timings"}
                                error     {"message"}
  GET  /api/source-file       the local PDF files named in product configs (for brochure links)

The UI (web/) is served at /, and the Datamine graphic charter's assets (logo, icons)
at /assets. Run with: python -I scripts/serve.py
"""
import asyncio
import json
import logging
import queue
import re
import threading
import time
from contextlib import asynccontextmanager
from urllib.parse import quote

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import embeddings, generator, pipeline
from . import products as prod
from .cli import cited_numbers
from .config import EMBED_MODEL, LLM_MODEL, MIN_SCORE, ROOT, TOP_K, load_env
from .prompt import is_refusal, source_label
from .store import PostgresStore, SearchHit

log = logging.getLogger("rag.api")
WEB_DIR = ROOT / "web"
ASSETS_DIR = ROOT / "charte-graphique" / "charte-graphique" / "assets"   # logo + icons of the charter

# One local GPU: running two LLM calls at once only makes both slower (and can
# exhaust VRAM), so LLM work is serialised. Retrieval-only requests don't wait.
LLM_LOCK = threading.Lock()

load_env()
_store: PostgresStore | None = None
_store_lock = threading.Lock()


def store() -> PostgresStore:
    """Shared connection (psycopg 3 serialises use across threads); reconnect if closed."""
    global _store
    with _store_lock:
        if _store is None or _store.conn.closed:
            _store = PostgresStore()
        return _store


def products() -> dict[str, dict]:
    """{"CCLAS": config, ...} for every products/*.toml."""
    return prod.configs()


def check_product(name: str) -> str:
    """Configured product name, or "all"; 404 otherwise."""
    match = prod.canonical(name)
    if not match:
        raise HTTPException(404, f"unknown product {name!r}; known: {sorted(products())} or 'all'")
    return match


# --------------------------------------------------------------------- schemas

class Turn(BaseModel):
    question: str = Field(max_length=2000)
    # the planner reads only the first 300 characters; the limit just bounds the request size
    answer: str = Field("", max_length=20000)


class SearchRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    product: str = Field("CCLAS", description="selected product, or \"all\". Products named in the question (or, for a follow-up, in the previous question) take precedence")
    k: int = Field(TOP_K, ge=1, le=20)
    use_planner: bool = False
    history: list[Turn] = Field(default_factory=list, max_length=20)


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    product: str = Field("CCLAS", description="selected product, or \"all\". Products named in the question (or, for a follow-up, in the previous question) take precedence")
    k: int = Field(TOP_K, ge=1, le=20)
    history: list[Turn] = Field(default_factory=list, max_length=20,
                                description="earlier turns, oldest first (for follow-ups)")


# ----------------------------------------------------------------- serialising

def hit_json(n: int, h: SearchHit) -> dict:
    c = h.chunk
    if c.source.startswith("http"):
        url = c.source + (f"#page={c.page}" if c.page else "")
    else:                                     # local PDF: served by /api/source-file
        url = f"/api/source-file?path={quote(c.source)}" + (f"#page={c.page}" if c.page else "")
    return {"n": n, "product": c.product, "score": round(h.score, 4), "via": h.via,
            "source_type": c.source_type,
            "label": source_label(c), "title": c.doc_title, "section": c.section_title,
            "page": c.page, "url": url, "chunk_id": c.chunk_id, "text": c.text}


def retrieval_json(res: pipeline.Result) -> dict:
    return {"question": res.question, "standalone": res.standalone, "queries": res.queries,
            "gate_score": round(res.gate_score, 4), "min_score": MIN_SCORE,
            "sufficient": res.gate_score >= MIN_SCORE,
            "products": res.products,
            "product_scores": {p: round(v, 4) for p, v in res.product_scores.items()},
            "missing": res.missing,
            "hits": [hit_json(i, h) for i, h in enumerate(res.hits, 1)]}


def done_json(res: pipeline.Result) -> dict:
    return {"answer": res.answer, "refused_by_gate": res.refused_by_gate,
            "refused": res.refused_by_gate or is_refusal(res.answer),
            "cited": sorted(cited_numbers(res.answer, len(res.hits))),
            "timings": {k: round(v, 2) for k, v in res.timings.items()},
            "seconds": round(res.seconds, 2),
            "usage": res.usage}


def history_tuples(turns: list[Turn]) -> list[tuple[str, str]]:
    return [(t.question, t.answer) for t in turns]


# ------------------------------------------------------------------------- app

def _warm_up() -> None:
    """Load both models at server start, so the first question doesn't wait ~10 s for them."""
    t = time.perf_counter()
    try:
        generator.warm_up()
        embeddings.embed_query("warm up")
        log.info("models loaded in %.1f s", time.perf_counter() - t)
    except Exception as e:                     # Ollama not running yet: the first question loads them
        log.warning("could not preload the models (%s); the first question will load them", e)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    threading.Thread(target=_warm_up, daemon=True).start()
    yield


app = FastAPI(title="Datamine product assistant API",
              description="Grounded question answering over Datamine product documentation, "
                          "brochures and videos. Answers cite numbered passages.",
              version="0.1", lifespan=lifespan)


@app.get("/api/health")
def health():
    try:
        stats = store().stats()
    except Exception:
        log.exception("health: database error")
        raise HTTPException(503, "database unavailable")
    return {"status": "ok", "llm_model": LLM_MODEL, "embed_model": EMBED_MODEL,
            "min_score": MIN_SCORE, "llm_busy": LLM_LOCK.locked(),
            "chunks": [{"product": p, "source_type": t, "documents": d, "chunks": c}
                       for p, t, d, c in stats]}


@app.get("/api/products")
def list_products():
    counts: dict[str, dict] = {}
    for p, t, _d, c in store().stats():
        counts.setdefault(p, {})[t] = c
    return [{"product": name,
             "sources": [{"type": s["type"], "title": s.get("title", "")} for s in cfg["sources"]],
             "chunks": counts.get(name, {})}
            for name, cfg in products().items()]


@app.post("/api/search")
def search(req: SearchRequest):
    product = check_product(req.product)
    history = history_tuples(req.history)
    if req.use_planner:
        with LLM_LOCK:
            res = pipeline.run_scoped(store(), req.question, product, history, req.k,
                                      use_llm=False)
    else:
        res = pipeline.run_scoped(store(), req.question, product, history, req.k,
                                  use_planner=False, use_llm=False)
    return {**retrieval_json(res), "timings": {k: round(v, 3) for k, v in res.timings.items()},
            "usage": res.usage}


@app.post("/api/ask")
def ask(req: AskRequest):
    product = check_product(req.product)
    with LLM_LOCK:
        res = pipeline.run_scoped(store(), req.question, product,
                                  history_tuples(req.history), req.k)
    return {**retrieval_json(res), **done_json(res)}


class _Cancelled(Exception):
    pass


@app.post("/api/ask/stream")
def ask_stream(req: AskRequest, request: Request):
    product = check_product(req.product)
    events: queue.Queue = queue.Queue()
    cancel = threading.Event()

    def on_retrieved(res):
        if cancel.is_set():                  # left during planning: don't start generating
            raise _Cancelled
        events.put(("retrieval", retrieval_json(res)))
        if res.gate_score >= MIN_SCORE:
            events.put(("status", {"stage": "generating"}))

    def on_token(text):
        if cancel.is_set():                  # client went away: stop using the GPU
            raise _Cancelled
        events.put(("token", {"text": text}))

    def worker():
        try:
            if not LLM_LOCK.acquire(blocking=False):
                events.put(("status", {"stage": "queued"}))
                LLM_LOCK.acquire()
            try:
                if cancel.is_set():
                    return
                events.put(("status", {"stage": "planning"}))
                res = pipeline.run_scoped(store(), req.question, product,
                                          history_tuples(req.history), req.k,
                                          on_retrieved=on_retrieved, on_token=on_token)
                events.put(("done", done_json(res)))
            finally:
                LLM_LOCK.release()
        except _Cancelled:
            log.info("stream cancelled by client")
        except Exception:
            log.exception("ask/stream failed")
            events.put(("error", {"message": "Answer not generated: the assistant failed. "
                                             "Check that Ollama and PostgreSQL are running, then ask again."}))
        finally:
            events.put(None)

    threading.Thread(target=worker, daemon=True).start()

    async def stream():
        # Async on purpose: when the client disconnects, Starlette cancels this
        # generator at an await, `finally` runs and the worker stops at its next
        # check. (A sync generator would sit blocked in events.get() and never notice.)
        try:
            while True:
                try:
                    item = await asyncio.to_thread(events.get, True, 0.5)
                except queue.Empty:
                    if await request.is_disconnected():
                        break
                    continue
                if item is None:
                    break
                name, data = item
                yield f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"
        finally:
            cancel.set()

    return StreamingResponse(stream(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.get("/api/source-file")
def source_file(path: str = Query(..., max_length=500)):
    """Serve a local source file, but only one that a product config lists (no path traversal)."""
    allowed = {s["path"] for cfg in products().values() for s in cfg["sources"] if "path" in s}
    clean = re.sub(r"#.*$", "", path)
    if clean not in allowed:
        raise HTTPException(404, "not a known source file")
    f = (ROOT / clean).resolve()
    if ROOT.resolve() not in f.parents or not f.is_file():
        raise HTTPException(404, "not a known source file")
    return FileResponse(f, media_type="application/pdf" if f.suffix == ".pdf" else None)


if ASSETS_DIR.is_dir():                       # before "/", which would otherwise catch /assets
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")
else:
    log.warning("graphic charter assets not found at %s: the UI will have no logo or icons", ASSETS_DIR)
if WEB_DIR.is_dir():
    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
