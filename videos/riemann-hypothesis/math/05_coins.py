"""Coin-flip random walks for chapter 3 (seeded, so every render is identical).

Writes data/coins.json:
  cloud_paths   120 walkers, position after each of the first 100 flips
  cloud_at      the same 120 walkers after 100, 10,000 and 1,000,000 flips
                (the later steps are drawn as exact binomial sums)
  rms           root-mean-square distance of those walkers at each count
  fan           24 walkers over 10,000 flips, position every 50 flips
"""
import numpy as np

from _common import save

rng = np.random.default_rng(20261217)

N_CLOUD = 120
steps = rng.choice([-1, 1], size=(N_CLOUD, 100))
paths = np.concatenate([np.zeros((N_CLOUD, 1), int), np.cumsum(steps, axis=1)], axis=1)
p100 = paths[:, -1]
# k heads out of m more flips moves a walker by 2k - m
p1e4 = p100 + 2 * rng.binomial(10_000 - 100, 0.5, N_CLOUD) - (10_000 - 100)
p1e6 = p1e4 + 2 * rng.binomial(1_000_000 - 10_000, 0.5, N_CLOUD) - (1_000_000 - 10_000)
cloud_at = {"100": p100.tolist(), "10000": p1e4.tolist(), "1000000": p1e6.tolist()}
rms = {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in cloud_at.items()}

N_FAN, STEP = 24, 50
fs = rng.choice([-1, 1], size=(N_FAN, 10_000))
fan = np.concatenate([np.zeros((N_FAN, 1), int), np.cumsum(fs, axis=1)], axis=1)[:, ::STEP]

save("coins", {"cloud_paths": paths.tolist(), "cloud_at": cloud_at, "rms": rms,
               "fan_step": STEP, "fan": fan.tolist()})
print("rms distance:", {k: round(v, 1) for k, v in rms.items()})
