"""Thin wrapper over Ollama embeddings."""
import numpy as np
import ollama

from . import usage
from .config import (DOC_PREFIX, EMBED_DIM, EMBED_KEEP_ALIVE, EMBED_MODEL, QUERY_EMBED_OPTIONS,
                     QUERY_PREFIX)

BATCH = 32


def _embed(texts: list[str], stage: str, options: dict | None = None) -> np.ndarray:
    out = []
    for i in range(0, len(texts), BATCH):
        res = ollama.embed(model=EMBED_MODEL, input=texts[i:i + BATCH], options=options,
                           keep_alive=EMBED_KEEP_ALIVE)
        out.extend(res["embeddings"])
        usage.record(stage, EMBED_MODEL, getattr(res, "prompt_eval_count", 0) or 0)
    arr = np.asarray(out, dtype=np.float32)
    assert arr.shape == (len(texts), EMBED_DIM), arr.shape
    return arr / np.linalg.norm(arr, axis=1, keepdims=True)   # unit length: dot == cosine


def embed_documents(texts: list[str], options: dict | None = None) -> np.ndarray:
    """options: QUERY_EMBED_OPTIONS to run on the CPU (the admin panel's jobs, so that indexing
    doesn't evict llama3.1 from the GPU while people ask questions)."""
    return _embed([DOC_PREFIX + t for t in texts], "embed_documents", options)


def embed_queries(texts: list[str]) -> np.ndarray:
    """All of a question's search queries in one call, on the CPU (see QUERY_EMBED_OPTIONS).
    CPU and GPU give the same vectors (cosine 0.99999)."""
    return _embed([QUERY_PREFIX + t for t in texts], "embed_query", QUERY_EMBED_OPTIONS)


def embed_query(text: str) -> np.ndarray:
    return embed_queries([text])[0]
