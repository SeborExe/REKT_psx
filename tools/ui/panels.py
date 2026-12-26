"""Tła i ramki interfejsu, w rozdzielczości dwa razy większej niż układ ekranu (320x240).

    python panels.py [KATALOG]      (wymaga numpy, scipy i Pillow)

Przegródki muszą się zgadzać z prostokątami w scripts/ui.gd.
"""
import os
import sys

import numpy as np
from PIL import Image

from relief import Plate, box, gaussian_filter, light, noise, step, to_image

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui"))
W, H = 640, 480
x2 = lambda *r: tuple(2 * v for v in r)
save = lambda im, name: im.save(os.path.join(OUT, name + ".png"))


def cells(x, y, w, h, gx, gy, cols, rows):
    return [(x + c * (w + gx), y + r * (h + gy), w, h) for r in range(rows) for c in range(cols)]


def bolts(p, inset=11):
    for x in (inset, W / 2, W - inset):
        for y in (inset, H - inset):
            if x != W / 2:
                p.rivet(x, y, 5.5)


def inventory():
    p = Plate(H, W, 3)
    p.groove((5, 5, W - 10, H - 10), 9, 2.4, 1.8)
    for r in cells(116, 27, 63, 37, 4, 3, 3, 4):
        p.recess(x2(*r), 6, 6)
    for i in range(3):
        p.recess(x2(116 + i * 67, 6, 63, 16), 3.5, 5, 2.5, 1.2)
    p.recess(x2(8, 6, 102, 16), 3.5, 5, 2.5, 1.2)
    p.recess(x2(8, 27, 102, 98), 9, 8, 4, 2.2, (.013, .016, .020))
    p.recess(x2(8, 130, 102, 30), 6, 8, 3, 2.0, (.004, .009, .007))
    p.recess(x2(8, 165, 102, 19), 4, 5, 2.5)
    p.recess(x2(8, 190, 305, 43), 5, 6)
    p.scratch(120)
    p.wear()
    p.blood(604, 372, 62, 5)
    p.blood(18, 250, 34, 8, .8)
    save(to_image(p.picture()), "ekwipunek")


def trunk():
    p = Plate(H, W, 4)
    # prawa połowa to dębowa skrzynia okuta tą samą stalą
    grain = noise(H, W, 7, 50, 5, 16)
    board = np.floor(np.arange(H) / 60.0)
    seam = np.minimum(np.arange(H) % 60, 60 - np.arange(H) % 60)[:, None] * np.ones((1, W))
    tone = np.random.default_rng(6).uniform(.75, 1.15, 20)[board.astype(int)][:, None]
    k = np.zeros((H, W), np.float32)
    k[:, 322:626] = 1
    k[:12] = k[366:] = 0
    k = gaussian_filter(k, .7)
    wood = np.stack([.072 * tone * (.55 + .9 * grain), .036 * tone * (.5 + .9 * grain), .017 * tone * (.5 + .9 * grain)], -1)
    p.color = p.color * (1 - k[..., None]) + wood * k[..., None]
    p.gloss = p.gloss * (1 - k) + .03 * k
    p.height = p.height * (1 - k) + k * (-2.5 + grain * 2.0 - 3.5 * np.exp(-(seam / 1.6) ** 2))
    p.edge = np.minimum(p.edge, 90 - 88 * np.clip(np.abs(np.gradient(k)[1]) + np.abs(np.gradient(k)[0]), 0, .2) * 5)
    p.groove((5, 5, W - 10, H - 10), 9, 2.4, 1.8)
    for x in (10, 166):
        for r in cells(x, 27, 46, 36, 3, 3, 3, 4):
            p.recess(x2(*r), 6, 6, tint=(.021, .016, .012) if x > 99 else None)
    for x in (10, 166):
        p.recess(x2(x, 6, 144, 16), 3.5, 5, 2.5, 1.2, (.021, .016, .012) if x > 99 else None)
    p.recess(x2(8, 190, 305, 43), 5, 6)
    p.scratch(90)
    p.wear(.9, .8)
    p.blood(300, 20, 40, 9, .7)
    save(to_image(p.picture()), "skrzynia")


def blanks():
    """Zardzewiałe blachy na miejsca, których ekwipunek jeszcze nie ma. O 1 px układu większe od przegródki."""
    for name, w, h, seed in (("zaslepka", 63, 37, 21), ("zaslepka_skrzyni", 46, 36, 22)):
        w, h = 2 * w + 4, 2 * h + 4
        p = Plate(h, w, seed)
        d = box(h, w, (2, 2, w - 4, h - 4), 4)
        p.color *= .62
        p.height -= 4 * step(d, -3, 0)
        p.edge = np.minimum(p.edge, np.abs(d))
        for x in (11, w - 11):
            for y in (11, h - 11):
                p.rivet(x, y, 4.0)
        p.scratch(14)
        p.wear(1.35, .8)
        save(to_image(p.picture(ambient=.26), step(-d, -.6, .8)), name)


def backdrop():
    """Ciemna, zardzewiała blacha pod listy, opcje i zapisy."""
    p = Plate(H, W, 7)
    p.groove((5, 5, W - 10, H - 10), 9, 2.4, 1.8)
    p.recess(x2(12, 6, 296, 15), 3.5, 5, 2.5, 1.2)
    p.recess(x2(12, 26, 296, 202), 6, 8, 3.5, 2.0, (.017, .018, .020))
    for x in (11, W - 11):
        for y in (11, H - 11):
            p.rivet(x, y, 5.0)
    p.scratch(90)
    p.wear(1.1, 1.0)
    p.blood(560, 440, 70, 12, .8)
    save(to_image(p.picture()), "blacha")


def frame():
    """Ramka okien, rozciągana jak dziewięć pól (margines 16 px)."""
    n = 96
    p = Plate(n, n, 9)
    d = box(n, n, (2, 2, n - 4, n - 4), 7)
    p.recess((9, 9, n - 18, n - 18), 5, 5, 2.5, 1.4, (.020, .022, .025))
    for x in (6.5, n - 6.5):
        for y in (6.5, n - 6.5):
            p.rivet(x, y, 2.6)
    p.height -= 5 * step(d, -3, 0)
    p.edge = np.minimum(p.edge, np.abs(d))
    p.wear(.8, .5)
    inside = step(-box(n, n, (9, 9, n - 18, n - 18), 5), 1, 4)
    # środek jest gładki, bo się rozciąga
    rgb = p.picture()
    mid = np.array([.021, .023, .027])
    rgb = rgb * (1 - inside[..., None]) + (mid + .5 * (rgb - mid) * np.exp(np.minimum(0, box(n, n, (9, 9, n - 18, n - 18), 5) + 2) / 3)[..., None]) * inside[..., None]
    alpha = step(-d, -.6, .6) * (1 - .10 * inside)
    save(to_image(rgb, alpha), "ramka")
    # świecąca obwódka wybranego pola
    d = box(64, 64, (8, 8, 48, 48), 5)
    line = np.exp(-(np.abs(d + 1) / 1.3) ** 2)
    glow = np.where(d < 0, np.exp(d / 7) * .42, np.exp(-d / 2.6) * .55)
    rgb = np.ones((64, 64, 3)) * np.array([255, 255, 255])
    Image.fromarray(np.dstack([rgb, np.clip(line + glow, 0, 1) * 255]).astype(np.uint8)).save(os.path.join(OUT, "wybor.png"))


def paper():
    """Pożółkła kartka z zagnieceniami, zaciekami i naderwanymi brzegami."""
    w, h = 456, 440
    n = lambda c, i, o=5, s=1.0: noise(h, w, c, 700 + i, o, s)
    d = box(h, w, (14, 12, w - 32, h - 30), 2) + (n(30, 1) - .5) * 7 + (n(5, 2, 3) - .5) * 4
    a = step(-d, -.5, .8)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    fold = lambda c, q, amp: amp * np.exp(-np.abs(c - q) / 2.2) - amp * .5 * np.exp(-((c - q - 3) / 5) ** 2)
    height = (n(3, 3, 2) - .5) * .40 + (n(70, 4) - .5) * 5 + fold(yy + (n(60, 5) - .5) * 4, h * .35, 1.5) + fold(yy + (n(60, 6) - .5) * 4, h * .67, -1.4) + fold(xx + (n(60, 7) - .5) * 4, w * .5, 1.2)
    age = np.exp(np.minimum(d, 0) / 22)
    ring = np.exp(-((np.hypot(xx - 352, yy - 336) - 44) / 3.0) ** 2) * n(20, 8) * 1.1  # ślad po kubku
    stain = step(n(120, 9), .55, .75) * .35
    k = np.clip(age * .75 + stain + ring * .6, 0, 1)[..., None]
    color = np.array([.44, .37, .235]) * (.88 + .20 * n(8, 10, 4))[..., None]
    color = color * (1 - k) + np.array([.20, .125, .055]) * k
    rgb = light(height, color, np.zeros((h, w)), ambient=.42)
    spat = step(n(9, 11, 4) + .8 * np.exp(-np.hypot(xx - 60, yy - 390) / 60), 1.02, 1.12)[..., None]
    rgb = rgb * (1 - spat * .9) + np.array([.14, .012, .010]) * spat * .9
    shade = gaussian_filter(np.roll(a, (7, 5), (0, 1)), 6) * .75
    save(to_image(rgb * a[..., None], np.maximum(a, shade)), "papier")


def stroke():
    """Pociągnięcie pędzlem umoczonym we krwi: podkład wybranego wiersza menu."""
    w, h = 400, 52
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    n = lambda c, i, o=4, s=1.0: noise(h, w, c, 900 + i, o, s)
    t = xx / w
    mid = h * .52 + 3 * np.sin(t * 5 + .6)
    half = h * .33 * (1 - .35 * t) * step(t, 0, .03) + (n(26, 1) - .5) * 9
    body = step(half - np.abs(yy - mid), -1.5, 2.5)
    dry = step(n(5, 2, 3, 26) + .55 * (1 - t), .42 + .55 * t ** 1.6, .70 + .5 * t ** 1.6)
    a = body * dry * step(1 - t, 0, .10)
    rng = np.random.default_rng(3)
    for _ in range(26):
        x, y, r = rng.uniform(0, w), rng.uniform(4, h - 4), rng.uniform(.8, 2.6)
        a = np.maximum(a, step(r - np.hypot((xx - x) * .7, yy - y), -.5, .8) * .9)
    v = .55 + .7 * n(4, 3, 3, 18)
    rgb = np.stack([.15 * v, .007 * v, .006 * v], -1)
    save(to_image(rgb, a * .92), "smuga")


def glow():
    """Miękka plama światła pod przedmiotami i pod napisami."""
    yy, xx = np.mgrid[-1:1:96j, -1:1:128j]
    a = np.clip(1 - np.hypot(xx, yy), 0, 1) ** 1.4
    Image.fromarray(np.dstack([np.full((96, 128, 3), 255.0), a * 255]).astype(np.uint8)).save(os.path.join(OUT, "poswiata.png"))


os.makedirs(OUT, exist_ok=True)
for make in (inventory, trunk, blanks, backdrop, frame, paper, stroke, glow):
    make()
