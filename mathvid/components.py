"""Shared drawing pieces, kept here once a pattern is used in two or more scenes.

Axis ticks: Manim's NumberLine places ticks at x_min + k*step, while our labels
sit at round values (multiples of the step). When x_min is not itself a
multiple of the step (a window from 884 to 910, or any frame of a zoom), the
two disagree. So we never use Manim's own ticks next to labels: ticks and
labels are drawn from one list of values.
"""
import numpy as np
from manim import DOWN, LEFT, RIGHT, UP, Line, VGroup

from . import theme


def round_values(lo, hi, step, include_lo=False):
    """Every multiple of `step` in [lo, hi] (lo itself only if include_lo)."""
    eps = 1e-9 * max(1.0, abs(step))
    k0 = int(np.ceil((lo - eps) / step))
    k1 = int(np.floor((hi + eps) / step))
    vals = [k * step for k in range(k0, k1 + 1)]
    if isinstance(step, int):
        vals = [int(v) for v in vals]
    return [v for v in vals if include_lo or v > lo + eps]


def add_ticks(ax, xs=(), ys=(), size=0.06, color=None, width=None):
    """Tick marks on `ax` at exactly these values; stored as ax.tick_marks.

    Use the same value lists for the labels (ax.x_axis.add_labels) so a
    tick and its number always share one position.
    """
    color = color or theme.MUTED
    width = width or theme.THIN_STROKE
    g = VGroup()
    for x in xs:
        p = ax.x_axis.n2p(x)
        g.add(Line(p + DOWN * size, p + UP * size, color=color, stroke_width=width))
    for y in ys:
        p = ax.y_axis.n2p(y)
        g.add(Line(p + LEFT * size, p + RIGHT * size, color=color, stroke_width=width))
    ax.tick_marks = g
    ax.add(g)
    return g
