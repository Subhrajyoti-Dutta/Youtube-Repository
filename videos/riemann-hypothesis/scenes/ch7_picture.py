"""Chapter 7: The complete picture.

Scenes and the states they hand on:
  ch7_evidence  -> evidence_cards()   three cards: what is known
  ch7_not_proof -> conjecture_head()  the Riemann hypothesis: CONJECTURE
  ch7_why_care  -> wall_end()         a dimmed wall of results waiting on it
  ch7_recap     -> recap_row()        the whole story, side by side
  ch7_close                           the 1859 paper, then the primes again
Numbers on screen come from data/zeros.json and data/primes.json.
"""
import numpy as np
from manim import (MoveToTarget, Tex, DL, DOWN, DR, LEFT, PI, RIGHT, UL, UP, UR, Arrow, MathTex, Create, DashedVMobject, Dot, FadeIn, FadeOut,
                   GrowArrow, Group, ImageMobject, Indicate, LaggedStart, Line, Rectangle,
                   RoundedRectangle, Text, Transform, ValueTracker, VGroup, VMobject, always_redraw,
                   smooth)

from anchors import data, headline, paper_icon, window_view
from ch0_intro import prime_line
from ch3_error import ERR, X_HI, XS, coin_fan, error_band, labelled_axes, warning_sign
from ch4_euler import why_end
from ch5_map import full_map, strip_zeros
from ch6_music import approx, keyboard, wave_axes, stair, prime_ticks
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.synced import SyncedScene

Z = data("zeros")
GAMMAS = Z["zeros_imag"]
N_CHECKED = Z["zeros_up_to_3e12"]


def swap(old, new):
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


def each(group, color=None, scale=1.5, lag=0.08):
    return LaggedStart(*[Indicate(m, color=color or theme.TEXT, scale_factor=scale) for m in group],
                       lag_ratio=lag)


class Ch7Scene(SyncedScene):
    def fill(self, cue, *mobs, color=None, m=0.05, scale=1.04):
        t = self.cue(cue) - self.now - m
        if t < 0.25:
            return
        n = max(1, int(np.ceil(t / 1.6)))
        scale = max(scale, 1.06)   # a visible pulse: QA counts a stretch with no moving pixel as still
        for _ in range(n):
            self.play(*[Indicate(x, color=color or theme.TEXT, scale_factor=scale) for x in mobs],
                      run_time=t / n)


# --- ch7_evidence ---------------------------------------------------------------------
CARD_X = 1.9


def card(title, sub, badge, color):
    box = RoundedRectangle(corner_radius=0.12, width=9.4, height=1.25, color=theme.MUTED, stroke_width=1.5)
    t = Text(title, font_size=26, color=theme.TEXT)
    s = Text(sub, font_size=18, color=theme.MUTED)
    txt = VGroup(t, s).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
    txt.next_to(box.get_left(), RIGHT, buff=0.3)
    # The badge sits on the second line, right-aligned: never on top of the title.
    b = Text(badge, font_size=18, color=color)
    b.next_to(box.get_right(), LEFT, buff=0.3).set_y(s.get_y())
    return VGroup(box, txt, b)


def evidence_cards():
    cs = VGroup(card("Infinitely many zeros are on the line", "G. H. Hardy, 1914", "THEOREM", theme.CURVE_2),
                card("More than 41% of all zeros are on the line", "Pratt, Robles, Zaharescu, Zeindler, 2020", "THEOREM", theme.CURVE_2),
                card("Every zero up to height 3 trillion is on the line",
                     f"Platt and Trudgian, 2021: over {N_CHECKED / 1e12:.0f} trillion zeros", "CHECKED BY COMPUTER", theme.CURVE))
    cs.arrange(DOWN, buff=0.3).move_to([CARD_X, -0.15, 0])
    return cs


class Ch7Evidence(Ch7Scene):
    scene_id = "ch7_evidence"

    def construct(self):
        sx = -5.2
        sz = strip_zeros(x=sx, y0=-2.45, y1=2.25)
        self.wait_until(0.2)
        self.play(FadeIn(sz), run_time=max(0.4, self.cue("know") - self.now - 0.05))
        # "So, is it true? Here is what we know."
        head = headline("What We Know", size=38)
        self.at("know", FadeIn(head, shift=DOWN * 0.1), each(sz[3], theme.ZERO, 1.6, 0.05), run_time=1.0)
        cs = evidence_cards()
        # "We know there are infinitely many zeros on the line... Hardy."
        self.at("hardy", FadeIn(cs[0], shift=LEFT * 0.2), run_time=0.9)
        self.play(Indicate(cs[0][2], color=theme.CURVE_2, scale_factor=1.15), run_time=1.0)
        self.fill("fortyone", cs[0][1], scale=1.03)
        # "More than forty one percent ... That's also proved."
        self.at("fortyone", FadeIn(cs[1], shift=LEFT * 0.2), run_time=0.9)
        self.play(Indicate(cs[1][2], color=theme.CURVE_2, scale_factor=1.15), run_time=1.0)
        self.fill("trillion", cs[1][1], scale=1.03)
        # "And computers have checked every zero up to a height of three trillion."
        self.at("trillion", FadeIn(cs[2], shift=LEFT * 0.2), run_time=0.9)
        self.play(Indicate(cs[2][2], color=theme.CURVE, scale_factor=1.15), run_time=1.0)
        # The strip zooms out: its zeros crowd into one dense line that climbs away.
        h = ValueTracker(62.0)
        y0, y1 = -2.45, 2.25

        def zeros_view():
            sy = (y1 - y0) / h.get_value()
            g = VGroup(Line([sx, y0, 0], [sx, y1, 0], color=theme.CRITICAL_LINE, stroke_width=3))
            r = 0.07 * min(1.0, (62.0 / h.get_value()) ** 0.5) + 0.02
            for gm in GAMMAS:
                y = y0 + gm * sy
                if y <= y1:
                    g.add(Dot([sx, y, 0], radius=r, color=theme.ZERO))
            return g

        zv = always_redraw(zeros_view)
        self.add(zv)
        band, edges, _, _, ruler = sz
        self.remove(sz)
        self.add(band, edges, ruler)
        self.bring_to_front(zv)       # the live view draws the line and the dots from here on
        self.fill("twelve", cs[2][2], color=theme.CURVE, scale=1.08)
        # "That's more than twelve trillion zeros, and every single one is exactly on the line."
        tw = Text(f"{N_CHECKED / 1e12:.1f} trillion zeros", font_size=22, color=theme.ZERO)
        tw.move_to([sx + 0.2, y0 - 0.4, 0])
        self.at("twelve", h.animate(rate_func=smooth).set_value(236.0), FadeIn(tw), FadeOut(ruler), run_time=2.0)
        zv.clear_updaters()
        dense = Line([sx, y0, 0], [sx, y1, 0], color=theme.ZERO, stroke_width=6)   # clipped to the strip (owner)
        self.play(Create(dense), FadeOut(zv), run_time=max(0.4, min(1.4, self.cue("online") - self.now - 0.05)))
        self.fill("online", dense, color=theme.ZERO, scale=1.0)
        self.at("online", Indicate(dense, color=theme.CRITICAL_LINE, scale_factor=1.0),
                Indicate(cs[2], color=theme.CURVE, scale_factor=1.03), run_time=1.2)
        self.play(FadeOut(Group(*[m for m in self.mobjects if m is not head and all(m is not c for c in cs)])), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("evidence_cards", evidence_cards(), "end")
        self.finish()


# --- ch7_not_proof ---------------------------------------------------------------------
def conjecture_head():
    a = Text("The Riemann hypothesis", font_size=40, color=theme.TEXT)
    b = Text("CONJECTURE", font_size=28, color=theme.HIGHLIGHT)
    return VGroup(a, b).arrange(DOWN, buff=0.3).move_to(UP * 0.4)


class Ch7NotProof(Ch7Scene):
    scene_id = "ch7_not_proof"

    def construct(self):
        cs = evidence_cards()
        head0 = headline("What We Know", size=38)
        self.add(cs, head0)
        self.record_anchor("evidence_cards", evidence_cards(), "start")
        self.wait_until(0.3)
        self.play(each(VGroup(*[c[2] for c in cs]), None, 1.1, 0.3), run_time=1.6)
        # "But a check, however large, is not a proof."
        head = headline("A Check Is Not a Proof", size=38)
        self.at("notproof", *swap(head0, head), FadeOut(cs, shift=DOWN * 0.2), run_time=1.0)
        # "There are infinitely many zeros, and three trillion is nothing compared to infinity."
        y = -0.2
        z = ValueTracker(1.0)

        def checked():
            w = 11.0 / z.get_value()
            line = Arrow([-5.6, y, 0], [5.9, y, 0], buff=0, color=theme.CRITICAL_LINE, stroke_width=4,
                         max_tip_length_to_length_ratio=0.03)
            seg = Line([-5.6, y, 0], [-5.6 + max(w, 0.02), y, 0], color=theme.CURVE_2, stroke_width=12)
            return VGroup(line, seg)

        bar = always_redraw(checked)
        lab = Text("checked: up to 3 trillion", font_size=24, color=theme.CURVE_2).move_to([-2.5, y + 0.55, 0])
        inf = Text("infinitely many more →", font_size=24, color=theme.CRITICAL_LINE).move_to([3.2, y - 0.55, 0])
        self.at("infinite", FadeIn(bar), FadeIn(lab), run_time=0.8)
        self.play(z.animate(rate_func=smooth).set_value(400.0), FadeIn(inf),
                  lab.animate.move_to([-3.7, y + 0.55, 0]), run_time=3.5)
        bar.clear_updaters()
        self.play(Indicate(bar[1], color=theme.CURVE_2, scale_factor=1.5), run_time=1.2)
        self.fill("fooled", inf, color=theme.CRITICAL_LINE, scale=1.04)
        # "Number theory has been fooled before."
        warn = VGroup(warning_sign(), Text("numbers can fool you", font_size=26, color=theme.HIGHLIGHT))
        warn.arrange(RIGHT, buff=0.25).move_to(UP * theme.TITLE_Y)
        self.at("fooled", FadeOut(VGroup(bar, lab, inf)), *swap(head, warn), run_time=1.0)
        # "...every check suggested that Gauss's curve always overestimates the number of primes."
        ax = labelled_axes(X_HI, -400, 1200, x_len=6.6, y_len=4.2, center=(-2.6, -0.4))
        zero = Line(ax.c2p(0, 0), ax.c2p(X_HI, 0), color=theme.MUTED, stroke_width=2)
        gap = -ERR
        tr = VMobject(color=theme.CURVE, stroke_width=3)
        tr.set_points_as_corners([ax.c2p(x, g) for x, g in zip(XS, gap)])
        tl = Tex(r"Gauss's curve $-$ the real count", font_size=28, color=theme.CURVE).next_to(ax.c2p(5e7, 1150), DOWN, buff=0.05)
        above = Text("always above zero, so far", font_size=22, color=theme.CURVE_2).move_to(ax.c2p(5e7, -250))
        self.fill("over", warn, color=theme.HIGHLIGHT, scale=1.04)
        self.at("over", FadeIn(ax), Create(zero), run_time=0.6)
        self.play(Create(tr), FadeIn(tl), run_time=2.0)
        self.play(FadeIn(above, shift=UP * 0.1), run_time=0.8)
        self.fill("littlewood", tr, color=theme.CURVE, scale=1.0)
        # "In 1914, John Littlewood proved that this eventually fails, far beyond..."
        brk = Text("…", font_size=48, color=theme.MUTED).move_to([1.4, ax.c2p(0, 0)[1], 0])
        far = ax.c2p(0, 0)[1]
        xs = np.linspace(2.0, 6.3, 120)
        ys = far + 0.25 + 0.9 * np.sin((xs - 2.0) * 1.7) * np.exp(-(xs - 2.0) * 0.15) * (xs - 1.6) / 2.2
        ys = np.where(xs > 5.2, far - 0.35 * np.sin((xs - 5.2) * 2.5), ys)
        ill = VMobject(color=theme.CURVE, stroke_width=3)
        ill.set_points_smoothly([[x, y_, 0] for x, y_ in zip(xs, ys)])
        ill = DashedVMobject(ill, num_dashes=50)
        zero2 = Line([2.0, far, 0], [6.4, far, 0], color=theme.MUTED, stroke_width=2)
        lw = Text("John Littlewood, 1914", font_size=22, color=theme.TEXT).move_to([4.2, 2.0, 0])
        badge = Text("illustration, not to scale", font_size=18, color=theme.HIGHLIGHT).move_to([4.2, -3.05, 0])
        self.at("littlewood", FadeOut(above), FadeIn(brk), Create(zero2), FadeIn(lw, shift=DOWN * 0.1),
                FadeIn(badge), run_time=0.9)
        self.fill("fails", lw, scale=1.04)
        cross = Dot([5.75, far, 0], radius=0.11, color=theme.ZERO)
        cl = Text("crosses zero somewhere far beyond", font_size=20, color=theme.ZERO).move_to([4.2, far - 0.95, 0])
        self.at("fails", Create(ill), run_time=2.2)
        self.play(FadeIn(cross), FadeIn(cl), run_time=0.8)
        self.fill("conjecture", cross, color=theme.ZERO, scale=1.5)
        # "So the Riemann hypothesis remains a conjecture."
        ch = conjecture_head()
        self.at("conjecture", FadeOut(VGroup(ax, zero, tr, tl, brk, zero2, ill, lw, badge, cross, cl, warn)),
                FadeIn(ch[0], shift=UP * 0.1), run_time=0.9)
        self.play(FadeIn(ch[1]), run_time=0.6)
        # "A very well-supported one, but still a conjecture."
        sup = Text("very well supported", font_size=24, color=theme.CURVE_2).next_to(ch, DOWN, buff=0.35)
        self.at("supported", FadeIn(sup, shift=UP * 0.1), run_time=0.8)
        self.play(Indicate(ch[1], color=theme.HIGHLIGHT, scale_factor=1.15), run_time=1.2)
        self.play(FadeOut(sup), Indicate(ch[1], color=theme.HIGHLIGHT, scale_factor=1.1),
                  run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("conjecture_head", conjecture_head(), "end")
        self.finish()


# --- ch7_why_care ----------------------------------------------------------------------
def result_card():
    box = RoundedRectangle(corner_radius=0.08, width=1.55, height=0.95, color=theme.MUTED, stroke_width=1.5)
    t = Text("assume RH", font_size=14, color=theme.CRITICAL_LINE).move_to(box.get_top() + DOWN * 0.2)
    lines = VGroup(*[Line(LEFT * w / 2, RIGHT * w / 2, color=theme.MUTED, stroke_width=2)
                     for w in (1.1, 0.9, 1.0)]).arrange(DOWN, buff=0.12).next_to(t, DOWN, buff=0.12)
    return VGroup(box, t, lines)


def wall():
    return VGroup(*[result_card() for _ in range(24)]).arrange_in_grid(4, 6, buff=(0.25, 0.25)).move_to(
        DOWN * 0.0)


def wall_end():
    w = wall()
    for c in w:
        c[0].set_stroke(theme.CURVE_2)
        c[1].become(Text("THEOREM", font_size=14, color=theme.CURVE_2).move_to(c[1]))
    w.set_opacity(0.25)
    return w


class Ch7WhyCare(Ch7Scene):
    scene_id = "ch7_why_care"

    def construct(self):
        ch = conjecture_head()
        self.add(ch)
        self.record_anchor("conjecture_head", conjecture_head(), "start")
        self.wait_until(0.2)
        head = headline("Why Does It Matter?", size=38)
        self.play(FadeOut(ch, shift=UP * 0.2), FadeIn(head, shift=DOWN * 0.1), run_time=1.0)
        # "Hundreds of results in mathematics..."
        w = wall()
        self.at("hundreds", LaggedStart(*[FadeIn(c) for c in w], lag_ratio=0.06), run_time=2.0)
        self.fill("assume", w, scale=1.0)
        # "...begin with the words, assume the Riemann hypothesis."
        q = headline("“Assume the Riemann Hypothesis…”", size=36, color=theme.CRITICAL_LINE)
        self.at("assume", *swap(head, q), each(VGroup(*[c[1] for c in w]), theme.CRITICAL_LINE, 1.3, 0.04),
                run_time=1.6)
        self.fill("true", q, color=theme.CRITICAL_LINE, scale=1.03)
        # "If it's true, they all become theorems at once."
        flips = []
        for c in w:
            flips += [c[0].animate.set_stroke(theme.CURVE_2, width=2.5),
                      Transform(c[1], Text("THEOREM", font_size=14, color=theme.CURVE_2).move_to(c[1]))]
        h2 = headline("If It Is True: All Theorems at Once", size=36, color=theme.CURVE_2)
        badge = Text("illustration", font_size=18, color=theme.MUTED).move_to([0, -2.6, 0])
        self.at("true", *swap(q, h2), *flips, FadeIn(badge), run_time=1.2)
        self.play(each(w, theme.CURVE_2, 1.08, 0.03), run_time=2.0)
        self.fill("structure", h2, color=theme.CURVE_2, scale=1.03)
        # "...the primes contain no hidden structure beyond what we already see."
        h3 = headline("No Hidden Structure in the Primes", size=36)
        ax, line = prime_line()
        line.move_to(DOWN * 0.3).set_opacity(0.0)
        self.at("structure", *swap(h2, h3), w.animate.set_opacity(0.25), FadeOut(badge), run_time=1.2)
        self.play(Indicate(h3, color=theme.TEXT, scale_factor=1.04), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("wall_end", wall_end(), "end")
        self.finish()


# --- ch7_news -----------------------------------------------------------------------------
# The owner approved this section and its wording on 2026-12-18. It is NEWS with a
# claim status, never shown as a theorem. Sources: assets/SOURCES.md.
TL_Y = 1.85
NOV_X, DEC_X = -3.6, 3.6


def news_card(title, lines, x):
    box = RoundedRectangle(corner_radius=0.1, width=4.6, height=1.5, color=theme.MUTED, stroke_width=1.5)
    t = Text(title, font_size=24, color=theme.TEXT)
    body = VGroup(*[l if not isinstance(l, str) else Text(l, font_size=18, color=theme.TEXT) for l in lines])
    body.arrange(DOWN, buff=0.08, aligned_edge=LEFT)
    txt = VGroup(t, body).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    txt.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.25)
    return VGroup(box, txt).move_to([x, 0.75, 0])


def check_mark(color=None):
    m = VMobject(stroke_color=color or theme.CURVE_2, stroke_width=5)
    m.set_points_as_corners([LEFT * 0.16 + UP * 0.0, DOWN * 0.14 + LEFT * 0.02, RIGHT * 0.2 + UP * 0.2])
    return m


def lean_badge():
    page = RoundedRectangle(corner_radius=0.05, width=0.75, height=0.95, color=theme.TEXT, stroke_width=2)
    rows = VGroup(*[Line(LEFT * w / 2, RIGHT * w / 2, color=theme.MUTED, stroke_width=2) for w in (0.45, 0.35, 0.45, 0.3)])
    rows.arrange(DOWN, buff=0.12).move_to(page)
    ck = check_mark().scale(0.9).move_to(page.get_corner(DR) + UL * 0.22)
    lab = Text("Lean: checked\nline by line", font_size=18, color=theme.TEXT, line_spacing=0.8)
    lab.next_to(page, DOWN, buff=0.2)
    return VGroup(page, rows, ck, lab).move_to([0, 0.75, 0])


def family_tree():
    root = MathTex(r"\zeta(s)", font_size=40, color=theme.CRITICAL_LINE).move_to([0, -0.75, 0])
    rl = Text("Riemann zeta", font_size=18, color=theme.MUTED).next_to(root, RIGHT, buff=0.2)
    kids = []
    for x, tex, name in ((-3.0, r"L(s,\chi)", "Dirichlet L-functions"), (3.0, r"\zeta_K(s)", "Dedekind zeta functions")):
        m = MathTex(tex, font_size=34, color=theme.TEXT).move_to([x, -1.95, 0])
        n = Text(name, font_size=18, color=theme.MUTED).next_to(m, DOWN, buff=0.1)
        kids.append(VGroup(m, n))
    edges = VGroup(*[Line(root.get_bottom() + DOWN * 0.05, k[0].get_top() + UP * 0.05, color=theme.MUTED, stroke_width=2)
                     for k in kids])
    cap = Text("cousins of zeta", font_size=18, color=theme.MUTED).move_to([0, -2.35, 0])
    return VGroup(VGroup(root, rl), edges, kids[0], kids[1], cap)


def status_labels():
    labs = VGroup(Text("CLAIMED", font_size=26, color=theme.HIGHLIGHT),
                  Text("MACHINE-CHECKED", font_size=26, color=theme.CURVE_2),
                  Text("NOT YET UNDERSTOOD", font_size=26, color=theme.ZERO))
    return labs.arrange(RIGHT, buff=0.6).move_to([0, -1.55, 0])


def news_end():
    """ch7_news -> ch7_recap."""
    head = headline("News from 2026", size=36)
    return VGroup(head, status_labels())


class Ch7News(Ch7Scene):
    scene_id = "ch7_news"

    def construct(self):
        w = wall_end()
        h3 = headline("No Hidden Structure in the Primes", size=36)
        self.add(w, h3)
        self.record_anchor("wall_end", wall_end(), "start")
        head = headline("News from 2026", size=36)
        # Under the title, centred (owner: it crowded the title on its right).
        tag = Text("claim status, not a theorem", font_size=20, color=theme.HIGHLIGHT).next_to(head, DOWN, buff=0.14)
        line = Line([-6.3, TL_Y, 0], [6.3, TL_Y, 0], color=theme.MUTED, stroke_width=2)
        ticks = VGroup(*[Line([x, TL_Y - 0.1, 0], [x, TL_Y + 0.1, 0], color=theme.MUTED, stroke_width=2) for x in (NOV_X, DEC_X)])
        nov = Text("Nov 2026", font_size=20, color=theme.TEXT).next_to(ticks[0], UP, buff=0.08)
        dec = Text("Dec 2026", font_size=20, color=theme.TEXT).next_to(ticks[1], UP, buff=0.08)
        # "In November 2026, ..."
        self.at("nov", FadeOut(w), *swap(h3, head), Create(line), run_time=1.0)
        self.play(FadeIn(tag), Create(ticks[0]), FadeIn(nov, shift=DOWN * 0.1), run_time=0.6)
        self.fill("alpoge", nov, scale=1.06)
        # "... mathematician Levent Alpöge, working with Anthropic's AI Claude, ..."
        c1 = news_card("Levent Alpöge", ["with Anthropic's AI, Claude", "Riemann hypothesis", "+ Dirichlet L-functions"], NOV_X)
        self.at("alpoge", FadeIn(c1[0]), FadeIn(c1[1][0], shift=UP * 0.1), run_time=0.7)
        self.fill("claude", c1[1][0], scale=1.04)
        self.at("claude", FadeIn(c1[1][1][0], shift=UP * 0.1), run_time=0.6)
        self.fill("cousin", c1[1][1][0], scale=1.04)
        # "... a proof of the Riemann hypothesis and of its cousin for Dirichlet L-functions."
        tree = family_tree()
        tree[3].set_opacity(0.3)
        self.at("cousin", FadeIn(c1[1][1][1:]), FadeIn(tree[0]), Create(tree[1]), FadeIn(tree[2]), FadeIn(tree[3]),
                FadeIn(tree[4]), run_time=1.0)
        self.play(Indicate(tree[0], color=theme.CRITICAL_LINE, scale_factor=1.1),
                  Indicate(tree[2], color=theme.TEXT, scale_factor=1.08), run_time=min(1.2, max(0.3, self.cue("lean") - self.now - 0.1)))
        self.fill("lean", tree[2], scale=1.05)
        # "It's written in Lean, a language computers check line by line."
        lb = lean_badge()
        self.at("lean", FadeIn(lb, shift=UP * 0.1), run_time=0.8)
        self.play(Indicate(lb[2], color=theme.CURVE_2, scale_factor=1.4), run_time=min(1.0, max(0.3, self.cue("dec") - self.now - 0.1)))
        self.fill("dec", lb, scale=1.04)
        # "In December, OpenAI posted a claimed proof of the version for Dedekind zeta functions."
        c2 = news_card("OpenAI", ["claimed proof", "Dedekind zeta functions"], DEC_X)
        self.at("dec", Create(ticks[1]), FadeIn(dec, shift=DOWN * 0.1), FadeIn(c2), run_time=0.9)
        self.fill("dedekind", c2, scale=1.03)
        # Lit to full brightness (an Indicate on the same object in the same
        # play used to win and leave it dim), then a glow.
        self.at("dedekind", tree[3].animate.set_opacity(1.0), run_time=0.8)
        self.play(Indicate(tree[3][0], color=theme.CRITICAL_LINE), run_time=0.8)
        self.fill("checks", tree[3], scale=1.04)
        # "The computer checks passed."
        ck1 = check_mark().scale(1.3).move_to(c1[0].get_corner(UR) + DL * 0.3)
        ck2 = check_mark().scale(1.3).move_to(c2[0].get_corner(UR) + DL * 0.3)
        self.at("checks", Create(ck1), Create(ck2), Indicate(lb[2], color=theme.CURVE_2, scale_factor=1.4), run_time=0.9)
        self.fill("understands", ck1, ck2, color=theme.CURVE_2, scale=1.2)
        # "But no one fully understands these proofs yet, ..."
        rows = VGroup()
        for q in ("fully understood by people?", "peer reviewed?", "prize awarded?"):
            a = Text(q, font_size=24, color=theme.TEXT)
            b = Text("not yet", font_size=24, color=theme.ZERO)
            rows.add(VGroup(a, b).arrange(RIGHT, buff=0.4))
        rows.arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([0, -1.45, 0])
        self.at("understands", FadeOut(tree), FadeIn(rows[0][0], shift=UP * 0.1), run_time=0.6)
        self.play(FadeIn(rows[0][1]), run_time=0.4)
        for i, c in ((1, "peer"), (2, "prize")):
            self.fill(c, rows[i - 1][1], color=theme.ZERO, scale=1.06)
            self.at(c, FadeIn(rows[i][0], shift=UP * 0.1), run_time=0.5)
            self.play(FadeIn(rows[i][1]), run_time=0.35)
        self.fill("claimed", rows, scale=1.02)
        # "For now the honest label is: claimed, machine-checked, not yet understood."
        labs = status_labels()
        self.at("claimed", FadeOut(rows), FadeIn(labs[0]), run_time=0.6)
        self.fill("machine", labs[0], color=theme.HIGHLIGHT, scale=1.06)
        self.at("machine", FadeIn(labs[1]), run_time=0.6)
        self.fill("notyet", labs[1], color=theme.CURVE_2, scale=1.06)
        self.at("notyet", FadeIn(labs[2]), run_time=0.6)
        self.play(FadeOut(VGroup(line, ticks, nov, dec, c1, c2, ck1, ck2, lb, tag)),
                  run_time=min(0.8, max(0.3, self.remaining() - 0.5)))
        self.play(each(labs, None, 1.08, 0.3), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("news_end", news_end(), "end")
        self.finish()


# --- ch7_recap ---------------------------------------------------------------------------
PANEL_W, PANEL_H, STEP = 4.4, 2.8, 5.4
CAPTIONS = ["Wild Up Close", "Gauss's Curve: A Theorem", "How Far They Wander", "Euler's Zeta",
            "Riemann's Map", "Zeros Are Notes", "All on the Line?", "As Even as Coin Flips"]


def _ink_box(m):
    """Bounding box of what is actually visible (hidden labels do not count)."""
    pts = []
    for x in m.get_family():
        if not len(getattr(x, "points", [])) or x.submobjects and not isinstance(x, (Text, MathTex)):
            continue
        try:
            vis = max(x.get_stroke_opacity() if x.get_stroke_width() > 0 else 0, x.get_fill_opacity())
        except Exception:
            vis = 1.0
        if vis > 0.05:
            pts.append(x.get_all_points() if isinstance(x, (Text, MathTex)) else x.points)
    if not pts:
        return m.get_corner(DL), m.get_corner(UR)
    p = np.vstack(pts)
    return p.min(axis=0), p.max(axis=0)


def _fit(m, w=PANEL_W - 0.5, h=PANEL_H - 0.5):
    """Scale to fit the panel with equal padding, judged by the visible ink."""
    lo, hi = _ink_box(m)
    k = min(w / max(hi[0] - lo[0], 1e-6), h / max(hi[1] - lo[1], 1e-6))
    m.scale(k)
    return m


def _center_in(m, frame):
    lo, hi = _ink_box(m)
    m.shift(frame.get_center() - (lo + hi) / 2)
    return m


def panels():
    ax, pl = prime_line()
    p1 = _fit(pl.copy())
    p2 = _fit(window_view(0, X_HI, li=True))
    eb = error_band()
    eb[0][0].y_axis.labels.set_opacity(0)
    eb[0][0].xl.set_opacity(0)
    p3 = _fit(eb)
    p4 = _fit(why_end())
    p5 = _fit(full_map())
    wa = wave_axes()
    p6 = _fit(VGroup(keyboard(), wa, stair(wa, "psi"), approx(wa, 100)))
    p7 = _fit(strip_zeros())
    p8 = _fit(coin_fan())
    out = []
    for i, p in enumerate((p1, p2, p3, p4, p5, p6, p7, p8)):
        x = i * STEP
        frame = RoundedRectangle(corner_radius=0.12, width=PANEL_W, height=PANEL_H, color=theme.MUTED,
                                 stroke_width=1.5).move_to([x, 0.15, 0])
        _center_in(p, frame)
        cap = Text(CAPTIONS[i], font_size=28, color=theme.TEXT).next_to(frame, DOWN, buff=0.2)
        out.append(Group(frame, p, cap))
    return Group(*out)


def grid_row(row):
    """The eight panels as two rows of four (owner: captions were unreadably small)."""
    return row.arrange_in_grid(rows=2, cols=4, buff=(0.35, 0.3)).scale_to_fit_width(12.6).move_to(DOWN * 0.3)


def recap_row():
    """ch7_recap -> ch7_close: the whole story, zoomed out, with its name."""
    row = panels()
    grid_row(row)
    return Group(row, headline("The Riemann Hypothesis", size=40, color=theme.CRITICAL_LINE))


class Ch7Recap(Ch7Scene):
    scene_id = "ch7_recap"
    allow_offscreen = True   # the story slides past as a row of panels

    def construct(self):
        ne = news_end()
        h3, w = ne
        self.add(ne)
        self.record_anchor("news_end", news_end(), "start")
        row = panels()
        head = headline("The Whole Picture", size=38)
        # Neighbours stay visible at the sides, dimmed.
        side = VGroup(*[Rectangle(width=4.8, height=8.2, stroke_width=0, fill_color=theme.BACKGROUND,
                                  fill_opacity=0.72).move_to([sgn * (PANEL_W / 2 + 0.25 + 2.4), 0, 0])
                        for sgn in (-1, 1)])
        # "Let's put the whole picture together."
        self.at("whole", FadeOut(w), *swap(h3, head), run_time=0.9)
        self.play(FadeIn(row), FadeIn(side), run_time=1.0)
        cues = ["wild", "far", "wander", "euler", "map", "notes", "line", "even"]
        lit = None
        for i, c in enumerate(cues):
            ring = RoundedRectangle(corner_radius=0.12, width=PANEL_W, height=PANEL_H, color=theme.HIGHLIGHT,
                                    stroke_width=3).move_to(row[i][0])
            anims = [row.animate.shift(LEFT * (row[i][0].get_x()))]
            if i == 0:
                anims.append(FadeOut(head))
            if lit is not None:
                anims.append(FadeOut(lit))
            nxt = cues[i + 1] if i + 1 < len(cues) else "rh"
            gap = self.cue(nxt) - self.cue(c)
            self.at(c, *anims, run_time=min(0.9, 0.55 * gap))
            ring.move_to(row[i][0])
            self.play(Create(ring), Indicate(row[i][2], color=theme.HIGHLIGHT, scale_factor=1.08),
                      run_time=min(0.6, 0.38 * gap))
            lit = ring
            self.fill(nxt, ring, color=theme.HIGHLIGHT, scale=1.0)
        # "That's the Riemann hypothesis."
        target = recap_row()
        # The row leaves, then the eight panels come back as two calm rows (no panel
        # slides across another).
        self.at("rh", FadeOut(lit), FadeOut(side), FadeOut(row), run_time=0.6)
        self.play(FadeIn(target), run_time=1.0)
        self.play(Indicate(target[1], color=theme.CRITICAL_LINE, scale_factor=1.05),
                  run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("recap_row", recap_row(), "end")
        self.finish()


# --- ch7_close ------------------------------------------------------------------------------
class Ch7Close(Ch7Scene):
    scene_id = "ch7_close"

    def construct(self):
        rr = recap_row()
        self.add(rr)
        self.record_anchor("recap_row", recap_row(), "start")
        paper, glow = paper_icon()
        icon = Group(paper, glow).scale(1.4).move_to(UP * 0.2)
        year = Text("1859", font_size=40, color=theme.TEXT).next_to(icon, DOWN, buff=0.35)
        # "A single sentence, written in 1859, that nobody has managed to prove."
        self.at("sentence", FadeOut(rr), run_time=0.8)
        self.play(FadeIn(paper, shift=UP * 0.1), FadeIn(year), run_time=0.8)
        self.play(FadeIn(glow), run_time=0.6)
        unp = headline("167 Years Unsolved. Until, Maybe, Now?", size=34, color=theme.HIGHLIGHT)
        self.play(FadeIn(unp, shift=DOWN * 0.1), Indicate(glow, color=theme.HIGHLIGHT, scale_factor=1.3), run_time=1.2)
        self.fill("begun", glow, unp, color=theme.HIGHLIGHT)
        # "... and the work of understanding it has only just begun."
        work = headline("The Work of Understanding It Has Just Begun", size=32)
        self.at("begun", *swap(unp, work), run_time=0.9)
        self.fill("maybe", work, glow, color=theme.HIGHLIGHT)
        unp = work
        # "Maybe someone watching this will be the one who finally does." Back to the
        # very first picture of the video: the primes on their line.
        ax, line = prime_line()
        axis, dots = line
        self.at("maybe", FadeOut(Group(paper, glow, year, unp)), run_time=0.6)
        self.play(FadeIn(axis), run_time=0.4)
        # The same irregular rhythm as in the intro: the primes pop up wherever they like.
        for d, dt in zip(dots[:6], [0.15, 0.3, 0.12, 0.35, 0.2, 0.15]):
            self.play(FadeIn(d), run_time=dt)
        self.play(LaggedStart(*[FadeIn(d) for d in dots[6:]], lag_ratio=0.3), run_time=0.8)
        self.play(each(dots, theme.PRIME, 1.3, 0.1), run_time=max(0.2, self.remaining() - 0.05))
        self.finish()
