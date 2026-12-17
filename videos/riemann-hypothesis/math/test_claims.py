"""Every number shown in the video, checked against published values.

Run with: python -m mathvid verify videos/riemann-hypothesis
"""
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
P = json.loads((DATA / "primes.json").read_text())
Z = json.loads((DATA / "zeros.json").read_text())
W = json.loads((DATA / "waves.json").read_text())


def test_prime_counts_match_published_table():
    # OEIS A006880
    known = [4, 25, 168, 1229, 9592, 78498, 664579, 5761455]
    assert [P["pi_powers_of_10"][str(10 ** k)] for k in range(1, 9)] == known


def test_first_primes():
    assert P["primes_to_1000"][:10] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]


def test_li_beats_x_over_logx_and_error_within_rh_bound():
    # li(x) is the better guess from x = 1000 on (below that, x/ln x happens to be closer).
    for e in P["estimates"][2:]:
        assert abs(e["li"] - e["pi"]) < abs(e["x_over_lnx"] - e["pi"])
    # Schoenfeld: under RH, |pi(x)-li(x)| < sqrt(x) log x/(8 pi) for x >= 2657
    for e in P["error_curve"]:
        if e["x"] >= 2657:
            assert abs(e["error"]) < e["rh_bound"]


def test_first_zeros_match_odlyzko_tables():
    # Odlyzko, first zeros: 14.134725141..., 21.022039638..., 25.010857580...
    assert abs(Z["zeros_imag"][0] - 14.134725141734693) < 1e-9
    assert abs(Z["zeros_imag"][1] - 21.022039638771555) < 1e-9
    assert abs(Z["zeros_imag"][2] - 25.010857580145688) < 1e-9
    assert Z["max_abs_real_minus_half"] < 1e-20
    assert Z["max_abs_zeta_at_zero"] < 1e-20


def test_basel_and_euler_product():
    assert abs(Z["zeta_2"] - math.pi ** 2 / 6) < 1e-12
    assert abs(Z["basel_partial_sums"][-1] - math.pi ** 2 / 6) < 1.1e-3
    assert abs(Z["euler_product_partial"]["values"][-1] - math.pi ** 2 / 6) < 0.015
    v = Z["euler_product_partial"]["values"]
    assert all(a < b for a, b in zip(v, v[1:]))  # climbs steadily toward pi^2/6
    assert all(v < 1e-20 for v in Z["trivial_zero_checks"].values())


def test_waves_rebuild_the_staircase():
    assert W["max_err_100_away_from_jumps"] < 1.0


def test_number_of_verified_zeros():
    # Platt & Trudgian (2021): RH holds up to height 3e12 -> "more than twelve trillion zeros"
    assert 12e12 < Z["zeros_up_to_3e12"] < 13e12
    assert abs(Z["check_N_of_100th_zero"] - 100) < 1.5


def test_prime_gap_887_907():
    ps = P["primes_to_1000"]
    i = ps.index(887)
    assert ps[i + 1] == 907  # 19 composite numbers in between


def test_density_one_in_7_14_21_28():
    assert round(1 / P["density"][0]["one_over_lnx"]) == 7          # near 1,000
    assert round(1 / P["density"][3]["one_over_lnx"]) == 14         # near 1,000,000
    assert round(math.log(1e9)) == 21 and round(math.log(1e12)) == 28
    assert abs(P["density"][3]["fraction"] - 1 / 14) < 0.01         # measured


def test_quoted_li_errors():
    e = {x["x"]: x for x in P["estimates"]}
    assert round(e[10 ** 6]["li"] - e[10 ** 6]["pi"], -1) == 130
    assert round(e[10 ** 8]["li"] - e[10 ** 8]["pi"], -1) == 750


def test_windows_match_sieve_and_gauss():
    import json as _j
    W2 = _j.loads((DATA / "windows.json").read_text())
    ps = set(P["primes_to_10000"])
    w3 = W2[0]
    assert [n for n, f in zip(range(1000, 2000), w3["flags"]) if f] == sorted(p for p in ps if 1000 <= p < 2000)
    assert w3["count"] == 135
    # "about 1 in 7, 14, 21, 28": 1/ln rounds to these (the narration quotes Gauss's rate)
    assert [round(w["ln"]) for w in W2] == [7, 14, 21, 28]


def test_coin_walks_spread_like_square_root():
    C = json.loads((DATA / "coins.json").read_text())
    for n, r in C["rms"].items():
        assert 0.8 < r / math.sqrt(int(n)) < 1.2, (n, r)
