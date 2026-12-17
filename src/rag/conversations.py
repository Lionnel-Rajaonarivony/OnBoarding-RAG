"""Saved conversations: users, conversations and their messages, in PostgreSQL.

Data model (see docs/architecture.md):
  users          one row per identity (today a browser, later the company platform's user id)
  conversations  belongs to one user; title, product, created/updated times
  messages       belongs to one conversation; ordered by `seq`; deleted with it (ON DELETE CASCADE)

A question and its answer are saved as a pair, in one transaction, before the answer is written:
the user message, then an assistant placeholder with status "pending". The placeholder is filled in
when the answer finishes ("complete"), is stopped by the user ("stopped") or fails ("error"). So the
order of messages is right even when two tabs ask in the same conversation at once, and a refresh
during an answer still shows the question. Placeholders left "pending" by a server crash are marked
"interrupted" when the server starts.

Every read and write takes the user's id and filters on it: a user can only reach their own
conversations; someone else's is reported as not found.
"""
import logging
import os
import re
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

log = logging.getLogger("rag.conversations")

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id           uuid PRIMARY KEY,
    identity     text NOT NULL UNIQUE,          -- "browser:<sha256 of the cookie>" (see identity.py)
    created_at   timestamptz NOT NULL DEFAULT now(),
    last_seen_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS conversations (
    id           uuid PRIMARY KEY,
    user_id      uuid NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title        text NOT NULL,
    title_source text NOT NULL DEFAULT 'auto' CHECK (title_source IN ('auto', 'user')),
    product      text NOT NULL,
    created_at   timestamptz NOT NULL DEFAULT now(),
    updated_at   timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS conversations_user_updated_idx ON conversations(user_id, updated_at DESC);
CREATE TABLE IF NOT EXISTS messages (
    id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    conversation_id uuid NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    seq             int  NOT NULL,
    role            text NOT NULL CHECK (role IN ('user', 'assistant')),
    content         text NOT NULL,
    status          text NOT NULL DEFAULT 'complete'
                    CHECK (status IN ('pending', 'complete', 'stopped', 'error', 'interrupted')),
    metadata        jsonb NOT NULL DEFAULT '{}',
    created_at      timestamptz NOT NULL DEFAULT now(),
    updated_at      timestamptz NOT NULL DEFAULT now(),
    UNIQUE (conversation_id, seq)
);
"""

DEFAULT_TITLE = "New conversation"
TITLE_MAX = 120          # characters, for a title typed by the user
AUTO_TITLE_MAX = 60      # characters, for a title made from the first question

CONV_COLS = "c.id, c.title, c.title_source, c.product, c.created_at, c.updated_at"


def auto_title(question: str) -> str:
    """A short title from the first question: whitespace collapsed, cut at a word boundary."""
    text = re.sub(r"\s+", " ", question).strip()
    if len(text) <= AUTO_TITLE_MAX:
        return text or DEFAULT_TITLE
    cut = text[:AUTO_TITLE_MAX + 1].rsplit(" ", 1)[0][:AUTO_TITLE_MAX]
    if len(cut) < AUTO_TITLE_MAX // 2:             # one very long word
        cut = text[:AUTO_TITLE_MAX]
    return cut.rstrip(" ,;:-") + "…"


def _iso(v):
    return v.isoformat() if isinstance(v, datetime) else v


def _conv_json(row: dict) -> dict:
    return {k: (str(v) if k == "id" else _iso(v)) for k, v in row.items()}


class ConversationStore:
    """Thread-safe: one connection, used by one thread at a time (operations take milliseconds).

    Kept separate from the shared retrieval connection, because a transaction on a connection
    that other threads also use would mix their statements into it.
    """

    def __init__(self, url: str | None = None):
        self.url = url or os.environ["DATABASE_URL"]
        self._conn: psycopg.Connection | None = None
        self._lock = threading.Lock()

    @contextmanager
    def _tx(self):
        """A connection inside a committed transaction, reconnecting if the old one died."""
        with self._lock:
            if self._conn is None or self._conn.closed or self._conn.broken:
                self._conn = psycopg.connect(self.url, autocommit=True, row_factory=dict_row)
            with self._conn.transaction():
                yield self._conn

    def close(self) -> None:
        with self._lock:
            if self._conn is not None:
                self._conn.close()

    # ---------------------------------------------------------------- schema
    def init_schema(self) -> None:
        with self._tx() as c:
            c.execute(SCHEMA)
            # answers that were being written when the server stopped will never finish
            n = c.execute("UPDATE messages SET status='interrupted', updated_at=now() "
                          "WHERE status='pending'").rowcount
        if n:
            log.info("marked %d unfinished answer(s) as interrupted", n)

    # ----------------------------------------------------------------- users
    def ensure_user(self, identity: str) -> uuid.UUID:
        with self._tx() as c:
            row = c.execute(
                "INSERT INTO users(id, identity) VALUES (%s, %s) "
                "ON CONFLICT (identity) DO UPDATE SET last_seen_at = now() RETURNING id",
                (uuid.uuid4(), identity)).fetchone()
        return row["id"]

    # --------------------------------------------------------- conversations
    def list_for_user(self, user_id: uuid.UUID, limit: int = 200) -> list[dict]:
        with self._tx() as c:
            rows = c.execute(
                f"SELECT {CONV_COLS}, "
                "(SELECT count(*) FROM messages m WHERE m.conversation_id = c.id) AS message_count "
                "FROM conversations c WHERE c.user_id = %s "
                "ORDER BY c.updated_at DESC, c.created_at DESC LIMIT %s",
                (user_id, limit)).fetchall()
        return [_conv_json(r) for r in rows]

    def create(self, user_id: uuid.UUID, product: str, title: str | None = None) -> dict:
        with self._tx() as c:
            row = c.execute(
                "INSERT INTO conversations AS c (id, user_id, title, title_source, product) "
                f"VALUES (%s, %s, %s, %s, %s) RETURNING {CONV_COLS}",
                (uuid.uuid4(), user_id, title or DEFAULT_TITLE, "user" if title else "auto",
                 product)).fetchone()
        return {**_conv_json(row), "message_count": 0}

    def get(self, user_id: uuid.UUID, conversation_id: uuid.UUID) -> dict | None:
        """The conversation with all its messages, oldest first; None if not this user's."""
        with self._tx() as c:
            row = c.execute(f"SELECT {CONV_COLS} FROM conversations c WHERE c.id=%s AND c.user_id=%s",
                            (conversation_id, user_id)).fetchone()
            if not row:
                return None
            msgs = c.execute(
                "SELECT id, seq, role, content, status, metadata, created_at, updated_at "
                "FROM messages WHERE conversation_id=%s ORDER BY seq", (conversation_id,)).fetchall()
        return {**_conv_json(row), "message_count": len(msgs),
                "messages": [{k: _iso(v) for k, v in m.items()} for m in msgs]}

    def rename(self, user_id: uuid.UUID, conversation_id: uuid.UUID, title: str) -> dict | None:
        """Renaming doesn't change updated_at: the list stays ordered by conversation activity."""
        with self._tx() as c:
            row = c.execute(
                "UPDATE conversations AS c SET title=%s, title_source='user' "
                f"WHERE c.id=%s AND c.user_id=%s RETURNING {CONV_COLS}",
                (title, conversation_id, user_id)).fetchone()
        return _conv_json(row) if row else None

    def delete(self, user_id: uuid.UUID, conversation_id: uuid.UUID) -> bool:
        """Deletes the conversation and, by cascade, its messages."""
        with self._tx() as c:
            return c.execute("DELETE FROM conversations WHERE id=%s AND user_id=%s",
                             (conversation_id, user_id)).rowcount == 1

    # -------------------------------------------------------------- messages
    def start_turn(self, user_id: uuid.UUID, conversation_id: uuid.UUID, question: str,
                   product: str, history_turns: int, history_chars: int):
        """Save a question and its pending answer; return (history, assistant message id).

        history = the conversation's last finished turns before this question, oldest first, as
        (question, answer) pairs for the planner. None if the conversation isn't this user's.
        """
        with self._tx() as c:
            # the row lock serialises concurrent questions in one conversation (seq numbering)
            conv = c.execute("SELECT title_source FROM conversations WHERE id=%s AND user_id=%s "
                             "FOR UPDATE", (conversation_id, user_id)).fetchone()
            if not conv:
                return None
            rows = c.execute(
                "SELECT q.content AS question, a.content AS answer FROM messages q "
                "JOIN messages a ON a.conversation_id = q.conversation_id AND a.seq = q.seq + 1 "
                "WHERE q.conversation_id=%s AND q.role='user' AND a.role='assistant' "
                "AND a.status='complete' ORDER BY q.seq DESC LIMIT %s",
                (conversation_id, history_turns)).fetchall()
            history = [(r["question"], r["answer"][:history_chars]) for r in reversed(rows)]
            last = c.execute("SELECT coalesce(max(seq), 0) AS n FROM messages WHERE conversation_id=%s",
                             (conversation_id,)).fetchone()["n"]
            meta = Jsonb({"product": product})
            c.execute("INSERT INTO messages(conversation_id, seq, role, content, metadata) "
                      "VALUES (%s, %s, 'user', %s, %s)", (conversation_id, last + 1, question, meta))
            answer_id = c.execute(
                "INSERT INTO messages(conversation_id, seq, role, content, status, metadata) "
                "VALUES (%s, %s, 'assistant', '', 'pending', %s) RETURNING id",
                (conversation_id, last + 2, meta)).fetchone()["id"]
            if conv["title_source"] == "auto" and last == 0:
                c.execute("UPDATE conversations SET title=%s WHERE id=%s",
                          (auto_title(question), conversation_id))
            c.execute("UPDATE conversations SET product=%s, updated_at=now() WHERE id=%s",
                      (product, conversation_id))
        return history, answer_id

    def finish_turn(self, message_id: int, status: str, content: str, metadata: dict) -> None:
        """Fill in the answer placeholder (no-op if the conversation was deleted meanwhile)."""
        with self._tx() as c:
            row = c.execute(
                "UPDATE messages SET status=%s, content=%s, metadata = metadata || %s, updated_at=now() "
                "WHERE id=%s RETURNING conversation_id",
                (status, content, Jsonb(metadata), message_id)).fetchone()
            if row:
                c.execute("UPDATE conversations SET updated_at=now() WHERE id=%s",
                          (row["conversation_id"],))
