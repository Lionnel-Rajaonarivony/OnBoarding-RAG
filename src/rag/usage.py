"""Token accounting: how many tokens each step of the RAG consumes.

Counts come from Ollama itself (`prompt_eval_count`, `eval_count`), i.e. the exact numbers
of the models' own tokenizers. They include cached prompt prefixes, so they match what a
hosted API would bill for input. A different production model has a different tokenizer:
expect roughly +/-10-25 % on the same text.

Stages:
  embed_documents  ingestion: passages embedded (input only)
  embed_query      each search query embedded (input only)
  planner          query planner LLM call (input + output)
  answer           answer generation LLM call (input + output)

Usage:
    with usage.meter() as m:        # collects every call made in this thread/context
        ...                         # embeddings, planner, generation record automatically
    m.summary()                     # {"stages": {...}, "input_tokens": .., "output_tokens": .., "total_tokens": ..}
    usage.log_run("question", m, product=..., ...)   # append to data/logs/usage.jsonl
"""
import json
import threading
import time
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, field

from .config import ROOT

LOG_FILE = ROOT / "data" / "logs" / "usage.jsonl"
STAGES = ("embed_documents", "embed_query", "planner", "answer")
_current: ContextVar["Meter | None"] = ContextVar("usage_meter", default=None)
_log_lock = threading.Lock()


@dataclass
class StageUsage:
    model: str = ""
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0


@dataclass
class Meter:
    stages: dict[str, StageUsage] = field(default_factory=dict)

    def add(self, stage: str, model: str, input_tokens: int, output_tokens: int = 0) -> None:
        s = self.stages.setdefault(stage, StageUsage(model=model))
        s.model = model
        s.calls += 1
        s.input_tokens += int(input_tokens or 0)
        s.output_tokens += int(output_tokens or 0)

    def summary(self) -> dict:
        stages = {name: {"model": s.model, "calls": s.calls, "input_tokens": s.input_tokens,
                         "output_tokens": s.output_tokens}
                  for name, s in sorted(self.stages.items(), key=lambda kv: _order(kv[0]))}
        inp = sum(s.input_tokens for s in self.stages.values())
        out = sum(s.output_tokens for s in self.stages.values())
        return {"stages": stages, "input_tokens": inp, "output_tokens": out, "total_tokens": inp + out}


def _order(stage: str) -> int:
    return STAGES.index(stage) if stage in STAGES else len(STAGES)


def record(stage: str, model: str, input_tokens: int, output_tokens: int = 0) -> None:
    """Called by the model wrappers; a no-op when no meter is active."""
    m = _current.get()
    if m is not None:
        m.add(stage, model, input_tokens, output_tokens)


@contextmanager
def meter():
    """Collect usage for the enclosed calls. Nested meters share the outer one."""
    outer = _current.get()
    if outer is not None:
        yield outer
        return
    m = Meter()
    token = _current.set(m)
    try:
        yield m
    finally:
        _current.reset(token)


def log_run(kind: str, m: Meter, **fields) -> None:
    """Append one run (a question or an ingest) to data/logs/usage.jsonl."""
    row = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind, **fields, **m.summary()}
    try:
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with _log_lock, LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except OSError:
        pass                                     # accounting must never break an answer


def format_summary(s: dict) -> str:
    """One line for the CLI and logs: 'planner 1,203 in / 61 out · ... · total 3,455'."""
    parts = []
    for name, st in s["stages"].items():
        part = f"{name} {st['input_tokens']:,} in"
        if st["output_tokens"]:
            part += f" / {st['output_tokens']:,} out"
        parts.append(part)
    return " · ".join(parts + [f"total {s['total_tokens']:,} tokens"])
