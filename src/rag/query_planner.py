"""Turn the user's message (+ recent conversation) into focused search queries.

Why: embeddings of long, multi-part or follow-up questions ("and how do I do
that?") are blurry. One small LLM call splits them into standalone queries that
each target ONE topic. If anything fails we fall back to the raw question.
"""
import json

import ollama

from . import usage
from .config import LLM_KEEP_ALIVE, LLM_MODEL, llm_options

PLANNER_PROMPT = """You prepare search queries for a documentation search engine about the Datamine product {product}.
Given the conversation and the user's latest message, output JSON:
{{"standalone_question": "...", "queries": ["...", "..."]}}

- standalone_question: the latest message rewritten so it makes sense on its own (resolve words like "it", "that", "more" using the conversation). Keep the user's intent and wording otherwise.
- queries: 1 to 3 short search queries, each about ONE topic, using the product's own vocabulary. Split multi-part questions into separate queries.
- For beginner, "how do I learn" or roadmap questions, include queries on what the product is and on getting help, training and videos.
- Keep identifiers (table names, class names, screen codes, version numbers) exactly as written, and put each in its own query.
- Do not add the product name or product vocabulary to a question that is about something else (another product, general knowledge). In that case return the question unchanged as the only query.
Output JSON only."""

# Added only when the question is about several products (comparisons, integrations).
MULTI_PRODUCT_RULE = """
- The message is about several Datamine products: {products}. Write one query per product that keeps the topic of the question, asks it about that product alone and names it (for example, for "Compare QAQC in CCLAS and Fusion": "QAQC quality control samples in CCLAS" and "QAQC quality control samples in Fusion"). Never put two products in the same query. You may write up to {max_queries} queries."""


def plan(question: str, history: list[tuple[str, str]], product: str,
         scope: list[str] | None = None) -> tuple[str, list[str]]:
    """scope: the products in play when there are several (product is then e.g. "CCLAS and Fusion")."""
    multi = bool(scope and len(scope) > 1)
    max_queries = min(2 * len(scope), 6) if multi else 3
    system = PLANNER_PROMPT.format(product=product)
    if multi:
        end = "Output JSON only."
        rule = MULTI_PRODUCT_RULE.format(products=", ".join(scope), max_queries=max_queries)
        system = system.replace(end, rule.strip("\n") + "\n" + end)
    convo = "".join(f"User: {q}\nAssistant: {a[:300]}\n" for q, a in history[-2:])
    try:
        res = ollama.chat(
            # same load options as the answer call: different ones make Ollama reload the model
            model=LLM_MODEL, format="json", keep_alive=LLM_KEEP_ALIVE,
            options=llm_options(temperature=0, num_predict=300 if multi else 200),
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Conversation so far:\n{convo or '(none)'}\n"
                                            f"Latest message: {question}"},
            ])
        usage.record("planner", LLM_MODEL, getattr(res, "prompt_eval_count", 0) or 0,
                     getattr(res, "eval_count", 0) or 0)
        data = json.loads(res["message"]["content"])
        standalone = str(data.get("standalone_question") or question).strip()
        queries = [q.strip() for q in data.get("queries", []) if isinstance(q, str) and q.strip()]
        return standalone, queries[:max_queries]
    except Exception:
        return question, []
