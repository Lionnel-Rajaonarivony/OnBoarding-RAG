# Sources and ingestion

## The admin panel
`/admin` manages the products and everything the assistant reads, without editing files or running scripts. Turn it on with `ADMIN_PASSWORD` (see [operations.md](operations.md#turning-on-the-admin-panel)).

| Action | What it does |
|---|---|
| **New product** | creates `products/<name>.toml`. The name can't be changed later, as it is part of every indexed document's key; the other names can |
| **Add source** | adds a PDF file, a documentation site (MadCap Flare), a web page or a YouTube playlist, then indexes it |
| **Update** / **Update all** | reads the source again, downloading it again if it is on the web, and indexes only what changed |
| **View** (eye) | lists the indexed documents and their passages, as the assistant reads them, with a search |
| **Edit** (pencil) | changes the title and settings, or replaces a PDF. The replaced file keeps its address, so old citations still open |
| **Delete** (bin) | removes the source or product from the config and from the index. Uploaded files are deleted; PDFs that are part of the repository stay on disk |

How it works:
- **The TOML files stay the single source of truth** (`src/rag/sources.py`). The panel edits them with `tomlkit`, which keeps comments and options it doesn't show. Files can still be edited by hand, and the command line still works.
- **Uploads** go to `data/uploads/<product>/`, up to 100 MB. A file that isn't a PDF, has a password or has no text (a scan) is refused when it is added.
- **Indexing runs in the background**, one source at a time (`src/rag/jobs.py`). Progress is shown, it can be stopped, and what is already indexed is kept. Document embeddings run on the CPU here, so questions keep the GPU: about 4 passages per second on the development laptop.
- **Documentation sites** need only the address of the home page: the table of contents is found through `Data/HelpSystem.xml`.
- **Web pages** are reduced to their main content. If menus or footers remain, set "Part of the page to read" to a CSS selector.
- **Addresses** of the server itself (`localhost`, link-local) are refused.
- **YouTube** limits how many captions it serves. The source is then "Incomplete": update it again a few hours later.

## Product configuration
Each product is one TOML file in `products/`. The CCLAS file, abridged:
```toml
product = "CCLAS"

[[sources]]
type = "pdf"
path = "data/CCLAS-Brochure_EN_250227.pdf"
title = "CCLAS Brochure"
skip_pages = [16]                       # contact/boilerplate page

[[sources]]
type = "flare"
base_url = "https://docs.dataminesoftware.com/CCLAS-EL/Latest/"
toc = "Data/Tocs/CCLAS_EL_Online_Help.js"
title = "CCLAS EL Documentation"

[[sources]]
type = "youtube_playlist"
url = "https://www.youtube.com/playlist?list=PLD0bNzH8b-H1I4A-glMDO2Vtapf1aq8ij"
title = "Datamine CCLAS videos (YouTube)"
languages = ["en", "en-US", "en-GB"]

[glossary]                              # caption fixes: canonical = [misheard variants]
"CCLAS" = ["c class", "c-class", "cclass", "see class", "sea class", "c clas"]
"LIMS"  = ["limbs", "limb", "lims"]
```

## Loaders
All loaders yield `Document(product, source_type, source, doc_title, section_title, text, page, extra)`.

### PDF (`loaders/pdf.py`)
- One Document per page (PyMuPDF), so citations can say "page N".
- The repeating page header (`^[A-Z][A-Z &-]+:\s.+$`, for example `CCLAS: KEY FEATURES`) becomes the section title, and isolated page numbers are removed.
- `skip_pages` drops boilerplate pages.
- No OCR: the brochure has a real text layer.
- Options added for Centric. Without them, a PDF is read exactly as before, so the CCLAS brochure is unchanged:
  - `url`: download a remote PDF once into `data/cache/pdf/`. Citations then link to the official file at `#page=N`.
  - `source_type`: for example `release_notes` instead of `brochure`.
  - `layout = "blocks"`: read text blocks in position order, one line per paragraph. This fixes interleaved columns in designed brochures and wrapped bullets.
  - `use_toc = true`: use the PDF bookmarks. Each page is named after its chapter (for example `Centric 2.22 (February 2026)`), and lines matching a bookmark title become `##` headings, so each topic gets its own chunk ("2.22 > Upgrade Notes > In-Place Upgrade"). The running page header is dropped. The "l" bullets (a Wingdings glyph) become "- ".

### Single web pages (`loaders/web_page.py`)
Used for dataminesoftware.com pages:
- `url` and `selector`: the CSS selector of the content to keep, so menus, forms and footers are left out. A selector that matches nothing is an error, which catches a site redesign.
- Line breaks are inserted only around block elements, so inline links stay inside their sentence.
- `split = "faq"`: one Document per numbered question ("3. How does ...?"), with source `<url>#faq-N`.
- `drop_lines` removes button labels ("Learn More"). `stop_at` cuts the page at a line (for example "Want to know more?").
- Pages are cached like the docs crawler and fetched with the same polite user agent. robots.txt for dataminesoftware.com allows these pages.

### Official documentation (`loaders/flare_web.py`)
The docs are a MadCap Flare WebHelp site. Rather than following links:
1. Fetch the TOC (`Data/Tocs/CCLAS_EL_Online_Help.js`) and its chunk files. These are JavaScript object literals, converted to JSON by a small tokenizer (`_js_to_json`).
2. `parse_toc` walks the tree, producing every topic's path, title and breadcrumb (for example `Configuration > Pricing Configuration`).
3. Each topic page is fetched and `#mc-main-content` is extracted. Headings become `#` markdown, list items `- `, and table rows `cell | cell`.

Crawler etiquette and robustness:
- descriptive User-Agent (`cclas-rag-prototype/0.1 (educational; polite crawler)`), a 0.5 s delay between requests, and retries with back-off;
- an on-disk cache in `data/cache/flare/<hash>/`, so re-runs make **zero** requests (Update in the admin panel, or `--refresh`, downloads again);
- cache filenames are hashed and short, because of the Windows 260-character path limit;
- **soft-404 detection:** unknown URLs return HTTP 200 with a "404" page, so content is checked, not only the status code;
- duplicate TOC paths are fetched once.

### YouTube videos
`loaders/youtube.py`:
- **Playlist:** `yt-dlp` (flat extraction, no media download), cached in `playlist.json`.
- **Per video:** metadata from `yt-dlp` and captions from `youtube-transcript-api` (English; auto-generated captions are accepted). Each video is cached as `data/cache/youtube/<playlist>/<video_id>.json`.
- **Rate limiting:** a 1.5 s delay between requests. At the first `IpBlocked`/`RequestBlocked`, or "confirm you're not a bot" page, the loader stops making network calls for the rest of the run but still uses every cached video. Re-run later to fetch the rest.
- **Cleaning:** filler words (`[music]`, `uh`, `um`, …) are removed, then the product `[glossary]` is applied. Variants are matched case-insensitively as whole words, longest first, with flexible spaces or hyphens.
  - To find new caption errors, scan the cache for odd spellings of product terms and people's names, then add them to the glossary.
  - Re-ingesting re-embeds only the segments whose text changed.
- **Segments:** caption snippets are grouped into segments of about 1,200 characters (about 2 minutes), with one snippet of overlap.
  - Each segment is a Document with `source = https://www.youtube.com/watch?v=<id>&t=<start>s`, so a citation opens the video at the right moment.
  - Its `section_title` is `Video m:ss-m:ss, published YYYY`.

Helper: `scripts/fetch_videos.py [product] [--show N]` fetches and caches captions and prints cleaned segments, without touching the database.

## Chunking (`chunking.py`)
- Splits at markdown headings, then packs paragraphs into chunks of at most `CHUNK_MAX_CHARS` (1,500, about 350 tokens) with `CHUNK_OVERLAP_CHARS` (150) overlap. Over-long paragraphs are split at sentence boundaries.
- Chunks shorter than `CHUNK_MIN_CHARS` (80) are dropped; these are title-only landing pages.
- Every chunk is prefixed with `doc_title | breadcrumb[ | heading]`, so it carries its context into the embedding and into the model's context.

## Embeddings (`embeddings.py`)
- Model: `nomic-embed-text` (768 dimensions) via Ollama, in batches of 32.
- Task prefixes are required by this model: `search_document: ` for chunks and `search_query: ` for questions. Omitting them measurably hurts retrieval.
- Vectors are normalised to unit length, so cosine similarity equals the dot product.

## Incremental ingestion (`ingest.py`)
| Situation | What happens |
|---|---|
| Document unchanged (same `doc_hash`) | skipped; nothing is embedded |
| Document new or changed | chunked, embedded, and replaced in one transaction (old chunks deleted, new ones inserted) |
| Document gone from the source | deleted, if the source was read **completely** (not with `--limit`) |
| A page or video could not be read | reported as a problem; nothing is deleted from that source |
| Source deleted from the config | its documents are deleted at the next full run without problems |
| Anything changed | `lexeme_stats` refreshed for keyword search |
| `CHUNKER_VERSION` bumped | every hash changes, so everything is re-chunked and re-embedded |

A run can be interrupted at any time. Re-running continues, because finished documents are skipped.

Typical timings on the development laptop:
- first full ingest: about 1 hour (crawl plus about 3,700 embeddings);
- re-run with nothing changed: about 20 s;
- 201 changed video segments: about 2 minutes.

## Adding a product
The admin panel does this without files (above). By hand, or for options the panel doesn't show (`use_toc`, `split`, `drop_lines`, `[glossary]`):
1. Create `products/<name>.toml` with `product = "<Name>"` and its `[[sources]]`. Supported types: `pdf`, `flare`, `youtube_playlist`, `web_page`. Add a `[glossary]` if it has videos.
2. Ingest it: `python -I scripts/ingest.py <name>`.
3. Ask: `python -I scripts/ask.py --product <Name>`. Retrieval filters chunks by `product`, so products never mix.
4. Optional: add questions to the evaluation set and re-tune `MIN_SCORE` if the new corpus behaves differently.

Example: `products/centric.toml` (brochure, release notes PDF from a URL, two release-highlight pages, the Production FAQ).

**Things to check with a new product:**
- **Version numbers in titles.** Don't put a version in a document title that covers several versions. "Centric 2.22 Release Notes" made every chunk mention 2.22, and version questions ranked the wrong version first. Renamed "Centric Release Notes", each chunk names its own version.
- **Source types.** A new `source_type` needs:
  - a citation label in `prompt.source_label`;
  - a UI badge label in `TYPE_LABEL` (`web/app.js`);
  - if needed, a grounding rule in `prompt.SOURCE_RULES`. Those rules are added only when such passages are in the context.

If the product's docs are not a Flare site, write a loader (for example `loaders/sitemap_web.py`) that yields Documents, and register its `type` in `ingest.iter_documents`.
