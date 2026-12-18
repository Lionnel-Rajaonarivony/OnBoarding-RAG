"""Admin API (/api/admin/...): manage the products, their sources and what is indexed from them.

Access: one shared password, ADMIN_PASSWORD in .env. Without it the panel is locked, whoever asks.
Signing in gives an HttpOnly cookie valid for 8 hours; sessions are kept in memory, so restarting
the server signs everybody out. When the assistant moves to the company platform, replace
`require_admin()` with a check of the platform's roles.
"""
import hashlib
import logging
import os
import secrets
import threading
import time
from collections import deque
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from . import products as prod
from . import sources
from .config import MAX_UPLOAD_MB
from .jobs import runner
from .sources import SourceError, location, source_id
from .store import PostgresStore

log = logging.getLogger("rag.admin")
COOKIE = "dla_admin"
SESSION_SECONDS = 8 * 3600
PASSWORD_MIN = 8
MAX_FAILURES, FAILURE_WINDOW = 5, 60           # wrong passwords per minute, for everybody together
PAGE_SIZE = 10

_sessions: dict[str, float] = {}               # sha256(token) -> expiry
_failures: deque[float] = deque()
_lock = threading.Lock()


# ------------------------------------------------------------------------ access

def _password() -> str | None:
    p = os.environ.get("ADMIN_PASSWORD", "")
    return p if len(p) >= PASSWORD_MIN else None


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def _signed_in(request: Request) -> bool:
    token = request.cookies.get(COOKIE)
    if not token or not _password():
        return False
    with _lock:
        return _sessions.get(_hash(token), 0) > time.time()


def require_admin(request: Request) -> None:
    if not _signed_in(request):
        raise HTTPException(401, "Signed out: the session has ended. Sign in again.")


access = APIRouter(prefix="/api/admin", tags=["admin"])
router = APIRouter(prefix="/api/admin", tags=["admin"], dependencies=[Depends(require_admin)])


class Login(BaseModel):
    password: str = Field(max_length=200)


@access.get("/session")
def session(request: Request):
    return {"configured": _password() is not None, "signed_in": _signed_in(request)}


@access.post("/login", status_code=204)
def login(body: Login, request: Request):
    expected = _password()
    if not expected:
        raise HTTPException(503, f"Sign-in unavailable: no admin password is set. Add ADMIN_PASSWORD (at least "
                                 f"{PASSWORD_MIN} characters) to the server's .env file, then restart the server.")
    now = time.time()
    with _lock:
        while _failures and _failures[0] < now - FAILURE_WINDOW:
            _failures.popleft()
        if len(_failures) >= MAX_FAILURES:
            raise HTTPException(429, "Not signed in: too many wrong passwords. Wait a minute, then try again.")
        if not secrets.compare_digest(_hash(body.password), _hash(expected)):
            _failures.append(now)
            raise HTTPException(401, "Not signed in: the password is wrong. Try again.")
        for k in [k for k, t in _sessions.items() if t <= now]:
            del _sessions[k]
        token = secrets.token_urlsafe(32)
        _sessions[_hash(token)] = now + SESSION_SECONDS
    r = Response(status_code=204)
    r.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, path="/api/admin", httponly=True,
                 samesite="strict", secure=request.url.scheme == "https")
    return r


@access.post("/logout", status_code=204)
def logout(request: Request):
    with _lock:
        _sessions.pop(_hash(request.cookies.get(COOKIE, "")), None)
    r = Response(status_code=204)
    r.delete_cookie(COOKIE, path="/api/admin")
    return r


# ----------------------------------------------------------------------- helpers

def _refuse(e: SourceError):
    raise HTTPException(e.status, str(e))


class _Db:
    """A store of its own per request: deletions run in a transaction, which must not mix with the
    questions being answered on the shared connection."""
    def __enter__(self) -> PostgresStore:
        try:
            runner.ensure_ready()
            self.store = PostgresStore()
        except Exception:
            log.exception("admin: database error")
            raise HTTPException(503, "Knowledge base unavailable: the database did not respond. "
                                     "Check that PostgreSQL is running, then try again.")
        return self.store

    def __exit__(self, *_):
        self.store.conn.close()


def _delete_indexed(product: str, sid: str | None = None) -> int:
    with _Db() as s:
        keys = [k for k, (_, x) in s.doc_index(product).items() if sid is None or x == sid]
        s.delete_documents(keys)
        if keys:
            s.refresh_keyword_stats()
    return len(keys)


# ---------------------------------------------------------------------- products

class ProductCreate(BaseModel):
    name: str = Field(max_length=200)
    aliases: list[str] = Field(default_factory=list, max_length=20)


class ProductUpdate(BaseModel):
    aliases: list[str] = Field(max_length=20)


@router.get("/products")
def list_products():
    with _Db() as s:
        rows = s.conn.execute("SELECT product, source_id, count(*), sum(n_chunks), max(updated_at) "
                              "FROM documents GROUP BY 1, 2").fetchall()
    indexed = {(p, sid): {"documents": d, "passages": c, "updated_at": u.isoformat()}
               for p, sid, d, c, u in rows}
    jobs = runner.latest()
    out = []
    for name, cfg in prod.configs().items():
        items = []
        for src in cfg["sources"]:
            sid = source_id(src)
            loc = location(src)
            items.append({
                "id": sid, "type": src["type"], "title": src.get("title", ""), "location": loc,
                "url": f"/api/source-file?path={quote(loc)}" if "path" in src else loc,
                "is_file": "path" in src,
                "source_type": src.get("source_type") or {"pdf": "brochure", "web_page": "web"}.get(src["type"]),
                "skip_pages": ", ".join(map(str, src.get("skip_pages", []))),
                "columns": src.get("layout") == "blocks", "selector": src.get("selector", ""),
                **indexed.get((name, sid), {"documents": 0, "passages": 0, "updated_at": None}),
                "job": jobs.get((name, sid))})
        out.append({"name": name, "aliases": cfg.get("aliases", []), "sources": items})
    return out


@router.post("/products", status_code=201)
def create_product(body: ProductCreate):
    try:
        sources.create_product(body.name, body.aliases)
    except SourceError as e:
        _refuse(e)


@router.patch("/products/{product}", status_code=204)
def update_product(product: str, body: ProductUpdate):
    try:
        sources.update_product(product, body.aliases)
    except SourceError as e:
        _refuse(e)


@router.delete("/products/{product}")
def delete_product(product: str):
    try:
        runner.refuse_if_busy(product)
        sources.get_product(product)
        removed = _delete_indexed(product)      # first: if the database fails, nothing has changed
        sources.delete_product(product)
    except SourceError as e:
        _refuse(e)
    return {"removed": removed}


# ----------------------------------------------------------------------- sources

class Options(BaseModel):
    source_type: str | None = None
    skip_pages: str | None = Field(None, max_length=500)
    columns: bool | None = None
    selector: str | None = Field(None, max_length=300)


class LinkCreate(Options):
    type: str
    title: str = Field(max_length=500)
    url: str = Field(max_length=2000)


class SourceUpdate(Options):
    title: str | None = Field(None, max_length=500)


@router.post("/products/{product}/sources", status_code=201)
def add_link(product: str, body: LinkCreate):
    try:
        sid = sources.add_link(product, body.type, body.title, body.url, body.model_dump())
        return {"id": sid, "job": runner.submit(product, sid, refresh=True)}
    except SourceError as e:
        _refuse(e)


async def _receive(request: Request):
    """Write the request body to a temporary file, up to the size limit."""
    tmp, size = sources.new_upload(), 0
    try:
        with tmp.open("wb") as f:
            async for part in request.stream():
                size += len(part)
                if size > MAX_UPLOAD_MB * 1024 * 1024:
                    raise SourceError(f"File not added: it is larger than {MAX_UPLOAD_MB} MB. Split it.", 413)
                f.write(part)
    except BaseException:                        # too large, or the browser went away
        tmp.unlink(missing_ok=True)
        raise
    return tmp


@router.post("/products/{product}/files", status_code=201)
async def add_file(request: Request, product: str, title: str = Query(max_length=500),
                   filename: str = Query(max_length=300), source_type: str = "docs",
                   skip_pages: str = Query("", max_length=500), columns: bool = False):
    """Add a PDF: the request body is the file itself."""
    tmp = None
    try:
        sources.get_product(product)
        tmp = await _receive(request)
        options = {"source_type": source_type, "skip_pages": skip_pages, "columns": columns}
        sid = await run_in_threadpool(sources.add_pdf, product, tmp, filename, title, options)
        return {"id": sid, "job": await run_in_threadpool(runner.submit, product, sid, False)}
    except SourceError as e:
        _refuse(e)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


@router.put("/products/{product}/sources/{sid}/file")
async def replace_file(request: Request, product: str, sid: str,
                       title: str | None = Query(None, max_length=500), source_type: str | None = None,
                       skip_pages: str | None = Query(None, max_length=500), columns: bool | None = None):
    """New version of a PDF (the request body is the file itself), with its title and settings if
    they change too."""
    tmp = None
    try:
        sources.get_source(product, sid)
        runner.refuse_if_busy(product, sid)
        tmp = await _receive(request)
        options = {"source_type": source_type, "skip_pages": skip_pages, "columns": columns}
        await run_in_threadpool(sources.replace_pdf, product, sid, tmp, title, options)
        return {"id": sid, "job": await run_in_threadpool(runner.submit, product, sid, False)}
    except SourceError as e:
        _refuse(e)
    finally:
        if tmp:
            tmp.unlink(missing_ok=True)


@router.patch("/products/{product}/sources/{sid}")
def update_source(product: str, sid: str, body: SourceUpdate):
    try:
        runner.refuse_if_busy(product, sid)
        again = sources.update_source(product, sid, body.title, body.model_dump(exclude={"title"}))
        return {"id": sid, "job": runner.submit(product, sid, refresh=False) if again else None}
    except SourceError as e:
        _refuse(e)


@router.delete("/products/{product}/sources/{sid}")
def delete_source(product: str, sid: str):
    try:
        runner.refuse_if_busy(product, sid)
        sources.get_source(product, sid)
        removed = _delete_indexed(product, sid)
        sources.delete_source(product, sid)
    except SourceError as e:
        _refuse(e)
    return {"removed": removed}


@router.post("/products/{product}/sources/{sid}/ingest", status_code=202)
def ingest(product: str, sid: str):
    """Read the source again (downloading it again if it is on the web) and index what changed."""
    try:
        return {"job": runner.submit(product, sid, refresh=True)}
    except SourceError as e:
        _refuse(e)


@router.post("/jobs/{job_id}/cancel", status_code=202)
def cancel_job(job_id: int):
    if not runner.cancel(job_id):
        raise HTTPException(409, "Nothing to stop: indexing has already finished.")


# ------------------------------------------------------------- indexed documents

@router.get("/products/{product}/sources/{sid}/documents")
def list_documents(product: str, sid: str, q: str = Query("", max_length=200), page: int = Query(1, ge=1)):
    """What the assistant knows from one source: its pages, 10 at a time. q: words in the title or text."""
    like = "%" + q.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"
    where = "d.product=%s AND d.source_id=%s"
    args: list = [product, sid]
    if q.strip():
        where += " AND EXISTS (SELECT 1 FROM chunks c WHERE c.doc_key=d.doc_key AND c.text ILIKE %s)"
        args.append(like)                        # every passage starts with its title and section
    with _Db() as s:
        total = s.conn.execute(f"SELECT count(*) FROM documents d WHERE {where}", args).fetchone()[0]
        rows = s.conn.execute(
            "SELECT d.doc_key, d.source, d.n_chunks, d.updated_at, c.doc_title, c.section_title, c.page "
            "FROM documents d JOIN LATERAL (SELECT doc_title, section_title, page FROM chunks "
            "WHERE doc_key=d.doc_key LIMIT 1) c ON true "
            f"WHERE {where} ORDER BY c.doc_title, c.page, d.doc_key LIMIT %s OFFSET %s",
            [*args, PAGE_SIZE, (page - 1) * PAGE_SIZE]).fetchall()
    return {"total": total, "page": page, "page_size": PAGE_SIZE, "documents": [
        {"key": k, "title": t, "section": sec, "page": pg, "passages": n, "updated_at": u.isoformat(),
         "url": (src if src.startswith("http") else f"/api/source-file?path={quote(src)}")
                + (f"#page={pg}" if pg else "")}
        for k, src, n, u, t, sec, pg in rows]}


@router.get("/passages")
def list_passages(key: str = Query(max_length=2000)):
    """The passages of one document, as the assistant reads them."""
    with _Db() as s:
        rows = s.conn.execute("SELECT text FROM chunks WHERE doc_key=%s ORDER BY "
                              "split_part(chunk_id, '#', -1)::int", (key,)).fetchall()
    if not rows:
        raise HTTPException(404, "Document not found: it has been updated or deleted.")
    return [r[0] for r in rows]
