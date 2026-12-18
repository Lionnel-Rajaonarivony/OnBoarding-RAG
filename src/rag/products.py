"""Which products a question is about.

A product is named by its config's `product` value or one of its optional `aliases`
(products/<name>.toml), matched as whole words, case-insensitively.
"""
import re
from functools import lru_cache

from .config import PRODUCTS_DIR, load_product

ALL = "all"          # request value meaning "every product"


@lru_cache(maxsize=1)
def _configs_cached(files: tuple) -> dict[str, dict]:
    out = {}
    for f in sorted(PRODUCTS_DIR.glob("*.toml")):
        cfg = load_product(f.stem)
        out[cfg["product"]] = cfg
    return out


def configs() -> dict[str, dict]:
    """{"CCLAS": config, ...} for every products/*.toml (re-read when a file changes)."""
    files = [(f.name, f.stat()) for f in sorted(PRODUCTS_DIR.glob("*.toml"))]
    # the time alone is not enough: two saves from the admin panel can fall in the same clock tick
    # (each save makes a new file, so a new st_ino)
    return _configs_cached(tuple((n, s.st_mtime_ns, s.st_size, s.st_ino) for n, s in files))


def names() -> list[str]:
    return list(configs())


def canonical(name: str) -> str | None:
    """Case-insensitive product name -> configured name; "all" -> ALL; unknown -> None."""
    if name.lower() == ALL:
        return ALL
    return next((p for p in configs() if p.lower() == name.lower()), None)


def _pattern(product: str) -> re.Pattern:
    terms = [product, *configs()[product].get("aliases", [])]
    alt = "|".join(re.escape(t) for t in sorted(terms, key=len, reverse=True))
    return re.compile(rf"(?<![\w-])(?:{alt})(?![\w-])", re.I)


def mentioned(text: str) -> list[str]:
    """Products named in the text, in order of first mention."""
    found = []
    for p in configs():
        m = _pattern(p).search(text or "")
        if m:
            found.append((m.start(), p))
    return [p for _, p in sorted(found)]


def resolve(question: str, selected: str, history: list[tuple[str, str]] | None = None) -> list[str]:
    """Products to answer from.

    1. the products named in the question;
    2. else those named in the previous question (so "how do they differ?" keeps its scope);
    3. else the selected product, or every product when `selected` is "all".
    """
    named = mentioned(question)
    if not named and history:
        named = mentioned(history[-1][0])
    if named:
        return named
    return names() if selected == ALL else [selected]


def focus(query: str, product: str, others: list[str]) -> str:
    """Rewrite a multi-product question for one product: drop the other products' names
    ("difference between CCLAS and Fusion" -> "difference between Fusion")."""
    out = query
    for o in others:
        pat = _pattern(o).pattern
        out = re.sub(rf"\s*(?:,|\band\b|\bor\b|\bvs\.?|\bversus\b|\bwith\b)?\s*{pat}\s*"
                     rf"(?:,|\band\b|\bor\b|\bvs\.?|\bversus\b)?", " ", out, flags=re.I)
    out = re.sub(r"\s+([?.!,;:])", r"\1", out)
    return re.sub(r"\s{2,}", " ", out).strip()
