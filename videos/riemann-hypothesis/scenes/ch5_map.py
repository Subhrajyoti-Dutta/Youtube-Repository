"""Chapter 5: Riemann's map.

The owner asked (2026-12-18) for a calm grid picture instead of a coloured map:
a grid of lines in the input plane s (left panel) is carried by zeta to its
image in the output plane (right panel). Every line is computed by
math/09_grid.py with mpmath; the scenes only place the points.

Scenes and the states they hand on:
  ch5_plane     -> map_axes()      the empty map: grid, two axes, numbers
  ch5_colors    -> colors_end()    two panels, the grid right of 1 and its picture
  ch5_wall      -> wall_end()      the wall at 1, left of it shaded
  ch5_continue  -> full_map()      the continued grid on the whole map
  ch5_zeros     -> zeros_end()     the mirror formula and the trivial zeros
  ch5_strip     -> strip_top()     the center line climbed to 40, and its picture
  ch5_statement                    the strip (left) and the staircase (right)
"""
import numpy as np
from manim import (ReplacementTransform, DL, DOWN, DR, LEFT, ORIGIN, PI, RIGHT, UL, UP, UR, Arc, Arrow, Circle, Create,
                   CurvedArrow, DashedLine, DashedVMobject, Dot, FadeIn, FadeOut, Flash, GrowArrow,
                   GrowFromCenter, Indicate, LaggedStart, Line, MathTex, Rectangle, Square,
                   SurroundingRectangle, Text, Transform, TransformFromCopy, ValueTracker, VGroup,
                   VMobject, always_redraw, smooth)

from anchors import data, headline, window_view
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.synced import SyncedScene

GAMMAS = data("zeros")["zeros_imag"]
MAP_Y0 = -0.15
RE0, RE1 = -7.0, 5.0        # the big map of ch5_plane
IM0, IM1 = -2.45, 2.45
ACCENT = theme.CRITICAL_LINE           # the dial s (as in chapter 4)


def P(re, im=0.0):
    return np.array([re + 1.0, im + MAP_Y0, 0.0])


def swap(old, new):
    """One label leaves, then the next arrives (never both half visible)."""
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


# --- the map's axes -----------------------------------------------------------------
def real_axis():
    line = Line(P(RE0), P(RE1), color=theme.MUTED, stroke_width=theme.THIN_STROKE)
    vals = list(range(int(RE0) + 1, int(RE1)))
    ticks = VGroup(*[Line(P(v, -0.07), P(v, 0.07), color=theme.MUTED, stroke_width=theme.THIN_STROKE)
                     for v in vals])
    labels = VGroup()
    for v in vals:
        t = MathTex(str(v), font_size=24, color=theme.TEXT)
        t.move_to(P(v, -0.3))
        t.set_stroke(theme.BACKGROUND, width=4, background=True)
        labels.add(t)
    return VGroup(line, ticks, labels)


def imag_axis():
    return Line(P(0, IM0), P(0, IM1), color=theme.MUTED, stroke_width=theme.THIN_STROKE)


def grid():
    v = [Line(P(x, IM0), P(x, IM1)) for x in range(int(RE0), int(RE1) + 1)]
    h = [Line(P(RE0, y), P(RE1, y)) for y in range(-2, 3)]
    return VGroup(*v, *h).set_stroke(theme.GRID, 1.2)


def map_axes():
    """ch5_plane -> ch5_colors: the empty map."""
    return VGroup(grid(), imag_axis(), real_axis())


def strip_zeros(width=1.0, x=0.0, y0=-2.45, y1=2.25, h_max=62.0, ruler=True, zeros=None):
    """The schematic strip: band 0..1 (width `width`), the center line, the
    zeros as red dots, heights 0..h_max squeezed into y0..y1."""
    sy = (y1 - y0) / h_max
    band = Rectangle(width=width, height=y1 - y0, stroke_width=0, fill_color=ACCENT, fill_opacity=0.1)
    band.move_to([x, (y0 + y1) / 2, 0])
    edges = VGroup(*[DashedLine([x + s * width / 2, y0, 0], [x + s * width / 2, y1, 0], color=ACCENT,
                                stroke_width=1.5, dash_length=0.1) for s in (-1, 1)])
    line = Line([x, y0, 0], [x, y1, 0], color=ACCENT, stroke_width=3)
    gs = [g for g in (zeros or GAMMAS) if g <= h_max]
    dots = VGroup(*[Dot([x, y0 + g * sy, 0], radius=0.07, color=theme.ZERO) for g in gs])
    g = VGroup(band, edges, line, dots)
    if ruler:
        r = VGroup()
        for h in range(0, int(h_max) + 1, 20):
            r.add(MathTex(str(h), font_size=22, color=theme.MUTED).move_to([x - width / 2 - 0.35, y0 + h * sy, 0]))
        g.add(r)
    return g


def faint_stairs():
    w = window_view(0, 40)
    w.scale_to_fit_width(5.6).move_to([3.3, -0.25, 0])
    # Fainter strokes only: set_opacity would also fill the staircase polygon.
    w.set_stroke(opacity=0.45)
    for lab in (*w[0].x_axis.labels, *w[0].y_axis.labels, *w[2]):
        lab.set_fill(opacity=0.45)
    return w


def statement_end():
    """ch5_statement -> (title card) -> ch6_formula: strip left, staircase right."""
    sz = strip_zeros()
    sz.move_to([-3.6, sz.get_y(), 0])
    return VGroup(sz, faint_stairs())


def _scattered(m):
    """A group of separate small marks (dots, ticks): indicate them one by one."""
    from manim import Dot
    return isinstance(m, VGroup) and len(m) > 2 and all(isinstance(x, (Dot, Line)) for x in m)


def each(group, color=None, scale=1.5, lag=0.08):
    """Indicate every member in place (not the group about its center)."""
    return LaggedStart(*[Indicate(m, color=color or theme.TEXT, scale_factor=scale) for m in group],
                       lag_ratio=lag)


class Ch5Scene(SyncedScene):
    def fill(self, cue, *mobs, color=None, m=0.05, scale=1.04):
        """Keep the picture alive until a cue: gentle glows on `mobs`."""
        t = self.cue(cue) - self.now - m
        if t < 0.25:
            return
        n = max(1, int(np.ceil(t / 1.6)))
        scale = max(scale, 1.06)   # a visible pulse: QA counts a stretch with no moving pixel as still
        for _ in range(n):
            self.play(*[each(x, color, max(scale, 1.4)) if _scattered(x) else
                        Indicate(x, color=color or theme.TEXT, scale_factor=scale) for x in mobs],
                      run_time=t / n)


# --- the two panels: input (left) and output (right) ------------------------------------
G = data("grid")
# Panels (owner, 2026-12-18): the output at its v3 zoom, centred on the
# picture; the input grid symmetric about the pole at 1. Both panels share the
# centre line, the zeta arrow sits centred between them.
K_IN, K_OUT = 0.37, 0.75     # same panel size: 14 x 10 * 0.37 ~ 6.8 x 5 * 0.75
GAP = 1.4
X_IN = -GAP / 2 - K_IN * 14.0 / 2 - K_IN * 1.0      # input window Re -6..8 is centred on 1
X_OUT = GAP / 2 + K_OUT * 6.8 / 2 - K_OUT * 0.6      # output window Re -2.8..4 is centred on 0.6
PY = MAP_Y0
SRE, SIM = G["window_in"]["re"], G["window_in"]["im"]
WRE, WIM = G["window_out"]["re"], G["window_out"]["im"]
V_COL, H_COL = theme.CURVE, theme.CURVE_2   # vertical / horizontal grid lines (muted, thin)
LINE_W, LINE_OP = 1.8, 0.75
LABEL_Y = 2.05


def PIN(re, im=0.0):
    return np.array([X_IN + K_IN * re, PY + K_IN * im, 0.0])


def POUT(re, im=0.0):
    return np.array([X_OUT + K_OUT * re, PY + K_OUT * im, 0.0])


def num(v, size=22):
    return MathTex(str(v), font_size=size, color=theme.MUTED)


def in_axes():
    gr = VGroup(*[Line(PIN(x, SIM[0]), PIN(x, SIM[1])) for x in range(int(SRE[0]), int(SRE[1]) + 1)],
                *[Line(PIN(SRE[0], y), PIN(SRE[1], y)) for y in (-2, -1, 0, 1, 2)]).set_stroke(theme.GRID, 1)
    ax = Line(PIN(SRE[0]), PIN(SRE[1]), color=theme.MUTED, stroke_width=1.5)
    ay = Line(PIN(0, SIM[0]), PIN(0, SIM[1]), color=theme.MUTED, stroke_width=1.5)
    labs = VGroup(*[num(v).move_to(PIN(v, -0.4 * K_OUT / K_IN)) for v in (-6, -4, -2, 0, 2, 4, 6, 8)])
    labs[3].shift(LEFT * 0.14)
    title = VGroup(Text("input", font_size=22, color=theme.MUTED),
                   MathTex("s", font_size=32, color=ACCENT)).arrange(RIGHT, buff=0.12)
    title.move_to([PIN(1)[0], LABEL_Y, 0])
    return VGroup(gr, ax, ay, labs, title)


def out_axes():
    gr = VGroup(*[Line(POUT(x, WIM[0]), POUT(x, WIM[1])) for x in range(int(WRE[0]), int(WRE[1]) + 1)],
                *[Line(POUT(WRE[0], y), POUT(WRE[1], y)) for y in (-2, -1, 0, 1, 2)]).set_stroke(theme.GRID, 1)
    ax = Line(POUT(WRE[0]), POUT(WRE[1]), color=theme.MUTED, stroke_width=1.5)
    ay = Line(POUT(0, WIM[0]), POUT(0, WIM[1]), color=theme.MUTED, stroke_width=1.5)
    labs = VGroup(*[num(v).move_to(POUT(v, -0.4)) for v in (-2, 0, 2, 4)])
    labs[1].shift(LEFT * 0.14)
    title = VGroup(Text("output", font_size=22, color=theme.MUTED),
                   MathTex(r"\zeta(s)", font_size=32, color=theme.TEXT)).arrange(RIGHT, buff=0.12)
    title.move_to([POUT(0.6)[0], LABEL_Y, 0])
    return VGroup(gr, ax, ay, labs, title)


def panel_arrow():
    a = CurvedArrow(np.array([-0.55, PY + 0.35, 0]), np.array([0.55, PY + 0.35, 0]), angle=-PI / 4,
                    color=theme.MUTED, stroke_width=2.5)
    lab = MathTex(r"\zeta", font_size=34, color=theme.TEXT).next_to(a, UP, buff=0.05)
    return VGroup(a, lab)


def panels():
    return VGroup(in_axes(), out_axes(), panel_arrow())


def path(pts, f, col, w=LINE_W, op=LINE_OP):
    m = VMobject(stroke_color=col, stroke_width=w, stroke_opacity=op)
    m.set_points_as_corners([f(a, b) for a, b in pts])
    return m


def clipped(pieces, pad=0.05):
    """Cut every piece where its image leaves the output window (both the input
    and the output side, so piece i still matches piece i)."""
    out = []
    for p in pieces:
        run_s, run_w = [], []
        for a, b in zip(p["s"], p["w"]):
            if WRE[0] - pad <= b[0] <= WRE[1] + pad and WIM[0] - pad <= b[1] <= WIM[1] + pad:
                run_s.append(a)
                run_w.append(b)
            else:
                if len(run_s) > 2:
                    out.append({"s": run_s, "w": run_w})
                run_s, run_w = [], []
        if len(run_s) > 2:
            out.append({"s": run_s, "w": run_w})
    return out


def lines(key):
    """(input pieces, output pieces) of a grid: same order, so piece i of one
    morphs into piece i of the other."""
    ins, outs = VGroup(), VGroup()
    for ln in G[key]:
        col = V_COL if ln["kind"] == "v" else H_COL
        for p in clipped(ln["pieces"]):
            ins.add(path(p["s"], PIN, col))
            outs.add(path(p["w"], POUT, col))
    return ins, outs


def carry(ins, outs, lag=0.03):
    """Every input line travels to where zeta sends it."""
    # The travelling copy starts invisible and fades in as it moves: a copy laid
    # exactly on its original doubled the brightness in one frame (a snap).
    return LaggedStart(*[ReplacementTransform(i.copy().set_stroke(opacity=0), o) for i, o in zip(ins, outs)],
                       lag_ratio=lag)


def colors_end():
    """ch5_colors -> ch5_wall: both panels, the grid right of the wall and its picture."""
    a_in, a_out = lines("grid_a")
    return VGroup(panels(), a_in, a_out)


def wall_line():
    return DashedLine(PIN(1, SIM[0]), PIN(1, SIM[1]), dash_length=0.1, color=theme.HIGHLIGHT, stroke_width=2.5)


def wall_label():
    return Text("the wall", font_size=22, color=theme.HIGHLIGHT).next_to(PIN(1, SIM[0]), DOWN, buff=0.45)


def shade():
    """Left of the wall: where Euler's sum gives nothing."""
    x0, x1 = PIN(SRE[0])[0], PIN(1)[0]
    r = Rectangle(width=x1 - x0, height=PIN(0, SIM[1])[1] - PIN(0, SIM[0])[1], stroke_width=0,
                  fill_color=theme.BACKGROUND, fill_opacity=0.75)
    return r.move_to([(x0 + x1) / 2, PY, 0])


def wall_end():
    """ch5_wall -> ch5_continue."""
    return VGroup(colors_end(), shade(), wall_line(), wall_label())


def pole_mark():
    d = Dot(PIN(1, 0), radius=0.07, color=theme.TEXT)
    ring = Circle(radius=0.16, color=theme.TEXT, stroke_width=2).move_to(d)
    return VGroup(d, ring)


def full_map():
    """ch5_continue -> ch5_zeros: the whole grid and its picture; s = 1 is the one missing point."""
    a_in, a_out = lines("grid_a")
    b_in, b_out = lines("grid_b")
    return VGroup(panels(), b_in, b_out, a_in, a_out, pole_mark())


def theorem_head():
    return headline("THEOREM: One Smooth Way to Continue", size=32, color=theme.CURVE_2)


MIRROR = r"\zeta(s)", "=", r"2^s\,\pi^{s-1}", r"\sin\!\left(\frac{\pi s}{2}\right)", r"\Gamma(1-s)", r"\zeta(1-s)"


def mirror_formula():
    f = MathTex(*MIRROR, font_size=38)
    f[0].set_color(ACCENT)
    f[5].set_color(ACCENT)
    f[3].set_color(theme.HIGHLIGHT)
    f[2].set_color(theme.MUTED)
    f[4].set_color(theme.MUTED)
    return f.move_to(UP * theme.TITLE_Y)


def trivial_dots():
    return VGroup(*[Dot(PIN(v), radius=0.08, color=theme.ZERO) for v in (-2, -4, -6)])


def trivial_label():
    return Text("trivial zeros", font_size=22, color=theme.ZERO).move_to([PIN(-4)[0], PIN(0, SIM[0])[1] - 0.45, 0])


def origin_mark():
    return VGroup(Dot(POUT(0), radius=0.08, color=theme.ZERO),
                  Circle(radius=0.2, color=theme.ZERO, stroke_width=2).move_to(POUT(0)))


def zeros_end():
    """ch5_zeros -> ch5_strip: dim picture, the mirror formula, the trivial zeros."""
    fm = full_map()
    for m in fm[1:5]:
        m.set_stroke(opacity=0.18)
    return VGroup(fm, mirror_formula(), trivial_dots(), trivial_label(), origin_mark())


# --- the climb up the center line (ch5_strip) ---------------------------------------------
CRIT_T = np.array(G["crit"]["t"])
CRIT_W = np.array(G["crit"]["w"])
CLIMB_X, CLIMB_Y0, CLIMB_Y1, CLIMB_H = -3.4, -2.3, 2.1, 42.0
TOP_T = 40.0


def climb_y(t):
    return CLIMB_Y0 + t * (CLIMB_Y1 - CLIMB_Y0) / CLIMB_H


def climb_strip():
    return strip_zeros(width=0.7, x=CLIMB_X, y0=CLIMB_Y0, y1=CLIMB_Y1, h_max=CLIMB_H, zeros=[100.0])


def crit_curve(t_max):
    k = max(2, int(np.searchsorted(CRIT_T, t_max)))
    m = VMobject(stroke_color=ACCENT, stroke_width=2.2)
    m.set_points_as_corners([POUT(a, b) for a, b in CRIT_W[:k]])
    return m


def climb_dots(t_max):
    return VGroup(*[Dot([CLIMB_X, climb_y(g), 0], radius=0.07, color=theme.ZERO) for g in GAMMAS if g <= t_max])


def climb_labels():
    return VGroup(*[MathTex(f"{g:.2f}", font_size=26, color=theme.ZERO).next_to([CLIMB_X + 0.45, climb_y(g), 0], RIGHT, buff=0.1)
                    for g in GAMMAS[:3]])


def strip_top():
    """ch5_strip -> ch5_statement: the center line climbed to 40, and its picture."""
    return VGroup(climb_strip(), climb_dots(TOP_T), climb_labels(), out_axes(), crit_curve(TOP_T), origin_mark())


# --- ch5_colors -----------------------------------------------------------------------------
def gap(scene, a, b):
    return scene.cue(b) - scene.cue(a)


class Ch5Colors(Ch5Scene):
    scene_id = "ch5_colors"

    def construct(self):
        ma = map_axes()
        self.add(ma)
        self.record_anchor("map_axes", map_axes(), "start")
        ia, oa, arr = panels()
        # "So Riemann asked: what happens if we set the dial s to a point on the map?"
        head = headline("Feed In a Point. Get Back a Point.", size=34)
        self.fill("dial", ma[0], color=theme.MUTED, scale=1.0)
        self.at("dial", ma.animate.scale(K_IN, about_point=ORIGIN).shift([X_IN - K_IN, PY - K_IN * PY, 0]),
                run_time=1.2)
        self.play(FadeOut(ma), FadeIn(ia), FadeIn(oa, shift=LEFT * 0.3), Create(arr[0]), FadeIn(arr[1]),
                  FadeIn(head, shift=DOWN * 0.1), run_time=1.0)
        self.fill("feed", arr, scale=1.04)
        # "Every point we feed in gives back another point."
        feed = VGroup()
        anims = []
        for f in G["feed"]:
            d = Dot(PIN(*f["s"]), radius=0.08, color=ACCENT)
            o = Dot(POUT(*f["w"]), radius=0.08, color=theme.TEXT)
            feed.add(VGroup(d, o))
        self.at("feed", LaggedStart(*[FadeIn(p[0]) for p in feed], lag_ratio=0.3), run_time=0.8)
        self.play(LaggedStart(*[TransformFromCopy(p[0], p[1], path_arc=-PI / 5) for p in feed], lag_ratio=0.3),
                  run_time=min(1.4, self.cue("hard") - self.now - 0.1))
        self.fill("hard", *[p[1] for p in feed], scale=1.4)
        # "That's hard to show in one picture": a cloud of points, each flying to its output.
        a_in, a_out = lines("grid_a")
        cloud_in, cloud_out = VGroup(), VGroup()
        for ln in G["grid_a"]:
            for p in ln["pieces"]:
                for k in range(8, len(p["s"]), 40):
                    cloud_in.add(Dot(PIN(*p["s"][k]), radius=0.045, color=ACCENT))
                    cloud_out.add(Dot(POUT(*p["w"][k]), radius=0.045, color=theme.TEXT))
        self.at("hard", FadeOut(feed), LaggedStart(*[FadeIn(d) for d in cloud_in], lag_ratio=0.01),
                run_time=0.9)
        self.play(LaggedStart(*[TransformFromCopy(a, b) for a, b in zip(cloud_in, cloud_out)], lag_ratio=0.01),
                  run_time=min(1.5, self.cue("grid") - self.now - 0.1))
        self.fill("grid", cloud_out, scale=1.4)
        # "We draw a grid of lines on the input map ..."
        head2 = headline("Draw a Grid. Carry Every Line.", size=34)
        self.at("grid", FadeOut(VGroup(cloud_in, cloud_out)), *swap(head, head2),
                LaggedStart(*[Create(m) for m in a_in], lag_ratio=0.05), run_time=min(1.6, gap(self, "grid", "carry") - 0.1))
        self.fill("carry", a_in, scale=1.0)
        # "... and let the zeta function carry every line to where its outputs land."
        self.at("carry", carry(a_in, a_out), run_time=min(3.0, gap(self, "carry", "bends") - 0.1))
        self.fill("bends", a_out, scale=1.0)
        # "The straight grid bends into a new shape: the picture of the function."
        head3 = headline("The Bent Grid Is the Picture of the Function", size=32)
        self.at("bends", *swap(head2, head3), each(a_out, None, 1.03, 0.02), run_time=1.6)
        self.play(Indicate(a_out, color=theme.TEXT, scale_factor=1.0), run_time=max(0.3, self.remaining() - 0.75))
        self.play(FadeOut(head3), run_time=max(0.2, self.remaining() - 0.05))
        self.record_anchor("colors_end", colors_end(), "end")
        self.finish()


# --- ch5_wall --------------------------------------------------------------------------------
class Ch5Wall(Ch5Scene):
    scene_id = "ch5_wall"

    def construct(self):
        ce = colors_end()
        self.add(ce)
        self.record_anchor("colors_end", colors_end(), "start")
        pan, a_in, a_out = ce
        # "On the right-hand part of the map, the sum settles down ..."
        head = headline("Right of 1: Euler's Sum Settles Down", size=32)
        self.at("right", FadeIn(head, shift=DOWN * 0.1), each(a_out, None, 1.03, 0.02), run_time=1.4)
        self.fill("left", a_out, scale=1.0)
        # "But as we move left towards the vertical line through one ..."
        self.at("left", a_in.animate.set_stroke(opacity=0.25), a_out.animate.set_stroke(opacity=0.25), run_time=0.5)
        steps = G["wall"]
        cur_in = VGroup(*[path(p["s"], PIN, ACCENT, 3, 1) for p in clipped(steps[0]["pieces"])])
        cur_out = VGroup(*[path(p["w"], POUT, ACCENT, 3, 1) for p in clipped(steps[0]["pieces"])])
        self.play(Create(cur_in), TransformFromCopy(cur_in, cur_out), run_time=0.8)
        def step_to(st, rt):
            nin = VGroup(*[path(p["s"], PIN, ACCENT, 3, 1) for p in clipped(st["pieces"])])
            nout = VGroup(*[path(p["w"], POUT, ACCENT, 3, 1) for p in clipped(st["pieces"])])
            self.play(Transform(cur_in, nin), Transform(cur_out, nout), run_time=rt)

        first, second = steps[1:4], steps[4:]
        per = max(0.25, (self.cue("one") - self.now - 0.05) / len(first))
        for st in first:
            step_to(st, per)
        # "... the vertical line through one"
        wl, wlab = wall_line(), wall_label()
        self.at("one", Create(wl), FadeIn(wlab), run_time=0.5)
        per = max(0.25, (self.cue("stops") - self.now - 0.05) / len(second))
        for st in second:
            step_to(st, per)
        # "... the sum stops settling down, and the lines fly off."
        head2 = headline("At 1, the Lines Fly Off", size=32)
        self.at("stops", *swap(head, head2), Indicate(cur_out, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.0)
        self.fill("broken", cur_out, color=theme.HIGHLIGHT, scale=1.0)
        # "Past that line, Euler's sum simply doesn't work." Left of the wall: the sum cut
        # after 5, 20, 80, 320 terms never settles.
        sums = G["sums"]["lines"]
        ns = G["sums"]["ns"]
        s_in = path([[G["sums"]["re"], y] for y in np.linspace(SIM[0], SIM[1], 40)], PIN, theme.ZERO, 3, 1)
        s_out = VGroup(*[path(p["w"], POUT, theme.ZERO, 2.5, 1) for p in clipped(sums[0]["pieces"])])
        cnt = Text(f"terms: {ns[0]}", font_size=22, color=theme.ZERO).move_to([POUT(1)[0], PIN(0, SIM[0])[1] - 0.45 - 0.1, 0])
        head3 = headline("Left of 1: Euler's Sum Never Settles", size=32)
        self.at("broken", FadeOut(VGroup(cur_in, cur_out)), *swap(head2, head3), Create(s_in),
                TransformFromCopy(s_in, s_out), FadeIn(cnt), run_time=0.7)
        per = max(0.3, (self.cue("runs_out") - 0.05 - self.now) / (len(ns) - 1))
        for n, ln in zip(ns[1:], sums[1:]):
            new = VGroup(*[path(p["w"], POUT, theme.ZERO, 2.5, 1) for p in clipped(ln["pieces"])])
            ncnt = Text(f"terms: {n}", font_size=22, color=theme.ZERO).move_to(cnt)
            self.play(Transform(s_out, new), Transform(cnt, ncnt), run_time=per)
        # "It's like the map runs out."
        sh = shade()
        q = Text("?", font_size=64, color=theme.MUTED).move_to(PIN(-3, 0.9))
        self.at("runs_out", FadeOut(VGroup(s_in, s_out, cnt)), FadeIn(sh), FadeIn(q),
                a_in.animate.set_stroke(opacity=LINE_OP), a_out.animate.set_stroke(opacity=LINE_OP), run_time=max(0.4, min(0.9, self.remaining() - 0.4)))
        self.play(FadeOut(head3), FadeOut(q), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("wall_end", wall_end(), "end")
        self.finish()


# --- ch5_continue ------------------------------------------------------------------------------
class Ch5Continue(Ch5Scene):
    scene_id = "ch5_continue"

    def construct(self):
        we = wall_end()
        self.add(we)
        self.record_anchor("wall_end", wall_end(), "start")
        (pan, a_in, a_out), sh, wl, wlab = we
        self.fill("rigid", a_out, scale=1.0)
        # "Their picture is so rigid ..."
        head = headline("Rigid: A Small Piece Fixes the Rest", size=32)
        self.at("rigid", FadeIn(head, shift=DOWN * 0.1), run_time=0.7)
        self.fill("small", a_out, scale=1.0)
        patch = Square(side_length=0.6 * K_IN * 2, color=theme.HIGHLIGHT, stroke_width=2.5).move_to(PIN(2.2, 0.8))
        self.at("small", Create(patch), run_time=0.7)
        self.fill("one", patch, color=theme.HIGHLIGHT, scale=1.08)
        self.at("one", Indicate(patch, color=theme.HIGHLIGHT, scale_factor=1.2), run_time=0.9)
        self.fill("analytic", patch, color=theme.HIGHLIGHT, scale=1.08)
        # "Mathematicians call this analytic continuation." (owner: the real term)
        head_ac = headline("Analytic Continuation", size=34)
        self.at("analytic", *swap(head, head_ac), run_time=0.8)
        head = head_ac
        self.fill("circle", patch, head, color=theme.HIGHLIGHT, scale=1.04)
        # "It's a bit like seeing part of a perfect circle."
        c0 = PIN(-3.5, 0.2)
        arc = Arc(radius=0.75, start_angle=-PI / 6, angle=PI / 2, color=theme.TEXT, stroke_width=3).move_arc_center_to(c0)
        self.at("circle", FadeOut(patch), Create(arc), run_time=0.9)
        self.fill("rest", arc, scale=1.06)
        rest = DashedVMobject(Circle(radius=0.75, color=theme.TEXT, stroke_width=2).move_to(c0), num_dashes=30)
        self.at("rest", Create(rest), run_time=1.2)
        self.fill("unique", arc, rest, scale=1.04)
        # "Riemann found that unique continuation. The lines carry on smoothly past the wall."
        b_in, b_out = lines("grid_b")
        head2 = headline("Riemann's Continuation", size=34)
        self.at("unique", FadeOut(VGroup(arc, rest, sh)), *swap(head, head2),
                LaggedStart(*[Create(m) for m in b_in], lag_ratio=0.04), run_time=min(1.6, gap(self, "unique", "whole") - 0.1))
        self.bring_to_front(a_in)
        self.play(carry(b_in, b_out), run_time=max(0.5, min(3.0, self.cue("whole") - self.now - 0.1)))
        # "... defined on the whole map, except for one single point."
        self.at("whole", each(b_out, None, 1.03, 0.02), FadeOut(wl), FadeOut(wlab), run_time=1.0)
        self.fill("pole", b_out, scale=1.0)
        pm = pole_mark()
        pl = MathTex("s = 1", font_size=28, color=theme.TEXT).next_to(pm, UP, buff=0.12).shift(RIGHT * 0.3)
        pl.add_background_rectangle(color=theme.BACKGROUND, opacity=0.85, buff=0.05)
        self.at("pole", FadeIn(pm), FadeIn(pl), run_time=0.7)
        self.play(Indicate(pm, color=theme.TEXT, scale_factor=1.4), run_time=min(1.0, max(0.3, self.cue("notsum") - self.now - 0.1)))
        self.fill("notsum", pm, scale=1.3)
        # "The new part is not given by Euler's sum anymore."
        # In clear space under the input panel, not on the grid (owner).
        ns = Text("not Euler's sum", font_size=24, color=theme.TEXT).move_to(
            [PIN(-3)[0], PIN(0, SIM[0])[1] - 0.85, 0])
        self.at("notsum", FadeOut(pl), FadeIn(ns, shift=DOWN * 0.1), run_time=0.7)
        self.fill("careful", b_in, scale=1.0)
        # "The real proof needs careful mathematics, but the result is a theorem."
        self.at("careful", FadeOut(ns), Indicate(head2, color=theme.TEXT, scale_factor=1.04), run_time=0.9)
        self.fill("theorem", head2, scale=1.03)
        th = theorem_head()
        self.at("theorem", *swap(head2, th), run_time=0.9)
        self.play(Indicate(th, color=theme.CURVE_2, scale_factor=1.04), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("full_map", full_map(), "end")
        self.finish()


# --- ch5_zeros --------------------------------------------------------------------------------------
class Ch5Zeros(Ch5Scene):
    scene_id = "ch5_zeros"

    def construct(self):
        fm, th = full_map(), theorem_head()
        self.add(fm, th)
        self.record_anchor("full_map", full_map(), "start")
        pan, b_in, b_out, a_in, a_out, pm = fm
        grids = VGroup(b_in, b_out, a_in, a_out)
        # "...the points where the zeta function gives exactly zero."
        om = origin_mark()
        z = MathTex("0", font_size=28, color=theme.ZERO).next_to(om, UL, buff=0.02)
        self.fill("zero", grids, scale=1.0)
        self.at("zero", FadeOut(th), grids.animate.set_stroke(opacity=0.3), FadeIn(om), FadeIn(z), run_time=0.9)
        self.fill("meet", om, color=theme.ZERO, scale=1.2)
        # "Those are the inputs that land right on the center of the output map."
        td = trivial_dots()
        self.at("meet", LaggedStart(*[FadeIn(d) for d in td], lag_ratio=0.2), run_time=0.7)
        fly = td.copy()
        self.play(LaggedStart(*[d.animate(path_arc=-PI / 4).move_to(POUT(0)) for d in fly], lag_ratio=0.2),
                  run_time=min(1.4, max(0.4, self.cue("mirror") - self.now - 0.1)))
        self.remove(fly)
        self.fill("mirror", om, td, color=theme.ZERO, scale=1.2)
        # "Riemann also found a remarkable rule, a kind of mirror."
        mline = DashedLine(PIN(0.5, SIM[0]), PIN(0.5, SIM[1]), dash_length=0.08, color=ACCENT, stroke_width=2.5)
        half = MathTex(r"\tfrac12", font_size=28, color=ACCENT).next_to(PIN(0.5, SIM[1]), DR, buff=0.06)   # inside, right of the line: "input s" is above, "sin = 0" below
        head = headline("A Mirror Rule", size=34)
        self.at("mirror", grids.animate.set_stroke(opacity=0.15), FadeOut(td), Create(mline), FadeIn(half),
                FadeIn(head, shift=DOWN * 0.1), run_time=1.0)
        self.fill("reflect", mline, half, head, color=theme.TEXT, scale=1.0)   # thin line alone looked frozen
        # "It ties zeta at s to zeta at one minus s, the point reflected through one half."
        s0, s1 = PIN(-2.5, 1.0), PIN(3.5, -1.0)
        ds, dm = Dot(s0, radius=0.08, color=ACCENT), Dot(s1, radius=0.08, color=ACCENT)
        ls = MathTex("s", font_size=30, color=ACCENT).next_to(ds, UL, buff=0.05)
        lm = MathTex("1-s", font_size=30, color=ACCENT).next_to(dm, DR, buff=0.05)
        self.at("reflect", FadeIn(ds), FadeIn(ls), run_time=0.5)
        self.play(TransformFromCopy(ds, dm, path_arc=PI / 2), FadeIn(lm), run_time=min(1.2, max(0.4, self.cue("formula") - self.now - 0.1)))
        self.fill("formula", ds, dm, color=ACCENT, scale=1.3)
        # "Here it is."
        f = mirror_formula()
        self.at("formula", FadeOut(head, shift=UP * 0.2), FadeIn(f, shift=DOWN * 0.1), run_time=1.0)
        self.play(Indicate(f[0], color=ACCENT, scale_factor=1.1), Indicate(f[5], color=ACCENT, scale_factor=1.1),
                  run_time=min(1.2, max(0.3, self.cue("sine") - self.now - 0.1)))
        self.fill("sine", f, scale=1.02)
        # "Look at this sine."
        box = SurroundingRectangle(f[3], buff=0.08, color=theme.HIGHLIGHT, stroke_width=2.5)
        xs = np.linspace(SRE[0], SRE[1], 400)
        wave = VMobject(stroke_color=theme.HIGHLIGHT, stroke_width=2.5)
        wave.set_points_smoothly([PIN(x, 0.9 * np.sin(PI * x / 2)) for x in xs])
        self.at("sine", Create(box), FadeOut(VGroup(ds, dm, ls, lm)), f[2].animate.set_opacity(0.35),
                f[4].animate.set_opacity(0.35), run_time=0.7)
        self.play(Create(wave), run_time=min(2.0, max(0.4, self.cue("two") - self.now - 0.1)))
        self.fill("two", box, wave, color=theme.HIGHLIGHT, scale=1.06)
        td = trivial_dots()
        # "... zero at negative two, negative four, negative six"
        for i, c in enumerate(("two", "four", "six")):
            self.at(c, GrowFromCenter(td[i]), Flash(td[i].get_center(), color=theme.ZERO, line_length=0.15,
                                                    flash_radius=0.2),
                    run_time=min(0.6, max(0.25, gap(self, c, ("four", "six", "vanish")[i]) - 0.05)))
        self.fill("vanish", *td, color=theme.ZERO, scale=1.4)
        # "So at those points, the whole right side is zero, and so is zeta."
        imp = MathTex(r"\sin = 0", r"\;\Rightarrow\;", r"\zeta(s) = 0", font_size=32)
        imp[0].set_color(theme.HIGHLIGHT)
        imp[2].set_color(ACCENT)
        imp.move_to([PIN(-1.5)[0], PIN(0, SIM[0])[1] - 0.55, 0])
        self.at("vanish", FadeIn(imp, shift=UP * 0.1), Indicate(f[0], color=theme.ZERO, scale_factor=1.15),
                run_time=1.2)
        self.fill("cancel", imp, scale=1.03)
        # "On the positive side, another piece blows up exactly where the sine is zero."
        box2 = SurroundingRectangle(f[4], buff=0.08, color=theme.TEXT, stroke_width=2.5)
        pos = VGroup(*[Circle(radius=0.1, color=theme.TEXT, stroke_width=2).move_to(PIN(v)) for v in (2, 4)])
        canc = Text("cancel out", font_size=22, color=theme.TEXT).move_to(PIN(3, 1.85))
        canc.add_background_rectangle(color=theme.BACKGROUND, opacity=0.85, buff=0.05)
        self.at("cancel", f[4].animate.set_opacity(1.0), Create(box2), FadeIn(pos), FadeIn(canc), FadeOut(imp), run_time=0.9)
        self.fill("trivial", pos, box2, scale=1.1)
        # "The zeros on the left are called the trivial zeros, and they're well understood."
        tl = trivial_label()
        self.at("trivial", FadeOut(VGroup(box, box2, pos, canc, wave, mline, half)), f[2].animate.set_opacity(1.0),
                FadeIn(tl, shift=UP * 0.1), each(td, theme.ZERO, 1.6, 0.1), run_time=1.0)
        self.play(each(td, theme.ZERO, 1.4, 0.15), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("zeros_end", zeros_end(), "end")
        self.finish()


# --- ch5_strip -------------------------------------------------------------------------------------
class Ch5Strip(Ch5Scene):
    scene_id = "ch5_strip"

    def construct(self):
        ze = zeros_end()
        self.add(ze)
        self.record_anchor("zeros_end", zeros_end(), "start")
        fm, f, td, tl, om = ze
        pan, b_in, b_out, a_in, a_out, pm = fm
        ia, oa, arr = pan
        # "But the interesting zeros all live in a narrow band, between zero and one."
        band = Rectangle(width=K_IN, height=PIN(0, SIM[1])[1] - PIN(0, SIM[0])[1], stroke_width=0,
                         fill_color=ACCENT, fill_opacity=0.18).move_to(PIN(0.5, 0))
        head = headline("The Critical Strip: Between 0 and 1", size=32)
        self.at("band", FadeOut(VGroup(f, tl, td)), FadeIn(band), FadeIn(head, shift=DOWN * 0.1),
                VGroup(b_in, b_out, a_in, a_out).animate.set_stroke(opacity=0.1), run_time=1.0)
        self.fill("line", band, color=ACCENT, scale=1.0)
        # "Every single one we've ever found sits exactly on the center line"
        cl = Line(PIN(0.5, SIM[0]), PIN(0.5, SIM[1]), color=ACCENT, stroke_width=3)
        self.at("line", Create(cl), run_time=0.8)
        self.fill("half", cl, color=ACCENT, scale=1.0)
        half = MathTex(r"\tfrac12", font_size=30, color=ACCENT).next_to(cl, DOWN, buff=0.08)   # below: the top is taken by "input s"
        self.at("half", FadeIn(half, shift=DOWN * 0.1), Indicate(cl, color=ACCENT, scale_factor=1.0), run_time=0.6)
        # Climb the line: on the left the height, on the right where zeta sends it.
        cs = climb_strip()
        head2 = headline("Climbing the Center Line", size=32)
        t0 = self.now
        # The strip itself travels and stretches into the climbing strip (owner:
        # one continuous move, no crossfade): band -> band, centre line -> line,
        # the strip's edges -> the dashed edges; only the ruler fades in.
        y0, y1 = PIN(0, SIM[0])[1], PIN(0, SIM[1])[1]
        src_edges = VGroup(*[DashedLine([PIN(e)[0], y0, 0], [PIN(e)[0], y1, 0], color=ACCENT, stroke_width=1.5,
                                        dash_length=0.1) for e in (0, 1)]).set_stroke(opacity=0)
        self.add(src_edges)
        self.play(FadeOut(VGroup(ia, arr, b_in, a_in, half, pm, b_out, a_out)), *swap(head, head2),
                  ReplacementTransform(band, cs[0]), ReplacementTransform(cl, cs[2]),
                  ReplacementTransform(src_edges, cs[1]), FadeIn(cs[4]),
                  run_time=max(0.6, min(1.4, self.cue("first") - self.now - 0.05)))
        self.add(cs)
        T = ValueTracker(0.0)
        walker = always_redraw(lambda: Dot([CLIMB_X, climb_y(T.get_value()), 0], radius=0.09, color=theme.TEXT))
        curve = always_redraw(lambda: crit_curve(T.get_value()))
        pen = always_redraw(lambda: Dot(POUT(*CRIT_W[min(len(CRIT_W) - 1, int(np.searchsorted(CRIT_T, T.get_value())))]),
                                        radius=0.07, color=theme.TEXT))
        self.add(curve, walker, pen)
        self.bring_to_front(om)
        labs = climb_labels()
        dots = climb_dots(TOP_T)

        def flash(i):
            return [FadeIn(dots[i]), FadeIn(labs[i], shift=LEFT * 0.1),
                    Indicate(om, color=theme.ZERO, scale_factor=1.6)]

        # "The first one is about fourteen point one three units up."
        g = gap(self, "first", "second")
        self.at("first", T.animate(rate_func=smooth).set_value(GAMMAS[0]), run_time=min(1.8, g - 1.0))
        self.play(*flash(0), run_time=0.7)
        # "Then twenty one point zero two. Then twenty five point zero one."
        for i, c in ((1, "second"), (2, "third")):
            self.play(T.animate(rate_func=smooth).set_value(GAMMAS[i]), run_time=max(0.3, self.cue(c) - self.now - 0.05))
            self.at(c, *flash(i), run_time=0.7)
        self.motion_window("climb", t0, self.now)
        # "They keep going, forever, climbing the line."
        self.at("forever", T.animate(rate_func=smooth).set_value(TOP_T), FadeOut(head2),
                LaggedStart(*[FadeIn(d) for d in dots[3:]], lag_ratio=0.3),
                run_time=max(0.5, self.timeline["duration"] - self.cue("forever") - 0.5))
        for m in (curve, walker, pen):
            m.clear_updaters()
        self.play(FadeOut(walker), FadeOut(pen), run_time=max(0.2, self.remaining() - 0.05))
        self.record_anchor("strip_top", strip_top(), "end")
        self.finish()


# --- ch5_plane --------------------------------------------------------------------------
class Ch5Plane(Ch5Scene):
    scene_id = "ch5_plane"

    def construct(self):
        ra, ia, gr = real_axis(), imag_axis(), grid()
        line, ticks, labels = ra
        # "Here is the one new ingredient we need."
        self.wait_until(0.2)
        self.play(Create(line), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(VGroup(t, l), shift=UP * 0.05) for t, l in zip(ticks, labels)],
                              lag_ratio=0.12), run_time=1.3)
        dot = Dot(P(0), radius=0.11, color=theme.TEXT)
        self.play(FadeIn(dot), run_time=0.5)
        self.fill("line", dot, scale=1.3)
        # "Normally, numbers live on a line."
        self.at("line", dot.animate.move_to(P(3)), run_time=1.6)
        self.play(dot.animate.move_to(P(-4)), run_time=2.2)
        self.play(dot.animate.move_to(P(0)), run_time=self.cue("plane") - self.now - 0.1)
        # "...numbers that live on a flat plane, like points on a map."
        head = headline("Numbers on a Map", size=36)
        self.at("plane", GrowFromCenter(ia), FadeIn(head, shift=DOWN * 0.1),
                LaggedStart(*[Create(m) for m in gr], lag_ratio=0.04), run_time=1.6)
        self.bring_to_front(ra, dot)
        self.fill("rightleft", gr, color=theme.MUTED, scale=1.0)
        # "You can go right and left, as usual,"
        self.at("rightleft", dot.animate.move_to(P(2.5)), run_time=1.3)
        self.play(dot.animate.move_to(P(-1.5)), run_time=self.cue("updown") - self.now - 0.1)
        # "but you can also go up and down."
        self.at("updown", dot.animate.move_to(P(-1.5, 1.6)), run_time=0.9)
        self.play(dot.animate.move_to(P(1.5, 1.2)), run_time=self.cue("complex") - self.now - 0.1)
        # "These are called complex numbers."
        head2 = headline("Complex Numbers", size=36, color=ACCENT)
        self.at("complex", *swap(head, head2), Indicate(dot, color=ACCENT, scale_factor=1.6), run_time=1.0)
        self.play(dot.animate.move_to(P(-2.5, -1.3)), run_time=1.6)
        self.play(FadeOut(dot, scale=0.4), run_time=self.cue("add") - self.now - 0.1)
        # "...you can add and multiply points on this map"
        o = P(0)
        a, b = P(1, 1.2), P(2.2, -0.8)
        va = Arrow(o, a, buff=0, color=theme.CURVE, stroke_width=5, max_tip_length_to_length_ratio=0.18)
        vb = Arrow(o, b, buff=0, color=theme.CURVE_2, stroke_width=5, max_tip_length_to_length_ratio=0.18)
        la = MathTex("a", font_size=34, color=theme.CURVE).next_to(a, UL, buff=0.08)
        lb = MathTex("b", font_size=34, color=theme.CURVE_2).next_to(b, DOWN, buff=0.1)
        self.at("add", GrowArrow(va), GrowArrow(vb), FadeIn(la), FadeIn(lb), run_time=0.8)
        vb2 = vb.copy()
        self.play(vb2.animate.shift(a - o), run_time=0.9)
        s = a + b - o
        sd = Dot(s, radius=0.11, color=theme.TEXT)
        ls = MathTex("a+b", font_size=34, color=theme.TEXT).next_to(s, RIGHT, buff=0.12)
        self.play(FadeIn(sd), FadeIn(ls), run_time=0.6)
        self.fill("consistent", sd, ls, scale=1.2)
        # "...and everything works out consistently."
        self.at("consistent", FadeOut(VGroup(va, vb, vb2, la, lb, sd, ls, head2)),
                Indicate(gr, color=theme.MUTED, scale_factor=1.0), run_time=1.0)
        self.record_anchor("map_axes", map_axes(), "end")
        self.finish()


class Ch5Statement(Ch5Scene):
    scene_id = "ch5_statement"

    def construct(self):
        st = strip_top()
        self.add(st)
        self.record_anchor("strip_top", strip_top(), "start")
        # Step back: the whole climb at once, heights squeezed.
        sz = strip_zeros()
        self.wait_until(0.2)
        t0 = self.now
        self.play(FadeOut(st), run_time=0.9)
        self.play(FadeIn(sz), run_time=0.9)
        self.motion_window("step_back", t0, self.now)
        band, edges, line, zd, ruler = sz
        self.fill("all", zd, color=theme.ZERO, scale=1.3)
        # "It says that all of the interesting zeros ... lie exactly on this line."
        head = headline("All the Interesting Zeros Lie on This Line", size=34)
        badge = Text("CONJECTURE", font_size=24, color=theme.HIGHLIGHT).move_to([3.4, 1.6, 0])
        self.at("all", FadeIn(head, shift=DOWN * 0.1), FadeIn(badge), run_time=0.8)
        self.play(each(zd, theme.ZERO, 1.6, 0.05), run_time=1.0)
        self.fill("exactly", badge, color=theme.HIGHLIGHT, scale=1.05)
        self.at("exactly", line.animate.set_stroke(width=7), run_time=0.6)
        self.play(line.animate.set_stroke(width=3), run_time=self.cue("strays") - self.now - 0.05)
        # "Not one of them strays off it." A zero off the line: never seen.
        gy = zd[6].get_y() + 0.12
        ghost = Circle(radius=0.08, color=theme.ZERO, stroke_width=2.5).move_to([0.42, gy, 0])
        cross = VGroup(Line(UL * 0.16, DR * 0.16), Line(DL * 0.16, UR * 0.16)).set_stroke(theme.ZERO, 3)
        cross.move_to(ghost)
        gl = Text("off the line: never seen,\nnot ruled out yet", font_size=22, color=theme.MUTED,
                  line_spacing=0.8).next_to(ghost, RIGHT, buff=0.3)
        self.at("strays", FadeIn(ghost), FadeIn(gl), run_time=0.6)
        self.play(Create(cross), run_time=0.6)
        self.fill("whole", ghost, cross, color=theme.ZERO, scale=1.2)
        # "That's it. That's the whole statement."
        self.at("whole", FadeOut(VGroup(ghost, cross, gl)), Indicate(head, color=theme.TEXT, scale_factor=1.04),
                run_time=1.2)
        self.fill("primes", head, badge, scale=1.03)
        # "But I promised you it was about primes, and about square roots."
        stairs = faint_stairs()
        self.at("primes", FadeOut(head), FadeOut(badge), sz.animate.move_to([-3.6, sz.get_y(), 0]),
                FadeIn(stairs, shift=LEFT * 0.3), run_time=1.2)
        root = MathTex(r"\sqrt{x}", font_size=44, color=theme.CRITICAL_LINE).move_to([1.3, 1.6, 0])
        self.at("roots", FadeIn(root), run_time=0.7)
        self.fill("staircase", root, color=theme.CRITICAL_LINE, scale=1.1)
        # "So what do these points on a map have to do with the staircase of primes?"
        self.at("staircase", Indicate(stairs[1], color=theme.PRIME, scale_factor=1.0), run_time=1.2)
        arc = CurvedArrow(np.array([-2.7, 1.6, 0]), np.array([0.6, 1.0, 0]), angle=-PI / 3, color=theme.TEXT,
                          stroke_width=3)
        q = Text("?", font_size=56, color=theme.HIGHLIGHT).next_to(arc, UP, buff=0.05)
        self.wait_until(self.cue("beautiful") - 0.5)
        self.play(Create(arc), FadeOut(root), run_time=0.8)
        self.play(FadeIn(q), run_time=0.5)
        self.play(Indicate(q, color=theme.HIGHLIGHT, scale_factor=1.2), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("statement_end", statement_end(), "end")
        self.finish()
