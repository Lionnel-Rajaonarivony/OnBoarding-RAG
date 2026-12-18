"""Vector store on PostgreSQL + pgvector.

Embeddings live in a `vector(768)` column; similarity search runs in SQL
(`<=>` = cosine distance) with an HNSW index. Score returned = 1 - distance,
i.e. cosine similarity, the same scale as before the migration.

`search_numpy` is kept only as a reference implementation to verify pgvector's
results (see scripts/compare_search.py).
"""
import os
from dataclasses import dataclass

import numpy as np
import psycopg

from .config import EMBED_DIM
from .models import Chunk

SCHEMA = f"""
CREATE TABLE IF NOT EXISTS documents (
    doc_key      text PRIMARY KEY,
    product      text NOT NULL,
    source_type  text NOT NULL,
    source       text NOT NULL,
    content_hash text NOT NULL,
    n_chunks     int  NOT NULL,
    updated_at   timestamptz NOT NULL DEFAULT now()
);
-- which [[sources]] entry of the product config it came from (sources.source_id)
ALTER TABLE documents ADD COLUMN IF NOT EXISTS source_id text;
CREATE INDEX IF NOT EXISTS documents_source_idx ON documents(product, source_id);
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
    embedding     vector({EMBED_DIM})
);
CREATE INDEX IF NOT EXISTS chunks_product_idx ON chunks(product);
CREATE INDEX IF NOT EXISTS chunks_doc_idx ON chunks(doc_key);
"""

HNSW_INDEX = ("CREATE INDEX IF NOT EXISTS chunks_embedding_hnsw "
              "ON chunks USING hnsw (embedding vector_cosine_ops)")

COLS = "chunk_id,doc_key,product,source_type,source,doc_title,section_title,page,text"


def _vec(v: np.ndarray) -> str:
    """pgvector text literal, e.g. '[0.1,0.2,...]' (avoids an extra adapter dependency)."""
    return "[" + ",".join(f"{x:.7g}" for x in v.astype(np.float32)) + "]"


@dataclass
class SearchHit:
    score: float              # cosine similarity to the query (always, for any retriever)
    chunk: Chunk
    via: str = "vector"       # "vector", "keyword" or "vector+keyword"


class PostgresStore:
    def __init__(self, url: str | None = None):
        # autocommit: reads don't hold a transaction open, and each `with
        # conn.transaction()` block is a real, committed transaction.
        self.conn = psycopg.connect(url or os.environ["DATABASE_URL"], autocommit=True)
        # when filtering by product, keep scanning the HNSW index until enough rows match
        self.conn.execute("SET hnsw.iterative_scan = strict_order")
        # HNSW is approximate; a wider search (default 40) improves recall on corpora with
        # many near-identical chunks (e.g. the 544 database-schema pages) at negligible cost.
        self.conn.execute("SET hnsw.ef_search = 200")

    # ---------------------------------------------------------------- schema
    def init_schema(self) -> None:
        if not self.conn.execute(
                "SELECT 1 FROM pg_extension WHERE extname='vector'").fetchone():
            raise RuntimeError("pgvector is not enabled in this database. As a superuser run: "
                               "CREATE EXTENSION vector;")
        kind = self.conn.execute(
            "SELECT udt_name FROM information_schema.columns "
            "WHERE table_name='chunks' AND column_name='embedding'").fetchone()
        if kind and kind[0] == "bytea":
            self._migrate_bytea_to_vector()
        with self.conn.transaction():
            self.conn.execute(SCHEMA)
        self.conn.execute(HNSW_INDEX)
        # keyword search: full-text vector (generated from the chunk text) + word statistics
        self.conn.execute(
            "ALTER TABLE chunks ADD COLUMN IF NOT EXISTS tsv tsvector "
            "GENERATED ALWAYS AS (to_tsvector('english', text)) STORED")
        self.conn.execute("CREATE INDEX IF NOT EXISTS chunks_tsv_idx ON chunks USING gin (tsv)")
        self.conn.execute("CREATE TABLE IF NOT EXISTS lexeme_stats "
                          "(word text PRIMARY KEY, ndoc int NOT NULL)")
        if not self.conn.execute("SELECT 1 FROM lexeme_stats LIMIT 1").fetchone():
            self.refresh_keyword_stats()

    def refresh_keyword_stats(self) -> None:
        """Recompute in how many chunks each word occurs (needed for IDF). Run after ingest."""
        with self.conn.transaction():
            self.conn.execute("DELETE FROM lexeme_stats")
            self.conn.execute("INSERT INTO lexeme_stats (word, ndoc) "
                              "SELECT word, ndoc FROM ts_stat('SELECT tsv FROM chunks')")

    def _migrate_bytea_to_vector(self) -> None:
        """One-off, in place: no re-embedding. The old column is kept as a nullable backup."""
        with self.conn.transaction():
            self.conn.execute("ALTER TABLE chunks RENAME COLUMN embedding TO embedding_bytea")
            self.conn.execute("ALTER TABLE chunks ALTER COLUMN embedding_bytea DROP NOT NULL")
            self.conn.execute(f"ALTER TABLE chunks ADD COLUMN embedding vector({EMBED_DIM})")
            rows = self.conn.execute("SELECT chunk_id, embedding_bytea FROM chunks").fetchall()
            with self.conn.cursor() as cur:
                cur.executemany(
                    "UPDATE chunks SET embedding=%s::vector WHERE chunk_id=%s",
                    [(_vec(np.frombuffer(b, dtype=np.float32)), cid) for cid, b in rows])
        print(f"migrated {len(rows)} embeddings from bytea to vector({EMBED_DIM})")

    # ---------------------------------------------------------------- writes
    def doc_index(self, product: str) -> dict[str, tuple[str, str | None]]:
        """{doc_key: (content_hash, source_id)} of a product."""
        rows = self.conn.execute(
            "SELECT doc_key, content_hash, source_id FROM documents WHERE product=%s", (product,))
        return {k: (h, s) for k, h, s in rows.fetchall()}

    def set_source(self, doc_key: str, source_id: str) -> None:
        self.conn.execute("UPDATE documents SET source_id=%s WHERE doc_key=%s", (source_id, doc_key))

    def replace_document(self, doc_key: str, product: str, source_type: str, source: str,
                         content_hash: str, chunks: list[Chunk], vectors: np.ndarray,
                         source_id: str | None = None) -> None:
        """Atomically swap a document's chunks (so a crash never leaves it half-written)."""
        assert vectors.shape == (len(chunks), EMBED_DIM)
        with self.conn.transaction():
            self.conn.execute("DELETE FROM documents WHERE doc_key=%s", (doc_key,))
            self.conn.execute(
                "INSERT INTO documents(doc_key,product,source_type,source,content_hash,n_chunks,"
                "source_id) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                (doc_key, product, source_type, source, content_hash, len(chunks), source_id))
            with self.conn.cursor() as cur:
                cur.executemany(
                    "INSERT INTO chunks(chunk_id,doc_key,product,source_type,source,doc_title,"
                    "section_title,page,text,embedding) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::vector)",
                    [(c.chunk_id, c.doc_key, c.product, c.source_type, c.source, c.doc_title,
                      c.section_title, c.page, c.text, _vec(v))
                     for c, v in zip(chunks, vectors)])

    def delete_documents(self, doc_keys: list[str]) -> None:
        if doc_keys:
            with self.conn.transaction():
                self.conn.execute("DELETE FROM documents WHERE doc_key = ANY(%s)", (doc_keys,))

    # ----------------------------------------------------------------- reads
    def search(self, query_vec: np.ndarray, k: int, product: str | None = None) -> list[SearchHit]:
        q = _vec(query_vec)
        rows = self.conn.execute(
            f"SELECT {COLS}, 1 - (embedding <=> %s::vector) AS score FROM chunks "
            "WHERE (%s::text IS NULL OR product = %s) AND embedding IS NOT NULL "
            "ORDER BY embedding <=> %s::vector LIMIT %s",
            (q, product, product, q, k)).fetchall()
        return [SearchHit(float(r[9]), Chunk(*r[:9])) for r in rows]

    def keyword_search(self, text: str, query_vec: np.ndarray, k: int,
                       product: str | None = None, max_df: float = 0.03) -> list[SearchHit]:
        """Full-text search on the query's *rare* words, scored by summed IDF.

        Postgres' ts_rank ignores how rare a word is, so frequent words ("cclas",
        "sample") would dominate. We keep only words occurring in <= max_df of the
        chunks and score each chunk by the sum of log(N / ndoc) of the words it contains:
        a minimal BM25-like ranking. Returns cosine similarity as the hit score.
        """
        rows = self.conn.execute(
            f"""
            WITH n AS (SELECT count(*)::float AS total FROM chunks),
            q AS (
                SELECT s.word, ln(n.total / s.ndoc) AS idf
                FROM unnest(to_tsvector('english', %(q)s)) t
                JOIN lexeme_stats s ON s.word = t.lexeme, n
                WHERE s.ndoc <= %(max_df)s * n.total
            ),
            tq AS (SELECT string_agg(quote_literal(word), ' | ')::tsquery AS query FROM q)
            SELECT {COLS}, 1 - (c.embedding <=> %(v)s::vector) AS sim, sc.score
            FROM chunks c, tq
            CROSS JOIN LATERAL (
                SELECT sum(q.idf) AS score FROM unnest(c.tsv) u JOIN q ON q.word = u.lexeme
            ) sc
            WHERE c.tsv @@ tq.query
              AND (%(p)s::text IS NULL OR c.product = %(p)s)
            ORDER BY sc.score DESC, sim DESC
            LIMIT %(k)s
            """,
            {"q": text, "v": _vec(query_vec), "p": product, "k": k, "max_df": max_df},
        ).fetchall()
        return [SearchHit(float(r[9]), Chunk(*r[:9]), via="keyword") for r in rows]

    def search_numpy(self, query_vec: np.ndarray, k: int,
                     product: str | None = None) -> list[SearchHit]:
        """Reference implementation (brute force in numpy) used to verify `search`."""
        rows = self.conn.execute(
            f"SELECT {COLS}, embedding::text FROM chunks "
            "WHERE (%s::text IS NULL OR product = %s) AND embedding IS NOT NULL",
            (product, product)).fetchall()
        mat = np.array([np.fromstring(r[9].strip("[]"), sep=",", dtype=np.float32)
                        for r in rows])
        scores = mat @ query_vec
        return [SearchHit(float(scores[i]), Chunk(*rows[i][:9]))
                for i in np.argsort(-scores)[:k]]

    def stats(self) -> list[tuple]:
        return self.conn.execute(
            "SELECT product, source_type, count(*) docs, sum(n_chunks) chunks "
            "FROM documents GROUP BY 1,2 ORDER BY 1,2").fetchall()
