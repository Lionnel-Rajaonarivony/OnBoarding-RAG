"""Question -> ranked chunks. Usable on its own, without the LLM."""
from .config import MIN_SCORE, TOP_K
from .embeddings import embed_query
from .store import PostgresStore, SearchHit

PER_SOURCE = 2      # at most this many chunks from the same page/doc


class Retriever:
    def __init__(self, store: PostgresStore, product: str | None = None):
        self.store = store
        self.product = product        # metadata filter; None = all products

    def search(self, question: str, k: int = TOP_K) -> list[SearchHit]:
        return self.search_many([question], k)

    def search_many(self, queries: list[str], k: int = TOP_K) -> list[SearchHit]:
        """Run several queries and merge their results round-robin.

        Round-robin (each query gets its turn at its best remaining hit) stops one
        blurry, high-scoring query from crowding out the focused sub-queries.
        A page can contribute at most PER_SOURCE chunks.
        """
        lists = [self.store.search(embed_query(q), k * 2, self.product)
                 for q in dict.fromkeys(queries)]               # de-duplicate, keep order
        taken: set[str] = set()
        per_source: dict[tuple, int] = {}
        out: list[SearchHit] = []
        for rank in range(k * 2):
            for hits in lists:
                if rank >= len(hits) or len(out) == k:
                    continue
                hit = hits[rank]
                key = (hit.chunk.source, hit.chunk.page)
                if hit.chunk.chunk_id in taken or per_source.get(key, 0) >= PER_SOURCE:
                    continue
                taken.add(hit.chunk.chunk_id)
                per_source[key] = per_source.get(key, 0) + 1
                out.append(hit)
        return out

    @staticmethod
    def is_sufficient(hits: list[SearchHit]) -> bool:
        """Cheap guard: refuse to answer when even the best chunk is a weak match."""
        return bool(hits) and max(h.score for h in hits) >= MIN_SCORE
