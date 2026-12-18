"""Chapter 1: counting primes."""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, UR, Brace, Circumscribe, Create, DashedVMobject,
                   DoubleArrow, FadeIn, FadeOut, Flash, Indicate, Integer, LaggedStart, Line,
                   MathTex, Rectangle, Text, Transform, Triangle, ValueTracker, VGroup,
                   VMobject, Write, always_redraw, linear, smooth, Dot, MoveAlongPath, DashedLine, GrowFromCenter, Arrow, GrowArrow,
                   SurroundingRectangle, FadeTransform, TransformMatchingTex,
                   rate_functions)

from anchors import (PRIMES, count_readout, data, dim_veil, headline, morph_window,
                     number_line, pi_of, prime_dots, short_num, stage, staircase, window_view)
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.synced import SyncedScene

RISE = 0.35  # x-distance over which a step rises (the step visibly grows)


def monotone_path(ts, xs):
    """Smooth, never-backwards interpolation through (t, x) knots
    (Fritsch-Carlson monotone cubic). The walker never stops at a knot."""
    ts, xs = np.asarray(ts, float), np.asarray(xs, float)
    d = np.diff(xs) / np.diff(ts)
    m = np.zeros_like(xs)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(xs) - 1):
        m[i] = 0.0 if d[i - 1] * d[i] <= 0 else 2 / (1 / d[i - 1] + 1 / d[i])

    def f(t):
        if t <= ts[0]:
            return xs[0]
        if t >= ts[-1]:
            return xs[-1]
        i = int(np.searchsorted(ts, t) - 1)
        h = ts[i + 1] - ts[i]
        u = (t - ts[i]) / h
        h00, h10 = 2 * u**3 - 3 * u**2 + 1, u**3 - 2 * u**2 + u
        h01, h11 = -2 * u**3 + 3 * u**2, u**3 - u**2
        return h00 * xs[i] + h10 * h * m[i] + h01 * xs[i + 1] + h11 * h * m[i + 1]
    return f


def staircase_pts(ax, x):
    """Points of the staircase drawn up to x; each step rises smoothly just after its prime."""
    pts, c = [ax.c2p(0, 0)], 0.0
    for p in PRIMES:
        if p > x:
            break
        pts.append(ax.c2p(p, c))
        top = min(1.0, (x - p) / RISE)
        top = top * top * (3 - 2 * top)
        pts.append(ax.c2p(min(x, p + 1e-3), c + top))
        c += top
        if top < 1.0:
            break
    pts.append(ax.c2p(x, c))
    return pts, c


def pen_stroke(ax, x):
    """The staircase so far, with a soft glow and a pen dot at its tip."""
    pts, c = staircase_pts(ax, max(x, 1e-3))
    line = VMobject(color=theme.PRIME, stroke_width=5).set_points_as_corners(pts)
    glow = VMobject(stroke_color=theme.PRIME, stroke_width=14, stroke_opacity=0.15)
    glow.set_points_as_corners(pts)
    tip = ax.c2p(x, c)
    pen = Dot(tip, radius=0.09, color=theme.TEXT)
    halo = Dot(tip, radius=0.18, color=theme.PRIME, fill_opacity=0.3)
    guide = DashedLine(ax.c2p(x, 0), tip, color=theme.MUTED, stroke_width=1.5, dash_length=0.06) \
        if c > 0.05 else VMobject()
    return VGroup(glow, line, guide, halo, pen)


class Ch1Staircase(SyncedScene):
    scene_id = "ch1_staircase"

    def construct(self):
        # Start exactly where the intro ended: the centered line and the counter.
        cax = number_line()
        cdots = prime_dots(cax)
        counter = count_readout(0)
        self.add(cax.x_axis, cdots, counter)
        self.record_anchor("count_start", VGroup(VGroup(cax.x_axis, cdots), counter), "start")

        # "walk": the line settles at the bottom to make room for the count.
        ax = stage()
        dots = prime_dots(ax)
        y_axis = ax.y_axis.copy().set_stroke(opacity=1)
        y_axis.labels.set_opacity(1)
        self.at("walk", Transform(cax.x_axis, ax.x_axis), Transform(cdots, dots), FadeIn(y_axis),
                run_time=1.0)
        self.remove(cax.x_axis, cdots)
        self.add(ax.x_axis, dots)

        # One continuous walk: the pen is at each number exactly when it is said.
        knots = [("running", 0.0), ("one", 1.0), ("two", 2.0), ("three", 3.0), ("four", 4.0),
                 ("five", 5.0), ("seven", 7.0), ("staircase", 13.0), ("stepup", 23.0),
                 ("pi", 40.0)]
        path = monotone_path([self.cue(c) for c, _ in knots], [x for _, x in knots])
        self.mark_cues([c for c, _ in knots] + ["draw"])
        clock = ValueTracker(self.now)
        clock.add_updater(lambda m, dt: m.increment_value(dt))
        x_of = lambda: float(path(clock.get_value()))
        stroke = always_redraw(lambda: pen_stroke(ax, x_of()))
        num = counter[1]
        num.add_updater(lambda m: m.set_value(pi_of(x_of() - RISE / 2)))
        self.add(clock)
        self.at("running", FadeIn(stroke), Circumscribe(counter, color=theme.PRIME, buff=0.1),
                run_time=1.0)
        self.at("stepsup", Flash(dots[0], color=theme.PRIME, flash_radius=0.25), run_time=0.6)
        # "flat": a short marker on the flat step, then it leaves again (it used to stay
        # on the staircase to the end of the scene).
        flat = Line(ax.c2p(3.5, 2), ax.c2p(4.5, 2), color=theme.HIGHLIGHT, stroke_width=8)
        self.at("flat", Indicate(flat, color=theme.HIGHLIGHT), run_time=0.6)
        self.play(FadeOut(flat), run_time=0.4)
        self.motion_window("walk_to_40", self.cue("running"), self.cue("pi"))
        self.wait_until(self.cue("pi"))
        clock.clear_updaters()
        num.clear_updaters()
        stroke.clear_updaters()
        exact = staircase(ax)
        # "pi of x": the counter becomes the name of the staircase.
        name = MathTex(r"\pi(x)", "=", r"\text{the number of primes up to } x", font_size=40)
        name[0].set_color(theme.PRIME)
        name.move_to(UP * theme.TITLE_Y)
        lab = MathTex(r"\pi(x)", font_size=44, color=theme.PRIME).next_to(ax.c2p(40, 12), UP, buff=0.25)
        self.at("pi", FadeOut(counter, shift=UP * 0.15), Write(lab), FadeOut(stroke), FadeIn(exact), run_time=0.8)
        self.at("meaning", FadeIn(name, shift=DOWN * 0.15), run_time=0.7)
        self.at("worry", Indicate(lab, color=theme.TEXT), run_time=0.8)
        self.at("picture", Indicate(exact, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.0)
        self.hold(10, reserve=0.5)
        self.play(FadeOut(name), FadeOut(lab), run_time=0.5)
        # Hand over the bare staircase view (identical to window_view(0, 40)).
        final = window_view(0, 40)
        self.remove(ax.x_axis, y_axis, exact, dots)
        self.add(final)
        self.record_anchor("stair40_view", final, "end")
        self.finish()


def question_card():
    return headline("Do primes ever run out?", theme.HIGHLIGHT)


class Ch1Irregular(SyncedScene):
    scene_id = "ch1_irregular"

    def construct(self):
        start = window_view(0, 40)
        self.add(start)
        self.record_anchor("stair40_view", start, "start")
        t0 = self.cue("upclose")
        self.wait_until(t0)
        v = morph_window(self, (0, 40), (8, 16), run_time=1.6, current=start)
        self.motion_window("zoom_to_11_13", t0, self.now)
        self.at("mess", Indicate(v[1], color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.2)
        self.mark_cues(["upclose"])
        d11, d13 = v[0].c2p(11, v[0].y_range[0]), v[0].c2p(13, v[0].y_range[0])
        br = Brace(Line(d11, d13), UP, color=theme.HIGHLIGHT)
        self.caption("two steps close together", "pair", Create(br), run_time=0.6)
        self.at("eleven", Flash(d11, color=theme.PRIME), run_time=0.5)
        self.play(Flash(d13, color=theme.PRIME), run_time=0.5)
        t0 = self.cue("stretch")
        self.caption("sometimes a long flat stretch: no primes", "stretch", FadeOut(br), run_time=0.3)
        mid = morph_window(self, (8, 16), (0, 1000), run_time=1.4, current=v)
        v = morph_window(self, (0, 1000), (884, 910), run_time=1.6, current=mid)
        self.motion_window("glide_to_gap", t0, self.now)
        ax = v[0]
        y0 = ax.y_range[0]
        # The two primes are named on the graph as they are said.
        names = VGroup(*[MathTex(str(p), font_size=35, color=theme.PRIME)
                         .next_to(ax.c2p(p, y0), UP, buff=0.75) for p in (887, 907)])
        self.at("e887", Flash(ax.c2p(887, y0), color=theme.PRIME), FadeIn(names[0], shift=DOWN * 0.1),
                run_time=0.5)
        self.at("n907", Flash(ax.c2p(907, y0), color=theme.PRIME), FadeIn(names[1], shift=DOWN * 0.1),
                run_time=0.5)
        gap = VGroup(*[Line(ax.c2p(n, y0), ax.c2p(n, y0 + 0.5), color=theme.COMPOSITE,
                            stroke_width=theme.THIN_STROKE) for n in range(888, 907)])
        cnt = Integer(0, font_size=44, color=theme.HIGHLIGHT)
        cnt_lab = Text("numbers in a row without a prime", font_size=30, color=theme.TEXT)
        # In the headline slot, above the graph; the number is right-aligned in a
        # fixed two-digit slot so the line never jumps as it counts.
        slot = Integer(19, font_size=44)
        VGroup(slot, cnt_lab).arrange(RIGHT, buff=0.2, aligned_edge=DOWN).move_to(UP * theme.TITLE_Y)
        cnt.add_updater(lambda m: m.align_to(slot, RIGHT).align_to(slot, DOWN))
        self.at("nineteen", FadeIn(cnt), FadeIn(cnt_lab), run_time=0.45)
        for i, g in enumerate(gap):
            self.play(FadeIn(g), cnt.animate.set_value(i + 1), run_time=0.09)
        self.fill("question", cnt_lab, color=theme.HIGHLIGHT, m=0.4)
        self.caption("a question for you", "question", FadeOut(gap), FadeOut(cnt), FadeOut(cnt_lab),
                     FadeOut(names), run_time=0.5)
        t0 = self.cue("further")
        self.mark_cues(["further"])
        self.wait_until(t0)
        wide = morph_window(self, (884, 910), (0, 1000), run_time=1.6, current=v)
        self.motion_window("back_to_1000", t0, self.now)
        q = question_card()
        self.at("forever", FadeIn(q, shift=DOWN * 0.15), run_time=0.5)
        self.at("runout", Indicate(q, color=theme.HIGHLIGHT, scale_factor=1.06), run_time=0.8)
        self.clear_caption(run_time=0.3)
        self.record_anchor("stair1000", wide, "end")
        self.record_anchor("question_card", q, "end")
        self.finish()


class Ch1Infinite(SyncedScene):
    scene_id = "ch1_infinite"

    def construct(self):
        wide = window_view(0, 1000)
        q = question_card()
        self.add(wide, q)
        self.record_anchor("stair1000", wide, "start")
        self.record_anchor("question_card", q, "start")
        ans = Text("They never run out.", font_size=40, color=theme.PRIME).move_to(q)
        veil = dim_veil(0.93).set_fill(opacity=0)
        self.add(veil)
        self.bring_to_front(q)
        self.at("never", Transform(q, ans), veil.animate.set_fill(opacity=0.93), run_time=0.7)
        badge = Text("THEOREM", font_size=28, color=theme.CURVE_2).next_to(q, DOWN, buff=0.25)
        self.at("theorem", FadeIn(badge), run_time=0.5)
        who = Text("Euclid, about 300 BC", font_size=22, color=theme.MUTED).next_to(badge, DOWN, buff=0.1)
        # "more than two thousand years ago": a time line stretches back to Euclid.
        span = Line(RIGHT * 3.0, LEFT * 3.0, color=theme.TEXT, stroke_width=3).next_to(who, DOWN, buff=0.45)
        span.add(*[Line(p + UP * 0.1, p + DOWN * 0.1, color=theme.TEXT, stroke_width=3)
                   for p in (span.get_start(), span.get_end())])
        now_lab = Text("today", font_size=26, color=theme.TEXT).next_to(span.get_start(), DOWN, buff=0.15)
        then_lab = Text("300 BC", font_size=26, color=theme.CURVE_2).next_to(span.get_end(), DOWN, buff=0.15)
        self.at("ago", FadeIn(who), FadeIn(now_lab), run_time=0.5)
        self.play(Create(span), rate_func=rate_functions.ease_in_out_sine, run_time=2.2)
        self.play(FadeIn(then_lab, shift=LEFT * 0.1), run_time=0.4)
        self.caption("the proof fits in one breath", "breath",
                     FadeOut(VGroup(span, now_lab, then_lab)), run_time=0.5)
        lst = MathTex("2", ",", "3", ",", "5", font_size=60, color=theme.PRIME).move_to(UP * 0.4)
        self.caption("take any list of primes", "list", FadeIn(lst, shift=DOWN * 0.2), run_time=0.6)
        prod = MathTex(r"2 \times 3 \times 5", "=", "30", font_size=60).move_to(UP * 0.4)
        prod[0].set_color(theme.PRIME)
        self.at("multiply", FadeTransform(lst, prod), run_time=0.8)
        lst = prod
        plus = MathTex(r"2 \times 3 \times 5", "+", "1", "=", "31", font_size=60).move_to(UP * 0.4)
        plus[0].set_color(theme.PRIME)
        self.at("add", TransformMatchingTex(lst, plus), run_time=0.8)
        lst = plus
        rems = VGroup(*[MathTex(rf"31 \div {p}", r"\;\to\;", r"\text{remainder } 1", font_size=36)
                        for p in (2, 3, 5)]).arrange(DOWN, buff=0.2).next_to(lst, DOWN, buff=0.5)
        self.caption("divide by any prime on the list: remainder 1", "remainder",
                     LaggedStart(*[FadeIn(r, shift=RIGHT * 0.2) for r in rems], lag_ratio=0.5),
                     run_time=1.6)
        self.at("anyprime", LaggedStart(*[Indicate(r[2], color=theme.HIGHLIGHT) for r in rems],
                                         lag_ratio=0.4), run_time=1.2)
        self.caption("so 31's prime building blocks are not on the list", "blocks",
                     Circumscribe(lst[-1], color=theme.HIGHLIGHT), run_time=1.0)
        new = MathTex("2", ",", "3", ",", "5", ",", "31", font_size=60, color=theme.PRIME).move_to(UP * 0.4)
        self.at("missing", FadeOut(rems), FadeTransform(lst, new), run_time=0.9)
        lst = new
        self.motion_window("list_grows", self.cue("missing"), self.cue("missing") + 0.9)
        more = MathTex("2, 3, 5, 31,", r"\;\dots", font_size=60, color=theme.PRIME).move_to(UP * 0.4)
        self.at("complete", TransformMatchingTex(lst, more), run_time=0.6)
        lst = more
        self.hold(0.6, reserve=0.8)
        self.clear_caption(run_time=0.25)
        self.play(FadeOut(VGroup(lst, badge, who, q)), FadeOut(veil), run_time=0.5)
        self.record_anchor("stair1000", wide, "end")
        self.finish()


def readout(hi):
    """'primes up to X: N' in the headline slot."""
    hi = int(round(hi))
    return VGroup(Text(f"primes up to {hi:,}:", font_size=30, color=theme.MUTED),
                  Text(f"{pi_of(hi):,}", font_size=38, color=theme.PRIME)
                  ).arrange(RIGHT, buff=0.25).move_to(UP * theme.TITLE_Y)


def knot_rate(ts, ss):
    """A rate function through (time fraction, progress) knots, monotone."""
    f = monotone_path(ts, ss)
    return lambda t: float(np.clip(f(t), 0.0, 1.0))


class Ch1ZoomOut(SyncedScene):
    scene_id = "ch1_zoom_out"

    def construct(self):
        v = window_view(0, 1000)
        self.add(v)
        self.record_anchor("stair1000", v, "start")
        ax = v[0]

        # "climbs forever": an arrow continues the staircase past the edge.
        end = ax.c2p(1000, pi_of(1000))
        d = ax.c2p(1000, pi_of(1000)) - ax.c2p(800, pi_of(800))
        d = d / np.linalg.norm(d)
        # Short enough to stay well inside the frame (>= 0.5 units from the edges).
        arrow = Arrow(end + d * 0.15, end + d * 0.65, buff=0, color=theme.HIGHLIGHT,
                      stroke_width=5, max_tip_length_to_length_ratio=0.3)
        self.at("climbs", GrowArrow(arrow), Indicate(v[1], color=theme.HIGHLIGHT, scale_factor=1.0),
                run_time=1.0)

        # "zoom out": back to the first hundred, then ONE continuous zoom out to
        # a million. The live count passes 100, 1,000 and 1,000,000 as they are said.
        self.at("zoom", FadeOut(arrow), run_time=0.3)
        v = morph_window(self, (0, 1000), (0, 100), run_time=0.8, current=v)
        hi = ValueTracker(100)
        live = always_redraw(lambda: readout(hi.get_value()))
        t_h, t_t, t_m = self.cue("hundred"), self.cue("thousand"), self.cue("million")
        self.at("hundred", FadeIn(live), run_time=0.4)
        # Reaches 1,000 on "thousand", passes 400,000 on "million", and lands
        # on 1,000,000 while the narrator reads out 78,498.
        T = t_m + 2.0 - self.now
        rate = knot_rate([0.0, (t_t - self.now) / T, (t_m - self.now) / T, 1.0],
                         [0.0, 0.25, 0.9, 1.0])
        self.mark_cues(["thousand", "million"])
        t0 = self.now
        v = morph_window(self, (0, 100), (0, 1_000_000), run_time=T, current=v,
                         rate_func=rate, hi_tracker=hi)
        live.clear_updaters()
        self.remove(live)
        live = readout(1_000_000)
        self.add(live)
        self.motion_window("zoom_out_to_million", t0, self.now)
        ax = v[0]
        self.play(Indicate(live[1], color=theme.PRIME, scale_factor=1.15), run_time=1.0)

        # "something surprising ... starts to look smooth": a bead rides the whole staircase.
        bead = Dot(ax.c2p(0, 0), radius=0.09, color=theme.HIGHLIGHT)
        self.play(FadeIn(bead), run_time=0.2)
        self.mark_cues(["surprising"])
        self.play(MoveAlongPath(bead, v[1].copy()), rate_func=linear,
                  run_time=max(0.5, self.cue("smooth") - self.now - 0.25))
        self.play(FadeOut(bead), run_time=0.2)
        self.at("smooth", Indicate(v[1], color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.0)

        # Coastline: the close-up sits in the empty corner below the curve,
        # tied to the tiny region it magnifies.
        inset = window_view(0, 60)
        inset.scale(0.34).move_to(RIGHT * 3.8 + DOWN * 1.45)
        box = SurroundingRectangle(inset, buff=0.12, color=theme.MUTED, stroke_width=1.5)
        ilab = Text("up close: still steps", font_size=24, color=theme.TEXT).next_to(box, UP, buff=0.1)
        src = Rectangle(width=0.22, height=0.18, color=theme.HIGHLIGHT, stroke_width=2)
        src.move_to(ax.c2p(0, 0), aligned_edge=DOWN + LEFT)
        ties = VGroup(Line(src.get_corner(UP + RIGHT), box.get_corner(UP + LEFT)),
                      Line(src.get_corner(DOWN + RIGHT), box.get_corner(DOWN + LEFT))
                      ).set_stroke(theme.HIGHLIGHT, 1.5, opacity=0.6)
        self.at("coastline", Create(src), run_time=0.5)
        self.play(Create(ties), FadeIn(VGroup(box, inset, ilab), scale=0.9), run_time=1.0)
        self.play(Indicate(inset, color=theme.HIGHLIGHT, scale_factor=1.05), run_time=1.2)
        self.at("blur", FadeOut(VGroup(box, inset, ilab, src, ties)), run_time=1.0)
        self.play(Indicate(v[1], color=theme.CURVE, scale_factor=1.0), run_time=1.2)

        # "keeps rising, but bends": a straight ruler through the start of the
        # curve (origin to x = 100,000) pulls away above it.
        x_a = 100_000
        slope = pi_of(x_a) / x_a
        x_end = min(1_000_000, 0.98 * ax.y_range[1] / slope)
        ruler = DashedLine(ax.c2p(0, 0), ax.c2p(x_end, slope * x_end), color=theme.HIGHLIGHT,
                           stroke_width=3, dash_length=0.12)
        self.at("rising", Create(ruler), run_time=1.2)
        gap = DoubleArrow(ax.c2p(x_end, pi_of(x_end)), ax.c2p(x_end, slope * x_end),
                          color=theme.HIGHLIGHT, buff=0.02, stroke_width=3,
                          max_tip_length_to_length_ratio=0.2)
        lab = Text("straight line", font_size=22, color=theme.HIGHLIGHT)
        # In the clear space above the ruler's middle, away from the axes top.
        lab.next_to(ax.c2p(0.5 * x_end, slope * 0.5 * x_end), UP + LEFT, buff=0.15)
        self.at("bends", GrowFromCenter(gap), FadeIn(lab), run_time=1.0)
        self.at("slowly", Indicate(gap, color=theme.HIGHLIGHT), run_time=1.0)
        self.hold(10, reserve=0.6)
        self.play(FadeOut(VGroup(ruler, gap, lab)), FadeOut(live), run_time=0.5)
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
        dashed = DashedVMobject(curve, num_dashes=40).set_stroke(opacity=0.9)
        # Two questions, one centered block above the graph.
        q1 = Text("1.  What is this smooth curve?", font_size=30, color=theme.CURVE)
        q2 = Text("2.  How far does the staircase stray from it?", font_size=30,
                  color=theme.HIGHLIGHT)
        qs = VGroup(q1, q2).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        qs.move_to(UP * (theme.TITLE_Y - 0.15))
        self.at("two", FadeIn(q1, shift=DOWN * 0.1), FadeIn(q2, shift=DOWN * 0.1), run_time=0.6)
        self.at("curve", Create(dashed), Indicate(q1, color=theme.CURVE, scale_factor=1.04),
                run_time=3.0)
        # The distance in question, drawn where it lives (exaggerated: a cartoon).
        x0 = 700_000
        arrow = DoubleArrow(ax.c2p(x0, pi_of(x0) - 9000), ax.c2p(x0, pi_of(x0) + 9000),
                            color=theme.HIGHLIGHT, buff=0, stroke_width=3,
                            max_tip_length_to_length_ratio=0.25)
        self.at("stray", GrowFromCenter(arrow), Indicate(q2, color=theme.HIGHLIGHT,
                                                         scale_factor=1.04), run_time=0.8)
        # Labels attach to the things they name.
        tick = MathTex(r"\checkmark", color=theme.CURVE_2, font_size=40).next_to(q1, RIGHT, buff=0.25)
        pnt = VGroup(Text("prime number theorem", font_size=24, color=theme.CURVE),
                     Text("proved in 1896", font_size=20, color=theme.MUTED)).arrange(DOWN, buff=0.08)
        # Above-left of the curve in clear space, tied to it by a thin leader.
        pnt.move_to([-3.9, 0.75, 0])
        li_at = dict(zip(g["x"], g["li"]))
        p_curve = ax.c2p(260_000, li_at[260_000])
        pnt_lead = Line(pnt.get_bottom() + DOWN * 0.08, p_curve, buff=0.08,
                        color=theme.CURVE, stroke_width=1.5).set_stroke(opacity=0.75)
        pnt = VGroup(pnt, pnt_lead)
        self.at("first", FadeIn(tick), FadeIn(pnt, shift=DOWN * 0.1), run_time=0.8)
        self.fill("second", pnt[0], color=theme.CURVE)
        rh = Text("the Riemann hypothesis", font_size=26, color=theme.HIGHLIGHT)
        # Below-right of the arrow, under the curve, with a leader to the arrow.
        rh.move_to(ax.c2p(x0, 0)).shift(UP * 1.4 + RIGHT * 1.2)
        rh_lead = Line(rh.get_top() + UP * 0.08, arrow.get_bottom(), buff=0.1,
                       color=theme.HIGHLIGHT, stroke_width=1.5)
        rh = VGroup(rh, rh_lead)
        self.at("second", Indicate(arrow, color=theme.HIGHLIGHT), run_time=0.6)
        self.at("rh", Write(rh), run_time=0.8)
        # The chapter 2 title card is the breath now: a last glow, then clear.
        self.play(Indicate(arrow, color=theme.HIGHLIGHT), Indicate(rh[0], color=theme.HIGHLIGHT,
                                                                   scale_factor=1.05),
                  run_time=max(0.3, self.remaining() - 0.6))
        self.play(FadeOut(VGroup(qs, tick, pnt, rh, arrow, dashed)), run_time=0.6)
        self.record_anchor("stair_million", v, "end")
        self.finish()
