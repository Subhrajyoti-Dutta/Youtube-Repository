"""Small audio helpers (mono float32 at a fixed sample rate)."""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

SR = 24000  # Edge TTS native rate


def decode(path: str | Path, sr: int = SR) -> np.ndarray:
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
         "-ar", str(sr), "-"], check=True, capture_output=True).stdout
    return np.frombuffer(out, dtype=np.float32).copy()


def write_wav(path: str | Path, x: np.ndarray, sr: int = SR) -> None:
    import soundfile as sf
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.clip(x, -1, 1), sr, subtype="PCM_16")


def silence(seconds: float, sr: int = SR) -> np.ndarray:
    return np.zeros(int(round(seconds * sr)), dtype=np.float32)


def rms_db(x: np.ndarray, sr: int = SR, hop: float = 0.005, win: float = 0.02
           ) -> np.ndarray:
    """Frame RMS in dB relative to full scale, one value per `hop` seconds."""
    h, w = int(hop * sr), int(win * sr)
    if len(x) < w:
        x = np.pad(x, (0, w - len(x)))
    n = 1 + (len(x) - w) // h
    idx = np.arange(w)[None, :] + h * np.arange(n)[:, None]
    r = np.sqrt(np.mean(x[idx] ** 2, axis=1) + 1e-12)
    return 20 * np.log10(r)


def trim(x: np.ndarray, sr: int = SR, floor_db: float = -50, pad: float = 0.01
         ) -> tuple[np.ndarray, int]:
    """Trim leading/trailing silence. Returns (audio, samples removed at start)."""
    db = rms_db(x, sr)
    loud = np.where(db > floor_db)[0]
    if not len(loud):
        return x[:0], 0
    hop = int(0.005 * sr)
    a = max(0, loud[0] * hop - int(pad * sr))
    b = min(len(x), (loud[-1] + 4) * hop + int(pad * sr))
    return x[a:b], a


def fade_edges(x: np.ndarray, sr: int = SR, ms: float = 8) -> np.ndarray:
    n = min(len(x) // 2, int(sr * ms / 1000))
    if n > 0:
        r = np.linspace(0, 1, n, dtype=np.float32)
        x = x.copy()
        x[:n] *= r
        x[-n:] *= r[::-1]
    return x
