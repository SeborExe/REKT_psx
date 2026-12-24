"""Sprawdza strefy kamer: czy każde dostępne miejsce ma ujęcie i czy gracz jest w nim widoczny.

  python tools/check_cameras.py [katalog_z_tłami]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BG = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "backgrounds")
D = json.load(open(os.path.join(ROOT, "data", "world.json")))
START = {"port": (0, 21.5), "town": (0, -5.6)}
STEP, R = 0.2, 0.28


def blocked(x, z):
    for c in D["colliders"]:
        if c[0] == "r":
            dx, dz = max(c[1] - x, 0, x - c[3]), max(c[2] - z, 0, z - c[4])
            if dx * dx + dz * dz < R * R:
                return True
        elif math.hypot(x - c[1], z - c[2]) < c[3] + R:
            return True
    return False


def flood(start):
    seen, todo = set(), [(round(start[0] / STEP), round(start[1] / STEP))]
    while todo:
        q = todo.pop()
        if q in seen or len(seen) > 60000 or blocked(q[0] * STEP, q[1] * STEP):
            continue
        seen.add(q)
        todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
    return [(a * STEP, b * STEP) for a, b in seen]


def project(c, p):
    v = np.array(p) - c["pos"]
    x, y, d = v @ c["right"], v @ c["up"], -(v @ c["back"])
    k = 120 / math.tan(math.radians(c["fov"]) / 2)
    return (160 + x / d * k, 120 - y / d * k, d) if d > .1 else (-1, -1, d)


bad = 0
for room, start in START.items():
    pts = flood(start)
    none = [p for p in pts if not any(r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3] for c in D["cameras"].values() if c["room"] == room for r in c["zone"])]
    print("%s: %d punktów, bez kamery: %d %s" % (room, len(pts), len(none), [tuple(round(v, 1) for v in p) for p in none[:6]]))
    bad += len(none)
    for name, c in D["cameras"].items():
        if c["room"] != room or not c["zone"]:
            continue
        f = os.path.join(BG, name + "_depth.png")
        z = None
        if os.path.exists(f):
            a = np.asarray(Image.open(f), np.float64)
            z = (1 + D["far"]) ** ((a[..., 0] * 256 + a[..., 1]) / 65535) - 1
        out, hid, n = [], [], 0
        for x, y in pts:
            if not any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in c["zone"]):
                continue
            n += 1
            vis = 0
            inside = 0
            for h in (.5, 1.0, 1.5):
                u, v, d = project(c, (x, h, y))
                if 0 <= u < 320 and 0 <= v < 240:
                    inside += 1
                    vis += z is None or z[int(v), int(u)] > d - .3
            if inside < 2:
                out.append((round(x, 1), round(y, 1)))
            elif vis == 0:
                hid.append((round(x, 1), round(y, 1)))
        rng = lambda q: "" if not q else "x %.1f..%.1f z %.1f..%.1f" % (min(p[0] for p in q), max(p[0] for p in q), min(p[1] for p in q), max(p[1] for p in q))
        print("  %-16s %5d  poza kadrem %4d (%s)  zasłonięte %4d (%s)" % (name, n, len(out), rng(out), len(hid), rng(hid)))
sys.exit(1 if bad else 0)
