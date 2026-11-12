"""PDF loader: one Document per page, with the page header used as section title."""
import re
from pathlib import Path

import pymupdf

from ..models import Document

_HEADER = re.compile(r"^[A-Z][A-Z &\-]+:\s.+$")      # e.g. "CCLAS: KEY FEATURES"
_ISOLATED_NUMBER = re.compile(r"^\d{1,3}$")           # page number printed on page


def load_pdf(product: str, cfg: dict, root: Path):
    path = root / cfg["path"]
    skip = set(cfg.get("skip_pages", []))
    with pymupdf.open(path) as doc:
        for i, page in enumerate(doc, 1):
            if i in skip:
                continue
            lines = [l.strip() for l in page.get_text().splitlines() if l.strip()]
            section = ""
            body = []
            for line in lines:
                if not section and _HEADER.match(line):
                    section = line
                elif _ISOLATED_NUMBER.match(line):
                    continue
                else:
                    body.append(line)
            text = "\n".join(body)
            if not text:
                continue
            yield Document(
                product=product, source_type="brochure", source=cfg["path"],
                doc_title=cfg["title"], section_title=section or f"Page {i}",
                text=text, page=i,
            )
