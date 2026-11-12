"""Turn the user's message (+ recent conversation) into focused search queries.

Why: embeddings of long, multi-part or follow-up questions ("and how do I do
that?") are blurry. One small LLM call splits them into standalone queries that
each target ONE topic. If anything fails we fall back to the raw question.
"""
import json

import ollama

from .config import LLM_MODEL, LLM_NUM_CTX

PLANNER_PROMPT = """You prepare search queries for a documentation search engine about the Datamine product {product}.
Given the conversation and the user's latest message, output JSON:
{{"standalone_question": "...", "queries": ["...", "..."]}}

- standalone_question: the latest message rewritten so it makes sense on its own (resolve words like "it", "that", "more" using the conversation). Keep the user's intent and wording otherwise.
- queries: 1 to 3 short search queries, each about ONE topic, using the product's own vocabulary. Split multi-part questions into separate queries.
- For beginner, "how do I learn" or roadmap questions, include queries on what the product is and on getting help, training and videos.
- Keep identifiers (table names, class names, screen codes, version numbers) exactly as written, and put each in its own query.
- Do not add the product name or product vocabulary to a question that is about something else (another product, general knowledge). In that case return the question unchanged as the only query.
Output JSON only."""


def plan(question: str, history: list[tuple[str, str]], product: str) -> tuple[str, list[str]]:
    convo = "".join(f"User: {q}\nAssistant: {a[:300]}\n" for q, a in history[-2:])
    try:
        res = ollama.chat(
            # same num_ctx as the answer call: a different value makes Ollama reload the model
            model=LLM_MODEL, format="json",
            options={"temperature": 0, "num_ctx": LLM_NUM_CTX, "num_predict": 200},
            messages=[
                {"role": "system", "content": PLANNER_PROMPT.format(product=product)},
                {"role": "user", "content": f"Conversation so far:\n{convo or '(none)'}\n"
                                            f"Latest message: {question}"},
            ])
        data = json.loads(res["message"]["content"])
        standalone = str(data.get("standalone_question") or question).strip()
        queries = [q.strip() for q in data.get("queries", []) if isinstance(q, str) and q.strip()]
        return standalone, queries[:3]
    except Exception:
        return question, []
