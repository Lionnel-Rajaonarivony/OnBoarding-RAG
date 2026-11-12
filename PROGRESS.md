# CCLAS RAG Prototype: Progress and Test Guide

_Last updated: 2026-11-12_

## 1. What we did so far

### Environment findings
| Item | Finding |
|---|---|
| Python | 3.15.2, very new. Several packages have no wheels (`onnxruntime`, `faiss-cpu`, `hnswlib`, `pyyaml`), which ruled out ChromaDB and FAISS. |
| Ollama | 0.40.16 with `llama3.1:8b` and `nomic-embed-text` (nothing downloaded). |
| PostgreSQL | 17, running as a Windows service. **`pgvector` could not be installed** (no admin rights, no C++ compiler, no Windows binaries), so we use the plain-Postgres fallback. |
| Venv | `.venv/` with: pymupdf, beautifulsoup4, lxml, numpy, httpx, ollama, psycopg[binary]. |

### Knowledge sources
- **Brochure PDF:** 16 pages, about 13k characters of real text (no OCR needed). One Document per page; the repeating header (e.g. `CCLAS: KEY FEATURES`) becomes the section title, printed page numbers are stripped, and the contact page 16 is skipped.
- **Official docs:** a MadCap Flare "WebHelp2" site. We did **not** follow links. The site publishes its own table of contents (`Data/HelpSystem.xml` → `Data/Tocs/CCLAS_EL_Online_Help.js` + 6 chunk files), which lists every topic URL, title and hierarchy.
  - `robots.txt` and `sitemap.xml` return 404, so there are no declared restrictions. We still crawl politely: descriptive User-Agent, 0.5 s delay, one request per URL, and an on-disk cache (re-runs make 0 requests).
  - Unknown URLs return HTTP 200 with a "404" page, so the crawler checks content, not just the status code.
  - **Result: all 1,439 topics fetched, with 0 failures.** About 3.2M characters; 1,420 have a TOC breadcrumb.
  - Composition: Appendices 544 (API and DB schema), Operations 266, Screens-V2 235, Configuration 231, Knowledge Base 58, Customisation 35, Mobile 26, Screens-V3 12, Release Notes 10, other 22.

### Architecture (implemented)
```
products/cclas.toml        sources config (adding a product = a new toml)
src/rag/
  config.py                models, chunk sizes, prefixes, TOP_K, MIN_SCORE, .env loader
  models.py                Document, Chunk, TocEntry dataclasses
  loaders/pdf.py           PDF -> Documents (per page)
  loaders/flare_web.py     Flare TOC parser + polite cached crawler + HTML text extraction
  chunking.py              heading-aware chunks (<=1500 chars, 150 overlap), title/breadcrumb prefix
  embeddings.py            Ollama nomic-embed-text, task prefixes, unit-normalised vectors
  store.py                 PostgresStore: embeddings as bytea float32, cosine via numpy
  ingest.py                sources -> chunks -> embeddings -> store, with change detection
  retriever.py             question -> ranked hits (+ score threshold guard)
  prompt.py                grounding system prompt + numbered context + source labels
  generator.py             streaming llama3.1:8b call (num_ctx=8192, temperature 0.1)
  cli.py                   interactive loop, /debug
scripts/
  setup_db.py  ingest.py  ask.py  crawl_check.py
```
Ingestion (`scripts/ingest.py`) and Q&A (`scripts/ask.py`) are separate programs that share only the database.

### Key design decisions
- **Postgres without pgvector:** a table of chunks with metadata, with embeddings stored as bytes. Search loads vectors into numpy and takes a dot product (vectors are unit length, so that equals cosine similarity). Only `store.py` would change to move to pgvector later.
- **Change detection:** each document is stored with a SHA-256 of its text, title and chunker version. Re-ingesting skips unchanged documents, re-embeds changed ones, and deletes documents that disappeared. Each document is swapped atomically, so a crash never leaves it half-written, and the ingest is resumable.
- **nomic prefixes:** `search_document:` for chunks and `search_query:` for questions.
- **Chunk metadata:** product, source_type, source (URL or path), doc_title, section_title (breadcrumb), page, chunk_id.

### Bugs found and fixed along the way
1. PyYAML wouldn't build on Python 3.15 → use stdlib `tomllib` (`cclas.toml`).
2. The crawl crashed on a long cache filename (Windows 260-char limit) → hashed short cache filenames.
3. A second ingest re-embedded everything: psycopg's default transaction mode left the transaction open, so inserts were never committed → `autocommit=True`. Verified afterwards: second run reports unchanged=35, embedded=0.

### Current state
- Crawl: done and cached.
- Chunking: dry run gives 1,454 documents → 3,556 chunks (median ~1,100 chars; 106 title-only landing pages produce no chunks).
- **Full ingest: running or partly done.** About 480 documents and 1,500 chunks were stored when this was written. It is resumable: re-run `scripts/ingest.py` and it continues where it stopped.
- Not yet done: end-to-end testing of retrieval and answers, `MIN_SCORE` tuning, an evaluation set.

## 2. What we can test right now

Run these from `d:\System RAG` after activating nothing (use the venv's Python directly). Results are from the data ingested so far; **until the ingest finishes, some topics (notably Appendices and Screens) may be missing**, so low scores are not yet a verdict.

### Check ingest progress and the DB
```powershell
.\.venv\Scripts\python.exe -I -c "import sys; sys.path.insert(0,'src'); from rag.config import load_env; load_env(); from rag.store import PostgresStore; print(PostgresStore().stats())"
```
Expect `('CCLAS','brochure',15,15)` and a growing `docs` row. The finished totals should be about 1,330 docs and 3,550 chunks.

### Idempotency (change detection)
```powershell
.\.venv\Scripts\python.exe -I scripts\ingest.py --limit 20
```
Expect `unchanged=...` and `chunks_written=0`. This shows nothing gets re-embedded. Don't run it while the full ingest is running, since both use Ollama.

### Retrieval only (no LLM): the most useful test
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "What is CCLAS used for?" --no-llm
.\.venv\Scripts\python.exe -I scripts\ask.py "How do I change my password?" --no-llm -k 8
.\.venv\Scripts\python.exe -I scripts\ask.py "Which companies use CCLAS?" --no-llm
```
Look at: the score of each chunk, whether the right source ranks first, and the source label and URL or page.

### Full answer with citations
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "What are the key features of CCLAS?" --debug
```
`--debug` prints the retrieved chunks before the answer, then the answer with `[n]` citations, then the sources.

### Refusal behaviour (should say the documentation is insufficient)
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "What is the price of CCLAS?" --debug
.\.venv\Scripts\python.exe -I scripts\ask.py "How do I install AssayNet?" --debug
```
Two safeguards apply: a score gate (`MIN_SCORE = 0.50`, which is a guess that needs tuning from these runs) and the prompt's "context only" rule.

### Interactive mode
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py
```
Type a question, `/debug` to toggle retrieval details, `/quit` to exit.

## 3. Known limitations and open items
- **`MIN_SCORE` is untuned.** Run several in-scope and out-of-scope questions with `--no-llm` and pick a threshold between the two score ranges.
- **Appendices (544 topics of schema and API reference) may dominate** results for general questions. If so, consider a metadata filter or lower weighting.
- `nomic-embed-text` is weak on exact identifiers (table names, class names); hybrid keyword search is a Phase 2 item.
- `llama3.1:8b` may cite wrongly or mix in outside knowledge; check answers against the printed chunks.
- Versions 2 and 3 of CCLAS EL (`Screens-V2`/`V3`) coexist and may be mixed in answers. Version is not yet in the metadata.
- Screenshots and image content are not captured (text only); tables are flattened to `cell | cell` lines.
- Search loads all vectors into memory per process (fast at this size); an index would be needed at much larger scale.

## 4. Next steps
1. Let the ingest finish and confirm the final counts.
2. Run the tests above and tune `MIN_SCORE`.
3. Write a small evaluation file (question → expected source) plus a hit-rate script.
4. Phase 2: hybrid search, reranking, version metadata, and a `pgvector` swap if it becomes installable.
5. Phase 3: add the next product by adding its `products/<name>.toml`.

## 5. Update: new-hire usability fixes (after first user testing)
Problems seen in manual testing, with their causes and fixes:
| Symptom | Cause | Fix |
|---|---|---|
| "Not enough information" on a beginner/roadmap question | The long multi-part question gave one blurry embedding, and the prompt only allowed literal answers | `query_planner.py` splits the message into up to 3 focused search queries; retrieval merges them round-robin so focused queries are not crowded out; the prompt now allows organising documented resources into a learning path and answering partially |
| Answers repeating themselves | Several sources state the same fact; the model restated it | Prompt: "say each fact once"; at most 2 chunks per page (`PER_SOURCE`) |
| Follow-ups ("tell me more", "those tasks") fail | The CLI had no memory | The CLI keeps the last turns; the planner rewrites follow-ups into standalone questions. `/new` clears the conversation |
| Sources listed but not cited | All retrieved chunks were printed | Sources now list only passages cited as [n] |

New CLI command: `/new`. Debug mode now also prints the planned search queries.

Remaining known weaknesses: llama3.1:8b still sometimes cites loosely, adds uncited sentences, or misreads a phrase (e.g. wrote "data mining" for the company name). Next step: an evaluation set to measure these.

## 6. Update: migrated to pgvector
- pgvector 0.8.1 compiled for x64 (the first attempt failed because the build prompt targeted x86, `x64_x86`) and installed into PostgreSQL 17 with `scripts/install_pgvector.cmd` (run as Administrator).
- `store.py` now uses a `vector(768)` column, SQL cosine search (`<=>`) and an HNSW index (`hnsw.ef_search = 200`, `hnsw.iterative_scan = strict_order` for filtered queries). The 3,556 existing embeddings were converted in place (no re-embedding, no re-crawl). `init_schema()` performs the migration automatically if it finds the old `bytea` column.
- **Verified** with `scripts/compare_search.py`: pgvector returns exactly the same top-8 chunks, in the same order, as brute-force numpy on 10 queries (score differences about 1e-7). With the default `ef_search = 40`, 2 of 10 queries differed because the HNSW index is approximate on near-identical schema pages, so it was raised to 200. Latency is about 26 ms per query.
- Re-running `scripts/ingest.py` skips all 1,348 documents; question answering works end to end.
- The old `embedding_bytea` column is kept (nullable) as a backup. Once you are happy, reclaim the space with: `ALTER TABLE chunks DROP COLUMN embedding_bytea;`
- Dependencies are listed in `requirements.txt`. Postgres is now a hard requirement together with pgvector; numpy search remains only as `PostgresStore.search_numpy` for verification.

## 7. Update: hybrid search, safer score gate, evaluation set
### What changed
- **Hybrid search.** Each query now runs two searches:
  - vector search (meaning);
  - Postgres full-text keyword search. It only uses *rare* words (found in at most 3% of chunks, `KEYWORD_MAX_DF`), weighted by IDF, so exact identifiers such as `clsBOProduct` or `3.0.6` count.

  The two ranked lists are merged with Reciprocal Rank Fusion (`RRF_K = 60`). `--debug` shows per chunk whether it came `via=vector`, `keyword` or `vector+keyword`.
- **Keyword-only floor (`KEYWORD_MIN_SIM = 0.70`).** A chunk found *only* by keywords must still have cosine ≥ 0.70 to the query. In the first hybrid run, 26 of 28 keyword-only chunks were noise (pages sharing a word like "online"), while the useful ones scored 0.74. Down-weighting the keyword list (weight 0.5) was also tested and rejected: it lost the identifier hits that keyword search exists for.
- **Safer score gate.** The gate (`MIN_SCORE = 0.71`) uses the best vector score of *your own* (standalone) question, never of the planner's extra queries. Those queries could drift toward the corpus and let off-topic questions through.
- **Evaluation set** `eval/questions.json`, run with `scripts/evaluate.py`. It held 34 questions in 9 categories, including 5 out-of-scope ones, before the video questions were added (section 8).
  - Default mode measures retrieval for the raw question and for the planner's queries.
  - `--full` also generates answers and checks refusals and citations.
  - Reports go to `eval/results/`.
- **`scripts/replay_retrieval.py <run.json>`** re-runs the saved queries of an evaluation through retrieval variants without calling the LLM. It takes seconds instead of an hour, so retrieval settings can be compared on identical inputs.

### Results (29 in-scope + 5 out-of-scope questions)
| | Vector only (baseline) | Hybrid | Hybrid + floor |
|---|---|---|---|
| Retrieval hit@6, raw question | 90% | 93% | **100%** |
| Retrieval hit@6, with planner | 93% | **100%** | **100%** |
| Keyword-only noise chunks in context (58 searches) | 0 | 26 | 9 |
| Out-of-scope stopped by the gate | 5/5 | 5/5 | 5/5 (gate is vector-only, so unchanged) |

The release-notes question ("What is new in 3.0.6?"), the ISO 17025 question and the `clsBOProduct` question were misses with vector search alone. Hybrid search fixed all three.

Full-answer run (hybrid, before the floor), 34 questions:
- out-of-scope refused: 5/5;
- in-scope wrongly refused: 1/29 (mob-02, caused by keyword noise; the floor removes that noise);
- answers with a valid citation: 27/28;
- invalid citation numbers: 0;
- average time per answer: about 100 s (CPU offload on the 4 GB GPU).

**Failures that remain are model behaviour, not retrieval.** In cfg-03, llama3.1:8b retrieved the right page at #1 and answered well, but named the documents instead of writing `[n]` markers. It also added the "not a formal curriculum" sentence meant for roadmap questions. Expect fewer of these with the stronger model planned after the prototype.

### How to test
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "What is clsBOProduct?" --no-llm --debug     # look for via=keyword
.\.venv\Scripts\python.exe -I scripts\evaluate.py                                       # retrieval, ~10 min
.\.venv\Scripts\python.exe -I scripts\evaluate.py --full --only cfg-03,mob-02           # answers for chosen questions
.\.venv\Scripts\python.exe -I scripts\replay_retrieval.py eval\results\<run>.json        # compare retrieval settings
```
