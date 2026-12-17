"""Narration step: script -> checked, repaired audio + exact word/cue timeline.

Outputs (in videos/<slug>/build/):
  audio/narration.wav     master audio (the clock for everything else)
  audio/pause_report.md   every gap that was repaired or could not be
  audio/review_clips.wav  only those spots, +-1.5 s each, separated by a beep
  timeline.json           scenes (start, duration), word times, cue times
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np

from . import audio, pauses, tts
from .project import FRAME_GRID, Video, load
from .script import Sentence, Token, normalize, parse

MAX_SPLITS = 3


@dataclass
class Rendered:
    x: np.ndarray
    times: list[tuple[float, float]]
    issues: list[pauses.Gap] = field(default_factory=list)  # repaired or unresolved


def _spoken(tok: Token, pron: dict[str, str]) -> str:
    rep = pron.get(tok.word)
    if rep is None:
        return tok.text
    trail = re.search(r"[^\w']*$", tok.text).group(0)
    return rep + trail


def render_sentence(tokens: list[Token], synth: Callable[[str], tts.Clip],
                    pron: dict[str, str], depth: int = 0) -> Rendered:
    texts = [_spoken(t, pron) for t in tokens]
    clip = synth(" ".join(texts))
    spoken = [[normalize(w) for w in s.split() if normalize(w)] for s in texts]
    times = pauses.align_tokens(tokens, spoken, clip.words)
    gaps = pauses.detect(clip.samples, tokens, times)
    x, times, gaps = pauses.repair(clip.samples, times, gaps)

    resynth = [g for g in gaps if g.action == "resynth"]
    if resynth and depth < MAX_SPLITS:
        # Slurred words: say the two halves separately, join with target pause.
        g = resynth[0]
        a = render_sentence(tokens[: g.index + 1], synth, pron, depth + 1)
        b = render_sentence(tokens[g.index + 1:], synth, pron, depth + 1)
        pause = pauses.RULES[g.punct][2]
        off = len(a.x) / audio.SR + pause
        g.action = "resynth"
        g.silence_at = len(a.x) / audio.SR + pause / 2
        shifted = [(s + off, e + off) for s, e in b.times]
        for h in b.issues:
            h.index += g.index + 1
            h.silence_at += off
        return Rendered(np.concatenate([a.x, audio.silence(pause), b.x]),
                        a.times + shifted, a.issues + [g] + b.issues)

    # Trim the engine's own leading/trailing silence; we add our own.
    x, cut = audio.trim(x)
    dt = cut / audio.SR
    times = [(max(0.0, s - dt), max(0.0, e - dt)) for s, e in times]
    # Re-check after repair: anything still wrong is reported as unresolved.
    after = {g.index: g for g in pauses.detect(x, tokens, times)}
    issues = []
    for g in gaps:
        if g.status == "ok":
            continue
        g.silence_at -= dt
        if after[g.index].status != "ok" or g.action == "resynth":
            g.action = "unresolved"
        issues.append(g)
    return Rendered(x, times, issues)


def _grid(t: float) -> float:
    return math.ceil(t * FRAME_GRID - 1e-9) / FRAME_GRID


def build(video: Video, synth: Callable[[str], tts.Clip] | None = None) -> dict:
    prefetch = synth is None
    if synth is None:
        cache = video.build / "tts_cache"
        synth = lambda text: tts.synthesize(text, cache, video.voice, video.rate)
    scenes = parse((video.dir / "narration.md").read_text())
    if prefetch:
        # Fetch every sentence in parallel first (network-bound); the build
        # below then reads them from the cache.
        from concurrent.futures import ThreadPoolExecutor
        texts = [" ".join(_spoken(t, video.pronounce) for t in s.tokens)
                 for sc in scenes for s in sc.sentences]
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(synth, texts))
    master: list[np.ndarray] = []
    t = 0.0
    timeline = {"frame_grid": FRAME_GRID, "scenes": []}
    report = []
    # Title cards: a silent "Chapter N" card before every chapter after the
    # intro (mathvid/chapter_title.py). The card is the chapter's musical breath.
    from .script import chapter_list, title_id
    cards = {}
    if video.title_cards:
        for n, name, ids in chapter_list((video.dir / "narration.md").read_text()):
            if n >= 1 and ids:
                cards[ids[0]] = (n, name)
    for idx, sc in enumerate(scenes):
        if sc.id in cards:
            n, name = cards[sc.id]
            dur = _grid(video.title_seconds)
            master.append(audio.silence(dur)[: int(round(dur * audio.SR))])
            timeline["scenes"].append({"id": title_id(n), "start": t,
                                       "grid_frames": round(dur * FRAME_GRID), "duration": dur,
                                       "cues": {}, "words": [],
                                       "title": {"number": n, "name": name}})
            t += dur
        # A chapter-end breath right before a title card would make two
        # silences back to back: the card is the breath, so it is dropped.
        before_card = idx + 1 < len(scenes) and scenes[idx + 1].id in cards
        start = t
        parts = [audio.silence(video.scene_lead)]
        cur = video.scene_lead
        words, cues = [], {}
        for si, sent in enumerate(sc.sentences):
            r = render_sentence(sent.tokens, synth, video.pronounce)
            for tok, (s, e) in zip(sent.tokens, r.times):
                words.append([tok.text, round(cur + s, 4), round(cur + e, 4)])
                for c in tok.cues:
                    if c in cues:
                        raise ValueError(f"cue {c!r} used twice in scene {sc.id}")
                    cues[c] = round(cur + s, 4)
            for g in r.issues:
                report.append((sc.id, sent.text, g, start + cur + g.silence_at))
            parts.append(r.x)
            cur += len(r.x) / audio.SR
            last = si == len(sc.sentences) - 1
            p = video.scene_tail if last else sent.pause_after
            if last and sent.explicit and not before_card:
                # A [[pause N]] at the end of a scene (a musical breath) is kept.
                p = max(p, sent.pause_after)
            parts.append(audio.silence(p))
            cur += p
        dur = _grid(cur)
        parts.append(audio.silence(dur - cur))
        scene_audio = np.concatenate(parts)[: int(round(dur * audio.SR))]
        master.append(scene_audio)
        timeline["scenes"].append({"id": sc.id, "start": start, "grid_frames": round(dur * FRAME_GRID),
                                   "duration": dur, "cues": cues,
                                   "words": words})
        t += dur
    timeline["total"] = t
    x = np.concatenate(master) if master else audio.silence(0)
    out = video.build / "audio"
    audio.write_wav(out / "narration.wav", x)
    (video.build / "timeline.json").write_text(json.dumps(timeline, indent=1))
    _write_report(out, report, x)
    return timeline


def _fmt(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:05.2f}"


def _write_report(out: Path, report, x: np.ndarray) -> None:
    lines = ["# Pause report", "",
             "Only gaps that needed attention are listed. Listen to "
             "`review_clips.wav`: one clip per row, in order, separated by a beep.",
             "", "| # | Time | Scene | Between | Problem | Engine gap | Silence | Action |",
             "|---|------|-------|---------|---------|-----------|---------|--------|"]
    clips = []
    beep = (0.2 * np.sin(2 * np.pi * 880 * np.arange(int(0.15 * audio.SR)) / audio.SR)
            ).astype(np.float32)
    for n, (sid, _text, g, at) in enumerate(report, 1):
        lines.append(f"| {n} | {_fmt(at)} | {sid} | \"{g.after} / {g.before}\" | "
                     f"{g.status.replace('_', ' ')} | {g.engine_gap:.2f}s | "
                     f"{g.silence:.2f}s | {g.action} |")
        a, b = int(max(0, at - 1.5) * audio.SR), int((at + 1.5) * audio.SR)
        clips += [x[a:b], audio.silence(0.3), beep, audio.silence(0.3)]
    unresolved = sum(1 for r in report if r[2].action == "unresolved")
    lines += ["", f"Total: {len(report)} spots, {unresolved} unresolved."]
    if unresolved:
        lines.append("Unresolved spots: rephrase the sentence or add an explicit "
                     "`[[pause ...]]`, then run narration again.")
    (out / "pause_report.md").write_text("\n".join(lines) + "\n")
    audio.write_wav(out / "review_clips.wav",
                    np.concatenate(clips) if clips else audio.silence(0.1))


def main(path: str, placeholder: bool = False) -> None:
    v = load(path)
    if placeholder:
        from . import placeholder_tts
        tl = build(v, synth=placeholder_tts.synth)
        print("PLACEHOLDER narration (tones): for animating only, not for release")
    else:
        tl = build(v)
    print(f"{len(tl['scenes'])} scenes, {tl['total']:.1f} s of narration. "
          f"See {v.build / 'audio' / 'pause_report.md'}")
