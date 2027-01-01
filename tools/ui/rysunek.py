"""Rysunek córki z progu gabinetu w willi i mały mokry ślad bosej stopy.

  python rysunek.py            zapisuje assets/ui/rysunek.png i assets/ui/stopka.png (wymaga Pillow)

Dom jest narysowany od strony ogrodu, więc wschód jest po lewej. W oknach stoją domownicy bez twarzy, każdy ze swoim znakiem:
ojciec z pasem, matka z nożyczkami, córka z misiem, dziadek z laską, babcia w chuście, gospodyni z pękiem kluczy.
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
OUT = os.path.join(ROOT, "assets", "ui")
K, W, H = 4, 214, 150
BLACK, RED, BLUE, GREEN, BROWN, YELLOW, GREY = (38, 34, 40), (170, 34, 30), (48, 70, 130), (54, 104, 52), (112, 70, 38), (196, 150, 40), (110, 106, 104)


class Crayon:
    def __init__(self):
        self.im = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
        self.r = random.Random(4)

    def line(self, pts, c, w=1.5):
        """Kreska świecówką: drży i przerywa się na fakturze papieru."""
        layer = Image.new("L", self.im.size, 0)
        d = ImageDraw.Draw(layer)
        out = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2.5))
            out += [((x0 + (x1 - x0) * i / n + self.r.gauss(0, .22)) * K, (y0 + (y1 - y0) * i / n + self.r.gauss(0, .22)) * K) for i in range(n + 1)]
        d.line(out, fill=235, width=round(w * K), joint="curve")
        layer = Image.composite(layer, Image.new("L", layer.size, 0), GRAIN)
        self.im.paste(Image.new("RGBA", self.im.size, (*c, 255)), mask=layer)

    def ring(self, x, y, rx, ry, c, w=1.5):
        self.line([(x + rx * math.cos(a), y + ry * math.sin(a)) for a in (2 * math.pi * i / 18 for i in range(20))], c, w)

    def fill(self, x0, y0, x1, y1, c, gap=2.2, w=1.3):
        y = y0
        k = 0
        while y < y1:
            self.line([(x0, y), (x1, y + gap * .6)] if k % 2 else [(x1, y), (x0, y + gap * .6)], c, w)
            y += gap
            k += 1

    def person(self, x, y, h, c, dress=False, hair=None):
        """Patyczak bez twarzy. y to podłoga."""
        r = h * .15
        self.ring(x, y - h + r, r, r, BLACK, 1.3)
        top, hip = y - h + 2 * r, y - h * .36
        if dress:
            self.line([(x, top), (x - h * .20, y - h * .16), (x + h * .20, y - h * .16), (x, top)], c, 1.6)
            self.fill(x - h * .12, top + h * .22, x + h * .12, y - h * .18, c, 2.0, 1.2)
        else:
            self.line([(x, top), (x, hip)], c, 2.6)
        for s in (-1, 1):
            self.line([(x + s * h * .06, hip if not dress else y - h * .16), (x + s * h * .10, y)], BLACK, 1.3)
            self.line([(x, top + h * .06), (x + s * h * .22, top + h * .20)], BLACK, 1.2)
        if hair:
            self.line([(x - r, y - h + r * 1.6), (x - r * .8, y - h + r * .2), (x, y - h - r * .1), (x + r * .8, y - h + r * .2), (x + r, y - h + r * 1.6)], hair, 1.8)
        return x + h * .22, top + h * .20


def drawing():
    c = Crayon()
    x0, x1, y0, ym, y1 = 24, 190, 42, 82, 122
    c.line([(x0 - 6, y0), (W / 2 - 4, 12), (x1 + 6, y0 + 1), (x0 - 6, y0)], RED, 2.0)
    for i in range(9):
        t = .1 + i * .1
        c.line([(x0 + (x1 - x0) * t, y0 - 2), (x0 + (x1 - x0) * (t * .7 + .15), y0 - 24 * (1 - abs(2 * t - 1)))], RED, 1.2)
    c.line([(x0, y0), (x0 + 1, y1), (x1, y1), (x1 - 1, y0)], BROWN, 2.0); c.line([(x0, ym), (x1, ym + .5)], BROWN, 1.7)
    for k in range(1, 5):
        x = x0 + (x1 - x0) * k / 5
        c.line([(x, y0), (x + .5, ym)], BROWN, 1.3)
    for t in (.24, .76):
        x = x0 + (x1 - x0) * t
        c.line([(x, ym), (x, y1)], BROWN, 1.3)
    cell = (x1 - x0) / 5
    mid = lambda k: x0 + cell * (k + .5)
    # góra, od lewej: sypialnia, pokój córki (pusty), łazienka, szwalnia, pokój dziadków
    hx, hy = c.person(mid(0) - 2, ym - 2, 33, BLACK)
    c.line([(hx, hy), (hx + 3, hy + 5), (hx, hy + 10), (hx + 4, hy + 15)], BROWN, 1.9); c.line([(hx + 2, hy + 14), (hx + 6, hy + 14), (hx + 6, hy + 18), (hx + 2, hy + 18), (hx + 2, hy + 14)], YELLOW, 1.2)
    c.line([(mid(1) - 9, ym - 3), (mid(1) - 9, ym - 10), (mid(1) + 9, ym - 10), (mid(1) + 9, ym - 3)], GREY, 1.4); c.line([(mid(1) - 9, ym - 7), (mid(1) + 9, ym - 7)], GREY, 1.2)      # samo łóżko
    hx, hy = c.person(mid(2) - 2, ym - 2, 20, BLUE, True, BLACK)
    c.ring(hx + 4, hy + 4, 3, 3.6, BROWN, 1.6); c.ring(hx + 4, hy - 1.5, 2.2, 2.2, BROWN, 1.6)
    hx, hy = c.person(mid(3) - 2, ym - 2, 30, GREEN, True, BROWN)
    c.line([(hx, hy - 6), (hx + 6, hy + 5)], GREY, 1.4); c.line([(hx + 6, hy - 6), (hx, hy + 5)], GREY, 1.4); c.ring(hx - .5, hy + 7, 1.8, 1.8, GREY, 1.2); c.ring(hx + 6.5, hy + 7, 1.8, 1.8, GREY, 1.2)
    hx, hy = c.person(mid(4) - 7, ym - 2, 28, GREY)
    c.line([(hx - .5, ym - 2), (hx - .5, hy - 1), (hx + 2, hy - 4), (hx + 4, hy - 2)], BROWN, 1.6)
    c.person(mid(4) + 8, ym - 2, 26, BLUE, True); c.line([(mid(4) + 3, ym - 18), (mid(4) + 4, ym - 28), (mid(4) + 8, ym - 30), (mid(4) + 12, ym - 28), (mid(4) + 13, ym - 18), (mid(4) + 8, ym - 15), (mid(4) + 3, ym - 18)], RED, 1.6)
    # dół: kuchnia, jadalnia, pokój służby
    hx, hy = c.person(x0 + 14, y1 - 2, 31, GREY, True, GREY)
    c.ring(hx + 3, hy + 2, 2.6, 2.6, YELLOW, 1.2)
    for dx in (0, 3, 6):
        c.line([(hx + dx, hy + 4), (hx + dx, hy + 10), (hx + dx + 2, hy + 10)], YELLOW, 1.2)
    c.line([(mid(2) - 26, y1 - 14), (mid(2) + 26, y1 - 14)], BROWN, 1.8)
    for dx in (-22, 22):
        c.line([(mid(2) + dx, y1 - 14), (mid(2) + dx, y1 - 2)], BROWN, 1.4)
    c.line([(x1 - 32, y1 - 3), (x1 - 32, y1 - 10), (x1 - 10, y1 - 10), (x1 - 10, y1 - 3)], GREY, 1.3)
    # ogród: trawa i huśtawka przed domem
    for i in range(34):
        x = 6 + i * 6.1
        c.line([(x, 130), (x + 1.5, 124 + (i * 7) % 4)], GREEN, 1.3)
    c.line([(84, 128), (92, 102), (122, 102), (130, 128)], BLACK, 1.7); c.line([(101, 102), (101, 121)], BROWN, 1.1); c.line([(113, 102), (113, 121)], BROWN, 1.1); c.line([(99, 121), (115, 121)], RED, 2.0)
    c.ring(18, 18, 7, 7, YELLOW, 1.8)
    for a in range(0, 360, 45):
        c.line([(18 + 9 * math.cos(math.radians(a)), 18 + 9 * math.sin(math.radians(a))), (18 + 13 * math.cos(math.radians(a)), 18 + 13 * math.sin(math.radians(a)))], YELLOW, 1.2)
    layer = Image.new("RGBA", (W * K, H * K), (0, 0, 0, 0))
    f = ImageFont.truetype(os.path.join(ROOT, "assets", "fonts", FONT), 16 * K)
    ImageDraw.Draw(layer).text((W * K / 2, 141 * K), "Nasz dom z huśtawką", font=f, fill=(*BLUE, 235), anchor="mm")
    Image.alpha_composite(c.im, layer).resize((W, H), Image.LANCZOS).save(os.path.join(OUT, "rysunek.png"))


def foot():
    """Lewa stopa dziecka, palcami do góry. Na ciemnej podłodze mokry ślad widać po tym, że odbija światło świec."""
    k = 8
    a = Image.new("L", (16 * k, 32 * k), 0)
    d = ImageDraw.Draw(a)
    e = lambda x, y, rx, ry, v=255: d.ellipse([(x - rx) * k, (y - ry) * k, (x + rx) * k, (y + ry) * k], fill=v)
    e(7.4, 25, 3.5, 4.4); e(7.8, 13, 4.6, 4.2); d.polygon([(x * k, y * k) for x, y in ((9.0, 25), (11.2, 14), (8.0, 14), (7.0, 20), (6.6, 25))], fill=255)
    for x, y, r in ((4.2, 6.2, 1.9), (7.1, 5.2, 1.35), (9.3, 5.8, 1.2), (11.1, 7.1, 1.1), (12.4, 8.9, 1.0)):
        e(x, y, r, r * 1.15)
    a = a.filter(ImageFilter.GaussianBlur(.45 * k)).resize((16, 32), Image.LANCZOS)
    im = Image.new("RGB", a.size, (148, 116, 92))
    im.putalpha(a.point(lambda v: v * 190 // 255))
    im.save(os.path.join(OUT, "stopka.png"))


FONT = "rekt_odreczne.ttf"
rng = random.Random(9)
small = Image.new("L", (W * 2, H * 2))
small.putdata([255 if rng.random() > .16 else 70 for _ in range(W * H * 4)])
GRAIN = small.resize((W * K, H * K), Image.BILINEAR)
if __name__ == "__main__":
    drawing(); foot()
