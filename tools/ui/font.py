"""Buduje czcionki interfejsu z krojów na licencji SIL OFL: łączy pliki latin i latin-ext.

  nagłówki i menu   Alegreya SC 700     -> rekt_naglowek.ttf
  zwykły tekst      Crimson Text 600    -> rekt_tekst.ttf
  dokumenty         Courier Prime 400   -> rekt_maszyna.ttf
  podpisy na mapie  Caveat 700          -> rekt_odreczne.ttf

  npm pack @fontsource/alegreya-sc @fontsource/crimson-text @fontsource/courier-prime @fontsource/caveat
  (każdą paczkę rozpakować do osobnego katalogu o nazwie kroju)
  python font.py KATALOG [nazwa...]  (wymaga fonttools i brotli)
  python font.py --znaki             (tylko dorysowuje znaki przycisków pada do gotowych czcionek)
"""
import math
import os
import sys
import tempfile

from fontTools.merge import Merger
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts"))


def buttons(f):
    """Dorysowuje krzyżyk, kółko, kwadrat i trójkąt z pada PlayStation, wysokie jak wielkie litery."""
    em = f["head"].unitsPerEm
    h = f["OS/2"].sCapHeight * 1.06
    r, w, side = h / 2, em * .085, em * .06  # promień, grubość kreski i odstęp po bokach
    cx, cy = side + r, h * .47

    def polygon(n, start, radius, drop=0):
        return [(cx + radius * math.cos(start + math.tau * i / n), cy - drop + radius * math.sin(start + math.tau * i / n)) for i in range(n)]

    def ring(n, start, radius, drop=0):
        """Obrys i otwór, który biegnie w przeciwną stronę. Kreska ma tę samą grubość przy każdej liczbie boków."""
        return [polygon(n, start, radius, drop)[::-1], polygon(n, start, radius - w / math.cos(math.pi / n), drop)]
    a, b = r * .88, w * .72
    cross = [(-a, a - b), (-a + b, a), (0, b), (a - b, a), (a, a - b), (b, 0), (a, -a + b), (a - b, -a), (0, -b), (-a + b, -a), (-a, -a + b), (-b, 0)]
    shapes = {0x2715: ("pad_cross", [[(cx + x, cy + y) for x, y in cross]]), 0x25CB: ("pad_circle", ring(28, 0, r)),
              0x25A1: ("pad_square", ring(4, math.pi / 4, r * 1.22)), 0x25B3: ("pad_triangle", ring(3, math.pi / 2, r * 1.15, r * .16))}
    f.setGlyphOrder(f.getGlyphOrder() + [n for n, _ in shapes.values() if n not in f.getGlyphOrder()])
    for code, (name, contours) in shapes.items():
        pen = TTGlyphPen(None)
        for contour in contours:
            pen.moveTo(contour[0])
            for point in contour[1:]:
                pen.lineTo(point)
            pen.closePath()
        f["glyf"][name] = pen.glyph()
        f["glyf"][name].recalcBounds(f["glyf"])
        f["hmtx"][name] = (round(h + 2 * side), f["glyf"][name].xMin)
        for table in f["cmap"].tables:
            table.cmap[code] = name


if sys.argv[1] == "--znaki":
    for name in ("naglowek", "tekst"):
        font = TTFont(os.path.join(OUT, "rekt_%s.ttf" % name))
        buttons(font)
        font.save(os.path.join(OUT, "rekt_%s.ttf" % name))
    sys.exit()

for name, face, weight, title in (("naglowek", "alegreya-sc", 700, "Naglowek"), ("tekst", "crimson-text", 600, "Tekst"), ("maszyna", "courier-prime", 400, "Maszyna"), ("odreczne", "caveat", 700, "Odreczne")):
    if sys.argv[2:] and name not in sys.argv[2:]:
        continue
    parts = []
    for k in ("latin", "latin-ext"):
        f = TTFont(os.path.join(sys.argv[1], face, "package", "files", "%s-%s-%d-normal.woff2" % (face, k, weight)))
        f.flavor = None
        parts.append(os.path.join(tempfile.mkdtemp(), k + ".ttf"))
        f.save(parts[-1])
    m = Merger().merge(parts)
    if name == "naglowek":  # cyfry tej samej wysokości co litery zamiast nautycznych
        lookups = {i for f in m["GSUB"].table.FeatureList.FeatureRecord if f.FeatureTag == "lnum" for i in f.Feature.LookupListIndex}
        swap = {}
        for i in lookups:
            for s in m["GSUB"].table.LookupList.Lookup[i].SubTable:
                swap.update(getattr(getattr(s, "ExtSubTable", s), "mapping", {}))
        for table in m["cmap"].tables:
            for c in range(ord("0"), ord("9") + 1):
                if c in table.cmap:
                    table.cmap[c] = swap.get(table.cmap[c], table.cmap[c])
    for r in m["name"].names:
        if r.nameID in (1, 3, 4, 6, 16):
            r.string = "REKT-" + title if r.nameID == 6 else "REKT " + title
    if name in ("naglowek", "tekst"):
        buttons(m)
    m.save(os.path.join(OUT, "rekt_%s.ttf" % name))
    print(name, "brakujące znaki:", [c for c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”…·" if ord(c) not in m.getBestCmap()])
