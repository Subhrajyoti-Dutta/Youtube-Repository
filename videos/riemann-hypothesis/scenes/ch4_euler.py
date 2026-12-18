"""Chapter 4: Euler's bridge.

Layout (VISUAL_STYLE.md "Layout"): the formula of the moment lives in the top
band (y about 2.4), the main picture in the middle, nothing below
theme.SAFE_BOTTOM (subtitles). Something always moves: no still stretch over
2.5 s. Every number on screen comes from data/euler.json (math/06_euler.py).

Scenes and the states they hand on (declared in video.toml):
  ch4_sums    -> harmonic_end()  the sum 1 + 1/2 + 1/3 + ... and Oresme's badge
  ch4_squares -> squares_end()   1 + 1/2^2 + ... and its value 1.645
  ch4_dial    -> dial_state(2)   the dial s, the bars 1/n^s and zeta(s)
  ch4_product -> product_end()   the same number from a product over primes
  ch4_why     -> why_end()       sum over numbers = product over primes
  ch4_bridge                     whole numbers <- zeta -> primes; the dial
                                 leaves its line for a plane (chapter 5)
"""
import numpy as np
from manim import (Mobject, Tex, DOWN, LEFT, PI, RIGHT, UP, ArcBetweenPoints, Arrow, Circle, Create,
                   CurvedArrow, DashedLine, Dot, FadeIn, FadeOut, GrowFromCenter, GrowFromEdge,
                   Indicate, LaggedStart, Line, MathTex, MoveAlongPath, Rectangle, ReplacementTransform,
                   RoundedRectangle, SurroundingRectangle, Text, TransformFromCopy, ValueTracker,
                   VGroup, VMobject, always_redraw, linear, smooth, there_and_back)

from anchors import data, euler_card, nice_step
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.components import round_values
from mathvid.synced import SyncedScene

E = data("euler")
H_SMALL = E["harmonic_small"]                  # 1 + ... + 1/n, n = 1..12
SQ = E["squares"]                              # 1 + ... + 1/n^2, n = 1..40
TARGET = E["pi2_over_6"]
ZS = np.array(E["zeta_grid"]["s"], float)
ZV = np.array(E["zeta_grid"]["value"], float)
PR = E["product"]["primes"]
PV = E["product"]["values"]
GAMMA = 0.5772156649015329

FORMULA_Y = 2.45
RY = -1.3                        # the ruler under the bars
BAR_H = 0.5
READ_POS = np.array([4.5, 0.35, 0])
SQ_READ = np.array([0.0, 0.3, 0])    # ch4_squares: the target label owns the right side
ACCENT = theme.CRITICAL_LINE     # the dial s, everywhere in this chapter


def swap(old, new):
    """One label leaves, then the next arrives (never both half visible)."""
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


def harmonic(n):
    """1 + 1/2 + ... + 1/n (exact table up to 12, then ln n + gamma + 1/2n)."""
    if n <= 12:
        i = int(np.floor(n))
        if i < 1:
            return float(n)
        lo = H_SMALL[i - 1]
        hi = H_SMALL[min(i, 11)]
        return lo + (hi - lo) * (n - i)
    return float(np.log(n) + GAMMA + 1 / (2 * n))


def zeta_at(s):
    return float(np.interp(s, ZS, ZV))


def fmt(v):
    return f"{v:g}" if abs(v - round(v)) > 1e-9 else f"{int(round(v))}"


# --- shared pieces -------------------------------------------------------------
def ruler(lo, hi, step=None, y=RY, x0=-6.0, x1=6.0):
    """A number line from lo to hi. Ticks and numbers come from one list."""
    step = step or nice_step(hi - lo)
    X = lambda v: x0 + (v - lo) / (hi - lo) * (x1 - x0)  # noqa: E731
    line = Line([x0, y, 0], [x1, y, 0], color=theme.MUTED, stroke_width=theme.THIN_STROKE)
    vals = round_values(lo, hi, step, include_lo=True)
    ticks = VGroup(*[Line([X(v), y - 0.08, 0], [X(v), y + 0.08, 0], color=theme.MUTED,
                          stroke_width=theme.THIN_STROKE) for v in vals])
    labs = VGroup(*[Text(fmt(v), font_size=20, color=theme.MUTED).move_to([X(v), y - 0.33, 0])
                    for v in vals])
    g = VGroup(line, ticks, labs)
    g.X = X
    return g


def term_bars(widths, X, y=RY, start=0.0):
    """Bars end to end along the ruler, one per term (alternating shades)."""
    out = VGroup()
    cum = start
    for i, w in enumerate(widths):
        r = Rectangle(width=max(1e-3, X(cum + w) - X(cum)), height=BAR_H, stroke_width=1.2,
                      stroke_color=theme.BACKGROUND, fill_color=theme.PRIME,
                      fill_opacity=0.9 if i % 2 == 0 else 0.55)
        r.move_to([(X(cum) + X(cum + w)) / 2, y + 0.02 + BAR_H / 2, 0])
        out.add(r)
        cum += w
    return out


def readout(v, label="running total", color=None, pos=READ_POS):
    val = v if isinstance(v, str) else f"{v:.3f}"
    lab = (MathTex(r"\zeta(s)", font_size=30, color=theme.MUTED) if label == "ζ(s)"
           else Text(label, font_size=24, color=theme.MUTED))
    num = Text(val, font_size=44, color=color or theme.PRIME)
    return VGroup(lab, num).arrange(DOWN, buff=0.14).move_to(pos)


def series(kind="harmonic", size=56):
    """1 + 1/2 + 1/3 + 1/4 + ... with the power shown as `kind`:
    harmonic (none), squares (2) or dial (s, in the accent colour)."""
    pw = {"harmonic": "", "squares": "^{2}", "dial": "^{s}"}[kind]
    parts = ["1", "+", rf"\frac{{1}}{{2{pw}}}", "+", rf"\frac{{1}}{{3{pw}}}", "+",
             rf"\frac{{1}}{{4{pw}}}", "+", r"\cdots"]
    m = MathTex(*parts, font_size=size, color=theme.TEXT)
    if kind == "dial":
        for k in (2, 4, 6):
            m[k][-1].set_color(ACCENT)
    return m.move_to(UP * FORMULA_Y)


def oresme_badge():
    a = Text("known since the Middle Ages", font_size=26, color=theme.TEXT)
    b = Text("Nicole Oresme, about 1350", font_size=20, color=theme.MUTED)
    return VGroup(a, b).arrange(DOWN, buff=0.1).move_to(UP * 1.25)


def harmonic_end():
    """ch4_sums -> ch4_squares."""
    return VGroup(series("harmonic"), oresme_badge())


def squares_end():
    """ch4_squares -> ch4_dial: the series with squares and its value."""
    return VGroup(series("squares"), readout(TARGET, "the sum", pos=SQ_READ))


# The dial: s on a short track (left), the terms 1/n^s as bars (right).
TRACK = (-6.2, -1.2, -1.75)       # x0, x1, y
S_LO, S_HI = 0.5, 4.5


def dial_x(s):
    return TRACK[0] + (s - S_LO) / (S_HI - S_LO) * (TRACK[1] - TRACK[0])


def dial_track():
    x0, x1, y = TRACK
    line = Line([x0, y, 0], [x1, y, 0], color=theme.MUTED, stroke_width=3)
    vals = [1, 2, 3, 4]
    ticks = VGroup(*[Line([dial_x(v), y - 0.09, 0], [dial_x(v), y + 0.09, 0], color=theme.MUTED,
                          stroke_width=theme.THIN_STROKE) for v in vals])
    labs = VGroup(*[MathTex(str(v), font_size=28, color=theme.MUTED).move_to([dial_x(v), y - 0.36, 0])
                    for v in vals])
    cap = Text("the dial", font_size=22, color=theme.MUTED).move_to([(x0 + x1) / 2, y + 1.55, 0])
    return VGroup(line, ticks, labs, cap)


def dial_knob(s):
    y = TRACK[2]
    k = Dot([dial_x(s), y, 0], radius=0.15, color=ACCENT)
    lab = MathTex(rf"s = {s:.1f}", font_size=34, color=ACCENT).move_to([dial_x(s), y + 0.62, 0])
    return VGroup(k, lab)


BARS_X0, BARS_X1, BARS_Y, BARS_H = 0.4, 6.4, -2.0, 2.3


def dial_bars(s):
    """1/n^s for n = 1..12 as columns, n under each one."""
    n = np.arange(1, 13)
    w = (BARS_X1 - BARS_X0) / 12
    out = VGroup()
    for i, v in zip(n, 1.0 / n ** s):
        r = Rectangle(width=w * 0.72, height=max(1e-3, BARS_H * v), stroke_width=0,
                      fill_color=theme.PRIME, fill_opacity=0.85)
        r.move_to([BARS_X0 + w * (i - 0.5), BARS_Y + r.height / 2, 0])
        out.add(r)
    base = Line([BARS_X0, BARS_Y, 0], [BARS_X1, BARS_Y, 0], color=theme.MUTED,
                stroke_width=theme.THIN_STROKE)
    labs = VGroup(*[MathTex(str(i), font_size=22, color=theme.MUTED)
                    .move_to([BARS_X0 + w * (i - 0.5), BARS_Y - 0.25, 0]) for i in n])
    return VGroup(base, out, labs)


DIAL_READ = np.array([3.4, 1.15, 0])


def dial_readout(s, label="the sum"):
    if s < 1.05:
        return readout("grows forever", label, theme.ZERO, DIAL_READ)
    return readout(zeta_at(s), label, None, DIAL_READ)


def zeta_lhs():
    return MathTex(r"\zeta(s) =", font_size=56, color=ACCENT)


def zeta_formula():
    f = series("dial")
    g = VGroup(zeta_lhs(), f).arrange(RIGHT, buff=0.25).move_to(UP * FORMULA_Y)
    return g


def dial_state(s=2.0, named=True):
    """ch4_dial -> ch4_product: zeta(s) = 1 + 1/2^s + ..., the dial at s, the bars."""
    lab = "ζ(s)" if named else "the sum"
    return VGroup(zeta_formula() if named else series("dial"), dial_track(), dial_knob(s),
                  dial_bars(s), dial_readout(s, lab))


# Product: the climb towards pi^2/6 on a zoomed track.
P_LO, P_HI = 1.0, 1.7
P_Y = -1.9


def p_ruler():
    return ruler(P_LO, P_HI, 0.1, y=P_Y, x0=-5.6, x1=5.6)


def p_target(r):
    x = r.X(TARGET)
    line = DashedLine([x, P_Y - 0.05, 0], [x, P_Y + 1.0, 0], dash_length=0.08,
                      color=theme.CURVE, stroke_width=2.5)
    # The label sits beside the top of the line, clear of the climbing marker's number.
    lab = MathTex("1.645", font_size=28, color=theme.CURVE).next_to(line.get_top(), RIGHT, buff=0.1)
    return VGroup(line, lab)


def climb_rate(t):
    """Monotone, starts and ends gently, no spike: the product's climb."""
    return 1 - (1 - smooth(t)) ** 1.6


def p_marker(r, v):
    x = r.X(v)
    d = Dot([x, P_Y, 0], radius=0.11, color=theme.PRIME)
    # Near the target the number slides left of its dot, clear of the dashed 1.645 line.
    t = MathTex(f"{v:.4f}", font_size=30, color=theme.PRIME).move_to(
        [x - 0.55 * float(np.clip((v - 1.56) / 0.06, 0, 1)), P_Y + 0.45, 0])
    return VGroup(d, t)


def sum_row():
    """zeta(2) = 1 + 1/2^2 + 1/3^2 + ... = 1.645 (the top line from ch4_product on)."""
    m = MathTex(r"\zeta(2)", "=", r"1 + \frac{1}{2^2} + \frac{1}{3^2} + \frac{1}{4^2} + \cdots",
                font_size=42, color=theme.TEXT)
    m[0].set_color(ACCENT)
    return m


def factor(p):
    return MathTex(rf"\frac{{1}}{{1 - \frac{{1}}{{{p}^2}}}}", font_size=40, color=theme.TEXT)


def product_row(n=4):
    """zeta(2) = (factor for 2) x (for 3) x ... x ..."""
    items = [MathTex(r"\zeta(2)", font_size=42, color=ACCENT), MathTex("=", font_size=42)]
    for i, p in enumerate(PR[:n]):
        if i:
            items.append(MathTex(r"\times", font_size=36, color=theme.MUTED))
        items.append(factor(p))
    items += [MathTex(r"\times", font_size=36, color=theme.MUTED), MathTex(r"\cdots", font_size=42)]
    return VGroup(*items).arrange(RIGHT, buff=0.18)


def top_rows():
    s = sum_row().move_to(UP * 2.55)
    p = product_row().move_to(UP * 1.2)
    return s, p


def prime_chips():
    """The primes 2 ... 19 and an ellipsis, under the product (they stay on screen)."""
    chips = VGroup(*[MathTex(str(p), font_size=42, color=theme.PRIME) for p in PR[:8]],
                   Text("…", font_size=34, color=theme.PRIME)).arrange(RIGHT, buff=0.5)
    chips.move_to(DOWN * 0.15)
    cap = Text("the primes", font_size=22, color=theme.MUTED).next_to(chips, DOWN, buff=0.2)
    return chips, cap


def product_end():
    """ch4_product -> ch4_why."""
    s, p = top_rows()
    r = p_ruler()
    return VGroup(s, p, r, p_target(r), p_marker(r, PV[-1]), VGroup(*prime_chips()))


def why_end():
    """ch4_why -> ch4_bridge: sum over numbers = product over primes."""
    s = sum_row().move_to(UP * 1.0)
    eq = MathTex("=", font_size=60, color=theme.TEXT).rotate(PI / 2).move_to(UP * 0.15)
    p = product_row().move_to(DOWN * 0.7)
    return VGroup(s, eq, p)


class Ch4Scene(SyncedScene):
    def fill(self, cue, *mobs, color=None, m=0.05, scale=1.04):
        """Keep the picture alive until a cue: gentle glows on `mobs`."""
        t = self.cue(cue) - self.now - m
        if t < 0.25:
            return
        n = max(1, int(np.ceil(t / 1.6)))
        for _ in range(n):
            self.play(*[Indicate(x, color=color or theme.TEXT, scale_factor=max(scale, 1.06)) for x in mobs],
                      run_time=t / n)


# --- ch4_sums ------------------------------------------------------------------
class Ch4Sums(Ch4Scene):
    scene_id = "ch4_sums"

    def construct(self):
        r0 = ruler(0, 4, 1)
        self.add(r0)
        f = series("harmonic")
        # "One, plus a half, plus a third, plus a quarter, and so on forever."
        widths = [1 / k for k in range(1, 13)]
        bars = term_bars(widths, r0.X)
        rd = readout(1.0)
        self.fill("one", r0, color=theme.MUTED, m=0.1)
        self.at("one", FadeIn(f[0], shift=DOWN * 0.1), GrowFromEdge(bars[0], LEFT), FadeIn(rd),
                run_time=0.6)
        for i, cue in enumerate(("half", "third", "quarter")):
            new = readout(H_SMALL[i + 1])
            self.at(cue, FadeIn(f[2 * i + 1]), FadeIn(f[2 * i + 2], shift=DOWN * 0.1),
                    GrowFromEdge(bars[i + 1], LEFT), ReplacementTransform(rd, new), run_time=0.6)
            rd = new
        new = readout(H_SMALL[11])
        self.at("forever", FadeIn(f[7]), FadeIn(f[8], shift=LEFT * 0.1),
                LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars[4:]], lag_ratio=0.25),
                ReplacementTransform(rd, new), run_time=1.3)
        rd = new
        # "Does this sum settle down to some number, or does it grow forever?"
        q1 = Text("settles on a number?", font_size=30, color=theme.TEXT).move_to([-3.4, 1.4, 0])
        q2 = Text("grows forever?", font_size=30, color=theme.TEXT).move_to([3.4, 1.4, 0])
        self.fill("settle", bars[-4:], color=theme.HIGHLIGHT, scale=1.0)
        self.at("settle", FadeIn(q1, shift=UP * 0.1), run_time=0.6)
        self.fill("grow", q1)
        self.at("grow", FadeIn(q2, shift=UP * 0.1), run_time=0.6)
        self.fill("grows", q1, q2)
        # "It grows forever.": the bars merge into one, the ruler zooms out and
        # the number of terms runs to a billion while the total crawls.
        hi = ValueTracker(4.0)
        L = ValueTracker(np.log10(12))

        def X(v):
            return -6.0 + v / hi.get_value() * 12.0

        rul = always_redraw(lambda: ruler(0, hi.get_value(), nice_step(hi.get_value(), 6)))

        def bar():
            w = harmonic(10 ** L.get_value())
            b = Rectangle(width=X(w) - X(0), height=BAR_H, stroke_width=0, fill_color=theme.PRIME,
                          fill_opacity=0.85)
            return b.move_to([(X(0) + X(w)) / 2, RY + 0.02 + BAR_H / 2, 0])

        def count():
            n = int(round(10 ** L.get_value()))
            a = Text("terms:", font_size=24, color=theme.MUTED)
            b = Text(f"{n:,}", font_size=30, color=theme.TEXT)
            return VGroup(a, b).arrange(RIGHT, buff=0.15).move_to([-4.4, 0.35, 0])

        live_bar = always_redraw(bar)
        live_rd = always_redraw(lambda: readout(harmonic(10 ** L.get_value())))
        live_n = always_redraw(count)
        q2b = q2.copy().set_color(theme.HIGHLIGHT).move_to([0, 1.4, 0])   # the answer moves to the centre
        self.at("grows", FadeOut(q1, shift=DOWN * 0.1), ReplacementTransform(q2, q2b),
                FadeOut(bars), FadeIn(live_bar), FadeOut(rd), FadeIn(live_rd), FadeOut(r0),
                FadeIn(rul), FadeIn(live_n), run_time=0.6)
        t0 = self.now
        # The count reaches a million exactly as "very slowly" is said.
        self.play(hi.animate.set_value(24.0), L.animate(rate_func=linear).set_value(6.0),
                  run_time=self.cue("slowly") - self.now - 0.05)
        # "It grows very slowly": a million terms, and only about 14.
        note = Text("a million terms add up to only about 14", font_size=26, color=theme.TEXT)
        note.move_to(DOWN * 0.3)
        self.at("slowly", L.animate(rate_func=linear).set_value(6.4),
                FadeIn(note, rate_func=lambda t: smooth(min(1.0, 3 * t))),
                run_time=self.cue("never") - self.cue("slowly") - 0.05)
        # "but it never stops."
        # Below the ruler, clear of the running total.
        arrow = Arrow([3.4, RY - 0.85, 0], [6.6, RY - 0.85, 0], buff=0, color=theme.HIGHLIGHT,
                      stroke_width=4, max_tip_length_to_length_ratio=0.08)
        nev = Text("never stops", font_size=24, color=theme.HIGHLIGHT).next_to(arrow, LEFT, buff=0.2)
        self.at("never", L.animate(rate_func=linear).set_value(9.0), FadeOut(note),
                GrowFromEdge(arrow, LEFT), FadeIn(nev), run_time=2.0)
        self.motion_window("harmonic_billion", t0, self.now)
        self.fill("middle", arrow, color=theme.HIGHLIGHT, scale=1.08)
        # "That fact was known in the Middle Ages."
        badge = oresme_badge()
        self.at("middle", FadeOut(q2b), FadeIn(badge, shift=UP * 0.1), run_time=0.7)
        for m in (live_bar, live_rd, live_n, rul):
            m.clear_updaters()
        self.play(FadeOut(VGroup(live_bar, live_rd, live_n, rul, arrow, nev)),
                  Indicate(badge[0], color=theme.TEXT, scale_factor=1.04),
                  run_time=max(0.3, self.remaining()))
        self.record_anchor("harmonic_end", harmonic_end(), "end")
        self.finish()


# --- ch4_squares ---------------------------------------------------------------
class Ch4Squares(Ch4Scene):
    scene_id = "ch4_squares"

    def construct(self):
        start = harmonic_end()
        self.add(start)
        self.record_anchor("harmonic_end", harmonic_end(), "start")
        f, badge = start
        # "Now let's square every denominator."
        fs = series("squares")
        r = ruler(0, 2, 0.5)
        self.at("square", FadeOut(badge), ReplacementTransform(f, fs), run_time=1.0)
        for k in (2, 4, 6):
            fs[k][-1].set_color(ACCENT)
        self.play(Create(r), *[Indicate(fs[k][-1], color=ACCENT, scale_factor=1.4) for k in (2, 4, 6)],
                  run_time=1.0)
        # "One, plus one quarter, plus one ninth, plus one sixteenth."
        bars = term_bars([1 / k ** 2 for k in range(1, 41)], r.X)
        rd = readout(1.0, pos=SQ_READ)
        self.at("one", GrowFromEdge(bars[0], LEFT), FadeIn(rd), Indicate(fs[0], color=theme.PRIME),
                run_time=0.6)
        for i, cue in enumerate(("quarter", "ninth", "sixteenth")):
            new = readout(SQ[i + 1], pos=SQ_READ)
            self.at(cue, GrowFromEdge(bars[i + 1], LEFT), ReplacementTransform(rd, new),
                    Indicate(fs[2 * i + 2], color=theme.PRIME), run_time=0.6)
            rd = new
        self.fill("settles", bars[:4], color=theme.HIGHLIGHT, scale=1.0)
        # "This time, the sum does settle down."
        new = readout(SQ[-1], pos=SQ_READ)
        self.at("settles", LaggedStart(*[GrowFromEdge(b, LEFT) for b in bars[4:]], lag_ratio=0.15),
                ReplacementTransform(rd, new), run_time=1.4)
        rd = new
        # "It creeps towards about one point six four five."
        x = r.X(TARGET)
        target = DashedLine([x, RY - 0.05, 0], [x, RY + 1.25, 0], dash_length=0.08,
                            color=theme.CURVE, stroke_width=2.5)
        tlab = MathTex("1.645", font_size=34, color=theme.CURVE).next_to(target, UP, buff=0.1)
        rest = Rectangle(width=r.X(TARGET) - r.X(SQ[-1]), height=BAR_H, stroke_width=0,
                         fill_color=theme.PRIME, fill_opacity=0.3)
        rest.move_to([(r.X(TARGET) + r.X(SQ[-1])) / 2, RY + 0.02 + BAR_H / 2, 0])
        self.at("creeps", Create(target), run_time=0.6)
        self.play(GrowFromEdge(rest, LEFT), run_time=self.cue("value") - self.now - 0.05)
        new = readout(TARGET, pos=SQ_READ)
        self.at("value", FadeIn(tlab, shift=UP * 0.1), ReplacementTransform(rd, new), run_time=0.6)
        rd = new
        self.fill("nobody", tlab, color=theme.CURVE)
        # "For years, nobody could tell what that number was."
        q = Text("?", font_size=56, color=theme.HIGHLIGHT).next_to(tlab, RIGHT, buff=0.15)
        what = Text("what number is this?", font_size=30, color=theme.TEXT).move_to(UP * 1.6)
        self.at("nobody", FadeIn(q, scale=0.6), FadeIn(what, shift=UP * 0.1), run_time=0.6)
        self.fill("year", q, color=theme.HIGHLIGHT, scale=1.25)
        # "Then, in 1734, Euler found it."
        card = euler_card(height=1.5, name_size=26, date_size=18).move_to([-5.0, 0.55, 0])
        found = Text("1734: Euler finds it", font_size=30, color=theme.PRIME).move_to(UP * 1.6)
        self.at("year", FadeIn(card, shift=RIGHT * 0.2), *swap(what, found), run_time=0.8)
        self.fill("pi", found, color=theme.PRIME)
        # "It's pi squared, divided by six."
        pi6 = MathTex(r"\frac{\pi^2}{6}", font_size=48, color=theme.CURVE).next_to(target, UP, buff=0.12)
        self.at("pi", FadeOut(q, scale=0.6), ReplacementTransform(tlab, pi6), run_time=0.8)
        ring = Circle(color=theme.CURVE_2, stroke_width=3).surround(pi6, buffer_factor=1.25)
        eq = MathTex(r"= 1.6449\ldots", font_size=30, color=theme.MUTED).next_to(ring, RIGHT, buff=0.2)
        self.play(FadeIn(eq, shift=LEFT * 0.1), run_time=0.6)
        self.fill("circles", pi6, color=theme.CURVE, scale=1.08)
        # "Yes, the same pi as in circles": a circle draws itself around pi.
        self.at("circles", Create(ring), run_time=1.0)
        self.play(Indicate(ring, color=theme.HIGHLIGHT), run_time=1.2)
        self.fill("nocircles", ring, color=theme.CURVE_2, scale=1.0)
        # "... a sum that has no circles in it at all."
        self.at("nocircles", FadeOut(ring), Indicate(bars, color=theme.HIGHLIGHT, scale_factor=1.0),
                run_time=1.0)
        self.fill("theorem", fs, color=theme.TEXT)
        # "That's a theorem, and it made Euler famous."
        thm = VGroup(Text("THEOREM", font_size=30, color=theme.CURVE_2),
                     Text("Euler, 1734", font_size=20, color=theme.MUTED)).arrange(RIGHT, buff=0.25)
        thm.move_to(UP * 1.6)
        self.at("theorem", *swap(found, thm), run_time=0.8)
        self.fill("famous", thm[0], color=theme.CURVE_2)
        name = card[-1][0] if len(card) > 1 else card[0][0]
        self.at("famous", Indicate(name, color=theme.PRIME, scale_factor=1.08), run_time=0.8)
        end = readout(TARGET, "the sum", pos=SQ_READ)
        self.play(FadeOut(VGroup(bars, rest, r, target, pi6, eq, thm)), FadeOut(card),
                  ReplacementTransform(rd, end), run_time=max(0.3, self.remaining()))
        self.record_anchor("squares_end", squares_end(), "end")
        self.finish()


# --- ch4_dial ------------------------------------------------------------------
class Ch4Dial(Ch4Scene):
    scene_id = "ch4_dial"

    def construct(self):
        start = squares_end()
        self.add(start)
        self.record_anchor("squares_end", squares_end(), "start")
        fs, rd = start
        self.wait_until(0.4)
        self.play(Indicate(VGroup(*[fs[k][-1] for k in (2, 4, 6)]), color=ACCENT, scale_factor=1.3),
                  run_time=self.cue("dial") - self.now - 0.05)
        # "Let's turn the power into a dial, and call it s."
        s = ValueTracker(2.0)
        fd = series("dial")
        track = dial_track()
        knob = always_redraw(lambda: dial_knob(s.get_value()))
        bars = always_redraw(lambda: dial_bars(s.get_value()))
        live = always_redraw(lambda: dial_readout(s.get_value()))
        # The exponent 2 lifts off and becomes the dial.
        self.at("dial", ReplacementTransform(fs, fd), FadeIn(track), FadeIn(knob, scale=0.6),
                FadeOut(rd), FadeIn(live), FadeIn(bars, shift=UP * 0.2), run_time=1.0)
        self.fill("s", knob, color=ACCENT, scale=1.1)
        self.at("s", *[Indicate(fd[k][-1], color=ACCENT, scale_factor=1.6) for k in (2, 4, 6)],
                run_time=0.9)
        self.fill("two", fd, color=theme.TEXT)
        # "When s is two, we square the denominators."
        self.at("two", Indicate(knob, color=ACCENT, scale_factor=1.15), run_time=0.8)
        self.fill("three", live, color=theme.PRIME)
        # "When s is three, we cube them."
        t0 = self.now
        self.at("three", s.animate.set_value(3.0), run_time=1.3)
        self.fill("one", live, color=theme.PRIME)
        # "When s is one, we're back to the sum that grows forever."
        self.at("one", s.animate.set_value(1.0), run_time=1.5)
        self.fill("above", live, color=theme.ZERO)
        # "For every setting of the dial above one, the sum settles down."
        self.at("above", s.animate.set_value(4.0), run_time=3.2)
        self.play(s.animate.set_value(2.0), run_time=self.cue("gives") - self.now - 0.05)
        self.motion_window("dial_turns", t0, self.now)
        # "This machine, which takes a setting s and gives back the sum"
        arc = CurvedArrow(np.array([dial_x(2.0) + 0.4, TRACK[2] + 0.95, 0]),
                          DIAL_READ + LEFT * 1.3, angle=-0.8, color=theme.MUTED, stroke_width=2.5)
        self.at("gives", Create(arc), run_time=0.8)
        self.fill("zeta", arc, color=theme.TEXT, scale=1.0)
        # "... is the zeta function."
        for m in (knob, bars, live):
            m.clear_updaters()
        zf = zeta_formula()
        new_rd = dial_readout(2.0, "ζ(s)")
        self.at("zeta", ReplacementTransform(fd, zf[1]), FadeIn(zf[0], shift=RIGHT * 0.2),
                ReplacementTransform(live, new_rd), FadeOut(arc), run_time=0.9)
        self.play(Indicate(zf[0], color=ACCENT, scale_factor=1.1), run_time=max(0.3, self.remaining()))
        self.record_anchor("dial_at_2", dial_state(2.0), "end")
        self.finish()


# --- ch4_product ---------------------------------------------------------------
class Ch4Product(Ch4Scene):
    scene_id = "ch4_product"

    def construct(self):
        start = dial_state(2.0)
        self.add(start)
        self.record_anchor("dial_at_2", dial_state(2.0), "start")
        zf, track, knob, bars, rd = start
        self.wait_until(0.3)
        self.play(Indicate(knob, color=ACCENT, scale_factor=1.15), run_time=0.7)
        # "Now comes the magic.": the sum at s = 2 goes to the top.
        srow = sum_row().move_to(UP * 2.55)
        val = MathTex(r"= 1.645", font_size=42, color=theme.PRIME).next_to(srow, RIGHT, buff=0.2)
        top = VGroup(srow, val)
        top.move_to(UP * 2.55)
        self.at("magic", FadeOut(VGroup(track, knob, bars, rd)), ReplacementTransform(zf, srow),
                run_time=1.0)
        self.play(FadeIn(val, shift=LEFT * 0.1), run_time=0.6)
        self.fill("second", val, color=theme.PRIME)
        # "a second, completely different description"
        lhs = VGroup(MathTex(r"\zeta(2)", font_size=42, color=ACCENT), MathTex("=", font_size=42))
        lhs.arrange(RIGHT, buff=0.18)
        q = Text("?", font_size=48, color=theme.HIGHLIGHT)
        VGroup(lhs, q).arrange(RIGHT, buff=0.3).move_to(UP * 1.2)
        self.at("second", FadeIn(lhs, shift=DOWN * 0.1), FadeIn(q, scale=0.6), run_time=0.7)
        self.fill("primes", q, color=theme.HIGHLIGHT, scale=1.25)
        # "one that only uses primes."
        chips, cap = prime_chips()
        self.at("primes", LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in chips], lag_ratio=0.12),
                FadeIn(cap), run_time=1.2)
        r = p_ruler()
        tg = p_target(r)
        self.play(FadeIn(r), run_time=0.8)   # Create drew the whole line in one frame (snap)
        self.play(Create(tg[0]), FadeIn(tg[1]), run_time=0.7)
        self.fill("two", chips[:4], color=theme.PRIME, scale=1.1)
        # "Take the first prime, two, and build this little fraction from it ..."
        row = product_row(4).move_to(UP * 1.2)
        # row: [zeta(2), =, f2, x, f3, x, f5, x, f7, x, ...]
        marker = p_marker(r, 1.0)
        self.add(marker)
        nxt = p_marker(r, PV[0])
        self.at("two", FadeOut(q), ReplacementTransform(lhs, VGroup(row[0], row[1])),
                TransformFromCopy(chips[0], row[2]), ReplacementTransform(marker, nxt),
                run_time=0.9)
        marker = nxt
        # The new factor and the marker glow while "build this little fraction" is said.
        self.play(Indicate(row[2], color=theme.PRIME, scale_factor=1.12), run_time=1.0)
        self.fill("three", marker, row[2], color=theme.PRIME, scale=1.08)
        for i, cue in ((1, "three"), (2, "five"), (3, "seven")):
            nxt = p_marker(r, PV[i])
            gap = (self.cue("multiply") if cue == "seven" else self.cue(("three", "five", "seven")[i])) \
                - self.cue(cue)
            self.at(cue, FadeIn(row[2 * i + 1]), TransformFromCopy(chips[i], row[2 * i + 2]),
                    ReplacementTransform(marker, nxt), run_time=min(0.8, gap - 0.1))
            marker = nxt
        # "and multiply all those fractions together."
        # The primes stay: the ones not used yet wait, dimmed, until the product reaches them.
        self.at("multiply", FadeIn(row[9:]), chips[4:8].animate.set_opacity(0.4),
                Indicate(row[2:9], color=theme.TEXT, scale_factor=1.03), run_time=0.8)
        self.fill("watch", marker, color=theme.PRIME, scale=1.1)
        # "Watch the product. It climbs, and climbs ..."
        # One continuous, monotone climb (owner: no jumps): a tracker runs over the
        # value itself, from the product of four factors to the product of all 200,
        # slowing down as it approaches. The count of primes used and the lighting
        # of the waiting primes follow from the value, so nothing ever snaps.
        v = ValueTracker(PV[3])
        idx = np.arange(1, len(PV) + 1)

        def k_of(x):
            return float(np.interp(x, PV, idx))

        def mk():
            return p_marker(r, v.get_value())

        def used():
            n = int(np.searchsorted(PV, v.get_value() + 1e-12, side="right"))
            return Text(f"primes used: {max(n, 4)}", font_size=22, color=theme.MUTED).move_to([-4.2, P_Y + 1.0, 0])

        live = always_redraw(mk)
        cnt = always_redraw(used)
        self.remove(marker)
        self.add(live)
        t0 = self.now
        self.add(cnt)      # (a live text is added, never faded in: its letters change)

        def light(m):
            k = k_of(v.get_value())
            for j in range(4, 8):
                m[j].set_opacity(0.4 + 0.6 * float(np.clip((k - j) / 1.5, 0.0, 1.0)))

        driver = Mobject()                  # runs the updater every frame (chips are not one scene member)
        driver.add_updater(lambda _: light(chips))
        self.add(driver)
        self.at("watch", v.animate(rate_func=climb_rate).set_value(PV[-1]),
                Indicate(chips[8], color=theme.PRIME),
                run_time=self.cue("same") - self.cue("watch") - 0.05)
        driver.clear_updaters()
        self.remove(driver)
        self.motion_window("product_climb", t0, self.now)
        live.clear_updaters()
        cnt.clear_updaters()
        # "... towards the very same number, pi squared over six."
        self.at("same", Indicate(tg, color=theme.CURVE, scale_factor=1.1),
                Indicate(val, color=theme.PRIME, scale_factor=1.15), run_time=1.0)
        # "= 1.645" fades while the equation glides to the centre: one motion.
        self.play(FadeOut(val), FadeOut(cnt), srow.animate.move_to(UP * 2.55), run_time=0.8)
        self.play(Indicate(VGroup(srow, row), color=theme.TEXT, scale_factor=1.02),
                  run_time=max(0.3, self.remaining()))
        self.record_anchor("product_end", product_end(), "end")
        self.finish()


# --- ch4_why -------------------------------------------------------------------
class Ch4Why(Ch4Scene):
    scene_id = "ch4_why"

    def construct(self):
        start = product_end()
        self.add(start)
        self.record_anchor("product_end", product_end(), "start")
        srow, prow, r, tg, mk, primes = start
        # "Why on earth would that happen?"
        q = Text("why?", font_size=40, color=theme.HIGHLIGHT).move_to(DOWN * 0.3)
        self.at("why", FadeOut(VGroup(r, tg, mk, primes)), FadeIn(q, scale=0.7), run_time=0.8)
        self.fill("secretly", q, color=theme.HIGHLIGHT, scale=1.15)
        # "Each of these prime fractions secretly contains a whole sum of its own."
        u2 = MathTex(r"= 1 + \frac{1}{2^2} + \frac{1}{4^2} + \frac{1}{8^2} + \cdots", font_size=36,
                     color=theme.TEXT)
        u3 = MathTex(r"= 1 + \frac{1}{3^2} + \frac{1}{9^2} + \frac{1}{27^2} + \cdots", font_size=36,
                     color=theme.TEXT)
        f2, f3 = factor(2).scale(0.9), factor(3).scale(0.9)
        l2 = VGroup(f2, u2).arrange(RIGHT, buff=0.2).move_to([0, -0.35, 0])
        l3 = VGroup(f3, u3).arrange(RIGHT, buff=0.2).move_to([0, -1.65, 0])
        self.at("secretly", FadeOut(q), TransformFromCopy(prow[2], f2), FadeIn(u2, shift=LEFT * 0.2),
                run_time=1.0)
        self.play(TransformFromCopy(prow[4], f3), FadeIn(u3, shift=LEFT * 0.2), run_time=1.0)
        self.fill("multiply", u2, u3, color=theme.PRIME, scale=1.02)
        # "When you multiply them all out, every combination of primes appears
        # exactly once": a multiplication table of 1, 2, 4, 8 by 1, 3, 9.
        rows, cols = [1, 2, 4, 8], [1, 3, 9]
        cx, cy, dx, dy = -3.9, 0.1, 1.05, 0.56
        head_c = VGroup(*[MathTex(str(c), font_size=35, color=theme.PRIME).move_to([cx + dx * (j + 1), cy, 0])
                          for j, c in enumerate(cols)])
        head_r = VGroup(*[MathTex(str(a), font_size=35, color=theme.PRIME).move_to([cx, cy - dy * (i + 1), 0])
                          for i, a in enumerate(rows)])
        times = MathTex(r"\times", font_size=34, color=theme.MUTED).move_to([cx, cy, 0])
        cells = VGroup(*[MathTex(str(a * c), font_size=35, color=theme.TEXT)
                         .move_to([cx + dx * (j + 1), cy - dy * (i + 1), 0])
                         for i, a in enumerate(rows) for j, c in enumerate(cols)])
        grid = VGroup(Line([cx + dx * 0.5, cy + 0.3, 0], [cx + dx * 0.5, cy - dy * 4.5, 0]),
                      Line([cx - 0.4, cy - dy * 0.5, 0], [cx + dx * 3.5, cy - dy * 0.5, 0]))
        grid.set_stroke(theme.MUTED, 1.5)
        note = Tex(r"each number $n$ here stands for $1/n^2$", font_size=26, color=theme.MUTED)
        note.move_to([cx + dx * 1.5, cy - dy * 4.5 - 0.15, 0])
        self.at("multiply", FadeOut(VGroup(l2, l3)), FadeIn(VGroup(times, grid)),
                LaggedStart(*[FadeIn(h, shift=DOWN * 0.1) for h in [*head_c, *head_r]], lag_ratio=0.1),
                run_time=1.0)
        self.play(LaggedStart(*[FadeIn(c, scale=0.7) for c in cells], lag_ratio=0.08), FadeIn(note),
                  run_time=1.0)
        self.fill("combination", cells, color=theme.TEXT, scale=1.05)
        # "every combination of primes": 4 x 3 = 12.
        c12 = cells[3 * 2 + 1]
        box = SurroundingRectangle(c12, buff=0.1, color=theme.HIGHLIGHT, stroke_width=2.5)
        self.at("combination", Create(box), Indicate(head_r[2], color=theme.HIGHLIGHT),
                Indicate(head_c[1], color=theme.HIGHLIGHT), run_time=1.0)
        self.fill("exactly", c12, color=theme.HIGHLIGHT, scale=1.15)
        # "and every whole number is exactly one such combination": the table's
        # numbers land in their own slots; the other primes fill the rest.
        sx0, sdx, sy = 0.15, 0.52, -0.55
        slots = VGroup(*[RoundedRectangle(corner_radius=0.06, width=0.44, height=0.5,
                                          stroke_color=theme.GRID, stroke_width=1.5)
                         .move_to([sx0 + sdx * (n - 1), sy, 0]) for n in range(1, 13)])
        slot_lab = VGroup(*[MathTex(str(n), font_size=20, color=theme.MUTED)
                            .move_to([sx0 + sdx * (n - 1), sy - 0.45, 0]) for n in range(1, 13)])
        fly = [c for c in cells if int(c.tex_string) <= 12]
        landed = VGroup(*[MathTex(c.tex_string, font_size=30, color=theme.PRIME).move_to(slots[int(c.tex_string) - 1])
                          for c in fly])
        self.at("exactly", FadeOut(box), FadeIn(slots), FadeIn(slot_lab), run_time=0.5)
        self.play(LaggedStart(*[TransformFromCopy(c, l) for c, l in zip(fly, landed)], lag_ratio=0.15),
                  run_time=1.8)
        rest = VGroup(*[MathTex(str(n), font_size=30, color=theme.CURVE_2).move_to(slots[n - 1])
                        for n in (5, 7, 10, 11)])
        other = Text("from 5, 7, 11, …", font_size=20, color=theme.CURVE_2).move_to([sx0 + sdx * 6.5, 0.05, 0])
        self.play(LaggedStart(*[FadeIn(x, shift=DOWN * 0.15) for x in rest], lag_ratio=0.2), FadeIn(other),
                  run_time=1.0)
        self.fill("built", slots, color=theme.PRIME, scale=1.0)
        # "every number is built out of primes in exactly one way"
        b12 = MathTex(r"12 = 2 \times 2 \times 3", font_size=38, color=theme.TEXT).move_to([sx0 + sdx * 5.5, -1.6, 0])
        once = Text("every number, exactly once", font_size=24, color=theme.MUTED).next_to(b12, DOWN, buff=0.25)
        self.at("built", FadeIn(b12, shift=UP * 0.1), Indicate(landed[-1], color=theme.HIGHLIGHT,
                                                               scale_factor=1.3), run_time=0.8)
        self.play(FadeIn(once), run_time=0.6)
        self.fill("sum", b12, color=theme.TEXT)
        # "So the sum over all numbers, and the product over all primes, are the same thing."
        table = VGroup(times, grid, head_c, head_r, cells, note, slots, slot_lab, landed, rest, other, b12, once)
        self.at("sum", FadeOut(table), Indicate(srow, color=theme.PRIME, scale_factor=1.04), run_time=1.0)
        self.fill("product", srow, color=theme.TEXT, scale=1.02)
        self.at("product", Indicate(prow, color=theme.PRIME, scale_factor=1.04), run_time=1.0)
        self.fill("same", prow, color=theme.TEXT, scale=1.02)
        end = why_end()
        self.at("same", ReplacementTransform(srow, end[0]), ReplacementTransform(prow, end[2]),
                FadeIn(end[1], scale=0.6), run_time=1.0)
        self.play(Indicate(end[1], color=theme.TEXT, scale_factor=1.3), run_time=max(0.3, self.remaining()))
        self.record_anchor("why_end", why_end(), "end")
        self.finish()


# --- ch4_bridge ----------------------------------------------------------------
BANK_X = 5.0
B_TOP = 0.9


def whole_column():
    out = VGroup()
    for n in range(1, 10):
        y = B_TOP - (n - 1) * 0.38
        out.add(VGroup(Dot([BANK_X * -1 + 0.35, y, 0], radius=0.06, color=theme.TEXT),
                       MathTex(str(n), font_size=28, color=theme.TEXT).move_to([-BANK_X - 0.3, y, 0])))
    return out


def prime_column():
    out = VGroup()
    # Dots at their true spacing (the wild gaps); labels alternate sides so
    # the close pairs (2, 3), (11, 13), (17, 19) stay readable.
    for i, p in enumerate(PR[:9]):
        y = B_TOP - (p - 2) * 0.155
        side = -1 if i % 2 == 0 else 1
        out.add(VGroup(Dot([BANK_X, y, 0], radius=0.06, color=theme.PRIME),
                       MathTex(str(p), font_size=28, color=theme.PRIME).move_to([BANK_X + 0.45 * side, y, 0])))
    return out


class Ch4Bridge(Ch4Scene):
    scene_id = "ch4_bridge"

    def construct(self):
        start = why_end()
        self.add(start)
        self.record_anchor("why_end", why_end(), "start")
        srow, eq, prow = start
        # "This is the bridge."
        left = Text("whole numbers", font_size=28, color=theme.TEXT).move_to([-BANK_X, 1.75, 0])
        right = Text("primes", font_size=28, color=theme.PRIME).move_to([BANK_X, 1.75, 0])
        a, b = np.array([-3.3, 0.1, 0]), np.array([3.3, 0.1, 0])
        arc = ArcBetweenPoints(a, b, angle=-PI / 3, color=ACCENT, stroke_width=4)
        deck = Line(a, b, color=ACCENT, stroke_width=3)
        hang = VGroup(*[Line(arc.point_from_proportion(t), [arc.point_from_proportion(t)[0], 0.1, 0],
                             color=ACCENT, stroke_width=1.5) for t in np.linspace(0.12, 0.88, 7)])
        bridge = VGroup(arc, deck, hang)
        self.at("bridge", ReplacementTransform(srow, left), ReplacementTransform(prow, right),
                FadeOut(eq), run_time=1.0)
        self.play(Create(arc), Create(deck), run_time=0.9)
        self.play(LaggedStart(*[Create(h) for h in hang], lag_ratio=0.15),
                  run_time=max(0.3, min(0.6, self.cue("whole") - self.now - 0.05)))
        # "On one side, all the whole numbers, which are perfectly regular"
        wc = whole_column()
        self.at("whole", LaggedStart(*[FadeIn(x, shift=RIGHT * 0.1) for x in wc], lag_ratio=0.1),
                run_time=1.2)
        self.fill("regular", wc, color=theme.TEXT, scale=1.02)
        reg = Text("regular", font_size=22, color=theme.MUTED).move_to([-BANK_X, 1.38, 0])
        self.at("regular", FadeIn(reg), LaggedStart(*[Indicate(x[0], color=theme.TEXT, scale_factor=1.6)
                                                       for x in wc], lag_ratio=0.12), run_time=1.6)
        self.fill("primes", wc, color=theme.TEXT, scale=1.0)
        # "On the other side, the primes, which are wild."
        pc = prime_column()
        self.at("primes", LaggedStart(*[FadeIn(x, shift=LEFT * 0.1) for x in pc], lag_ratio=0.1),
                run_time=1.0)
        wild = Text("wild", font_size=22, color=theme.HIGHLIGHT).move_to([BANK_X, 1.38, 0])
        self.at("wild", FadeIn(wild), LaggedStart(*[Indicate(x, color=theme.HIGHLIGHT)
                                                    for x in pc], lag_ratio=0.1), run_time=1.4)
        self.fill("middle", pc, color=theme.PRIME, scale=1.04)
        # "The zeta function stands in the middle, with one foot on each side."
        z = MathTex(r"\zeta(s)", font_size=60, color=ACCENT).next_to(arc, UP, buff=0.15)
        self.at("middle", FadeIn(z, shift=DOWN * 0.15), Indicate(bridge, color=ACCENT, scale_factor=1.0),
                run_time=1.0)
        # One foot on each side: the two ends of the bridge glow with their banks.
        self.play(Indicate(wc, color=theme.TEXT, scale_factor=1.03),
                  Indicate(pc, color=theme.PRIME, scale_factor=1.03), run_time=1.2)
        self.fill("understand", z, color=ACCENT, scale=1.08)
        # "If we understand the zeta function well enough, we learn about the primes."
        bead = Dot(a, radius=0.1, color=theme.TEXT)
        self.at("understand", FadeIn(bead, scale=0.5), run_time=0.3)
        self.play(MoveAlongPath(bead, arc.copy()), run_time=self.cue("learn") - self.now - 0.05)
        self.at("learn", FadeOut(bead, scale=0.5), LaggedStart(*[Indicate(x, color=theme.PRIME, scale_factor=1.15)
                                                                for x in pc], lag_ratio=0.08), run_time=1.6)
        self.fill("line", z, pc, color=theme.PRIME, scale=1.03)
        # "Euler only ever turned the dial to ordinary numbers on a line."
        lo_y = -1.6
        line = Line([-3.0, lo_y, 0], [3.0, lo_y, 0], color=theme.MUTED, stroke_width=3)
        sx = lambda s: -3.0 + (s - 0.5) / 4.0 * 6.0  # noqa: E731
        ticks = VGroup(*[Line([sx(v), lo_y - 0.08, 0], [sx(v), lo_y + 0.08, 0], color=theme.MUTED,
                              stroke_width=2) for v in (1, 2, 3, 4)])
        tl = VGroup(*[MathTex(str(v), font_size=22, color=theme.MUTED).move_to([sx(v), lo_y - 0.3, 0])
                      for v in (1, 2, 3, 4)])
        s = ValueTracker(2.0)
        knob = always_redraw(lambda: VGroup(
            Dot([sx(s.get_value()), lo_y, 0], radius=0.13, color=ACCENT),
            MathTex("s", font_size=32, color=ACCENT).move_to([sx(s.get_value()), lo_y + 0.4, 0])))
        self.at("line", Create(line), FadeIn(ticks), FadeIn(tl), FadeIn(knob), run_time=0.8)
        t0 = self.now
        self.play(s.animate.set_value(3.6), run_time=1.6)
        self.play(s.animate.set_value(1.4), run_time=self.cue("new") - self.now - 0.05)
        self.motion_window("dial_line", t0, self.now)
        knob.clear_updaters()
        # "Riemann's big idea was to let the dial go somewhere new.": a plane
        # opens around the line and the dial lifts off it.
        plane = VGroup(*[Line([x, lo_y - 0.9, 0], [x, lo_y + 0.9, 0]) for x in np.arange(-3.0, 3.01, 0.5)],
                       *[Line([-3.0, y, 0], [3.0, y, 0]) for y in np.arange(lo_y - 0.9, lo_y + 0.91, 0.3)])
        plane.set_stroke(theme.GRID, 1.2)
        self.at("new", FadeIn(plane), knob.animate.shift(UP * 0.7 + RIGHT * 0.5),
                Indicate(z, color=ACCENT, scale_factor=1.1),
                run_time=max(0.3, self.timeline["duration"] - self.cue("new")))
        self.finish()
