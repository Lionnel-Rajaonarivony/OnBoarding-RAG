"""Interactive CLI. Commands: /debug (toggle retrieval details), /new, /quit."""
import re

from . import pipeline
from .config import TOP_K
from .prompt import source_label
from .usage import format_summary
from .store import PostgresStore, SearchHit


def print_hits(hits: list[SearchHit]) -> None:
    print("\nRetrieved chunks:")
    for i, h in enumerate(hits, 1):
        c = h.chunk
        print(f"  [{i}] {c.product} score={h.score:.3f} via={h.via} {c.source_type} | {c.chunk_id}")
        print(f"      {source_label(c)} | {c.source}")
        print("      " + c.text[:200].replace("\n", " ") + "...")


_CITE = re.compile(r"\[(\d+(?:\s*[,;–-]\s*\d+)*)\]")    # [1], and a small model's [1, 3] / [2-4]


def cited_numbers(answer_text: str, n_hits: int) -> set[int]:
    """Passage numbers the answer cites. Same rule as citeList() in web/app.js."""
    found: set[int] = set()
    for group in _CITE.findall(answer_text):
        for part in re.split(r"[,;]", group):
            ends = [int(x) for x in re.split(r"[–-]", part) if x.strip()]
            if len(ends) == 2 and ends[0] <= ends[1] <= ends[0] + 10:
                found.update(range(ends[0], ends[1] + 1))
            else:
                found.update(ends)
    return found & set(range(1, n_hits + 1))


def print_sources(hits: list[SearchHit], answer_text: str) -> None:
    """List only the passages the answer cites ([n]); fall back to all if none are."""
    cited = cited_numbers(answer_text, len(hits))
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
        if c.page and not c.source.startswith("http"):
            ref = f"page {c.page}"                       # local PDF
        else:
            ref = c.source + (f"#page={c.page}" if c.page else "")
        print(f"  [{i}] {c.doc_title} — {c.section_title or ''} ({ref})".replace(" —  (", " ("))


def answer(store: PostgresStore, question: str, product: str, debug: bool = False,
           use_llm: bool = True, k: int = TOP_K, history: list | None = None) -> str:
    """Run the pipeline and print it. Returns the answer text (for conversation memory)."""
    def show_retrieval(res: pipeline.Result) -> None:
        if debug or not use_llm:
            print("\nSearch queries:", *[f"\n  - {q}" for q in res.queries])
            print(f"Products: {', '.join(res.products)}"
                  + (f"  (no relevant material for {', '.join(res.missing)})" if res.missing else ""))
            print(f"Gate score (your question's best match): {res.gate_score:.3f}"
                  + (f"  per product: {', '.join(f'{p} {v:.3f}' for p, v in res.product_scores.items())}"
                     if len(res.products) > 1 else ""))
            print_hits(res.hits)
        if use_llm:
            print("\nAnswer:")

    res = pipeline.run_scoped(store, question, product, history, k, use_llm=use_llm,
                              on_retrieved=show_retrieval,
                              on_token=lambda piece: print(piece, end="", flush=True))
    if not use_llm:
        print("\nTokens: " + format_summary(res.usage))
        return ""
    if res.refused_by_gate:
        print(res.answer + " (Best retrieval score was too low.)")
    else:
        print()
        print_sources(res.hits, res.answer)
    print("\nTokens: " + format_summary(res.usage))
    return res.answer


def run(product: str = "CCLAS", use_llm: bool = True) -> None:
    store = PostgresStore()
    debug = False
    history: list[tuple[str, str]] = []       # short-term memory for follow-up questions
    print(f"{product} RAG Assistant  (/debug toggles retrieval details, /new forgets the "
          "conversation, /quit exits)")
    while True:
        try:
            scope = "Datamine products" if product == "all" else product
            q = input(f"\nAsk a question about {scope} (name other products to compare):\n> ").strip()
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
        history.append((q, answer(store, q, product, debug, use_llm, history=history)))
