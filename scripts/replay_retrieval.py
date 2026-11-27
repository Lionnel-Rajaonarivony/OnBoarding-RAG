"""Replay the queries of a saved evaluation run through retrieval variants.

No LLM is called, so comparing variants takes seconds instead of an hour.
Every variant gets exactly the same inputs: the raw question and the planner's
queries as saved in the run.

Usage: python scripts/replay_retrieval.py eval/results/<run>.json
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from evaluate import PRODUCT, first_rank, matches
from rag import embeddings
from rag.config import TOP_K, load_env
from rag.retriever import Retriever
from rag.store import PostgresStore

# same query -> same vector; cache so variants only cost database lookups
_vectors: dict[str, object] = {}
_embed_queries = embeddings.embed_queries


def _cached_embed_queries(texts: list[str]) -> list:
    todo = [t for t in texts if t not in _vectors]
    if todo:
        _vectors.update(zip(todo, _embed_queries(todo)))
    return [_vectors[t] for t in texts]


embeddings.embed_queries = _cached_embed_queries

VARIANTS = {          # name: (hybrid, keyword_min_sim, keyword_weight, primary_picks)
    "vector only":                (False, 0.0, 1.0, 1),
    "hybrid, no floor":           (True, 0.0, 1.0, 1),
    "hybrid, floor 0.70":         (True, 0.70, 1.0, 1),
    "floor, own question x2":     (True, 0.70, 1.0, 2),
    "floor, own question x3":     (True, 0.70, 1.0, 3),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("run", help="an eval/results/*.json file")
    args = ap.parse_args()
    load_env()
    runs = [r for r in json.loads(Path(args.run).read_text(encoding="utf-8"))
            if not r["out_of_scope"]]
    store = PostgresStore()

    ranks: dict[str, dict] = {}
    print(f"{'variant':26s} {'raw hit':>8s} {'MRR':>5s} {'planned':>8s} {'MRR':>5s} "
          f"{'kw-only noise':>14s}")
    for name, (hybrid, min_sim, weight, primary) in VARIANTS.items():
        ret = Retriever(store, PRODUCT, hybrid=hybrid)
        ret.keyword_min_sim, ret.keyword_weight, ret.primary_picks = min_sim, weight, primary
        row, noise = {}, 0
        for r in runs:
            for mode in ("raw", "planned"):
                hits, _ = ret.search_many(r[mode]["queries"], TOP_K)
                row[(r["id"], mode)] = first_rank(hits, r["expected"])
                noise += sum(1 for h in hits if h.via == "keyword"
                             and not any(matches(h, p) for p in r["expected"]))
        ranks[name] = row
        stats = []
        for mode in ("raw", "planned"):
            rs = [row[(r["id"], mode)] for r in runs]
            stats += [sum(1 for x in rs if x) / len(rs), sum(1 / x for x in rs if x) / len(rs)]
        print(f"{name:26s} {stats[0]:8.0%} {stats[1]:5.2f} {stats[2]:8.0%} {stats[3]:5.2f} "
              f"{noise:14d}")

    print("\nquestions whose rank differs between variants (rank of first expected chunk):")
    names = list(VARIANTS)
    print(f"  {'':16s}" + "".join(f"{i + 1:>4d}" for i in range(len(names))))
    for r in runs:
        for mode in ("raw", "planned"):
            vals = [ranks[n][(r["id"], mode)] for n in names]
            if len(set(vals)) > 1:
                print(f"  {r['id']:7s} {mode:8s}" + "".join(f"{v or '-':>4}" for v in vals))
    print("  columns: " + ", ".join(f"{i + 1}={n}" for i, n in enumerate(names)))


if __name__ == "__main__":
    main()
