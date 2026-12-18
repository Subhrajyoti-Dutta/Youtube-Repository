"""Chapter 5: Riemann's map.

The map is drawn at one unit per unit: the input s = a + b i sits at
P(a, b) = (a + 1, b - 0.15). It spans Re -7..5 and Im -2.45..2.45, so it fills
the frame between the headline slot and the subtitle band. Every colored
picture is computed by math/07_map.py (real values of the zeta function, or of
Euler's sum cut off after N terms); the scenes only place them.

Scenes and the states they hand on:
  ch5_plane     -> map_axes()      the empty map: grid, two axes, numbers
  ch5_colors    -> colors_end()    right part colored (Re > 1.2), the legend
  ch5_wall      -> wall_end()      Euler's sum up to the wall at 1
  ch5_continue  -> full_map()      the whole map (plus the THEOREM headline)
  ch5_zeros     -> zeros_end()     the map with the trivial zeros
  ch5_strip     -> strip_top()     high up the strip, zeros on the line
  ch5_statement                    the strip (left) and the staircase (right)
"""
from pathlib import Path

import numpy as np
from manim import (DL, DOWN, DR, LEFT, PI, RIGHT, UL, UP, UR, Arrow, BackgroundRectangle, Circle, Create,
                   CurvedArrow, DashedLine, DashedVMobject, Dot, FadeIn, FadeOut, GrowArrow,
                   GrowFromCenter, Group, ImageMobject, Indicate, LaggedStart, Line, MathTex,
                   MoveAlongPath, Rectangle, ReplacementTransform, RoundedRectangle, Square, Text, ValueTracker, VGroup,
                   VMobject, always_redraw, linear, smooth, there_and_back)
from manim.utils.color import rgb_to_color

from anchors import data, headline, window_view
from mathvid import theme
from mathvid.synced import SyncedScene

DATA = Path(__file__).resolve().parent.parent / "data"
M = data("map")
GAMMAS = data("zeros")["zeros_imag"]
MAP_Y0 = -0.15
RE0, RE1 = M["full"]["re"]
IM0, IM1 = M["full"]["im"]
ACCENT = theme.CRITICAL_LINE           # the dial s (as in chapter 4)
LEGEND_C = np.array([5.55, 1.45, 0])   # the output plane, top right
LEGEND_W = 1.5
EULER_SUM = r"1 + \frac{1}{2^s} + \frac{1}{3^s} + \frac{1}{4^s} + \cdots"


def P(re, im=0.0):
    return np.array([re + 1.0, im + MAP_Y0, 0.0])


def swap(old, new):
    """One label leaves, then the next arrives (never both half visible)."""
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


def backed(m, opacity=0.8):
    """A label that stays readable on top of the colored map."""
    return VGroup(BackgroundRectangle(m, color=theme.BACKGROUND, fill_opacity=opacity, buff=0.1), m)


def image(name, re, im):
    img = ImageMobject(str(DATA / name))
    img.stretch_to_fit_width(re[1] - re[0])
    img.stretch_to_fit_height(im[1] - im[0])
    img.move_to((P(re[0], im[0]) + P(re[1], im[1])) / 2)
    return img


def map_image():
    return image("map_full.png", M["full"]["re"], M["full"]["im"])


def sum_image(n):
    return image(f"map_sum_{n}.png", M["sums"]["re"], M["sums"]["im"])


def cover(edge, left=RE0):
    """Dark paint over the map from `left` to the vertical line Re = edge."""
    x0, x1 = P(left)[0] - 0.05, P(edge)[0]
    r = Rectangle(width=max(x1 - x0, 1e-3), height=IM1 - IM0 + 0.06, stroke_width=0,
                  fill_color=theme.BACKGROUND, fill_opacity=1)
    return r.move_to([(x0 + x1) / 2, P(0, 0)[1], 0])


# --- the map's axes -----------------------------------------------------------------
def real_axis():
    line = Line(P(RE0), P(RE1), color=theme.MUTED, stroke_width=theme.THIN_STROKE)
    vals = list(range(int(RE0) + 1, int(RE1)))
    ticks = VGroup(*[Line(P(v, -0.07), P(v, 0.07), color=theme.MUTED, stroke_width=theme.THIN_STROKE)
                     for v in vals])
    labels = VGroup()
    for v in vals:
        t = Text(str(v).replace("-", "−"), font_size=18, color=theme.TEXT)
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


# --- the legend: the output plane, colored the same way ------------------------------
def legend(colored=True):
    w = LEGEND_W
    frame = RoundedRectangle(corner_radius=0.08, width=w, height=w, color=theme.MUTED,
                             stroke_width=1.5, fill_color=theme.BACKGROUND, fill_opacity=1)
    cross = VGroup(Line(LEFT * w / 2, RIGHT * w / 2), Line(DOWN * w / 2, UP * w / 2))
    cross.set_stroke(theme.MUTED, 1)
    title = Text("output", font_size=18, color=theme.MUTED).next_to(frame, DOWN, buff=0.08)
    title.set_stroke(theme.BACKGROUND, 4, background=True)
    g = Group(frame)
    if colored:
        wheel = ImageMobject(str(DATA / "map_wheel.png"))
        wheel.stretch_to_fit_width(w - 0.06).stretch_to_fit_height(w - 0.06)
        g.add(wheel)
    g.add(cross, title)
    g.move_to(LEGEND_C).shift(DOWN * title.height / 2)
    return g


def legend_point(w):
    """Where the output value w sits inside the legend (which spans -3..3)."""
    c = LEGEND_C
    k = (LEGEND_W - 0.06) / 6.0
    return np.array([c[0] + k * np.clip(w[0], -3, 3), c[1] + k * np.clip(w[1], -3, 3), 0])


def colors_end():
    """ch5_colors -> ch5_wall: the right part colored, the legend."""
    return Group(map_image(), cover(1.2), map_axes(), legend())


def wall_line():
    return Line(P(1, IM0), P(1, IM1), color=theme.HIGHLIGHT, stroke_width=5)


def wall_label():
    t = Text("Euler's sum breaks down here", font_size=24, color=theme.HIGHLIGHT)
    t.next_to(P(1, -1.75), LEFT, buff=0.25)
    return t


def wall_end():
    """ch5_wall -> ch5_continue: Euler's sum, cut at the wall through 1."""
    return Group(sum_image(160), cover(1.0), map_axes(), legend(), wall_line(), wall_label())


def full_map():
    """ch5_continue -> ch5_zeros: the whole map."""
    return Group(map_image(), map_axes(), legend())


def theorem_head():
    a = Text("the full map:", font_size=34, color=theme.TEXT)
    b = Text("THEOREM", font_size=30, color=theme.CURVE_2)
    return VGroup(a, b).arrange(RIGHT, buff=0.3).move_to(UP * theme.TITLE_Y)


def trivial_dots():
    return VGroup(*[Dot(P(t), radius=0.1, color=theme.ZERO) for t in M["trivial_zeros"]])


def trivial_label():
    t = Text("trivial zeros: well understood", font_size=24, color=theme.ZERO)
    return backed(t.move_to(P(-4, -1.05)))


def zeros_end():
    """ch5_zeros -> ch5_strip."""
    return Group(full_map(), trivial_dots(), trivial_label())


# --- the strip ------------------------------------------------------------------------
TOP_V = 58.0       # the height ch5_strip climbs to


def veils(opacity=0.8):
    l = Rectangle(width=P(0)[0] + 7.2, height=8.2, stroke_width=0, fill_color=theme.BACKGROUND,
                  fill_opacity=opacity)
    l.move_to([(-7.2 + P(0)[0]) / 2, 0, 0])
    r = Rectangle(width=7.2 - P(1)[0], height=8.2, stroke_width=0, fill_color=theme.BACKGROUND,
                  fill_opacity=opacity)
    r.move_to([(7.2 + P(1)[0]) / 2, 0, 0])
    return VGroup(l, r)


def edge_covers():
    """Keep the tall picture inside the map's rectangle while it moves."""
    top = Rectangle(width=14.6, height=2.0, stroke_width=0, fill_color=theme.BACKGROUND, fill_opacity=1)
    top.move_to([0, P(0, IM1)[1] + 1.0, 0])
    bot = Rectangle(width=14.6, height=2.0, stroke_width=0, fill_color=theme.BACKGROUND, fill_opacity=1)
    bot.move_to([0, P(0, IM0)[1] - 1.0, 0])
    return VGroup(top, bot)


def band_edges():
    return VGroup(*[DashedLine(P(x, IM0), P(x, IM1), color=ACCENT, stroke_width=2, dash_length=0.12)
                    for x in (0, 1)])


def strip_picture(v):
    """The tall picture (Re -2..3, Im up to 66), shifted so height v is centered."""
    img = image("map_strip.png", M["strip"]["re"], M["strip"]["im"])
    return img.shift(DOWN * v)


def strip_marks(v):
    """What rides along with the tall picture: the center line, the zeros,
    the height ruler and the first three heights."""
    line = Line(P(0.5, IM0), P(0.5, M["strip"]["im"][1]), color=ACCENT, stroke_width=3)
    dots = VGroup(*[Dot(P(0.5, g), radius=0.09, color=theme.ZERO) for g in M["zeros_on_strip"]])
    ruler = VGroup()
    for h in range(10, 70, 10):
        ruler.add(VGroup(Line(P(-0.18, h), P(-0.02, h), color=theme.MUTED, stroke_width=2),
                         Text(str(h), font_size=20, color=theme.MUTED).next_to(P(-0.18, h), LEFT, buff=0.1)))
    labels = VGroup(*[Text(f"{g:.2f}", font_size=24, color=theme.ZERO).next_to(P(1.05, g), RIGHT, buff=0.1)
                      for g in GAMMAS[:3]])
    return VGroup(line, dots, ruler, labels).shift(DOWN * v)


def strip_top():
    """ch5_strip -> ch5_statement: high up the strip."""
    return Group(strip_picture(TOP_V), veils(0.93), band_edges(), strip_marks(TOP_V), edge_covers())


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
            r.add(Text(str(h), font_size=18, color=theme.MUTED).move_to([x - width / 2 - 0.35, y0 + h * sy, 0]))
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
        self.play(FadeIn(dot, scale=0.4), run_time=0.5)
        self.fill("line", dot, scale=1.3)
        # "Normally, numbers live on a line."
        self.at("line", dot.animate.move_to(P(3)), run_time=1.6)
        self.play(dot.animate.move_to(P(-4)), run_time=2.2)
        self.play(dot.animate.move_to(P(0)), run_time=self.cue("plane") - self.now - 0.1)
        # "...numbers that live on a flat plane, like points on a map."
        head = headline("numbers on a map", size=36)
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
        head2 = headline("complex numbers", size=36, color=ACCENT)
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
        self.play(FadeIn(sd, scale=0.4), FadeIn(ls), run_time=0.6)
        self.fill("consistent", sd, ls, scale=1.2)
        # "...and everything works out consistently."
        self.at("consistent", FadeOut(VGroup(va, vb, vb2, la, lb, sd, ls, head2)),
                Indicate(gr, color=theme.MUTED, scale_factor=1.0), run_time=1.0)
        self.record_anchor("map_axes", map_axes(), "end")
        self.finish()


# --- ch5_colors --------------------------------------------------------------------------
class Ch5Colors(Ch5Scene):
    scene_id = "ch5_colors"

    def construct(self):
        axes = map_axes()
        self.add(axes)
        self.record_anchor("map_axes", map_axes(), "start")
        feed = M["feed"]
        s0 = np.array(feed[0]["s"])
        # The dial s from chapter 4, sitting on the line.
        knob = VGroup(Dot(P(2), radius=0.12, color=ACCENT),
                      MathTex("s", font_size=34, color=ACCENT).next_to(P(2), UP, buff=0.15))
        self.wait_until(0.3)
        self.play(FadeIn(knob, scale=0.6), Indicate(axes[2][0], color=theme.TEXT, scale_factor=1.0),
                  run_time=1.2)
        self.fill("dial", knob, color=ACCENT, scale=1.15)
        # "...set the dial s to a point on the map, instead of a point on the line?"
        self.at("dial", knob.animate.move_to(P(*s0) + UP * 0.2), run_time=1.5)
        self.play(knob.animate(rate_func=there_and_back).shift(RIGHT * 0.6 + DOWN * 0.4), run_time=2.0)
        self.fill("feed", knob, color=ACCENT, scale=1.15)
        # "Every point we feed in gives back another point."
        leg = legend(colored=False)
        ins = VGroup(*[Dot(P(*f["s"]), radius=0.1, color=ACCENT) for f in feed])
        outs = VGroup(*[Dot(legend_point(f["w"]), radius=0.06, color=theme.TEXT) for f in feed])
        arrows = VGroup(*[CurvedArrow(P(*f["s"]) + UR * 0.1, legend_point(f["w"]) + LEFT * 0.08,
                                      angle=-PI / 4, color=theme.MUTED, stroke_width=2, tip_length=0.15)
                          for f in feed])
        self.at("feed", FadeIn(leg), FadeOut(knob[1]), ReplacementTransform(knob[0], ins[0]), run_time=0.7)
        self.play(Create(arrows[0]), run_time=0.8)
        self.play(FadeIn(outs[0], scale=0.5), run_time=0.4)
        self.fill("hard", outs[0], ins[0], scale=1.3)
        # "That's hard to draw, so here's a trick."
        self.at("hard", LaggedStart(*[FadeIn(d, scale=0.5) for d in ins[1:]], lag_ratio=0.4), run_time=0.6)
        self.play(LaggedStart(*[Create(a) for a in arrows[1:]], lag_ratio=0.4),
                  LaggedStart(*[FadeIn(d, scale=0.5) for d in outs[1:]], lag_ratio=0.4), run_time=1.2)
        self.play(Indicate(arrows, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=0.4)
        self.fill("color", arrows, color=theme.HIGHLIGHT, scale=1.0)
        # "We'll color each input point by where its output lands."
        legc = legend(colored=True)
        self.at("color", FadeOut(arrows), FadeIn(legc[1]), run_time=0.8)
        self.bring_to_front(leg[1], outs)
        tiles = VGroup(*[Square(0.34, stroke_width=1.5, stroke_color=theme.TEXT,
                                fill_color=rgb_to_color(np.array(f["rgb"]) / 255), fill_opacity=1)
                         .move_to(P(*f["s"])) for f in feed])
        for i in range(3):
            self.play(Indicate(outs[i], color=theme.TEXT, scale_factor=2.0),
                      FadeIn(tiles[i], scale=0.5), FadeOut(ins[i]), run_time=0.75)
        self.fill("direction", tiles, scale=1.1)
        # "Each direction gets its own color,"
        c = LEGEND_C
        k = (LEGEND_W - 0.06) / 6.0
        ang = ValueTracker(0.0)
        rad = ValueTracker(2.2)   # never 0: a zero-length hand has no direction
        hand = always_redraw(lambda: Line(c, c + k * rad.get_value() * np.array(
            [np.cos(ang.get_value()), np.sin(ang.get_value()), 0]), color=theme.TEXT, stroke_width=3))
        tip = always_redraw(lambda: Dot(c + k * rad.get_value() * np.array(
            [np.cos(ang.get_value()), np.sin(ang.get_value()), 0]), radius=0.05, color=theme.TEXT))
        lab1 = Text("direction → color", font_size=20, color=theme.TEXT)
        lab2 = Text("distance → brightness", font_size=20, color=theme.TEXT)
        for lab in (lab1, lab2):
            lab.next_to(legc[0], LEFT, buff=0.2).set_stroke(theme.BACKGROUND, 4, background=True)
        self.at("direction", FadeOut(outs), FadeIn(hand), FadeIn(tip), FadeIn(lab1), run_time=0.4)
        self.play(ang.animate(rate_func=linear).set_value(2 * PI), run_time=self.cue("brightness") - self.now - 0.1)
        # "...and the brightness shows how far away from the center it lands."
        rad.set_value(0.05)
        self.at("brightness", *swap(lab1, lab2), ang.animate.set_value(2 * PI + PI / 5), run_time=0.5)
        self.play(rad.animate(rate_func=there_and_back).set_value(2.9), run_time=1.3)
        hand.clear_updaters()
        tip.clear_updaters()
        # The coloring sweeps across the right part of the map.
        img = map_image()
        e = ValueTracker(RE1)
        cv = always_redraw(lambda: cover(e.get_value()))
        self.add(img, cv)
        self.bring_to_back(cv)
        self.bring_to_back(img)
        t0 = self.now
        self.play(e.animate(rate_func=smooth).set_value(1.2), FadeOut(tiles, rate_func=lambda t: smooth(min(1, 2 * t))),
                  FadeOut(VGroup(hand, tip, lab2)), run_time=self.timeline["duration"] - self.now - 0.25)
        self.motion_window("color_sweep", t0, self.now)
        cv.clear_updaters()
        self.record_anchor("colors_end", colors_end(), "end")
        self.finish()


# --- ch5_wall ------------------------------------------------------------------------------
class Ch5Wall(Ch5Scene):
    scene_id = "ch5_wall"

    def construct(self):
        img = map_image()
        sums = [sum_image(n) for n in M["sum_ns"]]
        for s in sums:
            s.set_opacity(0)
        e = ValueTracker(1.2)
        cv = always_redraw(lambda: cover(e.get_value()))
        axes, leg = map_axes(), legend()
        self.add(img, *sums, cv, axes, leg)
        self.record_anchor("colors_end", colors_end(), "start")
        # A slider k over the three cut-offs: 0 -> 12 terms, 1 -> 40, 2 -> 160.
        k = ValueTracker(0.0)
        shown = ValueTracker(0.0)    # 0: zeta itself, 1: the cut-off sums

        def mix(_):
            # The lower picture of a pair stays solid and the upper one fades
            # over it, so a cross-fade never darkens the map.
            sh, kv = shown.get_value(), k.get_value()
            base = int(np.clip(np.floor(kv), 0, len(sums) - 1))
            frac = kv - base
            for i, s in enumerate(sums):
                o = 1.0 if i == base else (frac if i == base + 1 else 0.0)
                s.set_opacity(sh * o if i == base else (sh * o if sh >= 1 else 0.0))

        anchor = VMobject()
        anchor.add_updater(mix)
        self.add(anchor)
        ns = M["sum_ns"]
        count = always_redraw(lambda: Text(f"the first {ns[int(round(k.get_value()))]} terms", font_size=26,
                                           color=theme.TEXT).move_to(P(-3.5, 1.65)))
        head = MathTex(EULER_SUM, font_size=40, color=theme.TEXT).move_to(UP * theme.TITLE_Y)
        # "On the right-hand part of the map, the sum settles down"
        self.at("right", FadeIn(head, shift=DOWN * 0.1), shown.animate.set_value(1.0), run_time=1.0)
        self.add(count)
        self.play(k.animate.set_value(1.0), run_time=1.6)
        self.play(k.animate.set_value(2.0), run_time=1.6)
        calm = Text("more terms, same picture", font_size=24, color=theme.CURVE_2).move_to(P(-3.5, 1.05))
        self.play(FadeIn(calm, shift=UP * 0.1), Indicate(axes[2], color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        self.play(k.animate.set_value(0.0), run_time=self.cue("left") - self.now - 0.1)
        # "But as we move left towards the vertical line through one,"
        t0 = self.now
        self.at("left", e.animate.set_value(M["sums"]["re"][0]), FadeOut(calm), k.animate.set_value(1.0),
                run_time=self.cue("one") - self.cue("left") - 0.1)
        self.motion_window("towards_the_wall", t0, self.now)
        wl = wall_line()
        self.at("one", Create(wl), k.animate.set_value(2.0), run_time=1.0)
        # "...the sum stops settling down." The strip left of 1 keeps changing.
        wild = Text("never settles", font_size=26, color=theme.HIGHLIGHT).move_to(P(-2.3, -1.45))
        warrow = Arrow(wild.get_right(), P(0.55, -1.2), buff=0.1, color=theme.HIGHLIGHT, stroke_width=3,
                       max_tip_length_to_length_ratio=0.15)
        self.at("stops", FadeIn(wild), GrowArrow(warrow), k.animate.set_value(0.0), run_time=1.0)
        self.play(k.animate.set_value(2.0), run_time=1.0)
        self.play(k.animate.set_value(0.6), run_time=self.cue("broken") - self.now - 0.1)
        # "Past that line, Euler's sum simply doesn't work."
        wlab = wall_label()
        self.at("broken", e.animate.set_value(1.0), k.animate.set_value(2.0), FadeOut(wild), FadeOut(warrow),
                FadeIn(wlab, shift=RIGHT * 0.1), run_time=1.2)
        self.play(Indicate(wl, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.2)
        self.fill("runs_out", wlab, color=theme.HIGHLIGHT, scale=1.03)
        # "It's like the map runs out."
        count.clear_updaters()
        self.at("runs_out", FadeOut(head), FadeOut(count), Indicate(wl, color=theme.TEXT, scale_factor=1.0),
                run_time=max(0.3, self.timeline["duration"] - self.cue("runs_out") - 0.1))
        anchor.clear_updaters()
        cv.clear_updaters()
        self.record_anchor("wall_end", wall_end(), "end")
        self.finish()


# --- ch5_continue ---------------------------------------------------------------------------
class Ch5Continue(Ch5Scene):
    scene_id = "ch5_continue"

    def construct(self):
        img = map_image()
        sm = sum_image(160)
        e = ValueTracker(1.0)
        cv = always_redraw(lambda: cover(e.get_value()))
        axes, leg, wl, wlab = map_axes(), legend(), wall_line(), wall_label()
        self.add(img, sm, cv, axes, leg, wl, wlab)
        self.record_anchor("wall_end", wall_end(), "start")
        # Quietly swap Euler's sum for zeta itself (the same picture right of the wall).
        self.wait_until(0.4)
        self.play(FadeOut(sm), run_time=1.6)
        self.fill("rigid", wl, color=theme.HIGHLIGHT, scale=1.0)
        # "Their picture is so rigid that if you know it on any small region,"
        head = headline("a very rigid picture", size=36)
        self.at("rigid", FadeIn(head, shift=DOWN * 0.1), run_time=0.8)
        self.fill("small", head, scale=1.03)
        sq = Square(0.9, color=theme.TEXT, stroke_width=3).move_to(P(3.0, -1.2))
        self.at("small", Create(sq), run_time=0.8)
        self.play(Indicate(sq, color=theme.TEXT, scale_factor=1.1), run_time=1.0)
        # "...there is only one smooth way to continue it."
        one = Arrow(sq.get_left(), P(0.4, -1.2), buff=0.05, color=theme.TEXT, stroke_width=4,
                    max_tip_length_to_length_ratio=0.12)
        one_l = backed(Text("only one way on", font_size=22, color=theme.TEXT)).next_to(one, UP, buff=0.1)
        self.at("one", GrowArrow(one), FadeIn(one_l), run_time=1.0)
        self.fill("circle", one, sq, scale=1.04)
        # "It's a bit like seeing part of a perfect circle."
        veil = Rectangle(width=14.6, height=8.2, stroke_width=0, fill_color=theme.BACKGROUND, fill_opacity=0.88)
        arc_c, arc_r = np.array([0, MAIN_Y_(), 0]), 1.7
        part = VMobject(color=theme.TEXT, stroke_width=6)
        th = np.linspace(-0.35, 1.05, 60)
        part.set_points_smoothly([arc_c + arc_r * np.array([np.cos(t), np.sin(t), 0]) for t in th])
        rest_pts = np.linspace(1.05, 2 * PI - 0.35, 160)
        rest = VMobject(color=theme.TEXT, stroke_width=6)
        rest.set_points_smoothly([arc_c + arc_r * np.array([np.cos(t), np.sin(t), 0]) for t in rest_pts])
        rest_d = DashedVMobject(rest.copy().set_stroke(theme.MUTED, 4), num_dashes=40)
        cap = Text("part of a circle", font_size=24, color=theme.MUTED).next_to(arc_c + DOWN * arc_r, DOWN, buff=0.3)
        self.at("circle", FadeIn(veil), FadeOut(head), FadeOut(sq), FadeOut(one), FadeOut(one_l),
                run_time=0.7)
        self.play(Create(part), FadeIn(cap), run_time=1.0)
        self.fill("rest", part, scale=1.03)
        # "You know exactly where the rest of it goes."
        cap2 = Text("you know where the rest goes", font_size=24, color=theme.MUTED).move_to(cap)
        self.at("rest", Create(rest_d), *swap(cap, cap2), run_time=1.4)
        self.play(Create(rest), run_time=1.2)
        self.fill("unique", rest, part, scale=1.02)
        # "Riemann found that unique continuation": the coloring flows across.
        head2 = headline("Riemann's continuation", size=36)
        self.at("unique", FadeOut(veil), FadeOut(VGroup(part, rest, rest_d, cap2)), FadeIn(head2, shift=DOWN * 0.1),
                run_time=0.6)
        t0 = self.now
        self.play(e.animate(rate_func=smooth).set_value(RE0), FadeOut(wl), FadeOut(wlab),
                  run_time=self.cue("whole") - self.now - 0.05)
        self.motion_window("continuation_flow", t0, self.now)
        cv.clear_updaters()
        self.remove(cv)
        # "...the zeta function is defined on the whole map,"
        frame = Rectangle(width=RE1 - RE0, height=IM1 - IM0, color=theme.TEXT, stroke_width=3).move_to(P(-1, 0))
        self.at("whole", Create(frame), run_time=1.0)
        self.play(FadeOut(frame), run_time=0.6)
        # "...except for one single point."
        ring = Circle(radius=0.28, color=theme.TEXT, stroke_width=4).move_to(P(1))
        pole = backed(Text("the one exception", font_size=24, color=theme.TEXT)).next_to(ring, UP, buff=0.35)
        self.at("pole", Create(ring), FadeIn(pole, shift=DOWN * 0.1), run_time=0.8)
        self.play(Indicate(ring, color=theme.TEXT, scale_factor=1.3), run_time=1.0)
        # "The new part is not given by Euler's sum anymore."
        old = DashedLine(P(1, IM0), P(1, IM1), color=theme.HIGHLIGHT, stroke_width=3, dash_length=0.15)
        newl = backed(Text("new: not Euler's sum", font_size=24, color=theme.TEXT)).move_to(P(-3.5, 1.55))
        self.at("notsum", FadeOut(ring), FadeOut(pole), Create(old), FadeIn(newl), run_time=1.0)
        self.play(Indicate(newl, color=theme.TEXT, scale_factor=1.05), run_time=1.2)
        self.fill("cartoon", newl, scale=1.03)
        # "This picture is a cartoon of the idea." The flow again, labelled.
        head3 = headline("the flowing: a cartoon of the idea", size=34, color=theme.HIGHLIGHT)
        cv2 = always_redraw(lambda: cover(e.get_value()))
        self.at("cartoon", *swap(head2, head3), FadeOut(old), FadeOut(newl), run_time=0.8)
        e.set_value(RE0)
        self.add(cv2)
        self.bring_to_back(cv2)
        self.bring_to_back(img)
        self.play(e.animate.set_value(1.0), run_time=1.2)
        self.play(e.animate(rate_func=smooth).set_value(RE0), run_time=2.6)
        cv2.clear_updaters()
        self.remove(cv2)
        self.fill("theorem", head3, color=theme.HIGHLIGHT, scale=1.03)
        # "...but the result is a theorem."
        head4 = theorem_head()
        self.at("theorem", *swap(head3, head4), run_time=0.8)
        self.play(Indicate(head4[1], color=theme.CURVE_2, scale_factor=1.1),
                  run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("full_map", full_map(), "end")
        self.finish()


def MAIN_Y_():
    return theme.MAIN_Y


# --- ch5_zeros --------------------------------------------------------------------------------
class Ch5Zeros(Ch5Scene):
    scene_id = "ch5_zeros"

    def construct(self):
        fm = full_map()
        head0 = theorem_head()
        self.add(fm, head0)
        self.record_anchor("full_map", full_map(), "start")
        self.wait_until(0.3)
        self.play(FadeOut(head0), run_time=0.6)
        # "...we look for very special places": a magnifier searches the map.
        ring = Circle(radius=0.38, color=theme.TEXT, stroke_width=4).move_to(P(3, 1.2))
        self.play(Create(ring), run_time=0.6)
        path = VMobject()
        path.set_points_smoothly([P(3, 1.2), P(0.5, -1.4), P(-2.5, 1.3), P(-5.5, -1.0), P(-4, 0)])
        self.play(MoveAlongPath(ring, path), rate_func=smooth, run_time=self.cue("zero") - self.now - 0.1)
        # "...the points where the zeta function gives exactly zero."
        head = headline("where the output is exactly 0", size=36)
        self.at("zero", FadeIn(head, shift=DOWN * 0.1), Indicate(ring, color=theme.TEXT, scale_factor=1.2),
                run_time=1.0)
        self.fill("meet", ring, scale=1.1)
        # "...those are the points where every color meets." A close-up.
        z = M["zoom"]
        zw = 2.4
        zoom = ImageMobject(str(DATA / "map_zoom.png"))
        zoom.stretch_to_fit_width(zw).stretch_to_fit_height(zw).move_to([0.2, 0.95, 0])
        zframe = Rectangle(width=zw, height=zw, color=theme.TEXT, stroke_width=2).move_to(zoom)
        links = VGroup(Line(ring.get_top(), zframe.get_corner(UL)), Line(ring.get_right(), zframe.get_corner(DL)))
        links.set_stroke(theme.TEXT, 1.5)
        zc = Circle(radius=0.12, color=theme.TEXT, stroke_width=3).move_to(zoom)
        zl = backed(Text("close-up: every color meets at a zero", font_size=24, color=theme.TEXT)).next_to(zframe, DOWN, buff=0.2)
        self.at("meet", FadeIn(Group(zoom, zframe)), Create(links), run_time=0.8)
        self.play(Create(zc), FadeIn(zl), run_time=0.7)
        self.fill("easy", zc, scale=1.3)
        # "There are some easy ones, on the left, at negative two, four, six"
        head2 = headline("the easy ones", size=36)
        self.at("easy", FadeOut(Group(zoom, zframe, links, zc, zl, ring)), *swap(head, head2), run_time=0.8)
        dots = trivial_dots()
        self.fill("two", head2, scale=1.03)
        for cue, d in zip(("two", "four", "six"), dots):
            self.at(cue, GrowFromCenter(d), run_time=0.5)
            self.play(Indicate(d, color=theme.ZERO, scale_factor=1.6), run_time=0.4)
        self.fill("trivial", dots, color=theme.ZERO, scale=1.3)
        # "Those are called the trivial zeros, and they're well understood."
        lab = trivial_label()
        self.at("trivial", FadeOut(head2), FadeIn(lab, shift=UP * 0.1), run_time=0.8)
        self.play(each(dots, theme.ZERO, 1.6, 0.2), run_time=max(0.3, self.remaining() - 0.1))
        self.record_anchor("zeros_end", zeros_end(), "end")
        self.finish()


# --- ch5_strip --------------------------------------------------------------------------------
class Ch5Strip(Ch5Scene):
    scene_id = "ch5_strip"

    def construct(self):
        fm = full_map()
        img, axes, leg = fm
        dots, lab = trivial_dots(), trivial_label()
        self.add(fm, dots, lab)
        self.record_anchor("zeros_end", zeros_end(), "start")
        self.wait_until(0.3)
        self.play(FadeOut(lab), FadeOut(leg), run_time=0.8)
        self.fill("band", dots, color=theme.ZERO, scale=1.2)
        # "But the interesting zeros all live in a narrow band, between zero and one."
        vl = veils()
        be = band_edges()
        head = headline("a narrow band, from 0 to 1", size=36)
        self.at("band", FadeIn(vl), Create(be), FadeIn(head, shift=DOWN * 0.1), run_time=1.2)
        self.bring_to_front(axes[2])
        self.fill("line", be, color=ACCENT, scale=1.0)
        # "Every single one we've ever found sits exactly on the center line..."
        v = ValueTracker(0.0)
        pic = strip_picture(0)
        marks = strip_marks(0)
        line, zdots, ruler, glabels = marks
        cov = edge_covers()
        self.add(cov, line)
        self.bring_to_front(cov, head)
        self.at("line", Create(line), run_time=1.2)
        # "...the vertical line through one half." The climb starts. The tall
        # picture lies under the map (identical where they overlap), so fading
        # the map out changes nothing on screen; then everything rides down.
        half = backed(MathTex(r"\tfrac{1}{2}", font_size=36, color=ACCENT)).move_to(P(0.5, -2.05))
        self.add(pic)
        self.bring_to_back(pic)
        self.add(zdots, ruler)
        self.bring_to_front(cov, head)
        y_ref = {"y": 0.0}

        def move_all(_):
            dy = -v.get_value() - y_ref["y"]
            if abs(dy) > 1e-9:
                for m in (pic, line, zdots, ruler, glabels, axes, dots):
                    m.shift(UP * dy)
                y_ref["y"] = -v.get_value()

        driver = VMobject()
        driver.add_updater(move_all)
        self.add(driver)
        t0 = self.now
        self.play(FadeOut(img), FadeOut(axes[0]), vl.animate.set_fill(opacity=0.93), run_time=1.0)
        self.at("half", FadeIn(half), v.animate(rate_func=smooth).set_value(3.0), run_time=1.2)
        self.play(FadeOut(half), v.animate(rate_func=smooth).set_value(GAMMAS[0]),
                  run_time=self.cue("first") + 0.5 - self.now)
        # "The first one is about fourteen point one three units up."
        for i, cue in enumerate(("first", "second", "third")):
            if i:
                self.at(cue, v.animate(rate_func=smooth).set_value(GAMMAS[i]), FadeIn(glabels[i], shift=LEFT * 0.1),
                        run_time=0.9)
            else:
                self.play(FadeIn(glabels[i], shift=LEFT * 0.1), run_time=0.4)
            self.bring_to_front(cov)
            self.play(Indicate(zdots[i], color=theme.ZERO, scale_factor=1.8), run_time=0.7)
            self.bring_to_front(cov)
            nxt = ("second", "third", "forever")[i]
            self.play(v.animate(rate_func=linear).set_value(GAMMAS[i] + 1.0),
                      run_time=self.cue(nxt) - self.now - 0.05)
        # "They keep going, forever, climbing the line."
        self.at("forever", FadeOut(head), v.animate(rate_func=smooth).set_value(TOP_V),
                run_time=self.timeline["duration"] - self.cue("forever") - 0.3)
        self.motion_window("climb", t0, self.now)
        driver.clear_updaters()
        self.remove(axes, dots)
        self.record_anchor("strip_top", strip_top(), "end")
        self.finish()


# --- ch5_statement --------------------------------------------------------------------------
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
        head = headline("All the interesting zeros lie on this line", size=34)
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
        self.at("strays", FadeIn(ghost, scale=0.5), FadeIn(gl), run_time=0.6)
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
        self.at("roots", FadeIn(root, scale=0.8), run_time=0.7)
        self.fill("staircase", root, color=theme.CRITICAL_LINE, scale=1.1)
        # "So what do these points on a map have to do with the staircase of primes?"
        self.at("staircase", Indicate(stairs[1], color=theme.PRIME, scale_factor=1.0), run_time=1.2)
        arc = CurvedArrow(np.array([-2.7, 1.6, 0]), np.array([0.6, 1.0, 0]), angle=-PI / 3, color=theme.TEXT,
                          stroke_width=3)
        q = Text("?", font_size=56, color=theme.HIGHLIGHT).next_to(arc, UP, buff=0.05)
        self.wait_until(self.cue("beautiful") - 0.5)
        self.play(Create(arc), FadeOut(root), run_time=0.8)
        self.play(FadeIn(q, scale=0.6), run_time=0.5)
        self.play(Indicate(q, color=theme.HIGHLIGHT, scale_factor=1.2), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("statement_end", statement_end(), "end")
        self.finish()
