"""Assembly: scenes + master narration (+ shared outro) -> one CFR video."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from .project import QUALITY, SHARED, Video, load


def _encode_args(quality: str) -> list[str]:
    fps = QUALITY[quality]["fps"]
    crf = "16" if quality == "final" else "23"
    return ["-c:v", "libx264", "-preset", "slow" if quality == "final" else "veryfast",
            "-crf", crf, "-pix_fmt", "yuv420p", "-r", str(fps), "-fps_mode", "cfr",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]


def assemble_project(video: Video, quality: str, scenes: list[str] | None = None,
                     out: Path | None = None) -> Path:
    """Join scenes with the narration and burn in the subtitles.

    `scenes` (consecutive ids) builds a preview of part of the video.
    """
    from . import subtitles
    tl = json.loads((video.build / "timeline.json").read_text())
    qd = video.qdir(quality)
    chosen = [s for s in tl["scenes"] if scenes is None or s["id"] in scenes]
    if not chosen:
        raise ValueError("no matching scenes")
    lo = chosen[0]["start"]
    hi = chosen[-1]["start"] + chosen[-1]["duration"]
    lst = qd / "concat.txt"
    lst.write_text("".join(f"file 'scenes/{s['id']}.mp4'\n" for s in chosen))
    _, ass = subtitles.write(video, qd / "subtitles", window=(lo, hi) if scenes else None)
    if scenes is None:
        subtitles.write(video, video.dir / "publish")  # .srt for YouTube
    out = out or qd / f"{video.slug}_body.mp4"
    # Narration + ducked background music for exactly this stretch of the video.
    from . import music
    audio = qd / f"{out.stem}_mix.wav"
    stats = music.mix(video, lo, hi, audio)
    (qd / f"{out.stem}_audio.json").write_text(json.dumps(stats, indent=1))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-i", str(audio),
                    "-map", "0:v", "-map", "1:a", "-vf", subtitles.burn_filter(ass),
                    *_encode_args(quality), "-t", f"{hi - lo:.3f}", str(out)], check=True)
    return out


SHARE_DIR = Path.home() / "Videos" / "Riemann previews"


def share(out: Path, version: int, label: str) -> Path:
    """Copy a preview to the owner's Videos folder as 'v<N> - <label>.mp4'.

    The owner finds videos there (not in the build folder); older versions
    are never overwritten.
    """
    import shutil
    SHARE_DIR.mkdir(parents=True, exist_ok=True)
    dst = SHARE_DIR / f"v{version} - {label}.mp4"
    if dst.exists():
        raise FileExistsError(f"{dst} exists: use the next version number")
    shutil.copy2(out, dst)
    print(f"shared {dst.as_uri()}")
    return dst


def preview(path: str, scenes: list[str], quality: str = "draft", version: int | None = None,
            label: str | None = None) -> Path:
    video = load(path)
    out = video.qdir(quality) / f"preview_{scenes[0]}__{scenes[-1]}.mp4"
    assemble_project(video, quality, scenes, out)
    print(f"wrote {out}")
    if version is not None:
        share(out, version, label or f"{scenes[0]} to {scenes[-1]}")
    return out


def main(path: str, quality: str = "draft") -> Path:
    video = load(path)
    body = assemble_project(video, quality)
    parts = [body]
    if video.outro:
        outro = SHARED / "outro" / "build" / quality / "outro_body.mp4"
        if not outro.exists():
            raise FileNotFoundError(
                f"{outro} missing: run `python -m mathvid all shared/outro "
                f"--quality {quality}` first")
        parts.append(outro)
    final = video.qdir(quality) / f"{video.slug}.mp4"
    if len(parts) == 1:
        body.replace(final)
    else:
        lst = video.qdir(quality) / "parts.txt"
        lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                        "-i", str(lst), *_encode_args(quality), str(final)], check=True)
    print(f"wrote {final}")
    return final
