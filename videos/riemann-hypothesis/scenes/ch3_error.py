"""Chapter 3: How wrong is the guess?

Layout (VISUAL_STYLE.md "Layout"): one headline slot at theme.TITLE_Y, main
content centered around theme.MAIN_Y, nothing below theme.SAFE_BOTTOM (the
subtitles live there). Something always moves: no still stretch over 2.5 s.

Data: data/primes.json (the error pi(x) - li(x) on a 50,000 grid up to 10^8,
and the Riemann-hypothesis boundary sqrt(x) log x / 8 pi, Schoenfeld 1976)
and data/coins.json (seeded coin-flip walks, math/05_coins.py).
"""
import numpy as np
from manim import (Tex, DOWN, DR, LEFT, RIGHT, UL, UP, UR, Axes, Circle, ChangeDecimalToValue, Create,
                   DashedVMobject, Dot, DoubleArrow, FadeIn, FadeOut, GrowFromCenter, Indicate,
                   Integer, LaggedStart, Line, MathTex, MoveAlongPath, MoveToTarget, Polygon, ReplacementTransform,
                   RoundedRectangle, SurroundingRectangle, Text, Triangle, ValueTracker, VGroup,
                   VMobject, always_redraw, linear, smooth, there_and_back)

from anchors import PRIMES, data, dim_veil, euler_card, headline, li_values, nice_step, short_num, window_view
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.components import add_ticks, round_values
from mathvid.synced import SyncedScene

_G = data("primes")["pi_grid_100000000"]
XS = np.array(_G["x"], float)
PI = np.array(_G["pi"], float)
LI = np.array(_G["li"], float)
LI[0] = 0.0                      # li only means something from x = 2; the error starts at 0
ERR = PI - LI
X_HI = 100_000_000
Y8 = PI[-1] + 1                  # top of window_view(0, 10^8)
BOUND = np.sqrt(np.maximum(XS, 1)) * np.log(np.maximum(XS, 1)) / (8 * np.pi)
B_ERR, B_BAND = 1000, 8000       # half-heights of the error view and of the band view
COINS = data("coins")
CORNER = np.array([5.3, 2.85, 0])


def swap(old, new):
    """One headline leaves, then the next arrives (no letter scrambling and no
    moment where both are half visible on top of each other)."""
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


def num_label(v):
    return ("−" + short_num(abs(v))) if v < 0 else short_num(v)


def labelled_axes(x_hi, y0, y1, x_len=11.6, y_len=4.6, center=(0, -0.2), labels=True):
    """Axes like window_view's, but the y range may go below zero and the x
    labels always sit along the bottom edge (not on the zero line)."""
    ax = Axes(x_range=[0, x_hi, nice_step(x_hi)], y_range=[y0, y1, nice_step(y1 - y0)],
              x_length=x_len, y_length=y_len, tips=False,
              axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE,
                           "include_ticks": False})
    ax.move_to([center[0], center[1], 0])
    # Ticks and numbers come from the same lists (mathvid/components.py).
    ys = round_values(y0, y1, nice_step(y1 - y0, max_ticks=4), include_lo=y0 < 0)
    xs = round_values(0, x_hi, nice_step(x_hi))
    ax.y_axis.add_labels({v: Text(num_label(v), font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                          for v in ys}, font_size=theme.AXIS_LABEL_SIZE)
    ax.xl = VGroup(*[Text(short_num(v), font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                     .next_to(ax.c2p(v, y0), DOWN, buff=0.25) for v in xs])
    ax.add(ax.xl)
    add_ticks(ax, xs, ys)
    if not labels:
        ax.y_axis.labels.set_opacity(0)
        ax.xl.set_opacity(0)
    return ax


def err_trace(ax, color=None, s=1.0):
    m = VMobject(color=color or theme.HIGHLIGHT, stroke_width=theme.STROKE)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(XS, PI - s * LI)])
    return m


def error_view(B=B_ERR, color=None, labels=True):
    """The leftover: axes over [0, 10^8] x [-B, B], Gauss's curve flattened
    to the zero line (blue), and the error (orange)."""
    ax = labelled_axes(X_HI, -B, B, labels=labels)
    zero = Line(ax.c2p(0, 0), ax.c2p(X_HI, 0), color=theme.CURVE, stroke_width=theme.STROKE)
    return VGroup(ax, zero, err_trace(ax, color))


def error_tag(ax):
    return Text("the error", font_size=26, color=theme.HIGHLIGHT).move_to(ax.c2p(9.0e7, 300))


def error_head():
    """The headline names both curves in their own colours."""
    return Tex(r"staircase", r" $-$ ", r"Gauss's curve", font_size=44, color=theme.TEXT,
               tex_to_color_map={"staircase": theme.PRIME, "Gauss's curve": theme.CURVE}).move_to(UP * theme.TITLE_Y)


def error_titled():
    """ch3_error -> ch3_wiggles."""
    ev = error_view()
    return VGroup(ev, error_head(), error_tag(ev[0]))


def corner_plot():
    """The error, small, top-right: kept in view while the coins are explained.

    At this size the 50,000-point trace became a solid orange smear, so the
    inset draws the error averaged over 160 stretches with a thin line: the
    downward drift and the big swings stay readable. Same colours as the big
    plot (zero line blue = Gauss's curve, error orange), on a quiet card."""
    ax = labelled_axes(X_HI, -B_ERR, B_ERR, labels=False)
    ax.set_stroke(opacity=0.5)
    zero = Line(ax.c2p(0, 0), ax.c2p(X_HI, 0), color=theme.CURVE, stroke_width=theme.STROKE)
    bins = np.array_split(np.arange(len(XS)), 160)
    tr = VMobject(color=theme.HIGHLIGHT, stroke_width=theme.STROKE)
    tr.set_points_as_corners([ax.c2p(0, 0)] + [ax.c2p(XS[i].mean(), ERR[i].mean()) for i in bins])
    ev = VGroup(ax, zero, tr)
    ev.scale_to_fit_width(2.5).move_to(CORNER + DOWN * 0.08)
    zero.set_stroke(width=2)
    tr.set_stroke(width=2.2)
    card = RoundedRectangle(corner_radius=0.1, width=2.85, height=ev.height + 0.55,
                            stroke_color=theme.MUTED, stroke_width=1.2, fill_opacity=0).move_to(ev).shift(UP * 0.12)
    cap = Text("the error", font_size=18, color=theme.HIGHLIGHT)
    cap.move_to(card.get_top() + DOWN * 0.2).align_to(card.get_left() + RIGHT * 0.15, LEFT)
    return VGroup(ev, card, cap)


def band(ax):
    """The Riemann-hypothesis boundary +-sqrt(x) log x / 8 pi, dashed, softly filled."""
    up = [ax.c2p(x, b) for x, b in zip(XS, BOUND)]
    lo = [ax.c2p(x, -b) for x, b in zip(XS, BOUND)]
    lines = VGroup()
    for pts in (up, lo):
        m = VMobject(color=theme.CRITICAL_LINE, stroke_width=3)
        m.set_points_as_corners(pts)
        lines.add(DashedVMobject(m, num_dashes=70, dashed_ratio=0.6))
    fill = Polygon(*(up + lo[::-1]), stroke_width=0, fill_color=theme.CRITICAL_LINE,
                   fill_opacity=0.08)
    return VGroup(fill, lines)


def error_band():
    """ch3_sqrt -> ch3_meaning -> ch3_check: the error inside the boundary."""
    ev = error_view(B_BAND)
    return VGroup(ev, band(ev[0]))


def zoom_frame(y0, y1, color, labels=True):
    ax = labelled_axes(X_HI, y0, y1, labels=labels)
    zero = Line(ax.c2p(0, 0), ax.c2p(X_HI, 0), color=theme.CURVE, stroke_width=theme.STROKE)
    return VGroup(ax, zero, err_trace(ax, color))


# --- coins --------------------------------------------------------------------
COIN_COLOR = theme.CURVE_2
CLOUD_Y = -0.75                  # the number line under the cloud of walkers
FAN_CENTER = (-0.9, -0.55)


def coin(face="H", r=0.42):
    c = Circle(radius=r, color=COIN_COLOR, stroke_width=3, fill_color="#1F2A1A", fill_opacity=1)
    return VGroup(c, Text(face, font_size=int(80 * r), color=COIN_COLOR).move_to(c))


def cloud_axis(W):
    """A number line from -W to W (walker positions), labels at round values."""
    step = nice_step(2 * W)
    line = Line([-5.4, CLOUD_Y, 0], [5.4, CLOUD_Y, 0], color=theme.MUTED,
                stroke_width=theme.THIN_STROKE)
    vals = round_values(-W, W, step, include_lo=True)
    x = lambda v: 5.4 * v / W  # noqa: E731
    ticks = VGroup(*[Line([x(v), CLOUD_Y - 0.06, 0], [x(v), CLOUD_Y + 0.06, 0], color=theme.MUTED,
                          stroke_width=theme.THIN_STROKE) for v in vals])
    labs = VGroup(*[Text(num_label(v), font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                    .move_to([x(v), CLOUD_Y - 0.3, 0]) for v in vals])
    return VGroup(line, ticks, labs)


CLOUD_W = {100: 32.0, 10_000: 320.0, 1_000_000: 3200.0}   # half-width of the line per stage


def cloud_positions(a, b, k, u):
    """Walker positions (in steps) and the line's half-width W at one moment.

    a == b: settled on stage a. Stage 100 is the live walk (k flips done, 0..100);
    the later stages show where the same 120 walkers are after a flips.
    a != b: moving from stage a to b, u from 0 to 1. Positions are blended in
    screen units, so every dot stays on the line while it rescales.
    (Bug fixed 2026-12-17: once settled after a jump, the 100-flip positions
    were drawn on the wider line, so the cloud looked 10x too narrow.)"""
    paths = np.array(COINS["cloud_paths"], float)
    at = {int(n): np.array(v, float) for n, v in COINS["cloud_at"].items()}
    if a == b:
        W = CLOUD_W[a]
        if a != 100:
            return at[a], W
        i = int(np.floor(k))
        j = min(i + 1, 100)
        return paths[:, i] * (1 - (k - i)) + paths[:, j] * (k - i), W
    W = float(np.exp(np.log(CLOUD_W[a]) * (1 - u) + np.log(CLOUD_W[b]) * u))
    frac = at[a] / CLOUD_W[a] * (1 - u) + at[b] / CLOUD_W[b] * u
    return frac * W, W


def cloud_dots(pos, W):
    n = len(pos)
    return VGroup(*[Dot([5.4 * p / W, CLOUD_Y + 0.3 + 1.75 * i / (n - 1), 0], radius=0.035,
                        color=COIN_COLOR) for i, p in enumerate(pos)])


def spread_mark(W, d, text):
    """Dashed guides at +-d and an arrow under the line: 'about d steps'."""
    x = 5.4 * d / W
    guides = VGroup(*[DashedVMobject(Line([s * x, CLOUD_Y, 0], [s * x, CLOUD_Y + 2.15, 0]),
                                     num_dashes=14).set_stroke(theme.CRITICAL_LINE, 2)
                      for s in (-1, 1)])
    arrow = DoubleArrow([-x, CLOUD_Y - 0.65, 0], [x, CLOUD_Y - 0.65, 0], buff=0,
                        color=theme.CRITICAL_LINE, stroke_width=3,
                        max_tip_length_to_length_ratio=0.12)
    lab = Text(text, font_size=24, color=theme.CRITICAL_LINE).next_to(arrow, DOWN, buff=0.1)
    return VGroup(guides, arrow, lab)


def coin_fan(x_len=9.0, y_len=3.6, center=FAN_CENTER):
    """24 walkers over 10,000 flips and the +-sqrt(flips) envelope."""
    ax = labelled_axes(10_000, -300, 300, x_len=x_len, y_len=y_len, center=center)
    step = COINS["fan_step"]
    paths = VGroup()
    for w in COINS["fan"]:
        m = VMobject(stroke_color=COIN_COLOR, stroke_width=1.5, stroke_opacity=0.55)
        m.set_points_as_corners([ax.c2p(i * step, p) for i, p in enumerate(w)])
        paths.add(m)
    ns = np.linspace(0, 10_000, 120)
    env = VGroup()
    for s in (1, -1):
        m = VMobject(color=theme.CRITICAL_LINE, stroke_width=3)
        m.set_points_smoothly([ax.c2p(n, s * np.sqrt(n)) for n in ns])
        env.add(DashedVMobject(m, num_dashes=40, dashed_ratio=0.6))
    flips = Text("flips", font_size=20, color=theme.MUTED).next_to(ax.xl[-1], RIGHT, buff=0.2)
    ax.add(flips)
    lab = MathTex(r"\sqrt{\text{flips}}", font_size=30, color=theme.CRITICAL_LINE)
    lab.next_to(ax.c2p(10_000, 100), RIGHT, buff=0.15)
    return VGroup(ax, paths, env, lab)


# --- ch3_error ------------------------------------------------------------------
class Ch3Error(SyncedScene):
    scene_id = "ch3_error"

    def construct(self):
        v = window_view(0, X_HI, li=True)
        self.add(v)
        self.record_anchor("both_1e8", window_view(0, X_HI, li=True), "start")
        ax, st, cv = v[0], v[1], v[2]
        # A bead rides the two (nearly identical) lines out to 100 million.
        bead = Dot(cv.get_start(), radius=0.08, color=theme.HIGHLIGHT)
        self.wait_until(0.2)
        self.play(FadeIn(bead, scale=0.5), run_time=0.2)
        self.play(MoveAlongPath(bead, cv.copy()), rate_func=linear,
                  run_time=self.cue("percent") - self.now - 0.05)
        # "So Gauss's curve is right in percentage terms."
        ok = headline("right in percentage terms  ✓", color=theme.CURVE_2, size=34)
        self.at("percent", FadeIn(ok, shift=DOWN * 0.1), FadeOut(bead), Indicate(cv, color=theme.TEXT,
                                                                  scale_factor=1.0), run_time=1.2)
        self.play(Indicate(ok, color=theme.CURVE_2, scale_factor=1.05), run_time=1.0)
        # "the size of the mistake itself": at this scale the two lines look like one.
        q = headline("but how big is the mistake itself?", size=34)
        ring = Circle(radius=0.32, color=theme.HIGHLIGHT, stroke_width=3).move_to(ax.c2p(X_HI, PI[-1]))
        self.at("size", *swap(ok, q), run_time=0.7)
        self.play(Create(ring), run_time=0.7)
        self.play(Indicate(ring, color=theme.HIGHLIGHT, scale_factor=1.25), run_time=0.9)
        # "Let's take the real staircase"
        # The two lines overlap at this scale: name them where they end, and
        # bring the staircase to the front as it is mentioned.
        i7 = np.searchsorted(XS, 7.0e7)
        t_st = Text("staircase", font_size=24, color=theme.PRIME)
        t_st.move_to(ax.c2p(7.0e7, PI[i7]) + np.array([-0.75, 0.45, 0]))
        t_cv = Text("Gauss's curve, right underneath", font_size=24, color=theme.CURVE)
        t_cv.move_to(ax.c2p(7.0e7, PI[i7]) + np.array([1.35, -0.5, 0]))
        self.bring_to_front(st)
        # The curve steps back so the staircase (on top of it) shows its colour.
        self.at("take", FadeOut(ring), FadeIn(t_st, shift=DOWN * 0.1), cv.animate.set_stroke(opacity=0.35),
                Indicate(st, color=theme.PRIME, scale_factor=1.0), run_time=0.8)
        self.play(FadeIn(t_cv, shift=UP * 0.1), run_time=0.5)
        # "subtract Gauss's curve": the curve flattens onto the axis and carries
        # the staircase down with it (same x values, height = difference).
        lab = error_head()
        s = ValueTracker(0.0)
        lx, ly = li_values(0, X_HI)

        def stair():
            m = VMobject(color=theme.PRIME, stroke_width=theme.STROKE)
            m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(XS, PI - s.get_value() * LI)])
            return m

        def curve():
            m = VMobject(color=theme.CURVE, stroke_width=theme.STROKE)
            m.set_points_smoothly([ax.c2p(x, y) for x, y in zip(lx, (1 - s.get_value()) * ly)])
            # Stays dimmed (as at "take") and comes back as it flattens.
            return m.set_stroke(opacity=0.35 + 0.65 * s.get_value())

        rs, rc = always_redraw(stair), always_redraw(curve)
        self.remove(st, cv)
        self.add(rc, rs)
        self.at("subtract", *swap(q, lab), FadeOut(t_st), FadeOut(t_cv), run_time=0.6)
        t0 = self.now
        self.play(s.animate(rate_func=smooth).set_value(1.0),
                  run_time=max(0.8, min(2.2, self.cue("left") - self.now - 0.05)))
        rs.clear_updaters()
        rc.clear_updaters()
        self.motion_window("subtract_curve", t0, self.now)
        # "look only at what's left over": stretch the vertical scale until the
        # leftover fills the picture (zero line moves to the middle).
        z = ValueTracker(0.0)

        def frame():
            t = z.get_value()
            h = np.exp(np.log(Y8) * (1 - t) + np.log(2 * B_ERR) * t)
            f = 0.5 * t
            return zoom_frame(-f * h, (1 - f) * h, theme.PRIME)

        fr = always_redraw(frame)
        self.remove(ax, rs, rc)
        self.add(fr)
        t0 = self.cue("left")
        self.at("left", z.animate(rate_func=smooth).set_value(1.0), run_time=2.0)
        fr.clear_updaters()
        self.remove(fr)
        ev = error_view(color=theme.PRIME)
        self.add(ev)
        self.motion_window("zoom_to_leftover", t0, self.now)
        # "That leftover is the error."
        tag = error_tag(ev[0])
        self.at("error", ev[2].animate.set_color(theme.HIGHLIGHT), FadeIn(tag, shift=DOWN * 0.1),
                run_time=0.6)
        self.play(Indicate(tag, color=theme.HIGHLIGHT, scale_factor=1.08),
                  run_time=max(0.3, self.remaining()))
        self.record_anchor("error_titled", error_titled(), "end")
        self.finish()


# --- ch3_wiggles ----------------------------------------------------------------
def running_max():
    return np.maximum.accumulate(np.abs(ERR))


class Ch3Wiggles(SyncedScene):
    scene_id = "ch3_wiggles"

    def construct(self):
        start = error_titled()
        self.add(start)
        self.record_anchor("error_titled", error_titled(), "start")
        ev, head, tag = start
        ax, zero, tr = ev
        # "Here it is."
        self.at("here", Indicate(tr, color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        # "It wiggles": a close-up of one stretch.
        lo, hi = 60_000_000, 75_000_000
        keep = (XS >= lo) & (XS <= hi)
        e_lo, e_hi = ERR[keep].min(), ERR[keep].max()
        src = Polygon(ax.c2p(lo, e_lo - 40), ax.c2p(hi, e_lo - 40), ax.c2p(hi, e_hi + 40),
                      ax.c2p(lo, e_hi + 40), color=theme.HIGHLIGHT, stroke_width=2)
        ia = Axes(x_range=[lo, hi, hi - lo], y_range=[e_lo - 15, e_hi + 15, 1000], x_length=4.0,
                  y_length=1.3, tips=False,
                  axis_config={"color": theme.MUTED, "stroke_width": 1.2, "include_ticks": False})
        ia.move_to([1.4, 1.15, 0])
        itr = VMobject(color=theme.HIGHLIGHT, stroke_width=3)
        itr.set_points_as_corners([ia.c2p(x, y) for x, y in zip(XS[keep], ERR[keep])])
        box = SurroundingRectangle(ia, buff=0.12, color=theme.MUTED, stroke_width=1.5)
        ilab = Text("up close", font_size=20, color=theme.MUTED).next_to(box, UP, buff=0.08)
        tie = Line(src.get_top(), box.get_bottom(), color=theme.MUTED, stroke_width=1.2)
        self.at("wiggles", Create(src), FadeIn(box), FadeIn(ilab), Create(tie), run_time=0.5)
        self.play(Create(itr), rate_func=linear, run_time=1.3)
        self.play(Indicate(itr, color=theme.TEXT, scale_factor=1.0), run_time=0.6)
        # "it grows as we go further out": the biggest swing so far, as a dashed edge.
        inset = VGroup(src, box, ilab, tie, itr)
        rm = running_max()
        env = VMobject(color=theme.HIGHLIGHT, stroke_width=2.5)
        env.set_points_as_corners([ax.c2p(x, -m) for x, m in zip(XS, rm)])
        env = DashedVMobject(env, num_dashes=60, dashed_ratio=0.55).set_stroke(opacity=0.7)
        self.at("grows", FadeOut(inset), run_time=0.4)
        self.play(Create(env), rate_func=linear, run_time=1.6)
        # "But how fast does it grow?"
        q = headline("how fast does it grow?", size=34)
        mark = Text("?", font_size=64, color=theme.HIGHLIGHT).move_to([6.45, ax.c2p(X_HI, -700)[1], 0])
        self.at("fast", *swap(head, q), FadeIn(mark, scale=0.6), run_time=0.7)
        # The swing at 25, 50 and 100 million, read off as arrows.
        arrows = VGroup()
        for x in (25_000_000, 50_000_000, 100_000_000):
            m = rm[np.searchsorted(XS, x)]
            a = DoubleArrow(ax.c2p(x, 0), ax.c2p(x, -m), buff=0, color=theme.TEXT, stroke_width=2.5,
                            max_tip_length_to_length_ratio=0.15)
            t = MathTex(f"{int(round(m, -1))}", font_size=32, color=theme.TEXT)
            t.next_to(a, LEFT, buff=0.1)
            # A dark outline keeps the number readable where it crosses the trace.
            t.set_stroke(theme.BACKGROUND, width=8, background=True)
            arrows.add(VGroup(a, t))
        for a in arrows:
            self.play(GrowFromCenter(a[0]), FadeIn(a[1]), run_time=0.7)
        # Say what the numbers count: primes the guess is off by.
        what = Text("primes the guess is off by, so far", font_size=22, color=theme.MUTED)
        what.move_to(ax.c2p(3.0e7, -830))
        self.play(FadeIn(what, shift=UP * 0.1), Indicate(mark, color=theme.HIGHLIGHT, scale_factor=1.3),
                  run_time=1.2)
        self.play(Indicate(arrows, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.2)
        self.play(Indicate(mark, color=theme.HIGHLIGHT, scale_factor=1.3), run_time=1.2)
        # "... something that has nothing to do with primes": the plot moves to
        # the corner, still in view.
        corner = corner_plot()
        self.at("nothing", FadeOut(VGroup(q, tag, env, arrows, mark, what)), run_time=0.4)
        self.play(ReplacementTransform(ev, corner[0]), run_time=1.0)
        self.play(FadeIn(corner[1:]), run_time=max(0.3, self.remaining()))
        self.record_anchor("error_corner", corner_plot(), "end")
        self.finish()


# --- ch3_coins ------------------------------------------------------------------
class Ch3Coins(SyncedScene):
    scene_id = "ch3_coins"

    def flip(self, c, face, run_time=0.8):
        self.play(c.animate.stretch(0.03, 1), run_time=run_time / 2)
        new = coin(face).move_to(c).stretch(0.03, 1)
        c.become(new)
        self.play(c.animate.stretch(1 / 0.03, 1), run_time=run_time / 2)

    def construct(self):
        corner = corner_plot()
        self.add(corner)
        self.record_anchor("error_corner", corner_plot(), "start")
        # "Flip a coin."
        line = VGroup(Line([-3.6, CLOUD_Y, 0], [3.6, CLOUD_Y, 0], color=theme.MUTED,
                           stroke_width=theme.THIN_STROKE))
        for k in range(-6, 7):
            line.add(Line([0.6 * k, CLOUD_Y - 0.07, 0], [0.6 * k, CLOUD_Y + 0.07, 0],
                          color=theme.MUTED, stroke_width=theme.THIN_STROKE))
        # Every fifth step is numbered, so the walker's position can be read off.
        for k in (-5, 0, 5):
            line.add(Text(num_label(k), font_size=22, color=theme.MUTED).move_to([0.6 * k, CLOUD_Y - 0.32, 0]))
        walker = Dot([0, CLOUD_Y + 0.22, 0], radius=0.12, color=COIN_COLOR)
        c = coin("T").move_to([0, 1.2, 0])
        self.at("flip", FadeIn(c, shift=UP * 0.2), FadeIn(line), FadeIn(walker), run_time=0.7)
        self.flip(c, "H", 0.8)
        # "Heads, take a step to the right."
        rule_r = Text("heads: step right →", font_size=24, color=theme.TEXT).next_to(c, RIGHT, buff=0.5)
        rule_l = Text("← tails: step left", font_size=24, color=theme.TEXT).next_to(c, LEFT, buff=0.5)
        hop = lambda d: walker.animate(path_arc=-0.9 * d).shift(RIGHT * 0.6 * d)  # noqa: E731
        self.at("right", FadeIn(rule_r, shift=LEFT * 0.1), hop(1), run_time=0.6)
        self.flip(c, "T", 0.8)
        self.play(Indicate(c, color=COIN_COLOR, scale_factor=1.1), run_time=0.7)
        # "Tails, a step to the left."
        self.at("left", FadeIn(rule_l, shift=RIGHT * 0.1), hop(-1), run_time=0.6)
        self.flip(c, "T", 0.4)
        self.play(hop(-1), run_time=0.3)

        # "After a hundred flips, where do you expect to be?": 120 walkers at once.
        k = ValueTracker(0.0)
        u = ValueTracker(0.0)
        stage = {"a": 100, "b": 100}

        def snapshot():
            return cloud_positions(stage["a"], stage["b"], k.get_value(), u.get_value())

        def draw():
            pos, W = snapshot()
            return VGroup(cloud_axis(W), cloud_dots(pos, W))

        cloud = always_redraw(draw)
        count = VGroup(Text("flips:", font_size=30, color=theme.MUTED),
                       Integer(0, font_size=40, color=COIN_COLOR, group_with_commas=True))
        count.arrange(RIGHT, buff=0.2).move_to([-1.2, theme.TITLE_Y, 0])
        num = count[1]
        num.add_updater(lambda m: m.next_to(count[0], RIGHT, buff=0.2))
        self.at("hundred", FadeOut(VGroup(c, rule_r, rule_l)), FadeOut(line), FadeOut(walker),
                FadeIn(cloud), FadeIn(count), run_time=0.6)
        t0 = self.now
        self.play(k.animate(rate_func=linear).set_value(100), ChangeDecimalToValue(num, 100,
                  rate_func=linear), run_time=3.4)
        self.motion_window("walk_100", t0, self.now)
        # "Typically, you'll end up around ten steps from where you started."
        m1 = spread_mark(CLOUD_W[100], 10, "about 10 steps")
        self.at("ten", FadeIn(m1), run_time=0.6)
        self.play(Indicate(m1[2], color=theme.CRITICAL_LINE, scale_factor=1.08), run_time=1.0)

        def jump(b, mark_old, text, cue, cue_mark):
            """The count rolls to b while "After b flips" is said, and the
            spread mark appears exactly on "around ... steps"."""
            stage["b"] = b
            u.set_value(0.0)
            roll = min(1.5, self.cue(cue_mark) - self.cue(cue) - 0.1)
            t = self.cue(cue)
            self.at(cue, FadeOut(mark_old, rate_func=lambda x: smooth(min(1.0, 4 * x))),
                    u.animate(rate_func=smooth).set_value(1.0), ChangeDecimalToValue(num, b),
                    run_time=roll)
            self.motion_window(f"walk_{b}", t, self.now)
            stage["a"] = b
            mk = spread_mark(CLOUD_W[b], int(round(np.sqrt(b))), text)
            self.at(cue_mark, FadeIn(mk), run_time=0.5)
            self.play(Indicate(mk[2], color=theme.CRITICAL_LINE, scale_factor=1.08), run_time=0.8)
            return mk

        # "After ten thousand flips, around a hundred steps away."
        m2 = jump(10_000, m1, "about 100 steps", "tenthousand", "hundredsteps")
        # "After a million flips, around a thousand."
        m3 = jump(1_000_000, m2, "about 1,000 steps", "million", "thousandsteps")
        cloud.clear_updaters()
        num.clear_updaters()

        # "Do you see the pattern?"
        rows = VGroup()
        for n, d, r in (("100", "10", "\\sqrt{100}"), ("10,000", "100", "\\sqrt{10{,}000}"),
                        ("1,000,000", "1,000", "\\sqrt{1{,}000{,}000}")):
            a = Text(f"{n} flips", font_size=32, color=COIN_COLOR)
            b = Text(f"about {d} steps", font_size=32, color=theme.TEXT)
            eq = MathTex("=" + r, font_size=40, color=theme.CRITICAL_LINE)
            rows.add(VGroup(a, b, eq))
        for i, r_ in enumerate(rows):
            y = 0.9 - 1.0 * i
            r_[0].move_to([-3.3, y, 0], aligned_edge=RIGHT)
            r_[1].move_to([-2.3, y, 0], aligned_edge=LEFT)
            r_[2].move_to([1.5, y, 0], aligned_edge=LEFT)
        arrows = VGroup(*[Text("→", font_size=32, color=theme.MUTED).move_to([-2.8, r_[1].get_y(), 0])
                          for r_ in rows])
        self.at("pattern", FadeOut(VGroup(cloud, m3, count)), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(VGroup(r_[0], r_[1], a), shift=UP * 0.1)
                                for r_, a in zip(rows, arrows)], lag_ratio=0.35), run_time=1.4)
        # "The typical distance is the square root of the number of flips."
        title = MathTex(r"\text{typical distance} = \sqrt{\text{number of flips}}", font_size=40,
                        color=theme.TEXT).move_to([-0.8, theme.TITLE_Y, 0])
        self.at("sqrt", FadeIn(title, shift=DOWN * 0.1),
                LaggedStart(*[FadeIn(r_[2], shift=LEFT * 0.1) for r_ in rows], lag_ratio=0.4),
                run_time=1.5)
        for r_ in rows:
            self.play(Indicate(r_[2], color=theme.CRITICAL_LINE, scale_factor=1.08), run_time=1.1)
        self.play(Indicate(title, color=theme.TEXT, scale_factor=1.04), run_time=max(0.3, min(
            1.2, self.cue("drifts") - self.now - 0.05)))
        # "drifts away from the middle like a square root": many walks fan out
        # over 10,000 flips, hugging the +-sqrt(flips) curves.
        fan = coin_fan()
        self.at("drifts", FadeOut(VGroup(rows, arrows)), FadeIn(fan[0]), run_time=0.5)
        self.play(LaggedStart(*[Create(p) for p in fan[1]], lag_ratio=0.04), rate_func=linear,
                  run_time=1.6)
        self.play(Create(fan[2]), FadeIn(fan[3]), run_time=0.8)
        # "Not faster."
        self.at("faster", Indicate(fan[2], color=theme.TEXT, scale_factor=1.0),
                Indicate(fan[3], color=theme.CRITICAL_LINE, scale_factor=1.15), run_time=1.0)
        self.play(FadeOut(title), run_time=max(0.3, self.remaining()))
        self.record_anchor("coin_fan", VGroup(coin_fan(), corner_plot()), "end")
        self.finish()


# --- ch3_sqrt -------------------------------------------------------------------
class Ch3Sqrt(SyncedScene):
    scene_id = "ch3_sqrt"

    def construct(self):
        fan, corner = coin_fan(), corner_plot()
        self.add(fan, corner)
        self.record_anchor("coin_fan", VGroup(coin_fan(), corner_plot()), "start")
        self.wait_until(0.3)
        self.play(Indicate(fan[2], color=theme.TEXT, scale_factor=1.0), run_time=0.8)
        # "Now here is a remarkable fact.": the error comes back to the middle.
        ev = error_view()
        self.at("remarkable", FadeOut(fan), run_time=0.5)
        self.play(ReplacementTransform(corner[0], ev), FadeOut(corner[1:]), run_time=1.2)
        self.play(Indicate(ev[2], color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        # "The Riemann hypothesis, the statement worth a million dollars"
        h1 = headline("the Riemann hypothesis says:", color=theme.CRITICAL_LINE, size=36)
        prize = Text("$1,000,000", font_size=28, color=theme.PRIME)
        prize.next_to(h1, RIGHT, buff=0.4)
        self.at("worth", FadeIn(h1, shift=DOWN * 0.1), FadeIn(prize, scale=0.8), run_time=0.6)
        bead = Dot(ev[2].get_start(), radius=0.08, color=theme.TEXT)
        self.play(FadeIn(bead, scale=0.5), run_time=0.3)
        self.play(MoveAlongPath(bead, ev[2].copy()), rate_func=linear,
                  run_time=self.cue("grows") - self.now - 0.35)
        # The bead leaves before the view widens (it used to drift across the zoom).
        self.play(FadeOut(bead, scale=0.5), run_time=0.3)
        # "the error grows like a square root": widen the view, draw the boundary.
        h2 = MathTex(r"\text{the error grows like } \sqrt{x}", font_size=44,
                     color=theme.TEXT).move_to(UP * theme.TITLE_Y)
        z = ValueTracker(0.0)
        fr = always_redraw(lambda: zoom_frame(
            -np.exp(np.log(B_ERR) * (1 - z.get_value()) + np.log(B_BAND) * z.get_value()),
            np.exp(np.log(B_ERR) * (1 - z.get_value()) + np.log(B_BAND) * z.get_value()),
            theme.HIGHLIGHT))
        self.remove(ev)
        self.add(fr)
        t0 = self.cue("grows")
        self.at("grows", *swap(VGroup(h1, prize), h2), z.animate(rate_func=smooth).set_value(1.0),
                run_time=1.4)
        fr.clear_updaters()
        self.remove(fr)
        ev = error_view(B_BAND)
        self.add(ev)
        bd = band(ev[0])
        self.play(Create(bd[1]), run_time=1.4)
        self.motion_window("widen_and_band", t0, self.now)
        # "More precisely, like the square root of x, times a logarithm."
        h3 = MathTex(r"\text{the error grows like } \sqrt{x} \times \log x", font_size=44,
                     color=theme.TEXT).move_to(UP * theme.TITLE_Y)
        blab = MathTex(r"\sqrt{x}\times\log x", font_size=34, color=theme.CRITICAL_LINE)
        blab.move_to(ev[0].c2p(7.2e7, 4300))
        self.at("precisely", *swap(h2, h3), FadeIn(blab, shift=UP * 0.1), run_time=0.8)
        self.play(Indicate(bd[1], color=theme.TEXT, scale_factor=1.0), run_time=1.2)
        self.play(FadeIn(bd[0]), run_time=1.0)
        self.play(Indicate(ev[2], color=theme.TEXT, scale_factor=1.0), run_time=1.2)
        # "It's not quite the same as the coin flips, but it's close enough."
        mini = coin("H", r=0.22)
        note = Text("much like the coin flips", font_size=24, color=COIN_COLOR)
        badge = VGroup(mini, note).arrange(RIGHT, buff=0.2).move_to(ev[0].c2p(2.2e7, -6300))
        self.at("close", FadeIn(badge, shift=UP * 0.1), run_time=0.6)
        self.play(Indicate(badge, color=theme.HIGHLIGHT), run_time=1.0)
        self.play(FadeOut(VGroup(badge, blab, h3)), run_time=max(0.3, self.remaining()))
        self.record_anchor("error_band", error_band(), "end")
        self.finish()


# --- ch3_meaning ----------------------------------------------------------------
LEFT_COL, RIGHT_COL = np.array([-3.45, -0.3, 0]), np.array([3.45, -0.3, 0])


def clumped(xs):
    """Illustration only: the same number of dots squeezed into three clumps."""
    centers = (12, 31, 50)
    groups = np.array_split(np.arange(len(xs)), 3)
    out = np.zeros(len(xs))
    for c, g in zip(centers, groups):
        out[g] = c + 0.9 * (np.arange(len(g)) - (len(g) - 1) / 2)
    return out


class Ch3Meaning(SyncedScene):
    scene_id = "ch3_meaning"

    def construct(self):
        eb = error_band()
        self.add(eb)
        self.record_anchor("error_band", error_band(), "start")
        # Two columns: coin flips | primes.
        small = eb.copy().scale(0.47).move_to(RIGHT_COL)
        fan = coin_fan().scale_to_fit_width(small.width).move_to(LEFT_COL)
        t_l = Text("coin flips", font_size=30, color=COIN_COLOR).move_to([LEFT_COL[0], 1.6, 0])
        t_r = Text("primes", font_size=30, color=theme.PRIME).move_to([RIGHT_COL[0], 1.6, 0])
        # At half size the tick numbers would be unreadable on a phone: the small
        # plots show shape only (the numbers come back with the full-size plot).
        for m in (fan[0].y_axis.labels, fan[0].xl, fan[0].submobjects[-1]):
            m.set_opacity(0)
        eb.generate_target()
        eb.target[0][0].y_axis.labels.set_opacity(0)
        eb.target[0][0].xl.set_opacity(0)
        eb.target.scale(0.47).move_to(RIGHT_COL)
        self.wait_until(0.3)
        self.play(MoveToTarget(eb), FadeIn(fan, shift=RIGHT * 0.2),
                  FadeIn(t_l), FadeIn(t_r), run_time=1.3)
        self.play(Indicate(t_r, color=theme.PRIME, scale_factor=1.08), run_time=0.9)
        # "The primes are not random."
        s_l = Text("random", font_size=22, color=theme.MUTED).next_to(t_l, DOWN, buff=0.08)
        s_r = Text("not random", font_size=22, color=theme.MUTED).next_to(t_r, DOWN, buff=0.08)
        rng = np.random.default_rng(3)
        faces = rng.choice(["H", "T"], 14)
        coins_row = VGroup(*[coin(str(f), r=0.15) for f in faces]).arrange(RIGHT, buff=0.12)
        coins_row.move_to([LEFT_COL[0], -2.3, 0])
        self.at("notrandom", FadeIn(s_l), FadeIn(s_r), LaggedStart(
            *[FadeIn(cc, scale=0.6) for cc in coins_row], lag_ratio=0.15), run_time=1.1)
        # "They are completely determined.": the primes up to 60, always the same.
        nl = Line([RIGHT_COL[0] - 2.8, -2.45, 0], [RIGHT_COL[0] + 2.8, -2.45, 0], color=theme.MUTED,
                  stroke_width=theme.THIN_STROKE)
        ps = [p for p in PRIMES if p <= 60]
        px = lambda v: nl.get_start()[0] + 5.6 * v / 60  # noqa: E731
        dots = VGroup(*[Dot([px(p), -2.45, 0], radius=0.06, color=theme.PRIME) for p in ps])
        h1 = headline("every prime is completely determined", size=34)
        self.at("determined", FadeIn(h1, shift=DOWN * 0.1), Create(nl), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.2), run_time=2.2)
        self.play(Indicate(dots, color=theme.PRIME, scale_factor=1.3), run_time=0.9)
        # "...they stray from Gauss's prediction no more than random coin flips stray."
        h2 = headline("they stray from Gauss's curve...", size=34)
        self.at("stray", *swap(h1, h2), Indicate(eb[0][2], color=theme.TEXT, scale_factor=1.0),
                run_time=1.2)
        h3 = headline("...no more than coin flips stray from the middle", size=34)
        self.at("coins", *swap(h2, h3), Indicate(fan[1], color=theme.TEXT, scale_factor=1.0),
                run_time=1.2)
        self.play(Indicate(fan[2], color=theme.TEXT, scale_factor=1.0),
                  Indicate(eb[1][1], color=theme.TEXT, scale_factor=1.0), run_time=1.4)
        # "No hidden conspiracy": an imagined error that breaks out (ruled out).
        ax = eb[0][0]
        bxs = np.linspace(0, X_HI, 300)
        bad = VMobject(color=theme.ZERO, stroke_width=3)
        bad.set_points_smoothly([ax.c2p(x, max(-7900, -12000 * (x / X_HI) ** 0.5
                                                + 900 * np.sin(x / 4e6))) for x in bxs])
        bad_lab = Text("what the Riemann hypothesis rules out (imagined)", font_size=18,
                       color=theme.ZERO).move_to([RIGHT_COL[0], -1.8, 0])
        self.at("conspiracy", Create(bad), FadeIn(bad_lab), run_time=1.2)
        self.play(Indicate(bad, color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        # "no surprising clumps": the dots bunch up (imagined), then return.
        cx = clumped(np.array(ps, float))
        self.at("clumps", *[d.animate.move_to([px(x), -2.45, 0]).set_color(theme.ZERO)
                            for d, x in zip(dots, cx)], run_time=0.9)
        # "The primes are as evenly spread as they could possibly be."
        h4 = headline("as evenly spread as they could possibly be", size=34)
        self.at("evenly", *swap(h3, h4), FadeOut(bad), FadeOut(bad_lab),
                *[d.animate.move_to([px(p), -2.45, 0]).set_color(theme.PRIME) for d, p in zip(dots, ps)],
                run_time=0.9)
        self.play(FadeOut(VGroup(fan, t_l, t_r, s_l, s_r, coins_row, nl, dots)), run_time=0.6)
        self.play(ReplacementTransform(eb, error_band()), run_time=1.2)
        self.play(FadeOut(h4), run_time=max(0.3, self.remaining()))
        self.record_anchor("error_band", error_band(), "end")
        self.finish()


# --- ch3_check ------------------------------------------------------------------
def warning_sign():
    tri = Triangle(color=theme.HIGHLIGHT, stroke_width=3).scale(0.22)
    bang = Text("!", font_size=24, color=theme.HIGHLIGHT).move_to(tri.get_center() + DOWN * 0.03)
    return VGroup(tri, bang)


class Ch3Check(SyncedScene):
    scene_id = "ch3_check"

    def construct(self):
        eb = error_band()
        self.add(eb)
        self.record_anchor("error_band", error_band(), "start")
        ev, bd = eb
        ax, zero, tr = ev
        # "Let's test it."
        h1 = headline("the test: up to 100 million", size=34)
        self.at("test", FadeIn(h1, shift=DOWN * 0.1), FadeOut(tr), FadeOut(bd), run_time=0.6)
        # "Here's the error"
        self.at("theerror", Create(tr), rate_func=linear, run_time=1.4)
        # "and here is the boundary the Riemann hypothesis predicts."
        blab = Text("Riemann hypothesis boundary", font_size=22, color=theme.CRITICAL_LINE)
        blab.move_to([0, 2.3, 0]).align_to(ax.c2p(X_HI, 0), RIGHT)
        self.at("boundary", Create(bd[1]), FadeIn(bd[0]), FadeIn(blab), run_time=1.4)
        self.play(Indicate(tr, color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        # "Up to a hundred million, the error stays inside."
        bead = Dot(tr.get_start(), radius=0.08, color=theme.TEXT)
        ok = Text("inside  ✓", font_size=26, color=theme.CURVE_2).move_to(ax.c2p(8.6e7, -3000))
        # A live readout of how far the check has got, driven by the bead itself.
        left_x = ax.c2p(0, 0)[0]

        def checked():
            n = max(0.0, ax.p2c(bead.get_center())[0]) / 1e6
            return Text(f"checked up to {int(round(n))} million", font_size=22,
                        color=theme.TEXT).move_to([0, 2.3, 0]).align_to([left_x, 0, 0], LEFT)
        reach = always_redraw(checked)
        self.at("hundredmillion", FadeIn(bead, scale=0.5), FadeIn(reach), run_time=0.2)
        self.play(MoveAlongPath(bead, tr.copy()), rate_func=linear, run_time=2.0)
        reach.clear_updaters()
        self.play(FadeIn(ok, shift=UP * 0.1), FadeOut(bead), run_time=0.5)
        # "That is numerical evidence, not a proof."
        tag = Text("numerical evidence", font_size=24, color=theme.TEXT)
        frame = RoundedRectangle(corner_radius=0.08, width=tag.width + 0.4, height=tag.height + 0.3,
                                 color=theme.TEXT, stroke_width=2)
        badge = VGroup(frame, tag).move_to([-3.9, 1.65, 0])
        nap = Text("not a proof", font_size=22, color=theme.ZERO).next_to(badge, DOWN, buff=0.15)
        self.at("evidence", FadeIn(badge, scale=0.9), run_time=0.6)
        self.play(FadeIn(nap, shift=UP * 0.08), run_time=0.6)
        # "Numbers can fool you, and in number theory they famously have."
        warn = VGroup(warning_sign(), Text("numbers can fool you", font_size=22, color=theme.HIGHLIGHT))
        warn.arrange(RIGHT, buff=0.15).next_to(badge, RIGHT, buff=0.4)
        self.at("fool", FadeIn(warn, shift=LEFT * 0.1), run_time=0.6)
        for _ in range(2):
            self.play(Indicate(warn[0], color=theme.HIGHLIGHT, scale_factor=1.3), run_time=1.0)
        self.play(Indicate(badge, color=theme.TEXT, scale_factor=1.05), run_time=1.0)
        # "So we need to understand why this boundary should hold."
        h2 = headline("why should the boundary hold?", size=34)
        self.at("why", *swap(h1, h2), FadeOut(VGroup(badge, nap, warn, ok, reach)), run_time=0.8)
        self.play(Indicate(bd[1], color=theme.TEXT, scale_factor=1.0), run_time=1.4)
        self.play(Indicate(blab, color=theme.CRITICAL_LINE, scale_factor=1.06), run_time=1.0)
        self.play(Indicate(bd[1], color=theme.TEXT, scale_factor=1.0),
                  run_time=max(0.3, self.cue("function") - self.now - 0.05))
        # "we need to meet Riemann's strange function"
        veil = dim_veil(0.9)
        zeta = MathTex(r"\zeta", font_size=180, color=theme.CRITICAL_LINE).move_to(UP * 0.7)
        zcap = Text("Riemann's zeta function", font_size=32, color=theme.TEXT).next_to(zeta, DOWN, buff=0.3)
        self.at("function", FadeIn(veil), FadeOut(h2), FadeOut(blab), FadeIn(zeta, scale=0.6),
                run_time=1.0)
        self.play(FadeIn(zcap, shift=UP * 0.1), run_time=0.6)
        self.play(Indicate(zeta, color=theme.HIGHLIGHT), run_time=1.6)
        self.play(Indicate(zcap, color=theme.TEXT, scale_factor=1.05), run_time=1.0)
        self.play(Indicate(zeta, color=theme.CRITICAL_LINE, scale_factor=1.1),
                  run_time=max(0.3, min(1.4, self.cue("euler") - self.now - 0.3)))
        # "... a much older idea, from the mathematician Leonhard Euler."
        # His name card (with the owner's portrait once it is in the work
        # folder) stays up: the chapter 4 title card fades in from it.
        card = euler_card(height=2.3).move_to(UP * (theme.MAIN_Y + 0.1))
        name = card[-1][0] if len(card) > 1 else card[0][0]
        self.at("euler", FadeOut(VGroup(zeta, zcap), shift=UP * 0.3), FadeIn(card, shift=UP * 0.3),
                run_time=1.0)
        self.play(Indicate(name, color=theme.PRIME, scale_factor=1.06),
                  run_time=max(0.3, self.remaining()))
        self.finish()
