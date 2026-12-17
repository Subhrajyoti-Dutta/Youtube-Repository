"""Chapter 0: the question worth a million dollars."""
from manim import (DOWN, LEFT, RIGHT, UP, AnimationGroup, Create, FadeIn, FadeOut,
                   Integer, LaggedStart, MathTex, Rectangle, RoundedRectangle, Text,
                   Transform, VGroup, Write, linear, rate_functions)
from manim import ChangeDecimalToValue, DecimalNumber, TracedPath, FunctionGraph
import numpy as np

from anchors import PRIMES, count_readout, prime_dot, prime_dots, prime_label, stage
from mathvid import theme
from mathvid.synced import SyncedScene

DIM = 0.3
DIM_SHIFT = DOWN * 1.6


def dimmed(mob):
    """Dim by scaling existing opacities (keeps zero fills at zero)."""
    return mob.fade(1 - DIM).shift(DIM_SHIFT)


class IntroPrimes(SyncedScene):
    scene_id = "intro_primes"

    def construct(self):
        ax = stage()
        self.play(FadeIn(ax.x_axis), run_time=1.0)
        dots, labels = {}, {}
        for word, p in [("two", 2), ("three", 3), ("five", 5), ("seven", 7),
                        ("eleven", 11), ("thirteen", 13)]:
            dots[p], labels[p] = prime_dot(ax, p), prime_label(ax, p)
            self.at(word, FadeIn(dots[p], scale=0.5), FadeIn(labels[p], shift=DOWN * 0.15),
                    run_time=0.35)

        # "molecules": 12 = 2 x 2 x 3 (illustration of building numbers from primes)
        eq = MathTex("12", "=", "2", r"\times", "2", r"\times", "3", font_size=56)
        eq.set_color(theme.TEXT)
        for i in (2, 4, 6):
            eq[i].set_color(theme.PRIME)
        eq.move_to(UP * 2.4)
        self.at("molecules", Write(eq), run_time=1.2)
        self.motion_window("molecules", self.cue("molecules"), self.cue("molecules") + 1.2)

        # "where is the next one": retire the equation, ask, then reveal the rest.
        q = Text("?", font_size=56, color=theme.HIGHLIGHT).next_to(ax.c2p(17, 0), UP, buff=0.25)
        self.at("next", FadeOut(eq, shift=UP * 0.2), run_time=theme.LABEL_RETIRE_TIME)
        self.play(FadeIn(q, shift=DOWN * 0.2), run_time=0.5)
        self.wait(1.2)
        rest = [p for p in PRIMES if 13 < p <= 40]
        all_dots = prime_dots(ax)
        new = VGroup(*[d for d, p in zip(all_dots, [p for p in PRIMES if p <= 40]) if p > 13])
        t0 = self.now
        self.play(FadeOut(q), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(d, scale=0.5) for d in new], lag_ratio=0.5), run_time=2.4)
        self.motion_window("rest_of_primes", t0, self.now)
        # Labels retire: the anchor is the bare line with dots.
        self.play(*[FadeOut(l) for l in labels.values()], run_time=theme.LABEL_RETIRE_TIME)
        line = VGroup(ax.x_axis, *dots.values(), *new)
        self.record_anchor("prime_line", line, "end")
        self.finish()


class IntroStakes(SyncedScene):
    scene_id = "intro_stakes"

    def construct(self):
        ax = stage()
        line = VGroup(ax.x_axis, prime_dots(ax))
        self.add(line)
        self.record_anchor("prime_line", line, "start")
        year = Text("1859", font_size=72, color=theme.TEXT).move_to(UP * 2.3)
        self.at("year", line.animate.fade(1 - DIM).shift(DIM_SHIFT),
                FadeIn(year, shift=DOWN * 0.2), run_time=0.8)

        pages = VGroup(*[RoundedRectangle(corner_radius=0.05, width=1.1, height=1.45,
                                          stroke_color=theme.MUTED, stroke_width=1.5,
                                          fill_color="#1A2030", fill_opacity=1)
                         for _ in range(8)])
        for i, pg in enumerate(pages):
            pg.shift(RIGHT * 0.06 * i + DOWN * 0.05 * i)
        pages.move_to(UP * 0.4)
        lines = VGroup(*[Rectangle(width=0.8, height=0.025, stroke_width=0, fill_color=theme.MUTED,
                                   fill_opacity=0.6).move_to(pages[-1].get_top() + DOWN * (0.25 + 0.12 * k))
                         for k in range(9)])
        paper = VGroup(pages, lines)
        self.play(year.animate.scale(0.6).next_to(paper, UP, buff=0.35),
                  LaggedStart(*[FadeIn(p) for p in pages], lag_ratio=0.15), FadeIn(lines),
                  run_time=1.4)

        glow = lines[5].copy().set_fill(theme.HIGHLIGHT, opacity=1)
        quote = VGroup(Text("\u201csehr wahrscheinlich\u201d", font_size=30, slant="ITALIC",
                            color=theme.HIGHLIGHT),
                       Text("very likely", font_size=28, color=theme.TEXT)).arrange(DOWN, buff=0.15)
        quote.next_to(paper, RIGHT, buff=0.5)
        self.at("sentence", FadeIn(glow), run_time=0.5)
        self.play(FadeIn(quote, shift=LEFT * 0.2), run_time=0.8)

        prize = DecimalNumber(0, num_decimal_places=0, group_with_commas=True, font_size=54,
                              color=theme.PRIME, unit=None)
        dollar = Text("$", font_size=50, color=theme.PRIME)
        pz = VGroup(dollar, prize).arrange(RIGHT, buff=0.1).next_to(paper, LEFT, buff=0.8)
        self.at("prize", FadeIn(pz), run_time=0.4)
        self.play(ChangeDecimalToValue(prize, 1_000_000, rate_func=rate_functions.ease_out_cubic),
                  run_time=1.6)

        # "most important": everything shrinks to a small paper icon (kept as a callback).
        icon = VGroup(paper, glow)
        self.at("important", FadeOut(quote), FadeOut(pz), FadeOut(year),
                icon.animate.scale(0.45).to_corner(UP + LEFT, buff=0.5), run_time=1.2)
        self.record_anchor("paper_icon", icon, "end")
        self.play(FadeOut(icon), run_time=1.0)
        self.record_anchor("prime_line_dim", line, "end")
        self.finish()


class IntroPromise(SyncedScene):
    scene_id = "intro_promise"

    def construct(self):
        ax = stage()
        line = VGroup(ax.x_axis, prime_dots(ax))
        dimmed(line)
        self.add(line)
        self.record_anchor("prime_line_dim", line, "start")
        fresh_ax = stage()
        fresh = VGroup(fresh_ax.x_axis, prime_dots(fresh_ax))
        self.play(Transform(line, fresh), run_time=1.2)

        # "music": an illustrative wave passes through the line (not mathematics yet).
        x0, x1 = ax.c2p(0, 0)[0], ax.c2p(40, 0)[0]
        y0 = ax.c2p(0, 0)[1]
        wave = FunctionGraph(lambda x: y0 + 0.35 * np.sin(2.2 * x), x_range=[x0, x1],
                             color=theme.CURVE, stroke_width=theme.STROKE)
        self.at("music", Create(wave), run_time=1.6, rate_func=linear)
        self.motion_window("music_wave", self.cue("music"), self.cue("music") + 2.6)
        self.play(FadeOut(wave), run_time=1.0)

        counter = count_readout(0)
        self.at("counting", FadeIn(counter, shift=DOWN * 0.15), run_time=0.6)
        self.record_anchor("count_start", VGroup(line, counter), "end")
        self.finish()
