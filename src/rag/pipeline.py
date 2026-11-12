"""The question-answering pipeline, independent of any user interface.

plan -> retrieve -> (gate) -> generate. Used by the CLI and by the evaluation script.
"""
import time
from dataclasses import dataclass, field

from .config import TOP_K
from .generator import generate
from .prompt import REFUSAL, build_messages
from .query_planner import plan
from .retriever import Retriever
from .store import SearchHit


@dataclass
class Result:
    question: str
    standalone: str                       # question after follow-up resolution
    queries: list[str]                    # search queries actually run
    hits: list[SearchHit]
    gate_score: float = 0.0               # best vector similarity of the user's own question
    answer: str = ""
    refused_by_gate: bool = False         # gate_score below MIN_SCORE: LLM not called
    seconds: float = 0.0
    timings: dict = field(default_factory=dict)


def run(retriever: Retriever, question: str, product: str, history: list | None = None,
        k: int = TOP_K, use_planner: bool = True, use_llm: bool = True,
        on_retrieved=None, on_token=None) -> Result:
    """on_retrieved(result) is called before generation; on_token(text) while streaming."""
    t0 = time.perf_counter()
    if use_planner:
        standalone, extra = plan(question, history or [], product)
    else:
        standalone, extra = question, []
    queries = list(dict.fromkeys([standalone] + extra))
    t1 = time.perf_counter()
    hits, gate_score = retriever.search_many(queries, k)
    t2 = time.perf_counter()
    res = Result(question, standalone, queries, hits, gate_score,
                 timings={"plan": t1 - t0, "retrieve": t2 - t1})
    if on_retrieved:
        on_retrieved(res)
    if use_llm:
        if not retriever.is_sufficient(gate_score):
            res.refused_by_gate = True
            res.answer = REFUSAL
        else:
            parts = []
            for piece in generate(build_messages(standalone, hits, product)):
                parts.append(piece)
                if on_token:
                    on_token(piece)
            res.answer = "".join(parts)
        res.timings["generate"] = time.perf_counter() - t2
    res.seconds = time.perf_counter() - t0
    return res
