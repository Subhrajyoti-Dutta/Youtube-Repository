"""Chapter 5, the grid picture: lines in the input plane and where zeta carries them.

For every grid line s(u) we compute w(u) = zeta(s(u)) with mpmath and keep the
pieces whose outputs stay inside the output window (a line that flies off to
infinity is cut where it leaves). Each kept piece stores its input points and
its output points, so a scene can morph one into the other.

Writes data/grid.json. Run: python 09_grid.py   (about a minute)
"""
from __future__ import annotations

import json
from multiprocessing import Pool
from pathlib import Path

import mpmath as mp

OUT = Path(__file__).resolve().parent.parent / "data" / "grid.json"
mp.mp.dps = 20

W_RE, W_IM = (-2.8, 4.0), (-2.5, 2.5)    # the output window: centred on the picture (around 0.58)
S_RE, S_IM = (-6.0, 8.0), (-5.0, 5.0)    # the input window: symmetric about the pole at 1, same shape as the output
N = 260                                   # samples per line
# The grid is symmetric about Re s = 1 (owner, 2026-12-18: a balanced, mirror-
# like output). Near the pole zeta ~ 1/(s-1) + 0.58, so the lines 1+a and 1-a
# become circles of the same size on either side: the picture is a flower.
# (The real axis runs through the pole, so it is left out.)
# Owner, 2026-12-19: denser lines close to Re s = 1/2 (and its mirror 3/2) and
# close to the real axis. (Tried an input range up to +/-10: lines that high
# no longer make circles and the picture lost its balance, so it stays +/-5.)
OFFS = [0.4, 0.45, 0.5, 0.55, 0.6, 1.0, 1.5, 2.0, 3.0, 4.0, 5.0]
_H = [0.3, 0.4, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0]
H = sorted([-h for h in _H] + _H)

# Region A: where Euler's sum works (Re s > 1).
A_V = [1 + a for a in OFFS]
A_RE = (1.0, 8.0)
# Region B: the continuation (Re s < 1.2), drawn after the wall.
B_V = [1 - a for a in OFFS]
B_RE = (-6.0, 1.0)
# The line sliding towards the wall (ch5_wall).
WALL_V = [1.6, 1.35, 1.2, 1.12, 1.07, 1.04, 1.02]
# Euler's sum cut after n terms, on the line Re s = 0.7 (left of the wall).
SUM_RE, SUM_NS = 0.7, [5, 20, 80, 320]


def inside(w) -> bool:
    return W_RE[0] - 0.3 <= w.real <= W_RE[1] + 0.3 and W_IM[0] - 0.3 <= w.imag <= W_IM[1] + 0.3


def runs(ss, ws):
    """Split a sampled line into pieces whose outputs stay inside the window."""
    out, cur = [], []
    for s, w in zip(ss, ws):
        if w is not None and inside(w):
            cur.append((s, w))
        else:
            if len(cur) >= 4:
                out.append(cur)
            cur = []
    if len(cur) >= 4:
        out.append(cur)
    return [{"s": [[round(s.real, 4), round(s.imag, 4)] for s, _ in r],
             "w": [[round(w.real, 4), round(w.imag, 4)] for _, w in r]} for r in out]


def z(s):
    if abs(s - 1) < 1e-3:
        return None
    return complex(mp.zeta(s))


def line(args):
    kind, c, lo, hi, fn = args
    ss = [complex(c, lo + (hi - lo) * k / (N - 1)) if kind == "v" else
          complex(lo + (hi - lo) * k / (N - 1), c) for k in range(N)]
    ws = [fn(s) for s in ss]
    return {"kind": kind, "at": c, "pieces": runs(ss, ws)}


def partial(n):
    def f(s):
        return complex(sum(mp.power(k, -s) for k in range(1, n + 1)))
    return f


def sum_line(n):
    return line(("v", SUM_RE, S_IM[0], S_IM[1], partial(n)))


def main():
    jobs_a = [("v", c, S_IM[0], S_IM[1], z) for c in A_V] + [("h", c, A_RE[0], A_RE[1], z) for c in H]
    jobs_b = [("v", c, S_IM[0], S_IM[1], z) for c in B_V] + [("h", c, B_RE[0], B_RE[1], z) for c in H]
    jobs_w = [("v", c, S_IM[0], S_IM[1], z) for c in WALL_V]
    with Pool() as pool:
        a = pool.map(line, jobs_a)
        b = pool.map(line, jobs_b)
        wall = pool.map(line, jobs_w)
        sums = pool.map(sum_line, SUM_NS)
        ts = [k * 0.02 for k in range(0, 3401)]          # the critical line up to 68
        crit = pool.map(z, [complex(0.5, t) for t in ts])
    feed = []
    for s in [complex(2, 1.2), complex(3.2, -1.4), complex(1.5, -0.4)]:
        w = z(s)
        feed.append({"s": [s.real, s.imag], "w": [round(w.real, 4), round(w.imag, 4)]})

    # Checks: the mirror formula, the trivial zeros, the first zeros on the line.
    def mirror(s):
        return 2 ** s * mp.pi ** (s - 1) * mp.sin(mp.pi * s / 2) * mp.gamma(1 - s) * mp.zeta(1 - s)
    checks = {
        "mirror_max_err": float(max(abs(mp.zeta(s) - mirror(s)) for s in
                                    [mp.mpc(-3.3, 1.1), mp.mpc(0.3, 4), mp.mpc(2.5, -1), mp.mpc(-6.5, 0.2)])),
        "trivial": {str(k): float(abs(mp.zeta(k))) for k in (-2, -4, -6)},
        "first_zero_abs": float(abs(mp.zeta(mp.mpc(0.5, 14.134725)))),
        "zeta_half": float(mp.zeta(0.5)),
    }
    assert checks["mirror_max_err"] < 1e-8, checks
    assert all(v < 1e-12 for v in checks["trivial"].values()), checks
    assert checks["first_zero_abs"] < 1e-5, checks

    data = {
        "window_out": {"re": W_RE, "im": W_IM},
        "window_in": {"re": S_RE, "im": S_IM},
        "grid_a": a, "grid_b": b, "wall": wall,
        "sums": {"re": SUM_RE, "ns": SUM_NS, "lines": sums},
        "crit": {"t": [round(t, 3) for t in ts],
                 "w": [[round(w.real, 4), round(w.imag, 4)] for w in crit]},
        "feed": feed,
        "checks": checks,
    }
    OUT.write_text(json.dumps(data))
    print("wrote", OUT, checks)


if __name__ == "__main__":
    main()
