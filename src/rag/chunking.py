"""Document -> Chunks.

Strategy: split on markdown-style headings, then pack lines into chunks up to
CHUNK_MAX_CHARS with a small overlap. Every chunk is prefixed with its
title/breadcrumb so the embedding "knows" where the text comes from.
"""
import hashlib
import re

from .config import CHUNK_MAX_CHARS, CHUNK_MIN_CHARS, CHUNK_OVERLAP_CHARS, CHUNKER_VERSION
from .models import Chunk, Document


def doc_key(doc: Document) -> str:
    return f"{doc.product}|{doc.source}" + (f"|p{doc.page}" if doc.page else "")


def doc_hash(doc: Document) -> str:
    """Fingerprint of everything that influences chunks; used to skip unchanged docs."""
    payload = "\x00".join([CHUNKER_VERSION, doc.doc_title, doc.section_title, doc.text])
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _split_long(line: str, limit: int) -> list[str]:
    """Break an over-long line at sentence boundaries, then hard-wrap."""
    if len(line) <= limit:
        return [line]
    parts, cur = [], ""
    for sent in re.split(r"(?<=[.!?;])\s+", line):
        while len(sent) > limit:                      # no punctuation at all
            parts.append(sent[:limit]); sent = sent[limit:]
        if cur and len(cur) + len(sent) + 1 > limit:
            parts.append(cur); cur = sent
        else:
            cur = f"{cur} {sent}".strip()
    if cur:
        parts.append(cur)
    return parts


def _sections(text: str) -> list[tuple[str, list[str]]]:
    """Split into (heading, lines) sections at markdown headings."""
    sections, heading, lines = [], "", []
    for line in text.splitlines():
        if re.match(r"#{1,6} ", line):
            if lines:
                sections.append((heading, lines))
            heading, lines = line.lstrip("# ").strip(), []
        else:
            lines.append(line)
    if lines:
        sections.append((heading, lines))
    return sections


def _pack(lines: list[str], limit: int, overlap: int) -> list[str]:
    pieces = [p for l in lines for p in _split_long(l, limit)]
    chunks, cur = [], []
    size = 0
    for p in pieces:
        if cur and size + len(p) + 1 > limit:
            chunks.append("\n".join(cur))
            tail, n = [], 0                           # carry overlap into next chunk
            for prev in reversed(cur):
                if n + len(prev) > overlap:
                    break
                tail.insert(0, prev); n += len(prev)
            cur, size = tail, n
        cur.append(p); size += len(p) + 1
    if cur:
        chunks.append("\n".join(cur))
    return chunks


def chunk_document(doc: Document) -> list[Chunk]:
    key = doc_key(doc)
    header = " | ".join(x for x in (doc.doc_title, doc.section_title) if x)
    bodies: list[tuple[str, str]] = []                # (heading, body)
    for heading, lines in _sections(doc.text):
        for body in _pack(lines, CHUNK_MAX_CHARS, CHUNK_OVERLAP_CHARS):
            bodies.append((heading, body))

    # drop near-empty chunks (landing pages), but keep a doc's only chunk if it has any content
    kept = [b for b in bodies if len(b[1]) >= CHUNK_MIN_CHARS]
    chunks = []
    for n, (heading, body) in enumerate(kept):
        title = header if not heading or heading == doc.doc_title else f"{header} | {heading}"
        chunks.append(Chunk(
            chunk_id=f"{key}#{n}", doc_key=key, product=doc.product,
            source_type=doc.source_type, source=doc.source,
            doc_title=doc.doc_title, section_title=doc.section_title, page=doc.page,
            text=f"{title}\n{body}",
        ))
    return chunks
