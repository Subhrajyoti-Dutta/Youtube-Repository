"""Prime counts, Gauss's estimates, and the size of the error.

Writes data/primes.json. Everything is computed from scratch (sieve) and
checked against published values in test_claims.py.
"""
import math

import mpmath as mp
import numpy as np

from _common import save

N = 10 ** 8


def sieve(n):
    s = np.ones(n + 1, dtype=bool)
    s[:2] = False
    for p in range(2, int(n ** 0.5) + 1):
        if s[p]:
            s[p * p::p] = False
    return s


def li(x):
    return float(mp.li(x))


if __name__ == "__main__":
    s = sieve(N)
    primes = np.flatnonzero(s)
    cum = np.cumsum(s)
    out = {
        "primes_to_1000": primes[primes <= 1000].tolist(),
        "pi_powers_of_10": {str(10 ** k): int(cum[10 ** k]) for k in range(1, 9)},
        "estimates": [],
        "error_curve": [],
    }
    for k in range(1, 9):
        x = 10 ** k
        out["estimates"].append({"x": x, "pi": int(cum[x]), "x_over_lnx": x / math.log(x),
                                 "li": li(x)})
    # pi(x) - li(x) against the size sqrt(x) log(x) / (8 pi) (Schoenfeld, under RH)
    for x in np.unique(np.logspace(1, 8, 400).astype(int)):
        x = int(x)
        out["error_curve"].append({"x": x, "error": int(cum[x]) - li(x),
                                   "rh_bound": math.sqrt(x) * math.log(x) / (8 * math.pi)})
    # Density: fraction of primes in windows of 1000 near 10^k vs 1/ln(x)
    out["density"] = [{"x": 10 ** k, "fraction": float(s[10 ** k - 1000: 10 ** k].mean()),
                       "one_over_lnx": 1 / math.log(10 ** k)} for k in range(3, 9)]
    out["primes_to_10000"] = primes[primes <= 10000].tolist()
    # pi(x) sampled on linear grids, for drawing the staircase when zoomed out
    for top in (10 ** 5, 10 ** 6, 10 ** 8):
        xs = np.linspace(0, top, 2001).astype(int)
        out[f"pi_grid_{top}"] = {"x": xs.tolist(), "pi": cum[xs].astype(int).tolist(),
                                 "li": [li(max(int(x), 2)) for x in xs]}
    save("primes", out)
