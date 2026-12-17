"""Edge TTS synthesis with exact per-word timings, cached per sentence.

Edge TTS reports, for every word it speaks, the time it starts and how long it
lasts (WordBoundary events). These come from the speech engine itself, so they
are exact; no speech recognition is involved.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from . import audio

DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"
DEFAULT_RATE = "-4%"


@dataclass
class Word:
    text: str
    start: float  # seconds
    end: float


@dataclass
class Clip:
    samples: np.ndarray
    words: list[Word]


def _key(text: str, voice: str, rate: str, pitch: str) -> str:
    return hashlib.sha1(f"{voice}|{rate}|{pitch}|{text}".encode()).hexdigest()[:16]


async def _synth(text: str, voice: str, rate: str, pitch: str, mp3: Path) -> list[dict]:
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch,
                                boundary="WordBoundary", proxy=proxy)
    words, chunks = [], []
    async for ch in comm.stream():
        if ch["type"] == "audio":
            chunks.append(ch["data"])
        elif ch["type"] == "WordBoundary":
            s = ch["offset"] / 1e7
            words.append({"text": ch["text"], "start": s,
                          "end": s + ch["duration"] / 1e7})
    mp3.write_bytes(b"".join(chunks))
    return words


def synthesize(text: str, cache_dir: Path, voice: str = DEFAULT_VOICE,
               rate: str = DEFAULT_RATE, pitch: str = "+0Hz",
               retries: int = 4) -> Clip:
    """Synthesize one sentence/clause (cached on disk by content hash)."""
    cache_dir.mkdir(parents=True, exist_ok=True)
    k = _key(text, voice, rate, pitch)
    mp3, meta = cache_dir / f"{k}.mp3", cache_dir / f"{k}.json"
    if not (mp3.exists() and meta.exists()):
        last = None
        for attempt in range(retries):
            try:
                words = asyncio.run(_synth(text, voice, rate, pitch, mp3))
                meta.write_text(json.dumps({"text": text, "words": words}))
                break
            except Exception as e:  # network hiccups
                last = e
                asyncio.run(asyncio.sleep(2 ** attempt))
        else:
            raise RuntimeError(f"Edge TTS failed for {text!r}: {last}")
    words = [Word(**w) for w in json.loads(meta.read_text())["words"]]
    return Clip(audio.decode(mp3), words)
