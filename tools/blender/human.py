"""Wspólne drobiazgi postaci: katalog na pobrane pliki, pobieranie z sumą kontrolną i kawałek siatki."""
import base64
import hashlib
import os
import urllib.request

CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache"))


def download(url, sha512):
    raw = urllib.request.urlopen(url).read()
    if base64.b64encode(hashlib.sha512(raw).digest()).decode() != sha512:
        raise SystemExit("zła suma kontrolna: " + url)
    return raw


class Part:
    """Kawałek siatki: v (n,3), ściany jako listy wierzchołków i uv, wagi (n, kości)."""

    def __init__(self, v, faces, fuv, uvs, w, tex):
        self.v, self.faces, self.fuv, self.uvs, self.w, self.tex = v, faces, fuv, uvs, w, tex
