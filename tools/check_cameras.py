"""Sprawdza kamery: czy każde dostępne miejsce ma ujęcie i czy Marka w nim widać. Zapisuje też data/blind.json.

  python tools/check_cameras.py [pokój…]        raport; "willa*" oznacza wszystkie pokoje o tym początku
  python tools/check_cameras.py --zapisz        raport i data/blind.json dla całej gry

blind.json mówi grze, kiedy porzucić ujęcie: {kamera: {"x,z" w oczkach po 0,2 m: kamera, z której to miejsce widać}}.
Trzeba go zapisać od nowa po każdej zmianie kamer, ścian albo map głębi.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
BG = os.environ.get("TLA", os.path.join(ROOT, "assets", "backgrounds"))  # katalog z tłami
SAVE = "--zapisz" in sys.argv
ONLY = [a for a in sys.argv[1:] if not a.startswith("--")]
D = json.load(open(os.path.join(ROOT, "data", "world.json")))
INSIDE = json.load(open(os.path.join(ROOT, "data", "rooms.json")))
D["cameras"].update(INSIDE["cameras"])
D["colliders"] += INSIDE["colliders"]
START = {"town": [(-24.0, 0.5), (-50.2, 10.0)], **{n: [tuple(r["start"])] for n, r in INSIDE["rooms"].items()}}  # molo i wyspa, a w pokojach próg
STEP, R = 0.2, 0.28


RECT = np.array([c[1:] for c in D["colliders"] if c[0] == "r"])
DISC = np.array([c[1:] for c in D["colliders"] if c[0] == "c"])


def blocked(x, z):
    dx = np.maximum(np.maximum(RECT[:, 0] - x, x - RECT[:, 2]), 0)
    dz = np.maximum(np.maximum(RECT[:, 1] - z, z - RECT[:, 3]), 0)
    return (dx * dx + dz * dz < R * R).any() or (np.hypot(x - DISC[:, 0], z - DISC[:, 1]) < DISC[:, 2] + R).any()


def flood(start):
    seen, todo = set(), [(round(start[0] / STEP), round(start[1] / STEP))]
    while todo:
        q = todo.pop()
        if q in seen or len(seen) > 200000 or blocked(q[0] * STEP, q[1] * STEP):
            continue
        seen.add(q)
        todo += [(q[0] + 1, q[1]), (q[0] - 1, q[1]), (q[0], q[1] + 1), (q[0], q[1] - 1)]
    return [(a * STEP, b * STEP) for a, b in seen]


def project(c, p):
    v = np.array(p) - c["pos"]
    x, y, d = v @ c["right"], v @ c["up"], -(v @ c["back"])
    k = 120 / math.tan(math.radians(c["fov"]) / 2)
    return (160 + x / d * k, 120 - y / d * k, d) if d > .1 else (-1, -1, d)


def seen(c, z, x, y):
    """0: Marka widać, 1: jest poza kadrem, 2: coś go zasłania."""
    u, v, _ = project(c, (x, 1.2, y))
    hu, hv, _ = project(c, (x, 1.62, y))
    if not (8 <= u < 312 and 4 <= v < 236 and 0 <= hu < 320 and 2 <= hv < 240):
        return 1
    if z is None:
        return 0
    n, side = 0, np.array(c["right"]) * .13
    for h in (.45, .8, 1.1, 1.35, 1.6):
        for k in (-1, 1):
            a, b, d = project(c, (x + side[0] * k, h, y + side[2] * k))
            if 0 <= a < 320 and 0 <= b < 240:
                n += z[int(b), int(a)] > d - .35
    return 0 if n >= 3 else 2


def depth(name):
    f = os.path.join(BG, name + "_depth.png")
    if not os.path.exists(f):
        return None
    a = np.asarray(Image.open(f), np.float64)
    return (1 + D["far"]) ** ((a[..., 0] * 256 + a[..., 1]) / 65535) - 1


def patches(cells):
    """Dzieli oczka na plamy, które się stykają."""
    left, out = set(cells), []
    while left:
        todo, got = [left.pop()], []
        while todo:
            q = todo.pop()
            got.append(q)
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    n = (q[0] + a, q[1] + b)
                    if n in left:
                        left.remove(n)
                        todo.append(n)
        out.append(got)
    return out


within = lambda c, kind, p: any(r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3] for r in c[kind])
blind, bad = {}, 0
for room, start in START.items():
    if ONLY and not any(room == w or w.endswith("*") and room.startswith(w[:-1]) for w in ONLY):
        continue
    pts = [p for s in start for p in flood(s)]
    cams = {n: c for n, c in D["cameras"].items() if c["room"] == room and c["zone"]}
    zs = {n: depth(n) for n in cams}
    memo = {}

    def sees(n, p):
        if (n, p) not in memo:
            memo[n, p] = seen(cams[n], zs[n], *p)
        return memo[n, p] == 0

    none = [p for p in pts if not any(within(c, "zone", p) for c in cams.values())]
    off = INSIDE["rooms"].get(room, {}).get("offset", [0, 0, 0])
    here = lambda p: (round(p[0] - off[0], 1), round(off[2] - p[1], 1))
    print("%s: %d miejsc, bez kamery %d %s" % (room, len(pts), len(none), [here(p) for p in none[:5]]))
    lost = len(none)
    for n, c in cams.items():
        kept = [p for p in pts if within(c, "hold", p) or within(c, "zone", p)]
        dark = {(round(p[0] / STEP), round(p[1] / STEP)): p for p in kept if not sees(n, p)}
        table, alone = {}, []
        for patch in patches(dark):
            if len(patch) < 4:  # krok w bok i znowu go widać
                continue
            for q in patch:
                p = dark[q]
                others = [o for o in cams if o != n and sees(o, p)]
                if not others:
                    alone.append(here(p))
                    continue
                table["%d,%d" % q] = min(others, key=lambda o: (not within(cams[o], "hold", p), math.hypot(cams[o]["pos"][0] - p[0], cams[o]["pos"][2] - p[1])))
        if table:
            blind[n] = table
        lost += len(alone)
        if dark or alone:
            print("  %-20s %4d miejsc  nie widać %3d  przejmuje inna kamera %3d  nikt nie widzi %3d %s" % (n, len(kept), len(dark), len(table), len(alone), alone[:5]))
    bad += lost
print("Miejsc, w których nie widać Marka: %d" % bad)
if SAVE and not ONLY:
    json.dump(blind, open(os.path.join(ROOT, "data", "blind.json"), "w"), separators=(",", ":"), sort_keys=True)
sys.exit(1 if bad > 20 else 0)  # w pojedynczych punktach gra zostawia poprzednie ujęcie
