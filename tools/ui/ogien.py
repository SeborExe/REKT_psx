"""Rysuje płomień i ślad po ogniu.

  python ogien.py            zapisuje assets/ui/ogien.png (16 klatek w siatce 4 na 4, w pętli) i assets/ui/sadza.png
"""
import os

import numpy as np
from PIL import Image

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui"))
W, H, FRAMES, COLS = 40, 56, 16, 4
RAMP = [(0, (0, 0, 0)), (.16, (58, 8, 0)), (.36, (170, 38, 2)), (.58, (240, 112, 10)), (.80, (255, 190, 58)), (1, (255, 244, 178))]
rng = np.random.default_rng(66)


def tiled(period, cells):
    """Szum, który powtarza się w pionie co period komórek, więc płomień bez końca płynie w górę."""
    grid = rng.random((period, cells + 1))

    def at(y, x):
        i, j = np.floor(y).astype(int), np.clip(np.floor(x).astype(int), 0, cells - 1)
        fy, fx = y - np.floor(y), np.clip(x - j, 0, 1)
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        g = lambda a, b: grid[a % period, b]
        return (g(i, j) * (1 - fx) + g(i, j + 1) * fx) * (1 - fy) + (g(i + 1, j) * (1 - fx) + g(i + 1, j + 1) * fx) * fy
    return at


def flame():
    big, mid, small = tiled(3, 4), tiled(6, 7), tiled(12, 13)
    y, x = np.mgrid[0:H, 0:W].astype(float)
    up, side = 1 - (y + .5) / H, (x + .5) / W  # up: 0 u podstawy, 1 na czubku
    sheet = np.zeros((H * FRAMES // COLS, W * COLS, 3), np.uint8)
    for f in range(FRAMES):
        t = f / FRAMES
        n = .5 * big((up * -2.0 + 3 * t) % 3, side * 4) + .32 * mid((up * -4.2 + 6 * t) % 6, side * 7) + .18 * small((up * -8.5 + 12 * t) % 12, side * 13)
        sway = .10 * np.sin(2 * np.pi * (t - up * .8)) * up
        off = np.abs(side - .5 - sway) / ((.40 * (1 - up) ** .55 + .02) * np.clip(.45 + up / .16, 0, 1) ** .7)  # u podstawy węższy, żeby nie stał jak na talerzu
        heat = (1.25 - off ** 1.7) * (1.06 - up * .92) + (n - .52) * (1.15 + .9 * up)
        heat *= np.clip(up / .13 + .12, 0, 1) * np.clip((1 - np.abs(side * 2 - 1)) / .10, 0, 1) * np.clip((1 - up) / .08, 0, 1)
        heat = np.clip(heat, 0, 1)
        heat = np.where(heat < .15, 0, np.round(heat * 11) / 11)  # kilka równych odcieni, jak z palety
        rgb = np.stack([np.interp(heat, [k for k, _ in RAMP], [c[i] for _, c in RAMP]) for i in range(3)], -1)
        r, c = divmod(f, COLS)
        sheet[r * H:(r + 1) * H, c * W:(c + 1) * W] = rgb
    Image.fromarray(sheet).save(os.path.join(OUT, "ogien.png"))


def soot():
    y, x = np.mgrid[-1:1:64j, -1:1:64j]
    a, r = np.arctan2(y, x), np.hypot(x, y)
    n = tiled(9, 9)((y + 1) * 4.5, (x + 1) * 4.4)
    edge = .84 + .04 * np.sin(3 * a + 1) + .05 * np.sin(7 * a) + .03 * np.sin(13 * a + 2) + .14 * (n - .5)
    alpha = np.clip((edge - r) / .34, 0, 1) * (.62 + .38 * n)
    im = np.dstack([np.full((64, 64), v) for v in (9., 7., 6.)] + [np.round(alpha * 7) / 7 * 165]).astype(np.uint8)
    Image.fromarray(im, "RGBA").save(os.path.join(OUT, "sadza.png"))


if __name__ == "__main__":
    flame()
    soot()
