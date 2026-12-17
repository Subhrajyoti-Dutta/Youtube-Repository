"""Chapter 1: counting primes."""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, UR, Brace, Circumscribe, Create, DashedVMobject,
                   DoubleArrow, FadeIn, FadeOut, Flash, Indicate, Integer, LaggedStart, Line,
                   MathTex, Rectangle, Text, Transform, Triangle, ValueTracker, VGroup,
                   VMobject, Write, always_redraw, linear, smooth, Dot, MoveAlongPath, DashedLine, GrowFromCenter,
                   rate_functions)

from anchors import (PRIMES, count_readout, data, dim_veil, morph_window, pi_of, prime_dots,
                     stage, staircase, window_view)
from mathvid import theme
from mathvid.synced import SyncedScene

RISE = 0.35  # x-distance over which a step rises (the step visibly grows)


def growing_staircase(ax, x):
    """Staircase drawn up to x; each step rises smoothly just after its prime."""
    pts, c = [ax.c2p(0, 0)], 0
    for p in PRIMES:
        if p > x:
            break
        pts.append(ax.c2p(p, c))
        top = min(1.0, (x - p) / RISE)
        pts.append(ax.c2p(min(x, p + 1e-3), c + top))
        c += top
        if top < 1.0:
            break
    pts.append(ax.c2p(x, c))
    m = VMobject(color=theme.PRIME, stroke_width=theme.STROKE)
    m.set_points_as_corners(pts)
    return m


class Ch1Staircase(SyncedScene):
    scene_id = "ch1_staircase"

    def construct(self):
        ax = stage()
        dots = prime_dots(ax)
        counter = count_readout(0)
        self.add(ax.x_axis, dots, counter)
        self.record_anchor("count_start", VGroup(VGroup(ax.x_axis, dots), counter), "start")

        x = ValueTracker(0.0)
        walker = always_redraw(lambda: Triangle(color=theme.TEXT, fill_opacity=1).scale(0.12)
                               .rotate(np.pi).next_to(ax.c2p(x.get_value(), 0), DOWN, buff=0.35))
        num = counter[1]
        num.add_updater(lambda m: m.set_value(pi_of(x.get_value() - RISE / 2)))
        self.caption("walk along the line, counting primes", "walk", FadeIn(walker), run_time=0.6)
        self.at("running", Circumscribe(counter, color=theme.PRIME, buff=0.1), run_time=1.0)
        # The walker sets off slowly toward 1.
        self.play(x.animate(rate_func=smooth).set_value(0.75), run_time=2.2)

        stair = always_redraw(lambda: growing_staircase(ax, max(x.get_value(), 1e-3)))
        y_axis = ax.y_axis.copy().set_stroke(opacity=1)
        y_axis.labels.set_opacity(1)
        self.add(stair)

        def go(word, n, cap=None, run_time=0.6):
            if cap:
                self.caption(cap, word, x.animate(rate_func=smooth).set_value(n), run_time=run_time)
            else:
                self.at(word, x.animate(rate_func=smooth).set_value(n), run_time=run_time)

        go("one", 1, "1 is not prime: count stays 0")
        go("two", 2.5, "2 is prime: count goes up to 1", run_time=0.7)
        self.at("stepsup", Flash(dots[0], color=theme.PRIME, flash_radius=0.25),
                FadeIn(y_axis), run_time=0.5)
        go("three", 3.5, "3: count 2")
        go("four", 4.5, "4 = 2\u00b72, not prime: flat")
        self.at("flat", Indicate(Line(ax.c2p(3.5, 2), ax.c2p(4.5, 2), color=theme.HIGHLIGHT,
                                      stroke_width=6), color=theme.HIGHLIGHT), run_time=0.6)
        go("five", 5.5, "5: count 3")
        go("seven", 7.5, "7: count 4")
        self.caption("draw the count as we walk", "draw", Indicate(stair, color=theme.HIGHLIGHT,
                                                                    scale_factor=1.0), run_time=0.8)
        t0 = self.cue("staircase")
        self.caption("a staircase!", "staircase", x.animate(rate_func=linear).set_value(23),
                     run_time=2.3)
        self.caption("every prime is a step up", "stepup",
                     x.animate(rate_func=linear).set_value(40), run_time=2.6)
        self.motion_window("walk_to_40", t0, self.now)
        num.clear_updaters(); walker.clear_updaters(); stair.clear_updaters()
        exact = VGroup(ax.x_axis, y_axis, staircase(ax), dots)
        self.remove(stair)
        self.add(exact[2])
        lab = MathTex(r"\pi(x)", font_size=48, color=theme.PRIME).next_to(ax.c2p(40, 12), UP + LEFT, buff=0.2)
        self.at("pi", Write(lab), FadeOut(walker), run_time=0.8)
        self.caption("\u03c0(x) = the number of primes up to x", "meaning", run_time=0.5)
        self.caption("(just a name)", "worry", Indicate(lab, color=theme.TEXT), run_time=0.8)
        self.at("picture", Indicate(exact[2], color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.0)
        self.clear_caption(run_time=0.3)
        self.play(FadeOut(counter), FadeOut(lab), run_time=0.5)
        # Hand over the bare staircase view (identical to window_view(0, 40)).
        final = window_view(0, 40)
        self.remove(ax.x_axis, y_axis, exact[2], dots)
        self.add(final)
        self.record_anchor("stair40_view", final, "end")
        self.finish()


def question_card():
    return Text("Do primes ever run out?", font_size=40, color=theme.HIGHLIGHT).to_edge(UP, buff=0.7)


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
        self.caption("up close: a mess", "mess", run_time=0.4)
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
        self.at("e887", Flash(ax.c2p(887, y0), color=theme.PRIME), run_time=0.5)
        self.at("n907", Flash(ax.c2p(907, y0), color=theme.PRIME), run_time=0.5)
        gap = VGroup(*[Line(ax.c2p(n, y0), ax.c2p(n, y0 + 0.5), color=theme.COMPOSITE,
                            stroke_width=theme.THIN_STROKE) for n in range(888, 907)])
        cnt = Integer(0, font_size=44, color=theme.HIGHLIGHT)
        cnt_lab = Text("numbers in a row without a prime", font_size=24, color=theme.MUTED)
        VGroup(Integer(19, font_size=44), cnt_lab).arrange(RIGHT, buff=0.2).move_to(ax.c2p(897, y0 + 1.15))
        cnt.add_updater(lambda m: m.next_to(cnt_lab, LEFT, buff=0.2))
        self.at("nineteen", FadeIn(cnt), FadeIn(cnt_lab), run_time=0.2)
        for i, g in enumerate(gap):
            self.play(FadeIn(g), cnt.animate.set_value(i + 1), run_time=0.09)
        self.caption("a question for you", "question", FadeOut(gap), FadeOut(cnt), FadeOut(cnt_lab),
                     run_time=0.5)
        t0 = self.cue("further")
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
        veil = dim_veil()
        self.at("never", Transform(q, ans), FadeIn(veil), run_time=0.7)
        badge = Text("THEOREM", font_size=28, color=theme.CURVE_2).next_to(q, DOWN, buff=0.25)
        self.at("theorem", FadeIn(badge, scale=1.3), run_time=0.5)
        who = Text("Euclid, about 300 BC", font_size=22, color=theme.MUTED).next_to(badge, DOWN, buff=0.1)
        # "more than two thousand years ago": a time line stretches back to Euclid.
        span = Line(RIGHT * 3.0, LEFT * 3.0, color=theme.MUTED, stroke_width=2).next_to(who, DOWN, buff=0.35)
        now_lab = Text("today", font_size=18, color=theme.MUTED).next_to(span.get_start(), DOWN, buff=0.1)
        then_lab = Text("300 BC", font_size=18, color=theme.MUTED).next_to(span.get_end(), DOWN, buff=0.1)
        self.at("ago", FadeIn(who), FadeIn(now_lab), run_time=0.5)
        self.play(Create(span), rate_func=rate_functions.ease_in_out_sine, run_time=2.2)
        self.play(FadeIn(then_lab, shift=LEFT * 0.1), run_time=0.4)
        self.caption("the proof fits in one breath", "breath",
                     FadeOut(VGroup(span, now_lab, then_lab)), run_time=0.5)
        lst = MathTex("2", ",", "3", ",", "5", font_size=60, color=theme.PRIME).move_to(UP * 0.4)
        self.caption("take any list of primes", "list", FadeIn(lst, shift=DOWN * 0.2), run_time=0.6)
        prod = MathTex(r"2 \times 3 \times 5", "=", "30", font_size=60).move_to(UP * 0.4)
        prod[0].set_color(theme.PRIME)
        self.caption("multiply them", "multiply", Transform(lst, prod), run_time=0.8)
        plus = MathTex(r"2 \times 3 \times 5", "+", "1", "=", "31", font_size=60).move_to(UP * 0.4)
        plus[0].set_color(theme.PRIME)
        self.caption("add one", "add", Transform(lst, plus), run_time=0.8)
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
        self.at("missing", FadeOut(rems), Transform(lst, new), run_time=0.9)
        self.motion_window("list_grows", self.cue("missing"), self.cue("missing") + 0.9)
        more = MathTex("2, 3, 5, 31,", r"\;\dots", font_size=60, color=theme.PRIME).move_to(UP * 0.4)
        self.caption("no list is ever complete", "complete", Transform(lst, more), run_time=0.6)
        self.hold(0.6, reserve=0.8)
        self.clear_caption(run_time=0.25)
        self.play(FadeOut(VGroup(lst, badge, who, q)), FadeOut(veil), run_time=0.5)
        self.record_anchor("stair1000", wide, "end")
        self.finish()


class Ch1ZoomOut(SyncedScene):
    scene_id = "ch1_zoom_out"

    def construct(self):
        v = window_view(0, 1000)
        self.add(v)
        self.record_anchor("stair1000", v, "start")

        def show(xv, n):
            r = VGroup(Text(f"primes up to {xv:,}:", font_size=26, color=theme.MUTED),
                       Text(f"{n:,}", font_size=34, color=theme.PRIME)).arrange(RIGHT, buff=0.25)
            return r.to_corner(UP + LEFT, buff=0.6)

        arrow = Line(v[0].c2p(700, pi_of(700)), v[0].c2p(1000, pi_of(1000)), color=theme.HIGHLIGHT,
                     stroke_width=5).add_tip(tip_length=0.2)
        self.caption("the staircase climbs forever", "climbs", Create(arrow), run_time=0.8)
        self.at("zoom", FadeOut(arrow), FadeOut(self._caption), run_time=0.3)
        self._caption = None
        v = morph_window(self, (0, 1000), (0, 100), run_time=0.8, current=v)
        r = show(100, 25)
        self.at("hundred", FadeIn(r), run_time=0.4)
        self.wait_until(max(self.now, self.cue("thousand") - 1.2))
        t0 = self.now
        v = morph_window(self, (0, 100), (0, 1000), run_time=1.2, current=v)
        self.at("thousand", Transform(r, show(1000, 168)), run_time=0.4)
        # Keep zooming out while the narrator gets to a million.
        v = morph_window(self, (0, 1000), (0, 30_000), current=v,
                         run_time=max(0.5, self.cue("million") - self.now - 0.1))
        self.at("million", Transform(r, show(1_000_000, 78498)), run_time=0.4)
        v = morph_window(self, (0, 30_000), (0, 1_000_000), run_time=2.6, current=v)
        self.motion_window("zoom_out_to_million", t0, self.now)
        ax = v[0]
        self.caption("78,498 steps: far too many to see one by one", run_time=0.5)
        self.play(Indicate(v[1], color=theme.PRIME, scale_factor=1.0), run_time=1.6)
        self.caption("something surprising happens", "surprising", Indicate(r, color=theme.PRIME),
                     run_time=0.8)
        # A bead rides the whole staircase: messy up close, smooth overall.
        bead = Dot(ax.c2p(0, 0), radius=0.08, color=theme.HIGHLIGHT)
        self.play(FadeIn(bead), run_time=0.2)
        self.play(MoveAlongPath(bead, v[1].copy()), rate_func=linear,
                  run_time=max(0.5, self.cue("smooth") - self.now - 0.25))
        self.play(FadeOut(bead), run_time=0.2)
        self.caption("from far away, the staircase looks smooth", "smooth",
                     Indicate(v[1], color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.0)
        # Coastline: an inset shows the jagged close-up next to the smooth view.
        inset = window_view(0, 60)
        inset.scale(0.32).to_corner(UP + RIGHT, buff=0.4)
        box = Rectangle(width=inset.width + 0.2, height=inset.height + 0.2, color=theme.MUTED,
                        stroke_width=1.5).move_to(inset)
        ilab = Text("up close", font_size=20, color=theme.MUTED).next_to(box, DOWN, buff=0.1)
        self.caption("like a coastline seen from an airplane", "coastline",
                     FadeIn(VGroup(box, inset, ilab)), run_time=0.8)
        # Where the close-up comes from: a tiny box at the origin, tied to the inset.
        src = Rectangle(width=0.25, height=0.2, color=theme.HIGHLIGHT, stroke_width=2)
        src.move_to(ax.c2p(0, 0), aligned_edge=DOWN + LEFT)
        ties = VGroup(Line(src.get_corner(UP + RIGHT), box.get_corner(DOWN + LEFT)),
                      Line(src.get_corner(UP + LEFT), box.get_corner(UP + LEFT))
                      ).set_stroke(theme.HIGHLIGHT, 1.5, opacity=0.7)
        self.play(Create(src), run_time=0.6)
        self.play(Create(ties), run_time=1.0)
        self.play(Indicate(inset, color=theme.HIGHLIGHT, scale_factor=1.06), run_time=1.0)
        self.caption("the jagged details blur into a gentle curve", "blur",
                     FadeOut(VGroup(box, inset, ilab, src, ties)), run_time=1.0)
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
        lab = Text("straight line", font_size=20, color=theme.HIGHLIGHT)
        lab.next_to(ax.c2p(x_end, slope * x_end), LEFT, buff=0.15)
        self.at("bends", GrowFromCenter(gap), FadeIn(lab), run_time=1.0)
        self.caption("it rises a bit more slowly as we go", "slowly",
                     Indicate(gap, color=theme.HIGHLIGHT), run_time=1.0)
        self.hold(0.5, reserve=0.85)
        self.clear_caption(run_time=0.3)
        self.play(FadeOut(VGroup(ruler, gap, lab)), FadeOut(r), run_time=0.5)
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
        dashed = DashedVMobject(curve, num_dashes=40).set_stroke(opacity=0.8)
        q1 = Text("1.  What is this smooth curve?", font_size=28, color=theme.CURVE)
        q2 = Text("2.  How far does the staircase stray from it?", font_size=28, color=theme.HIGHLIGHT)
        qs = VGroup(q1, q2).arrange(DOWN, aligned_edge=LEFT, buff=0.2).to_corner(UP + LEFT, buff=0.5)
        self.caption("two questions", "two", run_time=0.5)
        self.at("curve", Create(dashed), FadeIn(q1, shift=RIGHT * 0.2), run_time=3.0)
        x0 = 700_000
        arrow = DoubleArrow(ax.c2p(x0, pi_of(x0) - 9000), ax.c2p(x0, pi_of(x0) + 9000),
                            color=theme.HIGHLIGHT, buff=0, stroke_width=3,
                            max_tip_length_to_length_ratio=0.25)
        self.at("stray", FadeIn(arrow), FadeIn(q2, shift=RIGHT * 0.2), run_time=0.8)
        done = Text("answered", font_size=22, color=theme.CURVE_2).next_to(q1, RIGHT, buff=0.3)
        self.at("first", FadeIn(done, scale=1.3), run_time=0.5)
        pnt = Text("(prime number theorem, proved 1896)", font_size=20, color=theme.MUTED)
        pnt.next_to(done, RIGHT, buff=0.2)
        self.play(FadeIn(pnt, shift=LEFT * 0.1), run_time=0.8)
        self.play(Indicate(dashed, color=theme.CURVE, scale_factor=1.0), run_time=1.4)
        rh = Text("= the Riemann hypothesis", font_size=26, color=theme.HIGHLIGHT).next_to(q2, DOWN,
                                                                                         aligned_edge=LEFT, buff=0.15)
        self.at("second", Indicate(q2, color=theme.HIGHLIGHT, scale_factor=1.04), run_time=0.6)
        self.at("rh", Write(rh), run_time=0.8)
        self.hold(0.5, reserve=0.95)
        self.clear_caption(run_time=0.3)
        self.play(FadeOut(VGroup(q1, q2, done, pnt, rh, arrow, dashed)), run_time=0.6)
        self.record_anchor("stair_million", v, "end")
        self.finish()
