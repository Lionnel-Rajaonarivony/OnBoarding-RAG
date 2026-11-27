# Operations: setup, commands, troubleshooting

## Requirements
| Component | Version used | Notes |
|---|---|---|
| Python | 3.15 (3.11+ should work: `tomllib`) | run scripts with `-I` (isolated mode) |
| Ollama | 0.40 | models `llama3.1:8b` (answers, planner) and `nomic-embed-text` (embeddings) |
| PostgreSQL | 17 | with the **pgvector** extension (0.8.1) |
| Python packages | `requirements.txt` | pymupdf, beautifulsoup4, lxml, numpy, httpx, ollama, psycopg[binary], yt-dlp, youtube-transcript-api, fastapi, uvicorn |

Hardware used: a laptop with a 4 GB Quadro T1000. `llama3.1:8b` with an 8k context runs partly on CPU (19 of 33 layers on the GPU), so a 200-token answer takes about 65 s and a planner call about 8 s. Retrieval itself takes about 0.2 s.

## First-time setup
```powershell
# 1. Python environment
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Models
ollama pull llama3.1:8b
ollama pull nomic-embed-text

# 3. Database: copy .env.example to .env and set PGADMIN_URL (a superuser), then
.\.venv\Scripts\python.exe -I scripts\setup_db.py
```
`setup_db.py`:
- creates the `cclas_rag` role (random password) and database;
- appends `DATABASE_URL` to `.env`;
- creates the schema, refusing to run if pgvector is missing;
- never prints passwords.

`.env` is gitignored and must never be committed.

### Installing pgvector on Windows
pgvector has no official Windows binaries, so build it from source:
1. Open the **"x64 Native Tools Command Prompt for VS 2022"**, or run `vcvars64.bat`. The `x64_x86` prompt builds 32-bit and fails with `C2196 case value '4' already used`.
2. In the pgvector source folder:
   ```
   set "PGROOT=C:\Program Files\PostgreSQL\17"
   nmake /F Makefile.win
   ```
3. Copy the built files into PostgreSQL. This needs admin rights: `scripts\install_pgvector.cmd` copies `vector.dll`, `vector.control` and `vector--*.sql`.
4. `setup_db.py` (or `init_schema`) runs `CREATE EXTENSION vector`.

## Everyday commands
| Task | Command |
|---|---|
| Ingest or refresh a product | `python -I scripts\ingest.py [product] [--limit N]` |
| Web UI + HTTP API | `python -I scripts\serve.py [--host 127.0.0.1] [--port 8888]` (see [api.md](api.md)) |
| Ask (interactive) | `python -I scripts\ask.py [--product CCLAS] [--no-llm]` |
| Ask once | `python -I scripts\ask.py "question" [--debug] [--no-llm] [-k 8]` |
| Fetch and preview videos (no DB) | `python -I scripts\fetch_videos.py [product] [--show N]` |
| Crawler dry run (no DB) | `python -I scripts\crawl_check.py` |
| Check pgvector against brute force | `python -I scripts\compare_search.py` |
| Evaluate | `python -I scripts\evaluate.py [--full] [--only ids] [--no-hybrid]` |
| Compare retrieval settings | `python -I scripts\replay_retrieval.py eval\results\<run>.json` |

`python` here means `.\.venv\Scripts\python.exe`.

Interactive commands: `/debug` (show planner queries, passages, scores and gate score), `/new` (forget the conversation), `/quit`.

Database counts:
```powershell
.\.venv\Scripts\python.exe -I -c "import sys; sys.path.insert(0,'src'); from rag.config import load_env; load_env(); from rag.store import PostgresStore; print(PostgresStore().stats())"
```
This prints `(product, source_type, documents, chunks)` rows.

## Files on disk
| Path | Content | Safe to delete? |
|---|---|---|
| `data/cache/flare/` | cached docs HTML | yes: the next ingest re-crawls (about 15 min, 1,439 requests) |
| `data/cache/youtube/` | playlist and caption JSON | yes, but re-fetching can hit YouTube's rate limit |
| `data/logs/` | logs of background runs | yes |
| `eval/results/` | evaluation reports | yes (history is lost) |
| `.env` | database credentials | no |

## Speed settings
In `src/rag/config.py`. They were tuned on the dev laptop (4 GB Quadro T1000, 32 GB RAM) on 2026-11-27.

| Setting | Value | Effect |
|---|---|---|
| `LLM_NUM_GPU` | 19 | llama3.1 layers on the GPU (out of 33). Ollama's own estimate is 11. Override in `.env` with `LLM_NUM_GPU=<n>` or `LLM_NUM_GPU=auto`. |
| `LLM_KEEP_ALIVE` | 30m | How long the model stays loaded after a question. The API server also preloads it at start. |
| `LLM_MAX_ANSWER_TOKENS` | 2048 | Hard cap on one answer (about 1,500 words). |
| `QUERY_EMBED_OPTIONS` | `{"num_gpu": 0}` | Query embeddings on the CPU, so the embedding model never takes VRAM from llama3.1. |

To re-measure on another machine, ask the same question with different `LLM_NUM_GPU` values and compare `ollama ps` and the answer time.

## Troubleshooting
| Symptom | Cause / fix |
|---|---|
| `pgvector extension is not installed` | Install pgvector (above), then re-run `setup_db.py`. |
| `[video n/27] YouTube is rate-limiting caption requests` | YouTube's `IpBlocked` response, which is temporary. Cached videos are still used. Re-run `fetch_videos.py` hours later, then `ingest.py`. |
| Second ingest re-embeds everything | Should not happen (autocommit is on). Check that `CHUNKER_VERSION` hasn't changed and the glossary hasn't been edited broadly. |
| Answers are very slow | The model doesn't fit in GPU memory. `ollama ps` shows the CPU/GPU split: with the default settings it reads `43%/57% CPU/GPU`. If other apps use the GPU, the extra layers spill into shared memory and writing slows down: lower `LLM_NUM_GPU` in `.env` (for example `LLM_NUM_GPU=17`). On another machine, start with `LLM_NUM_GPU=auto`. |
| `ollama ps` shows `nomic-embed-text` on the GPU | Something embedded with the default options (an ingest, or an old server). Harmless, but it takes VRAM from llama3.1. Restart the API server. |
| Every question is refused | Check `MIN_SCORE`, that the embedding model is the one used at ingest, and that `stats()` shows chunks for the product. |
| An off-topic question gets answered | Run it with `--debug` and look at the gate score. Consider raising `MIN_SCORE` slightly, then re-evaluate. |
| Caption terms are wrong in answers | Add the misheard variant to `[glossary]` in the product TOML and re-ingest (only the affected segments are re-embedded). |
| Windows path errors in the cache | Cache filenames are already hashed. Keep the project path short. |

## Maintenance notes
- The `embedding_bytea` column in `chunks` is a leftover backup from before pgvector. It can be removed with `ALTER TABLE chunks DROP COLUMN embedding_bytea;`.
- After a large source change, run `evaluate.py` and compare the result with the previous report.
- To refresh the docs site, delete `data/cache/flare/` and run `ingest.py`. Changed topics are re-embedded, and removed topics are deleted.
