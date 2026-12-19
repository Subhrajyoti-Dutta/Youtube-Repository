"""The coin-flip cloud in ch3_coins shows what the narration says.

For every stage (100, 10,000, 1,000,000 flips) the dots that are actually
drawn, converted back through the line's scale, must have the typical spread
of a random walk: about two thirds of the walkers within +-sqrt(flips), which
is what the dashed guides and "about sqrt(flips) steps" label mark. The label
must also name that number. (The 10,000 and 1,000,000 stages once drew the
100-flip positions on a 10x and 100x wider line.)
"""
import sys
from pathlib import Path

import numpy as np
import pytest

SCENES = Path(__file__).resolve().parent.parent / "videos" / "riemann-hypothesis" / "scenes"
MODS = ("anchors", "ch3_error")


@pytest.fixture(scope="module")
def ch3():
    import importlib
    saved = {m: sys.modules.pop(m) for m in MODS if m in sys.modules}
    sys.path.insert(0, str(SCENES))
    try:
        yield importlib.import_module("ch3_error")
    finally:
        sys.path.remove(str(SCENES))
        for m in MODS:
            sys.modules.pop(m, None)
        sys.modules.update(saved)


def _drawn_steps(ch3, a, b, k, u):
    pos, W = ch3.cloud_positions(a, b, k, u)
    dots = ch3.cloud_dots(pos, W)
    return np.array([d.get_center()[0] for d in dots]) / 5.4 * W   # screen x back to steps


@pytest.mark.parametrize("n", [100, 10_000, 1_000_000])
def test_settled_spread_matches_sqrt(ch3, n):
    steps = _drawn_steps(ch3, n, n, 100.0, 1.0)
    inside = np.mean(np.abs(steps) <= np.sqrt(n))
    assert 0.55 <= inside <= 0.80, (n, inside)
    rms = np.sqrt(np.mean(steps ** 2))
    assert 0.7 * np.sqrt(n) < rms < 1.4 * np.sqrt(n), (n, rms)


@pytest.mark.parametrize("a,b", [(100, 10_000), (10_000, 1_000_000)])
def test_jump_ends_on_next_stage(ch3, a, b):
    end = _drawn_steps(ch3, a, b, 100.0, 1.0)
    settled = _drawn_steps(ch3, b, b, 100.0, 1.0)
    assert np.allclose(end, settled, rtol=1e-6, atol=1e-6)


@pytest.mark.parametrize("n", [100, 10_000, 1_000_000])
def test_mark_label_names_sqrt(ch3, n):
    d = int(round(np.sqrt(n)))
    mk = ch3.spread_mark(ch3.CLOUD_W[n], d, f"about {d:,} steps")
    assert mk[2].text.replace(" ", "") == f"about{d:,}steps"
    guide_x = abs(mk[0][0].get_center()[0])
    assert np.isclose(guide_x / 5.4 * ch3.CLOUD_W[n], d, rtol=1e-3)
