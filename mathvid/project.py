"""Load a video project (`videos/<slug>/video.toml`) and quality presets."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SHARED = REPO / "shared"

# Scene durations are padded to multiples of 1/30 s so scene boundaries fall on
# exact frames at both 30 fps (draft) and 60 fps (final).
FRAME_GRID = 30

# draft: quick review copies (owner: 480p at 30 fps, but crisp: CRF 16).
# final: the upload master; its size is set per video in video.toml
#        ([render] final = "2160p60" | "1440p60" | "1080p60").
QUALITY = {
    "draft": {"width": 854, "height": 480, "fps": 30, "crf": 16},
    "final": {"width": 3840, "height": 2160, "fps": 60, "crf": 12},
}
FINAL_SIZES = {"2160p60": (3840, 2160, 60), "1440p60": (2560, 1440, 60),
               "1080p60": (1920, 1080, 60)}


@dataclass
class Video:
    dir: Path
    slug: str
    title: str
    voice: str
    rate: str
    pronounce: dict[str, str] = field(default_factory=dict)
    scene_lead: float = 0.4
    scene_tail: float = 0.8
    boundaries: list[dict] = field(default_factory=list)
    outro: bool = True
    final: str = "2160p60"
    preview_folder: str = ""
    title_cards: bool = True       # a "Chapter N" card before every chapter (owner, 2026-12-17)
    title_seconds: float = 3.5

    def q(self, quality: str) -> dict:
        """Render settings for 'draft' or 'final' (final size from video.toml)."""
        q = dict(QUALITY[quality])
        if quality == "final":
            q["width"], q["height"], q["fps"] = FINAL_SIZES[self.final]
        return q

    @property
    def build(self) -> Path:
        return self.dir / "build"

    def qdir(self, quality: str) -> Path:
        return self.build / quality


def _names() -> dict[str, str]:
    """shared/style/pronunciation.toml: how to say names ("=" means as spelled) and voice-only breaths."""
    f = SHARED / "style" / "pronunciation.toml"
    if not f.exists():
        return {}
    t = tomllib.loads(f.read_text())
    names = {**t.get("names", {}), **t.get("breaths", {})}
    return {k: v for k, v in names.items() if v != "="}


def load(path: str | Path) -> Video:
    d = Path(path).resolve()
    cfg = tomllib.loads((d / "video.toml").read_text())
    voice = tomllib.loads((SHARED / "style" / "voice.toml").read_text())
    return Video(
        dir=d,
        slug=d.name,
        title=cfg.get("title", d.name),
        voice=cfg.get("voice", voice["voice"]),
        rate=cfg.get("rate", voice["rate"]),
        pronounce={**_names(), **voice.get("pronounce", {}), **cfg.get("pronounce", {})},
        scene_lead=cfg.get("scene_lead", 0.4),
        scene_tail=cfg.get("scene_tail", 0.8),
        boundaries=cfg.get("boundaries", []),
        outro=cfg.get("outro", True),
        final=cfg.get("render", {}).get("final", "2160p60"),
        preview_folder=cfg.get("render", {}).get("preview_folder", f"{d.name} previews"),
        title_cards=cfg.get("titles", {}).get("enabled", True),
        title_seconds=cfg.get("titles", {}).get("seconds", 3.5),
    )
