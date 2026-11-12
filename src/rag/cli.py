"""Interactive CLI. Commands: /debug (toggle retrieval details), /quit."""
import re

from .config import TOP_K
from .generator import generate
from .prompt import build_messages, source_label
from .query_planner import plan
from .retriever import Retriever
from .store import PostgresStore, SearchHit

NO_INFO = ("The available documentation does not contain enough information "
           "to answer this. (Best retrieval score was too low.)")


def print_hits(hits: list[SearchHit]) -> None:
    print("\nRetrieved chunks:")
    for i, h in enumerate(hits, 1):
        c = h.chunk
        print(f"  [{i}] score={h.score:.3f} {c.source_type} | {c.chunk_id}")
        print(f"      {source_label(c)} | {c.source}")
        print("      " + c.text[:200].replace("\n", " ") + "...")


def print_sources(hits: list[SearchHit], answer_text: str) -> None:
    """List only the passages the answer cites ([n]); fall back to all if none are."""
    cited = {int(n) for n in re.findall(r"\[(\d+)\]", answer_text)}
    cited &= set(range(1, len(hits) + 1))
    print("\nSources (cited in the answer):" if cited else "\nSources (retrieved, none cited):")
    seen = set()
    for i, h in enumerate(hits, 1):
        if cited and i not in cited:
            continue
        c = h.chunk
        key = (c.source, c.page)
        if key in seen:
            continue
        seen.add(key)
        ref = f"page {c.page}" if c.source_type == "brochure" else c.source
        print(f"  [{i}] {c.doc_title} — {c.section_title or ''} ({ref})".replace(" —  (", " ("))


def answer(retriever: Retriever, question: str, product: str, debug: bool = False,
           use_llm: bool = True, k: int = TOP_K, history: list | None = None) -> str:
    """Plan -> retrieve -> generate. Returns the answer text (for conversation memory)."""
    history = history or []
    standalone, queries = plan(question, history, product)
    queries = [standalone] + queries          # always keep the (rewritten) question itself
    hits = retriever.search_many(queries, k)
    if debug or not use_llm:
        print("\nSearch queries:", *[f"\n  - {q}" for q in dict.fromkeys(queries)])
        print_hits(hits)
    if not use_llm:
        return ""
    print("\nAnswer:")
    if not retriever.is_sufficient(hits):
        print(NO_INFO)
        return NO_INFO
    text = ""
    for piece in generate(build_messages(standalone, hits, product)):
        text += piece
        print(piece, end="", flush=True)
    print()
    print_sources(hits, text)
    return text


def run(product: str = "CCLAS", use_llm: bool = True) -> None:
    store = PostgresStore()
    retriever = Retriever(store, product)
    debug = False
    history: list[tuple[str, str]] = []       # short-term memory for follow-up questions
    print(f"{product} RAG Assistant  (/debug toggles retrieval details, /new forgets the "
          "conversation, /quit exits)")
    while True:
        try:
            q = input(f"\nAsk a question about {product}:\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not q:
            continue
        if q == "/quit":
            break
        if q == "/debug":
            debug = not debug
            print(f"debug {'on' if debug else 'off'}")
            continue
        if q == "/new":
            history.clear()
            print("conversation cleared")
            continue
        history.append((q, answer(retriever, q, product, debug, use_llm, history=history)))
