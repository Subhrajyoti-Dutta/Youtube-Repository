"""A deterministic stand-in for Edge TTS used by tests (no network)."""
import numpy as np

from mathvid import audio
from mathvid.script import normalize
from mathvid.tts import Clip, Word

SR = audio.SR


def burst(seconds, seed):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    env = np.sin(np.linspace(0, np.pi, n)) ** 0.3
    return (0.3 * rng.standard_normal(n) * env).astype(np.float32)


def make(text, gaps=None, dips=None, word_len=0.25):
    """Speak each word as a noise burst. gaps[i] = silence after word i
    (default: 0.03 s, or 0.2 s after a comma). dips[i]=True puts a quiet
    10 ms dip instead of silence (a coarticulated but cuttable boundary)."""
    raw = text.split()
    words = [w for w in raw if normalize(w)]
    gaps, dips = gaps or {}, dips or {}
    parts, ws, t = [audio.silence(0.1)], [], 0.1
    for i, w in enumerate(words):
        b = burst(word_len, i + len(text))
        parts.append(b); ws.append(Word(w.strip(",.;:"), t, t + word_len)); t += word_len
        if i < len(words) - 1:
            g = gaps.get(i, 0.2 if w.endswith(",") else 0.03)
            if dips.get(i):
                parts.append(np.full(int(0.01 * SR), 1e-5, np.float32)); t += 0.01
            elif g > 0:
                parts.append(audio.silence(g)); t += g
    parts.append(audio.silence(0.1))
    return Clip(np.concatenate(parts), ws)
