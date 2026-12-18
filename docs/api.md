# HTTP API and web interface

`src/rag/api.py` (FastAPI) exposes the same pipeline as the CLI and serves the web UI from `web/`.

> The exact contract (every field, status code, SSE sequence and real example outputs) is in [api-contract.md](api-contract.md).

```powershell
.\.venv\Scripts\python.exe -I scripts\serve.py              # http://127.0.0.1:8888
.\.venv\Scripts\python.exe -I scripts\serve.py --port 8080
.\.venv\Scripts\python.exe -I scripts\serve.py --host 0.0.0.0   # reachable from the network: NO login, trusted networks only
```
- Web UI: <http://127.0.0.1:8888/>
- Admin panel: <http://127.0.0.1:8888/admin>
- Interactive API docs (Swagger): <http://127.0.0.1:8888/docs>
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
| GET, POST | `/api/conversations` | list (most recent first) or create the requester's saved conversations | no |
| GET, PATCH, DELETE | `/api/conversations/{id}` | one conversation with its messages; rename; delete with its messages | no |
| various | `/api/admin/…` | the admin panel: products, sources, files, indexing. Password needed ([api-contract.md §13](api-contract.md#13-administration)) | no |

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

// or, to save the exchange in a conversation and take the history from it:
{"question": "And how do I connect it to CCLAS EL first?", "product": "CCLAS",
 "conversation_id": "60eb78da-14d2-4751-89db-ba139bed629a"}
```
Saved conversations, the browser identity cookie and the `saved` field are described in [api-contract.md §12](api-contract.md#12-saved-conversations).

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
curl -N -X POST http://127.0.0.1:8888/api/ask/stream -H "Content-Type: application/json" \
     -d '{"question": "What is CCLAS EL?"}'
```
If the client disconnects, generation stops at the next token and frees the GPU.

## Behaviour and limits
- **One LLM job at a time** (`LLM_LOCK`): on a single local GPU, parallel generations only slow each other down. `/api/search` without the planner never waits.
- **Validation:** questions are limited to 2,000 characters, history to 20 turns, and `k` to 1–20. An unknown product returns 404, an invalid body returns 422.
- **File serving:** only paths listed as `path` in a product config are served, so path traversal is refused.
- **No authentication and no rate limiting**, except on `/api/admin` (password, 5 wrong attempts per minute). The default bind is `127.0.0.1`. Add both before exposing the server beyond a trusted network.
- **Saved conversations belong to a browser**, identified by an HttpOnly cookie (`src/rag/identity.py`), until the platform that will host the assistant provides real users. Each user reaches only their own conversations.
- **Database:** one shared psycopg connection for retrieval, and a separate one for conversations (`src/rag/conversations.py`), both reopened automatically if they were closed. The conversation tables are created when the server starts.

## Web interface (`web/`)
Plain HTML, CSS and JavaScript, no JavaScript library.

**Look and feel: the Datamine graphic charter** (`charte-graphique/charte-graphique/CHARTE GRAPHIQUE.md`):
- **Assets come from the charter folder, not copies.** `api.py` serves `charte-graphique/charte-graphique/assets/` at `/assets`. The UI uses the logo (`/assets/images/datamine-logo.png`, dark navigation bar only) and the Bootstrap Icons SVGs (`/assets/icons/*.svg`). If the folder is missing, the server logs a warning and the UI has no logo or icons.
- **Icons** are drawn with a CSS mask (`.icon.i-<name>` in `style.css`), so they take the text colour like the charter's icon font does. Only icons from the charter's dictionary are used, each with its charter meaning:
  - `info-circle`: page title;
  - `plus-lg`: New conversation;
  - `pencil-square`, `trash3`: rename and delete a conversation (`check-lg`, `x-lg`: save, cancel or close);
  - `journal-plus`: empty history;
  - `exclamation-circle`: conversation not found or not loaded;
  - `x-circle`: Stop;
  - `eye`: Retrieval details;
  - `chevron-right`: starter questions;
  - `chevron-down`: panel;
  - status and message icons.
- **Tokens** are the charter's `:root` block (§16.2): four base colours, the status scale, 6 px / 4 px radii and Inter 400/600. Inter is loaded from Google Fonts as in the charter, with `sans-serif` as the fallback when offline.
- **Components follow §8:**
  - dark navigation bar with the logo;
  - page header with a title icon;
  - cards with a grey toolbar;
  - primary, secondary and "New" buttons;
  - toggle pill for Retrieval details;
  - status badges: QUEUED = waiting, IN PROGRESS = in progress, and the server health in the nav;
  - message boxes (§8.9) for refusals, warnings and errors, with texts in the charter's "what: why. what to do." format;
  - a collapsible panel for the retrieval details.
- **Taken from the charter's review (§17):**
  - visible ink focus outline (D3);
  - visible title-icon square (D6);
  - skip link;
  - no transitions under `prefers-reduced-motion`;
  - no dark mode (D19: not recommended while the palette is imposed).
- **Not applied, as it is the charter owner's decision:** D2, darker `#4D6F85` for secondary text and the primary button. Secondary text in `--muted` (`#608BA6`) is at 3.66:1, below WCAG AA for small text.
- **Checked** with headless Edge at 1440, 768 and 390 px, including a real question through the UI.
- **Chat:** the answer streams in, with a status line ("Understanding your question…", "Writing the answer…") and an elapsed-time counter. Answers take about 90 s on the development laptop.
- **Citations:** each `[n]` is a button that highlights the source below the answer.
- **Sources:** only the passages the answer cites, each with a Docs/Video/Brochure badge and a link (docs page, video at the timestamp, or brochure page).
- **Refusals** get a warning message box with a hint to rephrase. An answer with no citation gets an info box to check it against the details.
- **Details toggle:** shows the standalone question, the search queries, the best-match score against the threshold, and every retrieved passage with its score, `via` and full text.
- **Download .md:** under each finished answer, a button saves the question, the answer, any notes and the cited sources (with absolute links) as a Markdown file. It is built in the browser, with no API call. Links to local PDFs point to this server, so they work only while it runs.
- **Other controls:** New conversation, Stop (aborts the request and stops generation), starter questions for new hires, product selector, and the server health in the navigation bar (Ready / Busy / Offline).
- **Conversation history (sidebar):**
  - every question and answer is saved automatically. A new conversation is created on the server at its first question, never by "New conversation" alone, so empty conversations don't pile up;
  - the list shows each title and its last update ("Today, 14:05", "Yesterday, …", "17 Dec"), most recent first. It refreshes after each question and answer, and when the tab becomes visible again (changes made in other tabs);
  - the title comes from the first question. **Rename** (pencil) edits it in place: Enter saves, Escape cancels. **Delete** (bin) asks in a charter confirmation popup (§8.10) where Cancel is the default and Enter cancels;
  - opening a conversation restores each answer as it was: sources, notes, retrieval details, token counts and the .md download (dated on the day of the answer). Stopped or failed answers show their partial text and a note;
  - the open conversation is in the URL (`#/c/<id>`), so a refresh, a bookmark, Back and Forward reopen it. The browser tab shows its title;
  - follow-ups use the conversation's saved messages (the server reads the last 4 finished turns), so a reopened conversation continues with its context;
  - states: "Loading…", "No conversations yet" (charter empty state §8.14), "Conversation not found" (deleted, or another browser's) and "not loaded" errors with Try again;
  - under 900 px the history becomes a drawer, opened with the **History** button in the header (Escape or the backdrop closes it).
  - Opening another conversation while an answer is being written stops that answer, as "New conversation" always did; its partial text is saved as stopped.
- **Admin panel (`/admin`: `admin.html`, `admin.css`, `admin.js`):** one card per product with a table of its sources (§8.6), forms and confirmations in popups (§8.8, §8.10), and the indexing status refreshed every 2 seconds while something runs. Under 1,100 px each source becomes a block. What it does: [sources-and-ingestion.md](sources-and-ingestion.md#the-admin-panel).
- Responsive layout (charter breakpoints 768 and 576 px). Text from the model is HTML-escaped before the small markdown renderer formats it.
