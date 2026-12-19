"""Every axis tick has a number at the same place, and every number a tick.

Covers the riemann-hypothesis windows (including the fractional windows a
zoom passes through), the chapter 2 density axes and the chapter 3 error axes.
"""
import sys
from pathlib import Path

import numpy as np
import pytest

SCENES = Path(__file__).resolve().parent.parent / "videos" / "riemann-hypothesis" / "scenes"
MODS = ("anchors", "ch2_gauss", "ch3_error")


@pytest.fixture(scope="module")
def scenes():
    """Import this video's scene modules, then forget them again (other tests
    import a different video's `anchors`)."""
    import importlib
    saved = {m: sys.modules.pop(m) for m in MODS if m in sys.modules}
    sys.path.insert(0, str(SCENES))
    try:
        yield {m: importlib.import_module(m) for m in MODS}
    finally:
        sys.path.remove(str(SCENES))
        for m in MODS:
            sys.modules.pop(m, None)
        sys.modules.update(saved)


def _check(ax, x_labels, y_labels):
    ticks = ax.tick_marks
    tx = sorted(round(t.get_center()[0], 3) for t in ticks if abs(t.get_vector()[0]) < 1e-6)
    ty = sorted(round(t.get_center()[1], 3) for t in ticks if abs(t.get_vector()[1]) < 1e-6)
    lx = sorted(round(m.get_center()[0], 3) for m in x_labels)
    ly = sorted(round(m.get_center()[1], 3) for m in y_labels)
    assert len(tx) == len(lx) and np.allclose(tx, lx, atol=2e-3), (tx, lx)
    assert len(ty) == len(ly) and np.allclose(ty, ly, atol=2e-3), (ty, ly)


WINDOWS = [(0, 40), (884, 910), (0, 1000), (12.5, 61.25), (0, 1_000_000),
           (990_000, 1_000_000), (0, 100_000_000), (3.7, 47.3), (0, 2_718.28)]


@pytest.mark.parametrize("lo,hi", WINDOWS)
def test_window_view_ticks_match_labels(scenes, lo, hi):
    ax = scenes['anchors'].window_view(lo, hi)[0]
    _check(ax, ax.x_axis.labels, ax.y_axis.labels)


def test_zoom_frames_ticks_match_labels(scenes):
    anchors = scenes['anchors']
    # the windows morph_window passes through between 40 and 10^8
    for w in np.exp(np.linspace(np.log(40), np.log(1e8), 25)):
        ax = anchors.window_view(0, min(float(w), 1e8))[0]
        _check(ax, ax.x_axis.labels, ax.y_axis.labels)
    for s in np.linspace(0, 1, 9):   # a pan with a moving left edge
        ax = anchors.window_view(880 * s, 880 * s + 30)[0]
        _check(ax, ax.x_axis.labels, ax.y_axis.labels)


def test_chapter_axes_ticks_match_labels(scenes):
    ch2_gauss, ch3_error = scenes["ch2_gauss"], scenes["ch3_error"]
    ax = ch2_gauss.density_axes()
    _check(ax, ax.x_axis.labels, ax.y_axis.labels)
    for y0, y1 in ((-1000, 1000), (-8000, 8000), (-313.7, 2717.2), (0, 5_761_456)):
        ax = ch3_error.labelled_axes(100_000_000, y0, y1)
        _check(ax, ax.xl, ax.y_axis.labels)
