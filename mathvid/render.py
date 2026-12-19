"""Parallel rendering. One scene = one render job = one process.

Each worker renders its scene from scratch (no shared live state), with the
same timeline and theme. Scenes missing an implementation get a placeholder
card of the exact right length, so the whole video can be previewed early.

Speed: 8 jobs at a time by default (16 cores: each job is one Manim process
plus its encoder threads), longest scenes first so the slowest one never
starts last, and incremental: a scene is rendered again only when one of its
inputs changed (see `inputs_hash`; the record is build/<quality>/
render_manifest.json; pass --force to render everything).

Quality: scene files are lossless (H.264, qp 0, 4:4:4) so nothing is lost
before the one real encode in assembly.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import hashlib
import re
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from .project import REPO, Video, load

LONG_SCENE = 75.0  # seconds; longer scenes should be split for parallelism
JOBS = 8           # parallel scene renders (owner: 16 cores, 8 jobs)
ENCODER = ["--video-codec", "libx264", "--pixel-format", "yuv444p",
           "--encoder-option", "qp=0", "--encoder-option", "preset=ultrafast",
           "--encoder-option", "threads=2", "--max-inflight-encoders", "2"]
# Library files a scene's pixels depend on (render/assemble/music do not).
SCENE_LIBS = ["synced.py", "theme.py", "anchors.py", "components.py", "media.py", "emphasis.py", "overlap.py", "dimcheck.py", "titlecase.py"]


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
    tl_path = video.build / "timeline.json"
    if tl_path.exists():
        for e in json.loads(tl_path.read_text())["scenes"]:
            if "title" in e:
                found[e["id"]] = TITLE_IMPL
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


TITLE_IMPL = (REPO / "mathvid" / "chapter_title.py", "ChapterTitle")


def _edge_frame(src: Path, out: Path, last: bool) -> None:
    """The first or last frame of a (lossless) scene file, as a PNG."""
    pre = ["-sseof", "-0.25"] if last else []
    post = ["-update", "1"] if last else ["-frames:v", "1"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *pre, "-i", str(src), *post, str(out)],
                   check=True)


def _render_one(video: Video, quality: str, sid: str, dur: float,
                impl: tuple[Path, str] | None, neighbours: tuple | None = None) -> tuple[str, str]:
    q = video.q(quality)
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
           "MATHVID_FPS": str(q["fps"]),
           "MATHVID_SCENE": sid}
    if neighbours:
        # A title card starts on the previous scene's last frame and ends on
        # the next scene's first frame, so both cuts are seamless.
        fr = qd / "frames"
        fr.mkdir(parents=True, exist_ok=True)
        for key, other, last in (("PREV", neighbours[0], True), ("NEXT", neighbours[1], False)):
            if other and (qd / "scenes" / f"{other}.mp4").exists():
                png = fr / f"{sid}_{key.lower()}.png"
                _edge_frame(qd / "scenes" / f"{other}.mp4", png, last)
                env[f"MATHVID_TITLE_{key}"] = str(png)
    cmd = [sys.executable, "-m", "manim", "render", str(f), cls,
           "-r", f"{q['width']},{q['height']}", "--fps", str(q["fps"]),
           "--media_dir", str(media), "--disable_caching", "--format", "mp4",
           "-o", sid, "--progress_bar", "none", "-v", "WARNING", *ENCODER]
    p = subprocess.run(cmd, env=env, capture_output=True, text=True)
    if p.returncode:
        (qd / "logs").mkdir(parents=True, exist_ok=True)
        (qd / "logs" / f"{sid}.err").write_text(p.stdout + p.stderr)
        return sid, f"FAILED (see logs/{sid}.err)"
    produced = next(media.rglob(f"{sid}.mp4"))
    shutil.move(str(produced), out)
    shutil.rmtree(media, ignore_errors=True)
    return sid, "ok"


def _local_imports(f: Path) -> list[Path]:
    """Modules in the scenes folder that a scene file imports (anchors.py, ...)."""
    names = re.findall(r"^\s*(?:from|import)\s+(\w+)", f.read_text(), re.M)
    return sorted({f.parent / f"{n}.py" for n in names if (f.parent / f"{n}.py").exists()})


def inputs_hash(video: Video, quality: str, entry: dict, impl: tuple[Path, str] | None) -> str:
    """Everything that decides a scene's pixels: its code (and the local modules
    it imports), the scene-side library, the data files, its own slice of the
    timeline, the media files, the render settings and the Manim version."""
    import manim
    h = hashlib.sha256()

    def add(label, data):
        h.update(label.encode() + b"\0" + (data if isinstance(data, bytes) else data.encode()) + b"\0")

    add("settings", json.dumps([video.q(quality), ENCODER, manim.__version__], sort_keys=True))
    add("timeline", json.dumps(entry, sort_keys=True))
    if impl is None:
        return h.hexdigest()
    f, cls = impl
    add("class", cls)
    code = b""
    for p in [f, *_local_imports(f)] + [REPO / "mathvid" / n for n in SCENE_LIBS]:
        code += p.read_bytes()
        add(str(p.name), p.read_bytes())
    for p in sorted((video.dir / "data").glob("*.json")):
        # Only data the scene's code loads (data("primes") -> primes.json).
        if f'"{p.stem}"'.encode() in code or f"'{p.stem}'".encode() in code:
            add(p.name, p.read_bytes())
    for p in sorted((video.dir / "data").glob("*.png")):
        # Pictures computed by math/ scripts: only those the code names.
        if p.name.encode() in code:
            add(p.name, p.read_bytes())
    from . import media
    for p in sorted(media.PORTRAITS.glob("*")) + sorted((video.dir / "assets").glob("*")):
        # Only media the scene's code names: a new portrait re-renders only the
        # scenes that show it, not the whole video.
        if p.is_file() and p.name.encode() in code:
            st = p.stat()
            add(p.name, f"{st.st_size}:{st.st_mtime_ns}")
    return h.hexdigest()


def main(path: str, quality: str = "draft", jobs: int | None = None,
         only: list[str] | None = None, force: bool = False) -> bool:
    video = load(path)
    from . import media
    missing = media.check(video)
    if missing:
        print("\n".join(missing))
        print("(media files stay on this laptop, not in GitHub: see SOURCES.md)")
        return False
    tl = json.loads((video.build / "timeline.json").read_text())
    impls = discover(video)
    jobs = jobs or JOBS
    todo = [s for s in tl["scenes"] if not only or s["id"] in only]
    qd = video.qdir(quality)
    man_path = qd / "render_manifest.json"
    manifest = json.loads(man_path.read_text()) if man_path.exists() else {}
    order = [s["id"] for s in tl["scenes"]]
    hashes = {s["id"]: inputs_hash(video, quality, s, impls.get(s["id"])) for s in tl["scenes"]}
    nb = {}
    for i, s in enumerate(tl["scenes"]):
        if "title" in s:
            prev = order[i - 1] if i > 0 else None
            nxt = order[i + 1] if i + 1 < len(order) else None
            nb[s["id"]] = (prev, nxt)
            # A card's pixels also depend on its neighbours' edge frames.
            hashes[s["id"]] = hashlib.sha256(
                (hashes[s["id"]] + str(hashes.get(prev)) + str(hashes.get(nxt))).encode()).hexdigest()
    if only:   # a card is redone whenever one of its neighbours is
        extra = [k for k, (p, n) in nb.items() if p in only or n in only]
        todo = [s for s in tl["scenes"] if s["id"] in only or s["id"] in extra]
    if not force:
        fresh = [s["id"] for s in todo if manifest.get(s["id"]) == hashes[s["id"]]
                 and (qd / "scenes" / f"{s['id']}.mp4").exists()]
        for sid in fresh:
            print(f"{sid:30s} unchanged (kept)")
        todo = [s for s in todo if s["id"] not in fresh]
    todo.sort(key=lambda s: -s["duration"])   # longest first
    for s in todo:
        if s["duration"] > LONG_SCENE:
            print(f"note: scene {s['id']} is {s['duration']:.0f}s; consider "
                  f"splitting it so it renders in parallel")
    ok = True
    t0 = time.time()
    # Pass 1: the scenes; pass 2: the title cards (they need their neighbours' frames).
    for batch in ([s for s in todo if s["id"] not in nb], [s for s in todo if s["id"] in nb]):
        with ThreadPoolExecutor(jobs) as ex:
            futs = [ex.submit(_render_one, video, quality, s["id"], s["duration"],
                              impls.get(s["id"]), nb.get(s["id"])) for s in batch]
            for fu in as_completed(futs):
                sid, status = fu.result()
                print(f"{sid:30s} {status}", flush=True)
                if status.startswith("FAILED"):
                    ok = False
                    manifest.pop(sid, None)
                else:
                    manifest[sid] = hashes[sid]
                man_path.parent.mkdir(parents=True, exist_ok=True)
                man_path.write_text(json.dumps(manifest, indent=1, sort_keys=True))
    if todo:
        print(f"rendered {len(todo)} scene(s) in {time.time() - t0:.0f} s with {jobs} jobs")
    return ok
