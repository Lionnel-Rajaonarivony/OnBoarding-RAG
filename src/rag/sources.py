"""Create, change and delete products and their sources (the products/*.toml files).

The TOML files stay the only place where sources are declared: the admin panel edits them here, the
command line reads them, and git shows every change. tomlkit keeps the comments of the files.

A source has no id of its own in the file. Its id is derived from its type and location, so it is
stable as long as the source points to the same place; `documents.source_id` stores it to know which
indexed pages belong to which source.
"""
import hashlib
import ipaddress
import os
import re
import socket
import threading
import time
import tomllib
from pathlib import Path
from urllib.parse import parse_qs, urlsplit, urlunsplit

import httpx
import pymupdf
import tomlkit

from . import config
from . import products as prod
from .loaders.flare_web import discover_toc

PDF_KINDS = ("docs", "brochure", "release_notes")
WEB_KINDS = ("web", "release_notes")
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .&+_-]{0,39}")
_lock = threading.RLock()                 # one change to the files at a time


class SourceError(Exception):
    """A change that was refused. `status` is the HTTP status; the text is shown to the admin."""

    def __init__(self, message: str, status: int = 422):
        super().__init__(message)
        self.status = status


# ---------------------------------------------------------------------- reading

def location(src: dict) -> str:
    return src.get("path") or src.get("url") or src.get("base_url") or ""


def source_id(src: dict) -> str:
    return hashlib.sha1(f"{src['type']}|{location(src)}".encode()).hexdigest()[:12]


def product_file(name: str) -> Path:
    for f in config.PRODUCTS_DIR.glob("*.toml"):
        if tomllib.loads(f.read_text(encoding="utf-8")).get("product") == name:
            return f
    raise SourceError("Product not found: it does not exist or has been deleted.", 404)


def get_product(name: str) -> dict:
    cfg = prod.configs().get(name)
    if cfg is None:
        raise SourceError("Product not found: it does not exist or has been deleted.", 404)
    return cfg


def get_source(product: str, sid: str) -> dict:
    for src in get_product(product)["sources"]:
        if source_id(src) == sid:
            return src
    raise SourceError("Source not found: it does not exist or has been deleted.", 404)


# ---------------------------------------------------------------------- writing

def _read(f: Path) -> tomlkit.TOMLDocument:
    with f.open(encoding="utf-8", newline="") as fh:      # newline="": keep the file's line endings
        return tomlkit.parse(fh.read())


def _when_free(action) -> None:
    """Replace or delete a file. Windows refuses while another program (antivirus, search indexer,
    a reader of the file) has it open, usually for a few milliseconds: try for about a second."""
    for delay in (.01, .02, .05, .1, .2, .3, .4, None):
        try:
            return action()
        except PermissionError:
            if delay is None:
                raise SourceError("Change not saved: the file is open in another program. "
                                  "Close it, or try again in a moment.", 409)
            time.sleep(delay)


def _write(f: Path, doc: tomlkit.TOMLDocument) -> None:
    """Replace the file in one step, and only with valid TOML."""
    text = tomlkit.dumps(doc)
    tomllib.loads(text)
    tmp = f.with_suffix(".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    try:
        _when_free(lambda: os.replace(tmp, f))
    except SourceError:
        tmp.unlink(missing_ok=True)
        raise


def _clean(text: str | None, what: str, limit: int = 120) -> str:
    text = " ".join((text or "").split())
    if not text:
        raise SourceError(f"Not saved: the {what} is required. Enter one.")
    if len(text) > limit:
        raise SourceError(f"Not saved: the {what} is longer than {limit} characters. Shorten it.")
    return text


def _aliases(aliases: list[str] | None, name: str) -> list[str]:
    out = []
    for a in aliases or []:
        a = " ".join(a.split())
        if a and a.lower() != name.lower() and a not in out:
            if len(a) > 40:
                raise SourceError("Product not saved: another name is longer than 40 characters. Shorten it.")
            out.append(a)
    return out


def create_product(name: str, aliases: list[str] | None = None) -> None:
    name = _clean(name, "product name", 40)
    if not _NAME.fullmatch(name) or name.lower() == prod.ALL:
        raise SourceError("Product not created: the name can only contain letters, digits, spaces "
                          "and . & + _ - . Choose another name.")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    with _lock:
        f = config.PRODUCTS_DIR / f"{slug}.toml"
        if prod.canonical(name) or f.exists():
            raise SourceError(f"Product not created: {name} already exists. Add sources to it instead.", 409)
        doc = tomlkit.document()
        doc["product"] = name
        if extra := _aliases(aliases, name):
            doc["aliases"] = extra
        _write(f, doc)


def update_product(name: str, aliases: list[str]) -> None:
    with _lock:
        f = product_file(name)
        doc = _read(f)
        extra = _aliases(aliases, name)
        if extra:
            doc["aliases"] = extra
        else:
            doc.pop("aliases", None)
        _write(f, doc)


def delete_product(name: str) -> None:
    with _lock:
        f = product_file(name)
        sources = get_product(name)["sources"]
        _when_free(f.unlink)
        for src in sources:
            _delete_upload(src)


def _append(product: str, src: dict) -> str:
    """Add a [[sources]] entry; returns its id."""
    with _lock:
        sid = source_id(src)
        if any(source_id(s) == sid for s in get_product(product)["sources"]):
            raise SourceError("Source not added: this product already has it. Update the existing one.", 409)
        f = product_file(product)
        doc = _read(f)
        table = tomlkit.table()
        for k, v in src.items():
            table[k] = v
        table.add(tomlkit.nl())
        if "sources" not in doc:
            doc.add(tomlkit.nl())
            doc["sources"] = tomlkit.aot()
        doc["sources"].append(table)
        _write(f, doc)
        return sid


def _options(kind: str, data: dict) -> dict:
    """The optional settings of a source, validated; None means "remove the setting"."""
    out: dict = {}
    if kind == "pdf":
        if data.get("source_type") is not None:
            if data["source_type"] not in PDF_KINDS:
                raise SourceError("Source not saved: unknown document kind. Choose one in the list.")
            out["source_type"] = data["source_type"]
        if data.get("skip_pages") is not None:
            out["skip_pages"] = parse_pages(data["skip_pages"]) or None
        if data.get("columns") is not None:
            out["layout"] = "blocks" if data["columns"] else None
    elif kind == "web_page":
        if data.get("source_type") is not None:
            if data["source_type"] not in WEB_KINDS:
                raise SourceError("Source not saved: unknown document kind. Choose one in the list.")
            out["source_type"] = data["source_type"]
        if data.get("selector") is not None:
            out["selector"] = data["selector"].strip() or None
    return out


def parse_pages(text: str) -> list[int]:
    """"1, 3-5" -> [1, 3, 4, 5]."""
    pages: set[int] = set()
    for part in filter(None, (p.strip() for p in text.split(","))):
        m = re.fullmatch(r"(\d{1,4})(?:\s*-\s*(\d{1,4}))?", part)
        if not m or int(m[1]) < 1 or (m[2] and int(m[2]) < int(m[1])):
            raise SourceError(f"Source not saved: “{part}” is not a page or a page range. "
                              "Write pages like 1, 3-5.")
        pages.update(range(int(m[1]), int(m[2] or m[1]) + 1))
    return sorted(pages)


def check_url(url: str) -> str:
    """A public http(s) address. This computer's own services are refused: the server does the
    download, so such an address would read what only the server can reach."""
    url = (url or "").strip()
    u = urlsplit(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise SourceError("Source not added: the address must start with https:// or http://. Correct it.")
    try:
        ips = {ipaddress.ip_address(a[4][0]) for a in socket.getaddrinfo(u.hostname, None)}
    except (OSError, UnicodeError):
        raise SourceError(f"Source not added: {u.hostname} was not found. Check the address.")
    if any(ip.is_loopback or ip.is_link_local or ip.is_unspecified for ip in ips):
        raise SourceError("Source not added: this address points to the server itself. Use another one.")
    return url


def _flare_base(url: str) -> str:
    """Folder of the help site, whatever page of it was pasted (…/Latest/index.htm#x -> …/Latest/)."""
    u = urlsplit(url)
    path = u.path if u.path.endswith("/") else (
        u.path.rsplit("/", 1)[0] + "/" if "." in u.path.rsplit("/", 1)[-1] else u.path + "/")
    return urlunsplit((u.scheme, u.netloc, path, "", ""))


def add_link(product: str, kind: str, title: str, url: str, options: dict) -> str:
    """Add a documentation site, web page or YouTube playlist."""
    get_product(product)
    title, url = _clean(title, "title"), check_url(url)
    if kind == "flare":
        base = _flare_base(url)
        try:
            toc = discover_toc(base)
        except (httpx.HTTPError, ValueError):
            raise SourceError("Source not added: no MadCap Flare help site was found at this address. "
                              "Paste the address of its home page, or add the pages one by one as web pages.")
        src = {"type": "flare", "base_url": base, "toc": toc, "title": title}
    elif kind == "youtube_playlist":
        u = urlsplit(url)
        playlist = parse_qs(u.query).get("list", [""])[0]
        if not re.search(r"(^|\.)youtube\.com$", u.hostname or "") or not re.fullmatch(r"[\w-]+", playlist):
            raise SourceError("Source not added: this is not the address of a YouTube playlist. "
                              "Open the playlist on YouTube and copy its address.")
        src = {"type": "youtube_playlist", "url": f"https://www.youtube.com/playlist?list={playlist}",
               "title": title, "languages": ["en", "en-US", "en-GB"]}
    elif kind == "web_page":
        src = {"type": "web_page", "url": urlsplit(url)._replace(fragment="").geturl(), "title": title}
        src |= {k: v for k, v in _options(kind, options).items() if v is not None}
    else:
        raise SourceError("Source not added: unknown type. Choose one in the list.")
    return _append(product, src)


def update_source(product: str, sid: str, title: str | None, options: dict) -> bool:
    """Change a source's title and settings. True if its content must be indexed again."""
    with _lock:
        src = get_source(product, sid)
        changes = _options(src["type"], options)
        if title is not None:
            changes["title"] = _clean(title, "title")
        changes = {k: v for k, v in changes.items() if src.get(k) != v}
        if not changes:
            return False
        f = product_file(product)
        doc = _read(f)
        table = next(t for t in doc["sources"] if source_id(t) == sid)
        for k, v in changes.items():
            if v is None:
                table.pop(k, None)
            else:
                table[k] = v
        _write(f, doc)
        # a site's or playlist's title is only a label here: their pages carry their own titles
        return src["type"] in ("pdf", "web_page")


def delete_source(product: str, sid: str) -> None:
    with _lock:
        src = get_source(product, sid)
        f = product_file(product)
        doc = _read(f)
        i = next(i for i, t in enumerate(doc["sources"]) if source_id(t) == sid)
        if len(doc["sources"]) == 1:
            doc.pop("sources")
        else:
            del doc["sources"][i]
        _write(f, doc)
        _delete_upload(src)


# ---------------------------------------------------------------------- PDF files

def _uploads() -> Path:
    config.UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    return config.UPLOADS_DIR


def new_upload() -> Path:
    """Where an upload is written before it is checked."""
    return _uploads() / f".upload-{os.urandom(8).hex()}.tmp"


def check_pdf(f: Path) -> None:
    with f.open("rb") as fh:
        is_pdf = b"%PDF-" in fh.read(1024)
    try:
        if not is_pdf:
            raise ValueError
        with pymupdf.open(f, filetype="pdf") as doc:
            locked, pages = doc.needs_pass, doc.page_count
            has_text = not locked and any(p.get_text().strip() for p in doc)
    except (ValueError, RuntimeError):
        raise SourceError("File not added: it is not a readable PDF. Choose a PDF file.")
    if locked:
        raise SourceError("File not added: the PDF is protected by a password. Remove the password first.")
    if not pages or not has_text:
        raise SourceError("File not added: the PDF contains no text, only images (a scan, for example). "
                          "Convert it to a searchable PDF first.")


def add_pdf(product: str, tmp: Path, filename: str, title: str, options: dict) -> str:
    """Keep an uploaded PDF in data/uploads/ and add it as a source. `tmp` is moved or left as is."""
    get_product(product)
    title = _clean(title, "title")
    opts = {k: v for k, v in _options("pdf", {"source_type": "docs", **options}).items() if v is not None}
    check_pdf(tmp)
    stem = re.sub(r"[^A-Za-z0-9._-]+", "-", Path(filename.replace("\\", "/")).stem).strip("-.")[:80] or "document"
    with _lock:
        folder = _uploads() / re.sub(r"[^a-z0-9]+", "-", product.lower()).strip("-")
        folder.mkdir(exist_ok=True)
        target, n = folder / f"{stem}.pdf", 2
        while target.exists():
            target, n = folder / f"{stem}-{n}.pdf", n + 1
        _when_free(lambda: os.replace(tmp, target))
        try:
            return _append(product, {"type": "pdf", "path": target.relative_to(config.ROOT).as_posix(),
                                     "title": title, **opts})
        except Exception:
            target.unlink(missing_ok=True)
            raise


def replace_pdf(product: str, sid: str, tmp: Path, title: str | None = None,
                options: dict | None = None) -> None:
    """New version of a PDF: same source, same address, so its citations keep working."""
    with _lock:
        src = get_source(product, sid)
        if src["type"] != "pdf" or "path" not in src:
            raise SourceError("File not replaced: this source is not an uploaded file. Use Update instead.")
        check_pdf(tmp)                           # both checks come before any change
        update_source(product, sid, title, options or {})
        _when_free(lambda: os.replace(tmp, config.ROOT / src["path"]))


def _delete_upload(src: dict) -> None:
    """Delete a source's file, if the panel put it there (files in git, such as the brochures, stay)."""
    if "path" not in src:
        return
    f = (config.ROOT / src["path"]).resolve()
    if config.UPLOADS_DIR.resolve() in f.parents:
        try:
            _when_free(lambda: f.unlink(missing_ok=True))
        except (OSError, SourceError):
            pass                                   # being read: an unused file is harmless
