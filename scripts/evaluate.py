"""Evaluate retrieval and answers against eval/questions.json.

Usage:
  python scripts/evaluate.py                 retrieval only: raw question vs planner (fast-ish)
  python scripts/evaluate.py --full          + generate answers (slow: ~20-40 s per question)
  python scripts/evaluate.py --only ops-01,beg-04

Metrics
  hit@k   an expected source is among the k chunks given to the LLM
  MRR     mean of 1/rank of the first expected chunk (0 if absent)
  OOS     out-of-scope questions: refused (by score gate or by the model)
  cited   (full) the answer cites at least one expected source
"""
import argparse
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from rag import pipeline
from rag.config import MIN_SCORE, TOP_K, load_env
from rag.prompt import REFUSAL, source_label
from rag.retriever import Retriever
from rag.store import PostgresStore

PRODUCT = "CCLAS"


def matches(hit, pattern: str) -> bool:
    c = hit.chunk
    if pattern == "brochure":
        return c.source_type == "brochure"
    if pattern.startswith("brochure:p"):
        return c.source_type == "brochure" and c.page == int(pattern[len("brochure:p"):])
    return pattern in c.source


def first_rank(hits, expected) -> int | None:
    for i, h in enumerate(hits, 1):
        if any(matches(h, p) for p in expected):
            return i
    return None


def is_refusal(answer: str) -> bool:
    """The model refused outright (not just a caveat inside a real answer)."""
    return REFUSAL[:45].lower() in answer.lower() and len(answer) < 300


def validate(questions, store) -> None:
    rows = store.conn.execute("SELECT DISTINCT source, source_type, page FROM chunks").fetchall()
    for q in questions:
        for p in q.get("expected", []):
            ok = any((p == "brochure" and t == "brochure") or
                     (p.startswith("brochure:p") and t == "brochure" and pg == int(p[10:])) or
                     (not p.startswith("brochure") and p in s) for s, t, pg in rows)
            if not ok:
                print(f"WARNING {q['id']}: expected pattern {p!r} matches no chunk in the DB")


def evaluate_one(q, retriever, full: bool) -> dict:
    history = [(h, "") for h in q.get("history", [])]
    out = {"id": q["id"], "category": q["category"], "question": q["question"],
           "out_of_scope": q.get("out_of_scope", False), "expected": q.get("expected", [])}

    raw = pipeline.run(retriever, q["question"], PRODUCT, history, use_planner=False, use_llm=False)
    planned = pipeline.run(retriever, q["question"], PRODUCT, history, use_llm=full)
    for name, res in (("raw", raw), ("planned", planned)):
        out[name] = {
            "rank": first_rank(res.hits, out["expected"]) if out["expected"] else None,
            "top_score": round(res.hits[0].score, 3) if res.hits else None,
            "max_score": round(max((h.score for h in res.hits), default=0), 3),
            "gate_score": round(res.gate_score, 3),
            "queries": res.queries,
            "hits": [{"score": round(h.score, 3), "via": h.via, "label": source_label(h.chunk),
                      "source": h.chunk.source, "page": h.chunk.page,
                      "expected": any(matches(h, p) for p in out["expected"])}
                     for h in res.hits],
        }
    out["gate_refused"] = not retriever.is_sufficient(planned.gate_score)
    if full:
        cited = {int(n) for n in re.findall(r"\[(\d+)\]", planned.answer)}
        valid = cited & set(range(1, len(planned.hits) + 1))
        out["answer"] = planned.answer
        out["seconds"] = round(planned.seconds, 1)
        out["refused"] = planned.refused_by_gate or is_refusal(planned.answer)
        out["has_citation"] = bool(valid)
        out["invalid_citations"] = sorted(cited - valid)
        out["cites_expected"] = any(out["planned"]["hits"][i - 1]["expected"] for i in valid)
    return out


def summarize(results, full: bool) -> list[str]:
    lines = []
    ins = [r for r in results if not r["out_of_scope"]]
    oos = [r for r in results if r["out_of_scope"]]

    def block(name):
        ranks = [r[name]["rank"] for r in ins]
        hit = sum(1 for x in ranks if x) / len(ranks)
        mrr = sum(1 / x for x in ranks if x) / len(ranks)
        return hit, mrr

    for name in ("raw", "planned"):
        hit, mrr = block(name)
        lines.append(f"{name:8s} retrieval: hit@{TOP_K} = {hit:.0%}  MRR = {mrr:.2f}  (n={len(ins)})")
    lines.append("")
    lines.append(f"score gate (MIN_SCORE={MIN_SCORE}): in-scope wrongly gated "
                 f"{sum(r['gate_refused'] for r in ins)}/{len(ins)}, "
                 f"out-of-scope gated {sum(r['gate_refused'] for r in oos)}/{len(oos)}")
    if full:
        lines.append(f"answers: out-of-scope refused {sum(r['refused'] for r in oos)}/{len(oos)}, "
                     f"in-scope wrongly refused {sum(r['refused'] for r in ins)}/{len(ins)}")
        answered = [r for r in ins if not r["refused"]]
        if answered:
            lines.append(f"answered in-scope: with a valid citation "
                         f"{sum(r['has_citation'] for r in answered)}/{len(answered)}, "
                         f"citing an expected source {sum(r['cites_expected'] for r in answered)}"
                         f"/{len(answered)}, invalid citation numbers "
                         f"{sum(bool(r['invalid_citations']) for r in answered)}")
        lines.append(f"avg seconds per answer: "
                     f"{sum(r['seconds'] for r in results) / len(results):.1f}")
    lines.append("")
    lines.append("by category (planned hit / raw hit):")
    for cat in dict.fromkeys(r["category"] for r in ins):
        rs = [r for r in ins if r["category"] == cat]
        p = sum(1 for r in rs if r["planned"]["rank"])
        w = sum(1 for r in rs if r["raw"]["rank"])
        lines.append(f"  {cat:20s} {p}/{len(rs)}  {w}/{len(rs)}")
    return lines


def write_markdown(path: Path, results, summary, full: bool) -> None:
    md = [f"# Evaluation report {path.stem}", "", "```", *summary, "```", ""]
    for r in results:
        p = r["planned"]
        status = ("OOS" if r["out_of_scope"] else
                  f"rank {p['rank']}" if p["rank"] else "MISS")
        md += [f"## {r['id']} [{r['category']}] {status}", "", f"**Q:** {r['question']}", "",
               "Queries: " + " / ".join(f"`{q}`" for q in p["queries"]), "",
               f"Gate score: {p.get('gate_score')}", "",
               "| # | score | via | expected | source |", "|---|---|---|---|---|"]
        md += [f"| {i} | {h['score']} | {h.get('via', 'vector')} | "
               f"{'yes' if h['expected'] else ''} | {h['label']} |"
               for i, h in enumerate(p["hits"], 1)]
        if full:
            md += ["", f"**Answer** ({r['seconds']} s, refused={r['refused']}, "
                       f"cites_expected={r['cites_expected']}):", "", r["answer"]]
        md.append("")
    path.write_text("\n".join(md), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--full", action="store_true", help="also generate answers")
    ap.add_argument("--only", help="comma-separated question ids")
    ap.add_argument("--no-hybrid", action="store_true", help="vector search only (baseline)")
    args = ap.parse_args()

    load_env()
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    if args.only:
        wanted = set(args.only.split(","))
        questions = [q for q in questions if q["id"] in wanted]
    store = PostgresStore()
    retriever = Retriever(store, PRODUCT, hybrid=not args.no_hybrid)
    print(f"retrieval mode: {'vector only' if args.no_hybrid else 'hybrid (vector + keyword)'}")
    validate(questions, store)

    results = []
    t0 = time.time()
    for n, q in enumerate(questions, 1):
        r = evaluate_one(q, retriever, args.full)
        results.append(r)
        p, w = r["planned"], r["raw"]
        flag = ("OOS gated" if r["gate_refused"] else "OOS passed gate") if r["out_of_scope"] \
            else f"planned rank={p['rank']} raw rank={w['rank']}"
        extra = f" refused={r['refused']} cites_expected={r['cites_expected']}" if args.full else ""
        print(f"[{n}/{len(questions)}] {r['id']:7s} max={p['max_score']:.3f} {flag}{extra}",
              flush=True)

    summary = summarize(results, args.full)
    print("\n" + "\n".join(summary))
    print(f"\ntotal time {time.time() - t0:.0f}s")

    out_dir = ROOT / "eval" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = (datetime.now().strftime("%Y%m%d-%H%M%S") + ("-full" if args.full else "-retrieval")
             + ("-vector" if args.no_hybrid else "-hybrid"))
    (out_dir / f"{stamp}.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    write_markdown(out_dir / f"{stamp}.md", results, summary, args.full)
    print(f"saved eval/results/{stamp}.json and .md")


if __name__ == "__main__":
    main()
