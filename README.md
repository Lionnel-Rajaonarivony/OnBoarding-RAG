# CCLAS RAG Prototype

A question-answering assistant that helps new Datamine employees learn **CCLAS**, Datamine's laboratory information management system (LIMS). It answers **only from Datamine's own material**, cites its sources, and says plainly when that material doesn't contain the answer.

It runs entirely on a local machine: Python, [Ollama](https://ollama.com) for the models, and PostgreSQL with pgvector for storage.

```
> What is the CCLAS Historical Database (CHD) used for?

The CHD is a historical record of CCLAS data, kept separate so the live
system stays lean [1]. Laboratories use it for internal reporting, KPIs
and for feeding downstream systems [5] ...

Sources
  [1] Video transcript: CCLAS EL Velox - CHD CCLAS Historical Database (11:04-12:42, published 2020)
      https://www.youtube.com/watch?v=Fm9cPcjgUqE&t=664s
```

## Knowledge sources (CCLAS)
| Source | What | Size |
|---|---|---|
| Brochure | `data/CCLAS-Brochure_EN_250227.pdf` | 15 pages |
| Official documentation | <https://docs.dataminesoftware.com/CCLAS-EL/Latest/> | 1,439 topics, 3,167 chunks |
| Datamine YouTube playlist | Official CCLAS videos, auto-captions | 27 videos (see [docs/sources-and-ingestion.md](docs/sources-and-ingestion.md#youtube-videos)) |

## Knowledge sources (Centric)
Centric's public documentation is a [portal page](https://docs.dataminesoftware.com/Centric/) linking to release notes, not an online help site, so the Centric corpus is small (101 chunks).

| Source | What | Size |
|---|---|---|
| Brochure | `data/Centric-Mobile-Brochure_EN_250917-1.pdf` | 6 pages |
| Release notes | [Centric 2.22 Release Notes PDF](https://docs.dataminesoftware.com/Centric/Centric%202.22%20Release%20Notes.pdf): versions 2.17 to 2.22.6 | 29 pages, 80 chunks |
| Release highlights | dataminesoftware.com posts for 2.22 and 2.20 | 2 pages |
| Production FAQ | [dataminesoftware.com/solutions/production](https://dataminesoftware.com/solutions/production/): Datamine-wide, not Centric-only | 10 questions |

## Knowledge sources (Fusion)
| Source | What | Size |
|---|---|---|
| Official documentation | <https://docs.dataminesoftware.com/Fusion/Latest/>: installation and administration, data dictionary, release notes Fusion XI to SP 2.1 | 123 topics, 243 chunks |

The public Fusion help is an installation and administration guide. It has no end-user guide, so everyday logging tasks are mostly not covered.

## Knowledge sources (Reconcilor)
| Source | What | Size |
|---|---|---|
| Official documentation | <https://docs.dataminesoftware.com/Reconcilor/Latest/>: full user guide (getting started, tasks, screens, data analysis, stockpiles, reference data, configuration, system settings and health) and release notes | 363 topics, 733 chunks |

## Knowledge sources (SABLE)
SABLE's [documentation portal](https://docs.dataminesoftware.com/SABLE) links to a full online help site, like CCLAS's.

| Source | What | Size |
|---|---|---|
| Official documentation | <https://docs.dataminesoftware.com/SABLE/Latest/>: Store IT, Log QM, Lab QM (SatQC, ETL Mapper), Mobile QM, TrackSamp, Rock MR, Spatial QM, Audit QM, CoordGen, data management, installation | 61 topics, 386 chunks |
| Release notes | [SABLE 7 Release Notes PDF](https://docs.dataminesoftware.com/SABLE/SABLE%207%20Release%20Notes.pdf) (7.4, October 2025) and the [7.4 release highlights](https://dataminesoftware.com/sable-7-4-public-release/) | 14 chunks |
| Exploration FAQ | [dataminesoftware.com/solutions/exploration](https://dataminesoftware.com/solutions/exploration/): Datamine-wide, not SABLE-only | 10 questions |

The portal also links to sable.co.za, a marketing website; it is not ingested.

## Token accounting
Every model call is counted with Ollama's exact token counts (`src/rag/usage.py`): document embeddings at ingestion, query embeddings, the query planner, and the answer.
- **Per question:** the API returns `usage`, the CLI prints a `Tokens:` line, and the interface shows the total under the answer, with a per-stage breakdown in the details.
- **Per ingest run:** printed at the end and logged.
- **Everything** is appended to `data/logs/usage.jsonl`. To summarise it:
  - `python -I scripts/token_report.py [--corpus] [--questions-per-day N] [--price-in X --price-out Y --price-embed Z]` prints averages, percentiles and monthly projections;
  - `scripts/token_benchmark.py` runs a fixed set of 12 questions to produce figures.

Measured on 2026-11-20 (12 benchmark questions):
- **An answered question:** about **2,000 LLM input + 260 output tokens** (p90: 2,400 + 370).
- **A refused question:** about 320 tokens.
- **The whole corpus:** **1.13M embedding tokens** for the first four products, embedded once (SABLE, added later, took 64k more).

Details: PROGRESS.md §15.

## Conversation history
Every question and answer is saved in PostgreSQL. A sidebar lists your conversations, most recently updated first. Open one to see it exactly as it was (answers, sources, details) and continue it: follow-ups use its saved messages as context. Each conversation is titled from its first question and can be renamed or deleted (with confirmation). The open conversation is in the URL, so a refresh brings it back.

There is no login yet: the assistant will run inside another Datamine platform, which will provide the users. Until then each browser is one user, identified by a cookie, and sees only its own conversations. Details: [docs/api-contract.md §12](docs/api-contract.md#12-saved-conversations).

## Questions about several products
Name the products in the question ("What is the difference between CCLAS and Fusion?", "Can CCLAS send assay results to Fusion?"), or choose **All products** in the interface (`--product all` on the command line, `"product": "all"` in the API).

Each product is searched separately, and every passage is labelled with its product. A product with no relevant material is reported rather than guessed. A follow-up such as "How do they differ for QAQC?" keeps the products of the previous question. Details: [docs/implementation-rag.md](docs/implementation-rag.md#35-questions-about-several-products).

Other Datamine products and documents are added in the **admin panel** at `/admin` (see [The admin panel](docs/sources-and-ingestion.md#the-admin-panel)) or with a config file (see [Adding a product](docs/sources-and-ingestion.md#adding-a-product)).

## Quick start
Prerequisites: Python 3.11+ (developed on 3.15), Ollama with `llama3.1:8b` and `nomic-embed-text`, PostgreSQL 17 with the pgvector extension. Full setup is in [docs/operations.md](docs/operations.md).

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
# put PGADMIN_URL=postgresql://postgres:<pw>@localhost:5432/postgres in .env, then:
.\.venv\Scripts\python.exe -I scripts\setup_db.py      # creates the cclas_rag database and user
.\.venv\Scripts\python.exe -I scripts\ingest.py        # crawl + embed (first run ~1 h, later runs seconds)
.\.venv\Scripts\python.exe -I scripts\serve.py         # web UI at http://127.0.0.1:8888, admin panel at /admin, API docs at /docs
.\.venv\Scripts\python.exe -I scripts\ask.py           # or: interactive Q&A in the terminal
```

One-off questions:
```powershell
.\.venv\Scripts\python.exe -I scripts\ask.py "How do I register samples by type?" --debug
.\.venv\Scripts\python.exe -I scripts\ask.py "What is the clsBOProduct class in the CCLAS API?" --no-llm   # retrieval only, instant
```
In interactive mode: `/debug` shows the search queries, retrieved passages and scores; `/new` starts a new conversation; `/quit` exits. (Conversations in the terminal are not saved; the web interface saves them.)

## How it works in one picture
```
 INGESTION (scripts/ingest.py)                         QUESTION ANSWERING (scripts/ask.py)
 ─────────────────────────────                         ───────────────────────────────────
 products/cclas.toml                                    question (+ conversation history)
   ├─ PDF loader ────────┐                                     │
   ├─ Flare docs crawler ┼─► Documents ─► chunks ─►      query planner (LLM): standalone question
   └─ YouTube captions ──┘     │          embeddings      + up to 3 search queries
                               │              │                │
                     content hash: skip       ▼                ▼
                     unchanged docs   PostgreSQL + pgvector ◄─ hybrid search per query
                                      (vectors, full-text,     (vector + keyword, RRF fusion)
                                       metadata)               │
                                                         score gate ── too weak ──► "not enough information"
                                                               │
                                                         grounded prompt ─► llama3.1:8b ─► answer with [n] citations
```

## Results (evaluation set, 43 questions)
| Metric | Result |
|---|---|
| Correct source among the 6 passages given to the model | 97% |
| Off-topic questions refused | 6/6 |
| On-topic questions wrongly refused | 0/37 |
| Answers with valid citations | 36/37 |
| Time per answer | ~65 s for a 200-token answer on a 4 GB laptop GPU (model partly on CPU; ~95 s before the speed tuning in [docs/operations.md](docs/operations.md#speed-settings)) |

Details and how to re-run: [docs/evaluation.md](docs/evaluation.md).

## Documentation
| Document | Read it for |
|---|---|
| [docs/implementation-rag.md](docs/implementation-rag.md) | End-to-end implementation, from ingestion to the API and the display ([version française](docs/implementation-rag.fr.md)) |
| [docs/technology-choices-and-costs.md](docs/technology-choices-and-costs.md) | Why each technology was chosen, production options (hosted model, cloud GPU, in-house GPU) and monthly cost estimates |
| [docs/demo-it-team.md](docs/demo-it-team.md) | Speaker notes for demonstrating the assistant to the IT team (demo script, Q&A, what IT is asked for) |
| [docs/glossary.md](docs/glossary.md) | Technical terms of RAG and this system (tokens, context window, embeddings, hybrid search, score gate...) |
| [docs/architecture.md](docs/architecture.md) | Components, data model, design decisions and why |
| [docs/sources-and-ingestion.md](docs/sources-and-ingestion.md) | The admin panel, loaders, chunking, incremental ingest, adding a product or source |
| [docs/retrieval-and-answering.md](docs/retrieval-and-answering.md) | Query planner, hybrid search, score gate, prompt, citations |
| [docs/api.md](docs/api.md) | HTTP API (endpoints, streaming events) and the web interface |
| [docs/api-contract.md](docs/api-contract.md) | API contract: request/response schemas, status codes, SSE event sequences, real example outputs |
| [docs/evaluation.md](docs/evaluation.md) | Question set, metrics, tuning workflow, current results |
| [docs/operations.md](docs/operations.md) | Installation, configuration, commands, troubleshooting |
| [PROGRESS.md](PROGRESS.md) | Chronological project log: what was tried, measured and changed |

## Status and limitations
This is an **educational prototype**. Known limitations:
- **Small model, slow answers.** `llama3.1:8b` sometimes skips `[n]` markers or ignores a prompt rule. A stronger, hosted model is planned after the prototype.
- **Bare identifiers.** A question that is only an identifier ("clsBOProduct") is refused, because its meaning score is low. Phrase it as a question ("What is the clsBOProduct class in the CCLAS API?").
- **Comparisons are only as broad as the passages.** A multi-product answer sees about 3 passages per product. The prompt forbids ranking the products, but the 8B model occasionally still writes "more comprehensive".
- **No reranker.** Occasionally the best page ranks 7th and is not given to the model.
- **Uploads are PDF only**, with real text: no Word files, no scanned pages (no OCR).
- **Text only.** Screenshots and images in the docs are not read, and tables are flattened.
- **Video captions are auto-generated.** A glossary fixes recurring errors, but transcripts can still be wrong. Videos date from 2020 to 2024.
