"""Answer generation with the local LLM."""
import ollama

from .config import LLM_MODEL, LLM_NUM_CTX


def generate(messages: list[dict]):
    """Yield the answer in pieces (streaming) so the CLI feels responsive."""
    stream = ollama.chat(
        model=LLM_MODEL, messages=messages, stream=True,
        options={"temperature": 0.1, "num_ctx": LLM_NUM_CTX},
    )
    for part in stream:
        yield part["message"]["content"]
