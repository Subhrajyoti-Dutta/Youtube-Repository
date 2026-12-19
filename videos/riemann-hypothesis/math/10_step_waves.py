"""Intuition for chapter 6: a sharp step built from smooth waves.

The square wave that is 1 on (0, pi) and 0 on (pi, 2pi) is
    1/2 + (2/pi) * sum_k sin((2k+1) x) / (2k+1).
Writes data/step_waves.json: x, the step, and the first N_TERMS waves.
Run: python 10_step_waves.py
"""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "data" / "step_waves.json"
X_MAX = 4 * np.pi
N_X = 900
N_TERMS = 40


def main():
    x = np.linspace(0, X_MAX, N_X)
    step = (np.sin(x) >= 0).astype(float)
    waves = [(2 / np.pi) * np.sin((2 * k + 1) * x) / (2 * k + 1) for k in range(N_TERMS)]
    partial = 0.5 + np.cumsum(waves, axis=0)
    # Checks: away from the jumps the sum converges to the step.
    far = np.abs(np.sin(x)) > 0.3
    err = np.abs(partial[-1] - step)[far].max()
    assert err < 0.05, err
    OUT.write_text(json.dumps({"x_max": X_MAX, "x": np.round(x, 5).tolist(), "step": step.tolist(),
                               "waves": np.round(waves, 5).tolist(), "check_max_err": float(err)}))
    print(f"wrote {OUT} (max error away from the jumps {err:.3f})")


if __name__ == "__main__":
    main()
