"""Detect and repair unnatural pauses in Edge TTS narration.

Why this works where speech recognition did not:

1. Word timings come from Edge TTS itself (WordBoundary events), so we know
   exactly which word is where. Nothing is guessed or transcribed.
2. Every word gap is measured twice: by the engine's word timings, and by the
   real silence in the waveform. A problem is reported only if both agree.
3. What a gap *should* be comes from the script's punctuation (see
   shared/style/VOICE.md). The script is the ground truth, not a transcript.

Each sentence is synthesized separately, so the pauses between sentences are
set by the pipeline, never by the engine. Inside a sentence, a gap is wrong if:

* there is no punctuation but the voice stops ("2, 3 ... and 5"), or
* there is a comma/semicolon but the voice runs straight through ("2-3").

Repairs, in order of preference:

* too long: cut the silent stretch down to the target length;
* too short: insert silence at the quietest point between the two words;
* if the words are slurred together (no quiet point), re-synthesize the two
  halves of the sentence separately and join them with the target pause.

Every repaired or unrepairable spot is listed in a report and collected into a
short review audio file, so a person listens only to those spots.
"""
from __future__ import annotations

import difflib
from dataclasses import dataclass

import numpy as np

from . import audio
from .script import Token, normalize

# (min, max, repair target) in seconds, by punctuation class after the word.
RULES = {
    "": (0.0, 0.20, 0.07),
    ",": (0.10, 0.50, 0.22),
    ";": (0.15, 0.60, 0.30),
    ".": (0.20, 0.80, 0.40),  # only inside a sentence, e.g. "Dr." or "e.g."
    "~": (0.06, 0.22, 0.14),  # a voice-only breath ([breaths] in pronunciation.toml): short
}
HOP = 0.005
FINE_HOP = 0.0025


@dataclass
class Gap:
    index: int          # gap after token `index`
    after: str          # the word before the gap
    before: str         # the word after the gap
    punct: str
    engine_gap: float   # from Edge TTS word timings
    silence: float      # longest silent run measured in the audio
    silence_at: float   # centre of that run (seconds)
    status: str = "ok"  # ok | too_long | too_short
    action: str = ""    # trimmed | inserted | resynth | unresolved


def align_tokens(tokens: list[Token], spoken: list[list[str]], words) -> list[tuple[float, float]]:
    """Map each script token to (start, end) using the engine's word list.

    `spoken[i]` is the list of normalized words that token i is spoken as
    (usually one; more when a pronunciation substitution expands it).
    """
    flat, owner = [], []
    for i, ws in enumerate(spoken):
        for w in ws:
            flat.append(w); owner.append(i)
    eng = [normalize(w.text) for w in words]
    sm = difflib.SequenceMatcher(a=flat, b=eng, autojunk=False)
    times: list[list[float] | None] = [None] * len(tokens)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            i, w = owner[a + k], words[b + k]
            if times[i] is None:
                times[i] = [w.start, w.end]
            else:
                times[i][0] = min(times[i][0], w.start)
                times[i][1] = max(times[i][1], w.end)
    # Words the engine split or merged differently: interpolate between
    # neighbours (these are rare: digits like "1,000", symbols).
    known = [i for i, t in enumerate(times) if t is not None]
    if not known:
        raise ValueError("could not align any word: " + " ".join(flat))
    for i, t in enumerate(times):
        if t is None:
            lo = max([k for k in known if k < i], default=None)
            hi = min([k for k in known if k > i], default=None)
            s = times[lo][1] if lo is not None else 0.0
            e = times[hi][0] if hi is not None else s + 0.3
            n_lo = lo if lo is not None else -1
            n_hi = hi if hi is not None else len(tokens)
            frac0 = (i - n_lo - 0.5) / (n_hi - n_lo)
            times[i] = [s + (e - s) * frac0, s + (e - s) * (frac0 + 0.5 / (n_hi - n_lo))]
    return [tuple(t) for t in times]


def _silence_floor(x: np.ndarray) -> float:
    db = audio.rms_db(x)
    return max(-48.0, float(np.percentile(db, 95)) - 32.0)


def _longest_silence(db: np.ndarray, floor: float, a: float, b: float) -> tuple[float, float]:
    i0, i1 = max(0, int(a / HOP)), min(len(db), int(b / HOP) + 1)
    best, best_c, run, run_s = 0, 0.0, 0, i0
    for i in range(i0, i1):
        if db[i] < floor:
            if run == 0:
                run_s = i
            run += 1
            if run > best:
                best, best_c = run, (run_s + i + 1) / 2 * HOP
        else:
            run = 0
    return best * HOP, best_c


def detect(x: np.ndarray, tokens: list[Token], times) -> list[Gap]:
    db, floor = audio.rms_db(x), _silence_floor(x)
    gaps = []
    for i in range(len(tokens) - 1):
        e, s = times[i][1], times[i + 1][0]
        eg = max(0.0, s - e)
        sil, c = _longest_silence(db, floor, min(e, s) - 0.04, max(e, s) + 0.04)
        g = Gap(i, tokens[i].text, tokens[i + 1].text, tokens[i].punct, eg, sil, c)
        lo, hi, _ = RULES[g.punct]
        # Both measurements must agree before anything is called a problem.
        if sil > hi and eg > hi * 0.6:
            g.status = "too_long"
        elif sil < lo and eg < lo + 0.05:
            g.status = "too_short"
        gaps.append(g)
    return gaps


def _shift(times, at: float, delta: float):
    """Move word times after an edit at `at` by `delta` seconds.

    A word whose reported span straddles the edit point (engine end times are
    sometimes a little late) is clipped to end at the edit point.
    """
    out = []
    for s, e in times:
        if s >= at:
            out.append((s + delta, e + delta))
        elif e >= at:
            out.append((s, max(s, at + min(delta, 0.0))))
        else:
            out.append((s, e))
    return out


def repair(x: np.ndarray, times, gaps: list[Gap]):
    """Fix what can be fixed by editing the waveform. Returns (x, times, gaps)."""
    sr = audio.SR
    floor = _silence_floor(x)
    for g in sorted([g for g in gaps if g.status != "ok"], key=lambda g: -g.silence_at):
        target = RULES[g.punct][2]
        if g.status == "too_long":
            cut = g.silence - target
            a = int((g.silence_at - cut / 2) * sr)
            b = a + int(cut * sr)
            x = np.concatenate([x[:a], x[b:]])  # both cut points lie in silence
            times = _shift(times, g.silence_at, -cut)
            g.action = "trimmed"
        else:  # too short: insert silence at the quietest point near the boundary
            # Fine-grained energy (2.5 ms hop) to find a clean cut point.
            fh = FINE_HOP
            fdb = audio.rms_db(x, hop=fh, win=2 * fh)
            e, s = times[g.index][1], times[g.index + 1][0]
            i0 = max(0, int((min(e, s) - 0.04) / fh))
            i1 = min(len(fdb), int((max(e, s) + 0.04) / fh) + 1)
            if i1 <= i0:
                g.action = "resynth"; continue
            k = i0 + int(np.argmin(fdb[i0:i1]))
            if fdb[k] > floor + 12:   # words slurred together: cannot cut cleanly
                g.action = "resynth"; continue
            add = target - g.silence
            p = int((k + 1) * fh * sr)
            n = int(0.004 * sr)
            left, right = x[:p].copy(), x[p:].copy()
            if n and len(left) > n and len(right) > n:
                left[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
                right[:n] *= np.linspace(0, 1, n, dtype=np.float32)
            x = np.concatenate([left, audio.silence(add), right])
            at = (k + 1) * fh
            times = _shift(times, at, add)
            # The quiet point may lie inside the engine's span for the next
            # word (stop consonants start with silence): the pause belongs
            # between the two words, so the next word starts after it.
            ns, ne = times[g.index + 1]
            if ns < at + add:
                times[g.index + 1] = (at + add, max(ne, at + add))
            g.action = "inserted"
    return x, times, gaps
