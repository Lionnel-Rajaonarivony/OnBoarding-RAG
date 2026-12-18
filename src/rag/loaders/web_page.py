"""Loader for single web pages (e.g. dataminesoftware.com product pages and release posts).

Config keys (one [[sources]] entry):
  url          the page
  title        document title shown in citations
  selector     CSS selector of the content to keep (site menus, forms and footers are left out);
               omitted: the page's main content is detected
  source_type  "web" (default) or e.g. "release_notes"
  split        "faq": one Document per numbered question ("1. What ...?")
  drop_lines   exact lines to remove (button labels such as "Learn More")
  stop_at      a line where the useful content ends (e.g. "Want to know more?")
"""
import hashlib
import re
from pathlib import Path

from bs4 import BeautifulSoup

from ..models import Document
from .flare_web import Fetcher

_QUESTION = re.compile(r"^\d{1,2}\.\s+(.+\?)\s*$")    # "3. How does Datamine ...?"
_BLOCKS = ["p", "div", "li", "ul", "ol", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section",
           "article", "dt", "dd", "blockquote", "pre"]


_MAIN = ["main", "[role=main]", "article"]          # tried in this order when there is no selector


def _main_content(soup: BeautifulSoup) -> list:
    """The page's main content, or its body without menus, header and footer."""
    for sel in _MAIN:
        parts = soup.select(sel)
        if len(parts) == 1 and len(parts[0].get_text(" ", strip=True)) >= 200:
            return parts
    for tag in soup(["nav", "header", "footer", "aside"]):
        tag.decompose()
    return [soup.body] if soup.body else []


def page_lines(html: str, selector: str | None = None) -> list[str]:
    soup = BeautifulSoup(html, "lxml")
    for tag in soup(["script", "style", "noscript", "svg", "form", "button", "img"]):
        tag.decompose()
    parts = soup.select(selector) if selector else _main_content(soup)
    if not parts and selector:
        raise ValueError(f"selector {selector!r} matched nothing: the page layout may have changed")
    lines = []
    for part in parts:
        # line breaks only around block elements, so inline links and bold text
        # stay inside their sentence
        for el in part.find_all(_BLOCKS):
            el.insert_before("\n")
            el.insert_after("\n")
        for br in part.find_all("br"):
            br.replace_with("\n")
        text = part.get_text("")
        lines += [re.sub(r"\s+", " ", l).strip() for l in text.splitlines()]
    return [l for l in lines if l]


def faq_items(lines: list[str]) -> list[tuple[str, list[str]]]:
    items: list[tuple[str, list[str]]] = []
    for l in lines:
        m = _QUESTION.match(l)
        if m:
            items.append((m.group(1), []))
        elif items:
            items[-1][1].append(l)
    return items


def load_web_page(product: str, cfg: dict, cache_root: Path, refresh: bool = False):
    url = cfg["url"]
    fetcher = Fetcher(cache_root / "web" / hashlib.sha1(url.encode()).hexdigest()[:8], refresh)
    lines = page_lines(fetcher.get(url), cfg.get("selector"))
    drop = set(cfg.get("drop_lines", []))
    lines = [l for l in lines if l not in drop]
    if cfg.get("stop_at") in lines:
        lines = lines[:lines.index(cfg["stop_at"])]
    source_type = cfg.get("source_type", "web")

    if cfg.get("split") == "faq":
        items = faq_items(lines)
        if not items:
            raise ValueError(f"no numbered questions found on {url}")
        for n, (question, answer) in enumerate(items, 1):
            yield Document(
                product=product, source_type=source_type, source=f"{url}#faq-{n}",
                doc_title=cfg["title"], section_title=question,
                text=f"Q: {question}\nA: " + "\n".join(answer),
            )
    else:
        yield Document(product=product, source_type=source_type, source=url,
                       doc_title=cfg["title"], section_title="", text="\n".join(lines))
