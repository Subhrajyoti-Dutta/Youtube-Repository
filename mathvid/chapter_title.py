"""The chapter title card, shared by every video (owner, 2026-12-17).

Before every chapter after the cold open, a short silent card:

        Chapter 3
    ─────────────────        (a thin accent rule that draws out from the middle)
    How wrong is the guess?

The narration pipeline inserts one silent scene `title_chN` before the first
scene of chapter N (mathvid/narrate.py, from the `# chapter:` headers of
narration.md); the renderer draws it with this class after the other scenes,
handing it the previous scene's last frame and the next scene's first frame,
so the card fades out of one and into the other with no hard cut. There are no
words, so no subtitles, and the silence is the chapter's musical breath.

Spec: shared/style/VISUAL_STYLE.md, "Chapter title cards".
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from manim import DOWN, UP, ImageMobject, Line, Text, ValueTracker, VGroup, config, linear

from mathvid import theme
from mathvid.synced import SyncedScene


def _smooth(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _window(t: float, a: float, b: float) -> float:
    """0 before a, 1 after b, an S-curve in between."""
    return _smooth((t - a) / (b - a))


def card(number: int, name: str) -> VGroup:
    """The card itself, centred on the layout grid (static, for tests and stills)."""
    small = Text(f"Chapter {number}", font_size=30, color=theme.MUTED)
    big = Text(name, font_size=58, color=theme.TEXT)
    if big.width > 11.5:
        big.scale_to_fit_width(11.5)
    width = max(big.width, small.width) + 0.8
    rule = Line([-width / 2, 0, 0], [width / 2, 0, 0], color=theme.PRIME, stroke_width=2.5)
    small.move_to(UP * (theme.MAIN_Y + 0.75))
    rule.move_to(UP * (theme.MAIN_Y + 0.3))
    big.move_to(UP * (theme.MAIN_Y - 0.3))
    return VGroup(small, rule, big)


class ChapterTitle(SyncedScene):
    """Drawn for every `title_chN` scene of the timeline (see the module notes)."""

    def construct(self):
        info = self.timeline.get("title") or {"number": 0, "name": "Chapter"}
        D = self.timeline["duration"] or 3.5
        small, rule, big = card(info["number"], info["name"])
        half = rule.width / 2
        cy = rule.get_center()[1]
        T = ValueTracker(0.0)

        def image(key):
            p = os.environ.get(f"MATHVID_TITLE_{key}")
            if not p or not Path(p).exists():
                return None
            im = ImageMobject(p)
            im.stretch_to_fit_width(config.frame_width).stretch_to_fit_height(config.frame_height)
            return im.move_to([0, 0, 0])

        prev, nxt = image("PREV"), image("NEXT")
        # Timings in seconds, scaled to the card's length (3.5 s by default).
        k = D / 3.5
        out_a, out_b = 0.0, 0.6 * k                  # previous scene fades away
        s_a, s_b = 0.45 * k, 1.2 * k                 # "Chapter N" rises in
        r_a, r_b = 0.6 * k, 1.5 * k                  # the rule draws out from the middle
        n_a, n_b = 0.85 * k, 1.75 * k                # the name rises in
        e_a, e_b = 2.75 * k, 3.1 * k                 # the card leaves
        i_a, i_b = 2.95 * k, D - 2.0 / self.fps                      # the next scene fades in
        y_small, y_big = small.get_center()[1], big.get_center()[1]

        def upd_small(m):
            t = T.get_value()
            a = _window(t, s_a, s_b) * (1 - _window(t, e_a, e_b))
            m.set_opacity(a)
            m.move_to([0, y_small - 0.15 * (1 - _window(t, s_a, s_b)) + 0.1 * _window(t, e_a, e_b), 0])

        def upd_big(m):
            t = T.get_value()
            a = _window(t, n_a, n_b) * (1 - _window(t, e_a, e_b))
            m.set_opacity(a)
            # A slow drift while it is on screen: the frame never stands still.
            drift = 0.06 * (t - n_a) / (e_b - n_a)
            m.move_to([0, y_big - 0.2 * (1 - _window(t, n_a, n_b)) + drift
                       + 0.1 * _window(t, e_a, e_b), 0])

        def upd_rule(m):
            t = T.get_value()
            g = max(1e-3, _window(t, r_a, r_b))
            m.put_start_and_end_on([-half * g, cy + 0.1 * _window(t, e_a, e_b), 0],
                                   [half * g, cy + 0.1 * _window(t, e_a, e_b), 0])
            m.set_stroke(opacity=(1 - _window(t, e_a, e_b)) * (1.0 if g > 2e-3 else 0.0))

        for m, f in ((small, upd_small), (big, upd_big), (rule, upd_rule)):
            m.add_updater(f)
            f(m)
            self.add(m)
        if prev is not None:
            prev.add_updater(lambda m: m.set_opacity(1 - _window(T.get_value(), out_a, out_b)))
            self.add(prev)
        if nxt is not None:
            nxt.add_updater(lambda m: m.set_opacity(_window(T.get_value(), i_a, i_b)))
            nxt.set_opacity(0)
            self.add(nxt)
        self.play(T.animate(rate_func=linear).set_value(D), run_time=self.remaining())
        self.finish()
