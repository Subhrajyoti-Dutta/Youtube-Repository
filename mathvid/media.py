"""Media files (portraits, music) live on the owner's laptop, never in git.

The owner keeps portraits in the work folder `Potraits/` at the repository
root (one file per person, e.g. "Carl Friedrich Gauss.png"); music lives in
`shared/music/`. Each folder's SOURCES.md records every file and where it
came from. `check(video)` lists anything a video needs that is missing, so a
render stops with a clear message instead of a stack trace.
"""
from __future__ import annotations

import re
from pathlib import Path

from .project import REPO, SHARED, Video

PORTRAITS = REPO / "Potraits"          # the owner's folder name, kept as is
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".tif", ".tiff",
             ".mp3", ".wav", ".flac", ".ogg", ".m4a", ".mp4", ".mov")


def find(name: str, video_dir: Path | None = None) -> Path:
    """Locate a media file by name: the owner's Potraits/ folder first, then
    the video's assets/ folder."""
    dirs = [PORTRAITS] + ([video_dir / "assets"] if video_dir else [])
    for d in dirs:
        if (d / name).exists():
            return d / name
    raise FileNotFoundError(
        f"media file '{name}' is missing: put it in {PORTRAITS}/ (see the video's "
        f"assets/SOURCES.md). Media is kept on the laptop, not in GitHub.")


def required(video: Video) -> list[tuple[str, Path]]:
    """(file name, folder it should be in) for every media file the video uses."""
    out = []
    src = video.dir / "assets" / "SOURCES.md"
    if src.exists():
        for name in re.findall(r"`([^`]+)`", src.read_text()):
            if name.lower().endswith(MEDIA_EXT):
                out.append((name, PORTRAITS))
    from . import music
    cfg = music.load_config(video)
    if cfg is not None:
        out += [(t, SHARED / "music") for t in cfg.tracks]
    return out


def check(video: Video) -> list[str]:
    """Human-readable lines for every missing media file (empty if all present)."""
    missing = []
    for name, folder in required(video):
        if folder == PORTRAITS:
            try:
                find(name, video.dir)
                continue
            except FileNotFoundError:
                pass
        elif (folder / name).exists():
            continue
        missing.append(f"missing media: '{name}' -> put it in {folder}/")
    return missing
