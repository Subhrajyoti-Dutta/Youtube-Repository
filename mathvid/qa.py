"""Automated QA on *rendered* output (never on planning data alone).

Writes build/<quality>/qa/report.md plus images and clips for human review:
  boundaries/<a>__<b>.png   last frame of a | first frame of b | difference
  motion/<scene>__<name>.png  frames sampled across the whole motion window
  motion/<scene>__<name>.mp4  that window at full speed with the narration
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

from .anchors import compare
from .project import QUALITY, Video, load

BOUNDARY_TOL = 1.5  # mean absolute pixel difference (0-255) allowed at a cut
SAMPLES = 12
STILL_LIMIT = 2.5   # seconds without any visible change before QA complains


def still_stretches(f: Path, fps: int, limit: float = STILL_LIMIT) -> list[tuple[float, float]]:
    """Stretches longer than `limit` seconds in which no frame visibly changes.

    Decodes the whole scene at 160x90 greyscale; a frame counts as changed if
    a few pixels moved by more than a small threshold.
    """
    w, h = 160, 90
    # Colour, not grey: a glow from blue to white at the same brightness is
    # plainly visible, but invisible in greyscale.
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    rgb = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.int16)
    if len(rgb) < 2:
        return []
    fr = rgb   # differences below take the largest channel change per pixel
    changed = (np.abs(np.diff(fr, axis=0)).max(axis=3) > 6).sum(axis=(1, 2)) >= 3
    # Slow fades change only a little per frame: also compare with the frame
    # a quarter second earlier, so gradual motion counts as motion.
    lag = max(1, fps // 4)
    if len(fr) > lag:
        slow = (np.abs(fr[lag:] - fr[:-lag]).max(axis=3) > 6).sum(axis=(1, 2)) >= 3
        changed[lag - 1:] |= slow
    out, run_start = [], 0
    for i, c in enumerate(list(changed) + [True]):
        if c:
            if (i - run_start) / fps > limit:
                out.append((run_start / fps, i / fps))
            run_start = i + 1
    return out


SNAP_ENERGY = 1500  # summed grey change (160x90) in ONE frame, alone, that counts as a snap


def snaps(f: Path, fps: int) -> list[float]:
    """Times where a big part of the picture changes in a single frame while the
    frames around it barely change: something appeared, vanished, brightened or
    jumped without an animation (owner, 2026-12-18: 'it jerks')."""
    w, h = 160, 90
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"scale={w}:{h}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
    if len(fr) < 4:
        return []
    df = np.abs(np.diff(fr, axis=0))
    # Change "energy" per frame: a smooth fade or move spreads it over many
    # frames, a snap puts it all in one. (Counting pixels over a threshold
    # flagged ordinary fades: each pixel crosses the threshold in one frame.)
    e = np.where(df > 8, df, 0).sum(axis=(1, 2))
    out = []
    for k in range(1, len(e) - 1):
        if e[k] >= SNAP_ENERGY and e[k] > 4 * max(e[k - 1], e[k + 1]):
            ys, xs = np.nonzero(df[k] > 30)
            if len(xs) and xs.max() - xs.min() <= 30 and ys.max() - ys.min() <= 12:
                continue   # a compact change: a counter's digits ticking over
            out.append(round((k + 1) / fps, 2))
    return out


def _probe(f: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
         "-show_entries", "stream=nb_read_frames,r_frame_rate,avg_frame_rate",
         "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)["streams"][0]


def frame_at(f: Path, index: int, w: int, h: int) -> np.ndarray:
    """Decode exactly frame number `index` (0-based) as an RGB uint8 array."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(f), "-vf", f"select=eq(n\\,{index})",
         "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)


def _sheet(frames: list[np.ndarray], cols: int = 4) -> Image.Image:
    h, w = frames[0].shape[:2]
    s = 0.5 if w > 1000 else 1.0
    tw, th = int(w * s), int(h * s)
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * th), (40, 40, 40))
    for i, fr in enumerate(frames):
        sheet.paste(Image.fromarray(fr).resize((tw, th)), ((i % cols) * tw, (i // cols) * th))
    return sheet


def main(path: str, quality: str = "draft") -> bool:
    video = load(path)
    q = video.q(quality)
    w, h, fps = q["width"], q["height"], q["fps"]
    tl = json.loads((video.build / "timeline.json").read_text())
    qd = video.qdir(quality)
    out = qd / "qa"
    (out / "boundaries").mkdir(parents=True, exist_ok=True)
    (out / "motion").mkdir(parents=True, exist_ok=True)
    logs = {}
    for s in tl["scenes"]:
        lf = qd / "logs" / f"{s['id']}.json"
        logs[s["id"]] = json.loads(lf.read_text()) if lf.exists() else None

    rep = ["# QA report", "", f"Quality: {quality} ({w}x{h} @ {fps} fps)", ""]
    fails = 0

    # 1. Frame counts and constant frame rate.
    rep += ["## Frame count and frame rate", "", "| Scene | Expected | Actual | CFR | |",
            "|---|---|---|---|---|"]
    counts = {}
    for s in tl["scenes"]:
        f = qd / "scenes" / f"{s['id']}.mp4"
        exp = round(s["duration"] * fps)
        if not f.exists():
            rep.append(f"| {s['id']} | {exp} | missing | | FAIL |"); fails += 1; continue
        p = _probe(f)
        n = int(p["nb_read_frames"])
        counts[s["id"]] = n
        num, den = map(int, p["avg_frame_rate"].split("/"))
        # Constant frame rate: nominal rate exact, average within rounding of
        # the container's timestamps (the assembled file is re-timed to CFR).
        cfr = p["r_frame_rate"] == f"{fps}/1" and abs(num / den - fps) < 0.01
        ok = n == exp and cfr
        fails += not ok
        rep.append(f"| {s['id']} | {exp} | {n} | {'yes' if cfr else 'NO'} | {'ok' if ok else 'FAIL'} |")

    # 1b. Motion density: no long stretches where nothing moves.
    rep += ["", "## Still stretches (nothing moves for more than "
            f"{STILL_LIMIT:g} s)", ""]
    n_still = 0
    for s in tl["scenes"]:
        if s["id"] not in counts or logs.get(s["id"]) is None:
            continue  # placeholders are not checked
        for a, b in still_stretches(qd / "scenes" / f"{s['id']}.mp4", fps):
            n_still += 1
            rep.append(f"- FAIL {s['id']}: {a:.1f}s to {b:.1f}s ({b - a:.1f} s still)")
    fails += n_still
    if not n_still:
        rep.append("- none")

    # 1b0. Snaps: single-frame jumps (a thing popping in, out or across).
    rep += ["", "## Snaps (a big change in one frame, nothing around it)", ""]
    n_snap = 0
    for s in tl["scenes"]:
        if s["id"] not in counts or logs.get(s["id"]) is None:
            continue
        for t in snaps(qd / "scenes" / f"{s['id']}.mp4", fps):
            n_snap += 1
            rep.append(f"- FAIL {s['id']}: snap at {t:.2f}s")
    fails += n_snap
    if not n_snap:
        rep.append("- none")

    # 1b'. Overlaps: text on text, or an arrow through a label (logged by the scenes).
    rep += ["", "## Overlapping or cut-off text", ""]
    n_ov = 0
    for s in tl["scenes"]:
        lg = logs.get(s["id"])
        for o in (lg or {}).get("overlaps", []):
            n_ov += 1
            rep.append(f"- FAIL {s['id']} at {o['start']:.1f}s: {o['what']}")
    fails += n_ov
    if not n_ov:
        rep.append("- none")

    # 1b''. Calm emphasis: no zoom-in/zoom-out pops (owner, 2026-12-18).
    rep += ["", "## Zoom pops (grow/shrink/wiggle emphasis)", ""]
    n_pop = 0
    for s in tl["scenes"]:
        for p in (logs.get(s["id"]) or {}).get("pops", []):
            n_pop += 1
            rep.append(f"- FAIL {s['id']} at {p['t']:.1f}s: {p['what']}")
    fails += n_pop
    if not n_pop:
        rep.append("- none")

    # 1e. Staged text left dim (owner, 2026-12-18): fail when the narration names it.
    rep += ["", "## Text that never lit up", ""]
    n_dim, n_lines = 0, 0
    import re as _re
    for s in tl["scenes"]:
        said = " ".join(w[0] for w in s.get("words", [])).lower()
        for d in (logs.get(s["id"]) or {}).get("dim", []):
            words = _re.findall(r"[a-zA-Z]{4,}", d["text"].lower())
            named = any(w in said for w in words)
            n_dim += named
            n_lines += 1
            rep.append(f"- {'FAIL' if named else 'WARN'} {s['id']} {d['start']:.1f}-{d['end']:.1f}s: "
                       f"{d['text'][:50]!r} never brighter than {d['max']:.0%}")
    fails += n_dim
    if not n_lines:
        rep.append("- none")

    # 1c. Voice: no sentence read in a different accent, pitch or speed.
    rep += ["", "## Voice consistency (audio/voice_report.md)", ""]
    vr = video.build / "audio" / "voice_report.md"
    vflags = [l for l in vr.read_text().splitlines() if l.startswith("- VOICE")] if vr.exists() else []
    for l in vflags:
        rep.append(l.replace("- VOICE", "- FAIL", 1))
    fails += len(vflags)
    if not vflags:
        rep.append("- none" if vr.exists() else "- not checked (run narrate)")

    # 2. Sync: every cue used, each within one frame of its word.
    rep += ["", "## Sync", ""]
    for s in tl["scenes"]:
        lg = logs[s["id"]]
        if lg is None:
            if s["cues"]:
                rep.append(f"- {s['id']}: not animated yet ({len(s['cues'])} cues unused)")
            continue
        used = {c["cue"]: c for c in lg["cues"]}
        for name, t in s["cues"].items():
            if name not in used:
                rep.append(f"- WARN {s['id']}: cue `{name}` is never used by the animation")
                continue
            c = used[name]
            err = c["frame"] - round((t - c["lead"]) * fps)
            if abs(err) > round(0.2 * fps):          # 0.2 s: 6 frames at 30 fps, 12 at 60
                fails += 1
                rep.append(f"- FAIL {s['id']}: cue `{name}` is {err} frames off")
            elif abs(err) > 1:
                rep.append(f"- WARN {s['id']}: cue `{name}` starts {err} frames late (under 0.2 s)")
            # Rendered check: something must visibly change within 3 frames of the cue.
            if c.get("animated") and s["id"] in counts:
                k = c["frame"]
                f = qd / "scenes" / f"{s['id']}.mp4"
                before = frame_at(f, max(0, k - 1), w, h).astype(np.int16)
                after = frame_at(f, min(counts[s["id"]] - 1, k + 3), w, h).astype(np.int16)
                if (np.abs(after - before).max(axis=2) > 12).sum() < 20:
                    rep.append(f"- WARN {s['id']}: nothing visibly changes at cue `{name}`")
    rep.append("- Checked every cue against the narration word times and the "
               "rendered frames around it.")

    # 3. Boundaries: paired decoded frames + recorded anchor states.
    rep += ["", "## Scene boundaries", "", "| From | To | Mean diff | Anchors | |",
            "|---|---|---|---|---|"]
    declared = {(b["from"], b["to"]): b.get("anchors", []) for b in video.boundaries}
    prev_of = {b["id"]: a["id"] for a, b in zip(tl["scenes"], tl["scenes"][1:])}
    for a, b in zip(tl["scenes"], tl["scenes"][1:]):
        ia, ib = a["id"], b["id"]
        if ia not in counts or ib not in counts:
            continue
        last = frame_at(qd / "scenes" / f"{ia}.mp4", counts[ia] - 1, w, h)
        first = frame_at(qd / "scenes" / f"{ib}.mp4", 0, w, h)
        diff = np.abs(last.astype(np.int16) - first.astype(np.int16))
        md = float(diff.mean())
        vis = np.clip(diff * 4, 0, 255).astype(np.uint8)
        _sheet([last, first, vis], cols=3).save(out / "boundaries" / f"{ia}__{ib}.png")
        notes = []
        la, lb = logs[ia], logs[ib]
        # A title card sits between two scenes that share anchors: the card
        # shows the one's last frame and the other's first, and the anchors
        # are compared across it (checked at the card's far side).
        pair = (ia, ib)
        if "title" in b:
            pair = None
        elif "title" in a and prev_of.get(ia):
            pair = (prev_of[ia], ib)
            la = logs.get(prev_of[ia])
        for name in (declared.get(pair, []) if pair else []):
            sa = la and la["anchors"].get("end", {}).get(name)
            sb = lb and lb["anchors"].get("start", {}).get(name)
            if not (sa and sb):
                notes.append(f"`{name}` not recorded"); continue
            notes += [f"`{name}` {d}" for d in compare(sa, sb)]
        if la and lb and la["camera"].get("end") and lb["camera"].get("start") \
                and la["camera"]["end"] != lb["camera"]["start"]:
            notes.append("camera pose differs")
        ok = md <= BOUNDARY_TOL and not notes
        fails += not ok
        rep.append(f"| {ia} | {ib} | {md:.2f} | {'; '.join(notes) or 'match'} | "
                   f"{'ok' if ok else 'FAIL'} |")

    # 4. Motion windows: sampled frames across the whole motion + full-speed clip.
    rep += ["", "## Motion windows (review the images and clips)", ""]
    narration = video.build / "audio" / "narration.wav"
    for s in tl["scenes"]:
        lg = logs[s["id"]]
        if not lg or s["id"] not in counts:
            continue
        f = qd / "scenes" / f"{s['id']}.mp4"
        for m in lg["motion"]:
            a = round(m["start"] * fps)
            b = min(counts[s["id"]] - 1, round(m["end"] * fps))
            idx = np.unique(np.linspace(a, b, SAMPLES).round().astype(int))
            frames = [frame_at(f, int(i), w, h) for i in idx]
            stem = f"{s['id']}__{m['name']}"
            _sheet(frames).save(out / "motion" / f"{stem}.png")
            pad = 0.5
            t0 = max(0.0, m["start"] - pad)
            dur = m["end"] - m["start"] + 2 * pad
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0}", "-t", f"{dur}",
                            "-i", str(f), "-ss", f"{s['start'] + t0}", "-t", f"{dur}",
                            "-i", str(narration), "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-crf", "20", "-r", str(fps),
                            "-c:a", "aac", str(out / "motion" / f"{stem}.mp4")], check=True)
            rep.append(f"- `{stem}`: {m['start']:.2f}s to {m['end']:.2f}s, "
                       f"{len(idx)} frames sampled")
    rep += ["", f"**{'PASS' if not fails else f'{fails} FAILURE(S)'}** "
                "(automated checks only; human review of images and clips still required)"]
    (out / "report.md").write_text("\n".join(rep) + "\n")
    print("\n".join(rep[-1:]), f"-> {out / 'report.md'}")
    return fails == 0
