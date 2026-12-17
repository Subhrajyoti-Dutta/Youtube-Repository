"""Chapter 0: the question worth a million dollars."""
from pathlib import Path

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Circle, Create, DecimalNumber, Ellipse, FadeIn,
                   FadeOut, FunctionGraph, Indicate, LaggedStart, Line, MathTex,
                   ReplacementTransform, RoundedRectangle, Text, Transform, VGroup,
                   Wiggle, Write, linear, rate_functions, ChangeDecimalToValue, Integer,
                   ValueTracker, always_redraw, Circumscribe, Group, ImageMobject,
                   SurroundingRectangle)

from anchors import (PRIMES, count_readout, paper_icon, prime_dot, prime_dots, stage)
from mathvid import theme
from mathvid.synced import SyncedScene

DIM = 0.3
DIM_SHIFT = DOWN * 1.6


def dimmed(mob):
    """Dim by scaling existing opacities (keeps zero fills at zero)."""
    return mob.fade(1 - DIM).shift(DIM_SHIFT)


def factor(n):
    out, p = [], 2
    while n > 1:
        while n % p == 0:
            out.append(p); n //= p
        p += 1
    return out


def tile(n):
    sq = RoundedRectangle(corner_radius=0.08, width=0.78, height=0.78, stroke_color=theme.GRID,
                          stroke_width=2, fill_color="#151B26", fill_opacity=1)
    num = Integer(n, font_size=30, color=theme.MUTED).move_to(sq)
    return VGroup(sq, num)


def light(t):
    """Animations: a tile becomes a prime tile."""
    return [t[0].animate.set_stroke(theme.PRIME, width=3).set_fill(theme.PRIME, opacity=0.18),
            t[1].animate.set_color(theme.PRIME)]


class IntroPrimes(SyncedScene):
    scene_id = "intro_primes"

    def construct(self):
        tiles = VGroup(*[tile(n) for n in range(1, 31)]).arrange_in_grid(3, 10, buff=0.1)
        tiles.move_to(UP * 0.5)
        T = {n: tiles[n - 1] for n in range(1, 31)}
        self.at("here", LaggedStart(*[FadeIn(t, scale=0.8) for t in tiles], lag_ratio=0.03),
                run_time=0.9)
        self.caption("the prime numbers", run_time=0.4, color=theme.PRIME)
        for word, p in [("two", 2), ("three", 3), ("five", 5), ("seven", 7), ("eleven", 11),
                        ("thirteen", 13)]:
            self.at(word, *light(T[p]), run_time=0.3)

        # "can't be split": 6 splits into 2 x 3; 7 tries and cannot.
        six = MathTex("6", "=", "2", r"\times", "3", font_size=40).next_to(tiles, UP, buff=0.4).shift(LEFT * 2.5)
        six[2].set_color(theme.PRIME); six[4].set_color(theme.PRIME)
        seven = Text("7 = ?   can't be split", font_size=28, color=theme.PRIME).next_to(tiles, UP, buff=0.45).shift(RIGHT * 2.5)
        self.at("split", Indicate(T[6], color=theme.TEXT), FadeIn(six, shift=UP * 0.1), run_time=0.8)
        self.play(Wiggle(T[7]), FadeIn(seven, shift=UP * 0.1), run_time=1.0)
        self.caption("prime: can't be split into smaller whole numbers multiplied together",
                     "multiplied", run_time=0.5)
        self.play(LaggedStart(*[Indicate(T[p], color=theme.PRIME, scale_factor=1.15)
                                for p in (2, 3, 5, 7, 11, 13)], lag_ratio=0.35), run_time=2.4)
        # "built out of them": every composite shows its prime factors.
        facs = VGroup()
        for n in range(4, 31):
            if len(factor(n)) > 1:
                f = Text("\u00b7".join(map(str, factor(n))), font_size=14, color=theme.PRIME)
                f.next_to(T[n][1], DOWN, buff=0.06)
                facs.add(f)
        self.at("built", FadeOut(six), FadeOut(seven),
                LaggedStart(*[FadeIn(f, shift=UP * 0.05) for f in facs], lag_ratio=0.08),
                run_time=1.5)
        self.motion_window("factors_appear", self.cue("built"), self.cue("built") + 1.5)
        # "molecules": 12 = 2 x 2 x 3 as atoms bonding.
        atoms = VGroup(*[VGroup(Circle(0.3, color=theme.PRIME, fill_opacity=0.25),
                                Text(str(p), font_size=28, color=theme.PRIME)) for p in (2, 2, 3)])
        for a in atoms:
            a[1].move_to(a[0])
        atoms.arrange(RIGHT, buff=0.35).next_to(tiles, UP, buff=0.5)
        bonds = VGroup(*[Line(atoms[i].get_right(), atoms[i + 1].get_left(), color=theme.PRIME,
                              stroke_width=3) for i in range(2)])
        eq = MathTex("12", "=", font_size=44).next_to(atoms, LEFT, buff=0.3)
        self.at("molecules", Indicate(T[12], color=theme.HIGHLIGHT),
                LaggedStart(*[FadeIn(a, scale=0.4) for a in atoms], lag_ratio=0.3),
                FadeIn(eq), run_time=1.0)
        self.play(Create(bonds), run_time=0.5)
        self.caption("numbers are built from primes, like molecules from atoms", run_time=0.4)
        mol = VGroup(atoms, bonds, eq)

        # "look simple": composites retire; primes remain.
        comps = [T[n] for n in range(1, 31) if n not in PRIMES]
        self.at("simple", FadeOut(mol), FadeOut(facs),
                *[t.animate.set_opacity(0.25) for t in comps],
                *light(T[17]), *light(T[19]), *light(T[23]), *light(T[29]), run_time=0.8)
        # "innocent question": the lit primes travel down onto a number line.
        ax = stage()
        line_dots = {p: prime_dot(ax, p) for p in (2, 3, 5, 7, 11, 13)}
        self.at("innocent", FadeOut(VGroup(*comps)),
                *[FadeOut(T[p]) for p in (17, 19, 23, 29)],
                FadeIn(ax.x_axis),
                *[ReplacementTransform(T[p], line_dots[p]) for p in (2, 3, 5, 7, 11, 13)],
                run_time=1.1)
        self.motion_window("tiles_to_line", self.cue("innocent"), self.cue("innocent") + 1.1)
        # "where is the next one": a question mark hops along the line.
        q = Text("?", font_size=56, color=theme.HIGHLIGHT).next_to(ax.c2p(14, 0), UP, buff=0.3)
        self.caption("where is the next prime?", "next", FadeIn(q), run_time=0.4)
        for x in (15, 16, 17):
            self.play(q.animate.next_to(ax.c2p(x, 0), UP, buff=0.3), run_time=0.3)
        self.caption("no neat rule", "nobody", run_time=0.4)
        self.play(q.animate.next_to(ax.c2p(19, 0), UP, buff=0.3), run_time=0.4)
        rest = [p for p in PRIMES if 13 < p <= 40]
        new = VGroup(*[prime_dot(ax, p) for p in rest])
        # "pop up wherever they like": an irregular rhythm on purpose.
        self.at("pop", FadeOut(q), run_time=0.2)
        for d, dt in zip(new, (0.15, 0.3, 0.12, 0.45, 0.2, 0.15, 0.35)):
            self.play(FadeIn(d, scale=0.3), run_time=dt)
        self.clear_caption(run_time=0.3)
        line = VGroup(ax.x_axis, *[line_dots[p] for p in (2, 3, 5, 7, 11, 13)], *new)
        self.record_anchor("prime_line", line, "end")
        self.finish()


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def riemann_card():
    """Portrait (public domain, see assets/SOURCES.md) with a thin frame and the name."""
    img = ImageMobject(str(ASSETS / "riemann_portrait.png"))
    img.height = 2.3
    frame = SurroundingRectangle(img, buff=0.0, color=theme.MUTED, stroke_width=2)
    name = Text("Bernhard Riemann", font_size=36, color=theme.TEXT)
    dates = Text("1826 \u2013 1866", font_size=22, color=theme.MUTED)
    txt = VGroup(name, dates).arrange(DOWN, buff=0.1, aligned_edge=LEFT)
    pic = Group(img, frame)
    return Group(pic, txt).arrange(RIGHT, buff=0.35)


class IntroStakes(SyncedScene):
    scene_id = "intro_stakes"

    def construct(self):
        ax = stage()
        line = VGroup(ax.x_axis, prime_dots(ax))
        self.add(line)
        self.record_anchor("prime_line", line, "start")
        year = Text("1859", font_size=72, color=theme.TEXT).move_to(UP * 2.6 + LEFT * 3.6)
        self.at("year", line.animate.fade(1 - DIM).shift(DIM_SHIFT),
                FadeIn(year, shift=DOWN * 0.2), run_time=0.8)
        card = riemann_card().move_to(UP * 0.4)
        self.at("riemann", FadeIn(card[1], shift=RIGHT * 0.2), FadeIn(card[0][0], scale=0.92),
                Create(card[0][1]), run_time=1.0)

        icon = paper_icon()
        paper, glow = icon
        pages, lines = paper
        paper.move_to(RIGHT * 3.6 + UP * 0.3)
        glow.move_to(lines[5])
        title = Text("On the number of primes\nless than a given magnitude", font_size=18,
                     color=theme.MUTED, line_spacing=0.8).next_to(paper, DOWN, buff=0.25)
        self.at("paper", card.animate.shift(LEFT * 2.6),
                LaggedStart(*[FadeIn(p, shift=LEFT * 0.4) for p in pages], lag_ratio=0.12),
                run_time=1.2)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.15), FadeIn(title), run_time=1.0)
        self.caption("an eight page paper about counting primes", run_time=0.4)
        self.at("sentence", FadeIn(glow), Circumscribe(lines[5], color=theme.HIGHLIGHT, buff=0.05),
                run_time=0.9)
        quote = VGroup(Text("\u201csehr wahrscheinlich\u201d", font_size=30, slant="ITALIC",
                            color=theme.HIGHLIGHT),
                       Text("\u201cvery likely\u201d", font_size=26, color=theme.TEXT)
                       ).arrange(DOWN, buff=0.12).move_to(UP * 2.5 + RIGHT * 2.2)
        self.at("likely", FadeIn(quote, shift=DOWN * 0.15), run_time=0.7)
        self.caption("\u2026then set it aside", "aside",
                     paper.animate.rotate(-0.12).shift(RIGHT * 0.3),
                     glow.animate.rotate(-0.12).shift(RIGHT * 0.3), run_time=0.8)
        # The paper slowly slides into the drawer of history.
        self.play(VGroup(paper, glow).animate.scale(0.8).shift(RIGHT * 0.5 + DOWN * 0.4),
                  quote.animate.shift(UP * 0.15), rate_func=rate_functions.ease_in_out_sine,
                  run_time=2.6)
        # "more than 160 years later": the year counts up.
        yr = DecimalNumber(1859, num_decimal_places=0, group_with_commas=False, font_size=72,
                           color=theme.TEXT).move_to(year)
        self.remove(year)
        self.add(yr)
        old_cap, self._caption = self._caption, None
        self.at("later", FadeOut(quote), FadeOut(title), FadeOut(card), FadeOut(old_cap),
                ChangeDecimalToValue(yr, 2026, rate_func=rate_functions.ease_in_out_sine),
                run_time=1.8)
        stamp = Text("STILL UNPROVED", font_size=30, color=theme.ZERO, weight="BOLD")
        stamp.rotate(0.12).move_to(paper).shift(DOWN * 0.1)
        self.at("unproved", FadeIn(stamp, scale=1.6), run_time=0.4)
        rh = Text("The Riemann Hypothesis", font_size=40, color=theme.TEXT).move_to(UP * 0.2 + LEFT * 2.9)
        self.at("rh", Write(rh), run_time=1.2)
        prize = DecimalNumber(0, num_decimal_places=0, group_with_commas=True, font_size=46,
                              color=theme.PRIME)
        dollar = Text("$", font_size=44, color=theme.PRIME)
        pz = VGroup(dollar, prize).arrange(RIGHT, buff=0.1).next_to(rh, DOWN, buff=0.5)
        clay = Text("Clay Millennium Prize", font_size=22, color=theme.MUTED).next_to(pz, DOWN, buff=0.15)
        self.at("prize", FadeIn(pz), FadeIn(clay), run_time=0.4)
        self.play(ChangeDecimalToValue(prize, 1_000_000, rate_func=rate_functions.ease_out_cubic),
                  run_time=2.6)
        self.play(Circumscribe(pz, color=theme.PRIME, buff=0.15), run_time=1.8)
        self.caption("the most important open problem in mathematics", "important",
                     Indicate(rh, color=theme.HIGHLIGHT, scale_factor=1.05), run_time=1.0)
        self.hold(1.0, reserve=1.1)
        self.clear_caption(run_time=0.3)
        self.play(FadeOut(VGroup(yr, rh, pz, clay, stamp, paper, glow)), run_time=0.8)
        self.record_anchor("prime_line_dim", line, "end")
        self.finish()


SCARY = ["zeta function", "complex numbers", "analytic continuation", "critical line",
         "non-trivial zeros"]


class IntroPromise(SyncedScene):
    scene_id = "intro_promise"

    def construct(self):
        ax = stage()
        line = VGroup(ax.x_axis, prime_dots(ax))
        dimmed(line)
        self.add(line)
        self.record_anchor("prime_line_dim", line, "start")
        fresh_ax = stage()
        fresh = VGroup(fresh_ax.x_axis, prime_dots(fresh_ax))
        self.at("wonderful", Transform(line, fresh), run_time=1.2)
        words = VGroup(*[Text(w, font_size=30, color=theme.MUTED) for w in SCARY])
        pos = [UP * 2.6 + LEFT * 4, UP * 2.0 + RIGHT * 3.2, UP * 1.2 + LEFT * 2.2,
               UP * 2.8 + RIGHT * 0.6, UP * 1.0 + RIGHT * 4.3]
        for w, p in zip(words, pos):
            w.move_to(p)
        self.at("scary", LaggedStart(*[FadeIn(w, shift=DOWN * 0.3) for w in words], lag_ratio=0.2),
                run_time=1.4)
        self.play(LaggedStart(*[w.animate(rate_func=rate_functions.there_and_back).shift(UP * 0.2)
                                for w in words], lag_ratio=0.3), run_time=2.4)
        # Underneath the vocabulary: the real question.
        self.caption("how evenly are the primes spread out?", "evenly",
                     LaggedStart(*[FadeOut(w, shift=DOWN * 1.5) for w in words], lag_ratio=0.1),
                     run_time=1.2)
        ps = [p for p in PRIMES if p <= 40]
        gaps = VGroup(*[Line(ax.c2p(a, 0) + UP * 0.35, ax.c2p(b, 0) + UP * 0.35,
                             color=theme.HIGHLIGHT, stroke_width=3)
                        for a, b in zip(ps, ps[1:])])
        self.play(LaggedStart(*[Create(g) for g in gaps], lag_ratio=0.25), run_time=2.0)
        self.at("wild", LaggedStart(*[g.animate.shift(UP * 0.25 * (1 if i % 2 else -0.6))
                                      for i, g in enumerate(gaps)], lag_ratio=0.1), run_time=1.0)
        # "music": an illustrative wave flows above the line.
        x0, x1 = ax.c2p(0, 0)[0], ax.c2p(40, 0)[0]
        y0 = ax.c2p(0, 0)[1] + 1.4
        phase = ValueTracker(0.0)
        wave = always_redraw(lambda: FunctionGraph(
            lambda x: y0 + 0.4 * np.sin(2.0 * x - phase.get_value()), x_range=[x0, x1],
            color=theme.CURVE, stroke_width=theme.STROKE))
        self.at("music", FadeOut(gaps), FadeIn(wave), run_time=0.8)
        # The wave keeps flowing at a steady rate until "start".
        phase.add_updater(lambda m, dt: m.increment_value(4.0 * dt))
        self.add(phase)
        self.caption("a kind of music (we'll see what this means)", run_time=0.5)
        self.motion_window("music_wave", self.cue("music"), self.cue("start"))
        self.caption("by the end: see the music", "see", run_time=0.5)
        self.caption("and understand what the hypothesis claims", "understand", run_time=0.5)
        self.caption("only school math needed", "school", run_time=0.5)
        phase.clear_updaters()
        wave.clear_updaters()
        self.at("start", FadeOut(wave), run_time=0.8)
        self.play(LaggedStart(*[Indicate(d, color=theme.PRIME, scale_factor=1.6) for d in line[1]],
                              lag_ratio=0.3), run_time=2.4)
        counter = count_readout(0)
        self.caption("first: count", "counting", FadeIn(counter, shift=DOWN * 0.15),
                     run_time=0.6)
        self.hold(0.6, reserve=0.4)
        self.clear_caption(run_time=0.4)
        self.record_anchor("count_start", VGroup(line, counter), "end")
        self.finish()
