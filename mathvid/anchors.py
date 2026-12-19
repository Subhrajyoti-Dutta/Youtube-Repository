"""Anchors: deterministic compositions shared by both sides of a scene boundary.

In a video's `scenes/anchors.py`:

    from mathvid.anchors import anchor

    @anchor
    def prime_row():
        return VGroup(*[Integer(n) for n in (2, 3, 5, 7)]).arrange(RIGHT)

The scene before the boundary transforms its objects *into* `prime_row()` and
calls `self.record_anchor("prime_row", obj, "end")`. The scene after starts
with a fresh `prime_row()` and records it with side "start". QA compares the
two recordings. Factories must not depend on randomness or global state.
"""
from __future__ import annotations

from typing import Callable

import numpy as np

REGISTRY: dict[str, Callable] = {}


def anchor(fn: Callable) -> Callable:
    REGISTRY[fn.__name__] = fn
    return fn


def _get(m, name):
    """Fill opacity / stroke width, or 0 for pictures (ImageMobject has neither)."""
    try:
        return getattr(m, name)()
    except AttributeError:
        return 0.0


def snapshot(mob) -> dict:
    """A compact, comparable description of a mobject family as rendered."""
    fam = mob.family_members_with_points()
    pts = [m.points for m in fam if len(m.points)]
    allp = np.concatenate(pts) if pts else np.zeros((0, 3))
    idx = np.linspace(0, len(allp) - 1, min(64, len(allp))).astype(int) if len(allp) else []
    sample = np.round(allp[idx], 4).tolist() if len(allp) else []
    return {
        "type": type(mob).__name__,
        "n_parts": len(fam),
        "center": [round(float(v), 4) for v in mob.get_center()],
        "width": round(float(mob.width), 4),
        "height": round(float(mob.height), 4),
        "colors": sorted({m.get_color().to_hex() for m in fam}),
        "fill_opacity": round(float(max((_get(m, "get_fill_opacity") for m in fam), default=0)), 3),
        "stroke_width": round(float(max((_get(m, "get_stroke_width") for m in fam), default=0)), 3),
        "n_points": int(len(allp)),
        "points_sample": sample,
    }


def compare(a: dict, b: dict, tol: float = 1e-3) -> list[str]:
    """Differences between two snapshots (empty list = match)."""
    out = []
    for k in ("type", "n_parts", "colors", "n_points"):
        if a.get(k) != b.get(k):
            out.append(f"{k}: {a.get(k)} != {b.get(k)}")
    for k in ("width", "height", "fill_opacity", "stroke_width"):
        if abs(a[k] - b[k]) > tol:
            out.append(f"{k}: {a[k]} != {b[k]}")
    if max(abs(x - y) for x, y in zip(a["center"], b["center"])) > tol:
        out.append(f"center: {a['center']} != {b['center']}")
    pa, pb = np.array(a.get("points_sample", [])), np.array(b.get("points_sample", []))
    if pa.shape == pb.shape and pa.size and np.abs(pa - pb).max() > tol:
        out.append(f"geometry differs by up to {np.abs(pa - pb).max():.4f}")
    return out
