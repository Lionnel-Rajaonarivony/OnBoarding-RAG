"""Question -> ranked chunks. Usable on its own, without the LLM.

Per query: vector search (meaning) + keyword search (exact rare words such as
identifiers and version numbers), fused with Reciprocal Rank Fusion.
Across queries (from the planner): round-robin merge.
"""
from .config import (HYBRID_SEARCH, KEYWORD_MAX_DF, KEYWORD_MIN_SIM, KEYWORD_WEIGHT,
                     MIN_SCORE, RRF_K, TOP_K)
from . import embeddings
from .store import PostgresStore, SearchHit

PER_SOURCE = 2      # at most this many chunks from the same page/doc
PRIMARY_PICKS = 1   # per merge round: positions taken from the user's own question's list
                    # (each planner query takes 1). 2 and 3 were tested with
                    # scripts/replay_retrieval.py: +1 question found, but lower MRR. Kept at 1.


class Retriever:
    def __init__(self, store: PostgresStore, product: str | None = None,
                 hybrid: bool = HYBRID_SEARCH):
        self.store = store
        self.product = product        # metadata filter; None = all products
        self.hybrid = hybrid
        self.keyword_min_sim = KEYWORD_MIN_SIM
        self.keyword_weight = KEYWORD_WEIGHT
        self.primary_picks = PRIMARY_PICKS

    # ------------------------------------------------------------ one query
    def search_one(self, query: str, n: int, v=None) -> tuple[list[SearchHit], float]:
        """Ranked hits for one query, plus its best pure-vector score (for the gate).
        v: the query's vector, when the caller already embedded it."""
        if v is None:
            v = embeddings.embed_query(query)
        vec = self.store.search(v, n, self.product)
        best_vector = vec[0].score if vec else 0.0
        if not self.hybrid:
            return vec, best_vector
        kw = self.store.keyword_search(query, v, n, self.product, KEYWORD_MAX_DF)
        # A chunk found ONLY by keywords must still be somewhat related in meaning:
        # sharing a rare word ("online", "register") is not enough on its own.
        in_vec = {h.chunk.chunk_id for h in vec}
        kw = [h for h in kw if h.chunk.chunk_id in in_vec or h.score >= self.keyword_min_sim]
        return rrf_fuse([vec, kw], n, [1.0, self.keyword_weight]), best_vector

    def search(self, question: str, k: int = TOP_K) -> list[SearchHit]:
        return self.search_many([question], k)[0]

    # ------------------------------------------------------- several queries
    def search_many(self, queries: list[str], k: int = TOP_K) -> tuple[list[SearchHit], float]:
        """Merge several queries round-robin (so one query can't crowd out the others).

        Returns (hits, gate_score). gate_score is the best vector similarity of the
        FIRST query only: the user's own (standalone) question. Planner-generated
        queries can drift towards the corpus and must not open the gate.
        """
        lists, gate_score = [], 0.0
        self.last_query_scores: dict[str, float] = {}       # best vector score per query
        unique = list(dict.fromkeys(queries))                 # de-duplicate, keep order
        vectors = embeddings.embed_queries(unique)            # one embedding call for all
        for i, (q, v) in enumerate(zip(unique, vectors)):
            hits, best = self.search_one(q, k * 2, v)
            lists.append(hits)
            self.last_query_scores[q] = best
            if i == 0:
                gate_score = best
        taken: set[str] = set()
        per_source: dict[tuple, int] = {}
        out: list[SearchHit] = []
        pos = [0] * len(lists)                 # next position to read in each list
        for _ in range(k * 2):
            for i, hits in enumerate(lists):
                for _ in range(self.primary_picks if i == 0 else 1):
                    if pos[i] >= len(hits) or len(out) == k:
                        break
                    hit = hits[pos[i]]
                    pos[i] += 1
                    key = (hit.chunk.source, hit.chunk.page)
                    if hit.chunk.chunk_id in taken or per_source.get(key, 0) >= PER_SOURCE:
                        continue
                    taken.add(hit.chunk.chunk_id)
                    per_source[key] = per_source.get(key, 0) + 1
                    out.append(hit)
        return out, gate_score

    @staticmethod
    def is_sufficient(gate_score: float) -> bool:
        """Cheap guard: refuse when the user's question matches nothing well."""
        return gate_score >= MIN_SCORE


def rrf_fuse(ranked_lists: list[list[SearchHit]], n: int,
             weights: list[float] | None = None) -> list[SearchHit]:
    """Reciprocal Rank Fusion: score = sum over lists of weight / (RRF_K + rank)."""
    weights = weights or [1.0] * len(ranked_lists)
    fused: dict[str, float] = {}
    hits: dict[str, SearchHit] = {}
    vias: dict[str, set] = {}
    for lst, w in zip(ranked_lists, weights):
        for rank, h in enumerate(lst, 1):
            cid = h.chunk.chunk_id
            fused[cid] = fused.get(cid, 0.0) + w / (RRF_K + rank)
            hits.setdefault(cid, h)
            vias.setdefault(cid, set()).add(h.via)
    order = sorted(fused, key=lambda c: -fused[c])[:n]
    return [SearchHit(hits[c].score, hits[c].chunk, "+".join(sorted(vias[c], reverse=True)))
            for c in order]
