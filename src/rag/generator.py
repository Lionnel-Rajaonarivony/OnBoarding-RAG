"""Answer generation with the local LLM."""
import ollama

from . import usage
from .config import LLM_KEEP_ALIVE, LLM_MAX_ANSWER_TOKENS, LLM_MODEL, llm_options

TRUNCATED_NOTE = "\n\n*(The answer was cut off at the length limit.)*"


def generate(messages: list[dict]):
    """Yield the answer in pieces (streaming) so the CLI feels responsive.

    The last streamed part carries the token counts; they are recorded for usage.py.
    """
    stream = ollama.chat(
        model=LLM_MODEL, messages=messages, stream=True, keep_alive=LLM_KEEP_ALIVE,
        options=llm_options(temperature=0.1, num_predict=LLM_MAX_ANSWER_TOKENS),
    )
    for part in stream:
        done = getattr(part, "done", False)
        if done:
            usage.record("answer", LLM_MODEL, getattr(part, "prompt_eval_count", 0) or 0,
                         getattr(part, "eval_count", 0) or 0)
        yield part["message"]["content"]
        if done and getattr(part, "done_reason", "") == "length":
            yield TRUNCATED_NOTE


def warm_up() -> None:
    """Load llama3.1 with the answer's options, without generating anything, so the first
    question doesn't wait for the model to load. A chat with no messages only loads it."""
    ollama.chat(model=LLM_MODEL, messages=[], keep_alive=LLM_KEEP_ALIVE, options=llm_options())
