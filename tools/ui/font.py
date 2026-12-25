"""Buduje czcionki interfejsu z krojów na licencji SIL OFL: łączy pliki latin i latin-ext.

  nagłówki i menu   Alegreya SC 700     -> rekt_naglowek.ttf
  zwykły tekst      Crimson Text 600    -> rekt_tekst.ttf
  dokumenty         Courier Prime 400   -> rekt_maszyna.ttf

  npm pack @fontsource/alegreya-sc @fontsource/crimson-text @fontsource/courier-prime
  (każdą paczkę rozpakować do osobnego katalogu o nazwie kroju)
  python font.py KATALOG             (wymaga fonttools i brotli)
"""
import os
import sys
import tempfile

from fontTools.merge import Merger
from fontTools.ttLib import TTFont

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts"))
for name, face, weight, title in (("naglowek", "alegreya-sc", 700, "Naglowek"), ("tekst", "crimson-text", 600, "Tekst"), ("maszyna", "courier-prime", 400, "Maszyna")):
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
    m.save(os.path.join(OUT, "rekt_%s.ttf" % name))
    print(name, "brakujące znaki:", [c for c in "ąćęłńóśźżĄĆĘŁŃÓŚŹŻ„”…·" if ord(c) not in m.getBestCmap()])
