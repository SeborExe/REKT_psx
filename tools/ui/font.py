"""Buduje czcionkę interfejsu z Jersey 10 (SIL OFL): łączy pliki latin i latin-ext i ustawia
rozmiar tak, żeby przy 16 px jeden "piksel" kroju był dokładnie jednym pikselem ekranu.

  npm pack @fontsource/jersey-10 && tar xzf fontsource-jersey-10-*.tgz
  python font.py package/files       (wymaga fonttools i brotli)
"""
import os
import sys
import tempfile

from fontTools.merge import Merger
from fontTools.ttLib import TTFont

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts", "rekt_ui.ttf"))
parts = []
for k in ("latin", "latin-ext"):
    f = TTFont(os.path.join(sys.argv[1], "jersey-10-%s-400-normal.woff2" % k))
    f.flavor = None
    parts.append(os.path.join(tempfile.mkdtemp(), k + ".ttf"))
    f.save(parts[-1])
m = Merger().merge(parts)
m["head"].unitsPerEm = 75 * 16  # siatka kroju ma 75 jednostek
for r in m["name"].names:
    if r.nameID in (1, 3, 4, 6, 16):
        r.string = "REKT-UI" if r.nameID == 6 else "REKT UI"
m.save(OUT)
print("brakujące znaki:", [c for c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”…" if ord(c) not in m.getBestCmap()])
