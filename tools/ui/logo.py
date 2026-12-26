"""Rysuje logo tytułowe REKT, krwawy napis po śmierci, ikonę gry oraz małe plamy krwi i błysk wystrzału.

    python logo.py [KATALOG]      (wymaga numpy, scipy i Pillow)

Litery są ciosane z zardzewiałego żelaza obrośniętego solą, a po nich spływa świeża krew.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from relief import distance_transform_edt, gaussian_filter, light, noise, step, to_image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "..", "assets", "ui"))
FONT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "fonts", "rekt_naglowek.ttf"))


def grain(rng, n, cell, octs):
    out = np.zeros((n, n), np.float32)
    for o in range(octs):
        c = max(2, int(cell / 2 ** o))
        g = (rng.random((n // c + 2, n // c + 2)) * 255).astype(np.uint8)
        out += np.asarray(Image.fromarray(g).resize((n, n), Image.BICUBIC), np.float32) / 255 / 2 ** o
    return out / (2 - 2 ** (1 - octs))


def runs(shape, count, seed, top=.45, longest=.45, thick=.012):
    """Zacieki krwi: wysokość kropli nad literą i maska."""
    h, w = shape.shape
    rng, wet = np.random.default_rng(seed), np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    for _ in range(count * 6):
        x, y0 = rng.uniform(0, w), rng.uniform(h * top, h * .74)
        if count == 0 or shape[int(y0), int(x)] < .5:
            continue
        count -= 1
        ln, r = min(h * rng.uniform(.12, longest), h * rng.uniform(.86, .95) - y0), h * thick * rng.uniform(.55, 1.25)
        t = np.clip((yy - y0) / ln, 0, 1)
        x1 = x + np.sin(yy / h * 9 + x) * h * .006
        rr = r * (1 - .45 * t) + r * .9 * np.exp(-((yy - y0 - ln) / (r * 1.6)) ** 2)
        k = np.sqrt(np.clip(1 - ((xx - x1) / rr) ** 2, 0, 1)) * step(yy, y0 - r * 5, y0) * (yy < y0 + ln + r)
        wet = np.maximum(wet, k * rr)
    return wet


def carve(text, w, h, size, seed, spacing=0.0, blood=.5, drips=16, salt=1.0, scale=2, middle=.47):
    """Napis w podwójnej rozdzielczości, zmniejszony na końcu."""
    W, H, size = w * scale, h * scale, size * scale
    m = Image.new("L", (W, H))
    d, f = ImageDraw.Draw(m), ImageFont.truetype(FONT, size)
    ws = [d.textlength(c, font=f) + spacing * scale for c in text]
    x = (W - sum(ws) + spacing * scale) / 2
    for c, k in zip(text, ws):
        d.text((x, H * middle), c, font=f, fill=255, anchor="lm")
        x += k
    n = lambda c, i, o=5, s=1.0: noise(H, W, c * scale, seed * 40 + i, o, s)
    raw = np.asarray(m.filter(ImageFilter.GaussianBlur(1.2 * scale)), np.float32) / 255
    a = raw - .42 * np.clip(n(20, 1) - .60, 0, 1) * 2.2 - .16 * (n(4, 2, 3) - .5)  # wyszczerbione brzegi
    a = np.minimum(a, 1 - step(.022 - np.abs(n(60, 3, 5) - .5), 0, .012) * step(n(46, 4), .52, .70))  # pęknięcia
    solid = a > .5
    inner = distance_transform_edt(solid).astype(np.float32)
    bevel = size * .062
    height = np.minimum(inner, bevel) * .95 + (n(14, 5) - .5) * 3.0 * scale + (n(3, 6, 3) - .5) * 1.1 * scale
    wet = runs(solid.astype(np.float32), drips, seed + 3, thick=.011 * size / H * 1.6)
    flow = step(n(34, 7) + .55 * (np.linspace(1, 0, H)[:, None] - .5) + blood - .5, .52, .62)
    flow = flow * solid
    iron = np.array([.075, .070, .070]) * (.6 + .8 * n(24, 8))[..., None]
    rust = step(n(18, 9), .42, .68)[..., None]
    color = iron * (1 - rust) + np.array([.115, .042, .018]) * (.6 + .8 * n(5, 10, 3))[..., None] * rust
    rim = np.clip((height - gaussian_filter(height, 3 * scale)) * .10, 0, 1)
    color = color + rim[..., None] * .16
    crust = step(n(26, 11) * .8 + n(3, 12, 2) * .25, .70, .80) * salt * (1 - flow)
    color = color * (1 - .8 * crust[..., None]) + np.array([.34, .34, .32]) * .8 * crust[..., None]
    height = height + crust * n(2.2, 13, 2) * 2.4 * scale
    red = np.maximum(flow, step(wet, .3, 1.2))
    height = height * (1 - .55 * flow) + gaussian_filter(height, 2 * scale) * .55 * flow + flow * 1.2 * scale + wet * 1.1
    color = color * (1 - .95 * red[..., None]) + np.array([.115, .003, .003]) * (.7 + .5 * n(20, 14))[..., None] * .95 * red[..., None]
    gloss = .10 + .25 * rim + .62 * red
    rgb = light(height, color, gloss, power=26, spec=.75, ambient=.40)
    alpha = np.maximum(step(a, .46, .54), step(wet, .2, .9))
    shade = gaussian_filter(np.roll(alpha, (5 * scale, 4 * scale), (0, 1)), 5 * scale) * .85
    im = to_image(rgb * alpha[..., None], np.maximum(alpha, shade))
    # kolor cienia jest czarny, więc zmniejszanie nie rozjaśnia brzegów
    return im.resize((w, h), Image.BOX)


def main():
    save = lambda im, name: im.save(os.path.join(OUT, name + ".png"))
    os.makedirs(OUT, exist_ok=True)
    save(carve("REKT", 480, 216, 172, 5, 2, .42, 15, middle=.42), "logo")
    save(carve("NIE ŻYJESZ", 580, 190, 92, 8, 3, .78, 22, .25, middle=.38), "smierc")
    ic = Image.new("RGBA", (256, 256), (9, 11, 14, 255))
    ic.alpha_composite(carve("R", 256, 256, 268, 4, 0, .42, 5))
    save(ic, "icon")
    ic.save(os.path.join(OUT, "icon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

    # plama krwi i błysk wystrzału
    rng = np.random.default_rng(4)
    yy, xx = np.mgrid[-1:1:64j, -1:1:64j]
    k = np.clip((.72 - np.hypot(xx, yy) - (grain(rng, 64, 22, 3) - .5) * .9) * 6, 0, 1)
    v = .75 + .5 * grain(rng, 64, 9, 2)
    for name, tint, solid in (("blood", (62, 5, 5), 215), ("ichor", (44, 78, 8), 220), ("acid", (112, 190, 34), 205)):  # krew ludzi, krew pająka i jego kwas
        Image.fromarray(np.dstack([*(c * v for c in tint), k * solid]).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
    yy, xx = np.mgrid[-1:1:32j, -1:1:32j]
    a, r = np.arctan2(yy, xx), np.hypot(xx, yy)
    k = np.clip(1.5 - r / (.35 + .42 * np.abs(np.cos(a * 2.5 + .4)) ** 3), 0, 1)
    Image.fromarray(np.dstack([255 * np.ones_like(k), 190 + 65 * np.clip(1 - r * 2, 0, 1), 90 + 150 * np.clip(1 - r * 2.4, 0, 1), k * 255]).astype(np.uint8)).save(os.path.join(OUT, "flash.png"))

    # odcisk podeszwy, czubkiem do góry; kolor krwi dokłada scripts/footprints.gd
    y, x = np.mgrid[0:1:40j, -1:1:18j]
    wide = np.interp(y, [0, .06, .22, .42, .58, .70, .92, 1], [.30, .66, .86, .74, .50, .60, .62, .25])  # nos, przodostopie, talia, obcas
    k = np.clip((wide - np.abs(x + .10 * np.sin(y * 3.1) - .05)) * 7, 0, 1)
    k *= np.where((y > .57) & (y < .64), .0, 1) * np.where((np.floor(y * 40) % 4 == 3) & (np.abs(x) < wide - .16) & (y < .55), .5, 1)  # szpara przed obcasem i bieżnik
    k *= np.clip(1.75 - 1.5 * grain(rng, 40, 9, 2)[:, :18], .25, 1)
    v = 200 + 55 * grain(rng, 40, 9, 2)[:, :18]
    Image.fromarray(np.dstack([v, v, v, k * 235]).astype(np.uint8)).save(os.path.join(OUT, "slad.png"))


main()
