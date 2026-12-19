"""Publishing helpers: YouTube description with chapter timestamps and sources.

Chapters come from `# chapter: Title` lines in narration.md (each applies to
the next scene). Uploading is done by the owner.
"""
from __future__ import annotations

import json
import re

from .project import load


def main(path: str) -> None:
    v = load(path)
    tl = json.loads((v.build / "timeline.json").read_text())
    starts = {s["id"]: s["start"] for s in tl["scenes"]}
    chapters, pending = [], None
    for line in (v.dir / "narration.md").read_text().splitlines():
        m = re.match(r"^#\s*chapter:\s*(.+)$", line.strip())
        if m:
            pending = m.group(1).strip()
            continue
        m = re.match(r"^##\s*scene:\s*(\w+)", line.strip())
        if m and pending:
            chapters.append((starts[m.group(1)], pending)); pending = None
    if v.outro:
        chapters.append((tl["total"], "Thanks for watching"))
    if chapters and chapters[0][0] > 0:
        chapters[0] = (0.0, chapters[0][1])
    lines = [v.title, "", "Chapters:"]
    lines += [f"{int(t // 60)}:{int(t % 60):02d} {name}" for t, name in chapters]
    claims = v.dir / "research" / "claims.md"
    if claims.exists():
        srcs = re.findall(r"^- \[(\d+)\] (.+)$", claims.read_text(), re.M)
        if srcs:
            lines += ["", "Sources:"] + [f"[{n}] {s}" for n, s in srcs]
    from . import music
    credit = music.credits(v)
    if credit:
        lines += [""] + credit
    out = v.build / "publish" / "description.txt"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines) + "\n")
    print(f"wrote {out}")
