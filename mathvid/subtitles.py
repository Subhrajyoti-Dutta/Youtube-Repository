"""Subtitles from the narration script and the engine's word timings.

The words come from `narration.md` (so capitals and punctuation are the
author's), the times from `timeline.json` (the speech engine's word
boundaries). Two outputs:

- `<video>.srt`: plain subtitles to upload to YouTube.
- `<video>.ass`: styled subtitles burned into the video at assembly, in the
  channel font (shared/fonts), small and centered at the bottom.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import theme
from .project import SHARED, Video
from .script import normalize, parse

MAX_CHARS = 52        # one line, comfortably readable
SOFT_BREAK_CHARS = 26  # a comma may end a line once it holds this many characters
TAIL = 0.6            # seconds a line stays after its last word if nothing follows
MIN_GAP = 0.05


def _align(tokens, words) -> list[tuple[float, float]]:
    """(start, end) for each script token, matched to engine words by characters."""
    chars: list[tuple[float, float]] = []
    for w, a, b in words:
        n = normalize(w).replace("'", "")
        chars += [(a, b)] * len(n)
    out, i = [], 0
    for t in tokens:
        n = len(t.word.replace("'", ""))
        if not chars:
            out.append((0.0, 0.0))
            continue
        a = chars[min(i, len(chars) - 1)][0]
        b = chars[min(i + max(n, 1) - 1, len(chars) - 1)][1]
        out.append((a, b))
        i += n
    return out


def _text(ch) -> str:
    return " ".join(t.text for t, _ in ch)


def _split_balanced(ch, n):
    """Split a run of words into n lines of about equal length."""
    total = len(_text(ch))
    out, cur = [], []
    for item in ch:
        cur.append(item)
        if len(out) < n - 1 and len(_text(cur)) >= total * (len(out) + 1) / n - len(_text(sum(out, []))) - 1:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _chunks(tokens, times):
    """Lines of at most MAX_CHARS: one per sentence when it fits, otherwise
    broken at commas, and evenly (never leaving an orphan word) when a
    clause is still too long."""
    sentences, cur = [], []
    for tok, tm in zip(tokens, times):
        cur.append((tok, tm))
        if tok.punct == ".":
            sentences.append(cur)
            cur = []
    if cur:
        sentences.append(cur)
    out = []
    for sen in sentences:
        if len(_text(sen)) <= MAX_CHARS:
            out.append(sen)
            continue
        clauses, cur = [], []
        for item in sen:
            cur.append(item)
            if item[0].punct in (",", ";"):
                clauses.append(cur)
                cur = []
        if cur:
            clauses.append(cur)
        # Greedily join clauses that fit on one line.
        lines: list = []
        for cl in clauses:
            if lines and len(_text(lines[-1] + cl)) <= MAX_CHARS:
                lines[-1] = lines[-1] + cl
            else:
                lines.append(cl)
        for ln in lines:
            n = -(-len(_text(ln)) // MAX_CHARS)
            out.extend(_split_balanced(ln, n) if n > 1 else [ln])
    return out


def build(video: Video) -> list[tuple[float, float, str]]:
    """All subtitle lines of the video as (start, end, text), in seconds."""
    tl = json.loads((video.build / "timeline.json").read_text())
    script = {s.id: s for s in parse((video.dir / "narration.md").read_text())}
    lines: list[tuple[float, float, str]] = []
    for sc in tl["scenes"]:
        if sc["id"] not in script or not sc["words"]:
            continue
        tokens = [t for s in script[sc["id"]].sentences for t in s.tokens]
        times = _align(tokens, sc["words"])
        for ch in _chunks(tokens, times):
            a = sc["start"] + ch[0][1][0]
            b = sc["start"] + ch[-1][1][1]
            text = re.sub(r'"([^"]*)"', "\u201c\\1\u201d", " ".join(t.text for t, _ in ch))
            lines.append([a, b, text.replace("'", "\u2019")])
    # Each line stays until the next one starts (short gaps) or a moment after.
    for i, ln in enumerate(lines):
        nxt = lines[i + 1][0] if i + 1 < len(lines) else ln[1] + TAIL
        ln[1] = nxt - MIN_GAP if nxt - ln[1] < 1.0 else ln[1] + TAIL
    return [tuple(x) for x in lines]


def _ts(t: float, sep: str = ",") -> str:
    h, rem = divmod(max(t, 0.0), 3600)
    m, s = divmod(rem, 60)
    if sep == ",":
        return f"{int(h):02d}:{int(m):02d}:{s:06.3f}".replace(".", ",")
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def _ass_color(c) -> str:
    r, g, b = (int(round(x * 255)) for x in c.to_rgb())
    return f"&H00{b:02X}{g:02X}{r:02X}"


def write(video: Video, out_dir: Path, offset: float = 0.0,
          window: tuple[float, float] | None = None) -> tuple[Path, Path]:
    """Write <slug>.srt and <slug>.ass. `window` keeps only lines inside it
    (times shifted by -window[0]), for previews of a few scenes."""
    lines = build(video)
    if window:
        lo, hi = window
        lines = [(max(a, lo) - lo, min(b, hi) - lo, t) for a, b, t in lines if b > lo and a < hi]
    lines = [(a + offset, b + offset, t) for a, b, t in lines]
    out_dir.mkdir(parents=True, exist_ok=True)
    srt = out_dir / f"{video.slug}.srt"
    srt.write_text("".join(f"{i}\n{_ts(a)} --> {_ts(b)}\n{t}\n\n"
                           for i, (a, b, t) in enumerate(lines, 1)))
    ass = out_dir / f"{video.slug}.ass"
    style = (f"Style: Default,{theme.FONT},{theme.SUBTITLE_PX},{_ass_color(theme.TEXT)},"
             f"&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2,0,2,60,60,"
             f"{theme.SUBTITLE_MARGIN_PX},1")
    ass.write_text(
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n"
        "WrapStyle: 0\nScaledBorderAndShadow: yes\n\n"
        "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
        "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, "
        "Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
        "MarginV, Encoding\n" + style + "\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, "
        "Effect, Text\n" +
        "".join(f"Dialogue: 0,{_ts(a, '.')},{_ts(b, '.')},Default,,0,0,0,,{t}\n"
                for a, b, t in lines))
    return srt, ass


def burn_filter(ass: Path) -> str:
    """ffmpeg -vf value that burns `ass` in with the channel font."""
    fonts = SHARED / "fonts"
    esc = lambda p: str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    return f"ass='{esc(ass)}':fontsdir='{esc(fonts)}'"
