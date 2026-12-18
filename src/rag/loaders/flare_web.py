"""Loader for MadCap Flare "WebHelp2" sites (docs.dataminesoftware.com).

Strategy: rather than following links, read the site's own machine-readable
table of contents (Data/HelpSystem.xml -> Data/Tocs/*.js). That gives every
topic URL, its title and its place in the hierarchy.
"""
import hashlib
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup

from ..models import Document, TocEntry
from .report import Report

USER_AGENT = "cclas-rag-prototype/0.1 (educational; polite crawler)"
DELAY_SECONDS = 0.5
SOFT_404_MARKER = "404 - Page Not Found"   # the site answers 200 for unknown URLs

# ---------------------------------------------------------------- TOC parsing

_JS_TOKEN = re.compile(r"'((?:[^'\\]|\\.)*)'|([{,]\s*)([A-Za-z_]\w*)\s*:")


def _js_to_json(js: str) -> object:
    """Convert the JS object literal inside define({...}) into Python data."""
    body = js[js.index("define(") + len("define("): js.rindex(")")]

    def repl(m: re.Match) -> str:
        if m.group(1) is not None:                        # single-quoted string
            # keep JS escapes (', \\, \n) for json to decode; only \' and " differ
            raw = re.sub(r'(?<!\\)"', r'\\"', m.group(1).replace("\\'", "'"))
            try:
                return json.dumps(json.loads(f'"{raw}"'))
            except json.JSONDecodeError:
                return json.dumps(m.group(1).replace("\\'", "'"))
        return f'{m.group(2)}"{m.group(3)}":'             # bare key

    return json.loads(_JS_TOKEN.sub(repl, body))


def parse_toc(main_js: str, fetch_chunk) -> list[TocEntry]:
    """Build TocEntry list. `fetch_chunk(n)` returns the text of chunk file n."""
    main = _js_to_json(main_js)
    n_chunks = main["numchunks"]

    # chunk files map path -> {i: [indexes], t: [title]}; the tree refers to
    # topics by (chunk, index), so build the reverse lookup.
    by_ref: dict[tuple[int, int], tuple[str, str]] = {}
    for c in range(n_chunks):
        for path, info in _js_to_json(fetch_chunk(c)).items():
            for idx in info["i"]:
                by_ref[(c, idx)] = (path, info["t"][0])

    entries: list[TocEntry] = []

    def walk(nodes: list, trail: list[str]) -> None:
        for node in nodes:
            path, title = by_ref.get((node["c"], node["i"]), (None, None))
            if path:
                entries.append(TocEntry(path, title, list(trail)))
            walk(node.get("n", []), trail + [title or ""])

    walk(main["tree"]["n"], [])
    return entries


# ------------------------------------------------------------------ fetching

class Fetcher:
    """Polite HTTP client: throttled, one request per URL, cached on disk.
    refresh: download again even if cached; the cached copy is only replaced on success."""

    def __init__(self, cache_dir: Path, refresh: bool = False):
        self.cache_dir = cache_dir
        self.refresh = refresh
        self.client = httpx.Client(headers={"User-Agent": USER_AGENT},
                                   timeout=30, follow_redirects=True)
        self._last = 0.0
        self.network_requests = 0

    def _cache_file(self, url: str) -> Path:
        # hashed name keeps paths short (Windows 260-char limit) but still unique
        readable = re.sub(r"[^\w.\-]+", "_", url.rsplit("/", 1)[-1])[:60]
        return self.cache_dir / f"{hashlib.sha1(url.encode()).hexdigest()[:12]}_{readable}"

    def get(self, url: str, retries: int = 3) -> str:
        f = self._cache_file(url)
        if f.exists() and not self.refresh:
            return f.read_text(encoding="utf-8")
        for attempt in range(retries):
            wait = DELAY_SECONDS - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.network_requests += 1
            try:
                r = self.client.get(url)
                r.raise_for_status()
                break
            except httpx.HTTPError:
                if attempt == retries - 1:
                    raise
                time.sleep(2 ** (attempt + 1))
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        f.write_text(r.text, encoding="utf-8")
        return r.text


# ----------------------------------------------------------- HTML extraction

_BLOCKS = ["p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "tr", "dt", "dd"]


def extract_text(html: str) -> tuple[str, str | None]:
    """Return (clean text, h1 title) of a topic page, or ("", None) if missing."""
    soup = BeautifulSoup(html, "lxml")
    main = soup.find(id="mc-main-content")
    if main is None:
        return "", None
    for tag in main.find_all(["script", "style", "nav", "img", "svg"]):
        tag.decompose()
    for tag in main.select(".MCBreadcrumbsBox_0, .mc-breadcrumbs"):
        tag.decompose()

    h1 = main.find("h1")
    lines: list[str] = []
    for el in main.find_all(_BLOCKS):
        if el.name == "tr":
            text = " | ".join(c.get_text(" ", strip=True) for c in el.find_all(["th", "td"]))
        elif el.find_parent("tr") is not None:
            continue                    # paragraph or list inside a table cell: its row has it
        elif el.find(_BLOCKS):
            continue                    # container; its children are emitted instead
        else:
            text = el.get_text(" ", strip=True)
        text = re.sub(r"\s+", " ", text).strip()
        if not text:
            continue
        if el.name.startswith("h") and len(el.name) == 2:
            text = "#" * int(el.name[1]) + " " + text
        elif el.name == "li":
            text = "- " + text
        lines.append(text)
    return "\n".join(lines), (h1.get_text(" ", strip=True) if h1 else None)


# -------------------------------------------------------------------- loader

def discover_toc(base_url: str) -> str:
    """Path of the site's table of contents, as declared in its Data/HelpSystem.xml."""
    r = httpx.get(urljoin(base_url, "Data/HelpSystem.xml"), headers={"User-Agent": USER_AGENT},
                  timeout=20, follow_redirects=True)
    r.raise_for_status()
    m = re.search(r'<WebHelpSystem\b[^>]*?\sToc="([^"]+)"', r.text)
    if not m:
        raise ValueError("no table of contents declared in Data/HelpSystem.xml")
    return m.group(1)


def load_flare(product: str, cfg: dict, cache_root: Path, limit: int | None = None,
               refresh: bool = False, report: Report | None = None):
    """Yield one Document per topic in the site's TOC."""
    report = report or Report()
    base = cfg["base_url"]
    fetcher = Fetcher(cache_root / "flare" / hashlib.sha1(base.encode()).hexdigest()[:8], refresh)
    toc_url = urljoin(base, cfg["toc"])
    prefix = toc_url.rsplit(".js", 1)[0]
    entries = parse_toc(fetcher.get(toc_url),
                        lambda n: fetcher.get(f"{prefix}_Chunk{n}.js"))
    # the same topic can appear under several TOC nodes; keep first occurrence
    seen, unique = set(), []
    for e in entries:
        if e.path.strip("/") == "___":        # Flare placeholder: a TOC heading with no page
            continue
        if e.path not in seen:
            seen.add(e.path)
            unique.append(e)
    if limit:
        unique = unique[:limit]

    for n, e in enumerate(unique, 1):
        report.progress(n, len(unique))
        url = urljoin(base, e.path.lstrip("/"))
        try:
            html = fetcher.get(url)
        except httpx.HTTPError as exc:
            report.problem(f"Page not downloaded: {url} ({type(exc).__name__})")
            continue
        if SOFT_404_MARKER in html[:5000] and "mc-main-content" not in html:
            report.log(f"[{n}/{len(unique)}] soft-404 {url}")
            continue
        text, h1 = extract_text(html)
        if not text:
            report.log(f"[{n}/{len(unique)}] empty {url}")
            continue
        if n % 50 == 0 or n == len(unique):
            report.log(f"[{n}/{len(unique)}] {fetcher.network_requests} requests")
        yield Document(
            product=product, source_type="docs", source=url,
            doc_title=h1 or e.title, section_title=" > ".join(e.breadcrumb),
            text=text, extra={"site": cfg["title"], "toc_path": e.path},
        )
