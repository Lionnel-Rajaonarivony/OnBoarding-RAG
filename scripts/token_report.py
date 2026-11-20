"""Token consumption report, to size and choose the production models.

Reads data/logs/usage.jsonl (written by every question and every ingest run) and prints:
  - per answered question: tokens per stage (mean, median, p90, max), single vs multi-product
  - per question refused by the gate (cheap: no answer generated)
  - ingestion: embedding tokens of the whole corpus (needs --corpus once) and of ingest runs
  - projections for a given traffic, and costs if you pass prices

Usage:
  python -I scripts/token_report.py                         # report from the log
  python -I scripts/token_report.py --corpus                # first count the whole corpus exactly (~20 min, GPU)
  python -I scripts/token_report.py --questions-per-day 200 --price-in 3 --price-out 15 --price-embed 0.02
        (prices in your currency per 1 million tokens; look up the candidate model's current prices)

Counts use the local models' tokenizers (llama3.1, nomic-embed-text). Another model's
tokenizer gives roughly +/-10-25 % on the same text.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag.config import DOC_PREFIX, EMBED_MODEL, load_env   # noqa: E402
from rag.usage import LOG_FILE                              # noqa: E402

CORPUS_FILE = LOG_FILE.parent / "corpus_tokens.json"
STAGES = ["embed_query", "planner", "answer"]


def load_rows() -> list[dict]:
    if not LOG_FILE.exists():
        return []
    rows = []
    for line in LOG_FILE.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return rows


def stats(values: list[int]) -> str:
    if not values:
        return "-"
    v = sorted(values)
    p90 = v[min(len(v) - 1, int(round(0.9 * (len(v) - 1))))]
    return f"{statistics.mean(v):8,.0f} {statistics.median(v):8,.0f} {p90:8,} {v[-1]:8,}"


def stage_tokens(row: dict, stage: str, kind: str) -> int:
    return row.get("stages", {}).get(stage, {}).get(kind, 0)


def report_questions(rows: list[dict]) -> dict:
    """Prints the tables; returns the mean tokens of an answered question (for projections)."""
    full = [r for r in rows if r.get("kind") == "question" and r.get("use_llm")]
    answered = [r for r in full if not r.get("refused_by_gate") and stage_tokens(r, "answer", "input_tokens")]
    refused = [r for r in full if r.get("refused_by_gate")]
    print(f"\n=== Questions with an answer step: {len(answered)} answered, {len(refused)} refused by the gate")
    if not answered:
        print("No answered question logged yet: ask a few (UI, API or scripts/ask.py) and re-run.")
        return {}
    groups = {"all answered": answered,
              "single product": [r for r in answered if len(r.get("products", [])) <= 1],
              "multi-product": [r for r in answered if len(r.get("products", [])) > 1]}
    head = f"{'':34} {'mean':>8} {'median':>8} {'p90':>8} {'max':>8}"
    for name, grp in groups.items():
        if not grp:
            continue
        print(f"\n-- {name} ({len(grp)} questions)\n{head}")
        for st in STAGES:
            print(f"  {st + ' input':32} {stats([stage_tokens(r, st, 'input_tokens') for r in grp])}")
            if st != "embed_query":
                print(f"  {st + ' output':32} {stats([stage_tokens(r, st, 'output_tokens') for r in grp])}")
        print(f"  {'LLM input (planner + answer)':32} {stats([stage_tokens(r, 'planner', 'input_tokens') + stage_tokens(r, 'answer', 'input_tokens') for r in grp])}")
        print(f"  {'LLM output (planner + answer)':32} {stats([stage_tokens(r, 'planner', 'output_tokens') + stage_tokens(r, 'answer', 'output_tokens') for r in grp])}")
        print(f"  {'total per question':32} {stats([r.get('total_tokens', 0) for r in grp])}")
        print(f"  {'seconds per question':32} {stats([int(r.get('seconds', 0)) for r in grp])}")
    if refused:
        print(f"\n-- refused by the gate ({len(refused)} questions): no answer generated\n{head}")
        print(f"  {'total per question':32} {stats([r.get('total_tokens', 0) for r in refused])}")
    mean = lambda f: statistics.mean(f(r) for r in answered)   # noqa: E731
    return {"llm_in": mean(lambda r: stage_tokens(r, "planner", "input_tokens") + stage_tokens(r, "answer", "input_tokens")),
            "llm_out": mean(lambda r: stage_tokens(r, "planner", "output_tokens") + stage_tokens(r, "answer", "output_tokens")),
            "embed": mean(lambda r: stage_tokens(r, "embed_query", "input_tokens")),
            "max_prompt": max(stage_tokens(r, "answer", "input_tokens") for r in answered)}


def count_corpus() -> None:
    """Exact embedding tokens of every stored passage (as ingestion would send them)."""
    import ollama
    from rag.store import PostgresStore
    load_env()
    rows = PostgresStore().conn.execute(
        "SELECT product, source_type, text FROM chunks ORDER BY product, chunk_id").fetchall()
    totals: dict[str, dict] = {}
    t0 = time.time()
    for i in range(0, len(rows), 32):
        batch = rows[i:i + 32]
        # one call per passage: the count is per call, and we want it per product / type
        for product, stype, text in batch:
            res = ollama.embed(model=EMBED_MODEL, input=[DOC_PREFIX + text])
            t = totals.setdefault(product, {"chunks": 0, "tokens": 0, "by_type": {}})
            t["chunks"] += 1
            t["tokens"] += res.prompt_eval_count or 0
            t["by_type"][stype] = t["by_type"].get(stype, 0) + (res.prompt_eval_count or 0)
        if (i // 32) % 20 == 0:
            print(f"  {i + len(batch):,}/{len(rows):,} passages ({time.time() - t0:.0f}s)", flush=True)
    out = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "model": EMBED_MODEL, "products": totals}
    CORPUS_FILE.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"corpus counted in {time.time() - t0:.0f}s -> {CORPUS_FILE}")


def report_ingestion(rows: list[dict]) -> int:
    print("\n=== Ingestion (embedding tokens)")
    total = 0
    if CORPUS_FILE.exists():
        c = json.loads(CORPUS_FILE.read_text(encoding="utf-8"))
        print(f"Whole corpus as stored ({c['model']}, counted {c['ts']}):")
        print(f"  {'product':12} {'chunks':>8} {'tokens':>12} {'per chunk':>10}   by source type")
        for p, t in c["products"].items():
            total += t["tokens"]
            types = ", ".join(f"{k} {v:,}" for k, v in t["by_type"].items())
            print(f"  {p:12} {t['chunks']:8,} {t['tokens']:12,} {t['tokens'] / t['chunks']:10,.0f}   {types}")
        print(f"  {'TOTAL':12} {sum(t['chunks'] for t in c['products'].values()):8,} {total:12,}")
        print("  A full re-ingestion embeds this once; incremental runs embed only new or changed pages.")
    else:
        print("  Whole corpus not counted yet: run with --corpus once.")
    runs = [r for r in rows if r.get("kind") == "ingest"]
    if runs:
        print("\nIngest runs logged:")
        for r in runs[-10:]:
            print(f"  {r['ts']} {r.get('product', ''):12} chunks_written {r.get('chunks_written', 0):6,} "
                  f"tokens {r.get('total_tokens', 0):10,}")
    return total


def projections(q: dict, corpus: int, per_day: int, p_in, p_out, p_emb) -> None:
    if not q:
        return
    month = per_day * 30
    llm_in, llm_out, emb = q["llm_in"] * month, q["llm_out"] * month, q["embed"] * month
    print(f"\n=== Projection: {per_day} answered questions/day = {month:,}/month")
    print(f"  LLM input   {llm_in:14,.0f} tokens/month   (mean {q['llm_in']:,.0f} per question)")
    print(f"  LLM output  {llm_out:14,.0f} tokens/month   (mean {q['llm_out']:,.0f} per question)")
    print(f"  embeddings  {emb:14,.0f} tokens/month   (+ {corpus:,} once for a full corpus ingest)")
    print(f"  largest answer prompt seen: {q['max_prompt']:,} tokens -> the model needs a context "
          f"window comfortably above this (8k is enough today; history and k raise it)")
    if p_in is not None and p_out is not None:
        cost = llm_in / 1e6 * p_in + llm_out / 1e6 * p_out + (emb / 1e6 * p_emb if p_emb else 0)
        once = corpus / 1e6 * p_emb if p_emb else 0
        print(f"  cost/month ~ {cost:,.2f}  (+ {once:,.2f} once for the corpus)  "
              f"at {p_in}/{p_out} per 1M in/out" + (f", embeddings {p_emb}/1M" if p_emb else ""))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--corpus", action="store_true", help="count the whole corpus first (slow)")
    ap.add_argument("--questions-per-day", type=int, default=100)
    ap.add_argument("--price-in", type=float, help="LLM price per 1M input tokens")
    ap.add_argument("--price-out", type=float, help="LLM price per 1M output tokens")
    ap.add_argument("--price-embed", type=float, help="embedding price per 1M tokens")
    a = ap.parse_args()
    if a.corpus:
        count_corpus()
    rows = load_rows()
    q = report_questions(rows)
    corpus = report_ingestion(rows)
    projections(q, corpus, a.questions_per_day, a.price_in, a.price_out, a.price_embed)


if __name__ == "__main__":
    main()
