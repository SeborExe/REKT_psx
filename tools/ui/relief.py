"""Płaskorzeźba z mapy wysokości: szum, wgłębienia, światło, rdza i sól. Wymaga numpy, scipy i Pillow."""
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates


def noise(h, w, cell, seed, octs=5, stretch=1.0):
    """Szum fraktalny od 0 do 1. stretch > 1 rozciąga go w poziomie."""
    rng, out, amp = np.random.default_rng(seed), np.zeros((h, w), np.float32), 0.0
    for o in range(octs):
        c = max(1.0, cell / 2 ** o)
        g = (rng.random((int(h / c) + 3, int(w / c / stretch) + 3)) * 255).astype(np.uint8)
        out += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32) / 255 / 2 ** o
        amp += 1 / 2 ** o
    out /= amp
    return np.clip((out - .5) * 1.7 + .5, 0, 1)


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def box(h, w, rect, r):
    """Odległość ze znakiem od zaokrąglonego prostokąta (x, y, szerokość, wysokość), w środku ujemna."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y, rw, rh = rect
    qx = np.abs(xx + .5 - x - rw / 2) - rw / 2 + r
    qy = np.abs(yy + .5 - y - rh / 2) - rh / 2 + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r


def light(height, color, gloss, sun=(-.45, -.70, .55), ambient=.34, spec=.9, power=22, warm=(1.0, .93, .82), tilt=1.0):
    """Oświetla mapę wysokości z lewej góry, z zacienieniem zagłębień i połyskiem."""
    gy, gx = np.gradient(height * tilt)
    n = np.dstack([-gx, -gy, np.ones_like(gx)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    s = np.array(sun) / np.linalg.norm(sun)
    half = s + np.array([0, 0, 1])
    half /= np.linalg.norm(half)
    dif = np.clip(n @ s, 0, 1)
    hi = np.clip(n @ half, 0, 1) ** power
    ao = np.clip(1 + sum((height - gaussian_filter(height, k)) * q for k, q in ((3, .10), (9, .07), (22, .04))), .25, 1.25)
    sky = .5 - .5 * n[..., 1]  # chłodne odbicie z góry
    lit = (ambient * (.5 + sky))[..., None] * np.array([.80, .95, 1.12]) + (dif * 1.15)[..., None] * np.array(warm)
    return color * lit * ao[..., None] + (hi * gloss * spec * ao)[..., None] * np.array(warm)


class Plate:
    """Stara stalowa płyta, w której można wyciskać przegródki i nitować."""

    def __init__(self, h, w, seed=1):
        self.h, self.w, self.seed = h, w, seed
        n = lambda c, i, o=5, s=1.0: noise(h, w, c, seed * 31 + i, o, s)
        self.n = n
        self.height = (n(120, 1) - .5) * 5 + (n(26, 2, 3) - .5) * 1.1 + (n(3, 3, 2) - .5) * .35 + (n(3, 4, 2, 14) - .5) * .5
        self.edge = np.full((h, w), 99.0, np.float32)   # odległość od najbliższej krawędzi
        self.floor = np.zeros((h, w), np.float32)       # 1 na dnie przegródki
        self.color = np.array([.066, .069, .073]) * (.75 + .5 * n(60, 5))[..., None]
        self.gloss = .035 + .055 * n(14, 6)
        self.inside = np.array([.022, .021, .022])

    def recess(self, rect, depth=6.0, r=5, soft=3.0, lip=1.5, tint=None):
        d = box(self.h, self.w, rect, r)
        k = step(-d, -.5, soft)
        self.height = self.height * (1 - k) + k * (-depth + (self.n(4, 7, 3) - .5) * .45 + (self.n(40, 8) - .5) * .5)
        self.height += lip * np.exp(-((d - 2.6) / 1.5) ** 2)
        self.edge = np.minimum(self.edge, np.abs(d - 1))
        c = np.array(tint if tint is not None else self.inside) * (.65 + .7 * self.n(18, 9))[..., None]
        self.color = self.color * (1 - k[..., None]) + c * k[..., None]
        self.gloss = self.gloss * (1 - k) + .015 * k
        self.floor = np.maximum(self.floor, k)

    def groove(self, rect, r=6, depth=1.6, width=1.4):
        d = box(self.h, self.w, rect, r)
        self.height -= depth * np.exp(-(d / width) ** 2)
        self.edge = np.minimum(self.edge, np.abs(d))

    def rivet(self, x, y, r=5.0):
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        d = np.hypot(xx + .5 - x, yy + .5 - y)
        self.height += np.where(d < r, np.sqrt(np.maximum(r * r - d * d, 0)) * .62, 0) - 1.2 * np.exp(-((d - r - 1) / 1.1) ** 2)
        self.edge = np.minimum(self.edge, np.abs(d - r) + 1)

    def scratch(self, count):
        rng = np.random.default_rng(self.seed + 5)
        from PIL import ImageDraw
        im = Image.new("L", (self.w * 2, self.h * 2))
        d = ImageDraw.Draw(im)
        for _ in range(count):
            x, y, a, ln = rng.uniform(0, self.w * 2), rng.uniform(0, self.h * 2), rng.normal(-.5, .5), rng.uniform(14, 120)
            d.line([(x, y), (x + np.cos(a) * ln, y + np.sin(a) * ln)], fill=int(rng.uniform(70, 230)), width=1)
        k = np.asarray(im.resize((self.w, self.h), Image.BOX), np.float32) / 255 * (1 - self.floor)
        self.height -= k * 1.2
        self.color += k[..., None] * .05
        self.gloss += k * .12

    def wear(self, rust=1.0, salt=1.0):
        """Wytarte krawędzie, rdza przy nitach i zagłębieniach, sól w kątach."""
        near = np.exp(-self.edge / 7)
        bump = np.clip((self.height - gaussian_filter(self.height, 2.2)) * .55, 0, 1) * (1 - self.floor)
        self.color += (bump * .13)[..., None] * np.array([1.0, .97, .92])
        self.gloss += bump * .28
        k = step(self.n(34, 11) * .62 + near * .30 + self.n(5, 12, 3) * .22, .60, .80) * (1 - self.floor) * rust
        c = np.stack([.095 + .085 * self.n(6, 13, 3), .036 + .034 * self.n(6, 13, 3), .014 + .012 * self.n(9, 14, 3)], -1)
        self.color = self.color * (1 - .82 * k[..., None]) + c * .82 * k[..., None]
        self.gloss *= 1 - .9 * k
        self.height += k * (self.n(2.5, 15, 2) - .3) * .9
        low = np.clip((gaussian_filter(self.height, 5) - self.height) * .28, 0, 1)
        k = step(self.n(46, 16) * .75 + low * .33 + self.n(3, 17, 2) * .16, .74, .90) * salt * (1 - self.floor * (1 - np.exp(-(self.edge / 9) ** 2)))
        self.color = self.color * (1 - .75 * k[..., None]) + (np.array([.30, .30, .28]) * (.6 + .5 * self.n(3, 18, 2))[..., None]) * .75 * k[..., None]
        self.height += k * (.5 + self.n(2, 19, 2)) * .9

    def blood(self, x, y, size, seed, amount=1.0):
        """Rozmazana plama zaschniętej krwi."""
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        r = np.hypot((xx - x) / size, (yy - y) / size / .75) + (noise(self.h, self.w, size * .8, seed, 5) - .5) * 1.5
        k = step(-r, -.75, -.52) * amount * (.65 + .35 * noise(self.h, self.w, 5, seed + 1, 3))
        self.color = self.color * (1 - .86 * k[..., None]) + np.array([.070, .004, .004]) * .86 * k[..., None]
        self.gloss = self.gloss * (1 - k) + .06 * k

    def picture(self, **kw):
        out = light(self.height, self.color, self.gloss, **kw)
        yy, xx = np.mgrid[-1:1:self.h * 1j, -1:1:self.w * 1j]
        return out * (1.08 - .38 * np.clip(xx ** 2 * .6 + yy ** 2 * .6, 0, 1))[..., None]


def to_image(rgb, alpha=None):
    x = np.clip(rgb, 0, None)
    x = np.clip(1 - np.exp(-x * 1.55), 0, 1) ** (1 / 1.75)
    x = (x * 255 + .5).astype(np.uint8)
    return Image.fromarray(x if alpha is None else np.dstack([x, (np.clip(alpha, 0, 1) * 255 + .5).astype(np.uint8)]))


__all__ = ["noise", "step", "box", "light", "Plate", "to_image", "distance_transform_edt", "gaussian_filter", "map_coordinates"]
