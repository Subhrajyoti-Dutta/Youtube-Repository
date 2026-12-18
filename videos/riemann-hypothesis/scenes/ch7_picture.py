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
from manim import (DOWN, LEFT, PI, RIGHT, UP, Arrow, Create, DashedVMobject, Dot, FadeIn, FadeOut,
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
CARD_X = 1.6


def card(title, sub, badge, color):
    box = RoundedRectangle(corner_radius=0.12, width=8.4, height=1.25, color=theme.MUTED, stroke_width=1.5)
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
                card("More than 41% of all zeros are on the line", "proved", "THEOREM", theme.CURVE_2),
                card("Every zero up to height 3 trillion is on the line",
                     f"more than {N_CHECKED / 1e12:.0f} trillion zeros", "CHECKED BY COMPUTER", theme.CURVE))
    cs.arrange(DOWN, buff=0.3).move_to([CARD_X, -0.15, 0])
    return cs


class Ch7Evidence(Ch7Scene):
    scene_id = "ch7_evidence"

    def construct(self):
        sx = -5.2
        sz = strip_zeros(x=sx, y0=-2.45, y1=2.25)
        self.wait_until(0.3)
        self.play(FadeIn(sz), run_time=1.0)
        self.play(each(sz[3], theme.ZERO, 1.6, 0.05), run_time=1.0)
        # "So, is it true? Here is what we know."
        head = headline("What we know", size=38)
        self.at("know", FadeIn(head, shift=DOWN * 0.1), run_time=0.8)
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
        dense = Line([sx, y0, 0], [sx, 4.2, 0], color=theme.ZERO, stroke_width=6)
        self.play(Create(dense), FadeOut(zv), run_time=1.4)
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
        head0 = headline("What we know", size=38)
        self.add(cs, head0)
        self.record_anchor("evidence_cards", evidence_cards(), "start")
        self.wait_until(0.3)
        self.play(each(VGroup(*[c[2] for c in cs]), None, 1.1, 0.3), run_time=1.6)
        # "But a check, however large, is not a proof."
        head = headline("a check is not a proof", size=38)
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
        tl = Text("Gauss's curve − the real count", font_size=22, color=theme.CURVE).next_to(ax.c2p(5e7, 1150), DOWN, buff=0.05)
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
        badge = Text("illustration, not to scale", font_size=18, color=theme.HIGHLIGHT).move_to([4.2, -2.55, 0])
        self.at("littlewood", FadeOut(above), FadeIn(brk), Create(zero2), FadeIn(lw, shift=DOWN * 0.1),
                FadeIn(badge), run_time=0.9)
        self.fill("fails", lw, scale=1.04)
        cross = Dot([5.75, far, 0], radius=0.11, color=theme.ZERO)
        cl = Text("crosses zero somewhere far beyond", font_size=20, color=theme.ZERO).move_to([4.2, far - 1.2, 0])
        self.at("fails", Create(ill), run_time=2.2)
        self.play(FadeIn(cross, scale=0.4), FadeIn(cl), run_time=0.8)
        self.fill("conjecture", cross, color=theme.ZERO, scale=1.5)
        # "So the Riemann hypothesis remains a conjecture."
        ch = conjecture_head()
        self.at("conjecture", FadeOut(VGroup(ax, zero, tr, tl, brk, zero2, ill, lw, badge, cross, cl, warn)),
                FadeIn(ch[0], shift=UP * 0.1), run_time=0.9)
        self.play(FadeIn(ch[1], scale=0.8), run_time=0.6)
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
        head = headline("Why does it matter?", size=38)
        self.play(FadeOut(ch, shift=UP * 0.2), FadeIn(head, shift=DOWN * 0.1), run_time=1.0)
        # "Hundreds of results in mathematics..."
        w = wall()
        self.at("hundreds", LaggedStart(*[FadeIn(c, scale=0.8) for c in w], lag_ratio=0.06), run_time=2.0)
        self.fill("assume", w, scale=1.0)
        # "...begin with the words, assume the Riemann hypothesis."
        q = headline("“Assume the Riemann hypothesis…”", size=36, color=theme.CRITICAL_LINE)
        self.at("assume", *swap(head, q), each(VGroup(*[c[1] for c in w]), theme.CRITICAL_LINE, 1.3, 0.04),
                run_time=1.6)
        self.fill("true", q, color=theme.CRITICAL_LINE, scale=1.03)
        # "If it's true, they all become theorems at once."
        flips = []
        for c in w:
            flips += [c[0].animate.set_stroke(theme.CURVE_2, width=2.5),
                      Transform(c[1], Text("THEOREM", font_size=14, color=theme.CURVE_2).move_to(c[1]))]
        h2 = headline("if it is true: all theorems at once", size=36, color=theme.CURVE_2)
        badge = Text("illustration", font_size=18, color=theme.MUTED).move_to([0, -2.6, 0])
        self.at("true", *swap(q, h2), *flips, FadeIn(badge), run_time=1.2)
        self.play(each(w, theme.CURVE_2, 1.08, 0.03), run_time=2.0)
        self.fill("structure", h2, color=theme.CURVE_2, scale=1.03)
        # "...the primes contain no hidden structure beyond what we already see."
        h3 = headline("no hidden structure in the primes", size=36)
        ax, line = prime_line()
        line.move_to(DOWN * 0.3).set_opacity(0.0)
        self.at("structure", *swap(h2, h3), w.animate.set_opacity(0.25), FadeOut(badge), run_time=1.2)
        self.play(Indicate(h3, color=theme.TEXT, scale_factor=1.04), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("wall_end", wall_end(), "end")
        self.finish()


# --- ch7_recap ---------------------------------------------------------------------------
PANEL_W, PANEL_H, STEP = 4.4, 2.8, 5.4
CAPTIONS = ["wild up close", "Gauss's curve: a theorem", "how far they wander", "Euler's zeta",
            "Riemann's map", "zeros are notes", "all on the line?", "as even as coin flips"]


def _fit(m, w=PANEL_W - 0.3, h=PANEL_H - 0.5):
    if m.width / w > m.height / h:
        m.scale_to_fit_width(w)
    else:
        m.scale_to_fit_height(h)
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
        p.move_to(frame.get_center() + UP * 0.1)
        cap = Text(CAPTIONS[i], font_size=24, color=theme.TEXT).next_to(frame, DOWN, buff=0.2)
        out.append(Group(frame, p, cap))
    return Group(*out)


def recap_row():
    """ch7_recap -> ch7_close: the whole story, zoomed out, with its name."""
    row = panels()
    row.scale_to_fit_width(13.4).move_to(DOWN * 0.2)
    return Group(row, headline("The Riemann hypothesis", size=40, color=theme.CRITICAL_LINE))


class Ch7Recap(Ch7Scene):
    scene_id = "ch7_recap"

    def construct(self):
        w = wall_end()
        h3 = headline("no hidden structure in the primes", size=36)
        self.add(w, h3)
        self.record_anchor("wall_end", wall_end(), "start")
        row = panels()
        head = headline("the whole picture", size=38)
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
        self.at("rh", FadeOut(lit), FadeOut(side), row.animate.scale_to_fit_width(13.4).move_to(DOWN * 0.2),
                FadeIn(target[1], shift=DOWN * 0.1), run_time=1.6)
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
        self.play(Indicate(glow, color=theme.HIGHLIGHT, scale_factor=1.3), run_time=1.2)
        unp = headline("still unproved", size=36, color=theme.HIGHLIGHT)
        self.play(FadeIn(unp, shift=DOWN * 0.1), Indicate(glow, color=theme.HIGHLIGHT, scale_factor=1.3),
                  run_time=self.cue("maybe") - self.now - 0.05)
        # "Maybe someone watching this will be the one who finally does." Back to the
        # very first picture of the video: the primes on their line.
        ax, line = prime_line()
        axis, dots = line
        self.at("maybe", FadeOut(Group(paper, glow, year, unp)), run_time=0.6)
        self.play(FadeIn(axis), run_time=0.4)
        # The same irregular rhythm as in the intro: the primes pop up wherever they like.
        for d, dt in zip(dots[:6], [0.15, 0.3, 0.12, 0.35, 0.2, 0.15]):
            self.play(FadeIn(d, scale=0.3), run_time=dt)
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in dots[6:]], lag_ratio=0.3), run_time=0.8)
        self.play(each(dots, theme.PRIME, 1.3, 0.1), run_time=max(0.2, self.remaining() - 0.05))
        self.finish()
