"""Placeholder narration for animating before real narration exists.

Each word becomes a soft tone whose length depends on the word's length, at
roughly the pace of the channel voice. The timeline it produces has the same
scenes and cues as the real one, so scenes written against it keep working
when the real narration replaces it (cues move; animations follow).
"""
import numpy as np

from . import audio
from .script import normalize
from .tts import Clip, Word

SR = audio.SR


def synth(text: str) -> Clip:
    words = [w for w in text.split() if normalize(w)]
    parts, ws, t = [audio.silence(0.05)], [], 0.05
    for i, w in enumerate(words):
        n = len(normalize(w))
        d = 0.12 + 0.055 * n
        k = np.arange(int(d * SR))
        tone = 0.08 * np.sin(2 * np.pi * 220 * k / SR) * np.sin(np.pi * k / len(k))
        parts.append(tone.astype(np.float32)); ws.append(Word(w, t, t + d)); t += d
        if i < len(words) - 1:
            g = 0.22 if w.rstrip("\"')").endswith((",", ";", ":")) else 0.03
            parts.append(audio.silence(g)); t += g
    parts.append(audio.silence(0.05))
    return Clip(np.concatenate(parts), ws)
