"""Verify pgvector search == brute-force numpy search, and time both."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from rag.config import load_env
from rag.embeddings import embed_query
from rag.store import PostgresStore

QUERIES = [
    "What is CCLAS used for?", "How do I change my password?", "How do I register samples?",
    "What did Rio Tinto achieve with CCLAS?", "What is SPC and how are SPC sessions managed?",
    "How does CCLAS integrate with instruments?", "clsBOLabmaint", "STJOBAUDIT table",
    "What is the capital of France?", "mobile app offline sample tracking",
]
K = 8

load_env()
store = PostgresStore()
store.init_schema()
bad = 0
t_pg = t_np = 0.0
for q in QUERIES:
    v = embed_query(q)
    t = time.perf_counter(); a = store.search(v, K, "CCLAS"); t_pg += time.perf_counter() - t
    t = time.perf_counter(); b = store.search_numpy(v, K, "CCLAS"); t_np += time.perf_counter() - t
    same_ids = [h.chunk.chunk_id for h in a] == [h.chunk.chunk_id for h in b]
    max_diff = max(abs(x.score - y.score) for x, y in zip(a, b))
    overlap = len({h.chunk.chunk_id for h in a} & {h.chunk.chunk_id for h in b})
    print(f"{'OK ' if same_ids else 'DIFF'} overlap={overlap}/{K} max_score_diff={max_diff:.1e}  {q}")
    bad += not same_ids
print(f"\nmismatching queries: {bad}/{len(QUERIES)}")
print(f"avg time: pgvector {t_pg / len(QUERIES) * 1000:.1f} ms, "
      f"numpy {t_np / len(QUERIES) * 1000:.1f} ms (numpy includes loading all vectors)")
print("product filter, unknown product ->", len(store.search(embed_query("x"), K, "NOPE")), "hits")
