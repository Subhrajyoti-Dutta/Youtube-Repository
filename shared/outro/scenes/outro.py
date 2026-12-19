"""Shared outro for every video (owner, 2026-12-18).

Left: the channel's round logo, where YouTube's end-screen "subscribe" element
goes. Right: two slots for end-screen video elements. Sizes follow YouTube's
end-screen elements on a 1920x1080 frame (a video element is about 640x360,
the subscribe circle about 290 px across), so the real elements cover them.

The logo is read from Logo/ in the repository root (any PNG/JPG; kept out of
git). Until it is there, a clean circle stands in for it.
"""
from pathlib import Path

from manim import (DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, Group, ImageMobject,
                   RoundedRectangle, Text, VGroup)

from mathvid import theme
from mathvid.emphasis import Indicate  # calm: colour only, no zoom
from mathvid.synced import SyncedScene

PX = 14.222 / 1920                     # scene units per pixel of a 1080p frame
SLOT_W, SLOT_H = 640 * PX, 360 * PX    # end-screen video element
LOGO_D = 290 * PX                      # end-screen subscribe element (a circle)
LEFT_X, RIGHT_X = -3.7, 3.4
LOGO_DIR = Path(__file__).resolve().parents[3] / "Logo"


def find_logo() -> Path | None:
    if not LOGO_DIR.is_dir():
        return None
    for p in sorted(LOGO_DIR.iterdir()):
        if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            return p
    return None


def round_image(path: Path):
    """The logo, cropped to a centred square and masked to a clean circle."""
    import numpy as np
    from PIL import Image, ImageDraw
    im = Image.open(path).convert("RGBA")
    n = min(im.size)
    l, t = (im.width - n) // 2, (im.height - n) // 2
    im = im.crop((l, t, l + n, t + n))
    k = 4   # draw the mask large, then shrink it: a smooth edge
    m = Image.new("L", (n * k, n * k), 0)
    ImageDraw.Draw(m).ellipse((0, 0, n * k - 1, n * k - 1), fill=255)
    m = m.resize((n, n), Image.LANCZOS)
    a = np.minimum(np.array(im.getchannel("A")), np.array(m))
    im.putalpha(Image.fromarray(a))
    return np.array(im)


def logo_slot():
    ring = Circle(radius=LOGO_D / 2, color=theme.HIGHLIGHT, stroke_width=3).move_to([LEFT_X, 0.1, 0])
    f = find_logo()
    if f is not None:
        img = ImageMobject(round_image(f))
        img.scale_to_fit_width(LOGO_D - 0.06).move_to(ring)
        inner = img
    else:
        inner = Circle(radius=LOGO_D / 2 - 0.08, stroke_width=0, fill_color=theme.HIGHLIGHT,
                       fill_opacity=0.12).move_to(ring)
    return ring, inner


class Outro(SyncedScene):
    scene_id = "outro"

    def construct(self):
        ring, inner = logo_slot()
        thanks = Text("Thanks for Watching", font_size=36, color=theme.TEXT).move_to([LEFT_X, 2.3, 0])
        sub_t = Text("Subscribe", font_size=30, color=theme.TEXT).next_to(ring, DOWN, buff=0.35)
        slots = VGroup(*[RoundedRectangle(corner_radius=0.12, width=SLOT_W, height=SLOT_H,
                                          color=theme.MUTED, stroke_width=theme.THIN_STROKE)
                         for _ in range(2)]).arrange(DOWN, buff=0.45).move_to([RIGHT_X, 0.0, 0])
        self.play(FadeIn(thanks, shift=UP * 0.2), FadeIn(Group(inner)), Create(ring), run_time=1.2)
        self.pulse("subscribe", ring)
        self.at("subscribe", FadeIn(sub_t, shift=UP * 0.1), run_time=0.8)
        self.motion_window("subscribe_in", self.cue("subscribe"), self.cue("subscribe") + 0.8)
        self.pulse("others", ring, sub_t)
        self.at("others", Create(slots), run_time=1.2)
        self.pulse(None, ring, sub_t)
        self.finish()

    def pulse(self, cue, *mobs):
        """Slow colour glows, nothing moves (a still frame longer than 2.5 s reads as frozen)."""
        end = self.cue(cue) if cue else self.timeline["duration"]
        t = end - self.now - 0.05
        if t < 0.3:
            return
        n = max(1, int(t // 1.8) + 1)
        for _ in range(n):
            self.play(*[Indicate(m, color=theme.TEXT) for m in mobs], run_time=t / n)
