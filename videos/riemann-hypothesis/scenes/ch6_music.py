"""Chapter 6: The music of the primes.

Layout: the strip of zeros shrinks to a narrow "keyboard" at the left edge
(x = -6.2); the plot of the staircase sits to its right, with a thin lane
under it where one zero's wave is shown on its own. Every curve comes from
data/waves.json (math/03_waves.py: the explicit formula with the first k
zeros) and data/music.json (math/08_music.py: long-range waves, the steps).

Scenes and the states they hand on:
  ch6_formula     -> wave_stage()     keyboard, axes, the cleaner staircase
  ch6_chord       -> clear screen     smooth waves make a sharp step
  ch6_wave_origin -> wave_stage()     where each wave comes from: c * sqrt(x) * cos(...)
  ch6_start       -> wave_plot(0)     plus the smooth line (no zeros)
  ch6_first_wave  -> wave_plot(1)     plus the first zero's wave in the lane
  ch6_more_waves  -> wave_plot(100)
  ch6_music       -> music_end()      keys, notes, pitch and loudness labels
  ch6_loudness    -> loud_end()       one wave over a long range, its band
  ch6_equivalence -> two_sides()      the map | counting, and the bridge
"""
import numpy as np
from manim import (DL, DR, DOWN, Brace, TransformMatchingShapes, config, LEFT, PI, RIGHT, UL, UP, ArcBetweenPoints, Arrow, Axes, Circle, Create,
                   DashedVMobject, DoubleArrow, FadeIn, FadeOut, GrowArrow, Indicate, LaggedStart,
                   Line, MathTex, Polygon, ReplacementTransform, Text, Transform, VGroup, VMobject,
                   TransformFromCopy, ValueTracker, always_redraw, smooth)

from anchors import data, headline
from ch3_error import coin, error_band, labelled_axes
from ch5_map import statement_end, strip_zeros
from mathvid import theme
from mathvid.emphasis import Indicate, Wiggle  # calm: colour only, no zoom
from mathvid.synced import SyncedScene

W = data("waves")
MU = data("music")
GAMMAS = data("zeros")["zeros_imag"]
X_HI = 24                         # the plot shows 0..24: steps wide enough to see a wave bend them
_KEEP = np.array(W["x"], float) <= X_HI
WX = np.array(W["x"], float)[_KEEP]
PSI_COLOR = theme.PRIME
WAVE = theme.CURVE_2              # the smooth line and the waves: green
KEY_X = -6.2
KEY_W = 0.7
LANE_Y, LANE_K = -1.95, 0.55      # the lane under the plot and its vertical scale
ORIGIN = np.array([-4.4, -0.9, 0])


def swap(old, new):
    return [FadeOut(old, shift=UP * 0.2, rate_func=lambda t: smooth(min(1.0, 2 * t))),
            FadeIn(new, shift=UP * 0.2, rate_func=lambda t: smooth(max(0.0, 2 * t - 1)))]


# --- the stage ---------------------------------------------------------------------
def keyboard():
    k = strip_zeros(width=KEY_W, x=KEY_X, y0=-2.45, y1=2.25, ruler=False)
    return k


def key_dot(kb, i):
    return kb[3][i]


def wave_axes():
    ax = Axes(x_range=[0, X_HI, 5], y_range=[0, X_HI, 5], x_length=10.8, y_length=3.25, tips=False,
              axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE, "include_ticks": True,
                           "tick_size": 0.05})
    ax.shift(ORIGIN - ax.c2p(0, 0))
    xl = VGroup(*[MathTex(str(v), font_size=20, color=theme.MUTED).next_to(ax.c2p(v, 0), DOWN, buff=0.12)
                  for v in (5, 10, 15, 20)])
    yl = VGroup(*[MathTex(str(v), font_size=20, color=theme.MUTED).next_to(ax.c2p(0, v), LEFT, buff=0.12)
                  for v in (5, 10, 15, 20)])
    ax.add(xl, yl)
    return ax


def _jumps():
    return [st for st in MU["steps"] if st["at"] <= X_HI]


def stair(ax, kind):
    """Both staircases on the same jump list (so one morphs into the other):
    pi steps up by 1 at primes only; psi by log p at every prime power."""
    pts, y = [ax.c2p(0, 0)], 0.0
    for st in _jumps():
        n = st["at"]
        pts.append(ax.c2p(n, y))
        if kind == "pi":
            y += 1.0 if st["power"] == 1 else 0.0
        else:
            y += st["log_p"]
        pts.append(ax.c2p(n, y))
    pts.append(ax.c2p(X_HI, y))
    m = VMobject(color=PSI_COLOR, stroke_width=3.5)
    m.set_points_as_corners(pts)
    return m


def step_mid(ax, n):
    y = 0.0
    for st in _jumps():
        if st["at"] == n:
            return ax.c2p(n, y + st["log_p"] / 2)
        y += st["log_p"]


def prime_ticks(ax):
    return VGroup(*[Line(ax.c2p(st["at"], 0) + DOWN * 0.07, ax.c2p(st["at"], 0) + UP * 0.07,
                         color=theme.PRIME, stroke_width=3)
                    for st in _jumps() if st["power"] == 1])


def approx(ax, k):
    m = VMobject(color=WAVE, stroke_width=3.5)
    ys = np.array(W["approx"][str(k)], float)[_KEEP]
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(WX, ys)])
    return m


def lane(ax):
    return Line([ax.c2p(0, 0)[0], LANE_Y, 0], [ax.c2p(X_HI, 0)[0], LANE_Y, 0], color=theme.GRID, stroke_width=2)


def lane_wave(ax, i):
    m = VMobject(color=WAVE, stroke_width=3)
    ys = np.array(W["single_waves"][str(i)], float)[_KEEP]
    m.set_points_as_corners([[ax.c2p(x, 0)[0], LANE_Y + LANE_K * y, 0] for x, y in zip(WX, ys)])
    return m


def counter(k):
    """'Zeros Used: k' with the number as its own piece, so only the number
    changes (morphing the whole line garbled the digit)."""
    lab = headline("Zeros Used:", size=34)
    n = MathTex(str(k), font_size=40, color=theme.TEXT)
    g = VGroup(lab, n).arrange(RIGHT, buff=0.2, aligned_edge=DOWN)
    return g.move_to(UP * theme.TITLE_Y)


def recount(cnt, k):
    """Animations that change the counter to k: the old number rises out, the
    new one rises in, the label slides to stay centred. Call settle() after."""
    new = counter(k)
    return [cnt[0].animate.move_to(new[0]), FadeOut(cnt[1], shift=UP * 0.2),
            FadeIn(new[1], shift=UP * 0.2)], new


def merge(scene, wave, curve, target, extra=()):
    """The wave travels up and merges into the curve: a copy of it morphs into
    the new curve while the curve bends into the same shape (owner: "a proper
    merging", not a fade). Follow with unghost() to fade the copy out."""
    ghost = wave.copy()
    scene._ghost = ghost
    return [Transform(ghost, target.copy()), Transform(curve, target), *extra]


def unghost(scene):
    """The copy now lies exactly on the curve: fade it out gently (removing it
    at once would drop the doubled brightness in one frame)."""
    g = scene._ghost
    scene._ghost = None
    return [FadeOut(g)]


def settle(scene, cnt, new):
    """After recount: the group holds the new number."""
    scene.remove(cnt[1])
    cnt.remove(cnt[1])
    cnt.add(new[1])


def wave_stage():
    """ch6_formula -> ch6_start."""
    ax = wave_axes()
    return VGroup(keyboard(), ax, stair(ax, "psi"), prime_ticks(ax))


def wave_plot(k):
    st = wave_stage()
    return VGroup(st, approx(st[1], k), counter(k))


def keys(kb):
    """The zeros as piano keys: short bars across the band."""
    return VGroup(*[Line(d.get_center() + LEFT * KEY_W / 2, d.get_center() + RIGHT * KEY_W / 2,
                         color=theme.ZERO, stroke_width=5) for d in kb[3]])


def _scattered(m):
    """A group of separate small marks (dots, ticks): indicate them one by one."""
    from manim import Dot
    return isinstance(m, VGroup) and len(m) > 2 and all(isinstance(x, (Dot, Line)) for x in m)


def each(group, color=None, scale=1.5, lag=0.08):
    """Indicate every member in place (Indicate on a whole group would scale
    the group about its center and push the members apart)."""
    return LaggedStart(*[Indicate(m, color=color or theme.TEXT, scale_factor=scale) for m in group],
                       lag_ratio=lag)


class Ch6Scene(SyncedScene):
    def fill(self, cue, *mobs, color=None, m=0.05, scale=1.04):
        t = self.cue(cue) - self.now - m
        if t < 0.25:
            return
        n = max(1, int(np.ceil(t / 1.6)))
        scale = max(scale, 1.06)   # a visible pulse: QA counts a stretch with no moving pixel as still
        for _ in range(n):
            self.play(*[each(x, color, max(scale, 1.4)) if _scattered(x) else
                        Indicate(x, color=color or theme.TEXT, scale_factor=scale) for x in mobs],
                      run_time=t / n)


# --- ch6_formula ---------------------------------------------------------------------
class Ch6Formula(Ch6Scene):
    scene_id = "ch6_formula"

    def construct(self):
        sz, stairs = statement_end()
        self.add(sz, stairs)
        self.record_anchor("statement_end", statement_end(), "start")
        self.wait_until(0.3)
        self.play(Indicate(stairs[1], color=theme.PRIME, scale_factor=1.0), run_time=1.4)
        self.fill("zeros", sz[2], color=theme.CRITICAL_LINE, scale=1.0)
        # "The zeros of the zeta function can be used to build the prime staircase."
        self.at("zeros", each(sz[3], theme.ZERO, 1.6), run_time=1.2)
        self.fill("build", sz[2], color=theme.CRITICAL_LINE, scale=1.0)
        stage = wave_stage()
        kb, ax, psi, ticks = stage
        pi = stair(ax, "pi")
        head = headline("The Zeros Build the Prime Staircase", size=34)
        t0 = self.now
        # A clean crossfade (owner, 2026-12-18: the squashing morph looked broken):
        # the old picture leaves completely, then the new stage arrives.
        self.at("build", FadeOut(VGroup(sz, stairs)), run_time=0.6)
        self.play(FadeIn(kb), FadeIn(ax), Create(pi), FadeIn(head, shift=DOWN * 0.1), run_time=1.0)
        self.motion_window("to_wave_stage", t0, self.now)
        # "Exactly."
        self.at("exactly", Indicate(head, color=theme.TEXT, scale_factor=1.06), run_time=1.0)
        self.fill("different", pi, color=theme.PRIME, scale=1.0)
        # "We'll use a slightly different version of the staircase..."
        head2 = headline("A Cleaner Version: Same Steps, New Heights", size=34)
        self.at("different", *swap(head, head2), run_time=0.8)
        self.play(Transform(pi, psi), run_time=1.8)
        # What the new heights are (owner, 2026-12-19): a quiet note, no new words.
        note = step_note()
        self.play(FadeIn(note), run_time=min(0.8, max(0.3, self.cue("primes") - self.now - 0.1)))
        self.fill("primes", pi, color=theme.PRIME, scale=1.0)
        # "...but the steps are still at the primes,"
        self.at("primes", LaggedStart(*[FadeIn(t) for t in ticks], lag_ratio=0.15), run_time=1.6)
        self.play(each(ticks, theme.PRIME, 1.6), run_time=1.0)
        self.fill("four", pi, color=theme.PRIME, scale=1.0)
        # "...plus a few small extra steps at prime powers, like four, eight, and nine."
        rings = VGroup()
        for cue, n in (("four", 4), ("eight", 8), ("nine", 9)):
            r = VGroup(Circle(radius=0.2, color=theme.HIGHLIGHT, stroke_width=3).move_to(step_mid(ax, n)),
                       MathTex(str(n), font_size=28, color=theme.HIGHLIGHT))
            r[1].next_to(r[0], UL, buff=0.02)
            rings.add(r)
            self.at(cue, Create(r[0]), FadeIn(r[1]), run_time=0.5)
        self.play(Indicate(rings, color=theme.HIGHLIGHT, scale_factor=1.15), FadeOut(note),
                  run_time=max(0.3, self.remaining() - 0.05))
        self.remove(pi)
        self.add(psi)
        self.record_anchor("wave_stage", wave_stage(), "end")
        self.finish()


def step_note():
    """Small print for the cleaner staircase: what each step adds."""
    t = MathTex(r"\text{each step at } p,\ p^2,\ p^3,\ \dots \text{ rises by } \ln p"
                r"\qquad \text{(so 4 and 8 add } \ln 2\text{, and 9 adds } \ln 3\text{)}",
                font_size=24, color=theme.MUTED)
    t.to_corner(DL, buff=0.35).set_y(theme.SAFE_BOTTOM + 0.05 + t.height / 2)
    return t


def formula_extras(ax):
    head = headline("A Cleaner Version: Same Steps, New Heights", size=34)
    rings = VGroup()
    for n in (4, 8, 9):
        r = VGroup(Circle(radius=0.2, color=theme.HIGHLIGHT, stroke_width=3).move_to(step_mid(ax, n)),
                   MathTex(str(n), font_size=28, color=theme.HIGHLIGHT))
        r[1].next_to(r[0], UL, buff=0.02)
        rings.add(r)
    return head, rings


# --- ch6_chord: smooth waves can build a sharp step -------------------------------------
SW = data("step_waves")
SX = np.array(SW["x"], float)
S_STEP = np.array(SW["step"], float)
S_WAVES = np.array(SW["waves"], float)
CH_W, CH_H, CH_C = 10.0, 2.6, np.array([0.0, 0.75, 0])
LANE_C, LANE_H = np.array([0.0, -2.15, 0]), 1.0


def ch_point(x, y, center=CH_C, h=CH_H, y0=-0.25, y1=1.25):
    return center + np.array([(x / SW["x_max"] - 0.5) * CH_W, ((y - y0) / (y1 - y0) - 0.5) * h, 0])


def ch_axes():
    base = Line(ch_point(0, 0), ch_point(SW["x_max"], 0), color=theme.MUTED, stroke_width=1.5)
    lane = Line(LANE_C + LEFT * CH_W / 2, LANE_C + RIGHT * CH_W / 2, color=theme.GRID, stroke_width=1.5)
    step = VMobject(stroke_color=theme.MUTED, stroke_width=2.5)
    step.set_points_as_corners([ch_point(x, y) for x, y in zip(SX, S_STEP)])
    step = DashedVMobject(step, num_dashes=90)
    lab = Text("the step we want", font_size=20, color=theme.MUTED).move_to(ch_point(SW["x_max"] * 0.375, 0.55))
    lane_lab = Text("the wave being added", font_size=20, color=theme.MUTED).next_to(lane, UP, buff=0.75).align_to(lane, LEFT)
    return VGroup(base, lane, step, lab, lane_lab)


def ch_sum(n):
    """The sum of the first n waves (n may be fractional: the last one fades in)."""
    k = int(np.floor(n))
    y = 0.5 + S_WAVES[:k].sum(axis=0)
    if k < len(S_WAVES):
        y = y + (n - k) * S_WAVES[k]
    m = VMobject(stroke_color=WAVE, stroke_width=3.5)
    m.set_points_as_corners([ch_point(x, v) for x, v in zip(SX, y)])
    return m


def ch_wave(k):
    """Wave number k on the lane: smaller and faster as k grows (heights shown
    on a gentler scale so the small ones stay visible)."""
    amp = 0.55 * (1 / (2 * k + 1)) ** 0.5
    v = S_WAVES[k] / np.abs(S_WAVES[k]).max() * amp
    m = VMobject(stroke_color=theme.CRITICAL_LINE, stroke_width=2.5)
    m.set_points_as_corners([LANE_C + np.array([(x / SW["x_max"] - 0.5) * CH_W, y, 0]) for x, y in zip(SX, v)])
    return m


class Ch6Chord(Ch6Scene):
    scene_id = "ch6_chord"

    def construct(self):
        stage = wave_stage()
        kb, ax, psi, ticks = stage
        head, rings = formula_extras(ax)
        self.add(stage, head, rings)
        self.record_anchor("wave_stage", wave_stage(), "start")
        # "But how can smooth waves ever make sharp steps?"
        q = headline("Smooth Waves, Sharp Steps?", size=36)
        axes = ch_axes()
        self.play(FadeOut(VGroup(stage, rings)), *swap(head, q), run_time=0.9)
        self.at("sharp", FadeIn(axes[0]), Create(axes[2]), FadeIn(axes[3]), run_time=1.0)
        self.fill("sine", axes[2], color=theme.TEXT)
        # "Start with one smooth wave."
        cur = ch_sum(1)
        w0 = ch_wave(0)
        self.at("sine", FadeIn(axes[1]), FadeIn(axes[4]), Create(w0), run_time=0.8)
        self.play(TransformFromCopy(w0, cur), run_time=min(1.2, max(0.4, self.cue("second") - self.now - 0.05)))
        self.fill("second", cur, color=theme.TEXT)
        # "Add a smaller, faster wave, then a third."
        lane_w = w0
        for k, c, nxt in ((1, "second", "third"), (2, "third", "corners")):
            w = ch_wave(k)
            g = self.cue(nxt) - self.cue(c)
            self.at(c, FadeOut(lane_w), Create(w), run_time=min(0.8, 0.4 * g))
            self.play(Transform(cur, ch_sum(k + 1)), run_time=max(0.3, min(1.2, self.cue(nxt) - self.now - 0.05)))
            lane_w = w
        # "Each new wave fixes a little more, and the sum sharpens into a step."
        n = ValueTracker(3.0)
        live = always_redraw(lambda: ch_sum(n.get_value()))
        self.remove(cur)
        self.add(live)
        # The lane empties: the waves now come too fast to show one by one.
        self.at("corners", FadeOut(lane_w), FadeOut(axes[4]), run_time=0.4)
        self.play(n.animate(rate_func=smooth).set_value(len(S_WAVES) - 0.001),
                  run_time=max(0.5, self.cue("chord") - self.now - 0.05))
        live.clear_updaters()
        # "It's like a chord on a piano: a few pure notes, played together."
        h2 = headline("A Chord: Pure Notes, Played Together", size=34)
        self.at("chord", *swap(q, h2), run_time=0.8)
        notes = VGroup(*[ch_wave(k) for k in range(3)])
        for i, w in enumerate(notes):
            w.set_stroke(opacity=0.8 - 0.2 * i)
        self.play(LaggedStart(*[Create(w) for w in notes], lag_ratio=0.3),
                  run_time=max(0.4, min(1.8, self.cue("each") - self.now - 0.05)))
        self.fill("each", live, color=theme.TEXT)
        # "Each zero gives one wave, and together they build the steps of the primes."
        h3 = headline("Each Zero Gives One Wave", size=34)
        self.at("each", *swap(h2, h3), run_time=0.8)
        self.fill("together", live, notes, color=theme.TEXT)
        # Ends on a clear screen: ch6_wave_origin follows (owner, 2026-12-19).
        self.at("together", FadeOut(VGroup(live, notes, axes)), FadeOut(h3),
                run_time=max(0.8, self.timeline["duration"] - self.cue("together") - 0.1))
        self.record_anchor("clear", VGroup(), "end")
        self.finish()


# --- ch6_wave_origin: where each wave comes from (owner, 2026-12-19) ---------------------
# Elegant, not derived: x^rho/rho -> pair with the mirror -> c * sqrt(x) * cos(...).
# The small print bottom-left says exactly what math/03_waves.py computes.
OG = W["origin"]
OG_X, OG_Y = np.array(OG["x"], float), np.array(OG["wave"], float)
OG_C, OG_W, OG_H = np.array([0.3, -0.95, 0]), 11.0, 0.68   # plot centre, width, units per wave unit
F_Y = 1.75                                                   # the formula line


def og_point(x, y):
    return OG_C + np.array([(x - 1) / (OG_X[-1] - 1) * OG_W - OG_W / 2, y * OG_H, 0])


def og_curve(ys, color, width=3.0):
    m = VMobject(stroke_color=color, stroke_width=width)
    m.set_points_as_corners([og_point(x, y) for x, y in zip(OG_X, ys)])
    return m


def og_plot():
    base = Line(og_point(1, 0), og_point(OG_X[-1], 0), color=theme.MUTED, stroke_width=theme.THIN_STROKE)
    env = np.sqrt(OG_X) * OG["envelope_k"]
    band = VGroup(*[DashedVMobject(og_curve(s * env, theme.CRITICAL_LINE, 2.0), num_dashes=60) for s in (1, -1)])
    return base, band, og_curve(OG_Y, WAVE)


def og_bracket(x0, x1, y):
    a, b = og_point(x0, y), og_point(x1, y)
    t = UP * 0.07
    return VGroup(Line(a, b, color=theme.TEXT, stroke_width=2), Line(a - t, a + t, color=theme.TEXT, stroke_width=2),
                  Line(b - t, b + t, color=theme.TEXT, stroke_width=2))


def origin_notes():
    n1 = MathTex(r"c_\rho = -\frac{2}{|\rho|} \approx -\frac{2}{\gamma}, \quad"
                 r"\varphi_\rho = \arg\rho \ (\approx 88^\circ \text{ for the first zero}),"
                 r"\quad \rho = \tfrac12 + i\gamma \text{ and its mirror combined}",
                 font_size=22, color=theme.MUTED)
    n2 = MathTex(r"\text{exact: } \psi(x) = x - \sum_\rho \frac{x^\rho}{\rho} - \ln 2\pi"
                 r" - \tfrac12 \ln\left(1 - x^{-2}\right)", font_size=22, color=theme.MUTED)
    g = VGroup(n1, n2).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    g.to_corner(DL, buff=0.35).set_y(theme.SAFE_BOTTOM + 0.05 + g.height / 2)
    return g


def part2_note():
    t = VGroup(*[Text(s, font_size=18, color=theme.MUTED) for s in
                 ("Where does this come from?", "Want a Part 2 on it?", "Tell me in the comments.")])
    t.arrange(DOWN, aligned_edge=RIGHT, buff=0.08)
    return t.to_corner(UP + RIGHT, buff=0.4)


class Ch6WaveOrigin(Ch6Scene):
    scene_id = "ch6_wave_origin"

    def construct(self):
        self.record_anchor("clear", VGroup(), "start")
        head = headline("Where Each Wave Comes From", size=34)
        self.play(FadeIn(head, shift=DOWN * 0.1), run_time=0.8)
        # "Riemann's formula hands every zero one simple term: x to the power rho, over rho."
        f1 = MathTex(r"-\,\frac{x^{\rho}}{\rho}", font_size=60, color=theme.TEXT).move_to([0, F_Y, 0])
        p2 = part2_note()   # stays, top right, for the whole beat
        self.fill("term", head, color=theme.TEXT, scale=1.0)
        self.at("term", FadeIn(f1, shift=UP * 0.1), run_time=0.9)
        self.play(FadeIn(p2), run_time=0.8)
        self.fill("pair", f1, color=theme.ZERO, scale=1.0)
        # "Pair a zero with its mirror image, and the two terms combine..."
        f2 = MathTex(r"-\left(\frac{x^{\rho}}{\rho} + \frac{x^{\bar\rho}}{\bar\rho}\right)",
                     font_size=60, color=theme.TEXT).move_to([0, F_Y, 0])
        self.at("pair", TransformMatchingShapes(f1, f2), run_time=1.2)
        self.fill("wave", f2, color=theme.TEXT, scale=1.0)
        # "...into a real wave, with three parts."
        f3 = MathTex(r"c_\rho", r"\,\cdot\,", r"\sqrt{x}", r"\,\cdot\,", r"\cos(\gamma \ln x - \varphi_\rho)",
                     font_size=60, color=theme.TEXT).move_to([0, F_Y, 0])
        notes = origin_notes()
        base, band, wv = og_plot()
        self.at("wave", TransformMatchingShapes(f2, f3), run_time=1.2)
        self.play(FadeIn(notes), FadeIn(base), Create(wv), run_time=max(0.5, min(1.6, self.cue("size") - self.now - 0.05)))
        # "A fixed number for each zero, which sets its size."
        def label(i, *lines, color):
            br = Brace(f3[i], DOWN, buff=0.08, color=color)
            t = VGroup(*lines).arrange(DOWN, buff=0.06).next_to(br, DOWN, buff=0.08)
            return br, t
        br1, l1 = label(0, Text("fixed size", font_size=20, color=theme.HIGHLIGHT),
                        Text("for each zero", font_size=20, color=theme.HIGHLIGHT), color=theme.HIGHLIGHT)
        self.at("size", f3[0].animate.set_color(theme.HIGHLIGHT), Create(br1), FadeIn(l1), run_time=0.9)
        self.fill("sqrt", f3[0], color=theme.HIGHLIGHT, scale=1.0)
        # "The square root of x, so the wave slowly grows. That one half is the center line again."
        half = MathTex(r"x^{1/2}", font_size=26, color=theme.CRITICAL_LINE)
        br2, l2 = label(2, Text("slow growth", font_size=20, color=theme.CRITICAL_LINE), half, color=theme.CRITICAL_LINE)
        self.at("sqrt", f3[2].animate.set_color(theme.CRITICAL_LINE), Create(br2), FadeIn(l2), Create(band),
                run_time=1.0)
        self.fill("half", f3[2], band, color=theme.CRITICAL_LINE, scale=1.0)
        self.at("half", Indicate(half, color=theme.TEXT, scale_factor=1.0), run_time=0.9)
        self.fill("cosine", band, color=theme.CRITICAL_LINE, scale=1.0)
        # "And a cosine, whose speed is set by the zero's height."
        br3, l3 = label(4, Text("the wiggle: its speed is", font_size=20, color=WAVE),
                        MathTex(r"\gamma = \text{the zero's height}", font_size=24, color=WAVE), color=WAVE)
        self.at("cosine", f3[4].animate.set_color(WAVE), Create(br3), FadeIn(l3),
                Indicate(wv, color=theme.TEXT, scale_factor=1.0), run_time=1.0)
        self.fill("slow", wv, color=WAVE, scale=1.0)
        # "The logarithm of x grows slowly, so the wiggles slowly stretch out as we go."
        pk = OG["peaks"]
        ytop = OG["envelope_k"] * np.sqrt(60) + 0.15
        b_early = og_bracket(pk[3], pk[4], ytop * 0.55)
        b_late = og_bracket(pk[7], pk[8], ytop)
        st = Text("the wiggles slowly stretch out", font_size=20, color=theme.TEXT)
        st.next_to(og_point((pk[4] + pk[7]) / 2, ytop), UP, buff=0.05)
        self.at("slow", Indicate(f3[4], color=theme.TEXT, scale_factor=1.0), Create(b_early), run_time=1.0)
        self.fill("stretch", b_early, color=theme.TEXT, scale=1.0)
        self.at("stretch", Create(b_late), FadeIn(st), run_time=1.0)
        self.play(Indicate(VGroup(b_early, b_late), color=WAVE, scale_factor=1.0),
                  run_time=max(0.3, min(1.4, self.remaining() - 1.3)))
        # Hand over to the staircase stage of ch6_start.
        self.play(FadeOut(VGroup(head, f3, br1, l1, br2, l2, br3, l3, notes, p2, base, band, wv, b_early, b_late, st)),
                  FadeIn(wave_stage()), run_time=max(0.4, self.remaining() - 0.05))
        self.record_anchor("wave_stage", wave_stage(), "end")
        self.finish()


# --- ch6_start -------------------------------------------------------------------------
class Ch6Start(Ch6Scene):
    scene_id = "ch6_start"

    def construct(self):
        stage = wave_stage()
        kb, ax, psi, ticks = stage
        self.add(stage)
        self.record_anchor("wave_stage", wave_stage(), "start")
        # "Start with a smooth line, without any steps."
        c0 = approx(ax, 0)
        self.at("smooth", Create(c0), run_time=2.2)
        self.play(Indicate(c0, color=WAVE, scale_factor=1.0), run_time=1.2)
        self.fill("nozeros", c0, color=WAVE, scale=1.0)
        # "This is the prediction you'd make with no zeros at all."
        cnt = counter(0)
        self.at("nozeros", FadeIn(cnt, shift=DOWN * 0.1), kb[3].animate.set_opacity(0.3), run_time=0.8)
        self.play(kb[3].animate.set_opacity(1.0), run_time=0.9)
        # "It's Gauss's idea again, the smooth average."
        g = Text("Gauss's smooth average", font_size=24, color=WAVE).move_to([3.0, -0.45, 0])
        self.at("gauss", FadeIn(g, shift=UP * 0.1), Indicate(c0, color=WAVE, scale_factor=1.0), run_time=1.0)
        self.play(Indicate(g, color=WAVE, scale_factor=1.05), run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("wave_plot_0", wave_plot(0), "end")
        self.finish()


def gauss_label():
    return Text("Gauss's smooth average", font_size=24, color=WAVE).move_to([3.0, -0.45, 0])


def zero_label(kb, i):
    d = key_dot(kb, i)
    return MathTex(f"{GAMMAS[i]:.2f}", font_size=25, color=theme.ZERO).next_to(d, RIGHT, buff=0.42)


# --- ch6_first_wave ---------------------------------------------------------------------
class Ch6FirstWave(Ch6Scene):
    scene_id = "ch6_first_wave"

    def construct(self):
        wp = wave_plot(0)
        (kb, ax, psi, ticks), c, cnt = wp
        g = gauss_label()
        self.add(wp, g)
        self.record_anchor("wave_plot_0", wave_plot(0), "start")
        self.wait_until(0.3)
        self.play(FadeOut(g), run_time=0.6)
        self.fill("first", c, color=WAVE, scale=1.0)
        # "Now take the first zero, fourteen point one three."
        zl = zero_label(kb, 0)
        self.at("first", FadeIn(zl, shift=LEFT * 0.1), Indicate(key_dot(kb, 0), color=theme.ZERO, scale_factor=2.0),
                run_time=1.0)
        self.play(Indicate(key_dot(kb, 0), color=theme.ZERO, scale_factor=2.0), run_time=1.0)
        self.fill("wave", zl, color=theme.ZERO, scale=1.1)
        # "It contributes a wave."
        ln, wv = lane(ax), lane_wave(ax, 1)
        tag = Text("its wave", font_size=20, color=WAVE).next_to(ln.get_end(), UP, buff=0.55).shift(LEFT * 0.4)
        self.at("wave", Create(ln), Create(wv), FadeIn(tag), run_time=0.9)
        # "Its height above the center line sets how fast the wave wiggles."
        hl = Text("height of the zero → how fast it wiggles", font_size=22, color=theme.TEXT)
        hl.move_to([2.0, -3.15, 0])      # in clear space under the lane, not on the curves
        self.at("height", FadeIn(hl, shift=UP * 0.1), run_time=0.8)
        self.play(Indicate(wv, color=theme.TEXT, scale_factor=1.0), Indicate(zl, color=theme.ZERO, scale_factor=1.15),
                  run_time=1.4)
        self.fill("add", wv, color=WAVE, scale=1.0)
        # "Let's add that wave to the smooth line."
        c1 = approx(ax, 1)
        # The wave itself travels up and merges into the line: a copy of it
        # morphs into the new curve while the line bends into the same shape.
        ra, new = recount(cnt, 1)
        self.at("add", FadeOut(hl), *merge(self, wv, c, c1, ra), run_time=1.2)
        settle(self, cnt, new)
        self.play(*unghost(self), run_time=0.4)
        self.fill("look", c, color=WAVE, scale=1.0)
        # "Look. The curve starts to bend toward the steps."
        self.at("look", Indicate(c, color=theme.HIGHLIGHT, scale_factor=1.0), run_time=1.2)
        self.fill("bend", c, color=WAVE, scale=1.0)
        rings = VGroup(*[Circle(radius=0.22, color=theme.HIGHLIGHT, stroke_width=3).move_to(step_mid(ax, n))
                         for n in (2, 3, 5, 7)])
        self.at("bend", LaggedStart(*[Create(r) for r in rings], lag_ratio=0.25), run_time=1.0)
        self.play(Indicate(c, color=WAVE, scale_factor=1.0), run_time=max(0.3, self.remaining() - 0.7))
        self.play(FadeOut(rings), run_time=max(0.2, self.remaining() - 0.05))
        self.record_anchor("wave_plot_1", wave_plot(1), "end")
        self.finish()


# --- ch6_more_waves ------------------------------------------------------------------------
class Ch6MoreWaves(Ch6Scene):
    scene_id = "ch6_more_waves"

    def construct(self):
        wp = wave_plot(1)
        (kb, ax, psi, ticks), c, cnt = wp
        ln, wv, zl = lane(ax), lane_wave(ax, 1), zero_label(kb, 0)
        tag = Text("its wave", font_size=20, color=WAVE).next_to(ln.get_end(), UP, buff=0.55).shift(LEFT * 0.4)
        self.add(wp, ln, wv, zl, tag)
        self.record_anchor("wave_plot_1", wave_plot(1), "start")
        dots = kb[3]
        more = Text("+ more above", font_size=18, color=theme.MUTED).next_to(kb, UP, buff=0.05)
        more.shift(RIGHT * 0.5)
        steps = [("second", 2, [1], 2), ("third", 3, [2], 3), ("fifth", 5, [3, 4], 5)]
        nxt = {"second": "third", "third": "fifth", "fifth": "ten"}
        for cue, k, idx, w in steps:
            # The new wave appears in the lane, then travels up into the curve.
            f = min(1.0, (self.cue(nxt[cue]) - self.cue(cue) - 0.08) / 1.45)
            self.at(cue, Transform(wv, lane_wave(ax, w)), *([FadeOut(zl)] if k == 2 else []),
                    *[Indicate(dots[i], color=theme.ZERO) for i in idx], run_time=0.45 * f)
            ra, new = recount(cnt, k)
            self.play(*merge(self, wv, c, approx(ax, k), ra), run_time=0.7 * f)
            settle(self, cnt, new)
            self.play(*unghost(self), run_time=0.3 * f)
        # "Ten waves. Twenty. One hundred."
        ra, new = recount(cnt, 10)
        self.at("ten", Transform(c, approx(ax, 10)), *ra, FadeOut(VGroup(ln, wv, tag)),
                LaggedStart(*[Indicate(dots[i], color=theme.ZERO, scale_factor=2.0) for i in range(5, 10)],
                            lag_ratio=0.15), run_time=1.0)
        settle(self, cnt, new)
        ra, new = recount(cnt, 20)
        self.at("twenty", Transform(c, approx(ax, 20)), *ra, FadeIn(more),
                LaggedStart(*[Indicate(dots[i], color=theme.ZERO, scale_factor=2.0) for i in range(10, len(dots))],
                            lag_ratio=0.15), run_time=0.85)
        settle(self, cnt, new)
        ra, new = recount(cnt, 100)
        self.at("hundred", Transform(c, approx(ax, 50)), *ra, run_time=0.8)
        settle(self, cnt, new)
        self.play(Transform(c, approx(ax, 100)), each(dots, theme.ZERO, 1.6, 0.04), run_time=1.0)
        self.fill("hugs", c, color=WAVE, scale=1.0)
        # "With every zero, the curve hugs the staircase more closely."
        self.at("hugs", Indicate(psi, color=theme.PRIME, scale_factor=1.04), run_time=1.4)
        self.play(Indicate(c, color=WAVE, scale_factor=1.0), run_time=1.4)
        self.fill("sharpen", c, psi, scale=1.0)
        # "The steps sharpen, right where the primes are."
        self.at("sharpen", each(ticks, theme.PRIME, 1.8, 0.12), run_time=1.4)
        self.play(FadeOut(more), Indicate(c, color=WAVE, scale_factor=1.0),
                  run_time=max(0.3, self.remaining() - 0.05))
        self.record_anchor("wave_plot_100", wave_plot(100), "end")
        self.finish()


# --- ch6_music --------------------------------------------------------------------------------
def music_labels(kb):
    pitch = Text("height = pitch", font_size=22, color=theme.TEXT).move_to([-3.0, 1.85, 0])
    loud = Text("distance from the center line = loudness", font_size=20, color=theme.TEXT)
    loud.next_to(pitch, DOWN, buff=0.25, aligned_edge=LEFT)
    return pitch, loud


class Ch6Music(Ch6Scene):
    scene_id = "ch6_music"

    def construct(self):
        wp = wave_plot(100)
        (kb, ax, psi, ticks), c, cnt = wp
        self.add(wp)
        self.record_anchor("wave_plot_100", wave_plot(100), "start")
        ks = keys(kb)
        self.wait_until(0.3)
        # The zeros become keys.
        self.play(ReplacementTransform(kb[3], ks), run_time=1.0)
        # "This is what people mean by the music of the primes."
        head = headline("The Music of the Primes", size=36, color=theme.CRITICAL_LINE)
        self.at("music", *swap(cnt, head), run_time=0.8)
        self.play(LaggedStart(*[Indicate(k, color=theme.TEXT, scale_factor=1.3) for k in ks], lag_ratio=0.08),
                  run_time=1.6)
        self.fill("note", head, color=theme.CRITICAL_LINE, scale=1.04)

        def ripple(k):
            r = Circle(radius=0.08, color=theme.ZERO, stroke_width=3).move_to(k.get_center())
            return r

        # "Each zero is a pure note."
        # (No expanding ripples: they popped in at full size. A calm glow instead.)
        ln, wv = lane(ax), lane_wave(ax, 1)
        self.at("note", Indicate(ks[0], color=theme.TEXT), Create(ln), Create(wv), run_time=1.2)
        self.fill("chord", wv, color=WAVE, scale=1.0)
        # "The primes are the chord you get when all the notes play together."
        self.at("chord", FadeOut(VGroup(ln, wv)),
                LaggedStart(*[Indicate(k, color=theme.TEXT) for k in ks], lag_ratio=0.08),
                Indicate(c, color=WAVE, scale_factor=1.0), run_time=1.8)
        self.play(Indicate(psi, color=theme.PRIME, scale_factor=1.0), run_time=1.0)
        self.fill("pitch", c, color=WAVE, scale=1.0)
        # "The height of each zero sets its pitch."
        pitch, loud = music_labels(kb)
        up = Arrow([KEY_X + 0.75, -1.6, 0], [KEY_X + 0.75, 1.6, 0], buff=0, color=theme.TEXT, stroke_width=3,
                   max_tip_length_to_length_ratio=0.06)
        self.at("pitch", FadeIn(pitch, shift=LEFT * 0.1), GrowArrow(up), run_time=0.8)
        self.play(LaggedStart(*[Indicate(k, color=theme.TEXT, scale_factor=1.3) for k in ks], lag_ratio=0.06),
                  run_time=1.6)
        self.fill("loud", pitch, scale=1.04)
        # "And the distance from the center line sets how loud the note grows..."
        y = ks[3].get_y()
        da = DoubleArrow([KEY_X, y + 0.18, 0], [KEY_X + KEY_W / 2, y + 0.18, 0], buff=0, color=theme.HIGHLIGHT,
                         stroke_width=3, tip_length=0.1)
        point = Arrow(loud.get_left() + LEFT * 0.05, da.get_right() + RIGHT * 0.05, buff=0.05, color=theme.HIGHLIGHT,
                      stroke_width=2.5, max_tip_length_to_length_ratio=0.08)
        self.at("loud", FadeIn(loud, shift=LEFT * 0.1), GrowArrow(da), FadeOut(up), run_time=0.8)
        self.play(GrowArrow(point), run_time=0.6)
        self.play(Indicate(da, color=theme.HIGHLIGHT, scale_factor=1.3), run_time=1.2)
        self.play(Indicate(loud, color=theme.TEXT, scale_factor=1.04), run_time=max(0.3, self.remaining() - 0.05))
        self.finish()


# --- ch6_loudness ------------------------------------------------------------------------------
LX = np.array(MU["x"], float)


def loud_axes():
    return labelled_axes(3000, -40, 40, x_len=10.8, y_len=4.5, center=(1.0, -0.15))


def trace(ax, ys, color, width=3.0, opacity=1.0):
    m = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    m.set_points_as_corners([ax.c2p(x, y) for x, y in zip(LX, ys)])
    return m


def loud_band(ax):
    env = np.array(MU["env_on"], float)
    up = [ax.c2p(x, e) for x, e in zip(LX, env)]
    lo = [ax.c2p(x, -e) for x, e in zip(LX, env)]
    lines = VGroup()
    for pts in (up, lo):
        m = VMobject(color=theme.CRITICAL_LINE, stroke_width=3)
        m.set_points_as_corners(pts)
        lines.add(DashedVMobject(m, num_dashes=60, dashed_ratio=0.6))
    fill = Polygon(*(up + lo[::-1]), stroke_width=0, fill_color=theme.CRITICAL_LINE, fill_opacity=0.08)
    lab = MathTex(r"\sqrt{x}", font_size=36, color=theme.CRITICAL_LINE).next_to(up[-1], UP, buff=0.15)
    return VGroup(fill, lines, lab)


def loud_end():
    """ch6_loudness -> ch6_equivalence: calm waves inside their band."""
    ax = loud_axes()
    return VGroup(keyboard_keys(), ax, loud_band(ax), trace(ax, MU["on_line"], WAVE),
                  VGroup(*[trace(ax, o, WAVE, 2, 0.45) for o in MU["others"]]))


def keyboard_keys():
    kb = keyboard()
    ks = keys(kb)
    return VGroup(kb[0], kb[1], kb[2], ks)


class Ch6Loudness(Ch6Scene):
    scene_id = "ch6_loudness"

    def construct(self):
        wp = wave_plot(100)
        (kb, ax0, psi, ticks), c, cnt = wp
        ks = keys(kb)
        head = headline("The Music of the Primes", size=36, color=theme.CRITICAL_LINE)
        pitch, loud = music_labels(kb)
        y = ks[3].get_y()
        da = DoubleArrow([KEY_X, y + 0.18, 0], [KEY_X + KEY_W / 2, y + 0.18, 0], buff=0, color=theme.HIGHLIGHT,
                         stroke_width=3, tip_length=0.1)
        self.add(kb[0], kb[1], kb[2], ks, ax0, psi, ticks, c, head, pitch, loud, da)
        self.wait_until(0.3)
        self.play(FadeOut(VGroup(ax0, psi, ticks, c, head, pitch, loud, da)), run_time=0.9)
        ax = loud_axes()
        self.play(FadeIn(ax), run_time=0.8)
        self.fill("online", ks[0], color=theme.TEXT, scale=1.5)
        # "A zero sitting on the center line, at one half, makes a wave..."
        on = trace(ax, MU["on_line"], WAVE)
        self.at("online", Indicate(ks[0], color=theme.TEXT, scale_factor=1.8), run_time=0.8)
        self.play(Create(on), run_time=self.cue("sqrt") - self.now - 0.1)
        # "...whose size grows like the square root of x."
        bd = loud_band(ax)
        self.at("sqrt", FadeIn(bd[0]), Create(bd[1]), FadeIn(bd[2]), run_time=1.4)
        self.fill("coin", bd[2], color=theme.CRITICAL_LINE, scale=1.15)
        # "That's exactly the coin flip rate we saw earlier."
        cl = VGroup(coin("H", r=0.2), Text("the coin-flip rate", font_size=22, color=theme.CURVE_2))
        cl.arrange(RIGHT, buff=0.15).move_to([-1.6, 1.75, 0])
        self.at("coin", FadeIn(cl, shift=DOWN * 0.1), Indicate(bd[1], color=theme.CRITICAL_LINE, scale_factor=1.0),
                run_time=1.0)
        self.fill("rogue", on, color=WAVE, scale=1.0)
        # "But imagine a single rogue zero, sitting off the line, at say zero point seven."
        gy = ks[0].get_y()
        ghost = Circle(radius=0.09, color=theme.ZERO, stroke_width=3).move_to([KEY_X + 0.2 * KEY_W * 1.0, gy, 0])
        ghost.move_to([KEY_X + (MU["rogue_beta"] - 0.5) * KEY_W, gy, 0])
        badge = Text("HYPOTHETICAL", font_size=15, color=theme.HIGHLIGHT).next_to(ghost, DOWN, buff=0.2)
        # Centred under the strip, but never past the left edge (owner: it was cut off).
        badge.set_x(max(KEY_X, -config.frame_width / 2 + 0.35 + badge.width / 2))
        self.at("rogue", FadeOut(cl), FadeIn(ghost), FadeIn(badge), run_time=0.8)
        self.play(Indicate(ghost, color=theme.ZERO, scale_factor=1.8), run_time=1.0)
        self.fill("faster", ghost, badge, color=theme.HIGHLIGHT, scale=1.15)
        # "Its wave would grow like x to the power zero point seven..."
        rg = trace(ax, MU["rogue"], theme.ZERO)
        rl = MathTex(r"x^{0.7}", font_size=38, color=theme.ZERO).next_to(ax.c2p(3000, 34), LEFT, buff=0.2)
        self.at("faster", Create(rg), run_time=self.cue("further") - self.cue("faster") - 0.8)
        self.play(FadeIn(rl), run_time=0.6)
        # "As we go further out, that one note would drown out all the others."
        self.at("further", Indicate(rg, color=theme.ZERO, scale_factor=1.06), run_time=1.6)
        oth = VGroup(*[trace(ax, o, WAVE, 2, 0.45) for o in MU["others"]])
        self.at("drown", Create(oth), on.animate.set_stroke(opacity=0.6), run_time=1.2)
        self.play(Indicate(rg, color=theme.ZERO, scale_factor=1.0), run_time=1.2)
        # "The primes would bunch up and thin out in big, lopsided waves,"
        head2 = headline("Primes Would Bunch Up and Thin Out", size=34)
        even = np.linspace(-4.0, 0.6, 16)
        cl_x = np.concatenate([np.linspace(-4.0, -3.2, 6), np.linspace(-1.4, -0.9, 5), np.linspace(0.2, 0.6, 5)])
        from manim import Dot
        row = VGroup(*[Dot([x, 1.75, 0], radius=0.06, color=theme.PRIME) for x in even])
        row2 = VGroup(*[Dot([x, 1.75, 0], radius=0.06, color=theme.PRIME) for x in cl_x])
        im = Text("(imagined)", font_size=18, color=theme.MUTED).next_to(row, RIGHT, buff=0.3)
        self.at("bunch", FadeIn(head2, shift=DOWN * 0.1), FadeIn(row), FadeIn(im), run_time=0.8)
        self.play(Transform(row, row2), run_time=1.6)
        self.fill("error", row, color=theme.PRIME, scale=1.2)
        # "...and the error in Gauss's guess would be far bigger than a square root."
        head3 = headline("The Error: Far Bigger than a Square Root", size=34, color=theme.ZERO)
        self.at("error", *swap(head2, head3), run_time=0.8)
        self.play(Indicate(rg, color=theme.ZERO, scale_factor=1.0), run_time=1.0)
        self.play(FadeOut(VGroup(rg, rl, ghost, badge, row, im, head3)), on.animate.set_stroke(opacity=1.0),
                  run_time=max(0.4, self.remaining() - 0.3))
        self.record_anchor("loud_end", loud_end(), "end")
        self.finish()


# --- ch6_equivalence ---------------------------------------------------------------------------
LEFT_C, RIGHT_C = np.array([-3.4, -0.35, 0]), np.array([3.4, -0.35, 0])


def two_sides_parts():
    sz = strip_zeros(x=LEFT_C[0], y0=-2.25, y1=1.55)
    eb = error_band()
    eb[0][0].y_axis.labels.set_opacity(0)
    eb[0][0].xl.set_opacity(0)
    eb.scale(0.47).move_to(RIGHT_C)
    tl = Text("a map", font_size=30, color=theme.CRITICAL_LINE).move_to([LEFT_C[0], 2.05, 0])
    tr = Text("counting", font_size=30, color=theme.PRIME).move_to([RIGHT_C[0], 2.05, 0])
    a, b = tl.get_right() + RIGHT * 0.3, tr.get_left() + LEFT * 0.3
    arc = ArcBetweenPoints(a, b, angle=-PI / 3, color=theme.CRITICAL_LINE, stroke_width=4)
    bl = Text("Riemann's formula", font_size=26, color=theme.TEXT).next_to(arc, UP, buff=0.12)
    return sz, eb, tl, tr, VGroup(arc, bl)


def two_sides():
    sz, eb, tl, tr, br = two_sides_parts()
    return VGroup(sz, eb, tl, tr, br)


class Ch6Equivalence(Ch6Scene):
    scene_id = "ch6_equivalence"

    def construct(self):
        le = loud_end()
        self.add(le)
        self.record_anchor("loud_end", loud_end(), "start")
        sz, eb, tl, tr, br = two_sides_parts()
        self.wait_until(0.3)
        t0 = self.now
        self.play(FadeOut(VGroup(*le[1:])), run_time=0.8)
        self.play(ReplacementTransform(le[0], sz), FadeIn(eb, shift=LEFT * 0.2), FadeIn(tl), FadeIn(tr),
                  run_time=1.4)
        self.motion_window("two_sides", t0, self.now)
        self.fill("same", sz[3], eb[0][2], scale=1.02)
        # "So the two forms of the Riemann hypothesis are really the same statement"
        head = headline("One Statement, Seen from Two Sides", size=34)
        self.at("same", FadeIn(head, shift=DOWN * 0.1), run_time=0.8)
        self.fill("zeros", head, scale=1.03)
        # "All the zeros on the line means all the notes have the same loudness."
        self.at("zeros", Indicate(sz[2], color=theme.CRITICAL_LINE, scale_factor=1.0),
                each(sz[3], theme.ZERO, 1.6, 0.05), run_time=1.2)
        ll = Text("all notes equally loud", font_size=22, color=theme.TEXT).move_to([LEFT_C[0], -2.62, 0])
        self.at("loudness", FadeIn(ll, shift=UP * 0.1), run_time=0.8)
        self.fill("stray", ll, scale=1.04)
        # "...the primes stray from Gauss's curve no more than coin flips do."
        rl = Text("stray no more than coin flips", font_size=22, color=theme.TEXT).move_to([RIGHT_C[0], -2.62, 0])
        self.at("stray", FadeIn(rl, shift=UP * 0.1), Indicate(eb[0][2], color=theme.HIGHLIGHT, scale_factor=1.0),
                run_time=1.2)
        self.play(Indicate(eb[1], color=theme.CRITICAL_LINE, scale_factor=1.0), run_time=1.2)
        self.fill("map", rl, scale=1.04)
        # "One is a statement about a map. The other is a statement about counting."
        self.at("map", Indicate(tl, color=theme.CRITICAL_LINE, scale_factor=1.25), Indicate(sz, scale_factor=1.03,
                color=theme.CRITICAL_LINE), run_time=1.4)
        self.fill("counting", tl, color=theme.CRITICAL_LINE, scale=1.05)
        self.at("counting", Indicate(tr, color=theme.PRIME, scale_factor=1.25), Indicate(eb, scale_factor=1.03,
                color=theme.PRIME), run_time=1.4)
        self.fill("bridge", tr, color=theme.PRIME, scale=1.05)
        # "Riemann's formula is the bridge between them."
        self.at("bridge", FadeOut(head), Create(br[0]), run_time=0.9)
        self.play(FadeIn(br[1], shift=DOWN * 0.1), run_time=0.5)
        self.fill("true", br, color=theme.CRITICAL_LINE)
        # "Which leaves only one question. Is it actually true?"
        qh = headline("Is It Actually True?", size=38, color=theme.HIGHLIGHT)
        qh.move_to(br[1])
        self.at("true", FadeOut(br[1], shift=UP * 0.1), FadeIn(qh, shift=UP * 0.1), run_time=0.7)
        self.play(Indicate(qh, color=theme.HIGHLIGHT, scale_factor=1.08), run_time=max(0.3, self.remaining() - 0.75))
        self.play(FadeOut(qh), FadeIn(br[1]), run_time=max(0.2, self.remaining() - 0.05))
        self.record_anchor("two_sides", two_sides(), "end")
        self.finish()
