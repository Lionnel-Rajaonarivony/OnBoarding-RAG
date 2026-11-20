"""The question-answering pipeline, independent of any user interface.

plan -> retrieve -> (gate) -> generate. Used by the CLI, the API and the evaluation script.

run()         one product (the original path, used by the evaluation)
run_scoped()  decides which products the question is about (named in it, named in the previous
              question, or the selected one) and calls run() or run_multi()
run_multi()   several products: per-product queries, retrieval and gate, labelled context
"""
import functools
import inspect
import time
from dataclasses import dataclass, field

from . import products as prod
from . import usage
from .config import MIN_SCORE, TOP_K
from .generator import generate
from .prompt import REFUSAL, build_messages
from .query_planner import plan
from .retriever import Retriever
from .store import PostgresStore, SearchHit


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
    products: list = field(default_factory=list)        # products answered from
    product_scores: dict = field(default_factory=dict)  # product -> its gate score
    missing: list = field(default_factory=list)         # products with no relevant material
    usage: dict = field(default_factory=dict)           # tokens per stage (usage.Meter.summary())


def _metered(fn):
    """Count the tokens of one pipeline run into Result.usage, and log it once
    (only the outermost run logs, so run_multi -> ... never double-counts)."""
    sig = inspect.signature(fn)

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        outermost = usage._current.get() is None
        with usage.meter() as m:
            res = fn(*args, **kwargs)
            res.usage = m.summary()
        if outermost:
            bound = sig.bind(*args, **kwargs)
            bound.apply_defaults()
            usage.log_run("question", m, products=res.products, missing=res.missing,
                          use_planner=bound.arguments["use_planner"],
                          use_llm=bound.arguments["use_llm"],
                          refused_by_gate=res.refused_by_gate, n_hits=len(res.hits),
                          n_queries=len(res.queries), seconds=round(res.seconds, 2))
        return res
    return wrapper


@_metered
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
                 timings={"plan": t1 - t0, "retrieve": t2 - t1},
                 products=[product], product_scores={product: gate_score})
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


def run_scoped(store: PostgresStore, question: str, selected: str, history: list | None = None,
               k: int = TOP_K, use_planner: bool = True, use_llm: bool = True,
               on_retrieved=None, on_token=None) -> Result:
    """selected: a product name or products.ALL."""
    targets = prod.resolve(question, selected, history)
    if len(targets) == 1:
        p = targets[0]
        retriever = Retriever(store, p)

        def tag(res):
            res.products, res.product_scores = [p], {p: res.gate_score}
            if on_retrieved:
                on_retrieved(res)
        res = run(retriever, question, p, history, k, use_planner, use_llm, tag, on_token)
        res.products, res.product_scores = [p], {p: res.gate_score}
        return res
    return run_multi(store, question, targets, history, k, use_planner, use_llm,
                     on_retrieved, on_token)


@_metered
def run_multi(store: PostgresStore, question: str, products: list[str], history: list | None = None,
              k: int = TOP_K, use_planner: bool = True, use_llm: bool = True,
              on_retrieved=None, on_token=None) -> Result:
    """Answer from several products, each searched in its own corpus.

    Per product: queries = the user's question focused on that product, the question itself,
    and the planner's queries that name it or name no product. Its gate score is the best of
    the queries that are explicitly about it (generic planner queries such as "help and
    training" match every corpus and must not open the gate). Products below MIN_SCORE are
    reported as missing instead of filling the context with weak passages.
    """
    t0 = time.perf_counter()
    phrase = ", ".join(products)
    if use_planner:
        standalone, extra = plan(question, history or [], phrase, scope=products)
    else:
        standalone, extra = question, []
    t1 = time.perf_counter()
    per_product = max(3, k // len(products))
    hits: list[SearchHit] = []
    scores: dict[str, float] = {}
    all_queries: list[str] = [standalone]
    named = prod.mentioned(f"{question} {standalone}")
    for p in products:
        others = [o for o in products if o != p]
        focused = prod.focus(standalone, p, others)
        mine = [q for q in extra if p in prod.mentioned(q)]
        generic = [q for q in extra if not prod.mentioned(q)]
        # a product the user named gets its overview too: comparisons need "what is X"
        overview = [f"What is {p} and what is it used for?"] if p in named else []
        queries = list(dict.fromkeys([focused, standalone, *mine, *overview, *generic]))
        retriever = Retriever(store, p)
        found, _ = retriever.search_many(queries, per_product)
        gate_queries = [focused, standalone, *mine, *overview]
        scores[p] = max(retriever.last_query_scores.get(q, 0.0) for q in gate_queries)
        if scores[p] >= MIN_SCORE:
            hits.extend(found)
        all_queries += [q for q in queries if q not in all_queries]
    included = [p for p in products if scores[p] >= MIN_SCORE]
    missing = [p for p in products if scores[p] < MIN_SCORE]
    t2 = time.perf_counter()
    res = Result(question, standalone, all_queries, hits, max(scores.values()),
                 timings={"plan": t1 - t0, "retrieve": t2 - t1},
                 products=products, product_scores=scores, missing=missing)
    if on_retrieved:
        on_retrieved(res)
    if use_llm:
        if not included:
            res.refused_by_gate = True
            res.answer = REFUSAL
        else:
            parts = []
            for piece in generate(build_messages(standalone, hits, included, missing)):
                parts.append(piece)
                if on_token:
                    on_token(piece)
            res.answer = "".join(parts)
        res.timings["generate"] = time.perf_counter() - t2
    res.seconds = time.perf_counter() - t0
    return res
