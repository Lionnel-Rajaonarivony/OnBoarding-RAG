"""Background indexing for the admin panel: one job = bring one source up to date.

Jobs run one at a time, in order, in one thread of the API server, each with its own database
connection. Embeddings run on the CPU so that questions can still be answered meanwhile. The table
`ingest_jobs` keeps the history; the progress of the running job is only held in memory.
"""
import functools
import logging
import os
import queue
import threading

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from . import products as prod
from . import usage
from .config import QUERY_EMBED_OPTIONS
from .embeddings import embed_documents
from .ingest import Cancelled, assign_sources, ingest_source
from .loaders.report import Report
from .sources import SourceError, get_product, get_source
from .store import PostgresStore

log = logging.getLogger("rag.jobs")

SCHEMA = """
CREATE TABLE IF NOT EXISTS ingest_jobs (
    id          bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    product     text NOT NULL,
    source_id   text NOT NULL,
    title       text NOT NULL,
    refresh     boolean NOT NULL,              -- download again, or only re-read the copy on disk
    status      text NOT NULL DEFAULT 'queued' CHECK (status IN
                ('queued', 'running', 'done', 'warning', 'failed', 'cancelled', 'interrupted')),
    message     text NOT NULL DEFAULT '',      -- one sentence for the admin
    problems    jsonb NOT NULL DEFAULT '[]',   -- pages that could not be read
    stats       jsonb NOT NULL DEFAULT '{}',   -- new / changed / unchanged / removed documents
    created_at  timestamptz NOT NULL DEFAULT now(),
    started_at  timestamptz,
    finished_at timestamptz
);
CREATE INDEX IF NOT EXISTS ingest_jobs_source_idx ON ingest_jobs(product, source_id, id DESC);
"""
MAX_PROBLEMS = 50            # kept per job


class _JobReport(Report):
    def __init__(self, job_id: int, progress: dict):
        super().__init__()
        self.job_id, self._progress = job_id, progress

    def log(self, message: str) -> None:
        log.info("job %s: %s", self.job_id, message)

    def progress(self, done: int, total: int | None = None) -> None:
        self._progress[self.job_id] = {"done": done, "total": total}


class JobRunner:
    def __init__(self):
        self._queue: queue.Queue[int] = queue.Queue()
        self._progress: dict[int, dict] = {}
        self._active: dict[int, tuple[str, str]] = {}      # queued or running: job -> (product, source)
        self._cancel: set[int] = set()
        self._lock = threading.RLock()
        self._thread: threading.Thread | None = None
        self._ready = False

    # ----------------------------------------------------------------- database
    def _db(self) -> psycopg.Connection:
        return psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row)

    def ensure_ready(self) -> None:
        """Create or upgrade the tables and start the worker (at server start, else on first use)."""
        with self._lock:
            if self._ready:
                return
            store = PostgresStore()
            try:
                store.init_schema()
                store.conn.execute(SCHEMA)
                store.conn.execute(
                    "UPDATE ingest_jobs SET status='interrupted', finished_at=now(), message="
                    "'Stopped: the server was restarted. Update the source again.' "
                    "WHERE status IN ('queued', 'running')")
                for cfg in prod.configs().values():
                    assign_sources(cfg, store)
            finally:
                store.conn.close()
            self._thread = threading.Thread(target=self._work, daemon=True, name="ingest-jobs")
            self._thread.start()
            self._ready = True

    # ------------------------------------------------------------------ actions
    def busy(self, product: str, source_id: str | None = None) -> bool:
        with self._lock:
            return any(p == product and source_id in (None, s) for p, s in self._active.values())

    def refuse_if_busy(self, product: str, source_id: str | None = None) -> None:
        if self.busy(product, source_id):
            raise SourceError("Nothing changed: indexing is in progress. Wait for it to finish, or stop it.", 409)

    def submit(self, product: str, source_id: str, refresh: bool) -> int:
        src = get_source(product, source_id)
        self.ensure_ready()
        with self._lock:
            self.refuse_if_busy(product, source_id)
            with self._db() as c:
                job = c.execute(
                    "INSERT INTO ingest_jobs(product, source_id, title, refresh) VALUES (%s,%s,%s,%s) "
                    "RETURNING id", (product, source_id, src.get("title", ""), refresh)).fetchone()["id"]
            self._active[job] = (product, source_id)
            self._queue.put(job)
        return job

    def cancel(self, job_id: int) -> bool:
        """Ask a job to stop: at once if queued, after the current page if running."""
        with self._lock:
            if job_id not in self._active:
                return False
            self._cancel.add(job_id)
            return True

    def latest(self) -> dict[tuple[str, str], dict]:
        """The last job of every source, with the live progress of the running one."""
        self.ensure_ready()
        with self._db() as c:
            rows = c.execute("SELECT DISTINCT ON (product, source_id) * FROM ingest_jobs "
                             "ORDER BY product, source_id, id DESC").fetchall()
        out = {}
        for r in rows:
            key = (r.pop("product"), r.pop("source_id"))
            for k in ("created_at", "started_at", "finished_at"):
                r[k] = r[k].isoformat() if r[k] else None
            out[key] = {**r, "progress": self._progress.get(r["id"]), "stopping": r["id"] in self._cancel}
        return out

    # ------------------------------------------------------------------- worker
    def _work(self) -> None:
        while True:
            job_id = self._queue.get()
            try:
                self._run(job_id)
            except Exception:                    # e.g. database down: the next job may work
                log.exception("job %s could not be run or recorded", job_id)
            finally:
                with self._lock:
                    self._active.pop(job_id, None)
                    self._progress.pop(job_id, None)
                    self._cancel.discard(job_id)

    def _run(self, job_id: int) -> None:
        with self._db() as c:
            job = c.execute("UPDATE ingest_jobs SET status='running', started_at=now() WHERE id=%s "
                            "RETURNING *", (job_id,)).fetchone()
        report = _JobReport(job_id, self._progress)
        stats: dict = {}
        with usage.meter() as m:
            try:
                if job_id in self._cancel:
                    raise Cancelled
                src = get_source(job["product"], job["source_id"])
                store = PostgresStore()
                try:
                    stats = ingest_source(
                        get_product(job["product"]), src, store, refresh=job["refresh"], report=report,
                        cancelled=lambda: job_id in self._cancel,
                        embed=functools.partial(embed_documents, options=QUERY_EMBED_OPTIONS))
                finally:
                    store.conn.close()
                status, message = self._outcome(stats, report.problems)
            except Cancelled:
                status, message = "cancelled", "Stopped. What was already indexed is kept."
            except SourceError as e:             # deleted before its turn
                status, message = "failed", str(e)
            except Exception as e:
                log.exception("job %s failed", job_id)
                status = "failed"
                message = f"Source not indexed: {_reason(e)}. Its previous content is kept."
        with self._db() as c:
            c.execute("UPDATE ingest_jobs SET status=%s, message=%s, problems=%s, stats=%s, "
                      "finished_at=now() WHERE id=%s",
                      (status, message, Jsonb(report.problems[:MAX_PROBLEMS]), Jsonb(stats), job_id))
        if stats:
            usage.log_run("ingest", m, product=job["product"], problems=len(report.problems), **stats)

    @staticmethod
    def _outcome(stats: dict, problems: list[str]) -> tuple[str, str]:
        done = ", ".join(f"{stats[k]} {k}" for k in ("new", "changed", "removed") if stats[k]) or "no change"
        if problems:
            return "warning", (f"Indexed ({done}), but part of the source could not be read. "
                               "Nothing was removed. Update the source again later.")
        return "done", f"Indexed: {done}."


def _reason(e: Exception) -> str:
    """A short cause for the admin; the details are in the server log."""
    name = type(e).__name__
    if isinstance(e, ConnectionError):
        return "Ollama is not reachable (check that it is running)"
    if name in ("ConnectError", "ConnectTimeout", "ReadTimeout", "ReadError"):
        return "the site did not answer"
    if name == "HTTPStatusError":
        return f"the site answered with error {e.response.status_code}"
    if isinstance(e, psycopg.Error):
        return "the database did not respond"
    if isinstance(e, ValueError):
        return str(e).rstrip(".")[:200]
    if isinstance(e, FileNotFoundError):
        return "the file is missing on the server"
    return f"unexpected error ({name}, see the server log)"


runner = JobRunner()
