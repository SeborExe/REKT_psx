"""Jaskinia za kominkiem: kręty korytarz z żywego mięsa, a na jego końcu komora, w której leży pusta butelka.

Zasady jak w houses.py. Ściany to jedna siatka poprowadzona wzdłuż PATH: skin() mówi, gdzie na niej jest dany punkt,
więc żyły, hełmy i światła same trzymają się powierzchni. Ruch mięsa dodaje w grze shaders/background.gdshader.
Ujęcia stoją od strony wejścia: kto ucieka z komory, ten biegnie prosto w kamerę, a za nim widać, co go goni.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

import houses
import kit
from houses import cam, growth
from kit import flat, heap, lamp, lathe, material, mesh, metal

CLOSED, TORN = 1, 2     # stany: nie ma dziury, którą się weszło, i rozdarta ściana, z której wyszły wieprze
STEP, SIDES = .06, 84
BLOOD = (1.0, 0.16, 0.07)
CHAMBER = (8.0, -4.5)
BOTTLE = (9.05, -5.0)
TEARS = ((9.45, -2.05, 238), (10.62, -3.72, 200))  # gdzie pęka ściana: x, y i kierunek do środka komory w stopniach


def centreline():
    """Oś korytarza co STEP metrów: trzy proste i dwa zakręty."""
    pts = []
    line = lambda a, b: pts.extend((a[0] + (b[0] - a[0]) * i / 60, a[1] + (b[1] - a[1]) * i / 60) for i in range(60))
    arc = lambda c, r, a, b: pts.extend((c[0] + r * math.cos(math.radians(a + (b - a) * i / 60)), c[1] + r * math.sin(math.radians(a + (b - a) * i / 60))) for i in range(60))
    line((-9.6, 7.5), (6.5, 7.5)); arc((6.5, 4.5), 3.0, 90, -90)
    line((6.5, 1.5), (-6.0, 1.5)); arc((-6.0, -1.5), 3.0, 90, 270)
    line((-6.0, -4.5), (11.3, -4.5))
    p = np.array(pts + [(11.3, -4.5)])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = np.linspace(0, s[-1], round(s[-1] / STEP) + 1)
    p = np.stack([np.interp(at, s, p[:, k]) for k in (0, 1)], 1)
    k = np.ones(41) / 41
    q = np.stack([np.convolve(np.pad(p[:, i], 20, "edge"), k, "valid") for i in (0, 1)], 1)
    q[:, 1] += .22 * np.sin(at * .9) * np.clip(at / 3, 0, 1) * np.clip((at[-1] - 8 - at) / 3, 0, 1)  # nic, co żyje, nie jest proste
    return at, q


AT, PATH = centreline()
LONG = float(AT[-1])
WAY = np.gradient(PATH, axis=0)
WAY /= np.linalg.norm(WAY, axis=1, keepdims=True)


def section(s):
    """Połowa szerokości i wysokość korytarza w miejscu s. Na obu końcach się zamyka, a przed końcem rozszerza w komorę."""
    w = 1.36 + .14 * math.sin(s * .83 + 1) + .10 * math.sin(s * 1.9)
    h = 2.42 + .16 * math.sin(s * .61) + .10 * math.sin(s * 1.37 + 2)
    c = LONG - 3.25                                   # środek komory
    big = max(0.0, 1 - ((s - c) / 3.25) ** 2)
    neck = max(0.0, 1 - ((s - c + 4.0) / .9) ** 2)    # przed komorą korytarz się zwęża
    w, h = w - .16 * neck, h - .15 * neck
    if big > 0:
        w, h = max(w, 3.1 * big ** .5), max(h, 2.2 + 1.15 * big ** .6)
    if s > c:
        w, h = 3.1 * max(big, .0) ** .5, .7 + 2.65 * max(big, 0.0) ** .5
    if s < .9:
        k = math.sqrt(max(0.0, 1 - ((.9 - s) / .9) ** 2))
        w, h = w * (.1 + .9 * k), h * (.55 + .45 * k)
    return max(w, .02), h


def frame_at(s):
    i = min(max(s, 0), LONG) / STEP
    a = int(min(i, len(PATH) - 2))
    p, d = PATH[a] + (PATH[a + 1] - PATH[a]) * (i - a), WAY[a]
    return Vector((*p, 0)), Vector((*d, 0)), Vector((-d[1], d[0], 0))


def skin(s, a, inward=0.0):
    """Punkt ściany: s metrów od wejścia, pod kątem a (0: lewa ściana, 90: strop, 270: podłoga)."""
    p, d, left = frame_at(s)
    w, h = section(s)
    c, z = math.cos(math.radians(a)), math.sin(math.radians(a))
    e = .72 if z > 0 else .34                         # strop jest łukiem, a podłoga prawie płaska
    u, v = math.copysign(abs(c) ** .80, c) * w, h * (.42 + (.58 if z > 0 else .42) * math.copysign(abs(z) ** e, z))
    base = p + left * u + Vector((0, 0, v))
    into = (p + Vector((0, 0, h * .45)) - base).normalized()
    wall = min(1.0, max(0.0, (v - .03) / .35))
    if s > .8:                                        # pierścienie mięśni, jak w gardle, skośne i nierówne
        ring = s * 2 * math.pi / .62 + .8 * math.sin(math.radians(a) * 2 + s) + 1.6 * noise.noise(base * .8)
        base = base + into * (.17 * (1 - abs(math.sin(ring / 2))) ** 1.3) * wall
    lump = noise.noise(base * 1.3) * .20 + noise.noise(base * 3.1 + Vector((7, 1, 3))) * .085 + noise.noise(base * 7.3) * .028
    base = base + into * (lump * wall + .018 * noise.noise(base * 5) * (1 - wall))
    if wall < 1:
        base.z = max(-.03, min(base.z, .028)) if wall == 0 else base.z
    return base + into * inward


@material
def tissue(g):
    """Żywe mięso od środka: różowe fałdy, w zagłębieniach prawie czarne, z siatką żyłek i mokrym połyskiem."""
    pos = g.pos()
    fold = g.n("NewGeometry").outputs["Pointiness"]
    big, small, fine = g.noise(pos, 1.1, 5, .6), g.noise(g.scaled(pos, (1.0, 1.0, .55)), 6.5, 6, .65), g.noise(pos, 26, 4, .7)
    col = g.mix(g.step(g.math("ADD", g.math("MULTIPLY", big, .5), g.math("MULTIPLY", small, .5)), .36, .64), (0.105, 0.016, 0.018), (0.330, 0.090, 0.075))
    col = g.mix(g.step(small, .60, .74, 0, .75), col, (0.42, 0.21, 0.155))
    col = g.mix(g.step(g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(pos, 3.4, 7, .72), .5)), .020, .004, 0, .85), col, (0.045, 0.006, 0.020))
    col = g.mix(g.step(fold, .492, .455, 0, .92), col, (0.020, 0.002, 0.004))
    col = g.mix(g.step(fold, .515, .56, 0, .45), col, (0.46, 0.19, 0.15))
    g.out(col, g.step(fine, .35, .65, .16, .42), g.bump(g.math("ADD", g.math("MULTIPLY", small, 1.0), g.math("MULTIPLY", fine, .22)), .8, .035))
    g.n("OutputAOV", {"Value": 1.0}, aov_name="zywe")


@material
def mucosa(g):
    """Wnętrze gardzieli z kilkunastu centymetrów: włókna mięśni, marmurek tłuszczu, sine żyły, krew w zagłębieniach i śluz, który leży płatami."""
    pos = g.pos()
    fold = g.n("NewGeometry").outputs["Pointiness"]
    big, mid = g.noise(pos, 5.5, 5, .6), g.noise(pos, 19, 6, .65)
    fib = g.noise(g.scaled(pos, (1.0, .16, 1.0)), 95, 4, .6)
    col = g.mix(g.step(big, .36, .64), (0.170, 0.016, 0.018), (0.400, 0.064, 0.056))
    col = g.mix(g.step(fib, .42, .60, 0, .60), col, (0.110, 0.008, 0.012))
    col = g.mix(g.step(fold, .505, .56, 0, .70), col, (0.560, 0.190, 0.160))
    col = g.mix(g.step(g.math("ADD", g.math("MULTIPLY", mid, .6), g.math("MULTIPLY", big, .4)), .555, .595, 0, .70), col, (0.640, 0.400, 0.290))
    warp = g.n("VectorMath", {0: pos, 1: g.n("VectorMath", {0: g.n("TexNoise", {"Vector": pos, "Scale": 9.0}).outputs[1], 1: (.09, .09, .09)}, operation="MULTIPLY").outputs[0]}, operation="ADD").outputs[0]
    for size, wide, tone in ((6.0, .011, (0.085, 0.016, 0.050)), (15.0, .014, (0.130, 0.010, 0.022))):
        col = g.mix(g.step(g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(warp, size, 2, .5), .5)), wide, wide * .3, 0, .80), col, tone)
    col = g.mix(g.step(fold, .496, .455, 0, .96), col, (0.020, 0.001, 0.003))
    wet = g.step(g.noise(pos, 8.0, 3, .5), .41, .55)
    rough = g.math("ADD", g.math("MULTIPLY", wet, -.34), g.step(mid, .3, .7, .56, .70))
    bump = g.bump(g.math("ADD", g.math("MULTIPLY", fib, .80), g.math("MULTIPLY", mid, .8)), .50, .008)
    skin_ = g.n("BsdfPrincipled", {"Base Color": col, "Roughness": rough, "Normal": bump, "Subsurface Weight": .45, "Subsurface Radius": (1.0, .22, .12), "Subsurface Scale": .022, "Specular IOR Level": .42})
    g.t.links.new(skin_.outputs[0], g.n("OutputMaterial").inputs[0])
    g.n("OutputAOV", {"Value": 1.0}, aov_name="zywe")


def throat(c, rx, rz, view):
    """Gardziel w zbliżeniu, tylko do ujęcia view: patrzy się z niej na pokój, więc fałdy są drobne, nierówne i zachodzą na siebie. c: środek otworu."""
    before, rr = set(bpy.data.objects), random.Random(5)
    rings, seg, deep, v = 230, 460, 1.0, []

    def wall(a, t):
        """Promień względem otworu i przesunięcie w głąb. t: 0 na brzegu, 1 za kamerą."""
        p = Vector((2.1 * math.cos(a), 2.1 * math.sin(a), t * 4.2))
        w1, w2 = noise.noise(p * .9), noise.noise(p * 1.7 + Vector((9, 2, 4)))
        long_ = abs(math.sin(5.5 * a + 3.0 * w1 + 1.2 * w2 + 2.4 * t)) ** .78        # fałdy wzdłuż, z ostrą bruzdą między nimi
        ring = abs(math.sin(t * 15 + 2.2 * w2 + 1.4 * math.sin(2 * a + 1))) ** .75     # i poprzeczne pierścienie przełyku
        lip = max(0.0, 1 - t / .08)
        k = 1.17 + .55 * lip ** 1.7 - (.17 + .13 * w1) * long_ * (1 - .55 * lip) - (.10 + .08 * w2) * ring * min(1, t * 6)
        k -= .15 * noise.noise(p * 2.2) + .045 * noise.noise(p * 4.6) + .009 * noise.noise(p * 12.0)
        k = min(k + .05 * math.sin(2 * a + 1), 1.14 + .60 * max(0.0, 1 - t / .055))  # nie szerzej niż otwór w murze, bo przebijałyby cegły
        return k, .085 * math.sin(math.pi * min(1, lip * 1.05)) + .030 * w2 * lip

    def at(a, t, inward=0.0):
        k, out = wall(a, t)
        k -= inward
        return Vector((c.x + rx * k * math.cos(a) + .02 * t * t, c.y - deep * t + out, c.z + rz * k * math.sin(a) - .16 * t ** 1.8))
    for j in range(rings):
        v += [at(2 * math.pi * i / seg, j / (rings - 1)) for i in range(seg)]
    mesh(v, [(j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg) for j in range(rings - 1) for i in range(seg)], mucosa(), "gardziel_z_bliska", True)
    for i in range(16):                               # błoniaste ścięgna rozpięte nad bruzdami
        a, t, da, dt = rr.uniform(0, 6.28), rr.uniform(.10, .42), rr.choice((-1, 1)) * rr.uniform(.18, .42), rr.uniform(-.09, .09)
        p, q, r = at(a, t), at(a + da, t + dt), rr.uniform(.0028, .0060)
        strand([p.lerp(q, k / 14) + (Vector((c.x, 0, c.z)) - Vector((p.x, 0, p.z))) * .10 * math.sin(math.pi * k / 14) for k in range(15)], [r * (1.9 - 1.2 * math.sin(math.pi * k / 14)) for k in range(15)], mucosa(), 7)
    for i in range(9):                                # i nitki śluzu, które zwisają z góry
        a, t, drop = rr.uniform(.9, 2.3), rr.uniform(.03, .26), rr.uniform(.05, .15)
        p = at(a, t, -.01)
        strand([p - Vector((.010 * math.sin(k * .5 + i), 0, drop * k / 12)) for k in range(13)], [.0026 * (1 - .6 * k / 12) + (.0030 if k == 11 else 0) for k in range(13)], gristle(), 6)
    lamp((c.x - .30, c.y + .42, c.z + .42), (.78, .86, 1.0), .7, .16, export=False)      # chłodne światło z pokoju ślizga się po brzegu
    lamp((c.x + .13, c.y - .36, c.z + .16), (1.0, .60, .48), .50, .06, export=False)  # ciepłe z boku wydobywa fałdy
    lamp((c.x - .10, c.y - 1.15, c.z - .28), (1.0, .26, .17), 1.7, .10, True, export=False)  # i czerwień z głębi, zza kamery
    for o in set(bpy.data.objects) - before:
        o["tylko"] = view


@material
def gristle(g):
    """Blade żyły i ścięgna."""
    nz = g.noise(g.pos(), 9, 5, .7)
    g.out(g.mix(nz, (0.10, 0.018, 0.030), (0.30, 0.13, 0.10)), .22, g.bump(nz, .5, .01))


@material
def membrane(g, strength=1.0):
    """Cienka skóra, przez którą prześwituje coś jasnego."""
    vein = g.noise(g.pos(), 7, 8, .75)
    k = g.step(g.math("ABSOLUTE", g.math("SUBTRACT", vein, .5)), .0, .09, .06, 1.0)
    rim = g.n("Attribute", attribute_name="srodek").outputs["Fac"]
    g.out((0.26, 0.05, 0.04), .25, g.bump(vein, .4, .01), emit=(1.0, 0.20, 0.07), estr=g.math("MULTIPLY", g.math("MULTIPLY", k, rim), strength))
    g.n("OutputAOV", {"Value": 1.0}, aov_name="zywe")


def strand(pts, radii, mat, sides=7):
    """Miękki sznur przez podane punkty: żyła, ścięgno albo jelito."""
    v, f, n = [], [], len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(Vector((.13, .2, 1))).normalized()
        up = side.cross(d)
        v += [p + (side * math.cos(t) + up * math.sin(t)) * radii[i] for t in (2 * math.pi * k / sides for k in range(sides))]
    for i in range(n - 1):
        f += [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for k in range(sides)]
    return mesh(v, f, mat, "sznur", True)


def tagged(state, make, only=True):
    """only: widać to tylko w tym stanie, a w przeciwnym razie w każdym poza nim."""
    before = set(bpy.data.objects)
    make()
    for o in set(bpy.data.objects) - before:
        o["stan" if only else "bez"] = state


def pucker(c, n, r, depth, dark):
    """Mięsień wokół otworu w miejscu c, zwrócony w stronę n. dark: ile z promienia zajmuje czarny otwór, 0: zaciśnięty."""
    n = Vector(n).normalized()
    side = n.cross(Vector((0, 0, 1))).normalized()
    up = side.cross(n)
    rings, seg, v, f = 22, 96, [], []
    for j in range(rings):
        t = j / (rings - 1)                           # 0: w głębi, 1: na ścianie
        for i in range(seg):
            a = 2 * math.pi * i / seg
            fold = .5 + .5 * math.sin(a * 13 + 2.2 * math.sin(a * 3) + t * 1.5)
            q = r * (dark + (1.25 - dark) * t ** .85) * (1 + .10 * math.sin(3 * a + 1) * t)
            bulge = depth * math.sin(math.pi * min(1, t * 1.02)) ** .8 * (.72 + .42 * fold * (1 - .5 * t)) - (.55 if dark else .10) * (1 - t) ** 3 * r / .3
            v.append(Vector(c) + (side * math.cos(a) + up * math.sin(a)) * q * (1 - .10 * fold * (1 - t)) + n * (bulge - .10 * t ** 4 - .45 * max(0, t - .72) / .28 * t ** 3))
    for j in range(rings - 1):
        f += [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for i in range(seg)]
    mesh(v, f, tissue(), "zwieracz", True)
    if dark:
        k = Vector(c) - n * .16
        disc = [k + (side * math.cos(2 * math.pi * i / 24) + up * math.sin(2 * math.pi * i / 24)) * r * 1.1 for i in range(24)]
        mesh(disc, [tuple(range(24))], flat((0.001, 0.0005, 0.0005), 1.0, 0, 0), "czern")


def tear(x, y, a, h=1.95, w=.62):
    """Pionowe rozdarcie w ścianie, wysokie na człowieka: strzępy na brzegach i czerń w środku."""
    n = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    side, rr = Vector((-n.y, n.x, 0)), random.Random(int(x * 10))
    c = Vector((x, y, 0))
    rim = lambda t, k: side * k * w / 2 * math.sin(math.pi * min(1, max(0, t))) ** .55 * (1 + .14 * math.sin(9 * t + k)) + Vector((0, 0, .02 + h * t))
    n_ = 26
    v = [c + n * .07 + rim(i / n_, s) for i in range(n_ + 1) for s in (-1, 1)]
    mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n_)], flat((0.002, 0.0004, 0.0004), 1.0, 0, 0), "rozdarcie")
    balls = []
    for s in (-1, 1):
        for i in range(30):
            t = i / 29
            balls.append((*(c + n * (.05 + .03 * rr.random()) + rim(t, s) * 1.0 + side * s * .07), .085 + .045 * rr.random()))
    growth(balls, .035, mat=tissue())
    for i in range(9):                                # ścięgna, które jeszcze trzymają oba brzegi
        t = rr.uniform(.12, .92)
        p, q = c + n * .13 + rim(t, -1), c + n * .13 + rim(min(.97, max(.05, t + rr.uniform(-.14, .14))), 1)
        broken = i % 3 != 0
        end = p.lerp(q, rr.uniform(.25, .5)) - Vector((0, 0, rr.uniform(.05, .25))) if broken else q
        pts = [p.lerp(end, k / 8) - Vector((0, 0, .05 * math.sin(math.pi * k / 8))) for k in range(9)]
        strand(pts, [.022 * (1 - (.75 * k / 8 if broken else .45 * math.sin(math.pi * k / 8))) for k in range(9)], gristle())
    heap((*(c + n * .55).to_2d(), 0), .55, .035, flat((0.120, 0.004, 0.004), .10, .4, .3), int(x), .8)


def helmet(s, a, seed):
    """Górniczy hełm, który wrósł w ścianę."""
    p, q = skin(s, a), skin(s, a, .3)
    M = Matrix.Translation(p - (q - p).normalized() * .01) @ (q - p).to_track_quat("Z", "Y").to_matrix().to_4x4()
    tint = ((0.36, 0.25, 0.05), (0.30, 0.29, 0.26), (0.28, 0.08, 0.04))[seed % 3]
    for part in (lathe((0, 0, 0), [(.175, 0), (.15, .012), (.142, .05), (.105, .12), (.03, .152)], metal(tint, .60, .5), 18), lathe((0, -.125, .055), [(.035, 0), (.04, .03), (.03, .035)], metal((0.16, 0.15, 0.13), .5, .4), 12, (0, -1, .35))):
        part.matrix_world = M @ part.matrix_world
    rr = random.Random(seed)
    growth([(*(M @ Vector((.18 * math.cos(t), .18 * math.sin(t), .012 + .02 * rr.random()))), .04 + .03 * rr.random()) for t in (2 * math.pi * i / 16 for i in range(16))], .03, mat=tissue())


def green_bottle(x, y, rot, sunk=0.0, tilt=0.0):
    """Pusta butelka po whisky, leżąca albo na wpół zarośnięta."""
    a = math.radians(rot)
    glass = flat((0.030, 0.055, 0.018), .07, .05, .3)
    lathe((x, y, .045 - sunk), [(.036, 0), (.040, .012), (.040, .165), (.030, .195), (.014, .215), (.0135, .265), (.017, .268), (.017, .285), (.011, .286)], glass, 16, (math.cos(a), math.sin(a), tilt))


def jaskinia():
    houses.SOLID.clear()
    meat, sinew, rr = tissue(), gristle(), random.Random(307)
    n = len(AT)
    v = [skin(s, 360 * k / SIDES) for s in AT for k in range(SIDES)]
    f = [(i * SIDES + k, (i + 1) * SIDES + k, (i + 1) * SIDES + (k + 1) % SIDES, i * SIDES + (k + 1) % SIDES) for i in range(n - 1) for k in range(SIDES)]
    f += [tuple(range(SIDES)), tuple(range((n - 1) * SIDES, n * SIDES))[::-1]]
    mesh(v, f, meat, "gardziel", True)

    for i in range(120):                              # żyły pełzną po ścianach, raz grubsze, raz cieńsze
        s, a, thick = rr.uniform(1.2, LONG - 1.0), rr.uniform(-20, 200), rr.choice((.010, .014, .020, .034))
        ds, da, pts = rr.uniform(-.09, .09), rr.uniform(-5, 5), []
        for _ in range(rr.randint(14, 34)):
            pts.append(skin(s, a, thick * .25))
            ds, da = ds * .9 + rr.uniform(-.035, .035), da * .85 + rr.uniform(-2.4, 2.4)
            s, a = min(max(s + ds, 1.0), LONG - .6), min(max(a + da, -28), 208)
        strand(pts, [thick * (1 - .8 * abs(2 * k / (len(pts) - 1) - 1) ** 2.5) for k in range(len(pts))], sinew if thick < .03 else meat)
    for i in range(34):                               # ścięgna od ściany do stropu
        s, side = rr.uniform(2.5, LONG - 1.5), rr.choice((-1, 1))
        p, q = skin(s, 90 - side * rr.uniform(66, 88)), skin(s + rr.uniform(-.35, .35), 90 - side * rr.uniform(22, 44))
        sag = [p.lerp(q, k / 9) + Vector((0, 0, -.03 * math.sin(math.pi * k / 9))) for k in range(10)]
        strand(sag, [.040 - .024 * math.sin(math.pi * k / 9) for k in range(10)], meat)
    blobs = []
    for i in range(110):                              # guzy i pęcherze przy ziemi i na stropie
        s, a, r = rr.uniform(1.0, LONG - .8), rr.choice((rr.uniform(-22, 6), rr.uniform(174, 202), rr.uniform(40, 140))), rr.uniform(.06, .17)
        blobs.append((*skin(s, a, r * .15), r))
    for part in range(0, len(blobs), 22):
        growth(blobs[part:part + 22], .04, mat=tissue())
    for i, a in enumerate((-128, -100, -72, -44, -16, 8, 62, 92, 118)):  # żebra komory schodzą się pod stropem
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        rib = []
        for k in range(26):
            t = k / 25
            out = 1 - .93 * max(0, (t - .42) / .58) ** 1.9
            rib.append((CHAMBER[0] + 3.02 * c * out, CHAMBER[1] + 2.92 * s_ * out, 3.05 * min(1, t * 1.35) ** .8 + .05 * math.sin(k + i), .24 - .11 * t + .03 * math.sin(k * 1.7 + i)))
        growth(rib, .05, mat=tissue())
    for i in range(11):                               # coś zwisa ze stropu
        a, q = rr.uniform(0, 6.28), rr.uniform(.4, 2.0)
        top, L = Vector((CHAMBER[0] + q * math.cos(a), CHAMBER[1] + q * math.sin(a), 3.1 - .12 * q)), rr.uniform(.45, 1.0)
        strand([top - Vector((.03 * math.sin(k + i), .03 * math.cos(k * 1.3 + i), L * k / 8)) for k in range(9)], [.034 * (1 - k / 11) + (.026 if k == 8 else 0) for k in range(9)], meat if i % 2 else sinew)
    sick = flat((0.33, 0.20, 0.10), .16, .5, .4)
    for i in range(70):                               # ropne krosty, po kilka obok siebie
        s, a = rr.uniform(1.0, LONG - .8), rr.uniform(0, 180)
        for _ in range(rr.randint(2, 5)):
            p = skin(s + rr.uniform(-.09, .09), a + rr.uniform(-5, 5), -.004)
            r = rr.uniform(.010, .028)
            lathe(p, [(r * math.sin(t), -r * math.cos(t)) for t in (.2, .7, 1.2, 1.7, 2.2, 2.7, 3.0)], sick, 9)

    # coś świeci pod skórą w rytmie serca, tym mocniej, im bliżej komory
    glowing = [(2.6, 168), (7.6, 14), (12.4, 160), (17.6, 152), (22.4, 30), (27.6, 160), (32.6, 18), (37.8, 164), (42.6, 156), (47.4, 20), (52.2, 164), (LONG - 5.0, 24), (LONG - 2.2, 158), (LONG - 1.6, 40)]
    for i, (s, a) in enumerate(glowing):
        k, r = s / LONG, .20 + .10 * (i % 3) / 2
        disc, seg = [], 26
        for j in range(7):
            t = j / 6
            disc += [skin(s + r * t * math.cos(b) * (1 + .15 * math.sin(3 * b)), a + math.degrees(r * t * math.sin(b) / section(s)[0]), .035 * (1 - t * t) + .003) for b in (2 * math.pi * m / seg for m in range(seg))]
        q = mesh(disc, [(j * seg + m, j * seg + (m + 1) % seg, (j + 1) * seg + (m + 1) % seg, (j + 1) * seg + m) for j in range(6) for m in range(seg)], membrane(.55 + .45 * k), "blona", True)
        q.data.attributes.new("srodek", "FLOAT", "POINT").data.foreach_set("value", [max(0, 1 - (j / 6) ** 2) ** 1.5 for j in range(7) for _ in range(seg)])
        q.lightgroup, q.visible_shadow = "flicker", False
        p = skin(s, a, .42)
        lamp(tuple(p), BLOOD, 4.5 + 4 * k, .22, True)
        if s < LONG - 6:                              # blade światło bez źródła, w środkowym korytarzu chorobliwie żółte
            lamp(tuple(skin(s + 1.9, 180 - a, .6)), (1.0, 0.80, 0.50) if 20 < s < 45 else (1.0, 0.74, 0.66), 4.6, .35)
    lamp((-7.9, 8.2, 1.9), (1.0, 0.72, 0.62), 3.0, .3); lamp((7.2, -5.6, 2.1), (1.0, 0.72, 0.62), 5.5, .4); lamp((9.6, -4.0, 2.5), (1.0, 0.50, 0.38), 6.0, .4)
    for l in kit.LIGHTS:
        l["ukryte"] = True                            # bez poświaty wokół, bo w powietrzu nic nie wisi

    for i, (s, a) in enumerate(((10.2, 8), (19.4, 172), (30.4, 176), (41.0, 4), (50.6, 10))):  # pięciu z komory 307 nie wróciło
        helmet(s, a, i)
    for x, y, r, k in ((-1.2, -3.75, 40, .02), (1.9, -5.35, 200, .03), (4.4, -3.8, 120, .015), (6.9, -6.4, 15, .02), (7.4, -2.6, 260, .03), (8.6, -6.75, 80, .02), (10.1, -6.2, 150, .025), (6.3, -5.9, 310, .035)):
        green_bottle(x, y, r, k, .06 * (r % 3 - 1))
        growth([(x + .05 * math.cos(t + r), y + .05 * math.sin(t + r), .0, .045) for t in range(0, 6, 2)], .03, mat=tissue())

    hole = Vector((-8.98, 7.5, 1.40))
    for state, only in ((CLOSED, False), (CLOSED, True)):
        tagged(state, lambda: pucker(hole, (1, 0, -.06), .42, .16, .0 if only else .62), only)
    for i in range(11):                               # wokół dziury fałdy rozchodzą się po całej ścianie
        a, ray, far, bow = 2 * math.pi * (i + rr.uniform(-.3, .3)) / 11, [], rr.uniform(.55, 1.25), rr.uniform(-.9, .9)
        for k in range(16):
            t = k / 15
            q, b = .40 + far * t, a + bow * t * t
            ray.append((-9.30 + .10 * t * t, 7.5 + q * math.cos(b) * 1.15 + .04 * math.sin(k * .8 + i), 1.40 + q * math.sin(b) + .03 * math.cos(k * .7 + i), .19 - .11 * t))
        growth([b for b in ray if b[2] > .05], .04, mat=tissue())
    for t in TEARS:
        tagged(TORN, lambda: tear(*t))

    round_ = []
    for s in np.arange(.35, LONG, .22):               # ściany dla gracza: gęste rzędy walców po obu stronach
        p, d, left = frame_at(float(s))
        w = section(float(s))[0]
        for side in (-1, 1):
            c = p + left * side * (w - .30 + .5)
            round_.append((round(c.x, 3), round(c.y, 3), .5))
    round_ += [(-10.1, 7.5 + k, .5) for k in (-.6, -.2, .2, .6)] + [(CHAMBER[0] + 3.55 * math.cos(math.radians(a)), CHAMBER[1] + 3.35 * math.sin(math.radians(a)), .5) for a in range(-70, 71, 7)]
    def eye(s_, side=0.0, z=1.96):                   # side: od -1 (prawa ściana) do 1 (lewa)
        p, d, left = frame_at(s_)
        return tuple(p + left * side * (section(s_)[0] - .55) + Vector((0, 0, z)))
    look = lambda s0, s1, zone, fov=60, side=0.0, to=0.0, z=.62, h=1.96: cam(eye(s0, side, h), eye(s1, to, z), fov, zone, grow=.35)
    special = lambda pos, at, fov, **k: dict(pos=pos, at=at, fov=fov, zone=[], hold=[], **k)
    chamber = (eye(LONG - 5.75, .35, 2.02), (10.26, -4.60, .5), 76)
    wall, bottle = (eye(4.3, -.2, 1.40), (-9.3, 7.52, .86), 58), ((7.35, -5.75, 1.42), (9.7, -3.75, 1.12), 50)
    glow = [((-6.4, 6.7, 2.1), (1.0, .55, .45), 16)]  # żeby było widać, kto wypada z dziury
    near = [((7.6, -4.6, 2.1), (1.0, .66, .52), 15), ((10.6, -5.3, 2.3), (1.0, .28, .20), 16)]
    return dict(offset=(0, -290, 0), map=(638, 742), ambient=(0.030, 0.011, 0.010), fire=False, pulse=True, solid=[], round=round_, start=(-8.35, 7.5), day=False,
                fog=dict(color=(0.050, 0.010, 0.008), start=5.0, density=.050), occluders=[(-7.5, 3.35, 5.6, 5.55), (-4.9, -2.55, 6.6, -.45), (6.2, 3.9, 7.4, 5.1), (-6.9, -2.1, -5.7, -.9), (-12, 9.3, 12, 11), (10.9, -1, 12, 9.3), (-12, -11, 6, -6.6), (-12, -6, -10.6, 6)], cameras={
        "jaskinia_wejscie": cam((-1.0, 7.4, 1.96), (-5.99, 7.5, .5), 62, (-11, 5.4, -2.6, 9.8), grow=.35),
        "jaskinia_prosta": look(6.4, 13.0, (-2.6, 5.4, 4.6, 9.8), 58, .5),
        "jaskinia_luk": look(14.6, 20.0, (4.6, 4.6, 11, 9.8), 64, .8, -.3),
        "jaskinia_gardlo": look(20.6, 25.8, (5.4, -.8, 11, 4.6), 64, .8, -.3),
        "jaskinia_srodek": look(24.9, 32.0, (-.4, -.6, 5.4, 3.6), 58, .4),
        "jaskinia_dlugi": look(30.6, 37.5, (-5.6, -.6, -.4, 3.6), 58, -.5),
        "jaskinia_skret": look(36.6, 42.2, (-11, -1.6, -5.6, 3.6), 64, -.8, .3),
        "jaskinia_dol": cam(eye(42.4, -.8, 1.96), (-7.25, -3.82, .5), 66, (-11, -7, -5.0, -1.6), grow=.35),
        "jaskinia_niska": look(47.2, 54.0, (-5.0, -6.6, .4, -2.4), 58, .5),
        "jaskinia_prog": look(52.6, 59.5, (.4, -8.4, 7.1, -1.4), 58, -.4),
        "jaskinia_komora": cam(*chamber, (7.1, -9, 12, -.5), grow=.35),
        "jaskinia_komora_po": dict(cam(*chamber), stan=TORN),
        "jaskinia_dziura": special(*wall, fill=glow), "jaskinia_sciana": special(*wall, stan=CLOSED, fill=glow),
        "jaskinia_krzyk": special(eye(1.0, -.45, 1.30), eye(6.0, 0, 1.12), 54, stan=CLOSED, fill=[((-7.7, 8.2, 2.0), (1.0, .62, .50), 12), ((-4.4, 6.5, 2.2), (1.0, .30, .22), 20)]),
        "jaskinia_butelka": special(*bottle, fill=near), "jaskinia_rozdarta": special(*bottle, stan=TORN, fill=near)})


ROOMS = {"jaskinia": jaskinia}
