"""Background music bed: track order, ducking under the narrator, final mix.

Rules (owner, 2026-12-17; see shared/style/AUDIO.md):
* The intro opens with the most "curious" track (`intro` in video.toml); the
  other tracks follow in a shuffled order fixed by `seed` (reproducible).
  Tracks crossfade; the list loops if the video is longer.
* While the narrator speaks, the music sits far below the voice.
* Only a long silence (`swell_min_gap`, default 2.5 s) lets the music rise
  to 125 % of its normal level; it waits a moment, rises gently and is back
  down just before the next word. Shorter pauses (sentence ends, the 1-1.5 s
  "absorb" pauses) leave the music still at its ducked level (owner: short
  swells are jarring).
* Speech times come from the TTS word timings in build/timeline.json, the
  same exact timings used for sync and subtitles (no guessing from audio).

Each track is loudness-matched first, so every track sits at the same level.
The final mix is normalized to about -14 LUFS with peaks below -1 dBFS.
"""
from __future__ import annotations

import json
import random
import re
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .project import SHARED, Video

SR = 48_000


@dataclass
class MusicConfig:
    tracks: list[str]                 # file names in shared/music/
    intro: str                        # track that opens the video
    seed: int = 7
    crossfade: float = 3.0
    base_below_speech: float = 10.0   # LU: normal music level below the voice
    duck_below_speech: float = 20.0   # LU: music level while the voice speaks
    gap_gain: float = 1.25            # amplitude factor in long silences (125 %)
    swell_min_gap: float = 2.5        # only silences this long make the music swell
    merge: float = 0.6                # word gaps shorter than this are speech
    swell_delay: float = 0.4          # wait this long after the last word
    ramp_up: float = 0.8              # cosine rise
    swell_hold_min: float = 0.5       # no swell unless it can hold this long at the top
    fall_start: float = 0.6           # start falling this long before the next word
    ramp_down: float = 0.5            # cosine fall (back down 0.1 s before the word)
    fade_in: float = 2.0
    fade_out: float = 3.0
    target_lufs: float = -14.0
    ceiling: float = 0.8              # sample peak ceiling (-1.9 dBFS; true peak stays under -1 dBTP after AAC)
    folder: Path = field(default_factory=lambda: SHARED / "music")
    # Per-track fixes (owner, 2026-12-19): an extra loudness factor on top of
    # the loudness match ("cylinder_02.ogg" = 2.0 is twice as loud), and a
    # cut point in seconds for tracks with a long silent tail.
    gain: dict = field(default_factory=dict)
    clip: dict = field(default_factory=dict)


def load_config(video: Video) -> MusicConfig | None:
    import tomllib
    cfg = tomllib.loads((video.dir / "video.toml").read_text()).get("music")
    if not cfg or not cfg.get("enabled", True):
        return None
    keys = MusicConfig.__dataclass_fields__
    return MusicConfig(**{k: v for k, v in cfg.items() if k in keys and k != "folder"})


def order(cfg: MusicConfig) -> list[str]:
    rest = [t for t in cfg.tracks if t != cfg.intro]
    random.Random(cfg.seed).shuffle(rest)
    return [cfg.intro] + rest


# --- loudness (ffmpeg's EBU R128 meter) ------------------------------------------
def lufs_of_file(path: Path) -> float:
    out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path),
                          "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[0-9.]+|-inf) LUFS", out)
    return float(m[-1]) if m and m[-1] != "-inf" else -70.0


def lufs(x: np.ndarray) -> float:
    """Integrated loudness of a float array (mono or (n, 2)) at SR."""
    import soundfile as sf
    with tempfile.NamedTemporaryFile(suffix=".wav") as f:
        sf.write(f.name, x, SR, subtype="FLOAT")
        return lufs_of_file(Path(f.name))


def decode(path: Path, start: float = 0.0, dur: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{max(0.0, start):.4f}"]
    if dur is not None:
        cmd += ["-t", f"{dur:.4f}"]
    cmd += ["-i", str(path), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def track_info(cfg: MusicConfig, cache: Path) -> dict[str, dict]:
    """Duration and loudness of every track (cached by file size and mtime)."""
    old = json.loads(cache.read_text()) if cache.exists() else {}
    info = {}
    for t in cfg.tracks:
        p = cfg.folder / t
        if not p.exists():
            raise FileNotFoundError(f"{p} missing (see shared/music/SOURCES.md)")
        key = f"{p.stat().st_size}:{int(p.stat().st_mtime)}"
        if old.get(t, {}).get("key") == key:
            info[t] = old[t]
            continue
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                    "-of", "csv=p=0", str(p)], capture_output=True, text=True,
                                   check=True).stdout)
        info[t] = {"key": key, "duration": dur, "lufs": lufs_of_file(p)}
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(info, indent=1))
    return info


def layout(cfg: MusicConfig, info: dict, total: float) -> list[tuple[str, float, float]]:
    """(track, start time in the video, track duration) until `total` is covered."""
    seq, t, out = order(cfg), 0.0, []
    i = 0
    while t < total:
        name = seq[i % len(seq)]
        d = min(info[name]["duration"], cfg.clip.get(name, 1e9))
        out.append((name, t, d))
        t += d - cfg.crossfade
        i += 1
    return out


def bed(cfg: MusicConfig, info: dict, total: float, lo: float, hi: float) -> np.ndarray:
    """The music bed for video time [lo, hi): loudness-matched, crossfaded tracks."""
    n = int(round((hi - lo) * SR))
    out = np.zeros((n, 2), np.float32)
    ref = -23.0
    for name, t0, d in layout(cfg, info, total):
        a, b = max(lo, t0), min(hi, t0 + d)
        if b <= a:
            continue
        x = decode(cfg.folder / name, a - t0, b - a)
        x *= 10 ** ((ref - info[name]["lufs"]) / 20) * cfg.gain.get(name, 1.0)
        # equal-power crossfades at both ends of the track
        tt = (a - t0) + np.arange(len(x)) / SR
        g = np.ones(len(x), np.float32)
        cf = cfg.crossfade
        if t0 > 0:
            m = tt < cf
            g[m] = np.sin(0.5 * np.pi * tt[m] / cf)
        m = tt > d - cf
        g[m] = np.minimum(g[m], np.cos(0.5 * np.pi * np.clip((tt[m] - (d - cf)) / cf, 0, 1)))
        i0 = int(round((a - lo) * SR))
        k = min(len(x), n - i0)
        out[i0:i0 + k] += x[:k] * g[:k, None]
    return out


def speech_intervals(timeline: dict, merge: float) -> list[tuple[float, float]]:
    iv = []
    for s in timeline["scenes"]:
        for _, a, b in s.get("words", []):
            iv.append((s["start"] + a, s["start"] + b))
    iv.sort()
    out: list[list[float]] = []
    for a, b in iv:
        if out and a - out[-1][1] < merge:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(a, b) for a, b in out]


def swell_gaps(cfg: MusicConfig, speech: list[tuple[float, float]], total: float
               ) -> list[tuple[float, float]]:
    """The silences long enough for the music to swell in."""
    edges = [(0.0, speech[0][0] if speech else total)]
    edges += [(speech[i][1], speech[i + 1][0]) for i in range(len(speech) - 1)]
    if speech:
        edges.append((speech[-1][1], total + 10))
    need = cfg.swell_delay + cfg.ramp_up + cfg.swell_hold_min + cfg.fall_start
    return [(a, b) for a, b in edges if b - a >= max(cfg.swell_min_gap, need)]


def envelope_db(cfg: MusicConfig, speech: list[tuple[float, float]], total: float,
                lo: float, hi: float, duck_db: float, gap_db: float) -> np.ndarray:
    """Per-sample music gain (dB) for [lo, hi): ducked under speech and short
    pauses, swelling smoothly only in long silences."""
    t = lo + np.arange(int(round((hi - lo) * SR))) / SR
    env = np.full(len(t), duck_db, np.float32)
    for a, b in swell_gaps(cfg, speech, total):
        if b < lo or a > hi:
            continue
        up0 = a + cfg.swell_delay
        up1 = up0 + cfg.ramp_up
        dn0 = b - cfg.fall_start
        dn1 = dn0 + cfg.ramp_down
        m = (t >= up0) & (t < dn1)
        rise = np.clip((t[m] - up0) / (up1 - up0), 0, 1)
        fall = np.clip((dn1 - t[m]) / (dn1 - dn0), 0, 1)
        w = np.minimum(rise, fall)
        w = 0.5 - 0.5 * np.cos(np.pi * w)           # smooth S-shaped ramps
        env[m] = np.maximum(env[m], duck_db + (gap_db - duck_db) * w)
    return env


def mix(video: Video, lo: float, hi: float, out: Path) -> dict:
    """Narration + ducked music for video time [lo, hi) -> `out` (WAV, 48 kHz stereo).

    Returns loudness statistics for the report.
    """
    import soundfile as sf
    tl = json.loads((video.build / "timeline.json").read_text())
    total = tl["total"]
    voice = decode(video.build / "audio" / "narration.wav", lo, hi - lo)
    n = int(round((hi - lo) * SR))
    voice = np.pad(voice, ((0, max(0, n - len(voice))), (0, 0)))[:n]
    cfg = load_config(video)
    stats: dict = {}
    if cfg is None:
        res = voice
    else:
        info = track_info(cfg, video.build / "music" / "tracks.json")
        speech = speech_intervals(tl, cfg.merge)
        # The voice level, measured on the whole narration (same for every preview).
        cache = video.build / "music" / "voice.json"
        key = (video.build / "audio" / "narration.wav").stat().st_mtime
        vc = json.loads(cache.read_text()) if cache.exists() else {}
        if vc.get("key") != key:
            vc = {"key": key, "lufs": lufs_of_file(video.build / "audio" / "narration.wav")}
            cache.write_text(json.dumps(vc))
        v_lufs = vc["lufs"]
        base_db = (v_lufs - cfg.base_below_speech) - (-23.0)
        duck_db = (v_lufs - cfg.duck_below_speech) - (-23.0)
        gap_db = base_db + 20 * np.log10(cfg.gap_gain)
        music = bed(cfg, info, total, lo, hi)
        env = envelope_db(cfg, speech, total, lo, hi, duck_db, gap_db)
        g = 10 ** (env / 20)
        t = lo + np.arange(n) / SR
        g *= np.clip(t / cfg.fade_in, 0, 1)                      # fade in at the start
        g *= np.clip((total - t) / cfg.fade_out, 0, 1)            # fade out at the end
        music *= g[:, None]
        res = voice + music
        sp = np.zeros(n, bool)
        for a, b in speech:
            sp[max(0, int((a - lo) * SR)):max(0, int((b - lo) * SR))] = True
        quiet = env >= gap_db - 0.01
        stats = {"order": [Path(x).stem for x in order(cfg)],
                 "voice_lufs": v_lufs,
                 "music_under_speech_lufs": lufs(music[sp]) if sp.any() else None,
                 "music_in_gaps_lufs": lufs(music[quiet]) if quiet.sum() > SR else None,
                 "gap_seconds": float(quiet.sum() / SR),
                 "swells": [[round(a - lo, 2), round(b - a, 2)]
                            for a, b in swell_gaps(cfg, speech, total) if lo <= a < hi]}
    # Normalize the whole mix to the target loudness, then keep peaks in check.
    cur = lufs(res)
    target = cfg.target_lufs if cfg else -14.0
    res = res * 10 ** ((target - cur) / 20)
    ceiling = cfg.ceiling if cfg else 0.85
    peak = float(np.abs(res).max())
    if peak > ceiling:  # gentle soft-knee limiter on the few loud samples only
        a = np.abs(res)
        knee = ceiling * 0.8
        over = a > knee
        res[over] = np.sign(res[over]) * (knee + (ceiling - knee) *
                                          np.tanh((a[over] - knee) / (ceiling - knee)))
    out.parent.mkdir(parents=True, exist_ok=True)
    sf.write(out, res, SR, subtype="PCM_24")
    stats.update({"mix_lufs": lufs_of_file(out), "peak_dbfs": float(20 * np.log10(np.abs(res).max()))})
    if cfg is not None:
        stats["speech_mix_lufs"] = lufs(res[sp]) if sp.any() else None
    return stats


def credits(video: Video) -> list[str]:
    """CC BY attribution lines for the tracks this video uses."""
    cfg = load_config(video)
    if cfg is None:
        return []
    tl = json.loads((video.build / "timeline.json").read_text())
    info = track_info(cfg, video.build / "music" / "tracks.json")
    used = []
    for name, _, _ in layout(cfg, info, tl["total"]):
        if name not in used:
            used.append(name)
    titles = {"cylinder_01.ogg": "Cylinder One", "cylinder_02.ogg": "Cylinder Two",
              "cylinder_03.ogg": "Cylinder Three", "cylinder_05.ogg": "Cylinder Five",
              "cylinder_09.ogg": "Cylinder Nine"}
    names = ", ".join(f'"{titles.get(u, Path(u).stem)}"' for u in used)
    return [f"Music: {names} by Chris Zabriskie (https://chriszabriskie.com/cylinders/), "
            f"licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/)."]
