"""Riemann's map (chapter 5): colored pictures of the zeta function.

Domain coloring: each input point s is painted by where zeta(s) lands.
The direction of zeta(s) from 0 picks the hue (red = straight right, then
round the color wheel), and the distance picks the brightness: black at 0,
full color at distance 1, nearly white far away (on a log scale). So a zero is a point where
every color meets around a black center, and the one exception (the pole at
s = 1) is a white-hot point.

Writes (everything the chapter 5 scenes show; they only read these files):
  data/map_full.png        zeta on Re -7..5, Im -2.45..2.45 (the full map)
  data/map_sum_N.png       Euler's sum cut off after N terms, Re 0.3..5
                           (N = 12, 40, 160: right of 1 they agree, left of 1
                           they do not settle)
  data/map_zoom.png        close-up around the zero at s = -4 (brightened)
  data/map_strip.png       Re -2..3, Im -2.45..66 (the climb up the strip)
  data/map_wheel.png       the output plane itself, colored the same way
  data/map.json            region sizes, the sample points fed in, checks
"""
import json
from multiprocessing import Pool

import mpmath as mp
import numpy as np
from PIL import Image

from _common import DATA, save

mp.mp.dps = 15

# The full map: Re -7..5 (12 units), Im -2.45..2.45 (4.9 units).
FULL = dict(re=(-7.0, 5.0), im=(-2.45, 2.45), ppu=160)
SUMS = dict(re=(0.3, 5.0), im=(-2.45, 2.45), ppu=160)
ZOOM = dict(re=(-4.6, -3.4), im=(-0.6, 0.6), ppu=400)
STRIP = dict(re=(-2.0, 3.0), im=(-2.45, 66.0), ppu=80)
WHEEL = dict(re=(-3.0, 3.0), im=(-3.0, 3.0), ppu=60)
SUM_NS = [12, 40, 160]
# The close-up is brightened (values x 40) so its colors show; the zero stays
# exactly where it is, and the scene labels the inset as a close-up.
ZOOM_GAIN = 40.0


def color(w):
    """RGB (0..255) for complex values w: hue = direction, lightness = distance."""
    w = np.asarray(w, complex)
    hue = (np.angle(w) / (2 * np.pi)) % 1.0
    r = np.where(np.isfinite(np.abs(w)), np.abs(w), 1e9)
    # Brightness follows the distance on a log scale, so the left half of the
    # map (where zeta is small) still shows its colors: 0 -> black,
    # 1 -> full color (0.5), far away -> nearly white.
    light = 0.5 + 0.42 * np.tanh(np.log(np.maximum(r, 1e-12)) / 2.5)
    sat = 0.85
    # HSL -> RGB
    c = (1 - np.abs(2 * light - 1)) * sat
    hp = hue * 6
    x = c * (1 - np.abs(hp % 2 - 1))
    z = np.zeros_like(c)
    k = np.floor(hp).astype(int) % 6
    rgb = np.select([k[..., None] == i for i in range(6)],
                    [np.stack(t, -1) for t in ((c, x, z), (x, c, z), (z, c, x),
                                               (z, x, c), (x, z, c), (c, z, x))])
    m = light - c / 2
    return np.clip((rgb + m[..., None]) * 255, 0, 255).astype(np.uint8)


def grid(reg):
    (a, b), (c, d), ppu = reg["re"], reg["im"], reg["ppu"]
    w, h = int(round((b - a) * ppu)), int(round((d - c) * ppu))
    xs = a + (np.arange(w) + 0.5) / ppu
    ys = d - (np.arange(h) + 0.5) / ppu            # top row = largest Im
    return xs, ys


def _zeta_row(args):
    y, xs = args
    out = np.empty(len(xs), complex)
    for i, x in enumerate(xs):
        if abs(x - 1) < 1e-9 and abs(y) < 1e-9:
            out[i] = 1e9
        else:
            out[i] = complex(mp.zeta(mp.mpc(x, y)))
    return out


def zeta_image(reg, name, gain=1.0):
    xs, ys = grid(reg)
    with Pool() as pool:
        rows = pool.map(_zeta_row, [(y, xs) for y in ys], chunksize=4)
    Image.fromarray(color(gain * np.array(rows))).save(DATA / name)
    print(f"wrote data/{name}")


def partial_sum_image(reg, n, name):
    xs, ys = grid(reg)
    s = xs[None, :] + 1j * ys[:, None]
    tot = np.zeros_like(s)
    for k in range(1, n + 1):
        tot += np.exp(-s * np.log(k))
    Image.fromarray(color(tot)).save(DATA / name)
    print(f"wrote data/{name}")


def wheel_image(reg, name):
    xs, ys = grid(reg)
    Image.fromarray(color(xs[None, :] + 1j * ys[:, None])).save(DATA / name)
    print(f"wrote data/{name}")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["zoom"]:        # redo only the close-up (seconds, not minutes)
        zeta_image(ZOOM, "map_zoom.png", gain=ZOOM_GAIN)
        raise SystemExit
    zeta_image(FULL, "map_full.png")
    for n in SUM_NS:
        partial_sum_image(SUMS, n, f"map_sum_{n}.png")
    zeta_image(ZOOM, "map_zoom.png", gain=ZOOM_GAIN)
    zeta_image(STRIP, "map_strip.png")
    wheel_image(WHEEL, "map_wheel.png")

    # The points ch5_colors feeds in: input s, output zeta(s), and its color.
    feed = []
    for s in (complex(2.0, 1.2), complex(3.2, -1.4), complex(1.5, -0.4)):
        w = complex(mp.zeta(s))
        feed.append({"s": [s.real, s.imag], "w": [w.real, w.imag],
                     "rgb": color(np.array([w]))[0].tolist()})
    gammas = json.loads((DATA / "zeros.json").read_text())["zeros_imag"]
    out = {
        "full": FULL, "sums": SUMS, "zoom": ZOOM, "strip": STRIP, "wheel": WHEEL,
        "sum_ns": SUM_NS,
        "feed": feed,
        "trivial_zeros": [-2, -4, -6],
        "trivial_check": [abs(complex(mp.zeta(t))) for t in (-2, -4, -6)],
        "zeros_on_strip": [g for g in gammas if g < STRIP["im"][1] - 1.0],
        # A partial sum at s = 2 agrees with zeta(2) more and more; at s = 0.5 it does not settle.
        "settles_at_2": [float(sum(k ** -2.0 for k in range(1, n + 1))) for n in SUM_NS],
        "unsettled_at_half": [float(sum(k ** -0.5 for k in range(1, n + 1))) for n in SUM_NS],
    }
    save("map", out)
