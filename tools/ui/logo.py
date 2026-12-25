"""Rysuje logo tytułowe REKT i ikonę gry: zniszczony szeryf, krew i sól."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui"))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
S = 8


def noise(rng, w, h, cell, octs=4):
    out = np.zeros((h, w), np.float32)
    for o in range(octs):
        c = max(2, int(cell / 2 ** o))
        g = (rng.random((h // c + 2, w // c + 2)) * 255).astype(np.uint8)
        out += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32) / 255 / 2 ** o
    return out / (2 - 2 ** (1 - octs))


def render(text, w, h, size, seed, spacing=0.0):
    rng = np.random.default_rng(seed)
    W, H = w * S, h * S
    m = Image.new("L", (W, H))
    d, f = ImageDraw.Draw(m), ImageFont.truetype(FONT, size * S)
    ws = [d.textlength(c, font=f) + spacing * S for c in text]
    x = (W - sum(ws) + spacing * S) / 2
    for c, k in zip(text, ws):
        d.text((x, H * .46), c, font=f, fill=255, anchor="lm")
        x += k
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(S * .5)), np.float32) / 255
    n, fine = noise(rng, W, H, 90), noise(rng, W, H, 16, 3)
    for i in range(int(w / 9)):  # zacieki
        x, y0 = rng.integers(0, W), rng.integers(int(H * .45), int(H * .72))
        if a[y0, x] > .5:
            ln, r = int(H * rng.uniform(.10, .42)), rng.uniform(.35, .9) * S
            yy, xx = np.mgrid[y0:min(H, y0 + ln), max(0, x - 2 * S):min(W, x + 2 * S)]
            t = (yy - y0) / ln
            a[yy, xx] = np.maximum(a[yy, xx], (np.abs(xx - x) < r * (1 - .55 * t)).astype(np.float32))
    alpha = np.clip((a - .32 - .55 * np.clip(n - .56, 0, 1) * 2 - .20 * (fine - .5)) * 9, 0, 1)
    v = np.linspace(1.15, .55, H)[:, None] * (.62 + .7 * n)
    rgb = np.stack([138 * v, 10 * v, 9 * v], -1)
    crust = np.clip((noise(rng, W, H, 60) - .64) * 12, 0, 1)[..., None] * (np.linspace(1, .1, H)[:, None, None])
    rgb = rgb * (1 - crust) + 205 * (.75 + .4 * fine[..., None]) * crust
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8))


os.makedirs(OUT, exist_ok=True)
render("REKT", 256, 84, 64, 5, 5).resize((256, 84), Image.BOX).save(os.path.join(OUT, "logo.png"))
ic = Image.new("RGBA", (256, 256), (9, 11, 14, 255))
ic.alpha_composite(render("R", 256, 256, 215, 3).resize((256, 256), Image.BOX))
ic.save(os.path.join(OUT, "icon.png"))
ic.save(os.path.join(OUT, "icon.ico"), sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])

# plama krwi i błysk wystrzału
rng = np.random.default_rng(4)
yy, xx = np.mgrid[-1:1:64j, -1:1:64j]
r = np.hypot(xx, yy) + (noise(rng, 64, 64, 22, 3) - .5) * .9
k = np.clip((.72 - r) * 6, 0, 1)
v = .75 + .5 * noise(rng, 64, 64, 9, 2)
for name, tint, solid in (("blood", (62, 5, 5), 215), ("ichor", (44, 78, 8), 220), ("acid", (112, 190, 34), 205)):  # krew ludzi, krew pająka i jego kwas
    Image.fromarray(np.dstack([*(c * v for c in tint), k * solid]).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))
yy, xx = np.mgrid[-1:1:32j, -1:1:32j]
a, r = np.arctan2(yy, xx), np.hypot(xx, yy)
k = np.clip(1.5 - r / (.35 + .42 * np.abs(np.cos(a * 2.5 + .4)) ** 3), 0, 1)
Image.fromarray(np.dstack([255 * np.ones_like(k), 190 + 65 * np.clip(1 - r * 2, 0, 1), 90 + 150 * np.clip(1 - r * 2.4, 0, 1), k * 255]).astype(np.uint8)).save(os.path.join(OUT, "flash.png"))
