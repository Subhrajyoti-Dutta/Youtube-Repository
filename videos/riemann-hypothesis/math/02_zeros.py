"""First zeros of the zeta function (mpmath, 30 digits) and zeta at a few points."""
import mpmath as mp

from _common import save

mp.mp.dps = 30
N_ZEROS = 100

if __name__ == "__main__":
    zs = [mp.zetazero(n) for n in range(1, N_ZEROS + 1)]
    out = {
        "zeros_imag": [float(z.imag) for z in zs],
        "max_abs_real_minus_half": float(max(abs(z.real - mp.mpf(1) / 2) for z in zs)),
        "max_abs_zeta_at_zero": float(max(abs(mp.zeta(z)) for z in zs)),
        "zeta_2": float(mp.zeta(2)), "pi2_over_6": float(mp.pi ** 2 / 6),
        "trivial_zero_checks": {str(-2 * k): float(abs(mp.zeta(-2 * k))) for k in range(1, 6)},
        # Partial sums of 1/n^2 and partial Euler products at s=2 (both -> pi^2/6)
        "basel_partial_sums": [float(mp.nsum(lambda n: 1 / n ** 2, [1, m])) for m in (1, 2, 3, 4, 5, 10, 100, 1000)],
    }
    ps = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    prod, prods = mp.mpf(1), []
    for p in ps:
        prod *= 1 / (1 - mp.mpf(p) ** -2)
        prods.append(float(prod))
    out["euler_product_partial"] = {"primes": ps, "values": prods}
    save("zeros", out)


def zeros_up_to_height(T):
    """Riemann-von Mangoldt count N(T) ~ T/2pi log(T/2pi e) + 7/8 (error O(log T))."""
    T = mp.mpf(T)
    return T / (2 * mp.pi) * mp.log(T / (2 * mp.pi * mp.e)) + mp.mpf(7) / 8


if __name__ == "__main__":
    import json
    from _common import DATA
    d = json.loads((DATA / "zeros.json").read_text())
    d["zeros_up_to_3e12"] = float(zeros_up_to_height(3e12))
    d["check_N_of_100th_zero"] = float(zeros_up_to_height(d["zeros_imag"][-1]))
    save("zeros", d)
