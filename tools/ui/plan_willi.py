"""Rysuje plan willi dla mapy w grze: assets/ui/plan_PIĘTRO.png, 320x240, po jednym arkuszu na piętro.

Pokoje i drzwi bierze z data/plan.json, w metrach od progu willi, tak samo jak tools/blender/villa.py. Podpisy i znaki dopisuje gra.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
K, S = 4, 4.3            # nadpróbkowanie i piksele na metr, S i ZERO te same co Ui.PLAN_SCALE i Ui.PLAN_ZERO
ZERO = (119.0, 199.0)    # gdzie na arkuszu leży próg
W, H = 320 * K, 240 * K
INK, PAPER, FLOOR, VOID, GROUND = (58, 44, 36), (186, 170, 136), (208, 192, 156), (164, 148, 116), (172, 156, 122)
OUTLINE = [(-24.8, 0), (-24.8, -1.6), (-15.8, -1.6), (-15.8, 0), (8.5, 0), (8.5, -1.6), (17.5, -1.6), (17.5, 3.5), (43.7, 3.5), (43.7, 27.5), (16.5, 27.5), (16.5, 25.9), (-1.1, 25.9), (-1.1, 33.9), (-13.9, 33.9), (-13.9, 25.9), (-24.8, 25.9)]
P = lambda x, y: ((ZERO[0] + x * S) * K, (ZERO[1] - y * S) * K)


def soft(rng, n, m):
    return np.asarray(Image.fromarray(rng.random((n, m)).astype(np.float32)).resize((W, H), Image.BICUBIC))


def sheet(floor, seed):
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 10 * K):      # kratka kreślarska
        d.line((x, 0, x, H), fill=(176, 160, 127), width=2)
    for y in range(0, H, 10 * K):
        d.line((0, y, W, y), fill=(176, 160, 127), width=2)
    pts = [P(*p) for p in OUTLINE]
    d.polygon(pts, fill=GROUND)
    if floor["id"] in ("strych", "piwnica"):   # reszta domu tylko przerywaną kreską
        for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
            n = int(max(abs(ax - bx), abs(ay - by)) / 20) or 1
            for i in range(0, n, 2):
                d.line((ax + (bx - ax) * i / n, ay + (by - ay) * i / n, ax + (bx - ax) * (i + 1) / n, ay + (by - ay) * (i + 1) / n), fill=(120, 102, 78), width=4)
    for r in floor["rooms"]:
        x0, y0, x1, y1 = r["rect"]
        a, b = P(x0, y1), P(x1, y0)
        kind = r.get("kind", "")
        d.rectangle((*a, *b), fill=VOID if kind == "void" else FLOOR, outline=INK, width=6 if kind != "stairs" else 4)
        if kind == "void":             # przestrzeń nad pokojem piętro niżej
            d.line((*a, *b), fill=(128, 110, 84), width=3)
            d.line((a[0], b[1], b[0], a[1]), fill=(128, 110, 84), width=3)
        elif kind == "stairs":
            across = x1 - x0 <= y1 - y0
            n = int((y1 - y0 if across else x1 - x0) / .62)
            for i in range(1, n):
                if across:
                    y = a[1] + (b[1] - a[1]) * i / n
                    d.line((a[0], y, b[0], y), fill=INK, width=2)
                else:
                    x = a[0] + (b[0] - a[0]) * i / n
                    d.line((x, a[1], x, b[1]), fill=INK, width=2)
    for door in floor["doors"]:
        u, v = P(door[0], door[1])
        w, t = .75 * S * K, 5
        box = (u - w, v - t, u + w, v + t) if door[2] == "x" else (u - t, v - w, u + t, v + w)
        d.rectangle(box, fill=FLOOR)
        for k in (-1, 1):
            d.rectangle((u + k * w - 3, v - 9, u + k * w + 3, v + 9) if door[2] == "x" else (u - 9, v + k * w - 3, u + 9, v + k * w + 3), fill=INK)
    if "hatch" in floor:               # klapa na strych
        u, v = P(*floor["hatch"])
        d.rectangle((u - 13, v - 13, u + 13, v + 13), outline=INK, width=4)
        d.line((u - 13, v - 13, u + 13, v + 13), fill=INK, width=3)
    u, v = P(40.5, 31.6)
    d.polygon([(u, v - 46), (u + 11, v), (u, v + 46), (u - 11, v)], outline=INK, fill=PAPER)
    d.polygon([(u, v - 46), (u + 11, v), (u - 11, v)], fill=INK)
    a = np.asarray(im, np.float32)
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W]
    a = a[np.clip(yy + (soft(rng, 40, 54) - .5) * 5, 0, H - 1).astype(int), np.clip(xx + (soft(rng, 40, 54) - .5) * 5, 0, W - 1).astype(int)]
    a = a * (.80 + .24 * soft(rng, 9, 12) + .10 * soft(rng, 120, 160))[..., None]
    for at, way in ((W // 3, xx), (2 * W // 3, xx), (H // 2, yy)):      # złożony w szóstkę
        fold = np.abs(way - at + (soft(rng, 12, 16) - .5) * 6)
        a *= (1 - .20 * np.exp(-(fold / 4) ** 2) + .07 * np.exp(-((fold - 9) / 6) ** 2))[..., None]
    stain = np.hypot(xx - W * .86, yy - H * .80) + soft(rng, 20, 26) * 60
    a *= (1 - .16 * np.exp(-((stain - 150) / 9) ** 2) - .06 * (stain < 150))[..., None]   # ślad po kubku
    rim = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / K + soft(rng, 24, 32) * 8
    a *= np.clip(.40 + rim / 16, 0, 1)[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((320, 240), Image.LANCZOS).save(os.path.join(ROOT, "assets", "ui", "plan_%s.png" % floor["id"]))


plan = json.load(open(os.path.join(ROOT, "data", "plan.json"), encoding="utf-8"))
for i, f in enumerate(plan["floors"]):
    sheet(f, 3)
