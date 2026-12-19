"""Chapter 2: Gauss's guess.

Layout (VISUAL_STYLE.md "Layout"): one headline slot at theme.TITLE_Y, main
content centered around theme.MAIN_Y, nothing below theme.SAFE_BOTTOM (the
subtitles live there). Insets sit in the empty lower-right corner under the
curve. Something always moves: no still stretch longer than 2.5 s.
"""
import numpy as np
from manim import (smooth, there_and_back, DOWN, LEFT, RIGHT, UP, Axes, Group, ChangeDecimalToValue, Create, CurvedArrow,
                   DashedLine, Dot, DoubleArrow, FadeIn, FadeOut, FadeTransform, GrowFromCenter,
                   GrowFromEdge, Indicate, Integer, LaggedStart, Line, MathTex, MoveAlongPath,
                   Polygon, Rectangle, ReplacementTransform, Square, SurroundingRectangle, Text,
                   ValueTracker, VGroup, VMobject, Write, always_redraw, linear, smooth, there_and_back)

from anchors import (PRIMES_10K, data, dim_veil, gauss_card, headline, portrait_card, li_values, morph_window,
                     paper_icon, window_view)
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.components import add_ticks
from mathvid.synced import SyncedScene

WINDOWS = data("windows")
EST = {e["x"]: e for e in data("primes")["estimates"]}
INSET_CENTER = RIGHT * theme.COLUMN_X + DOWN * 1.2   # empty corner under the curve


def swap(old, new):
    """One headline leaves, then the next arrives (no letter scrambling and no
    moment where both are half visible on top of each other)."""
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


def pulse(m, scale=1.05):
    """A gentle glow, eased in and out (a big block must not change too fast)."""
    return Indicate(m, color=theme.HIGHLIGHT, rate_func=lambda t: smooth(there_and_back(t)))


def pin(num, point, edge):
    """Keep a changing number fixed at `point` by its `edge` (LEFT, or None to center)."""
    if edge is None:
        num.add_updater(lambda m: m.move_to(point))
    else:
        num.add_updater(lambda m: m.move_to(point, aligned_edge=edge))
    return num


def block_counts(n_blocks=10):
    """Primes in each block of 1000 (Gauss's 'chiliads')."""
    return [sum(1 for p in PRIMES_10K if 1000 * i <= p < 1000 * (i + 1)) for i in range(n_blocks)]


def cell_grid(flags, cols=40, cell=0.1, lit=True, solid=False):
    """Numbers as a grid of small cells, row by row; primes lit if `lit`.

    `solid`: the non-primes are one dim panel instead of 1000 tiny squares
    (calmer to look at, and it compresses cleanly).
    """
    if solid:
        rows = (len(flags) + cols - 1) // cols
        panel = Rectangle(width=cols * cell, height=rows * cell, stroke_width=0,
                          fill_color=theme.GRID, fill_opacity=0.55)
        panel.move_to(RIGHT * (cols - 1) * cell / 2 + DOWN * (rows - 1) * cell / 2)
        dots = VGroup(*[Square(cell * 0.82, stroke_width=0, fill_color=theme.PRIME, fill_opacity=1)
                        .move_to(RIGHT * (i % cols) * cell + DOWN * (i // cols) * cell)
                        for i, f in enumerate(flags) if f])
        return VGroup(panel, dots)
    g = VGroup()
    for i, f in enumerate(flags):
        on = lit and f
        sq = Square(cell * 0.82, stroke_width=0, fill_color=theme.PRIME if on else theme.GRID,
                    fill_opacity=1 if on else 0.55)
        sq.move_to(RIGHT * (i % cols) * cell + DOWN * (i // cols) * cell)
        g.add(sq)
    return g


# --- ch2_gauss ------------------------------------------------------------------
class Ch2Gauss(SyncedScene):
    scene_id = "ch2_gauss"

    def construct(self):
        v = window_view(0, 1_000_000)
        self.add(v)
        self.record_anchor("stair_million", v, "start")

        # "Around the year 1792": the staircase steps back, the year takes the headline.
        veil = dim_veil(0.93)
        year = headline("1792", color=theme.HIGHLIGHT, size=48)
        self.play(FadeIn(veil), FadeIn(year, shift=DOWN * 0.12), run_time=1.0)
        self.wait_until(1.2)
        self.play(Indicate(year, color=theme.HIGHLIGHT, scale_factor=1.08), run_time=1.0)
        # "a teenager named Carl Friedrich Gauss": his portrait, centered first,
        # then it steps into the left column to make room for his work.
        card = gauss_card().move_to(UP * (theme.MAIN_Y - 0.2))
        age = Text("1792: About 15 Years Old", font_size=34, color=theme.HIGHLIGHT)
        name = age.move_to(UP * theme.TITLE_Y)
        self.at("gauss", FadeIn(card, shift=UP * 0.15), *swap(year, name), run_time=0.8)
        self.play(card.animate.scale(0.85).move_to([-theme.COLUMN_X, theme.MAIN_Y - 0.15, 0]),
                  run_time=0.9)

        # "something incredibly boring ... counting primes": the numbers 0 to 999
        # as a grid, scanned row by row; each prime lights up as the scan passes.
        primes = set(PRIMES_10K)
        flags = [n in primes for n in range(1000)]
        prefix = np.concatenate([[0], np.cumsum(flags)])
        cell = 0.1
        grid = cell_grid(flags, cell=cell, lit=False).move_to([theme.COLUMN_X, theme.MAIN_Y - 0.05, 0])
        g_lab = Text("the numbers 0 to 999", font_size=22, color=theme.MUTED)
        g_lab.next_to(grid, UP, buff=0.18)
        self.play(FadeIn(grid, lag_ratio=0.001), FadeIn(g_lab), run_time=1.0)
        found = VGroup(Text("primes found:", font_size=28, color=theme.MUTED),
                       Integer(168, font_size=40, color=theme.PRIME)).arrange(RIGHT, buff=0.2)
        found.next_to(grid, DOWN, buff=0.35)
        slot = found[1].get_left()
        found[1].set_value(0)
        s = ValueTracker(0.0)
        state = {"n": 0}

        def light(m):
            n = min(1000, int(s.get_value()))
            for i in range(state["n"], n):
                if flags[i]:
                    m[i].set_fill(theme.PRIME, opacity=1)
            state["n"] = max(state["n"], n)

        bar = Rectangle(width=grid.width + 0.16, height=cell * 1.1, stroke_color=theme.HIGHLIGHT,
                        stroke_width=2, fill_opacity=0)
        top = grid.get_top()[1]

        def follow(m):
            row = min(24.0, s.get_value() / 40.0)
            m.move_to([grid.get_center()[0], top - cell * 0.41 - row * cell, 0])

        def count(m):
            m.set_value(int(prefix[min(1000, int(s.get_value()))]))
            m.move_to(slot, aligned_edge=LEFT)

        bar.add_updater(follow)
        self.at("boring", FadeIn(found), FadeIn(bar), run_time=0.4)
        grid.add_updater(light)
        found[1].add_updater(count)
        t0 = self.now
        self.mark_cues(["counting", "blocks"])
        self.play(s.animate(rate_func=linear).set_value(1000), run_time=11.2 - self.now)
        self.motion_window("scan_first_block", t0, self.now)
        for m in (grid, bar, found[1]):
            m.clear_updaters()

        # "in blocks of a thousand ... by hand": the table, one row per block,
        # each count rolling up as if tallied by hand.
        counts = block_counts()
        title = headline("Primes in Each Block of 1,000", size=36)
        rows = VGroup()
        for i, c in enumerate(counts):
            lab = Text(f"{1000 * i:,} to {1000 * (i + 1):,}", font_size=24, color=theme.MUTED)
            num = Integer(c, font_size=30, color=theme.PRIME)
            rows.add(VGroup(lab, num))
        y_top, dy = 1.95, 0.44
        for i, r in enumerate(rows):
            r[0].move_to([-1.2, y_top - i * dy, 0], aligned_edge=RIGHT)
            r[1].move_to([-0.8, y_top - i * dy, 0], aligned_edge=LEFT)
        bars = VGroup(*[Rectangle(width=3.4 * c / counts[0], height=0.26, stroke_width=0,
                                  fill_color=theme.PRIME, fill_opacity=0.85)
                        .move_to([0.3, y_top - i * dy, 0], aligned_edge=LEFT)
                        for i, c in enumerate(counts)])
        # Center the whole table (labels, numbers and the longest bar) on the frame.
        dx = -VGroup(rows, bars).get_center()[0]
        rows.shift(RIGHT * dx)
        bars.shift(RIGHT * dx)
        self.play(FadeOut(VGroup(grid, bar, g_lab, found)), FadeOut(card), *swap(name, title),
                  run_time=0.5)
        t0 = self.now
        step = (self.cue("pattern") - 0.2 - self.now) / len(rows)
        for r, c in zip(rows, counts):
            pin(r[1], r[1].get_left(), LEFT)
            r[1].set_value(0)
            self.play(FadeIn(r[0], shift=RIGHT * 0.1), ChangeDecimalToValue(r[1], c),
                      run_time=step)
            r[1].clear_updaters()
        self.motion_window("table_rows", t0, self.now)

        # "He noticed a pattern": bars make the slow shrinking visible.
        self.at("pattern", LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars], lag_ratio=0.12),
                run_time=1.1)
        self.play(FadeOut(VGroup(title, rows, bars)), FadeOut(v), FadeOut(veil),
                  run_time=max(0.3, self.remaining()))
        self.finish()


# --- ch2_thinning / ch2_digits: four blocks of 1000, far apart ------------------
def thinning_layout():
    """Four 1000-number blocks near 10^3, 10^6, 10^9, 10^12, centered as a row,
    with their titles, the 'x 1000' hops between them and the answer slots."""
    grids = VGroup(*[cell_grid(w["flags"], cell=0.075, solid=True) for w in WINDOWS])
    grids.arrange(RIGHT, buff=0.32)
    grids.move_to(UP * (theme.MAIN_Y + 0.05))
    titles = VGroup(*[Text(t, font_size=24, color=theme.TEXT).next_to(g, UP, buff=0.18)
                      for t, g in zip(["near 1,000", "near a million", "near a billion",
                                       "near a trillion"], grids)])
    for t in titles:   # one common line, whatever the descenders
        t.set_y(grids.get_top()[1] + 0.32)
    hops = VGroup()
    for a, b in zip(titles[:-1], titles[1:]):
        arc = CurvedArrow(a.get_top() + UP * 0.12, b.get_top() + UP * 0.12, angle=-0.9,
                          color=theme.MUTED, stroke_width=2, tip_length=0.14)
        lab = MathTex(r"\times 1000", font_size=30, color=theme.TEXT).set_opacity(0.85)
        lab.next_to(arc, UP, buff=0.06)
        hops.add(VGroup(arc, lab))
    caps = VGroup(*[Text(f"about 1 in {n}", font_size=28, color=theme.PRIME).next_to(g, DOWN, buff=0.25)
                    for n, g in zip((7, 14, 21, 28), grids)])
    plus = VGroup(*[MathTex(r"+7", font_size=32, color=theme.HIGHLIGHT)
                    .move_to((caps[i].get_center() + caps[i + 1].get_center()) / 2 + DOWN * 0.55)
                    for i in range(3)])
    q = Text("about 1 in ?", font_size=28, color=theme.HIGHLIGHT).move_to(caps[3])
    return grids, titles, hops, caps, plus, q


def thinning_state():
    """The picture at the cut between ch2_thinning and ch2_digits."""
    grids, titles, hops, caps, plus, q = thinning_layout()
    return VGroup(grids, titles, hops, caps[:3], plus[:2], q)


class Ch2Thinning(SyncedScene):
    scene_id = "ch2_thinning"

    def construct(self):
        grids, titles, hops, caps, plus, q = thinning_layout()
        # Four empty slots first, so the row is balanced from the start.
        slots = VGroup(*[SurroundingRectangle(g, buff=0.06, color=theme.MUTED, stroke_width=1.5)
                         .set_stroke(opacity=0.5) for g in grids])
        self.wait_until(0.2)
        self.play(LaggedStart(*[Create(sl) for sl in slots], lag_ratio=0.15), run_time=0.5)
        # Each block appears just before it is named; its rate lands on the number.
        for i, word in enumerate(("seven", "fourteen", "twentyone")):
            self.wait_until(max(self.now, self.cue(word) - 1.8))
            anims = [FadeIn(grids[i][0]), FadeIn(grids[i][1], lag_ratio=0.01), FadeIn(titles[i]),
                     FadeOut(slots[i])]
            if i:
                anims += [Create(hops[i - 1][0]), FadeIn(hops[i - 1][1])]
            self.play(*anims, run_time=1.0)
            self.at(word, FadeIn(caps[i], shift=UP * 0.1), run_time=0.4)
            self.play(Indicate(caps[i], color=theme.PRIME, scale_factor=1.08), run_time=0.6)

        # "Look at those numbers. Seven, fourteen, twenty one."
        box = SurroundingRectangle(caps[:3], buff=0.15, color=theme.HIGHLIGHT, stroke_width=2)
        self.at("look", Create(box), run_time=0.7)
        for i, c in enumerate(("s7", "s14", "s21")):
            self.at(c, Indicate(caps[i], color=theme.HIGHLIGHT, scale_factor=1.15), run_time=0.6)
        # "every time we multiply our position by a thousand, we add seven"
        self.at("multiply", LaggedStart(*[Indicate(h, color=theme.HIGHLIGHT, scale_factor=1.1)
                                          for h in hops[:2]], lag_ratio=0.5), run_time=1.4)
        self.at("add", LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in plus[:2]], lag_ratio=0.5),
                run_time=1.0)
        self.play(FadeOut(box), run_time=0.6)
        # "can you guess the gap near a trillion?": an empty slot waits for it.
        slot = slots[3]
        self.at("guess", Create(hops[2][0]), FadeIn(hops[2][1]), FadeIn(titles[3]),
                slot.animate.set_stroke(theme.HIGHLIGHT, opacity=1), run_time=1.0)
        self.at("trillion", FadeIn(grids[3][0]), FadeIn(grids[3][1], lag_ratio=0.01), FadeOut(slot),
                FadeIn(q, shift=UP * 0.1), run_time=0.9)
        # The pause: let the question hang, with the "?" gently pulsing.
        r = self.remaining()
        if r > 0.3:
            self.play(Indicate(q, color=theme.HIGHLIGHT, scale_factor=1.12), run_time=r - 0.05)
        self.record_anchor("thinning", thinning_state(), "end")
        self.finish()


class Ch2Digits(SyncedScene):
    scene_id = "ch2_digits"

    def construct(self):
        grids, titles, hops, caps, plus, q = thinning_layout()
        self.add(grids, titles, hops, caps[:3], plus[:2], q)
        self.record_anchor("thinning", thinning_state(), "start")

        self.at("twentyeight", FadeTransform(q, caps[3]), FadeIn(plus[2], shift=UP * 0.15),
                run_time=0.6)
        # "thinning out ... gentle and orderly": a wave across the blocks.
        self.wait_until(2.4)
        self.play(LaggedStart(*[pulse(g, 1.05) for g in grids], lag_ratio=0.3), run_time=2.0)
        self.at("gentle", Indicate(caps, color=theme.PRIME, scale_factor=1.04), run_time=0.8)
        self.at("orderly", LaggedStart(*[Indicate(p, color=theme.HIGHLIGHT, scale_factor=1.25)
                                         for p in plus], lag_ratio=0.3), run_time=1.2)
        # "every time a number gets three digits longer": titles become digit counts,
        # and every 'x 1000' hop becomes '+3 digits'.
        digits = VGroup(*[Text(f"{d} digits", font_size=24, color=theme.HIGHLIGHT).move_to(t)
                          for d, t in zip((4, 7, 10, 13), titles)])
        three = VGroup(*[Text("+3 digits", font_size=22, color=theme.HIGHLIGHT).move_to(h[1])
                         for h in hops])
        t0 = self.cue("digits")
        self.at("digits", *[FadeTransform(t, d) for t, d in zip(titles, digits)],
                *[FadeTransform(h[1], th) for h, th in zip(hops, three)], run_time=0.9)
        self.motion_window("titles_to_digits", t0, t0 + 0.9)
        # "primes become a fixed amount rarer": +3 digits above, +7 below, in step.
        self.at("rarer", LaggedStart(*[Indicate(VGroup(th, p), color=theme.HIGHLIGHT, scale_factor=1.12)
                                       for th, p in zip(three, plus)], lag_ratio=0.35), run_time=1.8)
        # "The chance ... depends on how many digits it has."
        rule = headline("The Chance of a Prime Depends on the Number of Digits", size=32)
        self.at("depends", FadeIn(rule, shift=DOWN * 0.1), run_time=0.7)
        self.play(LaggedStart(*[Indicate(d, color=theme.HIGHLIGHT, scale_factor=1.1) for d in digits],
                              lag_ratio=0.3), run_time=1.6)
        # "There is a function ... the logarithm. It measures how many digits."
        logw = VGroup(Text("the logarithm", font_size=36, color=theme.CURVE),
                      MathTex(r"\approx", font_size=40),
                      Text("how many digits a number has", font_size=32, color=theme.TEXT)
                      ).arrange(RIGHT, buff=0.25).move_to(UP * theme.TITLE_Y)
        self.at("function", Indicate(rule, color=theme.CURVE, scale_factor=1.03), run_time=2.2)
        self.at("logarithm", *swap(rule, logw), run_time=0.8)
        self.at("measures", LaggedStart(*[Indicate(d, color=theme.CURVE, scale_factor=1.1)
                                          for d in digits], lag_ratio=0.3), run_time=1.6)
        # "Gauss guessed that near a number x, the chance ... is about 1 / log x."
        f = density_formula(at_top=False)
        lhs, rhs = f[0][:-7], f[0][-7:]
        arcs = VGroup(*[h[0] for h in hops])
        self.at("guessed", FadeOut(VGroup(grids, digits, arcs, three, caps, plus, logw)),
                run_time=0.8)
        guess = headline("Gauss's Guess", color=theme.CURVE, size=36)
        self.play(FadeIn(guess, shift=DOWN * 0.1), run_time=0.6)
        self.at("chance", Write(lhs), run_time=1.6)
        self.at("formula", Write(rhs), run_time=1.0)
        self.play(Indicate(rhs, color=theme.CURVE, scale_factor=1.1), run_time=0.8)
        self.play(FadeOut(guess), ReplacementTransform(f, density_formula()),
                  run_time=max(0.4, self.remaining()))
        self.record_anchor("density_formula", density_formula(), "end")
        self.finish()


def density_formula(at_top=True):
    f = MathTex(r"\text{chance of being prime near } x \;\approx\; \frac{1}{\log x}", font_size=44)
    f[0][-6:].set_color(theme.CURVE)
    return f.move_to(UP * (theme.TITLE_Y if at_top else theme.MAIN_Y))


# --- ch2_density / ch2_area ----------------------------------------------------
DENS_Y = [(1 / 6, "1 in 6"), (1 / 10, "1 in 10"), (1 / 20, "1 in 20")]


def density_axes():
    ax = Axes(x_range=[2.5, 8.5, 1], y_range=[0, 0.18, 0.02], x_length=10.4, y_length=3.8,
              tips=False, axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE,
                                       "include_ticks": False})
    ax.move_to(UP * (theme.MAIN_Y - 0.6))
    ax.x_axis.add_labels({k: MathTex(f"10^{{{k}}}", font_size=26, color=theme.MUTED)
                          for k in range(3, 9)}, font_size=26)
    ax.y_axis.add_labels({y: Text(t, font_size=20, color=theme.MUTED) for y, t in DENS_Y},
                         font_size=20)
    add_ticks(ax, range(3, 9), [y for y, _ in DENS_Y])   # ticks exactly at the labels
    return ax


def density_curve(ax):
    return ax.plot(lambda k: 1 / (k * np.log(10)), x_range=[2.5, 8.5], color=theme.CURVE,
                   stroke_width=theme.STROKE)


class Ch2Density(SyncedScene):
    scene_id = "ch2_density"

    def construct(self):
        f = density_formula()
        self.add(f)
        self.record_anchor("density_formula", density_formula(), "start")
        ax = density_axes()
        self.play(Create(ax), run_time=1.4)
        self.play(Indicate(f[0][-6:], color=theme.CURVE, scale_factor=1.1), run_time=0.8)
        # "the actual fraction of primes near each of these numbers": one dot per
        # power of ten, each dropping a thin guide to its number.
        dens = data("primes")["density"]
        dots = VGroup(*[Dot(ax.c2p(np.log10(d["x"]), d["fraction"]), radius=0.08, color=theme.PRIME)
                        for d in dens])
        guides = VGroup(*[DashedLine(ax.c2p(np.log10(d["x"]), 0), dot.get_center(),
                                     color=theme.MUTED, stroke_width=1.2, dash_length=0.06)
                          for d, dot in zip(dens, dots)])
        t0 = self.cue("actual")
        self.mark_cues(["near", "computer"])
        self.at("actual", LaggedStart(*[LaggedStart(Create(g), FadeIn(d), lag_ratio=0.6)
                                        for g, d in zip(guides, dots)], lag_ratio=0.55),
                run_time=self.cue("computer") + 0.6 - t0)
        self.motion_window("measured_dots", t0, self.now)
        lab1 = Text("measured", font_size=24, color=theme.PRIME)
        lab1.next_to(dots[1], UP + RIGHT, buff=0.12)
        self.play(FadeIn(lab1, shift=DOWN * 0.1), run_time=0.4)
        # "And here is Gauss's one over logarithm."
        curve = density_curve(ax)
        lab2 = VGroup(Text("Gauss's guess", font_size=24, color=theme.CURVE),
                      MathTex(r"\frac{1}{\log x}", font_size=36, color=theme.CURVE)
                      ).arrange(RIGHT, buff=0.2)
        lab2.next_to(ax.c2p(8.2, 1 / (8.2 * np.log(10))), UP, buff=0.4)
        lab2.shift(LEFT * max(0.0, lab2.get_right()[0] - 6.6))
        self.at("gausscurve", Create(curve), FadeIn(lab2), FadeOut(guides), run_time=1.5)
        self.play(Indicate(lab2, color=theme.CURVE), run_time=0.8)
        # "They match remarkably well": a ripple runs along the dots.
        self.at("match", LaggedStart(*[Indicate(d, color=theme.HIGHLIGHT, scale_factor=1.8)
                                       for d in dots], lag_ratio=0.25), run_time=1.3)
        self.play(FadeOut(VGroup(dots, lab1, lab2, f)), run_time=max(0.3, self.remaining()))
        self.record_anchor("density_curve", VGroup(density_axes(), density_curve(density_axes())), "end")
        self.finish()


X0 = 12_000   # the density curve starts here (1/log x is very tall near 0)


def two_axes():
    """Left: chance of a prime (0 to a million). Right: the running total."""
    cfg = {"color": theme.MUTED, "stroke_width": theme.THIN_STROKE, "tick_size": 0.06}
    lin = Axes(x_range=[0, 1_000_000, 200_000], y_range=[0, 0.11, 0.02], x_length=5.4,
               y_length=3.3, tips=False, axis_config=cfg, y_axis_config={"include_ticks": False})
    tot = Axes(x_range=[0, 1_000_000, 200_000], y_range=[0, 80_000, 20_000], x_length=5.4,
               y_length=3.3, tips=False, axis_config=cfg)
    lin.move_to([-theme.COLUMN_X, theme.MAIN_Y - 0.55, 0])
    tot.move_to([theme.COLUMN_X, theme.MAIN_Y - 0.55, 0])
    size = theme.AXIS_LABEL_SIZE + 2
    for a in (lin, tot):
        a.x_axis.add_labels({1_000_000: Text("1 million", font_size=size, color=theme.MUTED)},
                            font_size=size)
    tot.y_axis.add_labels({v: Text(f"{v:,}", font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                           for v in (40_000, 80_000)}, font_size=theme.AXIS_LABEL_SIZE)
    return lin, tot


class Ch2Area(SyncedScene):
    scene_id = "ch2_area"

    def construct(self):
        ax = density_axes()
        curve = density_curve(ax)
        self.add(ax, curve)
        self.record_anchor("density_curve", VGroup(density_axes(), density_curve(density_axes())),
                           "start")

        # Switch to a plain (not logarithmic) x axis, where area means count.
        lin, tot = two_axes()
        dcurve = lin.plot(lambda x: 1 / np.log(x), x_range=[X0, 1_000_000],
                          color=theme.CURVE, stroke_width=theme.STROKE)
        t_lab = Text("chance of a prime", font_size=24, color=theme.CURVE).next_to(lin, UP, buff=0.25)
        r_lab = Text("primes so far (estimated)", font_size=24, color=theme.CURVE)
        r_lab.next_to(tot, UP, buff=0.25)
        self.wait_until(0.2)
        t0 = self.now
        # Take the labels out of the axes first: fading them while they are part
        # of the axes made the axis lines blink out for 0.3 s (seen at 60 fps).
        labs = VGroup(ax.x_axis.labels, ax.y_axis.labels)
        ax.x_axis.remove(ax.x_axis.labels)
        ax.y_axis.remove(ax.y_axis.labels)
        self.add(labs)
        self.play(FadeOut(labs), run_time=0.3)
        self.play(ReplacementTransform(VGroup(ax, curve), VGroup(lin, dcurve)), FadeIn(t_lab),
                  run_time=1.4)
        self.motion_window("density_to_linear", t0, self.now)
        # "the chance of a prime at every point": a probe glides along the curve.
        probe = Dot(dcurve.get_start(), radius=0.08, color=theme.HIGHLIGHT)
        self.at("point", FadeIn(probe), run_time=0.3)
        self.play(MoveAlongPath(probe, dcurve.copy()), rate_func=linear,
                  run_time=self.cue("howmany") - self.now)
        # "estimate how many primes there are up to x": the right-hand graph.
        self.at("howmany", FadeIn(tot), FadeIn(r_lab), FadeOut(probe), run_time=0.9)
        self.play(Indicate(r_lab, color=theme.CURVE, scale_factor=1.05), run_time=1.0)

        x = ValueTracker(X0)
        xs_li, ys_li = li_values(2, 1_000_000, n=600)

        def area():
            xv = x.get_value()
            pts = [lin.c2p(X0, 0)] + [lin.c2p(t, 1 / np.log(t)) for t in np.linspace(X0, xv, 80)] \
                + [lin.c2p(xv, 0)]
            return Polygon(*pts, stroke_width=0, fill_color=theme.CURVE, fill_opacity=0.35)

        def traced():
            keep = xs_li <= x.get_value()
            m = VMobject(color=theme.CURVE, stroke_width=theme.STROKE)
            pts = [tot.c2p(a, b) for a, b in zip(xs_li[keep], ys_li[keep])]
            if len(pts) >= 2:
                m.set_points_as_corners(pts)
            return m

        def walker():
            xv = x.get_value()
            yv = float(np.interp(xv, xs_li, ys_li))
            dot = Dot(tot.c2p(xv, yv), radius=0.07, color=theme.HIGHLIGHT)
            # The running total is read out at the dot: the area so far, as a number.
            val = Integer(int(round(yv)), font_size=24, color=theme.HIGHLIGHT)
            val.next_to(dot, UP + LEFT, buff=0.08)
            return VGroup(Line(lin.c2p(xv, 0), lin.c2p(xv, 1 / np.log(xv)), color=theme.HIGHLIGHT,
                               stroke_width=2), dot, val)

        # "add up all those little chances as you walk along": the shaded area on
        # the left grows while the running total on the right is drawn.
        fill, tr, walk = always_redraw(area), always_redraw(traced), always_redraw(walker)
        t0 = self.cue("addup")
        self.wait_until(t0)
        self.add(fill, tr, walk)
        self.mark_cues(["addup"])
        self.play(x.animate(rate_func=linear).set_value(1_000_000), run_time=self.cue("area") - t0)
        self.motion_window("area_sweep", t0, self.now)
        for m in (fill, tr, walk):
            m.clear_updaters()
        a_lab = Text("area", font_size=26, color=theme.TEXT).move_to(lin.c2p(380_000, 0.03))
        self.at("area", FadeIn(a_lab), FadeOut(walk),
                fill.animate.set_fill(opacity=0.55), run_time=0.8)
        self.play(fill.animate.set_fill(opacity=0.35), run_time=0.8)
        # "That area is Gauss's estimate for the staircase."
        eq = headline("Area on the Left  =  Height on the Right", size=32)
        self.at("estimate", FadeIn(eq, shift=DOWN * 0.1), Indicate(tr, color=theme.HIGHLIGHT,
                                                                    scale_factor=1.0), run_time=1.2)
        self.play(Indicate(a_lab, color=theme.HIGHLIGHT), run_time=1.0)
        # "It has a name, the logarithmic integral ... think of it as Gauss's curve."
        name = VGroup(Text("Gauss's Curve", font_size=40, color=theme.CURVE),
                      Text("(the logarithmic integral)", font_size=24, color=theme.MUTED)
                      ).arrange(DOWN, buff=0.1).move_to(UP * theme.TITLE_Y)
        self.at("name", *swap(eq, name), run_time=0.7)
        self.play(Indicate(name[1], color=theme.TEXT, scale_factor=1.05), run_time=1.0)
        self.at("gcurve", Indicate(name[0], color=theme.CURVE, scale_factor=1.1), run_time=0.7)
        # Hand over: the traced curve becomes Gauss's curve on the full-size view.
        right = window_view(0, 1_000_000, stair=False, li=True)
        self.play(FadeOut(VGroup(lin, dcurve, fill, t_lab, r_lab, name, a_lab)), run_time=0.5)
        self.play(ReplacementTransform(VGroup(tot, tr), right), run_time=max(0.4, self.remaining()))
        self.record_anchor("li_view", window_view(0, 1_000_000, stair=False, li=True), "end")
        self.finish()


# --- ch2_compare / ch2_pnt -----------------------------------------------------
TALLY_X = (-4.2, 0.0, 4.2)


def tally(values):
    """Three columns in the headline slot: staircase | Gauss's curve | off by."""
    cols = VGroup()
    for lab, val, col, x in zip(("staircase", "Gauss's curve", "off by"), values,
                                (theme.PRIME, theme.CURVE, theme.HIGHLIGHT), TALLY_X):
        c = VGroup(Text(lab, font_size=22, color=theme.MUTED), Integer(val, font_size=38, color=col))
        c.arrange(DOWN, buff=0.1).move_to([x, theme.TITLE_Y + 0.15, 0])
        cols.add(c)
    return cols


def end_inset(lo, hi, y_lo, y_hi):
    """A close-up of the staircase and Gauss's curve near the right end."""
    a = Axes(x_range=[lo, hi, hi - lo], y_range=[y_lo, y_hi, y_hi - y_lo], x_length=3.6,
             y_length=1.9, tips=False,
             axis_config={"color": theme.MUTED, "stroke_width": 1.5, "include_ticks": False})
    a.move_to(INSET_CENTER)
    g = data("primes")["pi_grid_1000000"]
    xs, ps, ls = (np.array(g[k]) for k in ("x", "pi", "li"))
    keep = xs >= lo
    st = VMobject(color=theme.PRIME, stroke_width=3)
    pts = []
    for x0, x1, p in zip(xs[keep][:-1], xs[keep][1:], ps[keep][:-1]):
        pts += [a.c2p(x0, p), a.c2p(x1, p)]
    st.set_points_as_corners(pts)
    li = VMobject(color=theme.CURVE, stroke_width=3)
    li.set_points_smoothly([a.c2p(x, y) for x, y in zip(xs[keep], ls[keep])])
    box = SurroundingRectangle(a, buff=0.15, color=theme.MUTED, stroke_width=1.5)
    return a, st, li, box


class Ch2Compare(SyncedScene):
    scene_id = "ch2_compare"

    def construct(self):
        v = window_view(0, 1_000_000, stair=False, li=True)
        self.add(v)
        self.record_anchor("li_view", window_view(0, 1_000_000, stair=False, li=True), "start")
        ax = v[0]
        # "Let's put Gauss's curve next to the real staircase."
        self.wait_until(0.4)
        self.play(Indicate(v[2], color=theme.CURVE, scale_factor=1.0), run_time=1.4)
        both = window_view(0, 1_000_000, li=True)
        self.at("together", Create(both[1]), run_time=1.6)
        self.remove(v)
        self.add(both)
        self.bring_to_front(both[2])

        # "Up to a million, the staircase counts 78,498": the tally rolls up as it is read.
        e6, e8 = EST[10 ** 6], EST[10 ** 8]
        cols = tally([0, 0, 0])
        for c, x in zip(cols, TALLY_X):
            pin(c[1], [x, c[1].get_center()[1], 0], None)
        self.at("million", FadeIn(cols[0]), run_time=0.5)
        self.at("count1", ChangeDecimalToValue(cols[0][1], e6["pi"]),
                run_time=self.cue("predicts") - 1.3 - self.cue("count1"))
        self.motion_window("count_staircase", self.cue("count1"), self.now)
        # Close-up: at this scale the two lines look like one; a magnifier shows the gap.
        a, st, li, box = end_inset(990_000, 1_000_000, 77_650, 78_700)
        src = Rectangle(width=0.26, height=0.2, color=theme.HIGHLIGHT, stroke_width=2)
        src.move_to(ax.c2p(1_000_000, e6["pi"]))
        tie = Line(src.get_corner(DOWN + LEFT), box.get_corner(UP + RIGHT), color=theme.MUTED,
                   stroke_width=1.2)
        ilab = Text("up close", font_size=24, color=theme.TEXT)
        ilab.next_to(box, UP, buff=0.1)
        self.play(Create(src), Create(tie), FadeIn(box), FadeIn(ilab), run_time=0.5)
        self.play(Create(st), FadeIn(a), run_time=0.5)
        # "Gauss's curve predicts about 78,628."
        self.at("predicts", FadeIn(cols[1]), Create(li), run_time=0.6)
        self.at("count2", ChangeDecimalToValue(cols[1][1], round(e6["li"])),
                run_time=self.cue("off") - 0.4 - self.cue("count2"))
        self.motion_window("count_li", self.cue("count2"), self.now)
        # "off by about 130"
        gap = DoubleArrow(a.c2p(1_000_000, e6["pi"]) + LEFT * 0.18,
                          a.c2p(1_000_000, e6["li"]) + LEFT * 0.18,
                          buff=0, color=theme.HIGHLIGHT, stroke_width=3,
                          max_tip_length_to_length_ratio=0.3)
        self.at("off", FadeIn(cols[2][0]), GrowFromCenter(gap),
                ChangeDecimalToValue(cols[2][1], round(e6["li"] - e6["pi"])), run_time=0.8)
        self.play(Indicate(cols[2], color=theme.HIGHLIGHT, scale_factor=1.08), run_time=0.8)
        # "out of nearly eighty thousand"
        frac = Text("out of nearly 80,000", font_size=20, color=theme.MUTED)
        frac.next_to(cols[2], DOWN, buff=0.06)
        self.at("outof", FadeIn(frac, shift=UP * 0.08), Indicate(cols[0][1], color=theme.PRIME),
                run_time=0.8)
        self.play(Indicate(gap, color=theme.HIGHLIGHT), run_time=1.0)
        # "Up to a hundred million": zoom out; the tally follows.
        self.at("hundredmillion", FadeOut(VGroup(a, st, li, box, src, tie, ilab, gap, frac)),
                run_time=0.4)
        t0 = self.now
        v8 = morph_window(self, (0, 1_000_000), (0, 100_000_000), run_time=1.8, current=both, li=True)
        self.play(ChangeDecimalToValue(cols[0][1], e8["pi"]),
                  ChangeDecimalToValue(cols[1][1], round(e8["li"])),
                  ChangeDecimalToValue(cols[2][1], round(e8["li"] - e8["pi"])), run_time=0.7)
        self.motion_window("zoom_to_1e8", t0, self.now)
        frac2 = Text("out of almost 6 million", font_size=20, color=theme.MUTED)
        frac2.next_to(cols[2], DOWN, buff=0.06)
        self.at("outof2", FadeIn(frac2, shift=UP * 0.08),
                Indicate(cols[2], color=theme.HIGHLIGHT, scale_factor=1.08), run_time=0.8)
        self.play(FadeOut(VGroup(cols, frac2)), run_time=max(0.3, self.remaining()))
        self.record_anchor("both_1e8", window_view(0, 100_000_000, li=True), "end")
        self.finish()


def error_bars():
    """Percentage error of Gauss's curve at 10^4 ... 10^8, as shrinking bars."""
    est = [e for e in data("primes")["estimates"] if e["x"] >= 10 ** 4]
    pct = [100 * abs(e["li"] - e["pi"]) / e["pi"] for e in est]
    w, gap, h_max = 0.42, 0.55, 1.4
    bars, labs, vals = VGroup(), VGroup(), VGroup()
    for i, (e, p) in enumerate(zip(est, pct)):
        h = max(0.02, h_max * p / pct[0])
        b = Rectangle(width=w, height=h, stroke_width=0, fill_color=theme.HIGHLIGHT, fill_opacity=0.8)
        b.move_to([i * (w + gap), 0, 0], aligned_edge=DOWN)
        bars.add(b)
        k = int(round(np.log10(e["x"])))
        labs.add(MathTex(f"10^{{{k}}}", font_size=24, color=theme.MUTED).move_to([b.get_x(), -0.25, 0]))
        vals.add(MathTex(f"{p:.2g}\\%", font_size=24, color=theme.HIGHLIGHT).next_to(b, UP, buff=0.08))
    title = Text("error of Gauss's curve", font_size=24, color=theme.TEXT)
    title.next_to(VGroup(bars, vals), UP, buff=0.25)
    # A backing card, so the curve behind never runs through the bars or the title.
    card = SurroundingRectangle(VGroup(bars, labs, vals, title), buff=0.22, corner_radius=0.12,
                                color=theme.GRID, stroke_width=1.5)
    card.set_fill(theme.BACKGROUND, opacity=0.94)
    for m in (bars, labs, vals, title):
        m.set_z_index(1)
    g = VGroup(bars, labs, vals, title, card)
    g.move_to(INSET_CENTER + UP * 0.2)
    return g


class Ch2Pnt(SyncedScene):
    scene_id = "ch2_pnt"

    def construct(self):
        v = window_view(0, 100_000_000, li=True)
        self.add(v)
        self.record_anchor("both_1e8", window_view(0, 100_000_000, li=True), "start")
        # "For a hundred years, this was only an observation": a bead rides the curve.
        bead = Dot(v[2].get_start(), radius=0.08, color=theme.HIGHLIGHT)
        self.wait_until(0.4)
        self.play(FadeIn(bead), run_time=0.3)
        obs = headline("For 100 Years: Only an Observation", color=theme.MUTED, size=34)
        self.play(MoveAlongPath(bead, v[2].copy()), rate_func=linear,
                  run_time=self.cue("observation") - self.now)
        self.at("observation", FadeIn(obs, shift=DOWN * 0.1), FadeOut(bead), run_time=0.6)
        self.play(Indicate(obs, color=theme.TEXT, scale_factor=1.04), run_time=1.0)

        # "Then, in 1896, two mathematicians ... independently proved that Gauss was right."
        year = headline("1896", color=theme.CURVE_2, size=48)
        veil = dim_veil(0.88)
        self.at("year", FadeIn(veil), *swap(obs, year), run_time=0.8)
        # Three portraits in a row: the two provers at the sides, Gauss in the middle.
        small = dict(height=1.7, name_size=24, date_size=18)
        names = Group(portrait_card("Jacques Hadamard.png", "Jacques Hadamard",
                                    "1865 \u2013 1963, France", **small),
                      portrait_card("Charles-Jean de La Vall\u00e9e Poussin.png",
                                    "Charles de la Vall\u00e9e Poussin",
                                    "1866 \u2013 1962, Belgium", **small))
        names[0].move_to([-4.4, theme.MAIN_Y + 0.55, 0])
        names[1].move_to([4.4, theme.MAIN_Y + 0.55, 0])
        names[1].align_to(names[0], UP)
        self.at("hadamard", FadeIn(names[0], shift=UP * 0.1), run_time=0.7)
        self.at("poussin", FadeIn(names[1], shift=UP * 0.1), run_time=0.7)
        self.play(Indicate(year, color=theme.CURVE_2, scale_factor=1.06), run_time=1.0)
        gc = gauss_card(**small).move_to([0, theme.MAIN_Y + 0.55, 0])
        gc.align_to(names[0], UP)
        both = VGroup(Text("independently proved:", font_size=28, color=theme.MUTED),
                      Text("Gauss was right", font_size=34, color=theme.CURVE_2),
                      MathTex(r"\checkmark", font_size=44, color=theme.CURVE_2)
                      ).arrange(RIGHT, buff=0.25).move_to(UP * (theme.MAIN_Y - 1.55))
        self.at("proved", FadeIn(gc, shift=UP * 0.1), FadeIn(both[:2], shift=UP * 0.1), run_time=0.9)
        self.play(FadeIn(both[2]), run_time=0.6)
        self.play(Indicate(both[1], color=theme.CURVE_2, scale_factor=1.06), run_time=0.9)

        # "As you go further out, the percentage error ... shrinks towards zero."
        bars = error_bars()
        self.at("further", FadeOut(veil), FadeOut(names), FadeOut(both), FadeOut(gc), run_time=0.8)
        self.at("percent", FadeIn(bars[4]), FadeIn(bars[3]), LaggedStart(
            *[LaggedStart(GrowFromEdge(b, DOWN), FadeIn(lab), FadeIn(val), lag_ratio=0.3)
              for b, lab, val in zip(bars[0], bars[1], bars[2])], lag_ratio=0.45),
            run_time=self.cue("theorem") - 0.3 - self.cue("percent"))
        self.motion_window("error_bars", self.cue("percent"), self.now)
        # "This is a theorem now, called the prime number theorem."
        pnt = VGroup(Text("the prime number theorem", font_size=40, color=theme.CURVE_2),
                     Text("proved in 1896", font_size=22, color=theme.MUTED)
                     ).arrange(DOWN, buff=0.1).move_to(UP * theme.TITLE_Y)
        self.at("theorem", *swap(year, pnt), run_time=0.8)
        self.play(Indicate(pnt[0], color=theme.CURVE_2, scale_factor=1.06), run_time=1.2)
        self.play(Indicate(bars[0][-1], color=theme.HIGHLIGHT, scale_factor=1.5), run_time=1.0)
        # "a twist ... both proofs relied on the ideas from Riemann's paper."
        self.at("twist", FadeOut(bars), run_time=0.9)
        self.at("both", Indicate(pnt[0], color=theme.HIGHLIGHT, scale_factor=1.05), run_time=0.9)
        paper = paper_icon().scale(0.55).move_to(INSET_CENTER + LEFT * 0.6 + UP * 0.1)
        cap = VGroup(Text("Riemann's paper", font_size=26, color=theme.TEXT),
                     Text("1859", font_size=22, color=theme.MUTED)
                     ).arrange(DOWN, buff=0.08, aligned_edge=LEFT)
        cap.next_to(paper, RIGHT, buff=0.3)
        self.at("riemann", FadeIn(paper, shift=RIGHT * 0.2), FadeIn(cap), run_time=0.9)
        self.play(Indicate(paper[1], color=theme.HIGHLIGHT, scale_factor=1.6), run_time=0.9)
        self.fill("wrong", paper, cap, color=theme.HIGHLIGHT, scale=1.08)
        # "But right in percentage terms can still mean wrong by a lot. So how wrong is the guess?"
        qq = headline("Right in Percent ... but How Wrong?", size=34)
        self.at("wrong", FadeOut(VGroup(paper, cap)), *swap(pnt, qq), run_time=0.9)
        t = self.remaining() - 0.7
        if t > 0.25:
            n = max(1, int(-(-t // 1.6)))
            for _ in range(n):
                self.play(Indicate(qq, color=theme.HIGHLIGHT, scale_factor=1.06), run_time=t / n)
        self.play(FadeOut(qq), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("both_1e8", window_view(0, 100_000_000, li=True), "end")
        self.finish()
