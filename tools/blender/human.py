"""Czyta dane postaci MakeHuman (CC0) z paczki npm ara3d-data i składa z nich ubranego człowieka.

Paczka (31 MB) pobiera się raz do tools/cache/ i jest sprawdzana sumą SHA-512. Repozytorium trzyma tylko gotowe modele.
Zwracane położenia są w metrach, w osiach gry: +X lewa strona postaci, -Y przód, +Z góra.
"""
import base64
import gzip
import hashlib
import io
import json
import os
import struct
import tarfile
import urllib.request

import numpy as np

CACHE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "cache"))
VERSION = "1.4.0"
URL = "https://registry.npmjs.org/ara3d-data/-/ara3d-data-%s.tgz" % VERSION
SHA512 = "qgfC8Y6zxFBqHnEQpLPBw77ork592V7IMYHe+UEmNWWqC7qPsPvtYW8VvFeMNxkH7yOGXRmckuMUQL0u1udtGQ=="
KINDS = {"Uint32Array": "<u4", "Float32Array": "<f4", "Uint8Array": "u1", "Uint16Array": "<u2"}
AXES = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float) * .1  # decymetry, Y w górę -> metry, Z w górę


def download(url, sha512):
    raw = urllib.request.urlopen(url).read()
    if base64.b64encode(hashlib.sha512(raw).digest()).decode() != sha512:
        raise SystemExit("zła suma kontrolna: " + url)
    return raw


def fetch():
    """Rozpakowuje same dane (assets/), bez kodu z paczki."""
    root = os.path.join(CACHE, "ara3d-data-" + VERSION)
    if os.path.exists(os.path.join(root, "base.pack")):
        return root
    with tarfile.open(fileobj=io.BytesIO(download(URL, SHA512))) as t:
        for m in t.getmembers():
            name = m.name.removeprefix("package/assets/")
            if m.isfile() and name != m.name and ".." not in name and not name.startswith("web/"):
                path = os.path.join(root, name)
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as f:
                    f.write(t.extractfile(m).read())
    return root


def pack(name):
    b = gzip.decompress(open(os.path.join(fetch(), name), "rb").read())
    n = struct.unpack("<I", b[4:8])[0]
    head, at = json.loads(b[8:8 + n]), (8 + n + 3) // 4 * 4
    return head["meta"], {a["name"]: np.frombuffer(b, KINDS.get(a["type"], a["type"]), a["length"], at + a["offset"]) for a in head["arrays"]}


def texture(name):
    return os.path.join(fetch(), "textures", name)


class Part:
    """Kawałek siatki: v (n,3), ściany jako listy wierzchołków i uv, wagi (n, kości)."""

    def __init__(self, v, faces, fuv, uvs, w, tex):
        self.v, self.faces, self.fuv, self.uvs, self.w, self.tex = v, faces, fuv, uvs, w, tex


class Human:
    def __init__(self, shape):
        """shape: nazwa kształtu z targets.pack -> siła."""
        meta, a = pack("base.pack")
        self.v = a["positions"].reshape(-1, 3).astype(float).copy()
        tm, t = pack("targets.pack")
        for name, k in shape.items():
            start, count, scale = tm["targets"][name]
            s = slice(start, start + count)
            d = np.stack([(t[c + "lo"][s].astype(np.uint16) | t[c + "hi"][s].astype(np.uint16) << 8).view(np.int16) for c in "xyz"], 1)
            # indeksy i wartości są zapisane jako różnice względem poprzedniego wpisu
            self.v[np.cumsum(t["idx"][s].astype(int))] += np.cumsum(d.astype(int), 0) * (scale * k)
        self.bones = [b["name"] for b in meta["bones"]]
        self.parent = {b["name"]: b["parent"] for b in meta["bones"]}
        self.joint = {}
        for b in meta["bones"]:
            self.joint[b["name"]] = tuple(AXES @ self.v[meta["joints"][b[e]]].mean(0) for e in ("head", "tail"))
        self.w = np.zeros((len(self.v), len(self.bones)), np.float32)
        off = a["wOff"]
        self.w[np.repeat(np.arange(len(self.v)), np.diff(off.astype(int))), a["wBone"]] = a["wVal"]
        q, u = a["faceVerts"].reshape(-1, 4), a["faceUVs"].reshape(-1, 4)
        self.faces, self.fuv, self.uvs = q, u, a["uvs"].reshape(-1, 2)

    def body(self, hidden=()):
        """Sama skóra, bez wierzchołków zakrytych ubraniem."""
        gone = np.zeros(len(self.v), bool)
        gone[13380:] = True  # siatki pomocnicze
        for h in hidden:
            gone[h] = True
        keep = ~gone[self.faces].any(1)
        return Part(self.v @ AXES.T, [list(f) for f in self.faces[keep]], [list(f) for f in self.fuv[keep]], self.uvs, self.w, None)

    def wear(self, file):
        """Ubranie, włosy, buty: siatka przyczepiona do trzech wierzchołków ciała."""
        m, a = pack("proxies/%s.pack" % file)
        ref, w = a["refs"].reshape(-1, 3), a["weights"].reshape(-1, 3)
        s = np.array([abs(self.v[p][i] - self.v[q][i]) / d for i, (p, q, d) in enumerate(m["scale"])]) if m.get("scale") else np.ones(3)
        v = (self.v[ref] * w[..., None]).sum(1) + a["offsets"].reshape(-1, 3) * s
        n = a["faceSizes"].astype(int)
        at = np.concatenate([[0], np.cumsum(n)])
        k = len(a["faceVerts"]) // len(n)
        rows = [slice(i * k, i * k + c) for i, c in enumerate(n)] if k * len(n) == len(a["faceVerts"]) else [slice(at[i], at[i + 1]) for i in range(len(n))]
        skin = np.clip((self.w[ref] * w[..., None]).sum(1), 0, None)
        skin /= np.maximum(skin.sum(1, keepdims=True), 1e-6)
        part = Part(v @ AXES.T, [list(a["faceVerts"][r]) for r in rows], [list(a["faceUVs"][r]) for r in rows], a["uvs"].reshape(-1, 2), skin, (m.get("material") or {}).get("diffuse"))
        return part, a["deleteVerts"].astype(int)
