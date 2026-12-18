"""PDF loader: one Document per page.

Config keys (one [[sources]] entry):
  path         local file, relative to the project root            (path or url)
  url          remote PDF; downloaded once into data/cache/pdf/    (path or url)
  title        document title shown in citations
  source_type  "brochure" (default) or e.g. "release_notes"
  skip_pages   pages to leave out (cover, contents, contact page...)
  use_toc      true: name each page after the PDF bookmarks that cover it
               (e.g. "Centric 2.22 (February 2026) > Audit Management and History")
  layout       "blocks": read text blocks in position order, one line per block (better
               for multi-column brochures); default: the PDF's own line order
"""
import hashlib
import re
from pathlib import Path

import httpx
import pymupdf

from ..models import Document
from .flare_web import USER_AGENT

_HEADER = re.compile(r"^[A-Z][A-Z &\-]+:\s.+$")      # e.g. "CCLAS: KEY FEATURES"
_ISOLATED_NUMBER = re.compile(r"^\d{1,3}$")           # page number printed on page
_BULLET = re.compile(r"^[l•▪●]\s+")                    # Wingdings bullet extracted as "l"
_TRAILING_PAGE = re.compile(r"\s+\d{1,3}$")             # "CENTRIC: OVERVIEW 2" -> header + page no.


def _download(url: str, cache_root: Path, refresh: bool = False) -> Path:
    """Fetch a remote PDF once; later runs read the cached copy (no network) unless refresh."""
    name = re.sub(r"[^\w.\-]+", "_", url.rsplit("/", 1)[-1])[:60]
    f = cache_root / "pdf" / f"{hashlib.sha1(url.encode()).hexdigest()[:12]}_{name}"
    if refresh or not f.exists():
        r = httpx.get(url, headers={"User-Agent": USER_AGENT}, timeout=60, follow_redirects=True)
        r.raise_for_status()
        if not r.content.startswith(b"%PDF"):
            raise ValueError(f"{url} did not return a PDF")
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(r.content)
    return f


def _toc_pages(toc: list, n_pages: int) -> dict[int, tuple[str, str, dict[str, str]]]:
    """page -> (chapter, running topic, {title on this page: heading text}) from the bookmarks.

    Chapter = level-1 bookmark in force on the page (e.g. "Centric 2.22 (February 2026)").
    Topics are level 2+; a level-3 heading is written with its parent ("Upgrade Notes > History
    Cleanup"). The running topic is the one in force at the top of the page, so text continuing
    from the previous page keeps its topic.
    """
    by_page: dict[int, list] = {}
    for level, title, page in toc:
        by_page.setdefault(page, []).append((level, " ".join(title.split())))
    out = {}
    chapter, path = "", []                        # path: [level-2 title, level-3 title, ...]
    for p in range(1, n_pages + 1):
        running = " > ".join(path)
        headings: dict[str, str] = {}
        chapter_at_top = chapter
        for level, title in by_page.get(p, []):
            if level == 1:
                chapter, path = title, []
            else:
                path = path[:level - 2] + [title]
                headings[title.casefold()] = " > ".join(path)
        out[p] = (chapter_at_top or chapter, running, headings, chapter)
    return out


def _mark_headings(lines: list[str], headings: dict[str, str]) -> list[str]:
    """Turn lines that are bookmark titles into markdown headings (the chunker splits there).
    A title can wrap over two lines ("Dashboard and Reporting" / "Improvements")."""
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        two = f"{line} {lines[i + 1]}" if i + 1 < len(lines) else ""
        if line.casefold() in headings:
            out.append("## " + headings[line.casefold()]); i += 1
        elif two and two.casefold() in headings:
            out.append("## " + headings[two.casefold()]); i += 2
        else:
            out.append(line); i += 1
    return out


def load_pdf(product: str, cfg: dict, root: Path, cache_root: Path | None = None,
             refresh: bool = False):
    if "url" in cfg:
        path = _download(cfg["url"], cache_root or root / "data" / "cache", refresh)
        source = cfg["url"]
    else:
        path, source = root / cfg["path"], cfg["path"]
    skip = set(cfg.get("skip_pages", []))
    source_type = cfg.get("source_type", "brochure")
    with pymupdf.open(path) as doc:
        toc = _toc_pages(doc.get_toc(), doc.page_count) if cfg.get("use_toc") else {}
        for i, page in enumerate(doc, 1):
            if i in skip:
                continue
            if cfg.get("layout") == "blocks":
                lines = [" ".join(b[4].split()) for b in page.get_text("blocks", sort=True)
                         if b[6] == 0 and b[4].strip()]           # b[6] == 0: text block
            else:
                lines = [l.strip() for l in page.get_text().splitlines() if l.strip()]
            section = ""
            if toc:
                if lines and lines[0].endswith(f" {i}"):
                    lines = lines[1:]         # running header "Chapter title <page no.>"
                chapter_at_top, running, headings, chapter_at_end = toc[i]
                lines = _mark_headings(lines, headings)
                new_chapter = chapter_at_end != chapter_at_top
                if running and not new_chapter and lines and not lines[0].startswith("## "):
                    lines.insert(0, "## " + running)          # topic continued from last page
                section = chapter_at_end                      # a page is named after its latest chapter
            body = []
            for line in lines:
                if not section and _HEADER.match(line):
                    section = _TRAILING_PAGE.sub("", line)
                elif _ISOLATED_NUMBER.match(line):
                    continue
                else:
                    body.append(_BULLET.sub("- ", line))
            text = "\n".join(body)
            if not text:
                continue
            yield Document(
                product=product, source_type=source_type, source=source,
                doc_title=cfg["title"], section_title=section or f"Page {i}",
                text=text, page=i,
            )
