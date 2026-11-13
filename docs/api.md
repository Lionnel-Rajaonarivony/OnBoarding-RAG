# HTTP API and web interface

`src/rag/api.py` (FastAPI) exposes the same pipeline as the CLI and serves the web UI from `web/`.

```powershell
.\.venv\Scripts\python.exe -I scripts\serve.py              # http://127.0.0.1:8000
.\.venv\Scripts\python.exe -I scripts\serve.py --port 8080
.\.venv\Scripts\python.exe -I scripts\serve.py --host 0.0.0.0   # reachable from the network: NO login, trusted networks only
```
- Web UI: <http://127.0.0.1:8000/>
- Interactive API docs (Swagger): <http://127.0.0.1:8000/docs>
- OpenAPI schema: `/openapi.json`

## Endpoints
| Method | Path | Purpose | LLM? |
|---|---|---|---|
| GET | `/api/health` | status, model names, indexed chunk counts, `llm_busy` | no |
| GET | `/api/products` | products with a config file, their sources and chunk counts | no |
| POST | `/api/search` | retrieval only: passages, scores, gate decision | only if `use_planner: true` |
| POST | `/api/ask` | full answer as one JSON response | yes |
| POST | `/api/ask/stream` | full answer streamed as Server-Sent Events | yes |
| GET | `/api/source-file?path=…` | local source files listed in a product config (the brochure PDF) | no |

### Request bodies
```jsonc
// POST /api/search
{"question": "How do I register samples by type?",   // 1..2000 chars
 "product": "CCLAS",                                  // must match products/*.toml
 "k": 6,                                              // 1..20 passages
 "use_planner": false,                                // true: rewrite + multi-query (slow, uses the LLM)
 "history": []}

// POST /api/ask  and  /api/ask/stream
{"question": "And how do I connect it to CCLAS EL first?",
 "product": "CCLAS",
 "k": 6,
 "history": [{"question": "How do I track samples with the CCLAS EL Mobile app?",
              "answer": "…previous answer…"}]}        // oldest first, at most 20; the planner uses the last 2
```

### Response: retrieval part (`/api/search`, `/api/ask`, `retrieval` event)
```jsonc
{"question": "...", "standalone": "...",              // after follow-up resolution
 "queries": ["...", "..."],
 "gate_score": 0.8473, "min_score": 0.71, "sufficient": true,
 "hits": [{"n": 1, "score": 0.8473, "via": "vector+keyword",
           "source_type": "video",                    // docs | brochure | video
           "label": "Video transcript: CCLAS EL Velox - CHD … (11:04-12:42, published 2020)",
           "title": "...", "section": "...", "page": null,
           "url": "https://www.youtube.com/watch?v=Fm9cPcjgUqE&t=664s",
           "chunk_id": "...", "text": "full passage text"}]}
```
Brochure hits link to `/api/source-file?path=data/…pdf#page=N`.

### Response: answer part (`/api/ask`, `done` event)
```jsonc
{"answer": "The CHD is a historical record … [1] …",
 "refused": false,           // gate refusal or the model's refusal sentence
 "refused_by_gate": false,   // true: the LLM was not called
 "cited": [1, 5],            // valid [n] numbers found in the answer
 "timings": {"plan": 12.1, "retrieve": 0.2, "generate": 71.4}, "seconds": 83.7}
```

### Streaming events (`/api/ask/stream`)
`Content-Type: text/event-stream`. Each event is `event: <name>` followed by `data: <json>` and a blank line.

| Event | Data | When |
|---|---|---|
| `status` | `{"stage": "queued"}` | another question is using the LLM (requests are processed one at a time) |
| `status` | `{"stage": "planning"}` | the query planner is running |
| `retrieval` | retrieval part (above) | passages chosen, before generation |
| `status` | `{"stage": "generating"}` | the gate passed; the answer is being written |
| `token` | `{"text": "..."}` | each piece of the answer |
| `done` | answer part (above) | finished (also sent for gate refusals) |
| `error` | `{"message": "..."}` | failure (details go to the server log only) |

Browsers' `EventSource` only supports GET, so the UI reads the POST response body with `fetch` and parses events itself (`sseEvents` in `web/app.js`). Command-line example:
```bash
curl -N -X POST http://127.0.0.1:8000/api/ask/stream -H "Content-Type: application/json" \
     -d '{"question": "What is CCLAS EL?"}'
```
If the client disconnects, generation stops at the next token and frees the GPU.

## Behaviour and limits
- **One LLM job at a time** (`LLM_LOCK`): on a single local GPU, parallel generations only slow each other down. `/api/search` without the planner never waits.
- **Validation:** questions are limited to 2,000 characters, history to 20 turns, and `k` to 1–20. An unknown product returns 404, an invalid body returns 422.
- **File serving:** only paths listed as `path` in a product config are served, so path traversal is refused.
- **No authentication and no rate limiting.** The default bind is `127.0.0.1`. Add both before exposing the server beyond a trusted network.
- **Database:** one shared psycopg connection, reopened automatically if it was closed.

## Web interface (`web/`)
Plain HTML, CSS and JavaScript with no external libraries or CDN, so it works offline.
- **Chat:** the answer streams in, with a status line ("Understanding your question…", "Writing the answer…") and an elapsed-time counter. Answers take about 90 s on the development laptop.
- **Citations:** each `[n]` is a button that highlights the source below the answer.
- **Sources:** only the passages the answer cites, each with a Docs/Video/Brochure badge and a link (docs page, video at the timestamp, or brochure page).
- **Refusals** get a distinct card with a hint to rephrase. An answer with no citation gets a warning to check it against the details.
- **Details toggle:** shows the standalone question, the search queries, the best-match score against the threshold, and every retrieved passage with its score, `via` and full text.
- **Other controls:** New conversation, Stop (aborts the request and stops generation), starter questions for new hires, product selector, and a server health dot.
- Follow-ups: the last 4 turns are sent as `history`.
- Responsive layout and dark mode (`prefers-color-scheme`). Text from the model is HTML-escaped before the small markdown renderer formats it.
