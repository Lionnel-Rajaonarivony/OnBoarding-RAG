"""Core data structures shared by every stage of the pipeline."""
from dataclasses import dataclass, field


@dataclass
class Document:
    """One unit of source content (a PDF page or a documentation topic)."""
    product: str
    source_type: str          # "brochure" | "docs"
    source: str               # file path or URL
    doc_title: str
    section_title: str        # breadcrumb, e.g. "Operations > QC Review"
    text: str
    page: int | None = None
    extra: dict = field(default_factory=dict)


@dataclass
class Chunk:
    """A retrievable piece of a Document, with all metadata needed for citation."""
    chunk_id: str             # "<doc_key>#<n>"
    doc_key: str
    product: str
    source_type: str
    source: str
    doc_title: str
    section_title: str
    page: int | None
    text: str                 # what the LLM sees (without the embedding prefix)


@dataclass
class TocEntry:
    """A topic in a Flare table of contents."""
    path: str                 # e.g. "/E-Ops/Registration/Foo.htm"
    title: str
    breadcrumb: list[str]     # ancestor titles, root first
