# Architecture

## Goals that shaped the design
1. **Grounded answers only.** The assistant uses the product's knowledge base, cites passages, and refuses when the material is insufficient. It is a learning aid for new hires, so a wrong confident answer is worse than "I don't know".
2. **Transparent.** Every answer can be traced to retrieved passages, scores and source URLs (`--debug`).
3. **Modular and multi-product.** Ingestion and Q&A are separate programs that share only the database. A new Datamine product is a new `products/<name>.toml`.
4. **Local and cheap to re-run.** Ollama models, a local Postgres, and incremental ingestion that never re-processes unchanged content.
5. **Educational.** Plain components (no RAG framework) so each step can be read, measured and replaced.

## Components
```
products/
  cclas.toml               sources + caption glossary for one product
src/rag/
  config.py                every tunable setting; .env and product-config loaders
  models.py                Document, Chunk, TocEntry dataclasses
  loaders/
    pdf.py                 PDF -> one Document per page (PyMuPDF)
    flare_web.py           MadCap Flare docs site: TOC parser, polite cached crawler, HTML -> text
    youtube.py             YouTube playlist: captions -> cleaned, time-stamped Documents
  chunking.py              heading-aware chunks, doc keys, content hashes
  embeddings.py            nomic-embed-text via Ollama (task prefixes, normalised vectors)
  store.py                 PostgresStore: schema, upsert, vector search, keyword search
  ingest.py                sources -> chunks -> embeddings -> store, incremental
  query_planner.py         LLM call: standalone question + focused search queries
  retriever.py             hybrid search, fusion, multi-query merge, score gate
  prompt.py                grounding system prompt, context blocks, citation labels
  generator.py             streaming answer from llama3.1:8b
  pipeline.py              plan -> retrieve -> gate -> generate (used by CLI and evaluation)
  cli.py                   interactive loop, debug output, cited-sources list
  api.py                   FastAPI: JSON + streaming (SSE) endpoints, serves web/ and /assets
web/                       HTML/CSS/JS chat interface, styled with the Datamine graphic charter
charte-graphique/          Datamine graphic charter; its assets/ (logo, icons) are served at /assets
scripts/                   entry points (see operations.md)
eval/questions.json        evaluation set; results in eval/results/
```

## Data flow
**Ingestion** (`scripts/ingest.py`):
1. `iter_documents` reads each `[[sources]]` entry of the product config and calls the matching loader. Every loader yields `Document`s, one per brochure page, docs topic or video segment.
2. For each document, `doc_key` (stable identity) and `doc_hash` (SHA-256 of the content and chunker version) are computed. If the stored hash is the same, the document is skipped.
3. Otherwise the document is chunked, the chunks are embedded, and `replace_document` swaps the old chunks for the new ones in a single transaction.
4. After a full run, documents that no longer exist in any source are deleted, and keyword statistics are refreshed.

**Question answering** (`pipeline.run`):
1. **Plan.** An LLM call turns the message and the last two turns into a standalone question plus 1–3 search queries.
2. **Retrieve.** Each query runs a vector search and a keyword search, fused with RRF. The per-query lists are merged round-robin, with at most 2 chunks per page, until 6 passages are chosen.
3. **Gate.** If the standalone question's best vector similarity is below `MIN_SCORE` (0.71), the system refuses without calling the LLM.
4. **Generate.** The system prompt and the numbered passages are sent to the model, and the answer is streamed. The CLI then lists only the passages actually cited.

## Data model (PostgreSQL)
| Table | Purpose | Key columns |
|---|---|---|
| `documents` | one row per source document; drives change detection | `doc_key` PK, `product`, `source_type`, `source`, `content_hash`, `n_chunks`, `updated_at` |
| `chunks` | retrievable passages | `chunk_id` PK, `doc_key` FK (cascade delete), `product`, `source_type` (`brochure`/`docs`/`video`), `source` (URL or path), `doc_title`, `section_title`, `page`, `text`, `embedding vector(768)`, `tsv` (generated `to_tsvector('english', text)`) |
| `lexeme_stats` | document frequency per word, for keyword IDF | `word`, `ndoc` |

Indexes:
- HNSW on `embedding` (`vector_cosine_ops`);
- GIN on `tsv`;
- B-tree on `product` and `doc_key`.

Session settings: `hnsw.ef_search = 200` for recall, and `hnsw.iterative_scan = strict_order` so filtered queries still return k rows.

Identifiers:
- `doc_key` = `product|source[|pN]`, for example `CCLAS|https://docs…/Maintain-pricing-schedules.htm` or `CCLAS|data/CCLAS-Brochure_EN_250227.pdf|p2`. A video segment's source includes its timestamp (`…watch?v=ID&t=664s`).
- `chunk_id` = `doc_key#n`.

## Key design decisions
| Decision | Why | Alternatives considered |
|---|---|---|
| **PostgreSQL + pgvector** | Persistent, transactional, SQL-filterable metadata, full-text search in the same database. One store for vectors, keywords and change tracking. | ChromaDB and FAISS have no wheels for Python 3.15 (onnxruntime, faiss). A pure-Postgres numpy fallback was used until pgvector was compiled; it remains as `search_numpy` for verification. |
| **No RAG framework** | Every step is visible and replaceable, which suits an educational prototype. | LangChain and LlamaIndex: more magic, more dependencies. |
| **Crawl the Flare TOC, not links** | The site publishes its full table of contents as JS files: every topic, title and breadcrumb, with no guessing. | Link-following finds duplicates and misses orphan pages. |
| **Breadcrumb in chunk text** | `title \| breadcrumb \| heading` prefixes give each chunk context (for example "Configuration > Pricing Configuration"), which improves both embeddings and citations. | Bare chunks: ambiguous for short topics. |
| **Content hash per document** | Re-ingest touches only what changed. Bumping `CHUNKER_VERSION` forces a rebuild. | Timestamp-based: the docs site exposes no reliable dates. |
| **Hybrid search (vector + keyword)** | Embeddings blur exact identifiers (`clsBOProduct`, `3.0.6`). Keyword search on *rare* words recovers them. | Vector only: missed 3 of 29 evaluation questions. |
| **Query planner** | Long, multi-part and follow-up questions embed poorly. Focused queries fix roadmap and "tell me more" questions. | A single raw query: refused beginner roadmap questions. |
| **Score gate on the user's own question** | A cheap refusal path that cannot be fooled by planner queries that drift toward the corpus. | Gate on the best of all queries: let off-topic questions through. |
| **One config file per product** | New products need no code changes. | Hard-coded sources. |
| **TOML config** | Standard library (`tomllib`). | YAML: PyYAML has no wheel for Python 3.15. |

## Extending
- **New product:** see [sources-and-ingestion.md#adding-a-product](sources-and-ingestion.md#adding-a-product).
- **New source type:** write a loader that yields `Document`s and add a branch in `ingest.iter_documents`.
- **Different models:** `EMBED_MODEL`/`EMBED_DIM` and `LLM_MODEL` in `config.py`. Changing the embedding model requires re-embedding: bump `CHUNKER_VERSION` and recreate the `embedding` column if the dimension changes. `generator.py` and `query_planner.py` are the only LLM call sites, so a hosted model needs changes only there.
