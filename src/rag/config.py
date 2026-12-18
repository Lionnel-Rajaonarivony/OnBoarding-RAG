"""Central settings. Everything tunable lives here."""
import os
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PRODUCTS_DIR = ROOT / "products"
CACHE_DIR = ROOT / "data" / "cache"
UPLOADS_DIR = ROOT / "data" / "uploads"     # PDFs added in the admin panel
MAX_UPLOAD_MB = 100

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
# GPU layers for llama3.1:8b (33 in all; the rest run on the CPU). Ollama's own estimate puts
# only 11 on the dev laptop's 4 GB Quadro T1000, leaving ~1 GB of VRAM unused; 19 fills the card
# (3.8 of 4 GB) and generates ~50% faster: 3.2-4.0 -> 4.6-6.1 tokens/s, measured 2026-11-27.
# Override in .env with LLM_NUM_GPU=<n>, or LLM_NUM_GPU=auto to let Ollama decide (other machines).
# Too high never fails: Windows spills the extra layers into shared memory and answers just get
# slower (all 33 layers: 4.5 tokens/s). If answers slow down while other apps use the GPU, lower it.
LLM_NUM_GPU = 19
LLM_KEEP_ALIVE = "30m"       # keep llama3.1 loaded between questions; Ollama's default (5 min)
                             # made the first question after a pause wait ~7-10 s for a reload
LLM_MAX_ANSWER_TOKENS = 2048 # hard cap on one answer: ~1,500 words, more than the prompt asks for;
                             # stops a runaway answer from overflowing the context window
# Query embeddings run on the CPU (~30 ms per query): on the GPU the embedding model takes VRAM
# that llama3.1's layers need, and loading it onto a full card evicts llama3.1 (a ~10 s reload).
# Ingestion keeps the GPU (no LLM runs then, and it embeds a million tokens).
QUERY_EMBED_OPTIONS = {"num_gpu": 0}
EMBED_KEEP_ALIVE = "30m"

# Saved conversations (src/rag/conversations.py): context given to the planner for a follow-up.
HISTORY_TURNS = 4            # earlier question/answer pairs read from the conversation
HISTORY_ANSWER_CHARS = 2000  # of each earlier answer (the planner itself reads only the first 300)


def llm_options(**extra) -> dict:
    """Ollama options for every llama3.1 call. The planner and the answer must share the load
    options (num_ctx, num_gpu): a call with different ones makes Ollama reload the model."""
    opts = {"num_ctx": LLM_NUM_CTX}
    gpu = os.environ.get("LLM_NUM_GPU", "").strip().lower() or str(LLM_NUM_GPU)
    if gpu not in ("auto", "none"):
        opts["num_gpu"] = int(gpu)
    return {**opts, **extra}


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
    cfg = tomllib.loads((PRODUCTS_DIR / f"{name.lower()}.toml").read_text(encoding="utf-8"))
    cfg.setdefault("sources", [])              # a product just created in the admin panel has none
    return cfg
