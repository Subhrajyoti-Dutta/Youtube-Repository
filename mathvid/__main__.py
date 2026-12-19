"""Command line: python -m mathvid <command> <video dir> [options]

  verify    run the video's math/ scripts (writes data/*.json) and tests
  narrate   script -> narration.wav, timeline.json, pause report
  render    render all scenes in parallel (--quality draft|final, -j N)
  qa        automated QA on rendered scenes
  assemble  join scenes + narration (+ shared outro) into one CFR video
  preview   like assemble, for the scenes given with --scenes only (no outro)
  chapters  one preview per chapter -> ~/Videos/<folder>/chapter N/vK.mp4
            (new version only if the chapter changed; --chapters 0 1 to limit)
  publish   description with chapter timestamps and sources
  all       narrate, render, qa, assemble
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def verify(path: str) -> bool:
    d = Path(path)
    ok = True
    for f in sorted((d / "math").glob("*.py")):
        if f.name.startswith("_") or f.name.startswith("test_"):
            continue
        print(f"running {f}")
        ok &= subprocess.run([sys.executable, str(f.resolve())], cwd=(d / "math").resolve()).returncode == 0
    from . import media
    from .project import load
    for line in media.check(load(path)):
        print(line)
        ok = False
    tests = list((d / "math").glob("test_*.py"))
    if tests:
        ok &= subprocess.run([sys.executable, "-m", "pytest", "-q", *map(str, tests)]
                             ).returncode == 0
    return ok


def main() -> None:
    p = argparse.ArgumentParser(prog="mathvid", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["verify", "narrate", "render", "qa",
                                       "assemble", "preview", "chapters", "publish", "all"])
    p.add_argument("video")
    p.add_argument("--quality", default="draft", choices=["draft", "final"])
    p.add_argument("-j", "--jobs", type=int, help="parallel scene renders (default 8)")
    p.add_argument("--force", action="store_true", help="render: ignore the manifest, render all")
    p.add_argument("--scenes", nargs="*")
    p.add_argument("--chapters", nargs="*", type=int, help="chapters: which ones (default all)")
    p.add_argument("--no-burn", action="store_true",
                   help="assemble: no subtitles in the picture (writes <slug>_clean.mp4)")
    p.add_argument("--placeholder", action="store_true",
                   help="narrate with placeholder tones (to animate before real TTS)")
    a = p.parse_args()
    from . import assemble, narrate, publish, qa, render
    ok = True
    if a.command == "verify":
        ok = verify(a.video)
    if a.command in ("narrate", "all"):
        narrate.main(a.video, a.placeholder)
    if a.command in ("render", "all"):
        ok = render.main(a.video, a.quality, a.jobs, a.scenes, a.force)
    if a.command in ("qa", "all") and ok:
        ok = qa.main(a.video, a.quality)
    if a.command == "preview":
        assemble.preview(a.video, a.scenes, a.quality)
    if a.command == "chapters":
        made = assemble.chapter_previews(a.video, a.chapters, a.quality)
        if made:
            subprocess.Popen(["xdg-open", str(made[0].parent.parent)],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if a.command in ("assemble", "all") and ok:
        assemble.main(a.video, a.quality, burn=not a.no_burn)
    if a.command == "publish":
        publish.main(a.video)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
