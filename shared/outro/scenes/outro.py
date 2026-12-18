"""Shared outro. Left half: message. Right half: kept clear for end-screen cards."""
from manim import (DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, Indicate,
                   RoundedRectangle, Text, VGroup, Write)

from mathvid import theme
from mathvid.synced import SyncedScene


class Outro(SyncedScene):
    scene_id = "outro"

    def construct(self):
        thanks = Text("Thanks for watching", font_size=theme.TITLE_SIZE * 0.7,
                      color=theme.TEXT).to_edge(LEFT, buff=1).shift(UP * 1.5)
        dots = VGroup(*[Circle(0.08, color=c, fill_opacity=1)
                        for c in (theme.PRIME, theme.CURVE, theme.CRITICAL_LINE)]
                      ).arrange(RIGHT, buff=0.25).next_to(thanks, DOWN, aligned_edge=LEFT)
        self.play(FadeIn(thanks, shift=UP * 0.2), run_time=1.0)
        sub = RoundedRectangle(corner_radius=0.2, width=3.6, height=0.9,
                               color=theme.HIGHLIGHT, fill_opacity=0.15)
        sub_t = Text("Subscribe", font_size=theme.TEXT_SIZE, color=theme.TEXT).move_to(sub)
        sub_g = VGroup(sub, sub_t).next_to(dots, DOWN, buff=0.8, aligned_edge=LEFT)
        self.play(FadeIn(dots, lag_ratio=0.3), run_time=0.8)
        self.pulse("subscribe", dots)
        self.at("subscribe", Create(sub), FadeIn(sub_t), run_time=0.8)
        self.motion_window("subscribe_in", self.cue("subscribe"), self.cue("subscribe") + 0.8)
        slots = VGroup(*[RoundedRectangle(corner_radius=0.15, width=4.6, height=2.6,
                                          color=theme.MUTED, stroke_width=theme.THIN_STROKE)
                         for _ in range(2)]).arrange(DOWN, buff=0.4).to_edge(RIGHT, buff=0.8)
        self.pulse("others", sub_g, dots)
        self.at("others", Create(slots), run_time=1.2)
        self.pulse(None, sub_g, dots)
        self.finish()

    def pulse(self, cue, *mobs):
        """Gentle, slow pulses (a still frame longer than 2.5 s reads as frozen)."""
        end = self.cue(cue) if cue else self.timeline["duration"]
        t = end - self.now - 0.05
        if t < 0.3:
            return
        n = max(1, int(t // 1.8) + 1)
        for _ in range(n):
            self.play(*[Indicate(m, color=theme.HIGHLIGHT, scale_factor=1.06) for m in mobs], run_time=t / n)
