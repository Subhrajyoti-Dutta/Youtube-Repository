"""Calm emphasis (owner, 2026-12-18): nothing grows, shrinks, wiggles or moves.

The owner disliked the zoom-in/zoom-out "pop" (manim's Indicate, Wiggle,
ScaleInPlace, FocusOn, a there-and-back scale): it displaces things. Scenes
import `Indicate` and `Wiggle` from here instead of from manim. They keep their
call signatures but only change colour, there and back. `scale_factor` is
accepted and ignored. SyncedScene logs any real pop and QA fails on it.
"""
from __future__ import annotations

from manim import Indicate as _Indicate
from manim import ManimColor, interpolate_color, there_and_back

from . import theme


def _lum(c: ManimColor) -> float:
    r, g, b = c.to_rgb()
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _own_color(mobject) -> ManimColor:
    """The colour the thing actually shows: a group's own colour is often the
    default white while every member is orange, so ask the drawn members."""
    from collections import Counter
    leaves = [m for m in mobject.get_family() if len(getattr(m, "points", [])) > 0]
    if not leaves:
        return ManimColor(mobject.get_color())
    cols = Counter(ManimColor(m.get_color()).to_hex() for m in leaves)
    return ManimColor(cols.most_common(1)[0][0])


def pulse_color(mobject, color=None) -> ManimColor:
    """The colour to pulse towards; never the colour the thing already has."""
    c = ManimColor(color) if color is not None else theme.HIGHLIGHT
    cur = None
    try:
        cur = _own_color(mobject)
        same = sum(abs(a - b) for a, b in zip(cur.to_rgb(), c.to_rgb())) < 0.25
    except Exception:
        same = False
    if same:
        c = interpolate_color(c, theme.MUTED if _lum(c) > 0.6 else ManimColor("#FFFFFF"), 0.55)
    # A glow must be visible: a change of hue alone at the same brightness
    # (yellow to orange) reads as a frozen picture. Push the brightness apart.
    try:
        lc, lm = _lum(c), _lum(cur)
        if abs(lc - lm) < 0.18:
            c = interpolate_color(c, ManimColor("#FFFFFF") if lm < 0.6 else theme.MUTED, 0.5)
    except Exception:
        pass
    return c


def Indicate(mobject, scale_factor=None, color=None, rate_func=there_and_back, **kw):  # noqa: N802
    """A soft colour glow, there and back. No change of size or position."""
    kw.pop("scale_factor", None)
    return _Indicate(mobject, scale_factor=1.0, color=pulse_color(mobject, color), rate_func=rate_func, **kw)


def Wiggle(mobject, color=None, **kw):  # noqa: N802
    """No wiggling: the same soft glow."""
    for k in ("scale_value", "rotation_angle", "n_wiggles"):
        kw.pop(k, None)
    return Indicate(mobject, color=color, **kw)


def pops(anims) -> list[str]:
    """Names of animations that grow, shrink or wiggle a mobject in place."""
    from manim import FadeIn, FadeOut, FocusOn, ScaleInPlace
    from manim import Wiggle as _Wiggle
    out = []
    for a in anims:
        sub = getattr(a, "animations", None)
        if sub:
            out += pops(sub)
            continue
        if isinstance(a, _Indicate) and abs(getattr(a, "scale_factor", 1.0) - 1.0) > 1e-6:
            out.append("Indicate with scale")
        elif isinstance(a, (_Wiggle, ScaleInPlace, FocusOn)):
            out.append(type(a).__name__)
        elif isinstance(a, (FadeIn, FadeOut)) and (getattr(a, "scale_factor", 1) or 1) > 1.05:
            out.append(f"{type(a).__name__} with scale>1")
    return out
