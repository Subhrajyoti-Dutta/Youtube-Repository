"""Voice consistency check: flags sentences whose voice jumps away from the rest.

A multilingual TTS voice can decide on its own that one sentence is in another
language and read it with a different accent. That shows up as a jump in pitch
(median and spread) and in speaking rate. This compares every narrated
sentence with the whole video (robust z-scores, no speech recognition).
"""
from __future__ import annotations

import numpy as np

from . import audio

FRAME = 0.04       # seconds per pitch frame
FMIN, FMAX = 60.0, 300.0
Z_LIMIT = 3.5      # robust z-score that counts as a jump


def pitch_track(x: np.ndarray, sr: int = audio.SR) -> np.ndarray:
    """F0 per voiced frame (Hz), by normalized autocorrelation."""
    n = int(FRAME * sr)
    lo, hi = int(sr / FMAX), int(sr / FMIN)
    rms_all = np.sqrt(np.mean(x ** 2)) + 1e-9
    out = []
    for i in range(0, len(x) - 2 * n, n):
        f = x[i:i + 2 * n].astype(np.float64)
        if np.sqrt(np.mean(f ** 2)) < 0.3 * rms_all:
            continue
        f = f - f.mean()
        ac = np.correlate(f, f, "full")[len(f) - 1:]
        if ac[0] <= 0:
            continue
        ac = ac / ac[0]
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.5:
            out.append(sr / k)
    return np.array(out)


def _mel_bank(sr: int, nfft: int, n: int = 30) -> np.ndarray:
    mel = lambda f: 2595 * np.log10(1 + f / 700)
    imel = lambda m: 700 * (10 ** (m / 2595) - 1)
    pts = imel(np.linspace(mel(80), mel(min(7600, sr / 2)), n + 2))
    bins = np.floor((nfft + 1) * pts / sr).astype(int)
    fb = np.zeros((n, nfft // 2 + 1))
    for i in range(n):
        a, b, c = bins[i], bins[i + 1], bins[i + 2]
        fb[i, a:b] = (np.arange(a, b) - a) / max(b - a, 1)
        fb[i, b:c] = (c - np.arange(b, c)) / max(c - b, 1)
    return fb


def timbre(x: np.ndarray, sr: int = audio.SR) -> np.ndarray:
    """Mean cepstrum (MFCC 1..12) of the voiced frames: the colour of the voice
    and its accent, independent of loudness."""
    nfft = 1024
    hop = 256
    fr = np.lib.stride_tricks.sliding_window_view(x.astype(np.float64), nfft)[::hop]
    e = np.sqrt((fr ** 2).mean(1))
    fr = fr[e > 0.3 * e.mean()] * np.hanning(nfft)
    spec = np.abs(np.fft.rfft(fr, axis=1)) ** 2
    logmel = np.log(spec @ _mel_bank(sr, nfft).T + 1e-10)
    n = logmel.shape[1]
    dct = np.cos(np.pi / n * (np.arange(n) + 0.5)[None, :] * np.arange(1, 13)[:, None])
    return (logmel @ dct.T).mean(0)


def stats(x: np.ndarray, n_words: int, sr: int = audio.SR) -> dict:
    f0 = pitch_track(x, sr)
    dur = len(x) / sr
    if len(f0) < 5:
        return {"f0": float("nan"), "spread": float("nan"), "rate": n_words / max(dur, 1e-3)}
    semis = 12 * np.log2(f0 / np.median(f0))
    return {"f0": float(np.median(f0)),
            "spread": float(np.percentile(semis, 90) - np.percentile(semis, 10)),
            "rate": n_words / max(dur, 1e-3)}


MIN_WORDS = 6      # short sentences ("Here's an idea.") naturally rise in pitch


def outliers(rows: list[dict], z_limit: float = Z_LIMIT, min_signs: int = 2) -> list[tuple[dict, str]]:
    """rows: dicts with f0, spread, rate, timbre, words. Returns (row, why) for
    sentences where at least `min_signs` of the measures jump at once (a
    question alone raises the pitch; a different accent changes several)."""
    flags = _single(rows, z_limit)
    by = {}
    for r, why in flags:
        by.setdefault(id(r), (r, []))[1].append(why)
    return [(r, "; ".join(w)) for r, w in by.values() if len(w) >= min_signs]


def _single(rows: list[dict], z_limit: float) -> list[tuple[dict, str]]:
    rows = [r for r in rows if r.get("words", MIN_WORDS) >= MIN_WORDS]
    flagged = []
    if rows and "timbre" in rows[0]:
        t = np.array([r["timbre"] for r in rows], float)
        med = np.median(t, 0)
        mad = np.median(np.abs(t - med), 0) * 1.4826 + 1e-9
        d = np.sqrt((((t - med) / mad) ** 2).mean(1))      # rms z over the 12 coefficients
        dm = np.median(d)
        dmad = np.median(np.abs(d - dm)) * 1.4826 + 1e-9
        for r, val in zip(rows, d):
            r["timbre_z"] = float((val - dm) / dmad)
            if (val - dm) / dmad > z_limit:
                flagged.append((r, f"voice colour {(val - dm) / dmad:.1f} away from the rest"))
    for key, unit in (("f0", "Hz"), ("spread", "semitones"), ("rate", "words/s")):
        v = np.array([r[key] for r in rows], float)
        ok = np.isfinite(v)
        med = np.median(v[ok])
        mad = np.median(np.abs(v[ok] - med)) * 1.4826 + 1e-9
        for r, val in zip(rows, v):
            if key == "f0" and r.get("text", "").rstrip().endswith("?"):
                continue   # a question is meant to rise
            if np.isfinite(val) and abs(val - med) / mad > z_limit:
                flagged.append((r, f"{key} {val:.1f} {unit} vs typical {med:.1f}"))
    return flagged
