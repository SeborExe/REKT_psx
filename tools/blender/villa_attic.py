"""Wielka willa (17), strych pod głównym dachem: skład mebli z klapą, suszarnia i kąt córki z domkiem dla lalek.

Współrzędne jak w villa.py i villa_upper.py, podłoga strychu jest na wysokości 0. Kalenica biegnie wzdłuż x, a chodzić da się tylko w środkowym pasie.
"""
import math
import random

from mathutils import Vector

import houses
import kit
import rooms
from houses import BRASS, blood, block, cabinet, cam, candles, hanging_lamp, paper, placed, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, soft
from villa import WALLS, discard, prefab, shrouded, stamp, tall_window
from villa_rooms import OFF, begin, room
from villa_upper import at, moved, teddy, toy_blocks

DOMEK = 1       # stan, w którym lalki stoją na swoich miejscach i mięso z domku zniknęło
OBRAZY = 2      # stan, w którym portrety leżą przewrócone
X0, X1, Y0, Y1, YM, TOP = -24.6, 16.3, 4.4, 21.5, 12.95, 6.1
WEST, EAST = -13.1, 4.9          # przepierzenia z desek
GATE = (11.2, 13.0)              # przejścia w nich
HATCH = (-9.1, 16.25)            # dokładnie nad klapą w korytarzu na piętrze
HOUSE = (15.28, 12.95, .42)      # domek dla lalek: środek frontu i wysokość blatu
OFF["willa_strych"] = (1100, -150, 0)
OLD = lambda ax="x", w=.22: planks((0.095, 0.066, 0.042), w, ax, .35, .75)


def roof(y):
    """Wysokość połaci nad podłogą."""
    return TOP * (1 - abs(y - YM) / 13.15)


# ------------------------------------------------------------------- bryła ---
def gable(x, out):
    """Ściana szczytowa z pionowych desek. out: -1 na zachodzie, 1 na wschodzie."""
    m, y, k = OLD("z", .24), Y0, 0
    while y < Y1 - .01:
        z = min(roof(y), roof(min(y + .24, Y1)))
        bx(x, y + .004, 0, x + out * (.05 + .006 * (k % 3)), min(y + .236, Y1), z + .1, m)
        y, k = y + .24, k + 1
    bx(x + out * .07, Y0, 0, x + out * .09, Y1, TOP, flat((0.01, 0.01, 0.012), .9))


def partition(x, seed):
    """Przepierzenie: surowe deski, gdzieniegdzie szpara, w środku przejście bez drzwi."""
    rr, m, dk = random.Random(seed), OLD("z", .22), timber(DARK, "z")
    y = Y0
    while y < Y1 - .01:
        e, z = min(y + .21, Y1), min(roof(y), roof(min(y + .22, Y1))) - .05
        low = 2.15 if GATE[0] - .15 < y < GATE[1] - .05 else 0
        o = rr.uniform(-.012, .012)
        if rr.random() > .05 or low:
            bx(x - .016 + o, y + rr.uniform(0, .014), low, x + .016 + o, e, z - (rr.uniform(0, .5) if rr.random() < .15 else 0), m)
        y += .22
    for q in (GATE[0] - .12, GATE[1] + .02):
        bx(x - .07, q, 0, x + .07, q + .10, roof(q) - .1, dk)
    bx(x - .07, GATE[0] - .12, 2.12, x + .07, GATE[1] + .12, 2.26, timber(DARK, "y"))
    for z in (.5, 1.7):
        for a, b in ((Y0, GATE[0] - .1), (GATE[1] + .1, Y1)):
            bx(x + .016, a, z, x + .06, b, z + .10, timber(DARK, "y"))
    for a, b in ((Y0, GATE[0]), (GATE[1], Y1)):
        block(x - .08, a, x + .08, b); WALLS.append(houses.SOLID[-1])


def shell():
    """Podłoga z dziurą na klapę, kolankowe ścianki, połacie, krokwie, jętki i słupy."""
    fl, dk = planks((0.120, 0.083, 0.054), .26, "x", .55, .8), timber(DARK, "x")
    hx, hy = HATCH
    for a, b, c, d in ((X0 - .1, Y0 - .1, X1 + .1, hy - .42), (X0 - .1, hy + .42, X1 + .1, Y1 + .1), (X0 - .1, hy - .42, hx - .5, hy + .42), (hx + .5, hy - .42, X1 + .1, hy + .42)):
        bx(a, b, -.12, c, d, 0, fl)
    for y, s in ((Y0, -1), (Y1, 1)):
        z = roof(y)
        bx(X0, y, 0, X1, y + s * .05, z + .1, OLD("x", .24))
        for k in range(23):
            x = X0 + .9 + k * 1.8
            bx(x - .06, y - s * .09, 0, x + .06, y, z, timber(DARK, "z"))
        bx(X0, y - s * .11, z - .16, X1, y, z - .02, dk)
        block(X0, y, X1, y + s * .1); WALLS.append(houses.SOLID[-1])
    m = planks((0.070, 0.050, 0.034), .22, "x", .3, .7)
    for s in (-1, 1):
        y = YM + s * 9.2
        mesh([(X0 - .1, YM, TOP), (X1 + .1, YM, TOP), (X1 + .1, y, roof(y)), (X0 - .1, y, roof(y)), (X0 - .1, YM, TOP + .1), (X1 + .1, YM, TOP + .1), (X1 + .1, y, roof(y) + .1), (X0 - .1, y, roof(y) + .1)], kit.BOX_F, m, "polac")
        for k in range(34):
            x = X0 + .55 + k * 1.22
            if x < X1 - .1:
                e = YM + s * 8.55
                beam((x, e, roof(e) - .07), (x, YM, TOP - .07), .11, timber(DARK, "y"), .15)
        bx(X0, YM + s * 4.3 - .09, roof(YM + 4.3) - .36, X1, YM + s * 4.3 + .09, roof(YM + 4.3) - .16, dk)
    bx(X0, YM - .08, TOP - .36, X1, YM + .08, TOP - .12, dk)
    for x in (-22.2, -18.9, -15.6, -10.9, -6.6, 1.2, 3.2, 8.2, 11.9):
        if x == 1.2:
            continue
        z = roof(YM + 4.3) - .30
        beam((x, YM - 4.6, z), (x, YM + 4.6, z), .15, timber(DARK, "y"), .17)
        beam((x, YM, z), (x, YM, TOP - .3), .14, timber(DARK, "z"))
        for s in (-1, 1):
            y = YM + s * 4.3
            beam((x, y, 0), (x, y, z), .16, timber(DARK, "z")); block(x - .09, y - .09, x + .09, y + .09)
            beam((x, y, z - .85), (x, y - s * .85, z - .06), .09, timber(DARK, "y"))
    gable(X0, -1); gable(X1, 1)
    block(X0 - .1, Y0, X0, Y1); WALLS.append(houses.SOLID[-1]); block(X1, Y0, X1 + .1, Y1); WALLS.append(houses.SOLID[-1])
    partition(WEST, 3); partition(EAST, 8)
    rr = random.Random(4)                       # sól i kurz pod skosami
    for i in range(44):
        s = rr.choice((-1, 1))
        heap((rr.uniform(X0 + .3, X1 - .3), YM + s * rr.uniform(8.0, 8.5), 0), rr.uniform(.12, .42), rr.uniform(.03, .10), kit.salt(), i, .5)
    for i in range(7):                          # pajęczyny w kątach jętek
        x, s = rr.choice((-22.2, -10.9, -6.6, 3.2, 8.2, 11.9)), rr.choice((-1, 1))
        y = YM + s * 4.3
        houses.web((x, y - s * .09, 3.72), (x, y - s * .75, 3.70), (x, y - s * .10, 3.0), 6, 5, i)


def spin(webs):
    """Wiele pajęczyn naraz, w jednej siatce. Każda to (c, a, b, ile promieni, ile łuków, ziarno): c to róg, a i b końce skrajnych nici."""
    v, f = [], []

    def thread(p, q, r):
        d = (q - p).normalized()
        s = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized()
        t, n = d.cross(s), len(v)
        v.extend(e + (s * math.cos(a) + t * math.sin(a)) * r for e in (p, q) for a in (0, 2.094, 4.189))
        f.extend((n + k, n + (k + 1) % 3, n + 3 + (k + 1) % 3, n + 3 + k) for k in range(3))
    for c, a, b, n, rings, seed in webs:
        rr, c, a, b = random.Random(seed), Vector(c), Vector(a), Vector(b)
        size = ((a - c).length + (b - c).length) / 2
        k = .0032 + .0013 * min(size, 2.5)
        ends = [c + (a.lerp(b, i / (n - 1)) - c) * (rr.uniform(.84, 1.02) if 0 < i < n - 1 else 1.0) for i in range(n)]
        for e in ends:
            thread(c, e, k * 1.2)
        for j in range(1, rings + 1):
            for p, q in zip(ends, ends[1:]):
                if rr.random() < .10:
                    continue
                t = j / (rings + .4)
                u, w = c.lerp(p, t * rr.uniform(.97, 1.03)), c.lerp(q, t * rr.uniform(.97, 1.03))
                m = u.lerp(w, .5).lerp(c, .09)
                thread(u, m, k); thread(m, w, k)
        for e in (ends[0], ends[-1], ends[n // 2]):      # dłuższe nici, na których wisi całość
            thread(e, e + (e - c) * .28, k)
        for i in range(4):                  # zerwane nici zwisają
            p = c.lerp(rr.choice(ends), rr.uniform(.4, .95))
            thread(p, p + Vector((rr.uniform(-.05, .05), rr.uniform(-.05, .05), -rr.uniform(.12, .5))), k * .8)
    mesh([tuple(p) for p in v], f, flat((0.50, 0.50, 0.46), .8, .6, .7), "pajeczyna")


def orb(c, u, w, r, n=13, rings=9, seed=0):
    """Okrągła sieć rozpięta w płaszczyźnie u, w: kilka wycinków wokół środka."""
    c, u, w = Vector(c), Vector(u).normalized(), Vector(w).normalized()
    p = lambda k: tuple(c + (u * math.cos(2 * math.pi * k / 4) + w * math.sin(2 * math.pi * k / 4)) * r)
    return [(tuple(c), p(k), p(k + 1), n // 3 + 1, rings, seed + k) for k in range(4)]


def cobwebs():
    """Pajęczyny: w kątach za słupami, między jętkami, na przepierzeniach i nad posłaniem córki, gdzie siedzi pająk."""
    out, rr = [], random.Random(9)
    low = roof(YM + 4.3) - .36
    for i, x in enumerate((-22.2, -18.9, -15.6, -10.9, -6.6, 3.2, 8.2, 11.9)):
        for s in (-1, 1):
            y, q = YM + s * 4.3, 1 if (i + (s > 0)) % 2 else -1
            out.append(((x, y - s * .09, low), (x, y - s * rr.uniform(1.3, 2.0), low - .02), (x, y - s * .10, rr.uniform(1.3, 2.0)), 7, 7, i))                      # pod jętką
            out.append(((x + q * .09, y, low), (x + q * rr.uniform(1.0, 1.6), y, low - .02), (x + q * .10, y, rr.uniform(1.5, 2.2)), 7, 6, i + 20))                  # pod płatwią
            if rr.random() < .8:
                out.append(((x + q * .05, y + s * .1, 3.25), (x + q * 1.2, y + s * 1.5, roof(y + 1.5 * s) - .2), (x + q * .05, y + s * 2.9, roof(y + 2.9 * s) - .15), 8, 8, i + 40))       # od słupa pod skos
    for x, q in ((WEST + .03, 1), (WEST - .03, -1), (EAST - .03, -1), (EAST + .03, 1)):        # w przejściach i na przepierzeniach
        out.append(((x, GATE[0], 2.12), (x, GATE[0] + .85, 2.12), (x, GATE[0] + .02, 1.25), 6, 6, int(x * 3)))
        out.append(((x, GATE[1] + .1, 2.9), (x + q * .05, GATE[1] + 1.9, 3.1), (x + q * .04, GATE[1] + .25, 1.0), 8, 8, int(x * 5)))
        for s in (-1, 1):
            y = Y0 if s < 0 else Y1
            out.append(((x, y, 1.9), (x + q * 1.7, y - s * .05, 1.9), (x + q * .04, y - s * 1.9, 2.5), 8, 7, int(x * 7) + s))
            out.append(((x, y, 1.1), (x + q * 1.2, y - s * .1, .25), (x + q * .04, y - s * 1.2, .2), 7, 6, int(x * 9) + s))
    for i in range(24):                    # pod połaciami i od połaci do podłogi
        x, s, q = X0 + .8 + i * 1.72 + rr.uniform(-.3, .3), 1 if i % 2 else -1, rr.choice((-1, 1))
        for x in (x, x + .7):
            y, e = YM + s * rr.uniform(6.6, 7.6), YM + s * 8.45
            if x > x // 1 + .5:
                out.append(((x, y, roof(y) - .16), (x + q * rr.uniform(1.1, 1.9), y + s * .2, roof(y + s * .2) - .17), (x + q * .1, y - s * rr.uniform(1.4, 2.2), roof(y - s * 1.8) - .2), 7, 7, i + 100))
            else:
                out.append(((x, e, roof(e) - .2), (x + q * rr.uniform(1.0, 1.7), e - s * .1, .05), (x + q * .1, e - s * rr.uniform(1.2, 1.9), roof(e - s * 1.5) - .25), 8, 7, i + 130))
    for a, b, q, r in ((-1.85, 13.42, 1, 1), (-3.35, 12.48, -1, -1), (-1.85, 12.48, 1, -1), (2.32, 7.02, 1, 1), (1.48, 7.02, -1, 1), (9.48, 17.78, -1, -1), (10.32, 17.78, 1, -1)):       # od kominów
        out.append(((a, b, .03), (a + q * .8, b + r * .1, .04), (a, b + r * .03, 1.5), 8, 7, int(a * 10)))
    for x, q in ((X0, 1), (X1, -1)):       # kąty przy szczytach
        for s in (-1, 1):
            y = Y0 if s < 0 else Y1
            out.append(((x + q * .03, y - s * .1, 2.0), (x + q * 2.2, y - s * .12, 1.9), (x + q * .04, y - s * 2.6, 3.0), 9, 9, int(x) + s)); out.append(((x + q * .03, y - s * .1, 1.2), (x + q * 1.5, y - s * .15, .1), (x + q * .04, y - s * 1.6, .1), 8, 7, int(x) + 2 * s))
    out += orb((X1 - .22, 16.7, 2.25), (0, 1, 0), (.10, 0, 1), 1.25, 15, 10, 60)     # wielka sieć, w której mieszka pająk
    out.append(((X1 - .05, 15.1, 3.5), (X1 - 1.9, 15.3, 3.9), (X1 - .05, 13.9, 2.5), 9, 9, 71)); out.append(((X1 - .05, 18.0, 3.2), (X1 - 2.1, 17.9, 3.3), (X1 - .06, 19.6, 2.2), 9, 9, 72))
    out.append(((14.6, 20.6, 1.5), (13.1, 19.9, .3), (X1 - .2, 19.2, .3), 9, 8, 73)); out.append(((X1 - .04, 9.2, 2.6), (X1 - 1.4, 8.9, 2.3), (X1 - .05, 10.9, 2.2), 8, 8, 74))
    out += sum((orb((x, YM + s * 5.35, 2.55), (0, 1, 0), (0, 0, 1), .78, 13, 8, 80 + i * 4) for i, (x, s) in enumerate(((-10.9, 1), (3.2, 1), (-6.6, -1), (8.2, -1), (11.9, 1), (-15.6, -1), (-22.2, 1)))), [])
    spin(out)
    houses.cocoon(11.9, 16.35, low + .05, 1.45, 5); block(11.68, 16.15, 12.12, 16.55)
    for x, y, z, r in ((16.05, 15.9, 1.25, .11), (16.1, 16.15, 1.10, .09), (16.08, 17.3, 1.35, .12), (16.1, 17.55, 1.2, .08), (4.8, 19.9, 1.5, .10), (-13.0, 19.6, 1.6, .11)):      # kokony z jajami
        lathe((x, y, z - r), [(0, 0), (r * .7, r * .25), (r, r), (r * .75, r * 1.7), (0, r * 2.1)], houses.silk(), 12)


def skylight(x, s, w=.75, power=60):
    """Okienko w połaci, przez które wpada księżyc."""
    a, b = YM + s * 5.3, YM + s * 6.5
    n = Vector((0, -s * TOP / 13.15, -1)).normalized()
    p = lambda u, y, o: tuple(Vector((u, y, roof(y))) + n * o)
    mesh([p(x - w / 2, a, .03), p(x + w / 2, a, .03), p(x + w / 2, b, .03), p(x - w / 2, b, .03)], [(0, 1, 2, 3)], glow((0.10, 0.17, 0.30), 2.4), "luk")
    fr = timber(DARK, "y")
    for u in (x - w / 2, x + w / 2, x):
        beam(p(u, a, .05), p(u, b, .05), .05 if u == x else .09, fr)
    for y in (a, b):
        beam(p(x - w / 2, y, .05), p(x + w / 2, y, .05), .09, timber(DARK, "x"))
    if power:
        lamp(p(x, (a + b) / 2, .6), COLD, power, .4)


def sheet_on_line(x, a, b, seed, low=.50, high=2.02, stain=0.0):
    """Prześcieradło przerzucone przez sznur biegnący wzdłuż y."""
    rr, n, m, v = random.Random(seed), 30, 14, []
    for j in range(m + 1):
        t = j / m
        for i in range(n + 1):
            u = i / n
            y = a + (b - a) * (u + .012 * math.sin(6 * t + seed) * (1 - 2 * u))
            sag = .05 * math.sin(math.pi * u)
            w = (.020 + .060 * (1 - t)) * math.sin(u * 17 + seed + .7 * math.sin(4 * u + seed)) + .030 * (1 - t) * math.sin(u * 41 + 2 * seed)
            v.append((x + w, y, low + (high - sag - low) * t + (.05 * math.sin(u * 9 + seed) * (1 - t))))
    f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    c = rr.choice(((0.42, 0.40, 0.34), (0.38, 0.37, 0.33), (0.44, 0.40, 0.31)))
    o = mesh(v, f, linen(c), "przescieradlo", True)
    o.modifiers.new("t", "SOLIDIFY").thickness = .006
    for q in (a + .12, (a + b) / 2, b - .12):   # klamerki
        box((x, q, high - .05 * math.sin(math.pi * (q - a) / (b - a)) - .05), (.030, .016, .085), timber(OAK, "z"))
    if stain:
        mesh([(x + s, (a + b) / 2 + r * .30 * math.cos(q), low + .55 + r * .36 * math.sin(q)) for s, r in ((.095, stain),) for q in [2 * math.pi * k / 20 for k in range(20)]], [tuple(range(20))], flat((0.10, 0.020, 0.012), .9, .2, .8), "plama")
    return o


@kit.material
def linen(g, c):
    """Cienkie płótno, przez które prześwituje księżyc."""
    fold = g.noise(g.pos(), 5, 4, .6)
    k = g.step(fold, .3, .8, .7, 1.1)
    col = g.mix(1.0, c, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    d = g.n("BsdfDiffuse", {"Color": col, "Roughness": 1.0})
    t = g.n("BsdfTranslucent", {"Color": col})
    mix = g.n("MixShader", {"Fac": .45, 1: d.outputs[0], 2: t.outputs[0]})
    g.t.links.new(mix.outputs[0], g.n("OutputMaterial").inputs[0])


# ------------------------------------------------------------------- meble ---
def cradle():
    """Kołyska na biegunach, głową na północ."""
    wd, dk = planks((0.15, 0.090, 0.048), .14, "y", .6), timber(DARK, "z")
    for y, h in ((-.48, .52), (.48, .78)):
        mesh([(-.24, y - .015, .16), (.24, y - .015, .16), (.32, y - .015, h), (.16, y - .015, h + .10), (-.16, y - .015, h + .10), (-.32, y - .015, h),
              (-.24, y + .015, .16), (.24, y + .015, .16), (.32, y + .015, h), (.16, y + .015, h + .10), (-.16, y + .015, h + .10), (-.32, y + .015, h)],
             [(0, 1, 2, 3, 4, 5), (11, 10, 9, 8, 7, 6)] + [(i, i + 6, (i + 1) % 6 + 6, (i + 1) % 6) for i in range(6)], dk, "szczyt")
        sweep([(x, y, .05 + .42 * x * x) for x in (-.42, -.28, -.14, 0, .14, .28, .42)], .05, .06, dk)
    bx(-.24, -.47, .16, .24, .47, .19, wd)
    for s in (-1, 1):
        mesh([(s * .24, -.47, .17), (s * .24, .47, .17), (s * .315, .47, .50), (s * .315, -.47, .50), (s * .265, -.47, .17), (s * .265, .47, .17), (s * .34, .47, .50), (s * .34, -.47, .50)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], wd, "bok")
    soft((0, 0, .19), (.44, .86, .12), cloth((0.34, 0.32, 0.27)), 0, .05); soft((0, .30, .30), (.34, .24, .08), cloth((0.38, 0.36, 0.31)), 4, .04)
    soft((.03, -.14, .30), (.42, .48, .05), cloth((0.16, 0.060, 0.055)), -5, .02)


def travel_trunk(c=(0.085, 0.050, 0.030), open_=False):
    """Kufer podróżny z wypukłym wiekiem i okuciami, przodem na południe."""
    wd, ir = flat(c, .6, .5, .5), IRON()
    bx(-.50, -.30, 0, .50, .30, .42, wd)
    lid = []
    n = 9
    for x in (-.50, .50):
        lid += [(x, .30 * math.cos(math.pi * i / n), .42 + .17 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    mesh(lid, [(i, i + 1, i + n + 2, i + n + 1) for i in range(n)] + [tuple(range(n, -1, -1)), tuple(range(n + 1, 2 * n + 2))], wd, "wieko", True).modifiers.new("split", "EDGE_SPLIT").split_angle = .6
    for x in (-.46, -.17, .17, .46):
        bx(x - .025, -.308, 0, x + .025, .308, .42, ir)
        sweep([(x, .306 * math.cos(math.pi * i / n), .42 + .178 * math.sin(math.pi * i / n)) for i in range(n + 1)], .05, .010, ir, (1, 0, 0))
    bx(-.07, -.325, .34, .07, -.30, .47, BRASS())
    for s in (-1, 1):
        sweep([(s * .505, -.08, .24), (s * .54, -.05, .20), (s * .54, .05, .20), (s * .505, .08, .24)], .02, .02, flat((0.05, 0.03, 0.02), .6))


def turned(L=.72, W=.92, seed=0):
    """Obraz odwrócony do ściany: widać krosno i papier, którym podklejono płótno. Oparty o ścianę na północy."""
    rr = random.Random(seed)
    lean = -11 - rr.uniform(0, 4)
    dk, back = timber(rr.choice((DARK, (0.10, 0.065, 0.030))), "z"), flat((0.17, 0.135, 0.085), .95, .5, .7)
    parts = [box((0, 0, .0), (L, .03, W), dk, 0, lean), box((0, -.022, .06), (L - .12, .012, W - .12), back, 0, lean)]
    a = math.radians(lean)
    for z in (.18, W - .22):
        parts.append(box((0, -.030 - math.sin(-a) * -z * 0 + math.sin(-a) * z, z * math.cos(a)), (L - .06, .014, .05), dk, 0, lean))
    return parts


def mangle():
    """Magiel z korbą obok balii."""
    wd, ir = timber(OAK, "z"), IRON()
    for s in (-1, 1):
        bx(s * .42 - .04, -.05, 0, s * .42 + .04, .05, 1.20, wd); bx(s * .42 - .05, -.30, 0, s * .42 + .05, .30, .07, wd)
        beam((s * .42, -.28, .07), (s * .42, 0, .55), .05, wd); beam((s * .42, .28, .07), (s * .42, 0, .55), .05, wd)
    for z in (.82, .985):
        rod((-.40, 0, z), (.40, 0, z), .075, flat((0.28, 0.21, 0.13), .7), 18)
    bx(-.42, -.06, 1.14, .42, .06, 1.20, wd); bx(-.38, -.22, .70, .38, .22, .72, wd)
    lathe((.48, 0, .985), [(.19, 0), (.20, .01), (.19, .02), (.17, .02), (.17, 0)], ir, 20, (1, 0, 0)); rod((.50, .17, .985), (.60, .17, .985), .014, wd); rod((.49, -.18, .985), (.49, .18, .985), .012, ir)


def basket(x, y, seed=0, full=True):
    wk = flat((0.17, 0.115, 0.055), .95, .9, .7)
    lathe((x, y, 0), [(.24, 0), (.30, .08), (.33, .26), (.35, .28), (.32, .29), (.29, .26), (.25, .06)], wk, 20)
    if full:
        rr = random.Random(seed)
        for i in range(4):
            soft((x + rr.uniform(-.1, .1), y + rr.uniform(-.1, .1), .16 + i * .05), (rr.uniform(.3, .42), rr.uniform(.25, .35), .09), cloth((0.36, 0.34, 0.29)), rr.uniform(0, 90), .04)


def chimney(x, y, w, d, seed=0):
    """Komin z cegieł, który przechodzi przez strych i znika w dachu."""
    br = kit.brick((0.17, 0.070, 0.048), (0.13, 0.055, 0.040))
    bx(x - w / 2, y - d / 2, 0, x + w / 2, y + d / 2, TOP + .2, br)
    bx(x - w / 2 - .05, y - d / 2 - .05, 0, x + w / 2 + .05, y + d / 2 + .05, .22, br)
    bx(x - w / 2 - .04, y - d / 2 - .04, 2.5, x + w / 2 + .04, y + d / 2 + .04, 2.66, br)
    block(x - w / 2 - .05, y - d / 2 - .05, x + w / 2 + .05, y + d / 2 + .05); WALLS.append(houses.SOLID[-1])


def carpet_roll(x, y, rot, L=2.2, r=.13, c=(0.13, 0.03, 0.025), z=0.0):
    a = math.radians(rot)
    d = Vector((math.cos(a), math.sin(a), 0))
    p = Vector((x, y, z + r)) - d * L / 2
    lathe(p, [(r * .3, 0), (r, 0), (r * 1.02, .03), (r * .98, L * .5), (r * 1.02, L - .03), (r, L), (r * .3, L)], cloth(c), 18, d)
    for t in (.25, .75):
        lathe(p + d * L * t, [(r * 1.05, 0), (r * 1.05, .02)], flat((0.25, 0.19, 0.10), .9), 14, d)


# ------------------------------------------------------- domek dla lalek ---
DW, DD, FL = 1.72, .44, .30     # szerokość, głębokość i wysokość piętra
ROWS = [("gora", [-.86, -.66, -.41, -.15, .12, .49, .86]), ("dol", [-.86, -.66, -.41, .51, .86])]


def dollhouse():
    """Kopia willi bez ściany frontowej. Front na południe, środek frontu w (0, 0), blat na wysokości 0."""
    wall, dk = flat((0.24, 0.215, 0.165), .8, .4, .5), timber(DARK, "x")
    papers = {"dziadkowie": (0.12, 0.13, 0.095), "szwalnia": (0.20, 0.11, 0.10), "lazienka": (0.18, 0.22, 0.22), "corka": (0.24, 0.19, 0.11), "rodzice": (0.16, 0.07, 0.06), "schody": (0.14, 0.12, 0.10), "sluzba": (0.17, 0.15, 0.11), "jadalnia": (0.10, 0.045, 0.030), "kuchnia": (0.19, 0.19, 0.16)}
    names = (["schody", "dziadkowie", "szwalnia", "lazienka", "corka", "rodzice"], ["schody", "sluzba", "jadalnia", "kuchnia"])
    w = DW / 2
    bx(-w - .04, -.05, 0, w + .04, DD + .03, .04, timber(OAK, "x"))
    for k, (row, xs) in enumerate(ROWS):
        z = .04 + (FL if k == 0 else 0)
        bx(-w, 0, z, w, DD, z + .014, planks((0.20, 0.13, 0.07), .035, "y", .3))
        for i, name in enumerate(names[k]):
            a, b = xs[i], xs[i + 1]
            bx(a, DD - .012, z, b, DD, z + FL, flat(papers[name], .8, .2, .25))
            bx(a + .005, DD - .016, z + .014, b - .005, DD - .010, z + .075, flat(tuple(v * .55 for v in papers[name]), .6))
        for x in xs:
            bx(x - .008, .004, z, x + .008, DD, z + FL, wall)
    top = .04 + 2 * FL
    bx(-w - .02, -.012, top, w + .02, DD + .01, top + .018, dk)
    for s in (-1, 1):
        bx(s * (w + .012) - .012, -.005, .04, s * (w + .012) + .012, DD, top, wall)
    sh = kit.shingle((0.060, 0.045, 0.045))     # dach z kalenicą i dwoma kominami
    r = .30
    mesh([(-w - .07, -.06, top), (w + .07, -.06, top), (w + .07, DD + .05, top), (-w - .07, DD + .05, top), (-w + .10, DD / 2, top + r), (w - .10, DD / 2, top + r)], [(0, 3, 2, 1), (0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], sh, "dach")
    for x in (-.28, .30):
        bx(x - .05, DD / 2 - .05, top + .12, x + .05, DD / 2 + .05, top + r + .10, kit.brick((0.17, 0.070, 0.048), (0.13, 0.055, 0.040), size=.3))
    for x in (-.55, 0, .55):                    # lukarny
        bx(x - .06, .02, top + .04, x + .06, .16, top + .16, wall); bx(x - .035, .012, top + .065, x + .035, .021, top + .135, flat((0.02, 0.03, 0.05), .2))
        mesh([(x - .08, .0, top + .155), (x + .08, .0, top + .155), (x, .0, top + .215), (x - .08, .19, top + .155), (x + .08, .19, top + .155), (x, .19, top + .215)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2), (0, 3, 4, 1)], sh, "daszek")
    up, lo = .054 + FL, .054
    wd, white, gd = flat((0.16, 0.09, 0.045), .6, .3, .5), flat((0.46, 0.44, 0.38), .6, .2, .2), flat((0.30, 0.20, 0.06), .4, .3, .4)
    def bed(x, z, c, L=.17, W=.09, y=DD - .03):
        bx(x - W / 2, y - L, z, x + W / 2, y, z + .035, wd); bx(x - W / 2, y - .01, z, x + W / 2, y, z + .085, wd); bx(x - W / 2 + .006, y - L + .01, z + .035, x + W / 2 - .006, y - .012, z + .05, flat(c, .9)); bx(x - W / 2 + .012, y - .05, z + .05, x + W / 2 - .012, y - .014, z + .062, white)
    bed(-.60, up, (0.13, 0.05, 0.05), .16, .075); bed(-.47, up, (0.06, 0.08, 0.11), .16, .075)                     # dziadkowie: dwa łóżka
    bx(-.36, DD - .11, up + .07, -.20, DD - .03, up + .08, wd); [rod((x, y, up), (x, y, up + .07), .005, wd) for x in (-.35, -.21) for y in (DD - .10, DD - .04)]
    bx(-.31, DD - .085, up + .08, -.24, DD - .055, up + .088, flat((0.015, 0.015, 0.018), .3)); sweep([(-.25, DD - .07, up + .09), (-.25, DD - .07, up + .125), (-.30, DD - .07, up + .125), (-.305, DD - .07, up + .095)], .014, .016, flat((0.015, 0.015, 0.018), .3))     # szwalnia: maszyna
    lathe((-.385, DD - .07, up), [(.02, 0), (.004, .01), (.004, .05), (.022, .07), (.016, .10), (.024, .13), (.006, .15)], flat((0.28, 0.23, 0.16), .9), 10)
    soft((-.05, DD - .09, up + .012), (.17, .09, .055), white, 0, .02); bx(-.118, DD - .12, up + .055, .018, DD - .06, up + .069, flat((0.10, 0.16, 0.18), .1)); bx(.045, DD - .07, up, .095, DD - .03, up + .07, white)      # łazienka: wanna
    bed(.40, up, (0.22, 0.13, 0.14), .13, .075); bx(.16, DD - .10, up, .25, DD - .03, up + .045, flat((0.18, 0.06, 0.05), .7)); moved(at(.205, DD - .06, 0, up + .045), teddy, (0.20, 0.12, 0.05), .16)
    bed(.68, up, (0.14, 0.035, 0.035), .18, .15); bx(.79, DD - .07, up, .845, DD - .02, up + .17, wd)
    bx(-.60, DD - .09, lo + .07, -.47, DD - .03, lo + .08, wd); bx(-.645, DD - .18, lo, -.61, DD - .03, lo + .05, wd)               # służba
    for i in range(3):
        lathe((-.57 + i * .045, DD - .013, lo + .19), [(.003, 0), (.006, .01), (.012, .018)], gd, 8, (0, 0, -1))
    bx(-.26, .15, lo + .075, .34, .28, lo + .085, wd)                                                               # jadalnia: długi stół
    for x in (-.24, .32):
        for y in (.165, .265):
            rod((x, y, lo), (x, y, lo + .075), .007, wd)
    for i in range(5):
        for y, s in ((.33, 1), (.10, -1)):
            x = -.20 + i * .12
            if s > 0:
                bx(x - .020, y, lo, x + .020, y + .04, lo + .045, wd); bx(x - .020, y + .034, lo + .045, x + .020, y + .04, lo + .10, wd)
    bx(.58, DD - .09, lo, .74, DD - .02, lo + .085, flat((0.02, 0.02, 0.024), .4)); rod((.62, DD - .04, lo + .085), (.62, DD - .04, lo + FL - .02), .010, flat((0.02, 0.02, 0.024), .4)); bx(.78, DD - .08, lo, .845, DD - .02, lo + .15, flat((0.24, 0.23, 0.19), .7))
    for i in range(7):                                                                                              # schody
        bx(-.85, DD - .05 - i * .045, lo, -.67, DD - .005 - i * .045, lo + .04 * (7 - i), flat((0.14, 0.085, 0.045), .7))
    rr, balls = random.Random(5), []            # mięso: wyłazi z pokoju córki, tak jak na dole
    for i in range(46):
        x = rr.gauss(.32, .20)
        balls.append((max(.14, min(.84, x)), DD - rr.uniform(.0, .05), up + FL - .03 - abs(rr.gauss(0, .035)), rr.uniform(.016, .040)))
    for i in range(20):
        balls.append((.30 + rr.gauss(0, .05), DD - .01 - rr.uniform(0, .03), up + rr.uniform(.04, FL - .03), rr.uniform(.018, .034)))
    for i in range(9):
        x = .12 + i * .085 + rr.uniform(-.02, .02)
        for k in range(6):
            balls.append((x + .006 * math.sin(k + i), .012 + .02 * math.sin(k * .8 + i), up + FL - .02 - k * .018, .013 * (1 - .12 * k)))
    meat = houses.growth(balls, .010)
    meat["bez"] = [DOMEK]


def dolls_nest():
    """Kąt córki: posłanie pod skosem, świece, rysunki na krokwiach i to, co zniosła sobie z pokoju zabaw."""
    hx, hy, hz = HOUSE
    wd = planks((0.12, 0.072, 0.040), .2, "y", .6)
    bx(hx - .10, hy - 1.05, hz - .05, hx + .62, hy + 1.05, hz, wd)
    for a, b in ((hx - .04, hy - .98), (hx - .04, hy + .98), (hx + .56, hy - .98), (hx + .56, hy + .98)):
        rod((a, b, 0), (a, b, hz - .05), .035, timber(OAK, "z"))
    moved(at(hx, hy, -90, hz), dollhouse)
    bx(hx - .46, hy - .82, .245, hx - .24, hy + .82, .275, planks((0.16, 0.10, 0.055), .22, "y", .5))       # ławeczka, na której czekają lalki
    for y in (-.74, .74):
        bx(hx - .44, hy + y - .015, 0, hx - .26, hy + y + .015, .245, timber(OAK, "z"))
    block(hx - .48, hy - 1.1, X1, hy + 1.1)
    candles([(hx - .03, hy + 1.00, hz), (hx + .08, hy + .97, hz), (hx - .02, hy - 1.01, hz), (hx + .09, hy - .98, hz), (hx + .25, hy - 1.00, hz)], 0, 3)
    lamp((hx - .45, hy + 1.05, hz + .55), LAMP, 40, .07); lamp((hx - .45, hy - 1.05, hz + .55), LAMP, 40, .07)
    lamp((hx - 1.1, hy, hz + .42), LAMP, 8, .18)


def strych():
    """Cały strych: na zachodzie suszarnia, pośrodku skład mebli z klapą, na wschodzie kąt córki."""
    begin()
    shell()
    hx, hy = HATCH
    # ------------- klapa: z dołu bije czerwień mięsa
    lid = planks((0.075, 0.045, 0.028), .16, "x", .5)
    box((hx, hy + .80, .30), (1.0, .05, .84), lid, 0, -24); beam((hx - .48, hy + .44, 0), (hx - .48, hy + .44, .5), .04, IRON())
    for a, b, c, d in ((-.56, -.48, -.50, .48), (.50, -.48, .56, .48), (-.56, -.48, .56, -.42), (-.56, .42, .56, .48)):
        bx(hx + a, hy + b, 0, hx + c, hy + d, .05, timber(DARK, "x"))
    bx(hx - .5, hy - .42, -3.6, hx + .5, hy + .42, -3.55, flat((0.16, 0.020, 0.012), .7)); lamp((hx, hy, -1.1), (1.0, .22, .12), 30, .25)
    for s in (-1, 1):
        beam((hx + .30, hy + s * .20, -2.0), (hx + .30, hy + s * .20, .95), .05, timber(OAK, "z"))
    for z in (.10, .40, .70):
        rod((hx + .30, hy - .20, z), (hx + .30, hy + .20, z), .016, timber(OAK, "y"))
    block(hx - .5, hy - .42, hx + .5, hy + 1.0)
    # ------------- skład mebli
    chimney(-2.6, YM, 1.5, .95); chimney(1.9, 6.6, .85, .85)
    kit.crate(-3.85, 12.72, 0, .62, 4); kit.crate(-3.8, 13.22, 0, .45, -15); block(-4.25, 12.3, -3.2, 13.85)
    kit.barrel(1.7, 5.5, 0, .30, .85); kit.barrel(2.25, 5.35, 0, .28, .80); kit.crate(.95, 5.1, 0, .6, 8); block(.45, Y0, 3.0, 6.55)
    hanging_lamp(-9.1, 13.9, 2.35, 3.7, 110)
    lay = lambda x, y, rot, *a: moved(at(x, y, rot), shrouded, *a)
    lay(-11.6, 5.6, 0, 1.9, .75, .46, 2, .95); block(-12.7, 5.0, -10.5, 6.2)
    lay(-8.1, 5.3, 180, 1.1, .9, .80, 5); block(-8.8, 4.7, -7.4, 5.95)
    lay(-4.9, 5.6, 0, 1.5, .8, 1.25, 7); block(-5.8, 5.0, -4.0, 6.2)
    lay(3.5, 20.2, 90, 1.9, .75, .46, 9, .95); block(2.35, 18.9, EAST, Y1)
    lay(-.5, 20.6, 0, 1.4, .7, .78, 11); block(-1.35, 20.05, .35, 21.2)
    placed(-12.4, Y1 - .12, 0, houses.wardrobe); block(-13.0, 20.75, -11.7, Y1)
    moved(at(-6.9, 20.6, 0), houses.sofa); block(-7.9, 20.0, -5.9, 21.2)
    moved(at(-4.2, 9.6, 30), cradle); block(-4.65, 9.0, -3.75, 10.2)
    for x, y, r, c in ((.2, 16.9, 12, (0.085, 0.050, 0.030)), (1.45, 16.7, -6, (0.050, 0.058, 0.045)), (-11.9, 9.2, 86, (0.095, 0.045, 0.030))):
        moved(at(x, y, r), travel_trunk, c)
    moved(at(.65, 16.85, 4, .60), travel_trunk, (0.070, 0.055, 0.045)); block(-.4, 16.35, 2.05, 17.25); block(-12.3, 8.65, -11.5, 9.75)
    for i, (x, rot, W) in enumerate(((-10.6, 2, .95), (-9.85, -3, 1.2), (-8.95, 4, .8), (-4.9, -4, 1.1), (-4.1, 2, .9))):          # portrety twarzą do ściany
        for o in moved(at(x, 21.18, rot), turned, .62 + .1 * (i % 3), W, i):
            o["bez"] = [OBRAZY]
        for o in moved(at(x, 20.45, rot * 3, .01), face_down, .62 + .1 * (i % 3), W, i):
            o["stan"] = [OBRAZY]
    carpet_roll(-1.2, 5.3, 4, 2.6); carpet_roll(-1.1, 5.62, 1, 2.3, .11, (0.05, 0.06, 0.09)); carpet_roll(-1.15, 5.45, 3, 2.4, .11, (0.16, 0.11, 0.05), .22); block(-2.5, 5.05, .2, 5.85)
    chair = prefab(rooms.chair, 0, 0, 0)
    stamp(chair, 3.9, 8.9, 70); stamp(chair, 3.95, 9.05, 250, .46, ("X", 180)); stamp(chair, 4.2, 9.9, 100); discard(chair); block(3.6, 8.5, 4.5, 10.3)
    kit.crate(-12.3, 15.2, 0, .7, 6); kit.crate(-12.35, 16.0, 0, .55, -12); kit.crate(-12.3, 15.25, .7, .5, 20); block(-12.75, 14.8, -11.9, 16.35)
    smear((hx + .2, hy - .6), (hx + 2.8, hy - 2.3), .22, 5)
    lamp((.6, 15.4, 3.0), COLD, 75, .5); lamp((.6, 8.6, 3.0), COLD, 60, .5); skylight(-7.4, -1, power=75); skylight(1.0, 1, power=80); skylight(3.9, -1, power=60); skylight(-4.6, 1, power=50)
    for i in range(5):                          # deski oparte o przepierzenie
        y = 13.55 + i * .95 + .2 * (i % 2)
        beam((EAST - .46 - .04 * (i % 3), y, 0), (EAST - .05, y + .25 - .1 * i % .3, 2.1 + .3 * (i % 3)), .20, OLD("z", .2), .03)
    block(EAST - .62, 13.2, EAST, 18.95)
    # ------------- suszarnia
    rows = {-21.6: ((6.2, 8.3, 1), (8.55, 10.5, 2), (14.2, 16.1, 3), (16.4, 18.6, 4)), -18.6: ((5.6, 8.0, 5), (8.5, 10.9, 6), (13.2, 15.4, 7), (15.9, 18.3, 8)), -15.7: ((7.1, 9.2, 9), (9.5, 11.2, 10), (15.6, 17.8, 11), (18.1, 20.0, 12))}
    for x, sheets in rows.items():
        kit.rope((x, Y0 + .1, 2.12), (x, Y1 - .1, 2.12), .009, flat((0.30, 0.26, 0.18), .9), .10)
        for a, b, k in sheets:
            sheet_on_line(x, a, b, k, .64 if x == -18.6 else .42 + .07 * (k % 3), 2.06, .8 if k in (3, 9) else 0)
            block(x - .06, a + .05, x + .06, b - .05)
    moved(at(-23.6, 18.9, 90), mangle); block(-24.1, 18.3, -23.2, 19.6)
    basket(-23.9, 6.0, 2); basket(-14.3, 20.6, 4); basket(-14.0, 5.4, 6, False); block(-24.25, 5.65, -23.55, 6.35); block(-14.65, 20.25, -13.95, 20.95); block(-14.35, 5.05, -13.65, 5.75)
    placed(-20.1, 21.35, 0, cabinet, 1.3, .85, .45, None, 2); block(-20.8, 20.85, -19.4, Y1)
    tall_window(Face("E", X0), YM, 1.35, 1.3, 1.9, (0.20, 0.19, 0.16), 0)
    lamp((X0 + .9, YM, 3.1), COLD, 420, .5); lamp((-20.1, 7.4, 3.0), COLD, 60, .4); lamp((-20.1, 18.4, 3.0), COLD, 60, .4)
    lamp((-14.5, 12.1, 2.5), LAMP, 30, .2); lamp((-16.9, 18.0, 2.8), COLD, 40, .4); lamp((-16.9, 7.6, 2.8), COLD, 40, .4)
    skylight(-16.9, 1, power=80); skylight(-16.9, -1, power=70)
    blood(-17.2, 15.2, .40, 7); smear((-17.1, 15.1), (-17.0, 12.0), .22, 3)
    # ------------- kąt córki
    dolls_nest()
    tall_window(Face("W", X1), YM, 1.75, 1.1, 1.7, (0.14, 0.10, 0.09), 46)
    soft((13.6, 18.9, .07), (1.0, 2.0, .15), cloth((0.30, 0.27, 0.22)), 8, .06); soft((13.65, 18.6, .19), (1.02, 1.35, .08), cloth((0.14, 0.055, 0.060)), 11, .035); soft((13.5, 19.7, .20), (.55, .34, .12), cloth((0.36, 0.34, 0.29)), 14, .05); block(13.0, 17.9, 14.25, 20.0)
    moved(at(13.05, 17.35, 20), teddy, (0.10, 0.075, 0.055), 1.5); moved(at(14.75, 18.2, -35), teddy, (0.17, 0.13, 0.08), 1.2)
    toy_blocks(11.3, 9.0, 8)
    kit.crate(14.9, 8.2, 0, .55, 9); box((14.88, 8.15, .55), (.26, .18, .11), flat((0.13, 0.035, 0.030), .5, .3, .4), 24); box((14.88, 8.15, .655), (.27, .19, .022), BRASS(), 24); block(14.55, 7.85, 15.25, 8.5)       # szkatułka z kluczykiem
    candles([(14.75, 8.38, .55), (15.1, 8.05, .55)], 24, 9)
    for i, (x, y, r) in enumerate(((12.5, 13.9, 20), (12.9, 12.3, -35), (12.1, 11.5, 70), (13.4, 16.4, 10), (11.8, 14.9, -14))):
        paper(x, y, .004, r)
    houses.rug(12.7, 12.95, 2.0, 2.6, (0.10, 0.045, 0.050))
    lay(6.1, 20.0, 90, 1.5, .8, .9, 13); block(5.3, 19.1, 6.9, 20.9)
    lay(6.0, 5.8, 0, 1.3, .9, 1.1, 15); block(5.1, 5.1, 6.9, 6.5)
    chimney(9.9, 18.2, .85, .85)
    lay(9.9, 19.9, 0, 1.0, 1.7, .95, 17); lay(8.3, 20.5, 180, 1.2, .9, .75, 19); block(7.1, 18.75, 11.15, Y1)
    moved(at(12.2, 21.0, 0), travel_trunk, (0.060, 0.045, 0.050)); block(11.5, 20.5, 13.1, Y1); kit.crate(14.5, 20.7, 0, .6, 25); block(13.95, 20.1, X1, Y1)
    skylight(8.9, -1, power=80); skylight(13.0, -1, power=50); skylight(7.4, 1, power=60)
    lamp((8.0, 15.5, 2.9), COLD, 16, .5); lamp((14.3, 15.6, 2.7), COLD, 34, .5)
    cobwebs()
    m = YM
    return room("willa_strych", (-9.1, 15.1), (X0 - .4, Y0 - .5, X1 + .4, Y1 + .5), {
        "wstr_klapa": cam((-4.3, 10.2, 3.5), (-9.6, 16.7, .1), 64, (WEST, 12.2, -4.0, Y1)),
        "wstr_sofy": cam((-4.3, 15.5, 3.5), (-9.4, 8.5, .1), 64, (WEST, Y0, -4.0, 12.2)),
        "wstr_kufry": cam((4.3, 11.2, 3.5), (-1.3, 17.4, .1), 66, (-4.0, 12.2, EAST, Y1)),
        "wstr_komin": cam((4.3, 14.7, 3.5), (-1.1, 8.1, .1), 66, (-4.0, Y0, EAST, 12.2)),
        "wsus_zachod_n": cam((-21.5, 10.4, 3.55), (-21.3, 17.4, .3), 70, (X0, 12.6, -18.6, Y1)),
        "wsus_zachod_s": cam((-21.5, 15.5, 3.55), (-21.3, 8.5, .3), 70, (X0, Y0, -18.6, 12.6)),
        "wsus_wschod_n": cam((-15.8, 10.4, 3.55), (-16.0, 17.4, .3), 70, (-18.6, 12.6, WEST, Y1)),
        "wsus_wschod_s": cam((-15.8, 15.5, 3.55), (-16.0, 8.5, .3), 70, (-18.6, Y0, WEST, 12.6)),
        "wkat_wejscie": cam((14.4, 10.6, 3.5), (8.3, 15.2, .2), 64, (EAST, 11.8, 10.6, Y1)),
        "wkat_poludnie": cam((14.4, 14.9, 3.5), (8.9, 8.4, .1), 64, (EAST, Y0, 10.6, 11.8)),
        "wkat_domek": cam((7.4, 11.2, 3.4), (14.0, 14.6, .4), 58, (10.6, 9.6, X1, Y1)),
        "wkat_kacik": cam((8.2, 14.0, 3.5), (13.7, 7.9, .2), 60, (10.6, Y0, X1, 9.6)),
        "wkat_lalki": dict(pos=(13.25, YM, .98), at=(HOUSE[0], YM, .74), fov=42, zone=[], hold=[]),
        "wkat_lalki_po": dict(pos=(13.25, YM, .98), at=(HOUSE[0], YM, .74), fov=42, zone=[], hold=[], stan=DOMEK),
        "wkat_domek_po": dict(pos=(7.4, 11.2, 3.4), at=(14.0, 14.6, .4), fov=58, zone=[], hold=[], stan=DOMEK),
        "wstr_klapa_po": dict(pos=(-4.3, 10.2, 3.5), at=(-9.6, 16.7, .1), fov=64, zone=[], hold=[], stan=OBRAZY),
    }, (0.019, 0.020, 0.024))


def face_down(L=.72, W=.92, seed=0):
    """Ten sam obraz po tym, jak się przewrócił: leży twarzą do podłogi."""
    dk, back = timber(DARK, "y"), flat((0.17, 0.135, 0.085), .95, .5, .7)
    box((0, 0, 0), (L, W, .03), dk); box((0, 0, .03), (L - .12, W - .12, .008), back)
    for y in (-.22, .22):
        box((0, y * W / .9, .034), (L - .06, .05, .012), dk)


ROOMS = {"willa_strych": strych}
