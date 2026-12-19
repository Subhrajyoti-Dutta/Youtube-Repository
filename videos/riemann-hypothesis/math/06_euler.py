"""Sums and products for chapter 4, Euler's bridge (no Manim here).

Writes data/euler.json:
  harmonic        1 + 1/2 + ... + 1/n for n = 1..12 and at 10, 100, ..., 10^9
  oresme          the year Nicole Oresme showed the harmonic sum grows forever
  squares         1 + 1/4 + ... + 1/n^2 for n = 1..40, and the limit pi^2/6
  zeta            the sum 1/n^s for s on a grid from 1.05 to 4 (for the dial)
  zeta_terms      1/n^s for n = 1..12 at s = 1, 2, 3 (bar heights)
  product         the Euler product over the first primes at s = 2
  why_grid        2^a 3^b for a = 0..3, b = 0..2 (the unfolding of two factors)
"""
import math

from mpmath import mp, zeta

from _common import save

mp.dps = 30


def harmonic(n):
    if n <= 10 ** 6:
        return float(sum(1 / k for k in range(1, n + 1)))
    return float(mp.harmonic(n))


def primes(n):
    out, k = [], 2
    while len(out) < n:
        if all(k % p for p in out if p * p <= k):
            out.append(k)
        k += 1
    return out


ps = primes(200)
prod, prods = 1.0, []
for p in ps:
    prod *= 1 / (1 - p ** -2.0)
    prods.append(prod)

grid = [round(1.05 + i * 0.01, 2) for i in range(296)]          # 1.05 .. 4.00
out = {
    "harmonic_small": [harmonic(n) for n in range(1, 13)],
    "harmonic_big": {str(10 ** k): harmonic(10 ** k) for k in range(1, 10)},
    "oresme": 1350,
    "squares": [float(sum(1 / k ** 2 for k in range(1, n + 1))) for n in range(1, 41)],
    "pi2_over_6": math.pi ** 2 / 6,
    "zeta_3": float(zeta(3)),
    "zeta_grid": {"s": grid, "value": [float(zeta(s)) for s in grid]},
    "product": {"primes": ps, "values": prods},
    "why_grid": [[2 ** a * 3 ** b for b in range(3)] for a in range(4)],
}
assert abs(out["squares"][-1] - 1.6202) < 1e-3
assert abs(prods[-1] - out["pi2_over_6"]) < 2e-3
save("euler", out)
