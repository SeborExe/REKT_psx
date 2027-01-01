"""Sprawdza, czy w każdym miejscu pokoju, do którego da się dojść, kamera pokazuje Marka i to, co ma przed sobą.

Uruchamia to rooms.py --kadry. Dla każdego ujęcia liczy miejsca w jego strefie (także w "hold", gdzie ujęcie jeszcze się trzyma):
  ukryty   nie widać głowy ani klatki piersiowej
  ślepo    o krok dalej w co najmniej trzech z ośmiu stron nie widać podłogi ani ściany, więc nie wiadomo, dokąd się idzie
Mapa: . dobrze, o ślepo, X ukryty, # przeszkoda. Północ jest u góry.
"""
import math
import os

import bpy
from mathutils import Vector

import render

STEP, BODY, MARGIN = float(os.environ.get("KROK", .25)), .22, .94     # KROK=.5 sprawdza cztery razy szybciej


def reachable(solid, round_, start):
    free = lambda x, y: not any(a - BODY < x < c + BODY and b - BODY < y < d + BODY for a, b, c, d in solid) and not any(math.hypot(x - a, y - b) < r + BODY for a, b, r in round_)
    at = lambda q: (start[0] + q[0] * STEP, start[1] + q[1] * STEP)
    seen, todo = {(0, 0)}, [(0, 0)]
    while todo:
        i, j = todo.pop()
        for q in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if q not in seen and max(map(abs, q)) < 160 and free(*at(q)):
                seen.add(q); todo.append(q)
    return {q: at(q) for q in seen}


def check(room, d, want=None):
    spots = reachable([tuple(r) for r in d["solid"]], d.get("round", []), d["start"])
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    for name, c in d["cameras"].items():
        if not c["zone"] or want and name not in want:
            continue
        m = render.cam_matrix(c)
        inv, eye, k = m.inverted(), m.translation, math.tan(math.radians(c["fov"]) / 2)
        state = c.get("stan", 0)
        ghost = lambda o: "stan" in o and o["stan"] != state or render.gone(o.get("bez"), state) or o.get("tylko", name) != name or o.get("poza") == name or hidden(c, o)

        def sees(p, slack=.12):
            q = inv @ Vector(p)
            if q.z > -.1 or abs(q.y / q.z) > k * MARGIN or abs(q.x / q.z) > k * 4 / 3 * MARGIN:
                return False
            way = Vector(p) - eye
            far, way = way.length, way.normalized()
            at = eye + way * (c.get("near", .05) / max(.05, -(inv.to_3x3() @ way).z))
            for _ in range(40):
                hit, loc, side, _i, ob, _m = sc.ray_cast(dg, at, way)
                if not hit or (loc - eye).length > far - slack:
                    return True
                if "przezierna" in ob and side.dot(way) > 0:  # skała widziana od tyłu, patrz cave_rock(cut=True)
                    at = loc + way * .002
                    continue
                if not ghost(ob) and not ob.hide_render and ob.visible_camera:
                    return False
                at = loc + way * .002
            return False

        inside = lambda p, zones: any(a <= p[0] <= cc and b <= p[1] <= dd for a, b, cc, dd in zones)
        mark, lost, blind, total = {}, 0, 0, 0
        for q, (x, y) in spots.items():
            if not inside((x, y), c["hold"]):
                continue
            total += 1
            if not (sees((x, y, 1.65)) or sees((x, y, 1.45))) or not sees((x, y, 1.1)):
                mark[q] = "X"; lost += 1
                continue
            dark = 0
            for i in range(8):
                a = i * math.pi / 4
                dark += not (sees((x + 1.0 * math.cos(a), y + 1.0 * math.sin(a), .05)) or sees((x + .9 * math.cos(a), y + .9 * math.sin(a), 1.0)))
            mark[q] = "o" if dark >= 3 else "."; blind += dark >= 3
        print("kadr %-22s miejsc %3d  ukryty %3d  ślepo %3d" % (name, total, lost, blind), flush=True)
        if lost or blind:
            xs, ys = [q[0] for q in mark], [q[1] for q in mark]
            for j in range(max(ys), min(ys) - 1, -1):
                print("   %6.2f " % (d["start"][1] + j * STEP) + "".join(mark.get((i, j), "#" if (i, j) not in spots else " ") for i in range(min(xs), max(xs) + 1)))
            print("          x od %.2f do %.2f" % (d["start"][0] + min(xs) * STEP, d["start"][0] + max(xs) * STEP), flush=True)


def hidden(c, ob):
    """Ściana, przez którą patrzy kamera stojąca za nią: "przez" to nazwy rzeczy pominiętych w tym ujęciu."""
    return ob.get("sciana") in c.get("przez", ())
