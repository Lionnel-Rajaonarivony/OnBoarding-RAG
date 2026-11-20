"""Thin wrapper over Ollama embeddings."""
import numpy as np
import ollama

from . import usage
from .config import DOC_PREFIX, EMBED_DIM, EMBED_MODEL, QUERY_PREFIX

BATCH = 32


def _embed(texts: list[str], stage: str) -> np.ndarray:
    out = []
    for i in range(0, len(texts), BATCH):
        res = ollama.embed(model=EMBED_MODEL, input=texts[i:i + BATCH])
        out.extend(res["embeddings"])
        usage.record(stage, EMBED_MODEL, getattr(res, "prompt_eval_count", 0) or 0)
    arr = np.asarray(out, dtype=np.float32)
    assert arr.shape == (len(texts), EMBED_DIM), arr.shape
    return arr / np.linalg.norm(arr, axis=1, keepdims=True)   # unit length: dot == cosine


def embed_documents(texts: list[str]) -> np.ndarray:
    return _embed([DOC_PREFIX + t for t in texts], "embed_documents")


def embed_query(text: str) -> np.ndarray:
    return _embed([QUERY_PREFIX + text], "embed_query")[0]
