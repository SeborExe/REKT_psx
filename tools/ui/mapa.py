"""Rysuje mapę miasteczka na pergaminie: assets/ui/mapa.png, 320x240.

Bierze ulice, budynki i brzeg z tools/blender/world.py, więc zawsze zgadza się z terenem (wymaga bpy).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "blender"))
import world

VIEW = (170, 38, 1380, 1035)  # ten sam wycinek co Ui.MAP_VIEW
K = 4
W, H = 320 * K, 240 * K
k = W / VIEW[2]
P = lambda x, y: ((x - VIEW[0]) * k, (y - VIEW[1]) * k)
INK, PAPER, SEA, ROAD = (62, 40, 24), (196, 172, 126), (150, 142, 112), (222, 204, 160)
rr = random.Random(4)

land = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(land)
d.polygon([P(*q) for q in world.COAST], fill=255)
d.ellipse((*P(278, 666), *P(422, 830)), fill=255)
im = Image.new("RGB", (W, H), SEA)
im.paste(PAPER, mask=land)
d = ImageDraw.Draw(im)
for r in (26, 17, 9):  # linie wody wzdłuż brzegu
    a = np.asarray(land.filter(ImageFilter.GaussianBlur(r)), np.float32)
    ring = Image.fromarray(((np.abs(a - 18) < 5) * 150).astype(np.uint8))
    im.paste((104, 92, 68), mask=ring)
edge = land.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
im.paste(INK, mask=edge)

walk = [q for n, q in world.WALK.items()]
taken = lambda x, y, m: any(a - m < x < c + m and b - m < y < e + m for a, b, c, e in walk + list(world.BUILDINGS.values()))
for _ in range(2600):  # las
    x, y = rr.uniform(180, 1540), rr.uniform(35, 1070)
    u, v = P(x, y)
    if not (0 <= u < W and 0 <= v < H) or land.getpixel((int(u), int(v))) == 0 or taken(x, y, 14) or not (y < 330 and x < 940 or rr.random() < .14) or 270 < x < 430 and y > 640:
        continue
    d.line((u, v, u, v + 9), fill=INK, width=2)
    d.polygon([(u - 6, v + 3), (u, v - 11), (u + 6, v + 3)], fill=(120, 112, 74), outline=INK)
for q in walk:
    d.rectangle((*P(q[0] - 1, q[1] - 1), *P(q[2] + 1, q[3] + 1)), fill=ROAD)
for q in ((582, 216, 634, 264), (653, 216, 700, 264)):  # pola
    for i in range(7):
        x = q[0] + (q[2] - q[0]) * i / 6
        d.line((*P(x, q[1]), *P(x, q[3])), fill=(134, 104, 46), width=3)
d.line((*P(702, 240), *P(815, 240)), fill=(96, 98, 84), width=9)
d.rectangle((*P(612, 608), *P(676, 670)), fill=(128, 128, 108), outline=INK, width=3)
d.rectangle((*P(741, 511), *P(770, 559)), fill=(176, 140, 88), outline=INK, width=3)
for n, (a, b, c, e) in world.BUILDINGS.items():
    x0, y0 = P(a, b)
    x1, y1 = P(c, e)
    d.rectangle((x0 + 4, y0 + 4, x1 + 4, y1 + 4), fill=(120, 96, 64))
    d.rectangle((x0, y0, x1, y1), fill=(170, 128, 84), outline=INK, width=4)
    if min(x1 - x0, y1 - y0) > 34:  # kalenica
        m = ((x0 + x1) / 2, (y0 + y1) / 2)
        d.line((x0, m[1], x1, m[1]) if x1 - x0 > y1 - y0 else (m[0], y0, m[0], y1), fill=INK, width=2)
u, v = P(326, 748)
d.line((u, v - 26, u, v + 22), fill=(120, 20, 14), width=9)
d.line((u - 15, v - 11, u + 15, v - 11), fill=(120, 20, 14), width=9)
u, v = P(1440, 880)  # róża wiatrów
d.polygon([(u, v - 58), (u + 12, v), (u, v + 58), (u - 12, v)], outline=INK, fill=PAPER)
d.polygon([(u, v - 58), (u + 12, v), (u - 12, v)], fill=INK)
d.line((u - 38, v, u + 38, v), fill=INK, width=4)

# lekkie drżenie ręki, włókna papieru, przypalone brzegi
a = np.asarray(im, np.float32)
rng = np.random.default_rng(2)
soft = lambda n, m: np.asarray(Image.fromarray(rng.random((n, m)).astype(np.float32)).resize((W, H), Image.BICUBIC))
yy, xx = np.mgrid[0:H, 0:W]
a = a[np.clip(yy + (soft(48, 64) - .5) * 9, 0, H - 1).astype(int), np.clip(xx + (soft(48, 64) - .5) * 9, 0, W - 1).astype(int)]
a *= (.82 + .26 * soft(9, 12) + .10 * soft(120, 160))[..., None]
rim = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)) / K + soft(24, 32) * 10
a *= np.clip(.35 + rim / 22, 0, 1)[..., None]
os.makedirs(os.path.join(ROOT, "assets", "ui"), exist_ok=True)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((320, 240), Image.LANCZOS).save(os.path.join(ROOT, "assets", "ui", "mapa.png"))
