"""The Euler-product marker climbs smoothly (owner, 2026-12-18: it jumped)."""
import sys
from pathlib import Path

import numpy as np

VID = Path(__file__).resolve().parents[1] / "videos" / "riemann-hypothesis"
_before = set(sys.modules)
sys.path[:0] = [str(VID / "scenes"), str(VID)]
import ch4_euler as c4  # noqa: E402

# Leave no trace: other tests import their own scenes' "anchors" module.
del sys.path[:2]
for _m in set(sys.modules) - _before:
    if _m in ("anchors", "ch4_euler") or getattr(sys.modules[_m], "__file__", "") and str(VID) in str(sys.modules[_m].__file__):
        del sys.modules[_m]


def test_marker_moves_without_spikes():
    fps, T = 30, 8.0
    t = np.linspace(0, 1, int(fps * T) + 1)
    x = c4.PV[3] + (c4.PV[-1] - c4.PV[3]) * np.array([c4.climb_rate(u) for u in t])
    step = np.diff(x)
    assert (step >= -1e-12).all()                        # never goes back
    assert step.max() < 3.0 * step.mean()                # no single-frame jump
    assert abs(x[-1] - c4.PV[-1]) < 1e-12
