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

Saved conversations (the requester's own only; someone else's is reported as not found):
  GET    /api/conversations        list, most recently updated first
  POST   /api/conversations        create {"product", "title"?}
  GET    /api/conversations/{id}   one conversation with all its messages
  PATCH  /api/conversations/{id}   rename {"title"}
  DELETE /api/conversations/{id}   delete it and its messages
  /api/ask and /api/ask/stream take an optional "conversation_id": the question and its answer are
  then saved in that conversation, and the follow-up context comes from its saved messages.
The requester is identified by a browser cookie (src/rag/identity.py).

  /api/admin/...  manage products, sources and indexing (password, see src/rag/admin.py)

The UI (web/) is served at /, its admin panel at /admin, and the Datamine graphic charter's assets (logo, icons)
at /assets. Run with: python -I scripts/serve.py
"""
import asyncio
import json
import logging
import queue
import re
import threading
import time
import uuid
from contextlib import asynccontextmanager
from urllib.parse import quote

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from . import admin, embeddings, generator, pipeline
from . import products as prod
from .cli import cited_numbers
from .config import (EMBED_MODEL, HISTORY_ANSWER_CHARS, HISTORY_TURNS, LLM_MODEL, MIN_SCORE, ROOT,
                     TOP_K, load_env)
from .conversations import TITLE_MAX, ConversationStore
from .identity import BrowserIdentityMiddleware, identity_of
from .jobs import runner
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


_conversations: ConversationStore | None = None
_conversations_lock = threading.Lock()


def conversations() -> ConversationStore:
    """Shared conversation store; its tables are created on first use (normally at start-up)."""
    global _conversations
    with _conversations_lock:
        if _conversations is None:
            cs = ConversationStore()
            cs.init_schema()                   # raises if the database is down: retried next call
            _conversations = cs
        return _conversations


DB_DOWN = ("Conversation history unavailable: the database did not respond. "
           "Check that PostgreSQL is running, then try again.")
NOT_FOUND = "Conversation not found: it does not exist or has been deleted."


def current_user(request: Request) -> uuid.UUID:
    try:
        return conversations().ensure_user(identity_of(request))
    except Exception:
        log.exception("could not identify the user")
        raise HTTPException(503, DB_DOWN)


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
                                description="earlier turns, oldest first (for follow-ups). "
                                            "Leave empty with conversation_id")
    conversation_id: uuid.UUID | None = Field(
        None, description="save the question and answer in this conversation (one of the "
                          "requester's); its saved messages then provide the follow-up context")


def _clean_title(v: str | None) -> str | None:
    if v is None:
        return None
    v = " ".join(v.split())
    if not v:
        raise ValueError("the title is empty")
    return v


class ConversationCreate(BaseModel):
    product: str = Field("CCLAS", description="selected product, or \"all\"")
    title: str | None = Field(None, max_length=TITLE_MAX,
                              description="omit to name it after the first question")

    @field_validator("title")
    @classmethod
    def clean_title(cls, v):
        return _clean_title(v)


class ConversationRename(BaseModel):
    title: str = Field(min_length=1, max_length=TITLE_MAX)

    @field_validator("title")
    @classmethod
    def clean_title(cls, v):
        return _clean_title(v)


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


ANSWER_FAILED = ("Answer not generated: the assistant failed. "
                 "Check that Ollama and PostgreSQL are running, then ask again.")


def begin_turn(req: AskRequest, product: str, request: Request):
    """(history, id of the saved answer placeholder or None). With a conversation, the question is
    saved now and the follow-up context comes from the conversation; without, from the request."""
    if req.conversation_id is None:
        return history_tuples(req.history), None
    if req.history:
        raise HTTPException(422, "Question not sent: a saved conversation provides its own history. "
                                 "Send either conversation_id or history, not both.")
    user = current_user(request)
    try:
        started = conversations().start_turn(user, req.conversation_id, req.question, product,
                                             HISTORY_TURNS, HISTORY_ANSWER_CHARS)
    except Exception:
        log.exception("could not save the question")
        raise HTTPException(503, DB_DOWN)
    if started is None:
        raise HTTPException(404, NOT_FOUND)
    return started


def finish_turn(message_id: int | None, status: str, content: str, metadata: dict) -> bool:
    """Save the answer (complete, stopped or error); False if it couldn't be saved."""
    if message_id is None:
        return False
    try:
        conversations().finish_turn(message_id, status, content, metadata)
        return True
    except Exception:
        log.exception("could not save answer %s", message_id)
        return False


def saved_answer_metadata(res: pipeline.Result) -> dict:
    """What the UI needs to show a saved answer again as it was: sources, details, notes."""
    done = done_json(res)
    done.pop("answer")
    return {"retrieval": retrieval_json(res), "done": done}


def save_fields(req: AskRequest, message_id: int | None, saved: bool) -> dict:
    """Added to the answer when it belongs to a conversation."""
    if message_id is None:
        return {}
    return {"conversation_id": str(req.conversation_id), "message_id": message_id, "saved": saved}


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
    try:
        conversations()                       # create the tables; mark unfinished answers
    except Exception as e:                     # database down: retried on first use
        log.warning("conversation history not ready (%s); retrying on first use", e)
    try:
        runner.ensure_ready()                 # indexing tables and worker (admin panel)
    except Exception as e:
        log.warning("admin panel not ready (%s); retrying on first use", e)
    yield


app = FastAPI(title="Datamine product assistant API",
              description="Grounded question answering over Datamine product documentation, "
                          "brochures and videos. Answers cite numbered passages.",
              version="0.1", lifespan=lifespan)
app.add_middleware(BrowserIdentityMiddleware)
app.include_router(admin.access)
app.include_router(admin.router)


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
def ask(req: AskRequest, request: Request):
    product = check_product(req.product)
    history, message_id = begin_turn(req, product, request)
    try:
        with LLM_LOCK:
            res = pipeline.run_scoped(store(), req.question, product, history, req.k)
    except Exception:
        finish_turn(message_id, "error", "", {"error": ANSWER_FAILED})
        raise
    saved = finish_turn(message_id, "complete", res.answer, saved_answer_metadata(res))
    return {**retrieval_json(res), **done_json(res), **save_fields(req, message_id, saved)}


class _Cancelled(Exception):
    pass


@app.post("/api/ask/stream")
def ask_stream(req: AskRequest, request: Request):
    product = check_product(req.product)
    # saved before streaming starts, so a failure here is an HTTP error, not a broken stream
    history, message_id = begin_turn(req, product, request)
    events: queue.Queue = queue.Queue()
    cancel = threading.Event()
    parts: list[str] = []                    # the answer so far (saved if the user stops it)
    retrieved: dict = {}

    def on_retrieved(res):
        if cancel.is_set():                  # left during planning: don't start generating
            raise _Cancelled
        retrieved["retrieval"] = retrieval_json(res)
        events.put(("retrieval", retrieved["retrieval"]))
        if res.gate_score >= MIN_SCORE:
            events.put(("status", {"stage": "generating"}))

    def on_token(text):
        if cancel.is_set():                  # client went away: stop using the GPU
            raise _Cancelled
        parts.append(text)
        events.put(("token", {"text": text}))

    def worker():
        try:
            if not LLM_LOCK.acquire(blocking=False):
                events.put(("status", {"stage": "queued"}))
                LLM_LOCK.acquire()
            try:
                if cancel.is_set():
                    raise _Cancelled
                events.put(("status", {"stage": "planning"}))
                res = pipeline.run_scoped(store(), req.question, product, history, req.k,
                                          on_retrieved=on_retrieved, on_token=on_token)
                # saved before "done" is sent: a client that reloads on "done" sees the answer
                saved = finish_turn(message_id, "complete", res.answer, saved_answer_metadata(res))
                events.put(("done", {**done_json(res), **save_fields(req, message_id, saved)}))
            finally:
                LLM_LOCK.release()
        except _Cancelled:
            log.info("stream cancelled by client")
            finish_turn(message_id, "stopped", "".join(parts), retrieved)
        except Exception:
            log.exception("ask/stream failed")
            finish_turn(message_id, "error", "".join(parts), {**retrieved, "error": ANSWER_FAILED})
            events.put(("error", {"message": ANSWER_FAILED}))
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


# ---------------------------------------------------------- saved conversations

def _db(fn, *args):
    try:
        return fn(*args)
    except Exception:
        log.exception("conversation store error")
        raise HTTPException(503, DB_DOWN)


@app.get("/api/conversations")
def list_conversations(limit: int = Query(200, ge=1, le=500),
                       user: uuid.UUID = Depends(current_user)):
    return _db(conversations().list_for_user, user, limit)


@app.post("/api/conversations", status_code=201)
def create_conversation(body: ConversationCreate, user: uuid.UUID = Depends(current_user)):
    product = check_product(body.product)
    return _db(conversations().create, user, product, body.title)


@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: uuid.UUID, user: uuid.UUID = Depends(current_user)):
    conv = _db(conversations().get, user, conversation_id)
    if conv is None:
        raise HTTPException(404, NOT_FOUND)
    return conv


@app.patch("/api/conversations/{conversation_id}")
def rename_conversation(conversation_id: uuid.UUID, body: ConversationRename,
                        user: uuid.UUID = Depends(current_user)):
    conv = _db(conversations().rename, user, conversation_id, body.title)
    if conv is None:
        raise HTTPException(404, NOT_FOUND)
    return conv


@app.delete("/api/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: uuid.UUID, user: uuid.UUID = Depends(current_user)):
    if not _db(conversations().delete, user, conversation_id):
        raise HTTPException(404, NOT_FOUND)
    return Response(status_code=204)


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
    @app.get("/admin", include_in_schema=False)
    def admin_page():
        return FileResponse(WEB_DIR / "admin.html")

    app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
