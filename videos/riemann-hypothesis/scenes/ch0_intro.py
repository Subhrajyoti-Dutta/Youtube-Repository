"""Chapter 0: the question worth a million dollars.

Layout rules (shared/style/VISUAL_STYLE.md, "Layout"): every composition is
centered; the headline slot is at theme.TITLE_Y; two-column moments use
x = +-theme.COLUMN_X; nothing enters the subtitle band.
"""
from pathlib import Path

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Circle, Create, FadeIn, FadeOut, FunctionGraph, Group,
                   ImageMobject, Indicate, LaggedStart, Line, MathTex, ReplacementTransform,
                   RoundedRectangle, SurroundingRectangle, Text, Transform, ValueTracker, VGroup,
                   Wiggle, Write, always_redraw, linear, rate_functions, Circumscribe, Integer)

from anchors import (PRIMES, count_readout, headline, number_line, paper_icon, portrait_card, prime_dot,
                     prime_dots)
from mathvid import theme
from mathvid.synced import SyncedScene

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def factor(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p)
            n //= p
        p += 1
    return out


def tile(n):
    sq = RoundedRectangle(corner_radius=0.1, width=1.04, height=1.04, stroke_color=theme.GRID,
                          stroke_width=2, fill_color="#151B26", fill_opacity=1)
    num = Integer(n, font_size=40, color=theme.MUTED).move_to(sq)
    return VGroup(sq, num)


def light(t):
    """Animations: a tile becomes a prime tile."""
    return [t[0].animate.set_stroke(theme.PRIME, width=3).set_fill(theme.PRIME, opacity=0.18),
            t[1].animate.set_color(theme.PRIME)]


def prime_line():
    ax = number_line()
    return ax, VGroup(ax.x_axis, prime_dots(ax))


class IntroPrimes(SyncedScene):
    scene_id = "intro_primes"

    def construct(self):
        tiles = VGroup(*[tile(n) for n in range(1, 31)]).arrange_in_grid(3, 10, buff=0.12)
        tiles.move_to(UP * (theme.MAIN_Y - 0.2))
        T = {n: tiles[n - 1] for n in range(1, 31)}
        title = headline("The prime numbers", theme.PRIME)
        self.at("here", LaggedStart(*[FadeIn(t, scale=0.8) for t in tiles], lag_ratio=0.03),
                FadeIn(title, shift=DOWN * 0.15), run_time=0.9)
        for word, p in [("two", 2), ("three", 3), ("five", 5), ("seven", 7), ("eleven", 11),
                        ("thirteen", 13)]:
            self.at(word, *light(T[p]), run_time=0.3)

        # "can't be split": a symmetric pair under the headline slot.
        six = MathTex("6", "=", "2", r"\times", "3", font_size=48)
        six[2].set_color(theme.PRIME)
        six[4].set_color(theme.PRIME)
        seven = MathTex("7", "=", r"\text{?}", font_size=48, color=theme.PRIME)
        six_note = Text("splits", font_size=24, color=theme.MUTED)
        seven_note = Text("can't be split", font_size=24, color=theme.PRIME)
        left = VGroup(six, six_note).arrange(DOWN, buff=0.15).move_to(LEFT * theme.COLUMN_X)
        right = VGroup(seven, seven_note).arrange(DOWN, buff=0.15).move_to(RIGHT * theme.COLUMN_X)
        for g in (left, right):
            g.set_y(theme.TITLE_Y - 0.1)
        self.at("split", FadeOut(title, shift=UP * 0.15), Indicate(T[6], color=theme.TEXT),
                FadeIn(left, shift=DOWN * 0.1), run_time=0.8)
        self.play(Wiggle(T[7]), FadeIn(right, shift=DOWN * 0.1), run_time=1.0)
        self.at("multiplied", LaggedStart(*[Indicate(T[p], color=theme.PRIME, scale_factor=1.15)
                                            for p in (2, 3, 5, 7, 11, 13)], lag_ratio=0.35),
                run_time=2.4)

        # "built out of them": every composite shows its prime factors.
        facs = VGroup()
        for n in range(4, 31):
            if len(factor(n)) > 1:
                fs = factor(n)
                tex = r"\cdot".join(f"{p}^{{{fs.count(p)}}}" if fs.count(p) > 1 else str(p)
                                    for p in sorted(set(fs)))
                f = MathTex(tex, font_size=26, color=theme.PRIME)
                f.scale_to_fit_width(min(f.width, 0.9))
                f.move_to(T[n][0].get_center() + DOWN * 0.24)
                facs.add(f)
        lifts = [T[n][1].animate.scale(0.8).move_to(T[n][0].get_center() + UP * 0.2)
                 for n in range(4, 31) if len(factor(n)) > 1]
        self.at("built", FadeOut(left), FadeOut(right), *lifts,
                LaggedStart(*[FadeIn(f, shift=UP * 0.05) for f in facs], lag_ratio=0.08),
                run_time=1.5)
        self.motion_window("factors_appear", self.cue("built"), self.cue("built") + 1.5)

        # "molecules": 12 = 2 x 2 x 3 as atoms bonding, centered in the headline slot.
        atoms = VGroup(*[VGroup(Circle(0.3, color=theme.PRIME, fill_opacity=0.25),
                                MathTex(str(p), font_size=36, color=theme.PRIME)) for p in (2, 2, 3)])
        for a in atoms:
            a[1].move_to(a[0])
        atoms.arrange(RIGHT, buff=0.35)
        eq = MathTex("12", "=", font_size=48)
        mol = VGroup(eq, atoms).arrange(RIGHT, buff=0.3).move_to(UP * theme.TITLE_Y)
        bonds = VGroup(*[Line(atoms[i].get_right(), atoms[i + 1].get_left(), color=theme.PRIME,
                              stroke_width=3) for i in range(2)])
        self.at("molecules", Indicate(T[12], color=theme.HIGHLIGHT),
                LaggedStart(*[FadeIn(a, scale=0.4) for a in atoms], lag_ratio=0.3),
                FadeIn(eq), run_time=1.0)
        self.play(Create(bonds), run_time=0.5)
        mol.add(bonds)

        # "look simple": composites retire, all primes up to 30 light up.
        comps = [T[n] for n in range(1, 31) if n not in PRIMES]
        lifted = {n for n in range(4, 31) if len(factor(n)) > 1}
        retire = []
        for n in range(1, 31):
            if n in PRIMES:
                continue
            retire.append(T[n][0].animate.set_opacity(0.25))
            num = T[n][1].animate.set_opacity(0.25)
            if n in lifted:  # the number returns to the middle of its tile
                num = T[n][1].animate.scale(1 / 0.8).move_to(T[n][0]).set_opacity(0.25)
            retire.append(num)
        self.at("simple", FadeOut(mol), FadeOut(facs), *retire,
                *light(T[17]), *light(T[19]), *light(T[23]), *light(T[29]), run_time=0.8)

        # "innocent question": the primes travel onto a centered number line.
        ax, _ = prime_line()
        first = (2, 3, 5, 7, 11, 13)
        line_dots = {p: prime_dot(ax, p) for p in first}
        self.at("innocent", FadeOut(VGroup(*comps)), *[FadeOut(T[p]) for p in (17, 19, 23, 29)],
                FadeIn(ax.x_axis), *[ReplacementTransform(T[p], line_dots[p]) for p in first],
                run_time=1.1)
        self.motion_window("tiles_to_line", self.cue("innocent"), self.cue("innocent") + 1.1)

        # "where is the next one": a question mark hops from number to number.
        ask = headline("Where is the next one?")
        qx = ValueTracker(13.0)

        def hop():
            x = qx.get_value()
            h = 0.25 + 0.45 * abs(np.sin(np.pi * (x - 13)))
            return Text("?", font_size=56, color=theme.HIGHLIGHT).move_to(
                ax.c2p(x, 0) + UP * (0.45 + h))
        q = always_redraw(hop)
        self.at("next", FadeIn(ask, shift=DOWN * 0.15), FadeIn(q), run_time=0.4)
        self.play(qx.animate(rate_func=linear).set_value(19),
                  run_time=max(1.0, self.cue("pop") - self.now - 0.1))
        q.clear_updaters()
        self.mark_cues(["primes", "nobody"])
        rest = [p for p in PRIMES if 13 < p <= 40]
        new = VGroup(*[prime_dot(ax, p) for p in rest])
        # "pop up wherever they like": an irregular rhythm on purpose.
        self.at("pop", FadeOut(q), FadeOut(ask, shift=UP * 0.15), run_time=0.3)
        for d, dt in zip(new, (0.15, 0.3, 0.12, 0.45, 0.2, 0.15, 0.35)):
            self.play(FadeIn(d, scale=0.3), run_time=dt)
        self.hold(10)
        line = VGroup(ax.x_axis, *[line_dots[p] for p in first], *new)
        self.record_anchor("prime_line", line, "end")
        self.finish()


def riemann_card():
    """Portrait (public domain, see assets/SOURCES.md) with the name under it."""
    return portrait_card("Bernhard Riemann.png", "Bernhard Riemann", "1826 \u2013 1866")


def paper_column():
    icon = paper_icon()
    paper, glow = icon
    title = Text("On the number of primes\nless than a given magnitude", font_size=24,
                 color=theme.TEXT, line_spacing=0.8).set_opacity(0.85)
    return paper, glow, title


COL = 4.2  # wider columns here: the quote sits between them


class IntroStakes(SyncedScene):
    scene_id = "intro_stakes"

    def construct(self):
        ax, line = prime_line()
        self.add(line)
        self.record_anchor("prime_line", line, "start")
        year = Text("1859", font_size=64, color=theme.TEXT).move_to(UP * theme.TITLE_Y)
        self.at("year", FadeOut(line), FadeIn(year, shift=DOWN * 0.2), run_time=0.8)

        # The portrait arrives in the center, then takes the left column.
        card = riemann_card().move_to(UP * (theme.MAIN_Y - 0.4))
        self.at("riemann", FadeIn(card[0], scale=0.94), FadeIn(card[1], shift=UP * 0.1),
                run_time=1.0)
        paper, glow, ptitle = paper_column()
        pages, lines = paper
        col = VGroup(paper, ptitle).arrange(DOWN, buff=0.3)
        col.move_to(RIGHT * COL).match_y(card)
        glow.move_to(lines[5])
        self.at("paper", card.animate.set_x(-COL),
                LaggedStart(*[FadeIn(p, shift=LEFT * 0.4) for p in pages], lag_ratio=0.12),
                run_time=1.2)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.15), FadeIn(ptitle),
                  run_time=1.0)
        self.at("sentence", FadeIn(glow), Circumscribe(lines[5], color=theme.HIGHLIGHT, buff=0.05),
                run_time=0.9)
        # The quote takes the center, between the two columns.
        quote = VGroup(Text("\u201csehr wahrscheinlich\u201d", font_size=28, slant="ITALIC",
                            color=theme.HIGHLIGHT),
                       Text("very likely", font_size=24, color=theme.TEXT)
                       ).arrange(DOWN, buff=0.12).move_to(card).set_x(0)
        self.play(Circumscribe(lines[5], color=theme.HIGHLIGHT, buff=0.05),
                  run_time=max(0.3, self.cue("likely") - self.now - 0.05))
        self.at("likely", FadeIn(quote, scale=0.9), run_time=0.7)
        # "set it aside": the paper tilts and dims.
        self.at("aside", VGroup(paper, glow, ptitle).animate.rotate(-0.12).shift(RIGHT * 0.6 + DOWN * 0.5)
                .fade(0.6), rate_func=rate_functions.ease_in_out_sine, run_time=2.6)

        # "more than 160 years later": everything clears; the year counts up in the center.
        big = Text("1859", font_size=96, color=theme.TEXT).move_to(UP * theme.MAIN_Y)
        self.at("later", FadeOut(quote), FadeOut(card), FadeOut(VGroup(paper, glow, ptitle)),
                Transform(year, big), run_time=0.6)
        yv = ValueTracker(1859)
        yr = always_redraw(lambda: Text(str(int(round(yv.get_value()))), font_size=96,
                                        color=theme.TEXT).move_to(UP * theme.MAIN_Y))
        self.remove(year)
        self.add(yr)
        self.play(yv.animate(rate_func=rate_functions.ease_in_out_sine).set_value(2026),
                  run_time=1.4)
        yr.clear_updaters()
        stamp = Text("UNPROVED FOR 167 YEARS", font_size=32, color=theme.ZERO, weight="BOLD")
        stamp.rotate(0.06).next_to(yr, DOWN, buff=0.45)
        self.at("unproved", FadeIn(stamp, scale=1.5), run_time=0.4)
        # The breath after "nobody has proved it": the stamp pulses twice, slowly.
        for _ in range(2):
            self.play(Indicate(stamp, color=theme.HIGHLIGHT, scale_factor=1.08),
                      run_time=min(1.6, max(0.3, (self.cue("rh") - self.now - 0.2) / 2)))

        # The final stack, all centered: year, title, stamp, prize.
        rh = Text("The Riemann Hypothesis", font_size=52, color=theme.TEXT)
        small_year = Text("2026", font_size=36, color=theme.MUTED)
        stack = VGroup(small_year, rh, stamp.copy()).arrange(DOWN, buff=0.35)
        stack.move_to(UP * (theme.MAIN_Y + 1.0))
        self.at("rh", Transform(yr, small_year), Write(rh), stamp.animate.move_to(stack[2]),
                run_time=1.2)
        prize_v = ValueTracker(0)
        prize_y = stack.get_bottom()[1] - 0.75
        prize = always_redraw(lambda: Text(f"${int(prize_v.get_value()):,}", font_size=56,
                                           color=theme.PRIME).move_to(UP * prize_y))
        clay = Text("Clay Millennium Prize", font_size=24, color=theme.MUTED)
        clay.move_to(UP * (prize_y - 0.6))
        self.at("prize", FadeIn(prize), FadeIn(clay), run_time=0.4)
        self.play(prize_v.animate(rate_func=rate_functions.ease_out_cubic).set_value(1_000_000),
                  run_time=2.6)
        prize.clear_updaters()
        self.play(Indicate(prize, color=theme.PRIME, scale_factor=1.12), run_time=1.8)
        self.at("important", Indicate(rh, color=theme.HIGHLIGHT, scale_factor=1.05), run_time=1.0)
        # "Until, maybe, now." The stamp gets a question mark; the year 2026 lights up.
        q = Text("... until, maybe, now?", font_size=28, color=theme.HIGHLIGHT)
        dx = (q.width + 0.3) / 2
        q.next_to(stamp, RIGHT, buff=0.3).shift(LEFT * dx)
        self.fill("until", stamp, color=theme.ZERO)
        self.at("until", stamp.animate.shift(LEFT * dx), run_time=0.6)
        self.play(FadeIn(q, shift=LEFT * 0.2), run_time=0.6)
        self.fill("news", q, color=theme.HIGHLIGHT)
        self.at("news", Indicate(yr, color=theme.HIGHLIGHT, scale_factor=1.25), run_time=1.0)
        self.play(Indicate(q, color=theme.HIGHLIGHT, scale_factor=1.06), run_time=max(0.3, self.remaining() - 0.9))
        self.play(FadeOut(VGroup(yr, rh, prize, clay, stamp, q)), run_time=0.8)
        self.finish()


SCARY = ["zeta function", "complex numbers", "analytic continuation", "critical line",
         "non-trivial zeros"]


class IntroPromise(SyncedScene):
    scene_id = "intro_promise"

    def construct(self):
        ax, line = prime_line()
        self.at("wonderful", FadeIn(line, shift=UP * 0.2), run_time=1.2)
        # Scary words: a centered two-row block above the line.
        words = VGroup(*[Text(w, font_size=34, color=theme.TEXT).set_opacity(0.8) for w in SCARY])
        row1 = VGroup(*words[:3]).arrange(RIGHT, buff=0.7)
        row2 = VGroup(*words[3:]).arrange(RIGHT, buff=0.7)
        VGroup(row1, row2).arrange(DOWN, buff=0.4).move_to(UP * (theme.TITLE_Y - 0.5))
        self.at("scary", LaggedStart(*[FadeIn(w, shift=DOWN * 0.3) for w in words], lag_ratio=0.2),
                run_time=1.4)
        self.play(LaggedStart(*[w.animate(rate_func=rate_functions.there_and_back).shift(UP * 0.15)
                                for w in words], lag_ratio=0.3), run_time=2.4)
        # Underneath the vocabulary: the real question.
        ask = headline("How evenly are the primes spread out?")
        self.at("evenly", LaggedStart(*[FadeOut(w, shift=DOWN * 1.0) for w in words], lag_ratio=0.1),
                FadeIn(ask, shift=DOWN * 0.15), run_time=1.2)
        ps = [p for p in PRIMES if p <= 40]
        # Each gap between neighbouring primes is a bar, alternating rows so
        # every bar stays visible.
        pairs = list(zip(ps, ps[1:]))
        gaps = VGroup(*[Line(ax.c2p(a, 0) + UP * (0.3 if i % 2 else 0.55),
                             ax.c2p(b, 0) + UP * (0.3 if i % 2 else 0.55),
                             color=theme.HIGHLIGHT, stroke_width=4)
                        for i, (a, b) in enumerate(pairs)])
        self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.25), run_time=2.0)
        widest = max(b - a for a, b in pairs)
        big = [g for g, (a, b) in zip(gaps, pairs) if b - a == widest]
        self.at("wild", *[g.animate.set_stroke(width=9) for g in big],
                *[Indicate(g, color=theme.HIGHLIGHT, scale_factor=1.0) for g in big], run_time=1.0)
        # The bars keep shifting while the narrator talks about how wild they look.
        self.play(LaggedStart(*[g.animate(rate_func=rate_functions.there_and_back).shift(UP * 0.25)
                                for g in gaps], lag_ratio=0.15),
                  run_time=max(0.5, self.cue("music") - self.now - 0.05))
        # "music": an illustrative wave flows above the line (a cartoon, not data).
        x0, x1 = ax.c2p(0, 0)[0], ax.c2p(40, 0)[0]
        y0 = ax.c2p(0, 0)[1] + 1.5
        phase = ValueTracker(0.0)
        wave = always_redraw(lambda: FunctionGraph(
            lambda x: y0 + 0.4 * np.sin(2.0 * x - phase.get_value()), x_range=[x0, x1],
            color=theme.CURVE, stroke_width=theme.STROKE))
        music = headline("A hidden music")
        self.at("music", FadeOut(gaps), FadeIn(wave), Transform(ask, music), run_time=0.8)
        phase.add_updater(lambda m, dt: m.increment_value(4.0 * dt))
        self.add(phase)
        self.motion_window("music_wave", self.cue("music"), self.cue("start"))
        self.mark_cues(["see", "understand", "school"])
        self.wait_until(self.cue("start"))
        phase.clear_updaters()
        wave.clear_updaters()
        self.at("start", FadeOut(wave), FadeOut(ask), run_time=0.8)
        self.play(LaggedStart(*[Indicate(d, color=theme.PRIME, scale_factor=1.6) for d in line[1]],
                              lag_ratio=0.3), run_time=max(0.6, min(2.4, self.cue("counting") - self.now - 0.05)))
        counter = count_readout(0)
        self.at("counting", FadeIn(counter, shift=DOWN * 0.15), run_time=0.6)
        # The breath before chapter 1: the primes on the line twinkle left to right.
        self.play(LaggedStart(*[Indicate(d, color=theme.PRIME, scale_factor=1.5) for d in line[1]],
                              lag_ratio=0.25), run_time=max(0.3, self.remaining() - 0.6))
        self.hold(10)
        self.record_anchor("count_start", VGroup(line, counter), "end")
        self.finish()
