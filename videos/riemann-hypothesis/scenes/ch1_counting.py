"""Chapter 1: counting primes."""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Create, DashedVMobject, DoubleArrow, FadeIn,
                   FadeOut, Integer, LaggedStart, Line, MathTex, Rectangle, Text,
                   Triangle, ValueTracker, VGroup, VMobject, Write, always_redraw,
                   linear, rate_functions, smooth)

from anchors import (dim_veil, PRIMES, count_readout, data, nice_step, pi_of, prime_dots, stage,
                     staircase, staircase_points, window_view)
from mathvid import theme
from mathvid.synced import SyncedScene


class Ch1Staircase(SyncedScene):
    scene_id = "ch1_staircase"

    def construct(self):
        ax = stage()
        dots = prime_dots(ax)
        counter = count_readout(0)
        self.add(ax.x_axis, dots, counter)
        self.record_anchor("count_start", VGroup(VGroup(ax.x_axis, dots), counter), "start")

        x = ValueTracker(0.0)
        walker = always_redraw(lambda: Triangle(color=theme.TEXT, fill_opacity=1)
                               .scale(0.09).rotate(np.pi).next_to(ax.c2p(x.get_value(), 0), UP, buff=0.12))
        stair = always_redraw(lambda: VMobject(color=theme.PRIME, stroke_width=theme.STROKE)
                              .set_points_as_corners(staircase_points(ax, max(x.get_value(), 1e-3))))
        num = counter[1]
        num.add_updater(lambda m: m.set_value(pi_of(x.get_value())))
        self.play(FadeIn(walker), run_time=0.4)
        self.add(stair)
        y_axis = ax.y_axis.copy().set_stroke(opacity=1)
        for word, n in [("one", 1), ("two", 2), ("three", 3), ("four", 4), ("five", 5), ("seven", 7)]:
            self.at(word, x.animate.set_value(n), run_time=0.45, rate_func=smooth)
            if word == "two":
                self.play(FadeIn(y_axis), run_time=0.4)
        t0 = self.cue("staircase")
        self.at("staircase", x.animate.set_value(40), run_time=5.0, rate_func=linear)
        self.motion_window("walk_to_40", t0, t0 + 5.0)
        lab = MathTex(r"\pi(x)", "=", r"\text{number of primes up to } x", font_size=40)
        lab[0].set_color(theme.PRIME)
        lab.to_corner(UP + RIGHT, buff=0.6)
        self.at("pi", Write(lab), run_time=1.2)
        self.at("picture", FadeOut(lab[1:]), lab[0].animate.to_corner(UP + RIGHT, buff=0.6),
                run_time=0.8)
        num.clear_updaters()
        walker.clear_updaters()
        stair.clear_updaters()
        # Retire the walker, counter and label; hand over the bare staircase view.
        self.play(FadeOut(walker), FadeOut(counter), FadeOut(lab[0]), run_time=0.6)
        final = VGroup(ax, staircase(ax), dots)
        ax.y_axis.set_stroke(opacity=1)
        self.remove(stair, y_axis)
        self.add(final)
        self.record_anchor("stair40_view", final, "end")
        self.finish()


def morph_window(scene, a, b, run_time, current=None, rate_func=smooth, log_zoom=True):
    """Continuous zoom/pan between windows (lo, hi), redrawing each frame.

    `current` (the view on screen now) is removed first so no geometry is ever
    duplicated during the zoom.
    """
    fam = set(current.get_family()) if current is not None else set()
    stale = [m for m in scene.mobjects
             if getattr(m, "window_flag", False) or any(x in fam for x in m.get_family())]
    scene.remove(*stale)
    t = ValueTracker(0.0)

    def view():
        s = rate_func(t.get_value())
        if log_zoom:
            w = np.exp(np.log(a[1] - a[0]) * (1 - s) + np.log(b[1] - b[0]) * s)
        else:
            w = (a[1] - a[0]) * (1 - s) + (b[1] - b[0]) * s
        wa, wb = a[1] - a[0], b[1] - b[0]
        if s <= 0:
            return window_view(*a)
        if s >= 1:
            return window_view(*b)
        if abs(wb - wa) > 1e-9:
            # The left edge moves in proportion to the change of width, so a
            # zoom anchored at 0 stays anchored at 0 (no sideways drift).
            lo = a[0] + (b[0] - a[0]) * (w - wa) / (wb - wa)
        else:
            lo = a[0] + (b[0] - a[0]) * s
        lo = max(0.0, lo)
        return window_view(lo, lo + w)

    v = always_redraw(view)
    scene.add(v)
    scene.play(t.animate(rate_func=linear).set_value(1), run_time=run_time)
    v.clear_updaters()
    scene.remove(v)
    final = window_view(*b)
    scene.add(final)
    return final


def question_card():
    return Text("Do primes ever run out?", font_size=40, color=theme.HIGHLIGHT).to_edge(UP, buff=0.7)


class Ch1Irregular(SyncedScene):
    scene_id = "ch1_irregular"

    def construct(self):
        start = window_view(0, 40)
        self.add(start)
        self.record_anchor("stair40_view", start, "start")
        t0 = self.now
        v = morph_window(self, (0, 40), (8, 16), run_time=2.0, current=start)
        self.motion_window("zoom_to_11_13", t0, self.now)
        pair = VGroup(*[v[2][i] for i, p in enumerate([p for p in PRIMES if 8 < p <= 16]) if p in (11, 13)])
        self.at("eleven", pair.animate.scale(1.8).set_color(theme.HIGHLIGHT), run_time=0.5)
        self.play(pair.animate.scale(1 / 1.8).set_color(theme.PRIME), run_time=0.5)
        t0 = self.now
        mid = morph_window(self, (8, 16), (0, 1000), run_time=2.2, current=v)
        v = morph_window(self, (0, 1000), (884, 910), run_time=2.2, current=mid)
        self.motion_window("glide_to_gap", t0, self.now)
        ax = v[0]
        y0 = ax.y_range[0]
        gap = VGroup(*[Line(ax.c2p(n, y0), ax.c2p(n, y0 + 0.4), color=theme.COMPOSITE,
                            stroke_width=theme.THIN_STROKE) for n in range(888, 907)])
        self.at("gap", LaggedStart(*[FadeIn(g) for g in gap], lag_ratio=0.3), run_time=2.0)
        lab = Text("19 numbers, no primes", font_size=30, color=theme.MUTED)
        lab.next_to(gap, UP, buff=1.2)
        self.play(FadeIn(lab, shift=DOWN * 0.1), run_time=0.6)
        self.at("forever", FadeOut(gap), FadeOut(lab), run_time=theme.LABEL_RETIRE_TIME)
        t0 = self.now
        wide = morph_window(self, (884, 910), (0, 1000), run_time=1.8, current=v)
        self.motion_window("back_to_1000", t0, self.now)
        q = question_card()
        self.play(FadeIn(q, shift=DOWN * 0.15), run_time=0.5)
        self.record_anchor("question_card", q, "end")
        self.record_anchor("stair1000", wide, "end")
        self.finish()


class Ch1Infinite(SyncedScene):
    scene_id = "ch1_infinite"

    def construct(self):
        wide = window_view(0, 1000)
        q = question_card()
        self.add(wide, q)
        self.record_anchor("stair1000", wide, "start")
        self.record_anchor("question_card", q, "start")
        self.play(FadeOut(q), run_time=theme.LABEL_RETIRE_TIME)
        veil = dim_veil()
        self.at("theorem", FadeIn(veil), run_time=0.8)
        badge = Text("THEOREM  (Euclid, about 300 BC)", font_size=26, color=theme.CURVE_2)
        badge.to_edge(UP, buff=0.5)
        self.play(FadeIn(badge), run_time=0.5)
        lst = MathTex("2", ",", "3", ",", "5", font_size=64, color=theme.PRIME).move_to(UP * 1.4)
        self.at("list", FadeIn(lst, shift=DOWN * 0.2), run_time=0.6)
        prod = MathTex(r"2 \times 3 \times 5", "=", "30", font_size=64).move_to(UP * 1.4)
        prod[0].set_color(theme.PRIME)
        self.at("multiply", lst.animate.become(prod), run_time=0.9)
        plus = MathTex("30", "+", "1", "=", "31", font_size=64).move_to(UP * 1.4)
        self.at("add", lst.animate.become(plus), run_time=0.9)
        rems = VGroup(*[MathTex(rf"31 \div {p} \;\to\; \text{{remainder }} 1", font_size=40)
                        for p in (2, 3, 5)]).arrange(DOWN, buff=0.3).move_to(DOWN * 0.8)
        for r in rems:
            r[0][3].set_color(theme.PRIME)
        self.at("remainder", LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rems],
                                         lag_ratio=0.6), run_time=2.4)
        new = MathTex("2", ",", "3", ",", "5", ",", "31", font_size=64, color=theme.PRIME)
        new.move_to(UP * 1.4)
        self.at("missing", FadeOut(rems), lst.animate.become(new), run_time=1.0)
        self.motion_window("list_grows", self.cue("missing"), self.cue("missing") + 1.0)
        self.hold(1.0, reserve=1.0)
        self.play(FadeOut(lst), FadeOut(badge), FadeOut(veil), run_time=1.0)
        self.record_anchor("stair1000", wide, "end")
        self.finish()


class Ch1ZoomOut(SyncedScene):
    scene_id = "ch1_zoom_out"

    def construct(self):
        v = window_view(0, 1000)
        self.add(v)
        self.record_anchor("stair1000", v, "start")
        read = VGroup(Text("primes up to", font_size=28, color=theme.MUTED),
                      Text("", font_size=28), Text("", font_size=36, color=theme.PRIME))

        def show(xv, n):
            r = VGroup(Text(f"primes up to {xv:,}:", font_size=28, color=theme.MUTED),
                       Text(f"{n:,}", font_size=36, color=theme.PRIME)).arrange(RIGHT, buff=0.25)
            return r.to_corner(UP + LEFT, buff=0.6)

        # Zoom in to 0..100 first so "one hundred" has its own picture.
        v = morph_window(self, (0, 1000), (0, 100), run_time=1.2, current=v)
        r = show(100, 25)
        self.at("hundred", FadeIn(r), run_time=0.5)
        # Arrive at 0..1000 exactly as the narrator says "thousand".
        self.wait_until(max(self.now, self.cue("thousand") - 1.5))
        t0 = self.now
        v = morph_window(self, (0, 100), (0, 1000), run_time=1.5, current=v)
        self.at("thousand", r.animate.become(show(1000, 168)), run_time=0.5)
        self.at("million", r.animate.become(show(1_000_000, 78498)), run_time=0.5)
        v = morph_window(self, (0, 1000), (0, 1_000_000), run_time=4.0, current=v)
        self.motion_window("zoom_out_to_million", t0, self.now)
        ax = v[0]
        smooth_lab = Text("from far away: smooth", font_size=28, color=theme.MUTED)
        smooth_lab.move_to(ax.c2p(250_000, 60_000))
        self.at("smooth", FadeIn(smooth_lab, shift=DOWN * 0.1), run_time=0.6)
        # "bends": tangent segments show the slope easing off.
        tans = VGroup()
        for x0 in (100_000, 500_000, 900_000):
            y0 = pi_of(x0)
            d = 40_000
            slope = (pi_of(x0 + d) - pi_of(x0 - d)) / (2 * d)
            tans.add(Line(ax.c2p(x0 - 90_000, y0 - slope * 90_000),
                          ax.c2p(x0 + 90_000, y0 + slope * 90_000),
                          color=theme.HIGHLIGHT, stroke_width=theme.THIN_STROKE))
        self.at("bends", LaggedStart(*[Create(t) for t in tans], lag_ratio=0.5), run_time=1.8)
        self.hold(1.0, reserve=0.6)
        self.play(FadeOut(tans), FadeOut(r), FadeOut(smooth_lab), run_time=0.6)
        self.record_anchor("stair_million", v, "end")
        self.finish()


class Ch1Question(SyncedScene):
    scene_id = "ch1_question"

    def construct(self):
        v = window_view(0, 1_000_000)
        self.add(v)
        self.record_anchor("stair_million", v, "start")
        ax = v[0]
        g = data("primes")["pi_grid_1000000"]
        curve = VMobject(stroke_width=theme.STROKE, color=theme.CURVE)
        curve.set_points_smoothly([ax.c2p(x, y) for x, y in zip(g["x"][::50], g["li"][::50]) if x >= 2])
        dashed = DashedVMobject(curve, num_dashes=40).set_opacity(0.7)
        q = Text("?", font_size=44, color=theme.CURVE).next_to(ax.c2p(600_000, pi_of(600_000)), UP + LEFT, buff=0.4)
        self.at("curve", Create(dashed), FadeIn(q), run_time=1.5)
        x0 = 700_000
        arrow = DoubleArrow(ax.c2p(x0, pi_of(x0) - 9000), ax.c2p(x0, pi_of(x0) + 9000),
                            color=theme.HIGHLIGHT, buff=0, stroke_width=3,
                            max_tip_length_to_length_ratio=0.25)
        self.at("stray", FadeIn(arrow), run_time=0.6)
        lab = Text("the Riemann hypothesis", font_size=30, color=theme.HIGHLIGHT)
        lab.next_to(arrow, RIGHT, buff=0.3)
        self.at("rh", FadeIn(lab, shift=LEFT * 0.15), run_time=0.8)
        self.hold(1.0, reserve=0.8)
        self.play(FadeOut(lab), FadeOut(arrow), FadeOut(q), FadeOut(dashed), run_time=0.8)
        self.record_anchor("stair_million", v, "end")
        self.finish()
