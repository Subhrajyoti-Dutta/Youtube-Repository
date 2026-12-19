"""Deterministic compositions shared across scene boundaries (see storyboard).

Every factory returns fresh objects built only from constants and data files,
so both sides of a boundary rebuild exactly the same picture.
"""
import json
from pathlib import Path

import numpy as np
from manim import (DOWN, LEFT, RIGHT, UP, Axes, Dot, Integer, MathTex, Rectangle,
                   RoundedRectangle, Text, ValueTracker, VGroup, VMobject, always_redraw,
                   linear, smooth)

from mathvid import theme
from mathvid.components import add_ticks, round_values
from mathvid.anchors import anchor

DATA = Path(__file__).resolve().parent.parent / "data"


def data(name):
    return json.loads((DATA / f"{name}.json").read_text())


_P = data("primes")
PRIMES = _P["primes_to_1000"]
PRIMES_10K = _P["primes_to_10000"]
GRIDS = [(10 ** 5, _P["pi_grid_100000"]), (10 ** 6, _P["pi_grid_1000000"]),
         (10 ** 8, _P["pi_grid_100000000"])]

# --- Chapter 0-1 stage: one coordinate system for the number line and staircase
X_MAX = 40


@anchor
def stage(x_max=X_MAX):
    """Axes whose x-axis is the number line (y-axis hidden until needed).

    Identical to the axes of window_view(0, x_max), so chapter 1 can hand
    over to the zooming window without any visible change.
    """
    ax = window_view(0, x_max)[0]
    ax.y_axis.set_stroke(opacity=0)
    ax.y_axis.labels.set_opacity(0)
    return ax


@anchor
def number_line():
    """The intro's number line: stage() axes moved so the line sits at the
    vertical center of the frame (the staircase later slides it down)."""
    ax = stage()
    ax.shift(UP * (theme.MAIN_Y - ax.c2p(0, 0)[1]))
    return ax


ASSETS = Path(__file__).resolve().parent.parent / "assets"


def portrait_card(path, name, dates, height=2.6, name_size=32, date_size=22):
    """A portrait (see assets/SOURCES.md) in a thin frame, name and dates under it."""
    from manim import Group, ImageMobject, SurroundingRectangle
    from mathvid.media import find
    img = ImageMobject(str(find(path, ASSETS.parent)))
    img.height = height
    frame = SurroundingRectangle(img, buff=0.0, color=theme.MUTED, stroke_width=2)
    txt = VGroup(Text(name, font_size=name_size, color=theme.TEXT),
                 Text(dates, font_size=date_size, color=theme.MUTED)).arrange(DOWN, buff=0.1)
    return Group(Group(img, frame), txt).arrange(DOWN, buff=0.25 * height / 2.6)


def gauss_card(**kw):
    return portrait_card("Carl Friedrich Gauss.png", "Carl Friedrich Gauss", "1777 \u2013 1855", **kw)


def euler_card(**kw):
    """Leonhard Euler's name card. Uses the owner's portrait when it is in the
    work folder; until then the same card without the picture."""
    try:
        return portrait_card("Leonhard Euler.png", "Leonhard Euler", "1707 \u2013 1783", **kw)
    except FileNotFoundError:
        from manim import Group
        return Group(VGroup(Text("Leonhard Euler", font_size=kw.get("name_size", 48), color=theme.TEXT),
                            Text("1707 \u2013 1783", font_size=kw.get("date_size", 24),
                                 color=theme.MUTED)).arrange(DOWN, buff=0.15))


def headline(text, color=None, size=40):
    """The one headline slot: centered at the top of the frame. Always title case."""
    from mathvid.titlecase import title_case
    return Text(title_case(text), font_size=size, color=color or theme.TEXT).move_to(UP * theme.TITLE_Y)


def prime_dot(ax, p, r=0.075):
    return Dot(ax.c2p(p, 0), radius=r, color=theme.PRIME)


@anchor
def prime_dots(ax, x_max=X_MAX):
    return VGroup(*[prime_dot(ax, p) for p in PRIMES if p <= x_max])


def prime_label(ax, p):
    return Integer(p, font_size=30, color=theme.PRIME).next_to(ax.c2p(p, 0), UP, buff=0.18)


@anchor
def count_readout(n=0):
    lab = Text("primes so far:", font_size=26, color=theme.MUTED)
    num = Integer(n, font_size=40, color=theme.PRIME)
    g = VGroup(lab, num).arrange(RIGHT, buff=0.2)
    g.move_to(UP * theme.TITLE_Y)
    return g


def staircase_points(ax, x_hi, x_lo=0.0):
    """Polyline of pi(x) from x_lo to x_hi in axes coordinates.

    Exact steps up to 10,000; beyond that, pi(x) sampled on a fine grid
    (at those scales a step is far thinner than a pixel).
    """
    if x_hi <= 10_000:
        import bisect
        c = bisect.bisect_right(PRIMES_10K, x_lo)
        pts = [ax.c2p(x_lo, c)]
        for p in PRIMES_10K[c:]:
            if p > x_hi:
                break
            pts.append(ax.c2p(p, c))
            c += 1
            pts.append(ax.c2p(p, c))
        pts.append(ax.c2p(x_hi, c))
        return pts
    top, g = next((t, g) for t, g in GRIDS if x_hi <= t)
    xs, ps = np.array(g["x"]), np.array(g["pi"])
    keep = (xs >= x_lo) & (xs <= x_hi)
    return [ax.c2p(x, y) for x, y in zip(xs[keep], ps[keep])]


@anchor
def staircase(ax, x_hi=X_MAX):
    m = VMobject(color=theme.PRIME, stroke_width=theme.STROKE)
    m.set_points_as_corners(staircase_points(ax, x_hi))
    return m


# --- A movable window onto the staircase (zoom by redrawing, never by
#     scaling the camera: strokes stay crisp and nothing is duplicated).
def nice_step(span, max_ticks=6):
    k = 10 ** int(np.floor(np.log10(max(span, 1e-9))) - 1)
    while True:
        for m in (1, 2, 5):
            if span / (m * k) <= max_ticks:
                return int(max(1, m * k))
        k *= 10


def pi_of(x):
    import bisect
    if x <= 10_000:
        return bisect.bisect_right(PRIMES_10K, x)
    top, g = next((t, g) for t, g in GRIDS if x <= t)
    return int(np.interp(x, g["x"], g["pi"]))


def short_num(v):
    if v >= 1_000_000 and v % 1_000_000 == 0:
        return f"{v // 1_000_000} million"
    return f"{v:,}"


@anchor
def pi_smooth(x):
    """pi(x) joined up between primes: equal to pi at every prime, but with no
    jumps, so a window's height changes smoothly while it zooms."""
    if x > 10_000:
        return float(pi_of(x))
    k = int(np.searchsorted(PRIMES_10K, x, side="right"))   # primes <= x
    if k == 0:
        return max(0.0, x / 2)
    if k >= len(PRIMES_10K):
        return float(k)
    p0, p1 = PRIMES_10K[k - 1], PRIMES_10K[k]
    return k + (x - p0) / (p1 - p0)


def window_view(lo, hi, show_dots=None, y_pad=1.0, stair=True, li=False):
    """Axes over [lo, hi] with the staircase and (when close up) prime dots."""
    span = hi - lo
    y0 = max(0, pi_smooth(lo) - y_pad)
    y1 = pi_smooth(hi) + y_pad
    y1 = max(y1, y0 + 2)
    ax = Axes(x_range=[lo, hi, nice_step(span)], y_range=[y0, y1, nice_step(y1 - y0)],
              x_length=11.6, y_length=4.6, tips=False,
              axis_config={"color": theme.MUTED, "stroke_width": theme.THIN_STROKE,
                           "include_ticks": False})
    ax.move_to([0, -0.2, 0])
    # Ticks and numbers come from the same lists (mathvid/components.py).
    xs = round_values(lo, hi, nice_step(span))
    ys = round_values(y0, y1, nice_step(y1 - y0, max_ticks=4))
    ax.y_axis.add_labels({v: Text(short_num(v), font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                          for v in ys}, font_size=theme.AXIS_LABEL_SIZE)
    ax.x_axis.add_labels({v: Text(short_num(v), font_size=theme.AXIS_LABEL_SIZE, color=theme.MUTED)
                         for v in xs}, font_size=theme.AXIS_LABEL_SIZE)
    add_ticks(ax, xs, ys)
    st = VMobject(color=theme.PRIME, stroke_width=theme.STROKE)
    if stair:
        st.set_points_as_corners(staircase_points(ax, hi, lo))
    else:
        # An empty path still shows as a dot once something is morphed into it.
        st.set_stroke(opacity=0)
    g = VGroup(ax, st)
    if show_dots if show_dots is not None else span <= 60:
        g.add(VGroup(*[Dot(ax.c2p(p, y0), radius=0.075, color=theme.PRIME)
                       for p in PRIMES_10K if lo < p <= hi]))
    if li:
        g.add(li_curve(ax, lo, hi))
    g.window_flag = True
    return g


def li_values(lo, hi, n=400):
    """Gauss's curve li(x) sampled on [max(lo,2), hi] (from data/primes.json)."""
    import mpmath as mp
    if hi > 10_000:
        top, g = next((t, g) for t, g in GRIDS if hi <= t)
        xs = np.linspace(max(lo, 2), hi, n)
        return xs, np.interp(xs, g["x"], g["li"])
    xs = np.linspace(max(lo, 2), hi, n)
    return xs, np.array([float(mp.li(x)) for x in xs])


def li_curve(ax, lo, hi):
    xs, ys = li_values(lo, hi)
    c = VMobject(color=theme.CURVE, stroke_width=theme.STROKE)
    c.set_points_smoothly([ax.c2p(x, y) for x, y in zip(xs, ys)])
    return c


def dim_veil(opacity=0.8):
    """Dim everything behind new content without touching the objects
    themselves (changing their opacity would also change fills)."""
    from manim import FullScreenRectangle
    return FullScreenRectangle(fill_color=theme.BACKGROUND, fill_opacity=opacity, stroke_width=0)


def morph_window(scene, a, b, run_time, current=None, rate_func=smooth, log_zoom=True,
                 hi_tracker=None, **kw):
    """Continuous zoom/pan between windows (lo, hi), redrawing each frame.

    `current` (the view on screen now) is removed first so no geometry is ever
    duplicated during the zoom.
    """
    fam = set(current.get_family()) if current is not None else set()
    stale = [m for m in scene.mobjects
             if getattr(m, "window_flag", False) or any(x in fam for x in m.get_family())]
    scene.remove(*stale)
    t = ValueTracker(0.0)

    def view():
        s = rate_func(t.get_value())
        if log_zoom:
            w = np.exp(np.log(a[1] - a[0]) * (1 - s) + np.log(b[1] - b[0]) * s)
        else:
            w = (a[1] - a[0]) * (1 - s) + (b[1] - b[0]) * s
        wa, wb = a[1] - a[0], b[1] - b[0]
        if s <= 0:
            return window_view(*a, **kw)
        if s >= 1:
            return window_view(*b, **kw)
        if abs(wb - wa) > 1e-9:
            # The left edge moves in proportion to the change of width, so a
            # zoom anchored at 0 stays anchored at 0 (no sideways drift).
            lo = a[0] + (b[0] - a[0]) * (w - wa) / (wb - wa)
        else:
            lo = a[0] + (b[0] - a[0]) * s
        lo = max(0.0, lo)
        if hi_tracker is not None:
            hi_tracker.set_value(lo + w)
        return window_view(lo, lo + w, **kw)

    v = always_redraw(view)
    scene.add(v)
    # SyncedScene.play makes the last frame show the end window, so the swap to
    # `final` below is not a snap.
    scene.play(t.animate(rate_func=linear).set_value(1), run_time=run_time)
    v.clear_updaters()
    if hi_tracker is not None:
        hi_tracker.set_value(b[1])
    scene.remove(v)
    final = window_view(*b, **kw)
    scene.add(final)
    return final


@anchor
def paper_icon():
    """Riemann's 1859 paper, small, top-left (intro_stakes, ch2_pnt, ch7)."""
    pages = VGroup(*[RoundedRectangle(corner_radius=0.05, width=1.1, height=1.45,
                                      stroke_color=theme.MUTED, stroke_width=1.5,
                                      fill_color="#1A2030", fill_opacity=1)
                     for _ in range(8)])
    for i, pg in enumerate(pages):
        pg.shift(RIGHT * 0.06 * i + DOWN * 0.05 * i)
    pages.move_to(UP * 0.4)
    lines = VGroup(*[Rectangle(width=0.8, height=0.025, stroke_width=0, fill_color=theme.MUTED,
                               fill_opacity=0.6).move_to(pages[-1].get_top() + DOWN * (0.25 + 0.12 * k))
                     for k in range(9)])
    glow = lines[5].copy().set_fill(theme.HIGHLIGHT, opacity=1)
    return VGroup(VGroup(pages, lines), glow)
