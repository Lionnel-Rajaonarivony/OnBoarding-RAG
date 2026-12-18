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
  - The two retrieval reports here were run **before** the 0.70 floor; the "Hybrid + floor" column comes from the replay script. The floor was confirmed on new questions in section 8.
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

## 8. Update: Datamine YouTube videos as a third source
### What was added
- **Source:** the official Datamine Software playlist "CCLAS - Laboratory Information Management System (LIMS)". It has 27 unique videos, about 9 hours, all with English auto-generated captions.
- **`loaders/youtube.py`:**
  - The playlist and video metadata come from `yt-dlp`, with no media download; the captions come from `youtube-transcript-api`.
  - Everything is cached in `data/cache/youtube/`, so re-runs make no requests.
  - The loader stops at the first rate-limit response instead of retrying.
- **Caption cleanup:** a `[glossary]` in `products/cclas.toml` fixes systematic caption errors, for example "c class" → CCLAS, "limbs" → LIMS, "data mine" → Datamine, and "dion bougourd" → Dion Borg. Filler words are removed. The glossary was built by scanning the actual transcripts, and adding a variant re-embeds only the segments that contain it.
- **Segments:** each segment is about 2 minutes of speech (about 1,200 characters) and is stored as one document. Its citation opens the video at that second (`…watch?v=ID&t=664s`), and its label shows the publication year, for example `Video transcript: CCLAS EL Velox - Consumables (3:22-4:55, published 2020)`.
- **Prompt rules for videos:**
  - transcripts may contain errors and promotional statements;
  - prefer the official docs for procedures and exact names;
  - say when a statement comes only from a video, and mention the year for people, roles and features.
- `scripts/fetch_videos.py` fetches and previews captions without touching the database.

### Current state
- **16 of 27 videos are ingested** (201 segments). YouTube rate-limited caption requests after that (`IpBlocked`); a retry a few hours later was still blocked.
- To fetch the remaining 11 later, run `scripts\fetch_videos.py` and then `scripts\ingest.py`. Cached videos are never requested again.
- **The videos cover topics the docs don't.** The CCLAS Historical Database (CHD), robotics integration, Laboratory Advisory Services and who leads CCLAS appear *only* in videos. Consumables, calibrations, sample storage and lab maintenance are in both.

### Evaluation with videos (43 questions: 37 in-scope, 6 out-of-scope)
8 video questions were added: 5 video-only and 3 video+docs. One harder out-of-scope question was also added: "How do I set up a drillhole database in Datamine **Fusion**?". It is meant to tempt the system with the CCLAS–Fusion integration webinar.
| | Result |
|---|---|
| Retrieval hit@6 (raw / with planner) | 97% / 97% |
| Video-only questions found | 5/5 (all at rank 1) |
| Video+docs questions found | 3/3 |
| Out-of-scope stopped by the gate | 6/6, including Fusion |
| Out-of-scope gate scores | 0.548–0.699 (threshold 0.71) |
| Full answers, 17 targeted questions: wrongly refused / valid citation | 0/11 / 10/11 |

### Problems found and fixed
- **A wrong name.** The answer to "Who is the general manager of CCLAS?" mentioned a "Dion Bougourd", which was a caption error in one webinar. It was added to the glossary, 3 segments were re-embedded, and the answer is now correct.
- **mob-02 is no longer refused, but the answer is wrong.** The answer to "Can clients register jobs online themselves?" says no. The Client Web Portal guide has a "Registering Jobs" page, but it ranks just outside the top 6 (vector rank 4 for the raw question, crowded out after merging with the planner queries).
  - Giving the user's own question more slots in the merge was tested with the replay script and **rejected**: +1 question found, lower MRR.
  - The proper fix is a reranker, planned for the post-prototype setup.

### Known limitations
- **The out-of-scope margin is thin.** "How much does a CCLAS licence cost?" scores 0.699 against the 0.71 threshold. Re-check this after the remaining 11 videos are ingested.
- **llama3.1:8b follows only some instructions.** It sometimes names documents instead of writing `[n]` (cfg-03) and does not always mention a video's year. Expect better with the stronger model.
- **The beginner question "Who are the typical users of CCLAS?"** fails with the planner: its queries drift to "user profiles" (staff accounts). The raw question still finds the brochure.
- Video segments are capped per segment, not per video, so one long webinar can fill most of the context for a video-only topic. That is useful for CHD, but worth revisiting.

### Test it
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "What is the CCLAS Historical Database (CHD) used for?" --debug
.\.venv\Scripts\python.exe -I scripts\ask.py "Can CCLAS work with robotic sample preparation systems?" --debug
.\.venv\Scripts\python.exe -I scripts\ask.py "How do I set up a drillhole database in Datamine Fusion?" --debug   # should refuse
.\.venv\Scripts\python.exe -I scripts\fetch_videos.py --show 2     # fetch missing videos and preview the cleanup
```

## 9. Update: HTTP API and web interface; final evaluation
- **API** (`src/rag/api.py`, FastAPI; start with `scripts\serve.py`):
  - endpoints: `/api/health`, `/api/products`, `/api/search` (retrieval only), `/api/ask` (JSON), `/api/ask/stream` (Server-Sent Events: status, retrieval, tokens, done);
  - interactive docs at `/docs`; full reference in [docs/api.md](docs/api.md).
  - LLM work runs one job at a time; a waiting request gets a `queued` status.
  - When a client disconnects, generation stops and the GPU is free within about 1 s (tested both during planning and during generation).
- **Web UI** (`web/`, plain HTML/CSS/JS, no external libraries):
  - streamed answers with a status line and elapsed time;
  - clickable `[n]` citations and a cited-sources list with Docs/Video/Brochure badges and links;
  - a Details panel showing queries, gate score and all passages;
  - refusal cards, starter questions, stop button, new conversation, dark mode, mobile layout.
- **Tested through HTTP:**
  - health, products and search;
  - a streamed answer (179 tokens), and a gate refusal returned in 11 s without generation;
  - brochure PDF links;
  - path-traversal attempts rejected (404), and validation errors (404/422);
  - queueing and cancellation.

  The page itself was not tested in a browser from here.
- **Final full evaluation** (43 questions):

  | Metric | Result |
  |---|---|
  | Retrieval hit@6 (raw / planned) | 97% / 97% |
  | Off-topic refused | 6/6 |
  | On-topic wrongly refused | 0/37 |
  | Valid citations | 36/37 |
  | Expected source cited | 35/37 |
  | Time per answer | 95 s |

  Report: `eval/results/20261113-095637-full-hybrid.md`.
- **YouTube:** still rate-limited, so 16 of 27 videos are ingested. The re-run was a no-op, as designed.
- **New limitation found while testing the API:** a bare identifier ("clsBOProduct") is refused, with a vector score of 0.65, and its exact keyword match is cut by the 0.70 floor. Phrased as a question it works. A candidate fix is in [docs/evaluation.md](docs/evaluation.md).

## 10. Update: web interface on the Datamine graphic charter
- **Source:** the charter in `charte-graphique/charte-graphique/`. Its `assets/` folder is served by the API at `/assets` and used as is, with no copies: the logo plus Bootstrap Icons SVGs drawn with a CSS mask so they take the text colour.
- **`web/` rebuilt on the charter:**
  - tokens (§16.2) and Inter 400/600;
  - dark navigation bar with the logo, and a page header with a title icon;
  - cards, buttons and the toggle pill;
  - status badges for the answer stage and the server health;
  - message boxes for refusals and errors, with charter wording;
  - a collapsible panel for the retrieval details.
- **Dropped:** dark mode (charter D19). **Added:**
  - visible focus (D3);
  - skip link;
  - support for reduced motion;
  - a visible label and help text for the question field.
- **Fixed on the way:** the streaming caret sat on its own line under the text, and now stays at the end of the last line.
- **Checked** with headless Edge screenshots at 1440, 768 and 390 px:
  - an answer with sources and an open details panel;
  - a refusal;
  - the queued and streaming states;
  - a real question submitted through the page.
- **Open decision for the charter owner (D2):** secondary text and the primary button use `#608BA6`, which is 3.66:1 against white and below WCAG AA for small text. The charter proposes `#4D6F85`.

## 11. Update: second product, Centric
- **Sources:**
  - the docs portal (https://docs.dataminesoftware.com/Centric/), which has no help site; it links to the 2.22 release notes PDF (35 pages, versions 2.17 to 2.22.6) and to release highlights for 2.22 and 2.20;
  - the brochure supplied by the user;
  - the Production FAQ (https://dataminesoftware.com/solutions/production/), which covers Datamine's production portfolio as a whole.

  robots.txt allows all of these.
- **Code:**
  - the PDF loader gained `url`, `source_type`, `layout = "blocks"` and `use_toc`;
  - new `web_page` loader with a CSS selector and FAQ splitting;
  - new source types `release_notes` and `web`, with labels, UI badges and grounding rules. The rules are added to the prompt only when such passages are retrieved, so the CCLAS prompt is unchanged.
  - CCLAS was not re-embedded: 1,549 documents unchanged.
- **Corpus:** 47 documents, 101 chunks (brochure 6, release notes 85, FAQ 10).
- **Two fixes found by testing retrieval:**
  - Release-note pages mixed several topics, so "What is the Gen2 Form System?" scored 0.708, below the 0.71 gate. Splitting pages at bookmark headings raised it to 0.811.
  - The title "Centric 2.22 Release Notes" put "2.22" in every chunk, and version questions ranked the wrong version first (2.17 for "what is new in 2.22", 2.21 for "2.22.5"). Renamed "Centric Release Notes", the right version now ranks first.
- **Gate check** (19 questions, no LLM): 13 of 14 on-topic questions answered, 5 of 5 off-topic refused (licence cost, CCLAS, France, Studio RM, CEO), with scores 0.50 to 0.66. The miss is the known bare-identifier case ("FlatFormAuditHistory" alone: 0.659).
- **End to end:**
  - "How do I upgrade Centric to 2.22?" gave a correct version and cited pages 14 and 11 (95 s).
  - The FAQ question attributed the description to Datamine and not Centric, with one mild inference linking Centric features to reconciliation (78 s).
- **Not done:** Centric questions in `eval/questions.json`, because `scripts/evaluate.py` is hard-coded to CCLAS.

## 12. Update: third product, Fusion
- **Source:** https://docs.dataminesoftware.com/Fusion/Latest/. It is a Flare site like CCLAS EL, so only a config file was needed (`products/fusion.toml`, TOC `Data/Tocs/Online.js`).
  - The TOC has a single chunk file, so 124 topics is the whole public site.
  - Crawled in 110 s with the usual 0.5 s delay: 123 pages, 264 chunks.
  - Content: installation and administration (server and API, licensing, users, business units, reference codes, lab packages, QA/QC, sample dispatch), a data dictionary, and release notes from Fusion XI (Sep 2024) to SP 2.1 (Aug 2026). There is no end-user guide.
- **Bug fixed in the TOC parser:** JavaScript escapes in TOC titles were kept literally ("What's New?"). This also affected CCLAS: 8 pages, re-embedded.
  - Flare's `___` heading placeholders are now skipped instead of causing a 404.
- **Gate check** (22 questions, no LLM): 16 of 16 on-topic answered, 5 of 6 off-topic refused.
  - The exception: "How do I register samples by type in CCLAS EL?" asked under Fusion scores 0.711, just at the threshold, because Fusion has a "Configure Sample Types" page. End to end, the model still refused it correctly (69 s).
- **Ranking note:** "How do I create a business unit?" ranks the Toolbars page first and "Create a Business Unit" second. The right page is in the top 6, but a reranker would put it first.

## 13. Update: questions about several products
- **Need:** "What is the difference between CCLAS and Fusion?" couldn't be answered, because every question searched one product only.
- **Measurement before building:** that question scores 0.773 against CCLAS but 0.593 against Fusion, with an irrelevant top passage ("Table Customization"). "What is Fusion used for?" scores 0.746 and finds "Fusion Functionality". A single search would therefore give a one-sided context, so each product is searched separately.
- **Implementation:**
  - `products.py` detects the products named in the question, then in the previous question, then falls back to the selected product or "all".
  - `pipeline.run_scoped()` keeps the original single-product path; `run_multi()` handles several products:
    - per-product queries: focused question, overview for named products, the planner's per-product queries;
    - a per-product gate computed only on product-specific queries;
    - products with no relevant material reported as `missing`.
  - Prompt: passages labelled with their product, plus rules against transferring features, inferring absence, or ranking products.
  - API: `"product": "all"`, and new fields `products`, `product_scores`, `missing` and `hit.product` (additions only).
  - UI: "All products" option and comparison starters; product badges on sources when several products are involved; per-product scores in the details; "Answered from … material" line.
  - CLI: `--product all`.
- **Planner example matters:** with the example "What is Fusion used for?", the planner wrote overview queries even for "Compare QAQC". With a topic-keeping example ("QAQC quality control samples in Fusion"), the CCLAS side found its QC Review page.
- **End to end:**
  - "What is the difference between CCLAS and Fusion?" correctly described CCLAS as a LIMS and Fusion as a geological database, and mentioned their integration, with each claim cited from its own product (105 s).
  - "Compare the licence prices of CCLAS and Fusion" correctly said prices aren't covered (91 s).
  - The follow-up "How do they differ for QAQC?" was resolved to both products. The first version said "Fusion appears to have a more comprehensive approach", which isn't supported by 3 passages per product. After a no-ranking rule, the answer describes each product separately and notes the partial coverage, though one such phrase remains: a model limit (145 s).
- **Unchanged:** the single-product prompt (checked byte for byte) and `pipeline.run()`, so the CCLAS evaluation results still apply.

- **Follow-up (2026-11-18):** each finished answer now has a "Download .md" button (question, answer, notes, cited sources with absolute links), built in the browser.

## 14. Update: fourth product, Reconcilor
- **Source:** https://docs.dataminesoftware.com/Reconcilor/Latest/. It is a Flare site like CCLAS EL and Fusion, so only a config file was needed (`products/reconcilor.toml`).
  - The TOC has 2 chunk files, both read: 364 topics.
  - Crawled in 404 s at the usual 0.5 s delay: 363 pages, 794 chunks. One topic was too short to keep.
- **Content:** a full user guide, unlike Fusion's public installation guide: getting started, tasks, screens, data analysis (Continuum, dashboards), stockpiles, reference data, configuration, system settings and health, plus release notes.
  - Diagrams such as the mine value chain are images and are not read; only the text around them is indexed.
- **Gate check** (16 questions, no LLM):
  - 12 of 12 answerable questions pass, all with a relevant top page;
  - 3 of 3 off-topic questions refused (licence cost 0.698, France, CEO);
  - a CCLAS question asked under Reconcilor is routed to CCLAS, as designed since section 13.
  - "What is the F1 factor?" (0.631) is refused correctly: no Reconcilor page mentions F1, F2 or F3.
- **End to end:**
  - "What are reconciliation metrics and comparison values?" was answered from the matching page (106 s).
  - "What is the F1 reconciliation factor in Reconcilor?" passed the gate (0.754) but the model refused correctly (48 s).
  - "What is the difference between Reconcilor and Centric?" described each product from its own passages, with 4 correctly attributed citations and a note on partial coverage. "More comprehensive" appeared once again, a known limit of the 8B model (156 s).
- **UI:** Reconcilor starter questions. The product list and "All products" pick it up automatically from the TOML file.

## 15. Update: token accounting (for choosing production models)
- **Counting:** `src/rag/usage.py` counts every model call with Ollama's exact counts (`prompt_eval_count`, `eval_count`). The stages are document embeddings, query embeddings, planner and answer.
  - Checked: a cached prompt still reports its full size (919 tokens twice; 14.9 s, then 0.23 s), so counts match what a hosted API bills for input.
- **Exposed in:**
  - the API: a `usage` field in answers and search;
  - the CLI: a `Tokens:` line;
  - the interface: the total under the answer and a breakdown in the details;
  - ingest output;
  - `data/logs/usage.jsonl`.
- **Tools:** `scripts/token_report.py` (averages, percentiles, corpus, projections, optional prices) and `scripts/token_benchmark.py` (12 fixed questions).
- **Results** (2026-11-20, 12 questions: 10 answered, 2 refused by the gate):

  | Per answered question | mean | p90 | max |
  |---|---|---|---|
  | LLM input (planner + answer) | 2,024 | 2,423 | 2,699 |
  | LLM output (planner + answer) | 264 | 370 | 396 |
  | of which answer prompt | 1,751 | 2,172 | 2,441 |
  | query embeddings | 69 | 133 | 153 |
  | total | 2,357 | 2,695 | 3,059 |

  - Multi-product questions: about the same input (fewer, shorter passages per product), about 30% more output (290 vs 202) and about 3x more query embeddings.
  - Refused by the gate: 322 tokens (planner + embeddings only).
  - Corpus: 1,134,568 embedding tokens for 4,916 chunks (CCLAS 944k, Reconcilor 130k, Fusion 47k, Centric 13k), embedded once. Incremental runs embed only changed pages.
  - Projection at 100 answered questions/day: about 6.1M LLM input, 0.8M LLM output and 0.2M embedding tokens per month.
  - The largest answer prompt was 2,441 tokens, so an 8k context window is ample.

## 16. Update: speed tuning with the same models (2026-11-27)
- **Diagnosis** (Ollama log):
  - Ollama put only 11 of llama3.1's 33 layers on the 4 GB GPU, leaving about 1 GB of VRAM unused. Flash attention was already on.
  - `nomic-embed-text` took another 270 MB of VRAM. Loading it onto a full card evicts llama3.1 (seen in a test).
- **Measured** (decode tokens/s, 100-token runs, noisy ±20%):

  | GPU layers | 11 (Ollama default) | 14 | 17 | 18 | 19 | 20 | 33 (spills into shared memory) |
  |---|---|---|---|---|---|---|---|
  | tokens/s | 3.2–4.0 | 3.4 | 5.0 | 4.6 | 4.6–6.1 | 6.5 | 4.5 |

  Prefill went from about 58 to 64 tokens/s. 19 is kept: 20 leaves almost no VRAM for other apps.
- **Changes:**
  - `LLM_NUM_GPU = 19`, overridable in `.env`, shared by the planner and the answer through `config.llm_options()`;
  - query embeddings on the CPU (`num_gpu: 0`, about 30 ms, same vectors: cosine 0.99999), all of a question's queries in one call;
  - `keep_alive` 30 min, plus a model preload when the API server starts;
  - `num_predict = 2048` cap on the answer, with a note when it's cut.
- **End to end** ("How do I create a stockpile in Reconcilor?", 1,452 tokens in, 191 out): 65.9 s (planner 8.3 s, retrieval 0.2 s, answer 57.4 s), against about 95 s for the same size before.
- **Fixed:**
  - the API rejected history answers over 8,000 characters (422), which long answers would hit on the next follow-up. The limit is now 20,000, and the UI sends only the first 2,000 characters (the planner reads 300);
  - the docs said port 8000; the server's default is 8888.
- **Not done:**
  - skipping the planner for first questions: the same 97% hit rate without it, but its queries diversify the passages, which longer answers need;
  - KV-cache quantisation: an Ollama server setting, not project code.


## 17. Update: saved conversations and history (2026-12-17)
- **Goal:** conversations like ChatGPT's. Every question and answer is saved; a sidebar lists the conversations; one can be reopened, continued with its context, renamed or deleted.
- **Who the user is:** the project had no login. The assistant will later run inside another Datamine platform, which will provide users, so no login was built. Until then **each browser is one user**, identified by a random HttpOnly cookie (`src/rag/identity.py`); the database keeps only its SHA-256. Moving to the platform means replacing one function (`identity_of`).
- **Database** (`src/rag/conversations.py`, own connection, created at server start and by `setup_db.py`): `users` → `conversations` → `messages`, each deleted with its parent (cascade). Messages carry `seq`, `role`, `status` (pending / complete / stopped / error / interrupted), timestamps and a `metadata` jsonb holding what the UI needs to show an answer again (passages, scores, cited numbers, tokens).
- **Saving:** a question and an empty answer (`pending`) are written together, with the conversation row locked, before the answer starts; the answer is filled in at the end, or saved partial when stopped. Tested: 8 questions sent at once to one conversation got consecutive numbers, each answer right after its question.
- **Context:** with a `conversation_id`, the server reads the last 4 finished turns of the conversation for the planner, instead of trusting a `history` sent by the browser. Stopped or failed answers are left out. Without `conversation_id`, the API, CLI and evaluation behave exactly as before.
- **Titles:** from the first question (cut at a word boundary under 60 characters), not from the LLM: an LLM title would cost about a minute on the development GPU and hold the one LLM slot. A renamed title is never replaced.
- **UI:** history sidebar (title, last update, most recent first), inline rename, delete with the charter's confirmation popup (Cancel by default), restored answers with sources, details and download, `#/c/<id>` in the URL (refresh, Back/Forward), loading / empty / not-found / error states, drawer under 900 px.
- **Tested end to end** (real server, llama3.1:8b, headless Chrome at 1366 and 390 px):
  - a question saved with its answer, sources and title; after a reload, the same answer, sources and download;
  - the follow-up "Who uses it?", asked in a reopened conversation, was rewritten from the saved messages as "Who uses the CCLAS Historical Database (CHD)?";
  - closing the stream saved the partial answer as stopped;
  - rename (Enter saves, Escape cancels), delete (Enter on the popup cancels; Delete removes the conversation and its messages);
  - Back/Forward, "Conversation not found", empty history, mobile drawer;
  - another browser gets 404 for the first browser's conversation, for reading, renaming, deleting and asking.

## 17. Update: fifth product, SABLE (2026-12-17)
- **Sources:** SABLE's [portal](https://docs.dataminesoftware.com/SABLE) links to:
  - a MadCap Flare help site (`Data/Tocs/Online.js`, like Reconcilor);
  - the SABLE 7 Release Notes PDF (7.4, October 2025);
  - the 7.4 release highlights post;
  - the Exploration Solutions FAQ.

  Config: `products/sable.toml`, reusing the Centric PDF and web-page options. sable.co.za (a marketing site) is not ingested.
- **Ingested:** 75 documents, 410 chunks (help 61 topics / 386; release notes 14; FAQ 10), 63,907 embedding tokens, 4 minutes.
- **Gate check** (14 questions):
  - all 10 SABLE questions pass (0.735–0.853), and 8 of them have the expected topic first;
  - "capital of France" (0.540) and "licence price" (0.693) are refused;
  - a CCLAS question with SABLE selected goes to CCLAS;
  - "SABLE vs Fusion" searches both (0.780 / 0.749).
- **Bug found and fixed, all Flare products:** `extract_text` emitted each table row and then again every `<p>`/`<li>` inside its cells, so table text was duplicated.
  - Fix: skip blocks inside a `<tr>`.
  - Re-ingested from the cache: CCLAS 273 pages, Reconcilor 21, Fusion 4, SABLE 1.
  - Chunks went from 5,326 to 4,870 (CCLAS 3,757 → 3,383, Reconcilor 794 → 733, Fusion 264 → 243).
- **CCLAS retrieval evaluation after the fix:**
  - hit@6 97% raw and planned (unchanged);
  - MRR 0.86 / 0.87 (was 0.87 / 0.88);
  - gate 0/37 wrongly refused, 6/6 off-topic refused.
- **Known miss:** "What are the system requirements for SABLE?" does not retrieve the System requirements topic.
  - **Why:** its chunks are spec tables (CPU, memory, storage) that score 0.59–0.65 on meaning, and "system" and "requirements" are too common for keyword search (in 676 and 905 chunks).
  - **Possible fix:** a third ranked list that matches the question against page titles ("system requirements" is the topic's title), evaluated with `replay_retrieval.py` before adoption.

## 18. Fix: answers without citations (2026-12-17)
- **Symptom:** some answers showed "This answer cites no passage".
- **Cause:** the 2026-11-27 prompt rewrite added a closing "Where to read more" list of document titles. The 8B model sometimes treated that list as its citations and wrote no [n] in the text: 1 of 3 test answers, "What is SABLE and what is it used for?".
- **Fix:**
  - the prompt requires at least one [n] in every paragraph and step, numbers each title in "Where to read more" (for example "What is CCLAS EL [1]"), and says the list does not replace citations;
  - `cited_numbers()` (cli.py) and the UI also read [1, 3] and [2-4].
- **Check:** 6 of 6 answers cited, including the SABLE question.

## 19. Admin panel (2026-12-18)
- **What:** `/admin` creates, edits and deletes products and sources, uploads PDFs, indexes in the background with progress and Stop, and shows the indexed passages. Description: [docs/sources-and-ingestion.md](docs/sources-and-ingestion.md#the-admin-panel).
- **Choices:** the `products/*.toml` files stay the source of truth; one shared password (`ADMIN_PASSWORD`); one indexing job at a time, with embeddings on the CPU.
- **Fixed on the way:**
  - a page that failed to download was treated as removed from the site, and its passages were deleted. A source now loses documents only when it was read completely;
  - two changes to a product saved in the same clock tick: the second was not seen until the next edit (the config cache compared modification times only);
  - YouTube's "confirm you're not a bot" refusal now stops the downloads, like `IpBlocked`.
- **Checked:**
  - 23 unit tests (`tests/test_admin.py`);
  - every action in headless Edge at 1440, 768 and 390 px, on a separate copy of the database: PDF, Flare site (stopped while running), web page, playlist, Update all;
  - the command line, and one question answered by llama3.1.
- **Limits:** PDF is the only file type (no Word, no scans); a product can't be renamed; a full playlist could not be indexed in the test, because YouTube limited the requests (as in section 8).
- **Still open:** `flare_web.extract_text` leaves out the text of list items that contain other blocks: 1,847 items in 470 of 1,880 help pages. Fix it before updating every documentation site, as the fix will re-index those pages.
