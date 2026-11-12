"""Vector store on plain PostgreSQL (no pgvector).

Embeddings are stored as float32 bytes (bytea). Search loads the unit-length
vectors into a numpy matrix and ranks by dot product (== cosine similarity).
With a few thousand chunks this takes milliseconds. To move to pgvector later,
only this file needs to change: keep the same method signatures.
"""
import os
from dataclasses import dataclass

import numpy as np
import psycopg

from .config import EMBED_DIM
from .models import Chunk

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    doc_key      text PRIMARY KEY,
    product      text NOT NULL,
    source_type  text NOT NULL,
    source       text NOT NULL,
    content_hash text NOT NULL,
    n_chunks     int  NOT NULL,
    updated_at   timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS chunks (
    chunk_id      text PRIMARY KEY,
    doc_key       text NOT NULL REFERENCES documents(doc_key) ON DELETE CASCADE,
    product       text NOT NULL,
    source_type   text NOT NULL,
    source        text NOT NULL,
    doc_title     text NOT NULL,
    section_title text NOT NULL,
    page          int,
    text          text NOT NULL,
    embedding     bytea NOT NULL
);
CREATE INDEX IF NOT EXISTS chunks_product_idx ON chunks(product);
CREATE INDEX IF NOT EXISTS chunks_doc_idx ON chunks(doc_key);
"""


@dataclass
class SearchHit:
    score: float
    chunk: Chunk


class PostgresStore:
    def __init__(self, url: str | None = None):
        # autocommit: reads don't hold a transaction open, and each `with
        # conn.transaction()` block is a real, committed transaction.
        self.conn = psycopg.connect(url or os.environ["DATABASE_URL"], autocommit=True)
        self._cache: dict[str | None, tuple[list[Chunk], np.ndarray]] = {}

    def init_schema(self) -> None:
        with self.conn.transaction():
            self.conn.execute(SCHEMA)

    # ---------------------------------------------------------------- writes
    def doc_hashes(self, product: str) -> dict[str, str]:
        rows = self.conn.execute(
            "SELECT doc_key, content_hash FROM documents WHERE product=%s", (product,))
        return dict(rows.fetchall())

    def replace_document(self, doc_key: str, product: str, source_type: str, source: str,
                         content_hash: str, chunks: list[Chunk], vectors: np.ndarray) -> None:
        """Atomically swap a document's chunks (so a crash never leaves it half-written)."""
        assert vectors.shape == (len(chunks), EMBED_DIM)
        with self.conn.transaction():
            self.conn.execute("DELETE FROM documents WHERE doc_key=%s", (doc_key,))
            self.conn.execute(
                "INSERT INTO documents(doc_key,product,source_type,source,content_hash,n_chunks)"
                " VALUES (%s,%s,%s,%s,%s,%s)",
                (doc_key, product, source_type, source, content_hash, len(chunks)))
            with self.conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO chunks(chunk_id,doc_key,product,source_type,source,doc_title,"
                    "section_title,page,text,embedding) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    [(c.chunk_id, c.doc_key, c.product, c.source_type, c.source, c.doc_title,
                      c.section_title, c.page, c.text, v.astype(np.float32).tobytes())
                     for c, v in zip(chunks, vectors)])
        self._cache.clear()

    def delete_documents(self, doc_keys: list[str]) -> None:
        if doc_keys:
            with self.conn.transaction():
                self.conn.execute("DELETE FROM documents WHERE doc_key = ANY(%s)", (doc_keys,))
            self._cache.clear()

    # ----------------------------------------------------------------- reads
    def _load(self, product: str | None) -> tuple[list[Chunk], np.ndarray]:
        if product in self._cache:
            return self._cache[product]
        sql = ("SELECT chunk_id,doc_key,product,source_type,source,doc_title,section_title,"
               "page,text,embedding FROM chunks")
        rows = self.conn.execute(sql + (" WHERE product=%s" if product else ""),
                                 (product,) if product else ()).fetchall()
        chunks = [Chunk(*r[:9]) for r in rows]
        mat = (np.vstack([np.frombuffer(r[9], dtype=np.float32) for r in rows])
               if rows else np.zeros((0, EMBED_DIM), dtype=np.float32))
        self._cache[product] = (chunks, mat)
        return chunks, mat

    def search(self, query_vec: np.ndarray, k: int, product: str | None = None) -> list[SearchHit]:
        chunks, mat = self._load(product)
        if not chunks:
            return []
        scores = mat @ query_vec
        top = np.argsort(-scores)[:k]
        return [SearchHit(float(scores[i]), chunks[i]) for i in top]

    def stats(self) -> list[tuple]:
        return self.conn.execute(
            "SELECT product, source_type, count(*) docs, sum(n_chunks) chunks "
            "FROM documents GROUP BY 1,2 ORDER BY 1,2").fetchall()
