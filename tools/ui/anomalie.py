"""Obrazki do anomalii w willi: długi cień człowieka, blada twarz za szybą i ślad oddechu.

  python anomalie.py            zapisuje assets/ui/cien.png, cien_maly.png, twarz.png i oddech.png (wymaga Pillow)
"""
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "ui"))


def shadow():
    """Wysoki, chudy mężczyzna z pasem w opuszczonej ręce. Ręce są trochę za długie."""
    k, w, h = 4, 72, 224
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    p = lambda *q: [(x * k, y * k) for x, y in q]
    d.ellipse([27 * k, 6 * k, 45 * k, 31 * k], fill=255)
    d.polygon(p((33, 26), (40, 26), (41, 38), (54, 44), (55, 58), (49, 112), (47, 120), (26, 120), (24, 112), (17, 58), (19, 44), (32, 38)), fill=255)
    d.polygon(p((26, 116), (37, 116), (36, 168), (34, 214), (25, 214), (27, 166)), fill=255)
    d.polygon(p((36, 116), (48, 116), (47, 166), (50, 214), (41, 214), (38, 168)), fill=255)
    d.polygon(p((20, 212), (34, 210), (34, 217), (20, 218)), fill=255)
    d.polygon(p((41, 210), (56, 212), (56, 218), (41, 217)), fill=255)
    d.line(p((20, 48), (13, 88), (12, 132)), fill=255, width=7 * k, joint="curve")
    d.line(p((53, 48), (60, 88), (62, 130)), fill=255, width=7 * k, joint="curve")
    for a, b in (((12, 130), (8, 146)), ((12, 130), (12, 149)), ((12, 130), (16, 145)), ((62, 128), (59, 143)), ((62, 128), (65, 142))):
        d.line(p(a, b), fill=255, width=2 * k)
    d.line(p((62, 134), (66, 158), (61, 182), (64, 204)), fill=255, width=2 * k, joint="curve")
    im = im.filter(ImageFilter.GaussianBlur(1.3 * k)).resize((w, h), Image.LANCZOS)
    fade = Image.linear_gradient("L").resize((w, h)).point(lambda v: 200 + v * 55 // 255)      # u góry cień jest rzadszy
    Image.merge("LA", (Image.new("L", (w, h), 0), ImageChops.multiply(im, fade))).convert("RGBA").save(os.path.join(OUT, "cien.png"))


def face():
    k, w, h = 6, 40, 52
    a = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(a)
    d.ellipse([6 * k, 4 * k, 34 * k, 48 * k], fill=255)
    hair = Image.new("L", a.size, 0)
    e = ImageDraw.Draw(hair)
    e.polygon([(x * k, y * k) for x, y in ((6, 50), (4, 22), (9, 6), (20, 1), (31, 6), (36, 22), (34, 50), (30, 50), (31, 24), (27, 14), (20, 11), (13, 14), (9, 24), (10, 50))], fill=255)
    a = ImageChops.lighter(a, hair).filter(ImageFilter.GaussianBlur(1.6 * k))
    c = Image.new("RGB", a.size, (118, 124, 128))
    d = ImageDraw.Draw(c)
    for x in (14, 26):
        d.ellipse([(x - 4) * k, 21 * k, (x + 4) * k, 29 * k], fill=(18, 19, 22))
    d.ellipse([17 * k, 36 * k, 23 * k, 41 * k], fill=(26, 22, 24)); d.line([(20 * k, 27 * k), (19 * k, 33 * k)], fill=(86, 90, 94), width=2 * k)
    c = c.filter(ImageFilter.GaussianBlur(1.1 * k))
    c.paste((12, 12, 14), mask=hair.filter(ImageFilter.GaussianBlur(1.0 * k)))
    c, a = c.resize((w, h), Image.LANCZOS), a.resize((w, h), Image.LANCZOS)
    c.putalpha(a); c.save(os.path.join(OUT, "twarz.png"))


def small():
    """Cień dziewczynki na prześcieradle: długie włosy i koszula nocna, jedna ręka trochę odsunięta."""
    k, w, h = 6, 56, 124
    im = Image.new("L", (w * k, h * k), 0)
    d = ImageDraw.Draw(im)
    p = lambda *q: [(x * k, y * k) for x, y in q]
    d.ellipse([19 * k, 3 * k, 37 * k, 25 * k], fill=255)
    d.polygon(p((19, 12), (37, 12), (41, 46), (34, 50), (22, 50), (15, 46)), fill=255)
    d.polygon(p((20, 27), (36, 27), (40, 60), (46, 100), (10, 100), (16, 60)), fill=255)
    d.line(p((19, 30), (11, 52), (9, 72)), fill=255, width=5 * k, joint="curve"); d.line(p((37, 30), (45, 50), (49, 66)), fill=255, width=5 * k, joint="curve")
    d.polygon(p((20, 98), (27, 98), (26, 122), (20, 122)), fill=255); d.polygon(p((30, 98), (37, 98), (37, 122), (31, 122)), fill=255)
    im = im.filter(ImageFilter.GaussianBlur(1.5 * k)).resize((w, h), Image.LANCZOS)
    Image.merge("LA", (Image.new("L", (w, h), 0), im)).convert("RGBA").save(os.path.join(OUT, "cien_maly.png"))


def breath():
    a = Image.new("L", (192, 160), 0)
    ImageDraw.Draw(a).ellipse([40, 36, 152, 124], fill=230)
    a = a.filter(ImageFilter.GaussianBlur(16)).resize((48, 40), Image.LANCZOS)
    im = Image.new("RGB", a.size, (150, 158, 164)); im.putalpha(a); im.save(os.path.join(OUT, "oddech.png"))


if __name__ == "__main__":
    shadow(); small(); face(); breath()
