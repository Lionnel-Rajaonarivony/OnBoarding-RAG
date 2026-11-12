"""Central settings. Everything tunable lives here."""
import os
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PRODUCTS_DIR = ROOT / "products"
CACHE_DIR = ROOT / "data" / "cache"

EMBED_MODEL = "nomic-embed-text"
LLM_MODEL = "llama3.1:8b"
EMBED_DIM = 768
# nomic-embed-text is trained with task prefixes; omitting them hurts quality.
DOC_PREFIX = "search_document: "
QUERY_PREFIX = "search_query: "

CHUNK_MAX_CHARS = 1500       # ~350 tokens
CHUNK_OVERLAP_CHARS = 150
CHUNK_MIN_CHARS = 80         # drop landing pages / title-only topics
CHUNKER_VERSION = "1"        # bump to force re-chunking + re-embedding everything

TOP_K = 6
HYBRID_SEARCH = True         # vector + keyword (Postgres full-text), fused with RRF
RRF_K = 60                   # standard Reciprocal Rank Fusion constant
KEYWORD_MAX_DF = 0.03        # keyword search only uses words found in <= 3% of chunks
KEYWORD_MIN_SIM = 0.70       # keyword-only hits (not found by vector search) need this cosine.
                             # Tuned with scripts/replay_retrieval.py on 29 questions: useful
                             # keyword-only hits had 0.74, 26 of 28 were noise, mostly < 0.70.
KEYWORD_WEIGHT = 1.0         # weight of the keyword list in the fusion (vector list = 1.0);
                             # 0.5 was tested and lost the identifier hits keywords exist for
MIN_SCORE = 0.71             # cosine; below this we don't call the LLM. Tuned on 14 queries
                             # (in-scope top-1: 0.75-0.86, out-of-scope: 0.55-0.67).
LLM_NUM_CTX = 8192           # Ollama's default is far smaller and silently truncates


def load_env() -> None:
    """Minimal .env reader (avoids a dependency). Does not override real env vars."""
    f = ROOT / ".env"
    if not f.exists():
        return
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def load_product(name: str) -> dict:
    return tomllib.loads((PRODUCTS_DIR / f"{name.lower()}.toml").read_text(encoding="utf-8"))
