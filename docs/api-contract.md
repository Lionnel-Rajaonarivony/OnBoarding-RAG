# API contract

The exact contract of the HTTP API in [`src/rag/api.py`](../src/rag/api.py): requests, responses, status codes and streaming events. All examples are **real responses**, captured from the running server on 2026-11-17 (multi-product example: 2026-11-18); long passage texts are shortened and marked `…`.

For an overview of the API and the web interface, see [api.md](api.md).

| | |
|---|---|
| Base URL | `http://127.0.0.1:8888` (default of `scripts/serve.py`; change with `--host` / `--port`) |
| API version | `0.1` (shown in `/openapi.json`) |
| Format | JSON, UTF-8. Streaming route: Server-Sent Events (`text/event-stream`) |
| Authentication | **None**, except `/api/admin` (password, see [§13](#13-administration)). The server listens on localhost by default; don't expose it beyond a trusted network. Saved conversations belong to a browser identity cookie (see [§12](#12-saved-conversations)) |
| Rate limiting | None. LLM work is serialised: one answer at a time (see [Concurrency](#concurrency)) |
| Machine-readable schema | `GET /openapi.json`; interactive docs at `GET /docs` |

## Contents
1. [Endpoints](#1-endpoints)
2. [Shared types](#2-shared-types)
3. [GET /api/health](#3-get-apihealth)
4. [GET /api/products](#4-get-apiproducts)
5. [POST /api/search](#5-post-apisearch)
6. [POST /api/ask](#6-post-apiask)
7. [POST /api/ask/stream](#7-post-apiaskstream)
8. [GET /api/source-file](#8-get-apisource-file)
9. [Errors](#9-errors)
10. [Concurrency, cancellation and timing](#10-concurrency-cancellation-and-timing)
11. [Client rules](#11-client-rules)
12. [Saved conversations](#12-saved-conversations)
13. [Administration](#13-administration)

---

## 1. Endpoints

| Method | Path | Purpose | Calls the LLM | Typical time |
|---|---|---|---|---|
| GET | `/api/health` | server, models and database status | no | < 0.1 s |
| GET | `/api/products` | products and their sources | no | < 0.1 s |
| POST | `/api/search` | retrieval only: passages, scores, would it be answered | only if `use_planner: true` | 0.1–0.5 s (planner: 10–30 s) |
| POST | `/api/ask` | full answer, one JSON response | yes | 60–100 s; about 13 s when refused by the gate |
| POST | `/api/ask/stream` | full answer, streamed as SSE | yes | same as `/api/ask`, first event immediately |
| GET | `/api/source-file` | a local PDF cited as a source | no | file download |
| GET | `/api/conversations` | the requester's saved conversations, most recently updated first | no | < 0.1 s |
| POST | `/api/conversations` | create a conversation | no | < 0.1 s |
| GET | `/api/conversations/{id}` | one conversation with all its messages | no | < 0.1 s |
| PATCH | `/api/conversations/{id}` | rename it | no | < 0.1 s |
| DELETE | `/api/conversations/{id}` | delete it and its messages | no | < 0.1 s |
| various | `/api/admin/…` | products, sources and indexing, with a password (see [§13](#13-administration)) | no | < 1 s; indexing runs in the background |

Also served, outside the contract:
- `/` is the web interface (`web/`), and `/admin` the admin panel;
- `/assets/...` holds the graphic charter's logo and icons;
- `/docs` and `/redoc` are the API documentation, and `/openapi.json` its schema.

---

## 2. Shared types

### 2.1 `Turn`: an earlier exchange, for follow-up questions
| Field | Type | Required | Rules |
|---|---|---|---|
| `question` | string | yes | max 2,000 characters |
| `answer` | string | no (default `""`) | max 20,000 characters. The planner reads only its first 300 characters, so clients may send just the start (the web UI sends 2,000) |

### 2.2 `Hit`: one retrieved passage
| Field | Type | Meaning |
|---|---|---|
| `n` | int | Passage number, 1-based. It is the number the answer cites as `[n]` |
| `product` | string | Product the passage belongs to (`"CCLAS"`, `"Centric"`, `"Fusion"`) |
| `score` | float | Cosine similarity between the query and the passage (0–1, 4 decimals) |
| `via` | string | How it was found: `"vector"`, `"keyword"` or `"vector+keyword"` |
| `source_type` | string | `"docs"`, `"brochure"`, `"video"`, `"release_notes"` or `"web"` |
| `label` | string | Human-readable citation, ready to display |
| `title` | string | Document title |
| `section` | string | Breadcrumb, PDF chapter or video time range. Can be `""` |
| `page` | int \| null | PDF page; `null` for web pages and videos |
| `url` | string | Link to open the source. **Absolute** for web sources: docs page, video at the right second, or remote PDF with `#page=N`. **Relative** for local PDFs: `/api/source-file?path=…#page=N`, resolve it against the base URL |
| `chunk_id` | string | Stable identifier of the passage |
| `text` | string | Passage text, starting with a `title \| section \| heading` line |

> `hits` are in **retrieval order** (round-robin merge of the search queries), **not sorted by `score`**. Always use `n`, never the position or the score, to match citations.

### 2.3 `Retrieval`: what retrieval found
Returned by `/api/search` and `/api/ask`, and sent as the `retrieval` event of the stream.

| Field | Type | Meaning |
|---|---|---|
| `question` | string | The question as sent |
| `standalone` | string | The question rewritten to stand alone (follow-ups resolved). Equal to `question` when the planner is off |
| `queries` | string[] | Search queries actually run. The first is `standalone`, plus up to 3 from the planner |
| `gate_score` | float | Best vector similarity of the **standalone question** (not of the planner's queries) |
| `min_score` | float | Threshold, currently `0.71` |
| `sufficient` | bool | `gate_score >= min_score`. If `false`, no answer is generated |
| `products` | string[] | Products searched for this question (see [Product scope](#25-product-scope)) |
| `product_scores` | object | Gate score per product, e.g. `{"CCLAS": 0.7809, "Fusion": 0.7489}`. One product: equals `gate_score` |
| `missing` | string[] | Products searched but with no relevant material (score below `min_score`). Their passages are left out, and the model is told to say they aren't covered |
| `hits` | `Hit[]` | Up to `k` passages for one product. With several products: about `k / number of products` each (at least 3), **grouped by product**. **Returned even when `sufficient` is `false`** (useful for debugging) |

With several products, `gate_score` is the best of `product_scores`, and `sufficient` is `true` if at least one product passed.

### 2.4 `Answer`: the outcome of generation
Returned by `/api/ask`, and sent as the `done` event of the stream.

| Field | Type | Meaning |
|---|---|---|
| `answer` | string | Answer text in light Markdown (paragraphs, `-` and `1.` lists, `**bold**`, `` `code` ``, `#` headings) with `[n]` citations. **Untrusted text: escape it before display** |
| `refused_by_gate` | bool | `true` if the gate stopped the question; the LLM was not called |
| `refused` | bool | `true` if refused by the gate, **or** if the model itself answered with the refusal sentence (contains it and is under 300 characters) |
| `cited` | int[] | Sorted, unique `n` values cited as `[n]` (only `n` between 1 and the number of hits). Forms like `[1, 3]` are not detected; `[1][3]` is |
| `timings` | object | Seconds per step: `plan`, `retrieve`, `generate` (2 decimals) |
| `seconds` | float | Total time |
| `usage` | `Usage` | Tokens consumed by this question, per stage (see [2.6](#26-usage-token-counts)) |

The refusal sentence is exactly: `The available documentation does not contain enough information to answer this.`

---

### 2.5 Product scope
The `product` field of a request is the **selected** product (a name, case-insensitive) or `"all"`. The products actually used are:

1. **the products named in the question**, matched as whole words: the product name or an `aliases` entry of its config;
2. otherwise **the products named in the previous question** of `history`, so "How do they differ?" keeps its scope;
3. otherwise **the selected product**, or every product for `"all"`.

| Request | `products` in the response |
|---|---|
| `"What is Fusion used for?"`, product `CCLAS` | `["Fusion"]`: a named product takes precedence |
| `"What is the difference between CCLAS and Fusion?"` | `["CCLAS", "Fusion"]` |
| `"How do they differ for QAQC?"` after the question above | `["CCLAS", "Fusion"]` |
| `"How do I register samples?"`, product `CCLAS` | `["CCLAS"]` |
| `"Which Datamine products manage laboratory samples?"`, product `all` | `["CCLAS", "Centric", "Fusion"]` |

With **one product**, behaviour is exactly as before. With **several**:
- each product is searched in its own corpus with its own queries: the question focused on that product, its overview ("What is X and what is it used for?") when the user named it, and the planner's per-product queries;
- each product passes the gate on its own (`product_scores`);
- the model gets passages labelled with their product, and rules that forbid attributing one product's features to another or ranking the products.

### 2.6 `Usage`: token counts
Returned in `Answer` (`/api/ask`, `done` event) and by `/api/search`. Counts come from the local models' own tokenizers via Ollama, and include cached prompt prefixes, as a hosted API would bill them.

```json
{"stages": {
   "embed_query": {"model": "nomic-embed-text", "calls": 4, "input_tokens": 60,  "output_tokens": 0},
   "planner":     {"model": "llama3.1:8b",      "calls": 1, "input_tokens": 255, "output_tokens": 48},
   "answer":      {"model": "llama3.1:8b",      "calls": 1, "input_tokens": 1468, "output_tokens": 200}},
 "input_tokens": 1783, "output_tokens": 248, "total_tokens": 2031}
```
| Stage | When | Tokens |
|---|---|---|
| `embed_query` | each search query (question, planner queries, per-product queries) | input only |
| `planner` | query planner call (not with `use_planner: false`) | input + output |
| `answer` | answer generation (absent when refused by the gate) | input + output |

A stage that didn't run is absent. A stream cancelled during generation has no `done` event, so it reports no usage.

## 3. GET /api/health

Server status, used by the interface every 15 s.

**200 OK**
```json
{
  "status": "ok",
  "llm_model": "llama3.1:8b",
  "embed_model": "nomic-embed-text",
  "min_score": 0.71,
  "llm_busy": false,
  "chunks": [
    {"product": "CCLAS",   "source_type": "brochure",      "documents": 15,   "chunks": 15},
    {"product": "CCLAS",   "source_type": "docs",          "documents": 1333, "chunks": 3541},
    {"product": "CCLAS",   "source_type": "video",         "documents": 201,  "chunks": 201},
    {"product": "Centric", "source_type": "brochure",      "documents": 6,    "chunks": 6},
    {"product": "Centric", "source_type": "release_notes", "documents": 31,   "chunks": 85},
    {"product": "Centric", "source_type": "web",           "documents": 10,   "chunks": 10},
    {"product": "Fusion",  "source_type": "docs",          "documents": 123,  "chunks": 264}
  ]
}
```
- `llm_busy`: `true` while an answer is being generated. A new `/api/ask` call would then wait.
- `documents`: source documents (a page, a topic or a video segment); `chunks`: indexed passages.

**503 Service Unavailable**: the database can't be reached.
```json
{"detail": "database unavailable"}
```
Ollama is **not** checked here: if it is down, `/api/health` still answers 200 and the failure appears at the first question.

---

## 4. GET /api/products

One entry per `products/*.toml` file.

**200 OK**
```json
[
  {"product": "CCLAS",
   "sources": [{"type": "pdf", "title": "CCLAS Brochure"},
               {"type": "flare", "title": "CCLAS EL Documentation"},
               {"type": "youtube_playlist", "title": "Datamine CCLAS videos (YouTube)"}],
   "chunks": {"brochure": 15, "docs": 3541, "video": 201}},
  {"product": "Centric",
   "sources": [{"type": "pdf", "title": "Centric Brochure"},
               {"type": "pdf", "title": "Centric Release Notes"},
               {"type": "web_page", "title": "Centric 2.22 Release Highlights"},
               {"type": "web_page", "title": "Centric 2.20 Release Highlights"},
               {"type": "web_page", "title": "Datamine Production Solutions FAQ"}],
   "chunks": {"brochure": 6, "release_notes": 85, "web": 10}},
  {"product": "Fusion",
   "sources": [{"type": "flare", "title": "Fusion Documentation"}],
   "chunks": {"docs": 264}}
]
```
- `sources[].type` is the **loader** type (`pdf`, `flare`, `youtube_playlist`, `web_page`).
- `chunks` keys are **source types** as found in `Hit.source_type`.
- A product configured but not yet ingested has `"chunks": {}`.

---

## 5. POST /api/search

Retrieval only, so it's fast and free. Use it to preview passages, test questions, or build your own answer flow.

**Request body**
| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `question` | string | yes | | 1 to 2,000 characters |
| `product` | string | no | `"CCLAS"` | a name from `/api/products` (case-insensitive) or `"all"`; see [Product scope](#25-product-scope) |
| `k` | int | no | `6` | 1 to 20: number of passages |
| `use_planner` | bool | no | `false` | `true`: rewrite the question and add search queries (one LLM call, 10–30 s, waits if an answer is in progress) |
| `history` | `Turn[]` | no | `[]` | max 20, oldest first. Used to keep the product scope of a follow-up, and by the planner when `use_planner` is `true` |

**200 OK**: `Retrieval` plus `timings` (seconds, 3 decimals; `plan` is `0.0` without the planner) and `usage` (see [2.6](#26-usage-token-counts)).

Example: answerable question, planner off.
```http
POST /api/search
{"question": "How do I upgrade Centric to 2.22?", "product": "centric", "k": 2}
```
```json
{
  "question": "How do I upgrade Centric to 2.22?",
  "standalone": "How do I upgrade Centric to 2.22?",
  "queries": ["How do I upgrade Centric to 2.22?"],
  "gate_score": 0.8126,
  "min_score": 0.71,
  "sufficient": true,
  "hits": [
    {"n": 1, "score": 0.8126, "via": "vector+keyword", "source_type": "release_notes",
     "label": "Centric Release Notes, page 14 (Centric 2.22 (February 2026) > Upgrade Notes > In-Place Upgrade)",
     "title": "Centric Release Notes", "section": "Centric 2.22 (February 2026)", "page": 14,
     "url": "https://docs.dataminesoftware.com/Centric/Centric%202.22%20Release%20Notes.pdf#page=14",
     "chunk_id": "Centric|https://docs.dataminesoftware.com/Centric/Centric%202.22%20Release%20Notes.pdf|p14#2",
     "text": "Centric Release Notes | Centric 2.22 (February 2026) | Upgrade Notes > In-Place Upgrade\nThis release supports in-place upgrades from previous versions. Users no longer need to uninstall before running the installer. Run the new installer and follow the upgrade prompts."},
    {"n": 2, "score": 0.8042, "via": "vector+keyword", "source_type": "release_notes",
     "label": "Centric Release Notes, page 11 (Centric 2.22 (February 2026))",
     "title": "Centric Release Notes", "section": "Centric 2.22 (February 2026)", "page": 11,
     "url": "https://docs.dataminesoftware.com/Centric/Centric%202.22%20Release%20Notes.pdf#page=11",
     "chunk_id": "Centric|https://docs.dataminesoftware.com/Centric/Centric%202.22%20Release%20Notes.pdf|p11#0",
     "text": "Centric Release Notes | Centric 2.22 (February 2026)\nCentric 2.22 (February 2026)\nCentric 2.22 is a comprehensive update …"}
  ],
  "timings": {"plan": 0.0, "retrieve": 0.096}
}
```

Example: off-topic question. Passages are still returned, with `sufficient: false`.
```json
{
  "question": "What is the capital of France?",
  "standalone": "What is the capital of France?",
  "queries": ["What is the capital of France?"],
  "gate_score": 0.5092, "min_score": 0.71, "sufficient": false,
  "hits": [
    {"n": 1, "score": 0.5092, "via": "vector", "source_type": "docs",
     "label": "Create a Reference Code for a Contractor (Fusion Installation > Reference Codes > Collar Tab)",
     "title": "Create a Reference Code for a Contractor", "section": "Fusion Installation > Reference Codes > Collar Tab",
     "page": null,
     "url": "https://docs.dataminesoftware.com/Fusion/Latest/Fusion-Administrator/Create-a-Reference-Code-for-a-Contractor.htm",
     "chunk_id": "Fusion|https://docs.dataminesoftware.com/Fusion/Latest/Fusion-Administrator/Create-a-Reference-Code-for-a-Contractor.htm#0",
     "text": "Create a Reference Code for a Contractor | Fusion Installation > Reference Codes > Collar Tab\nAn optional list of contractors …"},
    {"n": 2, "…": "…"}
  ],
  "timings": {"plan": 0.0, "retrieve": 0.1}
}
```

Example: follow-up with the planner. The planner resolves "it" from the history.
```http
POST /api/search
{"question": "And how do I connect it to CCLAS EL first?", "product": "CCLAS", "k": 2, "use_planner": true,
 "history": [{"question": "How do I track samples with the CCLAS EL Mobile app?",
              "answer": "The CCLAS EL Mobile app lets field staff scan and track samples [1]."}]}
```
```json
{
  "question": "And how do I connect it to CCLAS EL first?",
  "standalone": "And how do I connect the CCLAS EL Mobile app to CCLAS EL first?",
  "queries": ["And how do I connect the CCLAS EL Mobile app to CCLAS EL first?",
              "CCLAS EL Mobile app connection", "CCLAS EL Mobile app setup", "CCLAS EL Mobile app configuration"],
  "gate_score": 0.8259, "min_score": 0.71, "sufficient": true,
  "hits": ["…"],
  "timings": {"plan": 18.343, "retrieve": 0.402}
}
```

Errors: 404 for an unknown product, 422 for an invalid body (see [Errors](#9-errors)).

---

## 6. POST /api/ask

Full answer in one response. The connection stays open until the answer is complete, so set a client timeout of **at least 3 minutes**. For an interactive interface, prefer [`/api/ask/stream`](#7-post-apiaskstream).

**Request body**
| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `question` | string | yes | | 1 to 2,000 characters |
| `product` | string | no | `"CCLAS"` | a product name (case-insensitive) or `"all"`; see [Product scope](#25-product-scope) |
| `k` | int | no | `6` | 1 to 20: passages given to the model |
| `history` | `Turn[]` | no | `[]` | max 20, oldest first. The planner reads the last 2 turns. The web interface sends the last 4 |

The planner always runs here.

**200 OK**: `Retrieval` and `Answer` merged into one object.

Example: refused by the gate (the LLM writes nothing, about 13 s).
```http
POST /api/ask
{"question": "Who is the CEO of Datamine?", "product": "CCLAS", "k": 2}
```
```json
{
  "question": "Who is the CEO of Datamine?",
  "standalone": "Who is the CEO of Datamine?",
  "queries": ["Who is the CEO of Datamine?", "Datamine CEO", "Datamine leadership", "Datamine executive team"],
  "gate_score": 0.648, "min_score": 0.71, "sufficient": false,
  "hits": [
    {"n": 1, "score": 0.648, "via": "vector", "source_type": "video",
     "label": "Video transcript: Introduction to Datamine's Laboratory Advisory Services (0:05-1:38, published 2024)",
     "url": "https://www.youtube.com/watch?v=yGS3-Iy75f4&t=5s", "…": "…"},
    {"n": 2, "…": "…"}
  ],
  "answer": "The available documentation does not contain enough information to answer this.",
  "refused_by_gate": true,
  "refused": true,
  "cited": [],
  "timings": {"plan": 13.37, "retrieve": 0.26, "generate": 0.0},
  "seconds": 13.62
}
```

For an answered question the shape is the same, with `refused: false`, a real `answer` and the cited numbers. See the `done` event in the next section for a real example.

---

### 6.1 Real example: a multi-product question
```http
POST /api/ask
{"question": "What is the difference between CCLAS and Fusion?", "product": "CCLAS"}
```
```json
{
  "question": "What is the difference between CCLAS and Fusion?",
  "standalone": "What is the difference between CCLAS and Fusion?",
  "queries": ["What is the difference between CCLAS and Fusion?", "What is the difference between CCLAS?", "CCLAS product",
              "difference between CCLAS and Fusion", "What is CCLAS and what is it used for?",
              "What is the difference between Fusion?", "Fusion product", "What is Fusion and what is it used for?"],
  "gate_score": 0.7809, "min_score": 0.71, "sufficient": true,
  "products": ["CCLAS", "Fusion"],
  "product_scores": {"CCLAS": 0.7809, "Fusion": 0.7489},
  "missing": [],
  "hits": [
    {"n": 1, "product": "CCLAS", "label": "CCLAS Brochure, page 15", "…": "…"},
    {"n": 2, "product": "CCLAS", "label": "Video transcript: CCLAS and Fusion Integration - Combining your LIMS and GDMS I Dion Borg, Natalia Valenzuela …", "…": "…"},
    {"n": 3, "product": "CCLAS", "…": "…"},
    {"n": 4, "product": "Fusion", "…": "…"},
    {"n": 5, "product": "Fusion", "…": "…"},
    {"n": 6, "product": "Fusion", "label": "Fusion Functionality", "…": "…"}
  ],
  "answer": "Based on the provided context, here's a comparison of CCLAS and Fusion:\n\nCCLAS is a laboratory information management system (LIMS) that automates laboratory processes, including sample registration, barcode label printing, and online data capture from analytical instruments [1]. …\n\nFusion, on the other hand, is a comprehensive geological database management system tailored for mining and exploration projects [6]. …\n\nIt's worth noting that CCLAS and Fusion can be integrated, allowing for real-time data transfer between the two systems [2]. …",
  "refused_by_gate": false, "refused": false, "cited": [1, 2, 6],
  "timings": {"…": "…"}, "seconds": 105.11
}
```

## 7. POST /api/ask/stream

The same answer as `/api/ask`, streamed as it is produced.

**Request body**: identical to [`/api/ask`](#6-post-apiask).

**Response**: `200 OK`, with these headers:
```
Content-Type: text/event-stream; charset=utf-8
Cache-Control: no-cache
X-Accel-Buffering: no
```
Validation and unknown-product errors are returned **before** the stream starts, as normal JSON errors (404 / 422).

**Wire format**: standard SSE. Each event is two lines and a blank line; `data` is always one line of JSON (UTF-8, not ASCII-escaped).
```
event: <name>
data: <json>

```
It is a POST, so a browser's `EventSource` can't be used: read the body with `fetch` and split on blank lines (see `sseEvents()` in [`web/app.js`](../web/app.js)).

### 7.1 Events

| Event | `data` | Sent |
|---|---|---|
| `status` | `{"stage": "queued" \| "planning" \| "generating"}` | at each stage change |
| `retrieval` | `Retrieval` | once, as soon as the passages are known, **before** generation |
| `token` | `{"text": "<piece>"}` | many times during generation. Concatenate in order. A piece can be `""` (the last one often is) |
| `done` | `Answer` | once, at the end. `answer` is the full text: **use it** rather than the concatenated tokens |
| `error` | `{"message": "<text for the user>"}` | instead of `done`, if something failed |

After `done` or `error`, the server closes the stream.

### 7.2 Sequences

| Scenario | Events |
|---|---|
| Answered | `status:planning` → `retrieval` → `status:generating` → `token` × N → `done` |
| Refused by the gate | `status:planning` → `retrieval` (`sufficient: false`) → `done` (`refused_by_gate: true`) |
| Waiting for another answer | `status:queued` → then one of the sequences above |
| Refused by the model | like "Answered", with `done.refused: true` and `refused_by_gate: false` |
| Failure (Ollama or PostgreSQL down) | possibly some of the above → `error` |
| Client disconnects | no more events; the server stops the work (see [Cancellation](#cancellation)) |

### 7.3 Real trace: answered question
```http
POST /api/ask/stream
{"question": "How do I upgrade Centric to 2.22?", "product": "Centric", "k": 3}
```
```
event: status
data: {"stage": "planning"}

event: retrieval
data: {"question": "How do I upgrade Centric to 2.22?", "standalone": "How do I upgrade Centric to 2.22?", "queries": ["How do I upgrade Centric to 2.22?", "Centric upgrade process", "upgrade Centric to version 2.22", "Centric version 2.22 features"], "gate_score": 0.8126, "min_score": 0.71, "sufficient": true, "hits": [{"n": 1, "score": 0.8126, "via": "vector+keyword", "source_type": "release_notes", "label": "Centric Release Notes, page 14 (Centric 2.22 (February 2026) > Upgrade Notes > In-Place Upgrade)", "…": "…"}, {"n": 2, "score": 0.8426, "…": "…"}, {"n": 3, "score": 0.725, "label": "Centric Release Notes, page 22 (Centric 2.21 (October 2025) > Upgrade Notes > Configuration Files)", "…": "…"}]}

event: status
data: {"stage": "generating"}

event: token
data: {"text": "To"}

event: token
data: {"text": " upgrade"}

…

event: token
data: {"text": "]."}

event: token
data: {"text": ""}

event: done
data: {"answer": "To upgrade Centric to 2.22, you can perform an in-place upgrade. According to the Centric Release Notes for version 2.22 [1], you no longer need to uninstall the previous version before running the installer. Simply run the new installer and follow the upgrade prompts.\n\nNote that this upgrade is supported for previous versions, but the specific version that can be upgraded is not mentioned in the provided context. If you're upgrading from version 2.21, you should be aware that the local installer now handles .NET configuration validation, and you should apply all configuration changes through the installer rather than through manual web.config edits [3].", "refused_by_gate": false, "refused": false, "cited": [1, 3], "timings": {"plan": 28.86, "retrieve": 1.47, "generate": 46.61}, "seconds": 76.95}
```
Note that hit 2 scores higher than hit 1: hits are in merge order, not score order.

### 7.4 Real trace: queued, then refused by the gate
Sent while the previous answer was being generated:
```
event: status
data: {"stage": "queued"}

event: status
data: {"stage": "planning"}

event: retrieval
data: {"question": "What is the capital of France?", "standalone": "What is the capital of France?", "queries": ["What is the capital of France?", "capital of France", "Datamine Fusion", "help and training"], "gate_score": 0.5092, "min_score": 0.71, "sufficient": false, "hits": ["…"]}

event: done
data: {"answer": "The available documentation does not contain enough information to answer this.", "refused_by_gate": true, "refused": true, "cited": [], "timings": {"plan": 13.01, "retrieve": 0.49, "generate": 0.0}, "seconds": 13.49}
```
`timings` start after the wait: the time spent queued isn't included.

### 7.5 `error` event
```
event: error
data: {"message": "Answer not generated: the assistant failed. Check that Ollama and PostgreSQL are running, then ask again."}
```
The message is written for the end user. Technical details go to the server log (`data/logs/serve.log`), never to the client.

---

## 8. GET /api/source-file

Serves a **local** PDF that a product config lists as a source (the brochures). `Hit.url` points here for those sources.

| Query parameter | Type | Required | Rules |
|---|---|---|---|
| `path` | string | yes | max 500 characters; must be exactly a `path` from a product config, for example `data/CCLAS-Brochure_EN_250227.pdf`. A `#…` suffix is ignored |

| Status | Body |
|---|---|
| **200 OK** | the file, `Content-Type: application/pdf` |
| **404 Not Found** | `{"detail": "not a known source file"}`: any path not in a config (including `../.env`) |
| **422** | `path` missing |

The page anchor in `Hit.url` (`#page=4`) is a fragment: the browser keeps it and the PDF viewer opens at that page.

---

## 9. Errors

Errors use FastAPI's format: a JSON object with `detail`.

| Status | When | `detail` |
|---|---|---|
| 404 | unknown `product` | string: `"unknown product 'Studio RM'; known: ['CCLAS', 'Centric', 'Fusion'] or 'all'"` |
| 404 | `/api/source-file` path not allowed | `"not a known source file"` |
| 422 | invalid body or query (missing field, empty question, `k` out of range, too long) | **list** of validation errors, see below |
| 503 | `/api/health` can't reach the database | `"database unavailable"` |
| 404 | `conversation_id` or `/api/conversations/{id}` unknown, deleted, or another user's | `"Conversation not found: it does not exist or has been deleted."` |
| 422 | `/api/ask(/stream)` with both `conversation_id` and a non-empty `history` | `"Question not sent: a saved conversation provides its own history. Send either conversation_id or history, not both."` |
| 503 | the conversation tables can't be reached | `"Conversation history unavailable: the database did not respond. Check that PostgreSQL is running, then try again."` |
| 500 | unexpected failure in a non-streaming route (for example Ollama down during `/api/ask`) | plain text `Internal Server Error` |

422 example, with an empty question and `k = 50`:
```json
{"detail": [
  {"type": "string_too_short", "loc": ["body", "question"], "msg": "String should have at least 1 character",
   "input": "", "ctx": {"min_length": 1}},
  {"type": "less_than_equal", "loc": ["body", "k"], "msg": "Input should be less than or equal to 20",
   "input": 50, "ctx": {"le": 20}}
]}
```
422 example, with `question` missing:
```json
{"detail": [{"type": "missing", "loc": ["body", "question"], "msg": "Field required", "input": {"product": "CCLAS"}}]}
```

`detail` is a **string** for 404 and 503, and a **list** for 422: handle both.

---

## 10. Concurrency, cancellation and timing

### Concurrency
- **LLM work runs one job at a time** on the single local GPU. This covers `/api/ask`, `/api/ask/stream` and `/api/search` with `use_planner: true`.
- **A second request waits:**
  - `/api/ask/stream` sends `status: queued` at once, then continues when it's its turn;
  - `/api/ask` simply takes longer.
- **`/api/search` without the planner, `/api/health` and `/api/products` never wait.**
- **Busy state:** `GET /api/health` → `llm_busy` says whether a job is running.

### Cancellation
Closing the connection of `/api/ask/stream` (Stop button, closed tab, `AbortController.abort()`) cancels the job:
- **during generation:** the GPU is free within about 1 s;
- **during planning:** the job stops when planning ends, before generation starts.

`/api/ask` can't be cancelled this way: the job runs to the end even if the client leaves.

### Timing (development laptop, 4 GB GPU)
| Step | Typical |
|---|---|
| Retrieval | 0.1–1.5 s |
| Planner | 10–30 s |
| Generation | 45–70 s (about 3 tokens/s) |
| Total, answered | 75–100 s |
| Total, refused by the gate | about 13 s |

The first question after 5 minutes idle takes about 11 s more, while the model loads.

---

## 11. Client rules

1. **Escape `answer` and token text** before inserting them into HTML. They come from a language model fed with web content.
2. **Match citations by `n`:** `[n]` in the answer refers to `hits[i]` where `hits[i].n == n`.
   When `products` has more than one entry, show each source's `product`.
3. **Show only the cited sources** (`cited`), or say "no source cited" when `cited` is empty and `refused` is `false`. Such an answer should be checked against the passages.
4. **Resolve relative `url`s** (`/api/source-file?...`) against the API base URL.
5. **Use `done.answer` as the final text** rather than your concatenation of tokens.
6. **Treat `refused: true` as "not covered"** and offer to rephrase, not as an error.
7. **For follow-up questions**, either pass a `conversation_id` (the server reads the last 4 finished turns of that conversation), or send `history` yourself (last 4 turns, oldest first), so the planner can resolve "it" and "that". Not both.
8. **Timeouts:**
   - `/api/ask`: at least 3 minutes, more if other users may be queued ahead.
   - Stream: no total timeout. Silences are normal: up to about 30 s while `planning`, and up to about 2 minutes after `queued` (the running answer must finish first). Treat silence as a failure only well beyond that, for example 3 minutes.
9. **Handle both `detail` shapes** in errors: string (404, 503) and list (422).

---

## 12. Saved conversations

Conversations, their questions and their answers are stored in PostgreSQL (tables in [architecture.md](architecture.md#data-model-postgresql)) and belong to one **user**.

### 12.1 Who the user is
There is no login yet: the assistant will later run inside another Datamine platform, which will provide the user.
- **Today, a user is a browser.** On its first `/api/...` call without a valid `dla_uid` cookie, the server returns `Set-Cookie: dla_uid=<random 256-bit token>; Path=/; Max-Age=34560000; HttpOnly; SameSite=Lax` (plus `Secure` over HTTPS).
- The database keeps only the token's SHA-256 hash (`users.identity = "browser:<hash>"`).
- **Consequences:** clearing the cookies or using another browser starts an empty history; anyone holding the cookie can read that browser's conversations.
- **API clients** keep the cookie between calls (`curl -c jar -b jar`, a `requests.Session`, `fetch` with the default `credentials: "same-origin"`).
- **Moving to the platform:** replace `identity_of()` in `src/rag/identity.py`. See the module's docstring.

Every conversation route filters on the user: another user's conversation is answered **404**, exactly like one that doesn't exist.

### 12.2 Types
`Conversation`:
| Field | Type | Meaning |
|---|---|---|
| `id` | UUID string | |
| `title` | string | made from the first question until the user renames it |
| `title_source` | `"auto"` \| `"user"` | `"user"` once renamed: the title is never replaced automatically again |
| `product` | string | product selected for the latest question (`"all"` possible) |
| `created_at`, `updated_at` | ISO 8601 with offset | `updated_at` changes when a question or answer is saved, not on rename |
| `message_count` | int | questions + answers (list and create only) |

`Message` (in `GET /api/conversations/{id}`):
| Field | Type | Meaning |
|---|---|---|
| `id`, `seq` | int | `seq` orders the messages: 1, 2, 3…, a question always followed by its answer |
| `role` | `"user"` \| `"assistant"` | |
| `content` | string | question text, or answer text (partial when stopped) |
| `status` | string | answers: `"pending"` (being written), `"complete"`, `"stopped"` (client closed the stream), `"error"`, `"interrupted"` (server stopped while writing). Questions: `"complete"` |
| `metadata` | object | `product` (selected product); answers also `retrieval` (the [`Retrieval`](#23-retrieval-what-retrieval-found) object), and `done` (the [`Answer`](#24-answer-the-outcome-of-generation) fields without `answer`) when complete, or `error` (message) on failure |
| `created_at`, `updated_at` | ISO 8601 | |

### 12.3 Routes
| Route | Body | Success | Errors |
|---|---|---|---|
| `GET /api/conversations?limit=200` | | 200, `Conversation[]`, most recently updated first (`limit` 1–500) | 503 |
| `POST /api/conversations` | `{"product": "CCLAS", "title": "optional"}` | 201, `Conversation` (title `"New conversation"` until the first question) | 404 unknown product, 422 title empty or over 120 characters, 503 |
| `GET /api/conversations/{id}` | | 200, `Conversation` + `messages: Message[]` | 404, 422 bad UUID, 503 |
| `PATCH /api/conversations/{id}` | `{"title": "CHD basics"}` (whitespace collapsed, 1–120 characters) | 200, `Conversation` | 404, 422, 503 |
| `DELETE /api/conversations/{id}` | | 204, messages deleted with it | 404, 503 |

### 12.4 Asking in a conversation
`POST /api/ask` and `/api/ask/stream` accept `"conversation_id": "<uuid>"`, with `history` left empty:
1. **Before anything is streamed**, the question and an answer placeholder (`pending`) are saved in one transaction. The conversation row is locked meanwhile, so concurrent questions get consecutive `seq` numbers and each answer stays right after its question. The first question also sets the automatic title (whitespace collapsed, cut at a word boundary under 60 characters, `…`).
2. **The follow-up context** is the conversation's last 4 `complete` answers and their questions (2,000 characters of each answer). Stopped and failed answers are left out.
3. **At the end** the placeholder becomes `complete`, `stopped` (stream closed by the client: the partial text is kept) or `error`. The `done` event, and the `/api/ask` response, gain three fields:

```jsonc
{"answer": "…", "cited": [1, 2], …,
 "conversation_id": "60eb78da-14d2-4751-89db-ba139bed629a",
 "message_id": 42,                 // the saved answer
 "saved": true}                    // false: answered, but the answer couldn't be saved
```
Without `conversation_id`, nothing is saved and the responses are unchanged.

Errors before the stream starts are HTTP errors: 404 (not this user's conversation), 422 (with `history`), 503 (database).

---

## 13. Administration

The routes of the admin panel (`src/rag/admin.py`), all under `/api/admin`. Errors follow [§9](#9-errors): `detail` is a sentence made to be shown to the administrator.

### 13.1 Signing in
| Route | Body | Success | Errors |
|---|---|---|---|
| `GET /session` | | 200, `{"configured": true, "signed_in": false}` | |
| `POST /login` | `{"password": "…"}` | 204, sets the `HttpOnly; SameSite=Strict` session cookie (path `/api/admin`, 8 hours) | 401 wrong password, 429 five wrong passwords within a minute, 503 no `ADMIN_PASSWORD` on the server |
| `POST /logout` | | 204 | |

Every other route answers **401** without a valid session and **503** when no password is configured. Sessions are kept in memory: restarting the server ends them.

### 13.2 Types
`Source`, in `GET /products`:
| Field | Type | Meaning |
|---|---|---|
| `id` | string | 12 hexadecimal characters, made from the type and the location |
| `type` | string | `pdf`, `flare`, `web_page` or `youtube_playlist` |
| `title`, `location`, `url` | string | `location` is the path or address in the config; `url` opens it |
| `is_file` | bool | a local PDF: its file can be replaced |
| `source_type` | string \| null | document kind shown in citations; null for `flare` and `youtube_playlist` |
| `skip_pages`, `columns`, `selector` | string, bool, string | settings of a PDF (first two) or of a web page |
| `documents`, `passages`, `updated_at` | int, int, ISO 8601 \| null | what is indexed |
| `job` | `Job` \| null | the latest indexing |

`Job`: `id`, `status` (`queued`, `running`, `done`, `warning`, `failed`, `cancelled`, `interrupted`), `message` (one sentence), `problems` (what was left out), `progress` (`{"done": 3, "total": 61}` while running, when known), `stopping`, `finished_at`.

### 13.3 Routes
| Route | Request | Success |
|---|---|---|
| `GET /products` | | 200, `[{"name", "aliases", "sources": Source[]}]` |
| `POST /products` | `{"name": "Studio RM", "aliases": []}` | 201 |
| `PATCH /products/{product}` | `{"aliases": ["RM"]}` | 204 |
| `DELETE /products/{product}` | | 200, `{"removed": 12}` documents |
| `POST /products/{product}/sources` | `{"type", "title", "url"}`, and for a web page `source_type`, `selector` | 201, `{"id", "job"}`: indexing is queued |
| `POST /products/{product}/files?title=…&filename=…` | body: the PDF itself; optional `source_type`, `skip_pages` (`1, 3-5`), `columns` in the query | 201, `{"id", "job"}` |
| `PUT /products/{product}/sources/{id}/file` | body: the new PDF; optional `title` and settings in the query | 200, `{"id", "job"}` |
| `PATCH /products/{product}/sources/{id}` | `title` and settings, all optional | 200, `{"id", "job"}`; `job` is null when nothing has to be indexed again |
| `DELETE /products/{product}/sources/{id}` | | 200, `{"removed": 12}` documents |
| `POST /products/{product}/sources/{id}/ingest` | | 202, `{"job"}`: read again, downloading web sources again |
| `POST /jobs/{id}/cancel` | | 202; 409 if it has finished |
| `GET /products/{product}/sources/{id}/documents?q=…&page=1` | | 200, `{"total", "page", "page_size", "documents": [{"key", "title", "section", "page", "passages", "updated_at", "url"}]}` |
| `GET /passages?key=…` | a document's `key` | 200, the text of each passage |

Common errors: **404** unknown product or source; **409** it already exists, is being indexed, or its file is in use; **413** file over 100 MB; **422** unusable file, address or setting.
