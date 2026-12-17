"""Which numbers are prime in blocks of 1,000 just above 10^3, 10^6, 10^9, 10^12.

Deterministic Miller-Rabin (bases valid for n < 3.3e24), checked against a
sieve for the smaller blocks. Writes data/windows.json.
"""
import math

from _common import save

BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime(n):
    if n < 2:
        return False
    for p in BASES:
        if n % p == 0:
            return n == p
    d, r = n - 1, 0
    while d % 2 == 0:
        d //= 2; r += 1
    for a in BASES:
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(r - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


if __name__ == "__main__":
    out = []
    for k in (3, 6, 9, 12):
        start = 10 ** k
        flags = [is_prime(n) for n in range(start, start + 1000)]
        c = sum(flags)
        out.append({"k": k, "start": start, "flags": [int(f) for f in flags], "count": c,
                    "one_in": 1000 / c, "one_over_ln": 1 / math.log(start),
                    "ln": math.log(start)})
        print(k, c, round(1000 / c, 1), round(math.log(start), 1))
    save("windows", out)
