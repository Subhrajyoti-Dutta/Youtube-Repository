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


def assemble_project(video: Video, quality: str) -> Path:
    tl = json.loads((video.build / "timeline.json").read_text())
    qd = video.qdir(quality)
    lst = qd / "concat.txt"
    lst.write_text("".join(f"file 'scenes/{s['id']}.mp4'\n" for s in tl["scenes"]))
    out = qd / f"{video.slug}_body.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
                    "-i", str(lst), "-i", str(video.build / "audio" / "narration.wav"),
                    "-map", "0:v", "-map", "1:a", *_encode_args(quality),
                    "-t", str(tl["total"]), str(out)], check=True)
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
