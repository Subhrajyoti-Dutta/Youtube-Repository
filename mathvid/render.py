"""Parallel rendering. One scene = one render job = one process.

Each worker renders its scene from scratch (no shared live state), with the
same timeline and theme. Scenes missing an implementation get a placeholder
card of the exact right length, so the whole video can be previewed early.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .project import QUALITY, REPO, Video, load

LONG_SCENE = 75.0  # seconds; longer scenes should be split for parallelism


def discover(video: Video) -> dict[str, tuple[Path, str]]:
    """scene_id -> (file, class name) for every SyncedScene in scenes/*.py."""
    sys.path[:0] = [str(REPO), str(video.dir / "scenes")]
    from .synced import SyncedScene
    found = {}
    for f in sorted((video.dir / "scenes").glob("*.py")):
        if f.name.startswith("_") or f.name == "anchors.py":
            continue
        spec = importlib.util.spec_from_file_location(f"_mv_{f.stem}", f)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for name, obj in vars(mod).items():
            if (isinstance(obj, type) and issubclass(obj, SyncedScene)
                    and obj is not SyncedScene and obj.__module__ == mod.__name__):
                sid = obj.scene_id or name
                if sid in found:
                    raise ValueError(f"scene {sid} defined twice")
                found[sid] = (f, name)
    return found


def _placeholder(out: Path, sid: str, dur: float, q: dict) -> None:
    w, h, fps = q["width"], q["height"], q["fps"]
    n = round(dur * fps)
    txt = sid.replace(":", r"\:")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
         f"color=c=0x0E1117:s={w}x{h}:r={fps}", "-frames:v", str(n),
         "-vf", f"drawtext=text='{txt} (not animated yet)':fontcolor=0x7D8590:"
                f"fontsize={h // 18}:x=(w-tw)/2:y=(h-th)/2",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps), str(out)],
        check=True)


def _render_one(video: Video, quality: str, sid: str, dur: float,
                impl: tuple[Path, str] | None) -> tuple[str, str]:
    q = QUALITY[quality]
    qd = video.qdir(quality)
    out = qd / "scenes" / f"{sid}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    if impl is None:
        _placeholder(out, sid, dur, q)
        return sid, "placeholder"
    f, cls = impl
    media = qd / "media" / sid
    env = {**os.environ,
           "PYTHONPATH": os.pathsep.join([str(REPO), str(video.dir / "scenes"),
                                          os.environ.get("PYTHONPATH", "")]),
           "MATHVID_TIMELINE": str(video.build / "timeline.json"),
           "MATHVID_LOG_DIR": str(qd / "logs"),
           "MATHVID_FPS": str(q["fps"])}
    cmd = [sys.executable, "-m", "manim", "render", str(f), cls,
           "-r", f"{q['width']},{q['height']}", "--fps", str(q["fps"]),
           "--media_dir", str(media), "--disable_caching", "--format", "mp4",
           "-o", sid, "--progress_bar", "none", "-v", "WARNING"]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if p.returncode:
        (qd / "logs").mkdir(parents=True, exist_ok=True)
        (qd / "logs" / f"{sid}.err").write_text(p.stdout + p.stderr)
        return sid, f"FAILED (see logs/{sid}.err)"
    produced = next(media.rglob(f"{sid}.mp4"))
    shutil.move(str(produced), out)
    shutil.rmtree(media, ignore_errors=True)
    return sid, "ok"


def main(path: str, quality: str = "draft", jobs: int | None = None,
         only: list[str] | None = None) -> bool:
    video = load(path)
    from . import media
    missing = media.check(video)
    if missing:
        print("\n".join(missing))
        print("(media files stay on this laptop, not in GitHub: see SOURCES.md)")
        return False
    tl = json.loads((video.build / "timeline.json").read_text())
    impls = discover(video)
    jobs = jobs or max(1, (os.cpu_count() or 2) - 1)
    todo = [s for s in tl["scenes"] if not only or s["id"] in only]
    for s in todo:
        if s["duration"] > LONG_SCENE:
            print(f"note: scene {s['id']} is {s['duration']:.0f}s; consider "
                  f"splitting it so it renders in parallel")
    ok = True
    with ThreadPoolExecutor(jobs) as ex:
        for sid, status in ex.map(lambda s: _render_one(
                video, quality, s["id"], s["duration"], impls.get(s["id"])), todo):
            print(f"{sid:30s} {status}")
            ok &= not status.startswith("FAILED")
    return ok
