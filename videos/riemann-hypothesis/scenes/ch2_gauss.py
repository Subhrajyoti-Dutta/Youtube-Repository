"""Chapter 2: Gauss's guess."""
import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Axes, Create, Dot, FadeIn, FadeOut,
                   LaggedStart, MathTex, Polygon, Rectangle, Square, Text, Transform,
                   ValueTracker, VGroup, VMobject, Write, always_redraw, linear,
                   ReplacementTransform, Indicate)

from anchors import (PRIMES_10K, data, dim_veil, li_values, morph_window, paper_icon,
                     pi_of, window_view)
from mathvid import theme
from mathvid.synced import SyncedScene

WINDOWS = data("windows")


def block_counts(n_blocks=10):
    """Primes in each block of 1000 (Gauss's 'chiliads')."""
    return [sum(1 for p in PRIMES_10K if 1000 * i <= p < 1000 * (i + 1)) for i in range(n_blocks)]


class Ch2Gauss(SyncedScene):
    scene_id = "ch2_gauss"

    def construct(self):
        v = window_view(0, 1_000_000)
        self.add(v)
        self.record_anchor("stair_million", v, "start")
        veil = dim_veil(0.85)
        name = VGroup(Text("Carl Friedrich Gauss", font_size=40, color=theme.TEXT),
                      Text("about 15 years old, 1792", font_size=26, color=theme.MUTED)
                      ).arrange(DOWN, buff=0.15).to_edge(UP, buff=0.6)
        self.at("gauss", FadeIn(veil), FadeIn(name, shift=DOWN * 0.15), run_time=0.8)

        counts = block_counts()
        rows = VGroup()
        for i, c in enumerate(counts):
            lab = Text(f"{1000 * i:,} to {1000 * (i + 1):,}", font_size=24, color=theme.MUTED)
            num = Text(str(c), font_size=28, color=theme.PRIME)
            rows.add(VGroup(lab, num))
        for r in rows:
            r[1].next_to(r[0], RIGHT, buff=0.4)
        rows.arrange(DOWN, buff=0.12, aligned_edge=LEFT).next_to(name, DOWN, buff=0.5)
        nums = VGroup(*[r[1] for r in rows])
        nums.align_to(rows, RIGHT).shift(RIGHT * 0.4)
        header = Text("primes in each block of 1,000", font_size=24, color=theme.TEXT)
        header.next_to(rows, UP, buff=0.2)
        self.at("blocks", FadeIn(header),
                LaggedStart(*[FadeIn(r, shift=UP * 0.1) for r in rows], lag_ratio=0.25),
                run_time=2.5)
        self.motion_window("table_in", self.cue("blocks"), self.cue("blocks") + 2.5)
        # "pattern": the counts slowly shrink. Draw them as bars to show it.
        bars = VGroup(*[Rectangle(width=c / 60, height=0.22, stroke_width=0,
                                  fill_color=theme.PRIME, fill_opacity=0.5)
                        .next_to(n, RIGHT, buff=0.3).align_to(nums, LEFT).shift(RIGHT * 0.8)
                        for c, n in zip(counts, nums)])
        self.at("pattern", LaggedStart(*[FadeIn(b, shift=RIGHT * 0.2) for b in bars],
                                       lag_ratio=0.15), run_time=1.0)
        self.hold(1.0, reserve=0.8)
        self.play(FadeOut(VGroup(name, header, rows, bars)), FadeOut(v), FadeOut(veil),
                  run_time=max(0.4, min(0.8, self.remaining())))
        self.finish()


def prime_grid(w, color=theme.PRIME, cols=40, cell=0.07):
    """1000 numbers as a 25 x 40 grid of cells; primes lit."""
    g = VGroup()
    for i, f in enumerate(w["flags"]):
        sq = Square(cell * 0.82, stroke_width=0,
                    fill_color=color if f else theme.GRID, fill_opacity=1 if f else 0.5)
        sq.move_to(RIGHT * (i % cols) * cell + DOWN * (i // cols) * cell)
        g.add(sq)
    return g


def grids_layout():
    """Four 1000-number blocks near 10^3, 10^6, 10^9, 10^12 and their captions."""
    grids = VGroup(*[prime_grid(w) for w in WINDOWS]).arrange(RIGHT, buff=0.45)
    grids.move_to(UP * 0.4)
    titles = VGroup(*[Text(t, font_size=24, color=theme.TEXT).next_to(g, UP, buff=0.2)
                      for t, g in zip(["near 1,000", "near a million", "near a billion",
                                       "near a trillion"], grids)])
    return grids, titles


def caption(text, grid, color=theme.PRIME):
    return Text(text, font_size=28, color=color).next_to(grid, DOWN, buff=0.3)


class Ch2Thinning(SyncedScene):
    scene_id = "ch2_thinning"

    def construct(self):
        grids, titles = grids_layout()
        caps = VGroup()
        for i, (word, n) in enumerate([("seven", 7), ("fourteen", 14), ("twentyone", 21)]):
            t0 = self.cue(word) - 1.0
            self.wait_until(max(self.now, t0))
            self.play(FadeIn(grids[i], lag_ratio=0.002), FadeIn(titles[i]), run_time=0.9)
            cap = caption(f"about 1 in {n}", grids[i])
            caps.add(cap)
            self.at(word, FadeIn(cap, shift=UP * 0.1), run_time=0.4)
        arrows = VGroup(*[MathTex(r"+7", font_size=34, color=theme.HIGHLIGHT)
                          .move_to((caps[i].get_center() + caps[i + 1].get_center()) / 2 + DOWN * 0.5)
                          for i in range(2)])
        self.at("add", LaggedStart(*[FadeIn(a, shift=UP * 0.1) for a in arrows], lag_ratio=0.5),
                run_time=1.0)
        q = caption("1 in ?", grids[3], color=theme.HIGHLIGHT)
        self.at("trillion", FadeIn(grids[3], lag_ratio=0.002), FadeIn(titles[3]), run_time=0.9)
        self.play(FadeIn(q, shift=UP * 0.1), run_time=0.4)
        anchor = VGroup(grids, titles, caps, arrows, q)
        self.record_anchor("thinning", anchor, "end")
        self.finish()


class Ch2Digits(SyncedScene):
    scene_id = "ch2_digits"

    def construct(self):
        grids, titles = grids_layout()
        caps = VGroup(*[caption(f"about 1 in {n}", grids[i]) for i, n in enumerate((7, 14, 21))])
        arrows = VGroup(*[MathTex(r"+7", font_size=34, color=theme.HIGHLIGHT)
                          .move_to((caps[i].get_center() + caps[i + 1].get_center()) / 2 + DOWN * 0.5)
                          for i in range(2)])
        q = caption("1 in ?", grids[3], color=theme.HIGHLIGHT)
        self.add(grids, titles, caps, arrows, q)
        self.record_anchor("thinning", VGroup(grids, titles, caps, arrows, q), "start")

        ans = caption("about 1 in 28", grids[3])
        a3 = arrows[0].copy().move_to((caps[2].get_center() + ans.get_center()) / 2 + DOWN * 0.5)
        self.at("twentyeight", Transform(q, ans), FadeIn(a3), run_time=0.6)
        # Each block's title becomes its number of digits.
        digits = VGroup(*[Text(f"{d} digits", font_size=24, color=theme.HIGHLIGHT).move_to(t)
                          for d, t in zip((4, 7, 10, 13), titles)])
        self.at("digits", *[Transform(t, d) for t, d in zip(titles, digits)], run_time=0.8)
        self.motion_window("titles_to_digits", self.cue("digits"), self.cue("digits") + 0.8)
        word = Text("logarithm  \u2248  how many digits a number has", font_size=30,
                    color=theme.TEXT).to_edge(DOWN, buff=1.1)
        self.at("logarithm", FadeIn(word, shift=UP * 0.1), run_time=0.7)
        formula = MathTex(r"\text{chance of being prime near } x \;\approx\; \frac{1}{\log x}",
                          font_size=44).to_edge(DOWN, buff=0.6)
        formula[0][-6:].set_color(theme.CURVE)
        self.at("formula", FadeOut(word, shift=DOWN * 0.1), run_time=theme.LABEL_RETIRE_TIME)
        self.play(Write(formula), run_time=1.2)
        self.hold(1.5, reserve=0.8)
        self.play(FadeOut(VGroup(grids, titles, caps, arrows, q, a3)),
                  formula.animate.to_edge(UP, buff=0.5), run_time=0.8)
        self.record_anchor("density_formula", formula, "end")
        self.finish()


def density_formula():
    f = MathTex(r"\text{chance of being prime near } x \;\approx\; \frac{1}{\log x}", font_size=44)
    f[0][-6:].set_color(theme.CURVE)
    return f.to_edge(UP, buff=0.5)


def density_axes():
    ax = Axes(x_range=[2.5, 8.5, 1], y_range=[0, 0.16, 0.04], x_length=10, y_length=4.2,
              tips=False, axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE})
    ax.move_to(DOWN * 0.6)
    ax.x_axis.add_labels({k: MathTex(f"10^{k}", font_size=28, color=theme.MUTED) for k in range(3, 9)})
    ax.y_axis.add_labels({y: Text(f"1 in {round(1 / y)}", font_size=20, color=theme.MUTED)
                          for y in (0.04, 0.08, 0.12)})
    return ax


class Ch2Density(SyncedScene):
    scene_id = "ch2_density"

    def construct(self):
        f = density_formula()
        self.add(f)
        self.record_anchor("density_formula", f, "start")
        ax = density_axes()
        self.play(Create(ax), run_time=1.0)
        dens = data("primes")["density"]
        dots = VGroup(*[Dot(ax.c2p(np.log10(d["x"]), d["fraction"]), radius=0.08, color=theme.PRIME)
                        for d in dens])
        lab1 = Text("measured", font_size=24, color=theme.PRIME).next_to(dots[0], UP + RIGHT, buff=0.15)
        self.at("actual", LaggedStart(*[FadeIn(d, scale=0.5) for d in dots], lag_ratio=0.3),
                FadeIn(lab1), run_time=1.5)
        curve = ax.plot(lambda k: 1 / (k * np.log(10)), x_range=[2.5, 8.5], color=theme.CURVE,
                        stroke_width=theme.STROKE)
        lab2 = MathTex(r"\frac{1}{\log x}", font_size=36, color=theme.CURVE).next_to(
            ax.c2p(7.5, 1 / (7.5 * np.log(10))), UP, buff=0.3)
        self.at("gausscurve", Create(curve), FadeIn(lab2), run_time=1.5)
        self.at("match", *[d.animate.scale(1.4) for d in dots], run_time=0.4)
        self.play(*[d.animate.scale(1 / 1.4) for d in dots], run_time=0.4)
        self.hold(1.0, reserve=0.8)
        self.play(FadeOut(VGroup(dots, lab1, lab2, f)), run_time=0.8)
        self.record_anchor("density_curve", VGroup(ax, curve), "end")
        self.finish()


class Ch2Area(SyncedScene):
    scene_id = "ch2_area"

    def construct(self):
        ax = density_axes()
        curve = ax.plot(lambda k: 1 / (k * np.log(10)), x_range=[2.5, 8.5], color=theme.CURVE,
                        stroke_width=theme.STROKE)
        self.add(ax, curve)
        self.record_anchor("density_curve", VGroup(ax, curve), "start")

        # Switch to a linear x axis (0 to a million) where "area" means "count".
        lin = Axes(x_range=[0, 1_000_000, 200_000], y_range=[0, 0.08, 0.02], x_length=5.4,
                   y_length=3.4, tips=False,
                   axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE})
        lin.to_edge(LEFT, buff=0.7).shift(DOWN * 0.4)
        lin.x_axis.add_labels({1_000_000: Text("1 million", font_size=20, color=theme.MUTED)})
        dcurve = lin.plot(lambda x: 1 / np.log(max(x, 3.0)), x_range=[12_000, 1_000_000],
                          color=theme.CURVE, stroke_width=theme.STROKE)
        t_lab = Text("chance of a prime", font_size=24, color=theme.CURVE).next_to(lin, UP, buff=0.2)
        self.play(ReplacementTransform(VGroup(ax, curve), VGroup(lin, dcurve)), FadeIn(t_lab),
                  run_time=1.5)
        self.motion_window("density_to_linear", self.now - 1.5, self.now)

        right = window_view(0, 1_000_000, stair=False, li=True)
        rax = right[0]
        r_lab = Text("running total", font_size=24, color=theme.CURVE).next_to(right, UP, buff=0.2)
        # Small copy of the count axes on the right half.
        rsmall = Axes(x_range=[0, 1_000_000, 200_000], y_range=[0, 80_000, 20_000], x_length=5.4,
                      y_length=3.4, tips=False,
                      axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE})
        rsmall.to_edge(RIGHT, buff=0.7).shift(DOWN * 0.4)
        rsmall.x_axis.add_labels({1_000_000: Text("1 million", font_size=20, color=theme.MUTED)})
        r_lab.next_to(rsmall, UP, buff=0.2)
        x = ValueTracker(12_000)
        xs_li, ys_li = li_values(2, 1_000_000, n=600)

        def area():
            xv = x.get_value()
            pts = [lin.c2p(12_000, 0)] + [lin.c2p(t, 1 / np.log(t))
                                          for t in np.linspace(12_000, xv, 80)] + [lin.c2p(xv, 0)]
            return Polygon(*pts, stroke_width=0, fill_color=theme.CURVE, fill_opacity=0.35)

        def traced():
            xv = x.get_value()
            keep = xs_li <= xv
            m = VMobject(color=theme.CURVE, stroke_width=theme.STROKE)
            pts = [rsmall.c2p(a, b) for a, b in zip(xs_li[keep], ys_li[keep])]
            if len(pts) >= 2:
                m.set_points_as_corners(pts)
            return m

        fill = always_redraw(area)
        tr = always_redraw(traced)
        self.at("addup", FadeIn(rsmall), FadeIn(r_lab), run_time=0.8)
        self.add(fill, tr)
        t0 = self.cue("area")
        self.at("area", x.animate(rate_func=linear).set_value(1_000_000), run_time=5.0)
        self.motion_window("area_sweep", t0, t0 + 5.0)
        fill.clear_updaters(); tr.clear_updaters()
        name = Text("Gauss's curve (the logarithmic integral)", font_size=26, color=theme.CURVE)
        name.next_to(rsmall, DOWN, buff=0.5)
        self.at("name", FadeIn(name, shift=UP * 0.1), run_time=0.6)
        self.hold(1.2, reserve=1.6)
        # Hand over: the traced curve becomes Gauss's curve on the full-size view.
        self.play(FadeOut(VGroup(lin, dcurve, fill, t_lab, r_lab, name)), run_time=0.6)
        self.play(ReplacementTransform(VGroup(rsmall, tr), right), run_time=1.0)
        self.record_anchor("li_view", right, "end")
        self.finish()


class Ch2Compare(SyncedScene):
    scene_id = "ch2_compare"

    def construct(self):
        v = window_view(0, 1_000_000, stair=False, li=True)
        self.add(v)
        self.record_anchor("li_view", v, "start")
        both = window_view(0, 1_000_000, li=True)
        self.at("together", FadeIn(both[1]), run_time=1.0)
        self.remove(v)
        self.add(both)
        self.bring_to_front(both[-1])

        def readout(rows):
            g = VGroup(*[VGroup(Text(a, font_size=26, color=theme.MUTED),
                                Text(b, font_size=30, color=c)).arrange(RIGHT, buff=0.25)
                         for a, b, c in rows]).arrange(DOWN, aligned_edge=LEFT, buff=0.15)
            return g.to_corner(UP + LEFT, buff=0.5)

        est = {e["x"]: e for e in data("primes")["estimates"]}
        e6, e8 = est[10 ** 6], est[10 ** 8]
        r1 = readout([("staircase:", f"{e6['pi']:,}", theme.PRIME)])
        self.at("million", FadeIn(r1), run_time=0.5)
        r2 = readout([("staircase:", f"{e6['pi']:,}", theme.PRIME),
                      ("Gauss's curve:", f"{round(e6['li']):,}", theme.CURVE)])
        self.at("predicts", Transform(r1, r2), run_time=0.5)
        r3 = readout([("staircase:", f"{e6['pi']:,}", theme.PRIME),
                      ("Gauss's curve:", f"{round(e6['li']):,}", theme.CURVE),
                      ("off by:", f"{round(e6['li'] - e6['pi']):,}", theme.HIGHLIGHT)])
        self.at("off", Transform(r1, r3), run_time=0.5)
        self.wait_until(self.cue("hundredmillion"))
        t0 = self.now
        self._log["cues"].append({"cue": "hundredmillion", "target": self.cue("hundredmillion"),
                                  "lead": 0.0, "frame": self.frame_no, "animated": True})
        v8 = morph_window(self, (0, 1_000_000), (0, 100_000_000), run_time=2.0, current=both, li=True)
        r4 = readout([("staircase:", f"{e8['pi']:,}", theme.PRIME),
                      ("Gauss's curve:", f"{round(e8['li']):,}", theme.CURVE),
                      ("off by:", f"{round(e8['li'] - e8['pi']):,}", theme.HIGHLIGHT)])
        self.play(Transform(r1, r4), run_time=0.5)
        self.motion_window("zoom_to_1e8", t0, self.now)
        self.hold(2.0, reserve=0.6)
        self.play(FadeOut(r1), run_time=0.6)
        self.record_anchor("both_1e8", v8, "end")
        self.finish()


class Ch2Pnt(SyncedScene):
    scene_id = "ch2_pnt"

    def construct(self):
        v = window_view(0, 100_000_000, li=True)
        self.add(v)
        self.record_anchor("both_1e8", v, "start")
        obs = Text("only an observation", font_size=30, color=theme.MUTED).to_corner(UP + LEFT, buff=0.5)
        self.at("observation", FadeIn(obs), run_time=0.5)
        badge = VGroup(Text("THEOREM, 1896", font_size=30, color=theme.CURVE_2),
                       Text("Hadamard and de la Vall\u00e9e Poussin", font_size=24, color=theme.TEXT)
                       ).arrange(DOWN, buff=0.1).to_corner(UP + LEFT, buff=0.5)
        self.at("year", FadeOut(obs), FadeIn(badge, shift=DOWN * 0.1), run_time=0.7)
        est = data("primes")["estimates"]
        rows = VGroup(*[Text(f"up to {e['x']:,}:  off by {100 * abs(e['li'] - e['pi']) / e['pi']:.3g}%",
                             font_size=24, color=theme.HIGHLIGHT)
                        for e in est[3:]]).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        rows.to_corner(UP + RIGHT, buff=0.5).shift(DOWN * 0.1)
        self.at("percent", LaggedStart(*[FadeIn(r) for r in rows], lag_ratio=0.4), run_time=2.0)
        self.at("theorem", badge[0].animate.scale(1.15), run_time=0.4)
        self.play(badge[0].animate.scale(1 / 1.15), run_time=0.4)
        icon = paper_icon().scale(0.45).next_to(badge, DOWN, aligned_edge=LEFT, buff=0.3)
        cap = Text("Riemann, 1859", font_size=22, color=theme.MUTED).next_to(icon, RIGHT, buff=0.2)
        self.at("riemann", FadeOut(rows), FadeIn(icon, shift=RIGHT * 0.3), FadeIn(cap), run_time=0.9)
        self.hold(1.5, reserve=0.7)
        self.play(FadeOut(VGroup(badge, icon, cap)), run_time=0.7)
        self.record_anchor("both_1e8", v, "end")
        self.finish()
