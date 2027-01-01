"""Pod ołtarzem kościoła (10): stary korytarz i pokój z beczkami, murowane z kamiennych cegieł, a na końcu komora w skale.

Zasady jak w houses.py. Każda cegła to osobna bryła, więc mur ma prawdziwe szczeliny, dziury i wyszczerbione krawędzie.
Nazwa pliku nie może brzmieć crypt.py, bo tak nazywa się moduł Pythona.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import houses
import kit
from cellars import SIGNS, ladder, medal, on_floor, on_wall, paint, puddle, tagged, wall
from houses import BRASS, blood, block, cam, candles, growth, hanging_lamp, jar, placed, rock_salt, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, heap, lamp, lathe, material, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, OAK

LAMP = (1.0, 0.76, 0.54)            # bledsze niż w domach, żeby kamień został szary
SIGN = "oko_w_soli"                    # znak kultu na podłodze komory, z cellars.SIGNS
C, RX, RY, TOP = (6.9, 0.0), 4.0, 3.8, 4.5   # komora: środek, promienie i wysokość
KOR = ((-4.05, -.76, 2.02), (.55, .50, .80), 56)  # spod drabiny na ukos, żeby było widać przejście do beczek
FLOOR_SIGN = (6.35, 0.0, 4.8, -45)  # środek i bok kwadratu ze znakiem oraz obrót: górą od kamery
STONE = (0.128, 0.134, 0.138)


# --------------------------------------------------------------- materiały ---
@material
def old_brick(g, c=STONE, wet=.55):
    """Kamienna cegła: każda ma inny odcień, część jest popękana, a od dołu wchodzą na nią wilgoć, mech i sól."""
    one, pos = g.n("NewGeometry").outputs["Random Per Island"], g.pos()
    big, fine = g.noise(pos, 1.7, 7.0, .7), g.noise(pos, 11.0, 5.0, .65)
    k = g.math("ADD", g.math("MULTIPLY", one, .55), g.math("MULTIPLY", fine, .55))
    col = g.mix(g.step(k, .22, .92), tuple(v * .42 for v in c), tuple(v * 1.55 for v in c))
    v = g.step(big, .32, .70, .50, 1.18)
    col = g.mix(1.0, col, g.n("CombineColor", {0: v, 1: v, 2: v}).outputs[0], "MULTIPLY")
    bent = g.n("VectorMath", {0: pos, 1: g.scaled(g.n("TexNoise", {"Vector": pos, "Scale": 5.0, "Detail": 5.0}).outputs[1], (.16, .16, .16))}, operation="ADD").outputs[0]
    edge = g.n("TexVoronoi", {"Vector": bent, "Scale": 1.9}, feature="DISTANCE_TO_EDGE").outputs[0]
    crack = g.math("MULTIPLY", g.step(edge, .013, .003), g.step(g.math("FRACT", g.math("MULTIPLY", one, 7.3)), .60, .66))
    col = g.mix(crack, col, (0.006, 0.006, 0.006))
    h = g.math("ADD", g.height(), g.math("MULTIPLY", g.math("SUBTRACT", big, .5), 2.0))
    col = g.mix(g.step(h, wet, wet - .55, 0.0, .60), col, (0.030, 0.036, 0.020))
    col = g.mix(g.step(g.noise(pos, 2.3, 8.0, .75), .60, .70, 0.0, .55), col, (0.40, 0.40, 0.385))  # wykwity soli
    g.out(col, g.step(big, .35, .65, .55, .92), g.bump(g.math("SUBTRACT", g.math("ADD", g.math("MULTIPLY", fine, .8), g.math("MULTIPLY", big, .5)), g.math("MULTIPLY", crack, 1.6)), .9, .022))


@material
def mortar(g):
    nz = g.noise(g.pos(), 6.0, 7.0, .7)
    g.out(g.mix(nz, (0.012, 0.012, 0.011), (0.050, 0.047, 0.042)), .95, g.bump(nz, 1.0, .03))


@material
def cave_rock(g, dark=1.0, cut=False):
    """Lita skała nad złożem: warstwy, pęknięcia, mokre zacieki i białe żyły soli. cut: kamera stojąca za ścianą widzi przez nią wnętrze, a światło i tak zatrzymuje się na skale."""
    pos = g.pos()
    big, fine = g.noise(pos, .8, 8.0, .7), g.noise(pos, 6.5, 7.0, .7)
    band = g.noise(g.scaled(pos, (.45, .45, 2.6)), 1.5, 6.0, .65)
    col = g.mix(g.step(big, .30, .72), tuple(v * dark for v in (0.026, 0.027, 0.029)), tuple(v * dark for v in (0.110, 0.108, 0.106)))
    col = g.mix(g.step(band, .46, .62, 0.0, .55), col, tuple(v * dark for v in (0.066, 0.052, 0.043)))
    col = g.mix(g.step(fine, .52, .74, 0.0, .55), col, tuple(v * dark for v in (0.170, 0.168, 0.164)))
    bent = g.n("VectorMath", {0: pos, 1: g.scaled(g.n("TexNoise", {"Vector": pos, "Scale": 2.2, "Detail": 6.0}).outputs[1], (.5, .5, .5))}, operation="ADD").outputs[0]
    vein = g.n("TexVoronoi", {"Vector": g.scaled(bent, (1, 1, 1.7)), "Scale": .62}, feature="DISTANCE_TO_EDGE").outputs[0]
    col = g.mix(g.math("MULTIPLY", g.step(vein, .016, .003), g.step(fine, .44, .60, 0.0, .65)), col, (0.34, 0.33, 0.31))
    edge = g.n("NewGeometry").outputs["Pointiness"]  # ciemne szczeliny i jaśniejsze krawędzie
    v = g.step(edge, .42, .57, .30, 1.55)
    col = g.mix(1.0, col, g.n("CombineColor", {0: v, 1: v, 2: v}).outputs[0], "MULTIPLY")
    g.out(col, g.step(band, .40, .60, .42, .90), g.bump(g.math("ADD", big, g.math("MULTIPLY", fine, .70)), 1.0, .075))
    if cut:
        end = next(q for q in g.t.nodes if q.type == "OUTPUT_MATERIAL")
        rock = end.inputs[0].links[0].from_socket
        behind = g.math("MULTIPLY", g.n("LightPath").outputs["Is Camera Ray"], g.n("NewGeometry").outputs["Backfacing"])
        mix = g.n("MixShader", {0: behind, 2: g.n("BsdfTransparent").outputs[0]})
        g.t.links.new(rock, mix.inputs[1]); g.t.links.new(mix.outputs[0], end.inputs[0])


@material
def halite(g):
    nz = g.noise(g.pos(), 3.0, 5.0, .6)
    g.out(g.mix(nz, (0.30, 0.285, 0.265), (0.66, 0.64, 0.60)), .16, g.bump(nz, .3, .01))


# ---------------------------------------------------------------------- mur ---
def masonry(P, W, H, holes=(), gaps=(), seed=0, size=(.56, .28), depth=.045, mat=None, level=False, name="mur"):
    """Mur z osobnych cegieł. P(u, v, o) zamienia miejsce na murze i wysunięcie na punkt w pokoju.

    holes: przejścia (u0, v0, u1, v1), gaps: miejsca (u, v, r), z których cegły wypadły. level: cegły nie wystają ponad depth, na podłogi."""
    rr = random.Random(seed)
    v, f, rows = [], [], max(1, round(H / size[1]))
    rh = H / rows
    for j in range(rows):
        z0, z1 = j * rh, (j + 1) * rh
        cuts, u = [0.0], -size[0] * (.5 if j % 2 else 0) + rr.uniform(-.05, .05)
        while u < W:
            u += size[0] * rr.uniform(.88, 1.12)
            if .10 < u < W - .10 and u - cuts[-1] > .12:
                cuts.append(u)
        cuts.append(W)
        for a, b in zip(cuts, cuts[1:]):
            parts = [(a, b)]
            for h in holes:
                if min(z1, h[3]) - max(z0, h[1]) > .3 * rh:
                    parts = [q for p in parts for q in ((p[0], min(p[1], h[0])), (max(p[0], h[2]), p[1])) if q[1] - q[0] > .07]
            for p in parts:
                m = ((p[0] + p[1]) / 2, (z0 + z1) / 2)
                near = min([math.hypot(m[0] - q[0], (m[1] - q[1]) * 1.25) - q[2] for q in gaps] or [9])
                if near < 0 or rr.random() < .012:
                    continue
                loose = max(0.0, 1 - near / .35)
                if p[1] - p[0] > .34 and rr.random() < .08:  # pękła na dwoje
                    t, k = rr.uniform(.3, .7) * (p[1] - p[0]) + p[0], rr.uniform(-.06, .06)
                    _brick(v, f, P, ((p[0], z0), (t - .006 + k, z0), (t - .006 - k, z1), (p[0], z1)), depth, rr, loose, level)
                    _brick(v, f, P, ((t + .006 + k, z0), (p[1], z0), (p[1], z1), (t + .006 - k, z1)), depth - rr.uniform(0, .015), rr, loose, level)
                else:
                    _brick(v, f, P, ((p[0], z0), (p[1], z0), (p[1], z1), (p[0], z1)), depth, rr, loose, level)
    return mesh(v, f, mat or old_brick(), name)


def _brick(v, f, P, q, depth, rr, loose, level):
    n, m, joint = max(3, min(7, round(abs(q[1][0] - q[0][0]) / .08))), 4, .007
    cx, cz = sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4
    tilt = rr.uniform(-1, 1) * (.012 + .10 * loose)
    out = depth + (0 if level else rr.uniform(-.012, .010)) - rr.uniform(0, .006) - loose * rr.uniform(0, .02)
    lean, slope = rr.uniform(-.03, .03), rr.uniform(-.05, .05)
    chip = [(rr.choice((0, 1)), rr.choice((0, 1)), rr.uniform(.05, .13))] if rr.random() < .22 + loose else []
    s, base = rr.uniform(0, 99), len(v)
    pts = []
    for i in range(n + 1):
        for j in range(m + 1):
            a, b = i / n, j / m
            x = (q[0][0] * (1 - a) + q[1][0] * a) * (1 - b) + (q[3][0] * (1 - a) + q[2][0] * a) * b
            z = (q[0][1] * (1 - a) + q[1][1] * a) * (1 - b) + (q[3][1] * (1 - a) + q[2][1] * a) * b
            rim = (i in (0, n)) + (j in (0, m))
            jit = noise.noise(Vector((x * 9, z * 9, s)))
            pull = joint + .005 * jit + (.012 if rim == 2 else 0)
            x += (pull if i == 0 else -pull if i == n else 0); z += (pull if j == 0 else -pull if j == m else 0)
            o = out + (x - cx) * lean + (z - cz) * slope + .010 * noise.noise(Vector((x * 5, z * 5, s + 7))) - (.013 + .008 * abs(jit) if rim else 0)
            for ca, cb, r in chip:
                d = math.hypot((a - ca) * n * .08, (b - cb) * .28)
                if d < r:
                    o -= .032 * (1 - d / r) ** .5
            c, k = math.cos(tilt), math.sin(tilt)
            x, z = cx + (x - cx) * c - (z - cz) * k, cz + (x - cx) * k + (z - cz) * c
            pts.append((x, z, min(o, depth) if level else o))
    for x, z, o in pts:
        v.append(P(x, z, o))
    at = lambda i, j: base + i * (m + 1) + j
    f += [(at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)) for i in range(n) for j in range(m)]
    rim = [(i, 0) for i in range(n)] + [(n, j) for j in range(m)] + [(i, m) for i in range(n, 0, -1)] + [(0, j) for j in range(m, 0, -1)]
    k0, L = len(v), len(rim)
    for i, j in rim:
        x, z, _ = pts[i * (m + 1) + j]
        v.append(P(x, z, -.015))
    f += [(at(*rim[k]), k0 + k, k0 + (k + 1) % L, at(*rim[(k + 1) % L])) for k in range(L)]


def face(side, at, u0):
    """Miejsce na ścianie pokoju: u w metrach od u0 w stronę rosnącego x albo y, v w górę."""
    F = Face(side, at)
    return lambda u, v, o: F.p(u0 + u, o, v)


def ground(x0, y0, depth=.045):
    return lambda u, v, o: (x0 + u, y0 + v, o - depth)


class Vault:
    """Sklepienie kolebkowe wzdłuż osi x: środek y, połowa szerokości, wysokość wezgłowia i strzałka."""
    def __init__(s, y, half, spring, rise):
        s.y, s.half, s.spring, s.rise = y, half, spring, rise
        s.length = math.pi * math.sqrt((half ** 2 + rise ** 2) / 2)

    def z(s, y):
        return s.spring + s.rise * math.sqrt(max(0, 1 - ((y - s.y) / s.half) ** 2))

    def at(s, x0):
        def P(u, v, o):
            a = math.pi * v / s.length
            c, k = math.cos(a), math.sin(a)
            nrm = Vector((0, -c / s.half, -k / s.rise)).normalized()
            return Vector((x0 + u, s.y + s.half * c, s.spring + s.rise * k)) + nrm * o
        return P

    def v(s, y):
        return s.length * math.acos(max(-1, min(1, (y - s.y) / s.half))) / math.pi

    def build(s, x0, x1, hole=None, gaps=(), seed=0):
        """hole: (x0, y0, x1, y1) otwór w sklepieniu."""
        P, W = s.at(x0), x1 - x0
        cut = [(hole[0] - x0, s.v(hole[3]), hole[2] - x0, s.v(hole[1]))] if hole else []
        masonry(P, W, s.length, cut, gaps, seed, name="sklepienie")
        us = sorted({0, W, *(c for h in cut for c in (h[0], h[2]))})
        vs = sorted({s.length * i / 26 for i in range(27)} | {c for h in cut for c in (h[1], h[3])})
        v = [P(a, b, 0) for a in us for b in vs]
        inside = lambda a, b: any(h[0] < a < h[2] and h[1] < b < h[3] for h in cut)
        n = len(vs)
        mesh(v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(us) - 1) for j in range(n - 1) if not inside((us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2)], mortar(), "zaprawa")


def chunk(c, size, mat=None, seed=0, rot=(0, 0, 0), rough=.05, n=5):
    """Ciosany blok albo głaz: sześcian o zaokrąglonych, nierównych bokach. c to środek."""
    v, f, seen = [], [], {}
    def at(p):
        k = tuple(round(t, 4) for t in p)
        if k not in seen:
            q = Vector(p)
            edge = sum(abs(t) > .999 for t in q)
            q *= (1, 1, .955, .90)[edge]
            w = Vector([q[i] * size[i] / 2 for i in range(3)])
            j = noise.noise_vector(w * 2.6 + Vector((seed * 3.1, seed, -seed))) + noise.noise_vector(w * 8 + Vector((seed, 0, seed))) * .35
            seen[k] = len(v)
            v.append(w + j * rough)
        return seen[k]
    for ax in range(3):
        for s in (-1, 1):
            for i in range(n):
                for j in range(n):
                    q = []
                    for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                        p = [0, 0, 0]
                        p[ax], p[(ax + 1) % 3], p[(ax + 2) % 3] = s, -1 + 2 * (i + a) / n, -1 + 2 * (j + b) / n
                        q.append(at(p))
                    f.append(tuple(q if s > 0 else q[::-1]))
    M = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y") @ Matrix.Rotation(math.radians(rot[0]), 4, "X")
    return mesh([M @ p for p in v], f, mat or old_brick(), "blok")


def jamb(axis, at, u0, u1, top, thick, seed=0):
    """Węgary i nadproże z ciosanych bloków. axis "x": ściana biegnie wzdłuż x w y=at, "y": wzdłuż y w x=at."""
    rr = random.Random(seed)
    put = lambda u, z, w, h, t, r: chunk((u, at, z) if axis == "x" else (at, u, z), (w, t, h) if axis == "x" else (t, w, h), None, rr.randint(0, 99), (0, 0, r), .022)
    rows = round(top / .30)
    for s, u in ((-1, u0), (1, u1)):
        for i in range(rows):
            w = .30 if i % 2 else .22
            put(u + s * (w / 2 - .02), top * (i + .5) / rows, w, top / rows - .012, thick * rr.uniform(.94, 1.04), rr.uniform(-1.5, 1.5))
    m = (u0 + u1) / 2 + rr.uniform(-.1, .1)  # nadproże pękło pośrodku i lekko siadło
    for a, b, r in ((u0 - .30, m - .008, .8), (m + .008, u1 + .30, -.8)):
        o = put((a + b) / 2, top + .15, b - a, .30, thick * 1.05, 0)
    chunk_z = top - .02
    return chunk_z


def rib(vault, x, thick=.32, deep=.17, seed=0):
    """Żebro sklepienia: dwa filary i klińce."""
    rr = random.Random(seed)
    for s in (-1, 1):
        y = vault.y + s * (vault.half - deep / 2)
        for i in range(6):
            h = vault.spring / 6
            chunk((x, y, h * (i + .5)), (thick * (1.18 if i == 0 else rr.uniform(.94, 1.04)), deep * (1.25 if i == 0 else 1), h - .012), None, rr.randint(0, 99), (0, 0, rr.uniform(-2, 2)), .018)
        block(x - .16, y - deep / 2, x + .16, y + deep / 2)
    n = 11
    for i in range(n):
        a = math.pi * (i + .5) / n
        p = Vector((x, vault.y + (vault.half - deep / 2) * math.cos(a), vault.spring + (vault.rise - deep / 2) * math.sin(a)))
        chunk(p, (thick * rr.uniform(.94, 1.05), deep * rr.uniform(.95, 1.2), vault.length / n * .97), None, rr.randint(0, 99), (math.degrees(math.atan2(vault.rise * math.cos(a), -vault.half * math.sin(a))) - 90, 0, 0), .018)


# ------------------------------------------------------------------- komora ---
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def skin(a, t, inward=0.0):
    """Punkt ściany komory: a stopni (180: wejście), t od podłogi (0) do szczytu (1). Przy wejściu i za krzyżem skała jest równiejsza."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    if t < .55:
        z, k = 2.4 * t / .55, 1.0 + .03 * math.sin(math.pi * t / .55)
    else:
        q = (t - .55) / .45 * math.pi / 2
        z, k = 2.4 + (TOP - 2.4) * math.sin(q), math.cos(q)
    p = Vector((C[0] + RX * k * c, C[1] + RY * k * s, z))
    calm = 1 - smooth((1.9 - abs(p.y)) / .8) * smooth((3.0 - z) / .6)
    bent = p + noise.noise_vector(p * .8) * .35
    n = noise.noise(p * .55 + Vector((3, 1, 7))) * .40 + noise.noise(p * 1.5) * .16
    n += .34 * (1 - abs(noise.noise(bent * 1.15 + Vector((5, 0, 2)))) * 2.2) ** 2 - .16  # żebra i bruzdy
    n += .17 * (1 - abs(noise.noise(bent * 2.7)) * 2.0) ** 2 - .07 + abs(noise.noise(p * 6.0)) * .10 + noise.noise(p * 13) * .025
    ledge = .13 * (smooth(((z * 1.35 + 1.1 * noise.noise(p * .6)) % 1) * 1.6) - .5)
    d = (n + ledge) * (.18 + .82 * calm) + .16 * calm + .22 * calm * max(0, 1 - z / .5) ** 2
    d -= 1.7 * smooth(1 - abs((a - 220 + 180) % 360 - 180) / 36) * smooth((z - 1.3) / .8)  # wnęka pod stropem, w której stoi kamera
    into = (Vector((C[0], C[1], 1.7)) - p).normalized()
    if z < 1.7:
        into.z = 0; into.normalize()
    return p + into * (d + inward)


def flames(pts, power, seed, lit):
    """Świece ze światłem o barwie LAMP, a nie takim żółtym jak w domach."""
    candles(pts, 0, seed, lit)
    n = min(lit, len(pts))
    lamp((sum(p[0] for p in pts[:n]) / n, sum(p[1] for p in pts[:n]) / n, max(p[2] for p in pts[:n]) + .32), LAMP, power, .12)


def spike(p, L, r, seed, mat, up=False):
    """Stalaktyt od punktu p w dół albo stalagmit w górę."""
    rr, n, seg = random.Random(seed), 9, 9
    v, bend = [], Vector((rr.uniform(-.05, .05), rr.uniform(-.05, .05), 0))
    for i in range(n + 1):
        t = i / n
        q = r * (1 - t) ** (.75 if up else 1.05) * (1 + .16 * math.sin(i * 2.3 + seed)) + .006
        c = Vector(p) + bend * t * t * L * 3 + Vector((0, 0, (1 if up else -1) * L * t - (0 if up else -.08) * (1 - t)))
        v += [c + Vector((math.cos(a), math.sin(a), 0)) * q * (1 + .18 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, t * 4 + seed)))) for a in (math.tau * k / seg for k in range(seg))]
    f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n) for k in range(seg)]
    return mesh(v, [q if up else q[::-1] for q in f] + [tuple(range(n * seg, (n + 1) * seg))], mat, "naciek", True)


def crystals(x, y, z, r, seed):
    """Kostki soli wyrastające ze skały."""
    rr = random.Random(seed)
    for i in range(16):
        d, a = r * rr.random() ** .7, rr.uniform(0, 6.28)
        s = rr.uniform(.05, .17) * (1.25 - d / r)
        box((x + d * math.cos(a), y + d * math.sin(a), z - s * .35), (s, s * rr.uniform(.8, 1.1), s * rr.uniform(.8, 1.3)), halite(), rr.uniform(0, 90), rr.uniform(-22, 22), rr.uniform(-22, 22))


def sign_lines():
    at = on_floor(*FLOOR_SIGN)
    return [[at(a, b, 0) for a, b in line] for line in SIGNS[SIGN]]


def cave_floor(rock):
    """Skalna podłoga, a w niej wykuty rowkami znak, zalany krwią i obsypany solą."""
    xs, ys = np.arange(C[0] - RX - .15, C[0] + RX + .2, .032), np.arange(C[1] - RY - .1, C[1] + RY + .12, .032)
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    D = np.full(X.shape, 9.0)
    for line in sign_lines():
        for a, b in zip(line, line[1:]):
            dx, dy = b.x - a.x, b.y - a.y
            t = np.clip(((X - a.x) * dx + (Y - a.y) * dy) / max(dx * dx + dy * dy, 1e-9), 0, 1)
            D = np.minimum(D, np.hypot(X - a.x - t * dx, Y - a.y - t * dy))
    v, n = [], len(ys)
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            d = D[i, j]
            wild = smooth((d - .10) / .5)
            z = -.012 - .010 * abs(noise.noise(Vector((x * 6, y * 6, 1)))) - wild * .050 * (.5 + .5 * noise.noise(Vector((x * 1.4, y * 1.4, 4)))) - wild * .02 * abs(noise.noise(Vector((x * 3.5, y * 3.5, 9))))
            v.append((x, y, min(0, z) - .055 * smooth((.074 - d) / .040)))
    mesh(v, [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(xs) - 1) for j in range(n - 1)], rock, "skala", True)
    base = on_floor(*FLOOR_SIGN)
    paint(lambda a, b, o: base(a, b, o - .040), SIGN, .150, 71, flat((0.105, 0.002, 0.0015), .85, .25, .4), False)
    rr, sv, sf = random.Random(44), [], []
    for line in sign_lines():  # sól usypana wzdłuż rowków
        for a, b in zip(line, line[1:]):
            for _ in range(int((b - a).length * 150)):
                p, side = a.lerp(b, rr.random()), Vector((a.y - b.y, b.x - a.x, 0)).normalized()
                p = p + side * rr.choice((-1, 1)) * (.082 + abs(rr.gauss(0, .035)))
                if noise.noise(p * 1.9) < -.18:
                    continue
                r, t, k = rr.uniform(.006, .017), rr.uniform(0, 6.28), len(sv)
                sv += [(p.x + r * math.cos(t + q), p.y + r * math.sin(t + q), -.024) for q in (0, 2.1, 4.2)] + [(p.x, p.y, -.012 + r * .8)]
                sf += [(k, k + 1, k + 3), (k + 1, k + 2, k + 3), (k + 2, k, k + 3)]
    mesh(sv, sf, flat((0.62, 0.61, 0.58), .7, .1, .3), "sol")


def komora():
    """Komora w skale: znak na podłodze, a naprzeciw wejścia kamień z medalionem i krzyż z mięsa."""
    rock, wet = cave_rock(), cave_rock(.8)
    n, m = 330, 130
    v = [skin(360 * i / n, j / m * .995) for i in range(n) for j in range(m + 1)]
    f = []
    for i in range(n):
        for j in range(m):
            q = (i * (m + 1) + j, ((i + 1) % n) * (m + 1) + j, ((i + 1) % n) * (m + 1) + j + 1, i * (m + 1) + j + 1)
            c = sum((v[k] for k in q), Vector()) / 4
            if not (c.x < 4.2 and abs(c.y) < .80 and c.z < 2.24):
                f.append(q[::-1])
    mesh(v, f, rock, "komora", True)
    cave_floor(rock)
    jamb("y", 2.92, -.62, .62, 2.05, .74, 31)
    # skała zatrzymuje gracza na wysokości kolan i pasa
    round_ = []
    for i in range(64):
        a = 360 * i / 64
        r = min((skin(a, t) - Vector((*C, 0))).to_2d().length for t in (.02, .10, .20, .30, .40))
        x, y = C[0] + (r + .42) * math.cos(math.radians(a)), C[1] + (r + .42) * math.sin(math.radians(a))
        if not (x < 3.4 and abs(y) < 1.05):
            round_.append((x, y, .45))
    block(2.55, .64, 3.30, 1.6); block(2.55, -1.6, 3.30, -.64)
    rr = random.Random(8)
    for i in range(74):  # nacieki pod stropem
        a, t = rr.uniform(0, 360), rr.uniform(.60, .97)
        p, L = skin(a, t, -.04), rr.choice((.22, .35, .5, .8, 1.15)) * rr.uniform(.8, 1.2)
        if any((Vector((*q, 0)) - Vector((p.x, p.y, 0))).length < 1.25 for q in ((3.85, -2.85), (6.35, 2.0))):
            continue
        spike(p, L, .05 + .085 * L, i, wet)
    for i, (a, k, L, r) in enumerate(((38, .86, 1.25, .24), (47, .92, .7, .20), (62, .90, .5, .16), (100, .90, .85, .20), (112, .93, .45, .17), (140, .90, .65, .19), (-38, .88, 1.05, .23), (-52, .91, .55, .18), (-83, .91, .75, .20), (-28, .93, .5, .16))):
        x, y = C[0] + RX * k * math.cos(math.radians(a)), C[1] + RY * k * math.sin(math.radians(a))
        spike((x, y, -.05), L, r, 90 + i, wet, True); round_.append((x, y, r * .8))
    x, y = 8.75, -2.62  # kolumna: naciek z góry dorósł do tego z dołu
    spike((x, y, -.05), 2.5, .32, 131, wet, True); spike((x + .03, y, 3.9), 3.0, .34, 132, wet); round_.append((x, y, .33))
    for i in range(46):  # głazy i rumosz pod ścianami
        a = rr.uniform(-158, 158)
        s, k = rr.choice((.16, .22, .30, .48)) * rr.uniform(.8, 1.2), rr.uniform(.90, .985)
        if abs(a) < 20:
            continue
        x, y = C[0] + RX * k * math.cos(math.radians(a)), C[1] + RY * k * math.sin(math.radians(a))
        chunk((x, y, s * .22), (s * 1.2, s, s * .85), rock, i, (rr.uniform(-20, 20), rr.uniform(-20, 20), rr.uniform(0, 180)), s * .22, 4)
    crystals(5.55, 3.18, .10, .42, 1); crystals(9.55, 2.35, .12, .50, 2); crystals(7.4, -3.12, .08, .40, 3)
    puddle(8.55, 1.95, .62, 14)
    # znaki na skale, malowane krwią
    def on_rock(a0, z0, size):
        return lambda a, b, o: skin(a0 - math.degrees((a - .5) * size / 3.5), (z0 + b * size) * .55 / 2.4, .035 + o)
    for k, (a, z, size, sign, w) in enumerate(((66, .80, 1.0, "oko", .07), (118, .95, .9, "dol", .07), (24, 1.0, .85, "wir", .06), (-64, .95, 1.0, "oko", .07), (-28, .85, .95, "drabina", .06))):
        paint(on_rock(a, z, size), sign, w, 30 + k)
    # świece: przy dwóch medalionach znaku, wzdłuż kręgu i na półkach skalnych
    at = on_floor(*FLOOR_SIGN)
    spots = [at(a, b, -.02) for a, b in ((.05, .34), (.13, .23), (.95, .34), (.87, .23), (.10, .54), (.90, .54), (.10, .76), (.90, .76), (.36, .93), (.64, .93), (.31, .19), (.69, .19))]
    for s in 0, 2:  # 2: medalion już zabrany, ale świece jeszcze się palą
        for i, p in enumerate(spots):
            q = [p, p + Vector((.10, .05, 0)), p + Vector((.02, .12, 0))][:3 if i % 3 else 2]
            tagged(s, flames, q, 3.2, i, 2)
        for i, (a, w) in enumerate(((78, 5.5), (128, 5), (-45, 5.5), (-100, 4.5), (16, 4))):
            b = skin(a, .0, .50)
            tagged(s, flames, [(b.x, b.y, -.03), (b.x + .09, b.y + .05, -.03), (b.x - .05, b.y + .08, -.03), (b.x + .03, b.y - .09, -.03)], w, 60 + i, 3)
    blood(9.55, .15, .55, 3, -.004); smear((7.6, .1), (9.1, .1), .36, 2)
    # krzyż z mięsa, taki jak na wyspie, ale głową w dół
    X = 10.27
    wd = timber((0.075, 0.042, 0.022), "z")
    beam((X, 0, -.1), (X, 0, 2.85), .18, wd); beam((X, -.95, .98), (X, .95, .98), .16, wd)
    growth([(X - .06, .06 * math.sin(i * 1.9), .15 + i * .19, .17 + .05 * math.sin(i * 1.3)) for i in range(15)] + [(X - .06, -.88 + i * .176, .98 + .04 * math.sin(i * 2), .145 + .035 * math.cos(i)) for i in range(11)]
           + [(X - .5 * k * abs(math.cos(a)), math.sin(a) * (.35 + .95 * k), .07 * (1 - k), .15 * (1.1 - k)) for a in (-1.5, -.9, -.35, .35, .9, 1.5) for k in (0, .2, .4, .6, .8)])
    # ołtarz: trzy głazy, z których ktoś zrobił stół
    chunk((9.53, 0, .05), (.86, 1.20, .26), rock, 5, (0, 0, 4), .018); chunk((9.52, .02, .48), (.52, .78, .80), rock, 6, (0, 0, -3), .030); chunk((9.52, 0, .885), (.74, 1.12, .15), rock, 7, (0, 0, 1), .012)
    block(9.10, -.62, 10.5, .62); block(9.97, -1.15, 10.5, 1.15)
    lathe((9.52, 0, .955), [(.19, 0), (.21, .025), (.17, .03)], IRON(), 24); heap((9.52, 0, .970), .155, .055, kit.salt(), 4, 1.0)
    tagged(0, medal, (9.48, 0, 1.070), 62, whole=True)
    for s in 0, 2:
        tagged(s, flames, [(9.29, -.42, .95), (9.35, -.30, .95), (9.31, .36, .95), (9.41, .44, .95), (9.73, -.42, .95), (9.75, .40, .95)], 6.5, 40, 6)
    lamp((7.8, .9, 3.6), COLD, 30, .4)  # szczelina gdzieś w stropie
    red = lamp((9.55, .2, 2.4), (1.0, 0.13, 0.05), 9, .5, export=False); red["stan"] = 1
    far = lamp((3.5, 0, 1.9), (0.35, 0.45, 0.8), 4, .5, export=False); far["stan"] = 1
    return round_


# ------------------------------------------------------------------ korytarz ---
PALE = lambda: flat((0.30, 0.235, 0.17), .32, .35, .45)


def limb_up(x, y, z, a, what):
    """Dłoń albo stopa wystająca z solanki, przechylona w stronę a (stopnie)."""
    d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    s = Vector((-d.y, d.x, 0))
    up = Vector((0, 0, 1))
    o, balls = Vector((x, y, z)) - d * .05, []
    if what == "hand":
        for i in range(8):
            balls.append((*(o + d * .012 * i + up * (-.05 + .028 * i)), .036 - .0012 * i))
        palm = o + d * .10 + up * .19
        for i in range(3):
            for k in (-1, 0, 1):
                balls.append((*(palm + s * k * .022 + up * .022 * i), .023))
        for k, L in ((-1.5, .060), (-.5, .085), (.5, .080), (1.5, .055)):
            for i in range(6):
                t = i / 5
                balls.append((*(palm + s * k * (.021 + .013 * t) + up * (.05 + L * t * (1 - .35 * t)) + d * (.055 * t * t)), .0125))
        for i in range(5):
            balls.append((*(palm + s * (.035 + .009 * i) + up * (.010 * i) + d * .008 * i), .0125))
    elif what == "foot":
        for i in range(8):
            balls.append((*(o + up * (-.05 + .026 * i)), .042 - .001 * i))
        for i in range(8):
            t = i / 7
            balls.append((*(o + up * (.155 + .05 * t) + d * (.19 * t)), .040 - .010 * t))
        for k in range(5):
            balls.append((*(o + up * .21 + d * .205 + s * (k - 2) * .017), .013))
    else:  # czubek głowy: czoło, oczodoły i nos nad wodą
        c = o + d * .05
        return growth([(*(c + up * .02), .105), (*(c + d * .03 + up * .0), .095), (*(c + d * .105 + up * .005), .018), (*(c + d * .095 + s * .035 + up * .038), .026), (*(c + d * .095 - s * .035 + up * .038), .026)], .020, .45, PALE())
    o = Vector((x, y, z))  # trochę większe niż w naturze, bo tło ma tylko 320 na 240 punktów
    growth([(*(o + (Vector(b[:3]) - o) * 1.4), b[3] * 1.4) for b in balls], .014, .5, PALE())


def open_barrel(x, y, r=.34, h=.92, parts=()):
    """Beczka bez wieka, pełna mętnej solanki."""
    kit.barrel(x, y, 0, r, h)
    sweep([(x + r * .79 * math.cos(2 * math.pi * i / 22), y + r * .79 * math.sin(2 * math.pi * i / 22), h + .012) for i in range(22)], .040, .045, planks((0.10, 0.058, 0.032), .1, "z"), closed=True)
    lathe((x, y, h + .006), [(r * .77, 0), (.001, .0005)], flat((0.060, 0.034, 0.012), .035, .03, .6), 24)
    for a, dx, dy, what in parts:
        limb_up(x + dx, y + dy, h, a, what)
    block(x - r, y - r, x + r, y + r)


def podziemia():
    houses.SOLID.clear()
    X0, X1 = -8.4, 2.6             # korytarz
    B = (-3.3, 1.38, 1.9, 5.7)     # pokój z beczkami
    core, high = mortar(), 3.05
    hall, room = Vault(0, 1.10, 1.95, .75), Vault((B[1] + B[3]) / 2, (B[3] - B[1]) / 2, 1.95, .95)
    hole = (-5.15, -.95, -4.05, .10)
    # rdzeń murów, który widać tylko w spoinach i tam, gdzie wypadły cegły
    wall(X0 - 1, 1.10, X1, 1.38, high, core, [(-1.15, -.05, 1.90)]); wall(X0 - 1, -1.38, X1, -1.10, high, core)
    wall(X1, -4.2, 2.88, 4.2, high, core, [(-.62, .62, 2.05)])
    for q in ((B[0] - .28, B[1], B[0], B[3] + .28), (B[2], B[1], B[2] + .28, B[3] + .28), (B[0], B[3], B[2], B[3] + .28)):
        wall(*q, high, core)
    bx(X0 - 1.1, -1.4, 0, X0 - .4, 1.4, high, core)
    for q in ((X0 - 1, -1.4, X1 + .45, 1.4), (B[0] - .3, 1.05, B[2] + .3, B[3] + .3)):
        bx(q[0], q[1], -.2, q[2], q[3], -.045, core)
    # cegły: ściany, podłogi i sklepienia
    s = hall.spring + .06
    masonry(face("N", -1.10, X0), X1 - X0, s, gaps=[(4.75, 1.05, .30), (9.6, .55, .24), (7.3, 1.75, .14)], seed=1)
    masonry(face("S", 1.10, X0), X1 - X0, s, [(-1.15 - X0, 0, -.05 - X0, 1.95)], [(5.0, 1.35, .22), (10.1, 1.3, .30), (3.1, .7, .2)], seed=2)
    masonry(face("W", X1, -1.10), 2.20, 2.75, [(.48, 0, 1.72, 2.12)], seed=3)
    masonry(face("N", B[1], B[0]), B[2] - B[0], s, [(-1.15 - B[0], 0, -.05 - B[0], 1.95)], [(4.6, 1.25, .2)], seed=4)
    masonry(face("S", B[3], B[0]), B[2] - B[0], s, gaps=[(1.9, 1.45, .28), (4.3, 1.5, .2)], seed=5)
    masonry(face("E", B[0], B[1]), B[3] - B[1], 2.92, gaps=[(2.6, 1.75, .32), (.9, .8, .18)], seed=6)
    masonry(face("W", B[2], B[1]), B[3] - B[1], 2.92, gaps=[(3.2, 1.9, .24)], seed=7)
    slab = old_brick((0.120, 0.118, 0.112), .15)
    masonry(ground(X0 - .2, -1.12), X1 - X0 + .55, 2.24, seed=8, size=(.66, .37), mat=slab, level=True)
    masonry(ground(B[0], 1.12), B[2] - B[0], B[3] - 1.12, seed=9, size=(.66, .37), mat=slab, level=True)
    hall.build(X0 - .5, X1 + .02, hole, [(2.3, 1.3, .25), (8.0, 2.1, .30)], 10)
    room.build(B[0] - .02, B[2] + .02, None, [(3.4, 2.5, .34), (1.2, 4.1, .24)], 11)
    # szyb, którym schodzi się z kościoła
    shaft = kit.stone(STONE, .8, False)
    for y0, y1 in ((hole[1] - .1, hole[1]), (hole[3], hole[3] + .1)):
        bx(hole[0] - .1, y0, hall.z((y0 + y1) / 2) + .02, hole[2] + .1, y1, 3.95, shaft)
    for i in range(7):
        a, b = (hole[1] + (hole[3] - hole[1]) * k / 7 for k in (i, i + 1))
        for x in (hole[0] - .1, hole[2]):
            bx(x, a, hall.z((a + b) / 2) + .02, x + .1, b, 3.95, shaft)
    bx(hole[0], hole[1], 3.85, hole[2], hole[3], 3.95, flat((0.01, 0.01, 0.01)))
    lamp((-4.6, -.45, 3.35), (1.0, 0.70, 0.42), 22, .25)  # blask świec z kościoła
    rib(hall, -2.35, seed=1); rib(hall, .75, seed=2)
    jamb("x", 1.24, -1.15, -.05, 1.90, .42, 21)
    ladder(-4.60, -.25, (0, -.62), 3.6); block(-4.95, -1.2, -4.25, -.30)
    # cegły, które wypadły ze ścian i ze stropu
    rr = random.Random(77)
    for x, y, n in ((-2.95, -.82, 5), (-3.4, .82, 4), (1.75, .78, 5), (1.2, -.82, 4), (-.35, .15, 3), (.1, 3.7, 3), (-2.2, 2.45, 4), (1.45, 4.75, 3)):
        for i in range(n):
            k = rr.choice((1, 1, .55, .35))
            q = (x + rr.uniform(-.34, .34), y + rr.uniform(-.16, .16))
            if y > 1.1 or abs(q[1]) < 1.0:
                chunk((*q, .055 * k + .02), (.40 * k + .06, .20 * k + .04, .15 * k), None, rr.randint(0, 99), (rr.uniform(-9, 9), rr.uniform(-9, 9), rr.uniform(0, 180)), .025, 4)
    st = old_brick()

    # zawał od strony kopalni: głazy, połamane stemple i sól, która wysypała się ze stropu
    rr, salt_ = random.Random(21), rock_salt()
    for i in range(95):
        k = rr.random()
        x, y = -6.55 - 1.9 * k, rr.uniform(-1.0, 1.0)
        z, s = max(0, (k * 2.7 - .15) * rr.uniform(.75, 1.05)), rr.uniform(.26, .60)
        chunk((x, y, z), (s, s * rr.uniform(.6, 1.1), s * rr.uniform(.5, .9)), st if i % 3 else salt_, i, (rr.uniform(-35, 35), rr.uniform(-35, 35), rr.uniform(0, 180)), s * .12, 4)
    heap((-7.75, 0, 0), 1.35, 2.0, salt_, 5, .9); heap((-6.35, .55, 0), .55, .26, kit.salt(), 7, .8); heap((-6.55, -.45, 0), .50, .22, kit.salt(), 9, .8)
    for a, b in (((-6.1, -.75, .02), (-7.5, .1, 1.7)), ((-6.35, .95, .0), (-6.9, .35, 1.9)), ((-6.7, -.9, 1.35), (-6.5, .85, 1.02))):
        beam(a, b, .17, timber((0.105, 0.066, 0.038), "z"))
    helmet = lathe((0, 0, 0), [(.17, 0), (.15, .012), (.14, .05), (.10, .12), (.03, .15)], metal((0.36, 0.25, 0.05), .62, .5), 16)
    helmet.matrix_world = Matrix.Translation((-5.75, .62, .03)) @ Matrix.Rotation(math.radians(24), 4, "X")
    block(X0 - 2, -1.4, -6.15, 1.4)
    # lampa naftowa pozostawiona przy drabinie i świeca przy przejściu
    lathe((-3.55, -.92, 0), [(.10, 0), (.11, .02), (.06, .05), (.06, .16), (.09, .18), (.02, .24)], BRASS(), 12)
    lathe((-3.55, -.92, .055), [(.055, 0), (.055, .11)], kit.glow((1.0, 0.60, 0.22), 9.0), 12).visible_shadow = False
    lamp((-3.55, -.74, .50), LAMP, 10, .06)
    candles([(1.95, .92, 0), (2.08, .84, 0), (2.02, .98, 0), (2.2, .95, 0)], 8, 3, 2)
    candles([(-1.38, .90, 0), (-1.50, .97, 0), (-1.42, 1.0, 0)], 4.5, 13, 2); candles([(.18, .92, 0), (.30, .98, 0), (.22, 1.0, 0)], 4.5, 14, 2)  # po obu stronach przejścia do beczek
    lamp((-.60, 1.30, 1.55), LAMP, 9, .15); lamp((.75, 2.35, 2.0), LAMP, 14, .2)  # druga świeci na półkę, którą widać z korytarza
    puddle(1.3, .3, .35, 5)
    smear((-2.4, .1), (-.75, .95), .34, 4); smear((-.75, .95), (-.6, 2.4), .34, 6); smear((-.2, -.05), (2.5, .05), .22, 11)
    S, N = Face("N", -1.10), Face("S", 1.10)
    over = lambda f, u, z, size: (lambda a, b, o: on_wall(f, u, z, size)(a, b, o + .052))  # na licu cegieł
    paint(over(S, .15, 1.0, .62), "dol", .040, 2); paint(over(N, 1.25, .95, .60), "kreski", .050, 5)

    # beczki: część zamknięta, z trzech ktoś zdjął wieka
    for x, y in ((-2.90, 5.28), (-2.12, 5.32), (-2.92, 4.50), (-.45, 5.33), (.38, 5.30), (1.50, 5.28)):
        kit.barrel(x, y, 0, .34, .92); block(x - .34, y - .34, x + .34, y + .34)
        lathe((x, y, .92), [(.285, 0), (.285, .012), (.01, .013)], planks((0.13, 0.076, 0.041), .09, "x"), 14)
    kit.barrel(-2.50, 4.95, .93, .30, .82); kit.barrel(-.04, 5.32, .93, .30, .82)
    kit.barrel(1.42, 4.35, 0, .32, .92, 72); block(1.0, 3.85, 1.9, 4.85)
    open_barrel(-1.28, 5.22, parts=((-80, -.02, -.02, "foot"),)); open_barrel(-2.88, 3.62, parts=((-20, .0, .0, "head"),)); open_barrel(-2.80, 2.72, parts=((-60, .07, .06, "hand"), (15, -.09, -.08, "hand")))
    for (x, y, a) in ((-1.95, 4.42, 12), (-.55, 4.62, -20)):  # wieka na podłodze
        o = lathe((0, 0, 0), [(.285, 0), (.285, .03), (.01, .031)], planks((0.13, 0.076, 0.041), .09, "x"), 14)
        o.matrix_world = Matrix.Translation((x, y, .004)) @ Matrix.Rotation(math.radians(a), 4, "Z")
    puddle(.95, 4.0, .60, 8, (0.045, 0.026, 0.010)); puddle(-2.1, 3.3, .45, 3, (0.045, 0.026, 0.010))
    E = Face("W", B[2] - .05)
    for z in (.95, 1.45):  # półka ze słojami
        E.box(1.95, 3.55, 0, .30, z, z + .04, timber(OAK, "y"))
        for u in (2.08, 3.42):
            E.box(u - .02, u + .02, 0, .26, z - .16, z, timber(DARK, "z"))
        for i in range(7):
            jar(*E.p(2.10 + i * .21, .15, z + .04), .075, .20 + .04 * (i % 3), flat(((0.24, 0.10, 0.07), (0.30, 0.22, 0.13), (0.16, 0.03, 0.02))[i % 3], .3, .5, .7))
    placed(B[2] - .40, 2.72, -90, table_set, 1.5, .62, .82); block(1.15, 1.9, B[2], 3.55)
    bx(1.24, 2.35, .82, 1.80, 3.10, .826, flat((0.075, 0.008, 0.006), .2, .1, .5))
    ir = metal((0.20, 0.19, 0.18), .55, .35)
    beam((1.45, 2.40, .835), (1.55, 2.95, .835), .012, ir, .05); beam((1.55, 2.95, .84), (1.58, 3.10, .84), .035, timber(OAK, "y"), .03); beam((1.30, 2.75, .835), (1.36, 3.05, .835), .008, ir, .035)
    for i in range(3):
        kit.sack(-.9 + .52 * i, 1.72 + .02 * i, 0, 80 + 20 * i) if i else kit.sack(-2.5, 1.85, 0, 20)
    block(.0, 1.38, .85, 2.05); block(-2.95, 1.38, -2.05, 2.2)
    hanging_lamp(-.55, 3.55, 1.90, 2.9, 44); blood(-.6, 3.1, .42, 6); blood(1.0, 2.4, .25, 9)
    for i, x in enumerate((-1.9, -1.2, .6)):  # haki w stropie
        rod((x, 4.2 - .2 * i, 2.85), (x, 4.2 - .2 * i, 2.05), .008, IRON(), 6); sweep([(x, 4.2 - .2 * i, 2.05), (x, 4.24 - .2 * i, 1.97), (x, 4.2 - .2 * i, 1.91), (x, 4.15 - .2 * i, 1.96)], .014, .014, IRON(), (1, 0, 0))

    round_ = komora()
    return dict(offset=(120, -220, 0), map=(870, 520), ambient=(0.020, 0.019, 0.019), fire=False, solid=list(houses.SOLID), round=round_, start=(-4.60, .42), occluders=[
        (X0 - 1, 1.10, -1.15, 1.38), (-.05, 1.10, X1, 1.38), (X1, -4.2, 3.0, -.62), (X1, .62, 3.0, 4.2)], cameras={
        "pod_drabina": cam((-1.55, .80, 2.10), (-5.20, -.35, .62), 58, (X0, -1.4, -2.7, 1.1), grow=.35),
        "pod_korytarz": cam(*KOR, (-2.7, -1.4, 3.5, 1.24)),
        "pod_beczki": cam((1.62, 1.60, 2.24), (-1.45, 4.35, .62), 66, (-1.45, 1.24, B[2], B[3])),
        "pod_solanka": cam((-.75, 2.55, 2.02), (-2.70, 3.85, .80), 60, (B[0], 1.38, -1.45, B[3])),
        "pod_znaki": cam((3.85, -2.85, 3.10), (6.69, -0.01, 0.5), 75, (3.5, -4.2, 8.0, 4.2)),
        "pod_kamien": cam((6.35, 2.0, 2.40), (9.55, -.15, .95), 58, (8.0, -4.2, 11.4, 4.2)),
        "pod_kamien_po": dict(pos=(6.35, 2.0, 2.40), at=(9.55, -.15, .95), fov=58, zone=[], hold=[], stan=2),
        "pod_medalion": dict(pos=(8.50, -.38, 1.52), at=(9.55, .03, 1.04), fov=36, zone=[], hold=[]),
        "pod_ciemno": dict(pos=(3.85, -2.85, 3.10), at=(6.69, -.01, .5), fov=75, zone=[], hold=[], stan=1),
        # po zabraniu medalionu świece już się nie palą
        "pod_kamien_ciemno": dict(pos=(6.35, 2.0, 2.40), at=(9.55, -.15, .95), fov=58, zone=[], hold=[], stan=1),
        "pod_korytarz_ciemno": dict(pos=KOR[0], at=KOR[1], fov=KOR[2], zone=[], hold=[], stan=1)})


ROOMS = {"podziemia": podziemia}
