"""Answer generation with the local LLM."""
import ollama

from . import usage
from .config import LLM_MODEL, LLM_NUM_CTX


def generate(messages: list[dict]):
    """Yield the answer in pieces (streaming) so the CLI feels responsive.

    The last streamed part carries the token counts; they are recorded for usage.py.
    """
    stream = ollama.chat(
        model=LLM_MODEL, messages=messages, stream=True,
        options={"temperature": 0.1, "num_ctx": LLM_NUM_CTX},
    )
    for part in stream:
        if getattr(part, "done", False):
            usage.record("answer", LLM_MODEL, getattr(part, "prompt_eval_count", 0) or 0,
                         getattr(part, "eval_count", 0) or 0)
        yield part["message"]["content"]
