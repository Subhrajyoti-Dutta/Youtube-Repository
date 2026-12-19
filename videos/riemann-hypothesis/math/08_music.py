"""The music of the primes (chapter 6): numbers for the loudness picture.

Each zero rho = beta + i*gamma (with its mirror image) adds the wave
    -2 Re( x^rho / rho ),
whose size grows like 2 x^beta / |rho|. On the center line (beta = 1/2) that
is a square root; a hypothetical zero at beta = 0.7 would grow like x^0.7.
Also the step positions of the two staircases on 1.5..40 (chapter 6 morph).

Writes data/music.json.
"""
import json
import math

import numpy as np

from _common import DATA, save

X = np.geomspace(1.0, 3000.0, 2400)


def wave(x, beta, gamma):
    rho = complex(beta, gamma)
    return np.array([-2 * (xx ** rho / rho).real for xx in x])


def envelope(x, beta, gamma):
    return 2 * x ** beta / abs(complex(beta, gamma))


def is_prime(n):
    return n > 1 and all(n % q for q in range(2, int(n ** 0.5) + 1))


if __name__ == "__main__":
    g = json.loads((DATA / "zeros.json").read_text())["zeros_imag"]
    g1 = g[0]
    out = {
        "x": X.round(5).tolist(),
        "gamma": g[:3],
        "on_line": wave(X, 0.5, g1).round(5).tolist(),
        "others": [wave(X, 0.5, gg).round(5).tolist() for gg in g[1:3]],
        "rogue_beta": 0.7,
        "rogue": wave(X, 0.7, g1).round(5).tolist(),
        "env_on": envelope(X, 0.5, g1).round(5).tolist(),
        "env_rogue": envelope(X, 0.7, g1).round(5).tolist(),
    }
    # Staircases on 1.5..40: pi jumps by 1 at each prime; the cleaner version
    # (psi) jumps by log p at each prime power p^k (4, 8, 9, 16, 25, 27, 32).
    steps = []
    for n in range(2, 41):
        for p in range(2, n + 1):
            if is_prime(p):
                k = round(math.log(n, p))
                if p ** k == n:
                    steps.append({"at": n, "prime": p, "power": k, "log_p": math.log(p)})
    out["steps"] = steps
    out["ratio_at_end"] = out["env_rogue"][-1] / out["env_on"][-1]
    save("music", out)
