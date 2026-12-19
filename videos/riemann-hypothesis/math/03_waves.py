"""Rebuilding the prime staircase from zeta zeros (explicit formula).

psi(x) = sum of log p over prime powers p^k <= x (a staircase that jumps at
primes and prime powers). Riemann-von Mangoldt explicit formula:
  psi0(x) = x - sum_rho x^rho/rho - log(2 pi) - 1/2 log(1 - x^-2)
Using the first K pairs of zeros gives a smooth approximation that sharpens
as K grows. Writes data/waves.json for x in [1.5, 40].
"""
import json
import math
from pathlib import Path

import mpmath as mp
import numpy as np

from _common import DATA, save

X = np.linspace(1.5, 40, 1700)
KS = [0, 1, 2, 3, 5, 10, 20, 50, 100]


def psi(x):
    total = 0.0
    for p in range(2, int(x) + 1):
        if all(p % q for q in range(2, int(p ** 0.5) + 1)):
            pk = p
            while pk <= x:
                total += math.log(p); pk *= p
    return total


def wave(x, g):
    rho = complex(0.5, g)
    return 2 * (x ** rho / rho).real  # rho and its mirror image together


if __name__ == "__main__":
    gammas = json.loads((DATA / "zeros.json").read_text())["zeros_imag"]
    base = X - math.log(2 * math.pi) - 0.5 * np.log(1 - X ** -2.0)
    waves = np.array([[wave(x, g) for x in X] for g in gammas])
    out = {"x": X.round(4).tolist(), "psi": [psi(x) for x in X],
           "approx": {str(k): (base - waves[:k].sum(axis=0)).round(5).tolist() for k in KS},
           "single_waves": {str(i + 1): (-waves[i]).round(5).tolist() for i in range(5)}}
    # Error of the 100-zero approximation away from the jumps
    jumps = [p ** k for p in range(2, 41) for k in range(1, 6)
             if all(p % q for q in range(2, p)) and p ** k <= 40]
    mask = np.array([min(abs(x - j) for j in jumps) > 0.4 for x in X])
    out["max_err_100_away_from_jumps"] = float(np.abs(
        np.array(out["approx"]["100"]) - np.array(out["psi"]))[mask].max())
    # ch6_wave_origin: one wave on its own, exactly as it is added above.
    # The pair rho, conj(rho) gives -2 Re(x^rho/rho) = c * sqrt(x) * cos(g ln x - phi)
    # with c = -2/|rho| and phi = arg(rho).
    g = gammas[0]
    rho = complex(0.5, g)
    xo = np.linspace(1.0, 60.0, 2400)
    c, phi = -2 / abs(rho), math.atan2(g, 0.5)
    yo = np.array([-wave(x, g) for x in xo])
    assert np.allclose(yo, c * np.sqrt(xo) * np.cos(g * np.log(xo) - phi))
    peaks = [float(xo[i]) for i in range(1, len(xo) - 1) if yo[i] > yo[i - 1] and yo[i] >= yo[i + 1]]
    out["origin"] = {"x": xo.round(4).tolist(), "wave": yo.round(5).tolist(), "gamma": g,
                     "c": c, "phi_deg": math.degrees(phi), "envelope_k": abs(c), "peaks": peaks}
    save("waves", out)
