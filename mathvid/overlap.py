"""Overlap check: no two pieces of text (or text and an arrow) on top of each other.

SyncedScene calls `find(scene)` after every animation. Pieces of text are
Text, MathTex/Tex and numbers, each taken as one unit. Two units collide when
their boxes overlap by more than OVERLAP of the smaller box. A label sitting
on an arrow collides when the arrow's line passes through the label's box.
Faded-out things (opacity < 0.2) are ignored. QA fails on any collision.

Opt out for a deliberate stack (rare) with `mob.allow_overlap = True`.
"""
from __future__ import annotations

import numpy as np
from manim import Arrow, DecimalNumber, Integer, MathTex, Mobject, SingleStringMathTex, Tex, Text

OVERLAP = 0.12
TEXTS = (Text, MathTex, SingleStringMathTex, Tex, DecimalNumber, Integer)


def _visible(m: Mobject) -> bool:
    ops = []
    for x in m.family_members_with_points():
        ops += [float(np.max(x.get_fill_opacities(), initial=0)), float(np.max(x.get_stroke_opacities(), initial=0))]
    return max(ops, default=0.0) >= 0.2


def _units(scene) -> tuple[list[Mobject], list[Mobject]]:
    texts, arrows = [], []
    seen = set()

    def walk(m, skip):
        if id(m) in seen:
            return
        seen.add(id(m))
        skip = skip or getattr(m, "allow_overlap", False)
        if isinstance(m, TEXTS):
            if not skip and len(m.family_members_with_points()) and _visible(m):
                texts.append(m)
            return
        if isinstance(m, Arrow):
            if not skip and _visible(m):
                arrows.append(m)
            return
        for s in m.submobjects:
            walk(s, skip)

    for m in scene.mobjects:
        walk(m, False)
    return texts, arrows


def _box(m):
    pts = np.concatenate([x.points for x in m.family_members_with_points()])
    return pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()


def _inter(a, b) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return max(w, 0) * max(h, 0)


def _area(a) -> float:
    return max(a[2] - a[0], 1e-3) * max(a[3] - a[1], 1e-3)


def _label(m) -> str:
    t = getattr(m, "text", None) or getattr(m, "tex_string", None) or type(m).__name__
    return str(t)[:30]


def _segment_hits_box(p, q, b, pad=0.02) -> bool:
    for t in np.linspace(0, 1, 25):
        x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
        if b[0] + pad < x < b[2] - pad and b[1] + pad < y < b[3] - pad:
            return True
    return False


def find(scene) -> list[str]:
    texts, arrows = _units(scene)
    boxes = [_box(m) for m in texts]
    out = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            a, b = boxes[i], boxes[j]
            if _inter(a, b) > OVERLAP * min(_area(a), _area(b)):
                out.append(f"'{_label(texts[i])}' overlaps '{_label(texts[j])}'")
    for ar in arrows:
        p, q = ar.get_start(), ar.get_end()
        for m, b in zip(texts, boxes):
            if _segment_hits_box(p, q, b):
                out.append(f"arrow crosses '{_label(m)}'")
    return out
