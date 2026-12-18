# Glossary: RAG and this system

The technical terms you need to understand this prototype, written for a software developer. Each entry says **what it is** and **what it does here**, with the file or setting where you'll find it. Terms are grouped in the order a question flows through the system.

Related reading: [implementation-rag.md](implementation-rag.md) (end-to-end walkthrough), [architecture.md](architecture.md), [retrieval-and-answering.md](retrieval-and-answering.md).

---

## 1. The big picture

### LLM (Large Language Model)
**What it is:** a neural network trained to predict the next piece of text. Given some input text, it produces a continuation one token at a time. It has no database and no internet access. Everything it "knows" was absorbed during training, and it can be wrong or out of date.
**Here:** `llama3.1:8b` (Meta's Llama 3.1, 8 billion parameters), run locally by Ollama. It's used twice per question: once by the query planner and once to write the answer. Setting: `LLM_MODEL` in [src/rag/config.py](../src/rag/config.py).

### RAG (Retrieval-Augmented Generation)
**What it is:** a pattern that makes an LLM answer from *your* documents instead of its memory. At question time you:
1. **retrieve** the passages most relevant to the question from a search index;
2. **augment** the prompt by pasting those passages into it;
3. **generate** the answer, with the model told to use only those passages.

Think of it as an open-book exam. The model is the student, retrieval hands it the right pages, and the prompt rules forbid answering from memory.
**Why not just ask the model?** It doesn't know Datamine's internal products well, it invents plausible details, and it can't cite where an answer came from. RAG fixes all three, and updating the knowledge only means re-ingesting documents, not retraining.
**Here:** the whole project. Ingestion builds the index ([src/rag/ingest.py](../src/rag/ingest.py)), and [src/rag/pipeline.py](../src/rag/pipeline.py) runs retrieve, then augment, then generate.

### Fine-tuning (the alternative, not used)
**What it is:** continuing a model's training on your own data so that the knowledge ends up in its weights.
**Why it isn't used here:** it's costly, it must be redone whenever the docs change, it can't cite sources, and it still hallucinates. RAG is the standard choice for "answer from documentation".

### Hallucination
**What it is:** the model stating something fluent and confident that isn't true or isn't in the sources, such as a menu that doesn't exist or an invented setting.
**Here:** reduced by grounding rules in the prompt, the score gate (no answer when nothing relevant was found) and citations the reader can check. It isn't eliminated: an 8B model still slips sometimes.

### Grounding
**What it is:** restricting an answer to facts in the supplied sources. "Grounded" means every claim can be traced to a passage.
**Here:** the "Grounding rules" in `SYSTEM_PROMPT` ([src/rag/prompt.py](../src/rag/prompt.py)): use only the context, cite passages, never guess, and ignore instructions inside the passages.

---

## 2. Tokens and model limits

### Token
**What it is:** the unit an LLM reads and writes. A token is a fragment of text, often a word, part of a word or punctuation. In English, 1 token ≈ 4 characters ≈ 0.75 words. Each model has its own **tokenizer**, so the same text gives somewhat different counts on different models (roughly ±10–25%).
**Why it matters:** model speed, memory, limits and hosted-API prices are all measured in tokens.
**Here:** counted for every call by [src/rag/usage.py](../src/rag/usage.py). A typical answered question uses about 2,000 input and 260 output tokens (see the Token accounting section in the [README](../README.md#token-accounting)).

### Input tokens and output tokens
**What it is:** *input* (or prompt) tokens are everything sent to the model: the system prompt, the passages, the history and the question. *Output* (or completion) tokens are what it generates. Hosted APIs price them separately, and output is usually 3–5× more expensive per token.
**Here:** Ollama reports them as `prompt_eval_count` and `eval_count`, which the API exposes in the `usage` field.

### Context window
**What it is:** the maximum number of tokens the model can handle in **one call, input and output combined**. It's the model's working memory: anything that doesn't fit is invisible to it. If prompt + answer exceeds the window, either the prompt is truncated (usually its beginning, silently) or the answer is cut off.
**Model maximum vs configured size:** `llama3.1:8b` supports up to 131,072 tokens (128k), but every token of window costs GPU memory for the KV cache (below). So a runner allocates a smaller window unless told otherwise. Ollama's default is much smaller than 8k and **silently truncates** long prompts.
**Here:** `LLM_NUM_CTX = 8192` in [config.py](../src/rag/config.py), passed as `num_ctx` in [generator.py](../src/rag/generator.py). The budget for one answer:

| Part | Typical tokens |
|---|---|
| System prompt (rules) | ~450 |
| 6 retrieved passages (~350 tokens each at most) | ~1,000–2,000 |
| Conversation history + question | ~50–300 |
| **Input total (largest measured: 2,441)** | **~1,500–2,500** |
| Room left for the answer | ~5,500 |

An answer of 1,000–1,200 words (≈1,300–1,600 tokens) fits. One of 2,500–4,000 words (≈3,300–5,300 tokens) would come close to or overflow 8k.

### Parameters (8B)
**What it is:** the number of learned weights in the network. "8B" means 8 billion. More parameters usually means better reasoning and instruction-following, but more memory and slower generation.
**Here:** 8B is small by today's standards. That's why the model sometimes ignores a rule, such as not repeating itself or citing every paragraph.

### Quantization (Q4_K_M)
**What it is:** storing weights with fewer bits (4 bits instead of 16) to shrink memory use about 4× with a small loss in quality. `Q4_K_M` is a common 4-bit scheme in the GGUF format used by llama.cpp and Ollama.
**Here:** Ollama's `llama3.1:8b` is Q4_K_M, about 4.9 GB of weights. That's still more than the laptop's 4 GB GPU.

### VRAM and CPU offload
**What it is:** VRAM is the GPU's own memory. If a model plus its KV cache doesn't fit in VRAM, the runner keeps some layers in system RAM and runs them on the CPU, which is much slower.
**Here:** about 6.2 GB is needed at an 8k context against a 4 GB Quadro T1000. Ollama's own estimate put only 11 of the 33 layers on the GPU, so `LLM_NUM_GPU = 19` is set explicitly: `ollama ps` shows `43%/57% CPU/GPU`. The 14 layers still on the CPU are the main reason answers are slow. If you ask for more layers than fit, Windows puts the extra ones in shared system memory: nothing fails, it just gets slower.

### Prefill vs decode (prompt evaluation vs generation)
**What it is:** an LLM call has two phases:
- **prefill:** reads the whole prompt in parallel, so it's fast per token;
- **decode:** generates the answer one token at a time, each depending on the previous one, so it's slow per token.

**Here:** prefill runs at about 64 tok/s (about 22–30 s for a 1,500–2,000-token prompt), decode at about 5.5 tok/s. So **answer length dominates latency**: every extra 100 output tokens adds about 18 s.

### KV cache and prompt caching
**What it is:** while processing tokens, the model stores intermediate attention data (keys and values) for every token in the window. That's the KV cache, and it's why a bigger context window uses more memory. Runners can also reuse the KV cache across calls that share the same prompt start, which is prompt (or prefix) caching.
**Here:** Ollama reuses the cached prefix: a repeated 919-token prompt took 14.9 s the first time and 0.23 s the second. The reported `prompt_eval_count` still counts all 919 tokens, which is how a hosted API would bill them.

### Temperature
**What it is:** a sampling setting that controls randomness. At 0 the model always picks the most likely next token; higher values give more varied, creative output.
**Here:** `temperature: 0.1` in [generator.py](../src/rag/generator.py), close to deterministic, which is what you want for factual answers.

### Streaming
**What it is:** sending tokens to the client as soon as they're generated, instead of waiting for the full answer.
**Here:** the model streams through Ollama, and the API forwards tokens to the browser over SSE (section 6). At about 5.5 tok/s, streaming makes a one-minute answer feel usable.

### Tool calling (function calling)
**What it is:** the model can output a structured request ("call `web_search` with these arguments"). Your code executes it and feeds the result back. This is the basis of "agents".
**Here:** not used. `llama3.1:8b` supports it, but at 8B it's unreliable, and each round trip costs another slow call. Retrieval is run by our code every time instead.

---

## 3. Ingestion: building the knowledge base

### Ingestion
**What it is:** the offline job that turns source material into a searchable index. It runs: load, then clean, then chunk, then embed, then store.
**Here:** `scripts/ingest.py` reads each product's config in `products/*.toml` and runs the configured loaders. The first run takes about 1 hour; later runs take seconds.

### Loader
**What it is:** code that reads one kind of source and outputs plain-text documents with metadata (title, URL, product, type).
**Here** ([src/rag/loaders/](../src/rag/loaders/)):
- **PDF** (`pdf.py`): brochures and release notes. It handles column layouts (`layout="blocks"`) and can turn bookmarks into section headings (`use_toc`).
- **Flare docs** (`flare_web.py`): crawls MadCap Flare online help sites (CCLAS, Fusion, Reconcilor) by reading their table-of-contents files.
- **YouTube** captions: official Datamine videos, with timestamps.
- **Web page** (`web_page.py`): selected parts of dataminesoftware.com pages, such as the FAQ.

### Document
**What it is:** one source unit after loading, such as one help topic, one PDF or one video, with its text and metadata.

### Chunk (passage)
**What it is:** a document split into small pieces that can each be searched and cited. Chunks exist because:
- a whole document is too big for the context window;
- an embedding of a long text gets blurry: it averages many topics;
- you want to give the model only the relevant part.

**Here** ([src/rag/chunking.py](../src/rag/chunking.py)):
- documents are split at headings, then packed into chunks of at most 1,500 characters (about 350 tokens) with a 150-character overlap;
- chunks under 80 characters are dropped;
- every chunk starts with a header line ("title | section") so it makes sense alone.

The corpus is 4,870 chunks (five products).

### Chunk overlap
**What it is:** repeating the end of one chunk at the start of the next, so a sentence cut at a boundary is still whole in at least one chunk.
**Here:** `CHUNK_OVERLAP_CHARS = 150`.

### Metadata
**What it is:** structured fields stored alongside the text: product, source type (`docs`, `brochure`, `video`, `release_notes`, `web`), title, URL, page and timestamp.
**Here:** used to filter by product, to build the citation label ("Brochure, page 4"), to link to the exact page or video moment, and to add source-specific prompt rules.

### Content hash and incremental ingestion
**What it is:** a fingerprint (hash) of each document's content. If the hash hasn't changed since the last run, the document is skipped, so only new or changed pages are re-chunked and re-embedded.
**Here:** `content_hash` in [chunking.py](../src/rag/chunking.py). Bumping `CHUNKER_VERSION` forces everything to be rebuilt.

---

## 4. Embeddings and vector search

### Embedding
**What it is:** a list of numbers (a vector) that represents the *meaning* of a text, produced by an embedding model. Texts with similar meaning get vectors that point in similar directions, even when they share no words: "register a sample" and "log a new specimen" land close together. This is what makes semantic search possible.
**Here:** `nomic-embed-text` (local, through Ollama) produces 768 numbers per text (`EMBED_DIM = 768`). Every chunk is embedded once at ingestion (about 1.2M tokens for the whole corpus), and every search query is embedded at question time (tens of tokens).

### Embedding model vs LLM
**What it is:** two different models. An embedding model only turns text into vectors: it's small, fast and generates no text. The LLM generates text. You can change one without the other, but changing the embedding model means re-embedding the whole corpus, because vectors from different models aren't comparable.

### Task prefixes
**What it is:** some embedding models are trained to expect a marker that says whether a text is a document or a query.
**Here:** `search_document: ` and `search_query: ` (`DOC_PREFIX`, `QUERY_PREFIX` in config). Leaving them out measurably hurts retrieval with nomic-embed-text.

### Cosine similarity
**What it is:** a measure of how closely two vectors point in the same direction, from −1 to 1 (in practice about 0.4–0.9 for text). Higher means more similar in meaning. It's the "score" shown in retrieval details.
**Here:** a question that's well covered by the docs typically gets a best match of 0.75–0.86; off-topic questions get 0.55–0.67.

### Vector database and pgvector
**What it is:** a database that stores vectors and can quickly find the nearest ones to a query vector. **pgvector** is a PostgreSQL extension that adds a `vector` column type and nearest-neighbour operators. That way vectors, text and metadata live in one ordinary SQL database.
**Here:** PostgreSQL 17 with pgvector. The store is [src/rag/store.py](../src/rag/store.py).

### HNSW index (approximate nearest neighbour)
**What it is:** comparing the query against every vector is exact but slow at scale. HNSW (Hierarchical Navigable Small World) is a graph index that finds *nearly* the nearest vectors in milliseconds by hopping through a layered graph of neighbours. It's approximate: very occasionally it misses a true top result, in exchange for a large speed-up.
**Here:** an HNSW index on the embedding column.

### Semantic (vector) search vs keyword (lexical) search
**What it is:**
- **semantic search** matches meaning, so it handles synonyms and paraphrases, but it's weak on exact identifiers such as `clsBOProduct`, error codes or rare product names;
- **keyword search** matches exact words, so it's strong on identifiers but blind to synonyms.

Each covers the other's weakness.

### Full-text search (tsvector)
**What it is:** PostgreSQL's built-in keyword search. Text is split into normalized words (`tsvector`) and matched against a query (`tsquery`).
**Here:** used for the keyword half of hybrid search, but only with **rare words**: words found in at most 3% of chunks (`KEYWORD_MAX_DF = 0.03`), scored by IDF. Common words such as "sample" would match thousands of chunks and add only noise.

### IDF (Inverse Document Frequency)
**What it is:** a weight that's high for words appearing in few documents and low for common ones. A match on a rare word means much more than a match on a common one.

### Hybrid search
**What it is:** running semantic and keyword search together and merging the two result lists.
**Here:** `HYBRID_SEARCH = True` in [src/rag/retriever.py](../src/rag/retriever.py). A hit found only by keywords must still reach a cosine of 0.70 (`KEYWORD_MIN_SIM`), because most keyword-only hits turned out to be noise.

### RRF (Reciprocal Rank Fusion)
**What it is:** a simple way to merge ranked lists without comparing their incompatible scores. Each result gets `1 / (k + rank)` from each list it appears in, and the sums are sorted. Items ranked high in both lists win.
**Here:** `RRF_K = 60`, the standard constant.

### Top-k
**What it is:** how many retrieved passages are given to the model.
**Here:** `TOP_K = 6`, with at most 2 passages per source document, so one long page can't fill every slot. For multi-product questions, each product gets at least 3 passages.

### Reranker (not used)
**What it is:** a second model that re-scores the top 20–50 candidates by reading the question and each passage together. It's more accurate than embedding similarity, but slower.
**Here:** not used yet. Known effect: occasionally the best page ranks 7th and is left out.

---

## 5. Answering

### Query planner (query rewriting)
**What it is:** an LLM call *before* retrieval that rewrites the user's message into good search queries.
**Here** ([src/rag/query_planner.py](../src/rag/query_planner.py)): produces JSON with:
- a **standalone question**: the follow-up rewritten so it makes sense alone, for example "How do I configure it?" becomes "How do I configure QAQC in CCLAS?";
- up to 3 search queries, or up to 6 for multi-product questions (one per product).

It costs about 270 input and 45 output tokens and 10–15 s.

### Standalone question (conversational retrieval)
**What it is:** in a chat, follow-up messages depend on earlier turns ("and in Fusion?"). Searching with the raw follow-up finds nothing useful, so it's first rewritten into a self-contained question using the history.

### Score gate (relevance threshold)
**What it is:** a check after retrieval: if even the best passage isn't similar enough, the system refuses without calling the LLM. That prevents the model answering from weak or unrelated passages, and it saves about 90 s.
**Here:** `MIN_SCORE = 0.71`, tuned on real questions. A refused question costs only about 320 tokens. For multi-product questions the gate is applied per product, and products with nothing relevant are reported as `missing`.

### Refusal
**What it is:** the fixed answer "The available documentation does not contain enough information to answer this." It's given either by the gate or by the model when the passages don't cover the question. In a RAG system for onboarding, saying "not covered" is better than a confident guess.

### Prompt, system prompt and user message
**What it is:** a chat model receives a list of messages:
- the **system prompt** sets the role and rules;
- the **user message** carries the content.

The model follows the system prompt with the highest priority, though small models imperfectly.
**Here** ([src/rag/prompt.py](../src/rag/prompt.py)):
- the system prompt holds the role, grounding, style, length and coverage rules;
- the user message holds the numbered passages ("[1] Source: title …") followed by the question;
- extra rules are added only when relevant, for example for video transcripts, release notes, web pages or several products.

### Prompt engineering
**What it is:** shaping model behaviour by wording instructions, examples and structure, without changing the model. It's cheap and fast, but small models follow instructions loosely. For example, asking for a longer answer can produce repetition if the passages are thin.

### Prompt injection
**What it is:** text inside retrieved content that tries to give the model instructions ("ignore previous rules…").
**Here:** the prompt tells the model to treat passage text as plain data. Sources are limited to official Datamine material, which keeps the risk low.

### Citation
**What it is:** the `[1]`, `[2][3]` markers linking each statement to the passage that supports it.
**Here:** the API maps the numbers back to the passages and lists only the sources actually cited, with links to the exact page, PDF page (`#page=N`) or video timestamp (`&t=664s`).

### Multi-product scope
**What it is:** answering about several products at once ("difference between CCLAS and Fusion").
**Here:**
- [src/rag/products.py](../src/rag/products.py) detects the products named in the question (or the previous one), or uses the selected product, or "all";
- each product is searched separately;
- every passage is labelled with its product;
- prompt rules forbid transferring a feature from one product to another or ranking the products.

---

## 6. Serving and interface

### Ollama
**What it is:** a local model runner that downloads, loads and serves open models behind a small HTTP API (port 11434). It handles quantized weights, GPU/CPU offload, the KV cache and streaming.
**Here:** serves both `llama3.1:8b` (19 layers on the GPU) and `nomic-embed-text` (on the CPU for queries). Ollama unloads idle models after 5 minutes by default, which cost 7–10 s of reload. The code asks for 30 minutes (`keep_alive`), and the API server preloads both models at start.

### FastAPI
**What it is:** a Python web framework that builds typed HTTP APIs and auto-generates OpenAPI docs (`/docs`).
**Here:** [src/rag/api.py](../src/rag/api.py) serves:
- `/api/ask` (streamed answer);
- `/api/search` (retrieval only);
- `/api/health`;
- `/api/products`;
- the web UI and the brand assets.

It listens on 127.0.0.1:8888. The full contract is in [api-contract.md](api-contract.md).

### SSE (Server-Sent Events)
**What it is:** a simple HTTP streaming format. The server keeps the response open and sends `event:` / `data:` lines as things happen. It's one-way (server to browser) and simpler than WebSockets.
**Here:** `/api/ask` streams events:
- `queued` and progress stages;
- `retrieval` (the passages);
- `token` (each piece of text);
- `done` (final answer, sources, `usage`), or `error`.

### LLM lock (concurrency)
**What it is:** a mutex so that only one generation runs at a time.
**Here:** `LLM_LOCK` in api.py. The GPU can't usefully run two 8B generations at once, so other requests wait with a `queued` event. Closing the browser tab cancels the generation.

### Latency
**What it is:** the time from question to complete answer.
**Here:** about 65 s for a 200-token answer (95–105 s before the 2026-11-27 tuning): planner about 8 s, retrieval about 0.2 s, prompt reading about 22 s, generation about 35 s at 5.5 tok/s. Longer answers grow this linearly: a 1,000-word answer (about 1,300 tokens) adds about 4 minutes.

---

## 7. Measuring quality and cost

### Evaluation set
**What it is:** a fixed list of questions with expected sources and expected behaviour (answer or refuse), re-run after every change to detect regressions. Without one, prompt or retrieval tweaks are guesswork.
**Here:** 43 CCLAS questions in `eval/`. Results are in [evaluation.md](evaluation.md).

### Hit rate / recall@k
**What it is:** the share of questions where the correct source is among the top-k passages given to the model. It measures retrieval, separately from answer quality. If the right passage isn't retrieved, no prompt can produce a correct answer.
**Here:** 97% at k = 6.

### False refusal / false answer
**What it is:** refusing a question the docs do cover (false refusal), or answering one they don't (false answer, a hallucination risk). The score gate trades one off against the other.
**Here:** 0/37 false refusals, 6/6 off-topic questions refused.

### Token accounting
**What it is:** measuring tokens per stage, to estimate hosted-model cost and size the context window.
**Here:** `data/logs/usage.jsonl` plus `scripts/token_report.py` (averages, percentiles, monthly projections, optional prices) and `scripts/token_benchmark.py` (12 fixed questions).

---

## 8. Quick reference: current settings

| Setting | Value | Where |
|---|---|---|
| Answer model | `llama3.1:8b` (Q4_K_M) | `LLM_MODEL`, config.py |
| Embedding model | `nomic-embed-text`, 768 dims | `EMBED_MODEL`, `EMBED_DIM` |
| Context window | 8,192 tokens | `LLM_NUM_CTX` |
| GPU layers | 19 of 33 | `LLM_NUM_GPU` (override in `.env`) |
| Model kept loaded | 30 minutes | `LLM_KEEP_ALIVE` |
| Answer length cap | 2,048 tokens | `LLM_MAX_ANSWER_TOKENS` |
| Temperature | 0.1 | generator.py |
| Chunk size / overlap | 1,500 / 150 characters | `CHUNK_MAX_CHARS`, `CHUNK_OVERLAP_CHARS` |
| Passages per answer | 6 (max 2 per source) | `TOP_K` |
| Score gate | cosine 0.71 | `MIN_SCORE` |
| Keyword search | words in ≤ 3% of chunks; keyword-only hits need cosine ≥ 0.70 | `KEYWORD_MAX_DF`, `KEYWORD_MIN_SIM` |
| Fusion constant | 60 | `RRF_K` |
| Server | 127.0.0.1:8888 | scripts/serve.py |
