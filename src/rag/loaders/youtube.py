"""YouTube playlist loader: captions -> cleaned, time-stamped Documents.

- Playlist and per-video metadata via yt-dlp (no media download).
- Captions via youtube-transcript-api (English; auto-generated is accepted).
- Everything is cached on disk: re-runs make no network requests.
- A product glossary fixes systematic caption errors ("c class" -> "CCLAS").
- Each ~2-minute segment becomes one Document whose source URL carries the
  timestamp, so a citation opens the video at the right moment.
"""
import json
import re
import time
from pathlib import Path

from ..models import Document
from .report import Report

DELAY_SECONDS = 1.5
SEGMENT_CHARS = 1200          # ~2 minutes of speech
FILLERS = re.compile(r"\[(music|applause|laughter)\]|\b(uh+|um+|erm)\b[,.]?", re.I)


def _fmt(seconds: float) -> str:
    s = int(seconds)
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


def compile_glossary(glossary: dict[str, list[str]]) -> list[tuple[re.Pattern, str]]:
    """{"CCLAS": ["c class", ...]} -> ordered regex replacements (file order is kept)."""
    rules = []
    for canonical, variants in glossary.items():
        for v in sorted(variants, key=len, reverse=True):
            pat = r"\b" + r"[\s\-]*".join(map(re.escape, re.split(r"[\s\-]+", v))) + r"\b"
            rules.append((re.compile(pat, re.I), canonical))
    return rules


def clean(text: str, rules) -> str:
    text = FILLERS.sub(" ", text)
    for pat, repl in rules:
        text = pat.sub(repl, text)
    return re.sub(r"\s+", " ", text).strip()


# ------------------------------------------------------------------ fetching

def _throttle(state: dict) -> None:
    wait = DELAY_SECONDS - (time.monotonic() - state.get("last", 0.0))
    if wait > 0:
        time.sleep(wait)
    state["last"] = time.monotonic()


def fetch_video(video_id: str, cache_dir: Path, state: dict, languages: list[str]) -> dict | None:
    """Metadata + caption snippets for one video, from cache or network."""
    f = cache_dir / f"{video_id}.json"
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    import yt_dlp
    from youtube_transcript_api import YouTubeTranscriptApi

    url = f"https://www.youtube.com/watch?v={video_id}"
    _throttle(state)
    # metadata only; "no JS runtime" warnings concern media formats, which we never download
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": True}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=False)
    _throttle(state)
    tl = YouTubeTranscriptApi().list(video_id)
    tr = tl.find_transcript(languages)
    _throttle(state)
    snippets = [{"text": s.text, "start": s.start, "duration": s.duration} for s in tr.fetch()]
    data = {
        "id": video_id, "title": info.get("title"), "channel": info.get("channel"),
        "upload_date": info.get("upload_date"), "duration": info.get("duration"),
        "caption_language": tr.language_code, "caption_auto": tr.is_generated,
        "snippets": snippets,
    }
    cache_dir.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def playlist_ids(url: str, cache_dir: Path, refresh: bool = False) -> list[str]:
    """Unique video ids in playlist order (cached unless refresh)."""
    f = cache_dir / "playlist.json"
    if f.exists() and not refresh:
        return json.loads(f.read_text(encoding="utf-8"))
    import yt_dlp
    with yt_dlp.YoutubeDL({"extract_flat": True, "quiet": True, "skip_download": True}) as y:
        info = y.extract_info(url, download=False)
    ids = list(dict.fromkeys(e["id"] for e in info["entries"] if e.get("id")))
    cache_dir.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(ids), encoding="utf-8")
    return ids


# ---------------------------------------------------------------- segmenting

def segments(snippets: list[dict], target: int = SEGMENT_CHARS) -> list[list[dict]]:
    """Group caption snippets into ~target-char segments, one snippet of overlap."""
    out, cur, size = [], [], 0
    for s in snippets:
        cur.append(s)
        size += len(s["text"]) + 1
        if size >= target:
            out.append(cur)
            cur, size = cur[-1:], len(cur[-1]["text"]) + 1
    if len(cur) > 1 or (cur and not out):
        out.append(cur)
    return out


# -------------------------------------------------------------------- loader

def load_youtube(product: str, cfg: dict, cache_root: Path, glossary: dict | None = None,
                 refresh: bool = False, report: Report | None = None):
    """refresh re-reads the playlist only: captions of a published video don't change, and
    YouTube limits caption requests."""
    report = report or Report()
    cache_dir = cache_root / "youtube" / re.sub(r"\W+", "_", cfg["url"].split("list=")[-1])[:40]
    rules = compile_glossary(glossary or {})
    languages = cfg.get("languages", ["en", "en-US", "en-GB"])
    state: dict = {}
    ids = playlist_ids(cfg["url"], cache_dir, refresh)
    blocked = False
    left_out = 0
    for n, vid in enumerate(ids, 1):
        report.progress(n, len(ids))
        if blocked and not (cache_dir / f"{vid}.json").exists():
            left_out += 1
            continue                                      # don't keep hitting a rate limit
        try:
            v = fetch_video(vid, cache_dir, state, languages)
        except Exception as exc:                         # no captions, removed video, blocked...
            if "Blocked" in type(exc).__name__ or "not a bot" in str(exc):
                blocked = True
                left_out += 1
            else:
                report.problem(f"Video not read: https://www.youtube.com/watch?v={vid} "
                               f"({type(exc).__name__})")
            continue
        title = clean(v["title"] or vid, rules)
        year = (v.get("upload_date") or "")[:4]          # statements in videos can be dated
        published = f", published {year}" if year else ""
        for seg in segments(v["snippets"]):
            text = clean(" ".join(s["text"] for s in seg), rules)
            if len(text) < 80:
                continue
            start, end = seg[0]["start"], seg[-1]["start"] + seg[-1]["duration"]
            yield Document(
                product=product, source_type="video",
                source=f"https://www.youtube.com/watch?v={vid}&t={int(start)}s",
                doc_title=title, section_title=f"Video {_fmt(start)}-{_fmt(end)}{published}",
                text=text,
                extra={"video_id": vid, "start": start, "channel": v.get("channel"),
                       "upload_date": v.get("upload_date"), "caption_auto": v.get("caption_auto")},
            )
    if blocked:
        report.problem(f"YouTube is limiting requests: {left_out} of {len(ids)} videos were left "
                       "out. Update this source again in a few hours")
