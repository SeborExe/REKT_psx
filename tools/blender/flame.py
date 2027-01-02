"""Ogień w piecach: płomienie liczone z szumu, zapętlone w szesnastu klatkach.

    python flame.py

Zapisuje assets/ui/ogien.png (klatki 34x34 w jednym rzędzie, dla zagadki z piecami). picture() daje jedną dużą klatkę, którą town.py stawia w piecu jako świecącą kartę.
"""
import os

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "ui"))
FRAMES, SIZE = 16, 34


def noise(x, y, px, py, seed):
    """Gładki szum o okresie (px, py)."""
    g = np.random.default_rng(seed).random((py, px))
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - xi, y - yi
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    at = lambda i, j: g[(yi + j) % py, (xi + i) % px]
    return (at(0, 0) * (1 - fx) + at(1, 0) * fx) * (1 - fy) + (at(0, 1) * (1 - fx) + at(1, 1) * fx) * fy


def heat(w, h, t, seed=0):
    """Jak gorąco jest w każdym punkcie, 0 do 1. t: 0 do 1, potem wszystko się powtarza."""
    v, u = np.mgrid[0:h, 0:w]
    u, v = (u + .5) / w * 2 - 1, 1 - (v + .5) / h  # v: 0 na dole
    sway = (noise(np.full_like(v, .5) * 0 + 1.3, v * 2 - t * 4, 8, 4, seed + 9) - .5) * .55 * v
    x = u + sway
    big = noise((x + 1) * 2.2, v * 1.7 - t * 4, 9, 4, seed + 1)
    mid = noise((x + 1) * 4.6, v * 3.4 - t * 8, 16, 8, seed + 2)
    small = noise((x + 1) * 9.5, v * 6.0 - t * 16, 32, 16, seed + 3)
    n = big * .55 + mid * .30 + small * .15
    tongues = .74 + .26 * np.cos(u * 7.5 + seed) * (1 - .4 * np.abs(u))
    body = 1.18 * tongues * (1 - np.abs(u) ** 3.2) - v * (1.05 + .35 * np.abs(u))
    return np.clip((body + (n - .5) * (1.0 + 1.1 * v) - .02) * 1.4, 0, 1)


def colours(q):
    """Od ciemnej czerwieni przez pomarańcz do jasnej żółci, z przezroczystością."""
    stops = np.array([0, .16, .38, .62, .84, 1])
    rgb = np.array([(70, 6, 0), (150, 20, 2), (226, 66, 6), (250, 130, 18), (255, 196, 70), (255, 236, 160)], float)
    a = np.clip(q * 3.2, 0, 1) ** 1.2
    return np.dstack([np.interp(q, stops, rgb[:, i]) for i in range(3)] + [a * 255]).astype(np.uint8)


def picture(path, seed=0, t=.3, size=256):
    Image.fromarray(colours(heat(size, size, t, seed))).save(path)
    return path


if __name__ == "__main__":
    sheet = np.concatenate([colours(heat(SIZE * 3, SIZE * 3, k / FRAMES, 4).reshape(SIZE, 3, SIZE, 3).mean((1, 3))) for k in range(FRAMES)], 1)
    Image.fromarray(sheet).save(os.path.join(OUT, "ogien.png"))
    print("ogien", sheet.shape)
