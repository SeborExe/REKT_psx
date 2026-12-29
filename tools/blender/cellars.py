"""To, co jest pod miasteczkiem: piwnica pod ołtarzem kościoła i pomieszczenie pod wieżą rybacką.

Zasady jak w houses.py. Znaki na ścianach to wstążki krwi malowane łamanymi w kwadracie 1 x 1.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector, noise

import houses
import kit
import rooms
from houses import BRASS, blood, block, bottle, cam, candles, growth, hanging_lamp, jar, placed, rock_salt, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, heap, lamp, lathe, mesh, metal, planks, rod, sweep, text, timber
from rooms import DARK, LAMP, OAK, PINE, cloth, sheet, soft

GORE = lambda: flat((0.060, 0.0015, 0.0012), .60, .15, .35)
ring = lambda x, y, r, a=0, b=360, n=22: [(x + r * math.cos(math.radians(a + (b - a) * i / n)), y + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
## Znaki: łamane w kwadracie 1 x 1, malowane palcem albo dłonią.
SIGNS = {
    "trzy": [ring(.5, .74, .21), ring(.24, .28, .21), ring(.76, .28, .21), [(.5, .53), (.5, .42)], [(.40, .40), (.5, .46), (.60, .40)]],
    "krzyz": [[(.5, 1.0), (.5, .0)], [(.22, .24), (.78, .24)]],
    "oko": [[(.0, .5), (.2, .70), (.5, .78), (.8, .70), (1.0, .5), (.8, .30), (.5, .22), (.2, .30), (.0, .5)], ring(.5, .5, .17), [(.5, .60), (.5, .40)], [(.5, .86), (.5, 1.0)], [(.22, .82), (.14, .95)], [(.78, .82), (.86, .95)]],
    "wir": [[(.5 + .46 * t * math.cos(t * 17), .5 + .46 * t * math.sin(t * 17)) for t in (i / 46 for i in range(47))]],
    "dol": [[(.5, 1.0), (.5, .02)], [(.24, .28), (.5, .0), (.76, .28)], [(.24, .50), (.5, .22), (.76, .50)], [(.24, .72), (.5, .44), (.76, .72)]],
    "kreski": [[(.10 + .16 * i, .85), (.07 + .16 * i, .15)] for i in range(5)] + [[(.0, .22), (.88, .78)]],
    "drabina": [[(.28, 1.0), (.28, .0)], [(.72, 1.0), (.72, .0)]] + [[(.28, .12 + .19 * i), (.72, .12 + .19 * i)] for i in range(5)],
    "wezel": [ring(.5, .5, .46), [(.5, .96), (.23, .13), (.94, .64), (.06, .64), (.77, .13), (.5, .96)]],
    "runy": [[(.0, .0), (.0, 1.0), (.14, .72)], [(.26, .0), (.26, 1.0)], [(.18, .5), (.34, .62)], [(.46, 1.0), (.46, .0), (.60, .3)], [(.72, 1.0), (.86, .5), (.72, .0)], [(.98, .0), (.98, 1.0), (.88, .8)]],
}


def paint(at, name, w=.028, seed=0, mat=None, drip=True):
    """Znak malowany krwią. at zamienia punkt kwadratu 1 x 1 i odległość od ściany na miejsce w pokoju, w to grubość kreski w metrach."""
    rr, m = random.Random(seed), mat or GORE()
    up = (at(0, 1, 0) - at(0, 0, 0)).length
    for k, line in enumerate(SIGNS[name]):
        pts = [Vector(p) for p in line]
        dense = []
        for a, b in zip(pts, pts[1:]):
            n = max(1, round((b - a).length / .035))
            dense += [a.lerp(b, i / n) for i in range(n)]
        dense.append(pts[-1])
        v, fade = [], rr.uniform(.35, .8)
        for i, p in enumerate(dense):
            q, t = dense[min(i + 1, len(dense) - 1)] - dense[max(i - 1, 0)], i / (len(dense) - 1)
            side = Vector((-q.y, q.x)).normalized() if q.length > 1e-6 else Vector((1, 0))
            h = w / up * (1.15 - fade * t) * rr.uniform(.75, 1.2) * .5
            jit = Vector((rr.uniform(-1, 1), rr.uniform(-1, 1))) * .006
            v += [at(*(p + jit - side * h), .004 + .0006 * k), at(*(p + jit + side * h), .004 + .0006 * k)]
        mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(dense) - 1)], m, "znak")
        if drip:
            for p in rr.sample(dense, min(len(dense), max(1, len(dense) // 7))):
                L, h = rr.uniform(.05, .30) / up, rr.uniform(.004, .008) / up
                mesh([at(p.x - h, p.y, .0046), at(p.x + h, p.y, .0046), at(p.x + h * .5, p.y - L, .0046), at(p.x - h * .5, p.y - L, .0046)], [(0, 1, 2, 3)], m, "zaciek")


def on_wall(f, u, z, size):
    """Kwadrat o boku size na ścianie f, z lewym dolnym rogiem dla patrzącego w (u, z)."""
    turn = -1 if f.side in "NW" else 1
    return lambda a, b, o: Vector(f.p(u + turn * a * size, o, z + b * size))


def on_floor(x, y, size, rot=0.0):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return lambda a, b, o: Vector((x + size * ((a - .5) * c - (b - .5) * s), y + size * ((a - .5) * s + (b - .5) * c), o))


def tagged(state, make, *a, whole=False, **k):
    """Bryły i światła, które widać tylko w ujęciach z tym "stan"."""
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    make(*a, **k)
    for l in kit.LIGHTS[lit:]:
        l["stan"] = state
    for o in set(bpy.data.objects) - before:
        if whole or state or o.type == "LIGHT" or any(m and m.name.startswith("glow") for m in o.data.materials):  # wosk zostaje, gdy świece gasną
            o["stan"] = state


def wall(x0, y0, x1, y1, h, mat, doors=()):
    """Mur wzdłuż dłuższego boku z otworami na przejścia: (od, do, wysokość). Od razu zatrzymuje gracza."""
    along = x1 - x0 > y1 - y0
    at, end = (x0, x1) if along else (y0, y1)
    for a, b, top in list(doors) + [(end, end, 0)]:
        q = (at, y0, a, y1) if along else (x0, at, x1, a)
        bx(q[0], q[1], 0, q[2], q[3], h, mat); block(*q)
        if top:
            q = (a, y0, b, y1) if along else (x0, a, x1, b)
            bx(q[0], q[1], top, q[2], q[3], h, mat)
        at = b


def ladder(x, y, lean, top, w=.26):
    """Drabina oparta w stronę lean = (dx, dy)."""
    side = Vector((-lean[1], lean[0], 0)).normalized() * w
    a, b = Vector((x, y, 0)), Vector((x + lean[0], y + lean[1], top))
    for s in (-1, 1):
        beam(a + side * s, b + side * s, .06, timber(PINE, "z"))
    n = round(top / .30)
    for i in range(n):
        p = a.lerp(b, (i + .8) / n)
        rod(p - side, p + side, .018, timber(OAK, "x"), 8)


def puddle(x, y, r, seed=0, c=(0.012, 0.012, 0.010)):
    rr, n = random.Random(seed), 30
    ph = [rr.uniform(0, 6.28) for _ in range(3)]
    pts = [(x + r * (1 + .25 * math.sin(2 * t + ph[0]) + .13 * math.sin(5 * t + ph[1])) * math.cos(t), y + r * .7 * (1 + .2 * math.sin(3 * t + ph[2])) * math.sin(t), .004) for t in (2 * math.pi * i / n for i in range(n))]
    mesh([(x, y, .005)] + pts, [(0, i + 1, (i + 1) % n + 1) for i in range(n)], flat(c, .04, .02, .2), "kaluza")


# ------------------------------------------------------------ pod kościołem ---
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
    """Pod ołtarzem kościoła (10): korytarz z jednej strony zawalony, a z drugiej dwa pomieszczenia, z beczkami i ze znakami."""
    houses.SOLID.clear()
    h, t = 2.45, .28
    st, floor = kit.stone((0.150, 0.140, 0.128), .75, False), kit.slabs((0.125, 0.118, 0.108), .85, .55)
    X0, X1 = -8.4, 2.6             # korytarz
    B = (-3.3, 1.38, 1.9, 5.7)     # pokój z beczkami
    Z = (2.88, -2.9, 8.9, 2.9)     # pokój ze znakami
    vault = kit.stone((0.120, 0.112, 0.102), .6, False)
    bx(X0 - 1, -1.4, -.1, X1 + .2, 1.4, 0, floor); bx(B[0] - .3, 1.05, -.1, B[2] + .3, B[3] + .3, -.001, floor); bx(X1, Z[1] - .3, -.1, Z[2] + .3, Z[3] + .3, -.002, floor)
    wall(X0 - 1, 1.10, X1, 1.38, h, st, [(-1.15, -.05, 2.02)])
    wall(X0 - 1, -1.38, X1, -1.10, h, st)
    wall(X1, Z[1] - t, Z[0], Z[3] + t, h + .5, st, [(-.62, .62, 2.05)])
    for q in ((B[0] - t, B[1], B[0], B[3] + t), (B[2], B[1], B[2] + t, B[3] + t), (B[0], B[3], B[2], B[3] + t)):
        wall(*q, h, st)
    for q in ((Z[0], Z[3], Z[2] + t, Z[3] + t), (Z[0], Z[1] - t, Z[2] + t, Z[1]), (Z[2], Z[1], Z[2] + t, Z[3])):
        wall(*q, h + .5, st)
    # strop: nad korytarzem kamienny, z otworem po płycie
    hole = (-5.15, -.95, -4.05, .10)
    for q in ((X0 - 1, -1.3, hole[0], 1.3), (hole[2], -1.3, X1 + .1, 1.3), (hole[0], hole[3], hole[2], 1.3), (hole[0], -1.3, hole[2], hole[1])):
        bx(q[0], q[1], h, q[2], q[3], h + .2, vault)
    for a, b, c, d in ((hole[0] - .1, hole[1] - .1, hole[2] + .1, hole[1]), (hole[0] - .1, hole[3], hole[2] + .1, hole[3] + .1), (hole[0] - .1, hole[1], hole[0], hole[3]), (hole[2], hole[1], hole[2] + .1, hole[3])):
        bx(a, b, h, c, d, h + 1.5, vault)
    bx(hole[0], hole[1], h + 1.4, hole[2], hole[3], h + 1.5, flat((0.01, 0.01, 0.01)))
    lamp((-4.6, -.45, h + .9), (1.0, 0.70, 0.42), 22, .25)  # blask świec z kościoła
    bx(B[0] - .3, B[1], h, B[2] + .3, B[3] + .3, h + .2, vault); bx(Z[0], Z[1] - .3, h + .5, Z[2] + .3, Z[3] + .3, h + .7, vault)
    rib = kit.stone((0.185, 0.172, 0.155), .5, False)
    bx(X0 - 1.1, -1.4, 0, X0 - .4, 1.4, h + .2, st)
    for x in (-2.35, .75):  # żebra: filar, filar i spłaszczony łuk
        for s in (-1, 1):
            bx(x - .16, s * 1.10, 0, x + .16, s * .94, 1.75, rib); bx(x - .20, s * 1.10, 0, x + .20, s * .90, .16, rib); block(x - .16, s * 1.10, x + .16, s * .94)
        sweep([(x, 1.02 * math.cos(math.pi * i / 14), 1.72 + .62 * math.sin(math.pi * i / 14)) for i in range(15)], .30, .16, rib, (1, 0, 0))
    for f, y0 in ((1.38, 1), (-0.0, 0)):  # węgary przejść
        if y0:
            for x in (-1.23, .03):
                bx(x - .08, 1.05, 0, x + .08, 1.43, 2.10, rib)
            bx(-1.40, 1.04, 2.02, .20, 1.44, 2.24, rib)
        else:
            for y in (-.70, .70):
                bx(X1 - .05, y - .08, 0, Z[0] + .05, y + .08, 2.12, rib)
            bx(X1 - .06, -.88, 2.05, Z[0] + .06, .88, 2.28, rib)
    ladder(-4.60, -.25, (0, -.62), 3.6); block(-4.95, -1.2, -4.25, -.30)

    # zawał od strony kopalni: głazy, połamane stemple i sól, która wysypała się ze stropu
    rr, salt_ = random.Random(21), rock_salt()
    for i in range(95):
        k = rr.random()
        x, y = -6.55 - 1.9 * k, rr.uniform(-1.0, 1.0)
        z, s = max(0, (k * 2.7 - .15) * rr.uniform(.75, 1.05)), rr.uniform(.26, .60)
        ob = box((x, y, z), (s, s * rr.uniform(.6, 1.1), s * rr.uniform(.5, .9)), st if i % 3 else salt_, rr.uniform(0, 180), rr.uniform(-35, 35), rr.uniform(-35, 35))
    heap((-7.75, 0, 0), 1.35, 2.0, salt_, 5, .9); heap((-6.35, .55, 0), .55, .26, kit.salt(), 7, .8); heap((-6.55, -.45, 0), .50, .22, kit.salt(), 9, .8)
    for a, b in (((-6.1, -.75, .02), (-7.5, .1, 1.7)), ((-6.35, .95, .0), (-6.9, .35, 1.9)), ((-6.7, -.9, 1.35), (-6.5, .85, 1.02))):
        beam(a, b, .17, timber((0.105, 0.066, 0.038), "z"))
    helmet = lathe((0, 0, 0), [(.17, 0), (.15, .012), (.14, .05), (.10, .12), (.03, .15)], metal((0.36, 0.25, 0.05), .62, .5), 16)
    helmet.matrix_world = Matrix.Translation((-5.75, .62, .03)) @ Matrix.Rotation(math.radians(24), 4, "X")
    block(X0 - 2, -1.4, -6.15, 1.4)
    # lampa naftowa pozostawiona przy drabinie i świeca przy przejściu
    lathe((-3.55, -.92, 0), [(.10, 0), (.11, .02), (.06, .05), (.06, .16), (.09, .18), (.02, .24)], BRASS(), 12)
    lathe((-3.55, -.92, .055), [(.055, 0), (.055, .11)], kit.glow((1.0, 0.60, 0.22), 9.0), 12).visible_shadow = False
    lamp((-3.55, -.80, .42), LAMP, 17, .06)
    candles([(1.95, .92, 0), (2.08, .84, 0), (2.02, .98, 0), (2.2, .95, 0)], 8, 3, 2)
    puddle(-1.9, -.45, .55, 2); puddle(1.3, .3, .35, 5)
    smear((-2.4, .1), (-.75, .95), .34, 4); smear((-.75, .95), (-.6, 2.4), .34, 6); smear((-.2, -.05), (2.5, .05), .22, 11)
    S, N = Face("N", -1.10), Face("S", 1.10)
    paint(on_wall(S, .15, 1.0, .62), "dol", .034, 2); paint(on_wall(N, 1.25, .95, .60), "kreski", .045, 5)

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
    E = Face("W", B[2])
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
    hanging_lamp(-.55, 3.55, 1.90, h, 34); blood(-.6, 3.1, .42, 6); blood(1.0, 2.4, .25, 9)
    for i, x in enumerate((-1.9, -1.2, .6)):  # haki w stropie
        rod((x, 4.2 - .2 * i, h), (x, 4.2 - .2 * i, 2.05), .008, IRON(), 6); sweep([(x, 4.2 - .2 * i, 2.05), (x, 4.24 - .2 * i, 1.97), (x, 4.2 - .2 * i, 1.91), (x, 4.15 - .2 * i, 1.96)], .014, .014, IRON(), (1, 0, 0))

    # pokój ze znakami: krąg ze świec, a na końcu kamień z medalionem
    n, s, e, w = Face("S", Z[3]), Face("N", Z[1]), Face("W", Z[2]), Face("E", Z[0])
    for k, (f, u, z, size, sign, th) in enumerate((
            (n, 3.25, .95, 1.15, "wir", .045), (n, 4.70, .80, 1.45, "trzy", .055), (n, 6.45, 1.0, 1.10, "oko", .045), (n, 7.75, .85, .95, "drabina", .04), (n, 3.30, .35, .45, "kreski", .024), (n, 6.55, .40, .42, "runy", .022), (n, 4.75, 2.35, .42, "runy", .022),
            (s, 8.55, .85, 1.15, "wezel", .045), (s, 7.10, .75, 1.45, "krzyz", .060), (s, 5.35, 1.0, 1.05, "dol", .045), (s, 4.10, .90, 1.0, "oko", .042), (s, 7.0, 2.35, .42, "runy", .022), (s, 5.45, .35, .45, "kreski", .024),
            (e, 2.65, .95, 1.0, "wir", .042), (e, -1.45, .90, 1.05, "trzy", .042), (e, 2.55, 2.15, .50, "runy", .024), (e, -1.55, 2.15, .50, "runy", .024),
            (w, 1.25, .95, 1.0, "krzyz", .045), (w, -2.35, .95, 1.0, "wezel", .042))):
        paint(on_wall(f, u, z, size), sign, th * 1.7, 30 + k)
    c = (5.75, 0)
    paint(on_floor(*c, 3.1, 90), "wezel", .070, 71, None, False); paint(on_floor(c[0], c[1], .95, 0), "trzy", .045, 72, None, False)
    ringed = [(c[0] + 1.62 * math.cos(a), c[1] + 1.62 * math.sin(a), 0) for a in (math.radians(18 + 36 * i) for i in range(10))]
    for i, (x, y, _) in enumerate(ringed):  # po trzy świece w każdym wierzchołku, więc zostaje szerokie przejście
        if abs(y) > .5:
            for s in 0, 2:  # 2: medalion już zabrany, ale świece jeszcze się palą
                tagged(s, candles, [(x, y, 0), (x + .10, y + .05, 0), (x + .02, y + .12, 0)], 6, i, 2)
    blood(8.0, .15, .55, 3); smear((5.9, .1), (7.6, .1), .36, 2); blood(c[0], c[1], .30, 12)
    # krzyż z mięsa, taki jak na wyspie, ale głową w dół
    wd = timber((0.075, 0.042, 0.022), "z")
    beam((8.72, 0, .0), (8.72, 0, 2.85), .18, wd); beam((8.72, -.95, .98), (8.72, .95, .98), .16, wd)
    growth([(8.66, .06 * math.sin(i * 1.9), .15 + i * .19, .17 + .05 * math.sin(i * 1.3)) for i in range(15)] + [(8.66, -.88 + i * .176, .98 + .04 * math.sin(i * 2), .145 + .035 * math.cos(i)) for i in range(11)]
           + [(8.72 - .5 * k * abs(math.cos(a)), math.sin(a) * (.35 + .95 * k), .07 * (1 - k), .15 * (1.1 - k)) for a in (-1.5, -.9, -.35, .35, .9, 1.5) for k in (0, .2, .4, .6, .8)])
    mar = kit.stone((0.26, 0.245, 0.225), 1.2, False)
    bx(7.62, -.55, 0, 8.32, .55, .14, mar); bx(7.72, -.42, .14, 8.22, .42, .86, mar); bx(7.64, -.52, .86, 8.30, .52, .96, mar); block(7.55, -.6, 8.9, .6); block(8.42, -1.15, 8.9, 1.15)
    paint(on_wall(Face("W", 7.72), .28, .24, .56), "krzyz", .036, 90)
    lathe((7.97, 0, .96), [(.19, 0), (.21, .025), (.17, .03)], IRON(), 24); heap((7.97, 0, .975), .155, .055, kit.salt(), 4, 1.0)
    tagged(0, medal, (7.93, 0, 1.075), 62, whole=True)
    for s in 0, 2:
        tagged(s, candles, [(7.74, -.42, .96), (7.80, -.30, .96), (7.76, .36, .96), (7.86, .44, .96), (8.18, -.42, .96), (8.20, .40, .96)], 12, 40)
    red = lamp((8.0, .2, 2.4), (1.0, 0.13, 0.05), 7, .5, export=False); red["stan"] = 1
    far = lamp((3.4, 0, 1.9), (0.35, 0.45, 0.8), 3, .5, export=False); far["stan"] = 1
    return dict(offset=(120, -220, 0), map=(870, 520), ambient=(0.020, 0.017, 0.016), fire=False, solid=list(houses.SOLID), start=(-4.60, .42), occluders=[
        (X0 - 1, 1.10, -1.15, 1.38), (-.05, 1.10, X1, 1.38), (X1, Z[1], Z[0], -.62), (X1, .62, Z[0], Z[3])], cameras={
        "pod_drabina": cam((-2.62, .80, 2.16), (-5.55, -.30, .70), 62, (X0, -1.4, -3.75, 1.1), grow=.35),
        "pod_korytarz": cam((-5.85, .74, 2.05), (.80, -.20, .85), 48, (-3.75, -1.4, X1 + .14, 1.24)),
        "pod_beczki": cam((1.62, 1.60, 2.24), (-1.45, 4.35, .62), 66, (-1.45, 1.24, B[2], B[3])),
        "pod_solanka": cam((-.75, 2.55, 2.02), (-2.70, 3.85, .80), 60, (B[0], 1.38, -1.45, B[3])),
        "pod_znaki": cam((3.12, -2.62, 2.72), (6.75, .75, .85), 66, (X1 + .14, Z[1], 6.9, Z[3])),
        "pod_kamien": cam((5.55, 1.75, 2.25), (8.05, -.15, .95), 56, (6.9, Z[1], Z[2], Z[3])),
        "pod_kamien_po": dict(pos=(5.55, 1.75, 2.25), at=(8.05, -.15, .95), fov=56, zone=[], hold=[], stan=2),
        "pod_medalion": dict(pos=(6.95, -.38, 1.52), at=(8.0, .03, 1.04), fov=36, zone=[], hold=[]),
        "pod_ciemno": dict(pos=(3.12, -2.62, 2.72), at=(6.75, .75, .85), fov=66, zone=[], hold=[], stan=1)})


def medal(at, lean):
    """Medalion z brązu: na środku krzyż głową w dół. Odchylony o lean stopni od ziemi, przodem na zachód."""
    before = set(bpy.data.objects)
    br, dk = metal((0.22, 0.135, 0.045), .66, .38), metal((0.05, 0.033, 0.018), .7, .5)
    lathe((0, 0, -.008), [(.0, 0), (.098, 0), (.104, .004), (.104, .016), (.096, .020), (.086, .017), (.084, .013), (.0, .013)], br, 40)
    bx(-.056, -.009, .013, .060, .009, .020, br); bx(-.036, -.034, .013, -.018, .034, .0197, br)
    for i in range(24):
        a = 2 * math.pi * i / 24
        lathe((.0725 * math.cos(a), .0725 * math.sin(a), .012), [(.005, 0), (.004, .004), (.0, .005)], dk, 6)
    M = Matrix.Translation(at) @ Matrix.Rotation(math.radians(-lean), 4, "Y")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


# ---------------------------------------------------------------- pod wieżą ---
def cracked(f, u0, u1, z1, u, z, w, h, mat, rough, depth=.42, seed=5):
    """Ściana z wyrwą: poszarpany otwór o środku (u, z), za nim wnęka."""
    rr, n = random.Random(seed), 60
    rim, edge = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        k = 1 + .20 * math.sin(3 * a + 1) + .12 * math.sin(7 * a) + rr.uniform(-.10, .10)
        rim.append((u + w / 2 * k * math.cos(a), z + h / 2 * k * math.sin(a)))
        c, s = math.cos(a), math.sin(a)
        t = min((u1 - u) / c if c > 1e-6 else (u0 - u) / c if c < -1e-6 else 1e9, (z1 - z) / s if s > 1e-6 else -z / s if s < -1e-6 else 1e9)
        edge.append((u + t * c, z + t * s))
    corners = [(u0, 0), (u1, 0), (u1, z1), (u0, z1)]
    v = [f.p(a, 0, b) for a, b in rim] + [f.p(a, 0, b) for a, b in edge] + [f.p(a, -depth, b) for a, b in rim] + [f.p(a, 0, b) for a, b in corners]
    q = []
    for i in range(n):
        k = (i + 1) % n
        q += [(i, k, n + k, n + i), (i, 2 * n + i, 2 * n + k, k)]
        for c, (a, b) in enumerate(corners):  # trójkąt w rogu ściany, przez który przechodzi granica promieni
            p0, p1 = edge[i], edge[k]
            if abs(p0[0] - p1[0]) > 1e-6 and abs(p0[1] - p1[1]) > 1e-6 and min(p0[0], p1[0]) - 1e-6 <= a <= max(p0[0], p1[0]) + 1e-6 and min(p0[1], p1[1]) - 1e-6 <= b <= max(p0[1], p1[1]) + 1e-6:
                q.append((n + i, n + k, 3 * n + c))
    cut = [k for k in q if 2 * n <= max(k) < 3 * n and len(k) == 4]
    mesh(v, [k for k in q if k not in cut], mat, "wyrwa"); mesh(v, cut, rough, "przekroj")
    dark = flat((0.012, 0.010, 0.009), .95)
    for i in range(9):  # pęknięcia rozchodzące się od wyrwy
        a = 2 * math.pi * i / 9 + rr.uniform(-.2, .2)
        p = Vector((u + w * .52 * math.cos(a), z + h * .52 * math.sin(a)))
        pts = [p]
        for _ in range(rr.randint(4, 7)):
            a += rr.uniform(-.55, .55)
            pts.append(pts[-1] + Vector((math.cos(a), math.sin(a))) * rr.uniform(.09, .20))
        r = []
        for k, p in enumerate(pts):
            d = pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]
            m = Vector((-d.y, d.x)).normalized() * .016 * (1 - k / len(pts))
            r += [f.p(*(p - m).to_2d().to_tuple()[:1], .003, (p - m).y), f.p((p + m).x, .003, (p + m).y)]
        mesh(r, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(pts) - 1)], dark, "rysa")
    return rim


def pod_wieza():
    """Pod wieżą rybacką (3): brudna nora, a w pękniętej ścianie tablica i trzy puste miejsca."""
    houses.SOLID.clear()
    x0, x1, y0, y1, h = -2.7, 2.7, -2.1, 2.1, 2.35
    st, mud = kit.stone((0.135, 0.122, 0.104), .6, False), flat((0.070, 0.055, 0.040), .72, 1.0, .65)
    grime = kit.plaster((0.135, 0.120, 0.090), (0.085, 0.060, 0.045), .50)
    v, f_, a, b = [], [], 48, 38
    for i in range(a + 1):
        for j in range(b + 1):
            x, y = x0 - .1 + (x1 - x0 + .2) * i / a, y0 - .1 + (y1 - y0 + .2) * j / b
            v.append((x, y, .030 * noise.noise(Vector((x * 1.5, y * 1.5, 3))) + .014 * noise.noise(Vector((x * 5, y * 5, 1))) - .012))
    for i in range(a):
        for j in range(b):
            k = i * (b + 1) + j
            f_.append((k, k + b + 1, k + b + 2, k + 1))
    mesh(v, f_, mud, "ziemia", True)
    for q in ((x0 - .3, y0 - .3, x0, y1 + .3), (x0, y1, x1 + .3, y1 + .3), (x0, y0 - .3, x1 + .3, y0)):
        wall(*q, h, grime if q[0] == x0 and q[1] > 0 else st)
    block(x1 - .02, y0 - 1, x1 + 1, y1 + 1)
    E, N, S, W = Face("W", x1), Face("S", y1), Face("N", y0), Face("E", x0)
    cracked(E, y0, y1, h, .15, 1.14, 1.10, 1.26, grime, kit.stone((0.105, 0.085, 0.065), .4, False))
    # wnęka z tablicą
    slate, cut = kit.stone((0.095, 0.092, 0.090), 2.5, False), flat((0.60, 0.53, 0.38), .8, .1, .3)
    bx(x1 + .02, -1.0, .2, x1 + .9, 1.3, .30, st); bx(x1 + .40, -1.0, .2, x1 + .9, 1.3, 2.2, st); bx(x1 + .02, -1.0, 1.95, x1 + .9, 1.3, 2.2, st)
    for y in (-1.0, 1.0):
        bx(x1 + .02, y, .2, x1 + .9, y + .3, 2.2, st)
    bx(x1 + .33, -.28, .70, x1 + .42, .58, 1.56, slate)
    P = Face("W", x1 + .33)
    ir, hollow = metal((0.30, 0.21, 0.09), .66, .42), flat((0.008, 0.007, 0.006), .95)
    for u in (.40, .15, -.10):
        lathe(P.p(u, 0, 1.33), [(.112, 0), (.112, .018), (.094, .022), (.092, .004), (.0, .004)], ir, 30, (-1, 0, 0)); lathe(P.p(u, .005, 1.33), [(.090, 0), (.0, .001)], hollow, 30, (-1, 0, 0))
        P.box(u - .012, u + .012, .003, .008, 1.27, 1.39, metal((0.10, 0.07, 0.035), .7, .5)); P.box(u - .04, u + .04, .003, .008, 1.295, 1.315, metal((0.10, 0.07, 0.035), .7, .5))
    for k, line in enumerate(("TRZY MEDALIONY", "BY ZEJŚĆ", "NA DNO")):
        P.text(line, .15, 1.115 - k * .135, .078 if k == 0 else .098, cut, .006)
    for u, z in ((-.24, .74), (.54, .74), (-.24, 1.52), (.54, 1.52)):
        lathe(P.p(u, 0, z), [(.018, 0), (.014, .010), (.0, .014)], IRON(), 10, (-1, 0, 0))
    candles([(x1 + .20, -.32, .30), (x1 + .16, -.20, .30), (x1 + .22, .60, .30)], 0, 5); lamp((x1 + .12, .52, .86), LAMP, 9, .05); lamp((x1 + .10, -.26, .80), LAMP, 5, .05)
    for i in range(16):  # gruz, który wypadł ze ściany
        rr = random.Random(100 + i)
        s_ = rr.uniform(.05, .17)
        box((x1 - .12 - .5 * rr.random() ** 1.6, .15 + rr.uniform(-.65, .65), .0), (s_, s_ * .8, s_ * .7), st, rr.uniform(0, 180), rr.uniform(-20, 20), rr.uniform(-20, 20))
    # zadrapania: nisko, po cztery pazury
    rr, claw = random.Random(3), flat((0.36, 0.31, 0.23), .9, .4, .4)
    for i in range(11):
        u, z, L = rr.uniform(-.75, 1.05), rr.uniform(.18, .52), rr.uniform(.12, .26)
        for k in range(4):
            E.beam(u + k * .022, z + L, u + k * .022 + .03, z, .006, claw, .003)
    # drabina i klapa, przez którą zagląda księżyc
    ladder(-1.95, -.95, (-.42, 0), 2.9); block(x0, -1.3, -1.85, -.6)
    hole = (-2.62, -1.45, -1.72, -.45)
    plank = planks((0.085, 0.058, 0.036), .2, "y")
    for q in ((x0 - .1, y0 - .1, hole[0], y1 + .1), (hole[2], y0 - .1, x1 + .1, y1 + .1), (hole[0], y0 - .1, hole[2], hole[1]), (hole[0], hole[3], hole[2], y1 + .1)):
        bx(q[0], q[1], h, q[2], q[3], h + .1, plank)
    for q in ((hole[0] - .1, hole[1] - .1, hole[2] + .1, hole[1]), (hole[0] - .1, hole[3], hole[2] + .1, hole[3] + .1), (hole[0] - .1, hole[1], hole[0], hole[3]), (hole[2], hole[1], hole[2] + .1, hole[3])):
        bx(q[0], q[1], h, q[2], q[3], h + .8, st)
    lamp((-2.15, -.95, 3.4), COLD, 95, .20)
    for x in (-1.0, .45, 1.9):
        beam((x, y0, h - .06), (x, y1, h - .06), .14, timber((0.075, 0.048, 0.028), "y"))
    # legowisko: materac, koc, butelki
    old = cloth((0.19, 0.165, 0.115))
    soft((-1.45, y1 - .55, .0), (1.85, .86, .15), old, 3, .05)
    sheet(-1.75, y1 - 1.02, -.62, y1 - .18, lambda x, y: .165 + .03 * math.sin(x * 7 + y * 3), cloth((0.065, 0.075, 0.060)), 9, .05, 26); soft((-2.1, y1 - .52, .15), (.36, .52, .11), cloth((0.23, 0.20, 0.15)), -7, .05); block(x0, y1 - 1.05, -.45, y1)
    blood(-1.2, y1 - .5, .20, 4, .152)
    glasses = ((0.012, 0.03, 0.016), (0.06, 0.028, 0.008), (0.03, 0.018, 0.01))
    for i, (x, y) in enumerate(((-.28, 1.72), (-.16, 1.88), (-.08, 1.62), (.08, 1.80), (-.34, 1.35), (.22, 1.92))):
        bottle(x, y, .0, glasses[i % 3], .28)
    for i, (x, y, a) in enumerate(((-.55, .62, 30), (.35, 1.15, 110), (-1.1, .25, -20), (1.4, -1.0, 65), (.62, .35, 200))):
        o = lathe((0, 0, 0), [(.036, 0), (.038, .01), (.038, .15), (.014, .20), (.013, .27)], flat(glasses[i % 3], .16, .05, .3), 12)
        o.matrix_world = Matrix.Translation((x, y, .035)) @ Matrix.Rotation(math.radians(a), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "Y")
    # śmieci: skrzynie, sieć, szmaty, kości, woda pod ścianą
    kit.crate(2.15, -1.62, 0, .62, 12); kit.crate(1.42, -1.72, 0, .52, -8); kit.crate(2.10, -1.66, .62, .44, 28); block(1.12, y0, x1, -1.25)
    houses.net(.35, -1.62, .46, 4); block(-.05, y0, .78, -1.28)
    # skrzynka przy drabinie, a na niej otwarty notatnik brata i ogarek
    kit.crate(-.56, -1.74, 0, .54, 4); block(-.86, y0, -.26, -1.44)
    cover, page = flat((0.075, 0.022, 0.014), .6), flat((0.52, 0.47, 0.35), .9, .1, .25)
    c_, s_ = math.cos(math.radians(168)), math.sin(math.radians(168))
    for u, dz, sz, m in ((0, 0, (.34, .23, .012), cover), (-.080, .012, (.155, .21, .012), page), (.080, .012, (.155, .21, .012), page)):
        box((-.52 + u * c_, -1.68 + u * s_, .54 + dz), sz, m, 168)
    candles([(-.74, -1.86, .54)], 0, 3); lamp((-.70, -1.76, .84), LAMP, 9, .04)
    for i, (x, y, r_) in enumerate(((-.35, -.15, 20), (.95, .85, 75), (-1.25, .15, 130))):
        sheet(x - .28, y - .20, x + .28, y + .20, lambda px, py: .035, cloth(((0.11, 0.085, 0.06), (0.10, 0.03, 0.025), (0.07, 0.07, 0.075))[i]), 20 + i, .075, 18)
    bone = flat((0.42, 0.37, 0.27), .6, .3, .4)
    for x, y, a, L in ((1.35, .05, 25, .22), (1.52, .22, 100, .16), (1.15, -.35, 160, .19), (1.75, -.55, 60, .14)):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * L / 2
        p = Vector((x, y, .025))
        rod(p - d, p + d, .010, bone, 8)
        for s_ in (-1, 1):
            for k in (-1, 1):
                kit.lathe(p + d * s_ + Vector((-d.y, d.x, 0)).normalized() * .012 * k - Vector((0, 0, .014)), [(.0, 0), (.014, .008), (.014, .018), (.0, .026)], bone, 8)
    puddle(-.55, -.85, .62, 6); puddle(1.0, 1.55, .36, 9); blood(1.95, .10, .26, 7, .012); smear((2.35, .15), (1.2, -.1), .20, 8)
    N.beam(-2.4, 1.9, -.9, 1.75, .03, IRON(), .05)
    for i in range(3):  # zacieki
        N.box(.2 + i * .55, .32 + i * .6, 0, .004, .0, 1.5 + .25 * i, flat((0.030, 0.034, 0.020), .35, .1, .6))
    hanging_lamp(.45, .35, 1.88, h, 24)
    return dict(offset=(240, -220, 0), map=(560, 742), ambient=(0.020, 0.018, 0.016), fire=False, solid=list(houses.SOLID), start=(-1.45, -.95), occluders=[], cameras={
        "nora_drabina": cam((2.42, 1.72, 2.12), (-1.55, -.75, .60), 62, (x0, y0, .25, y1)),
        "nora_sciana": cam((-1.00, -1.72, 2.06), (2.15, .42, .80), 56, (.25, y0, x1, y1)),
        "nora_tablica": dict(pos=(1.55, .02, 1.19), at=(2.95, .15, 1.05), fov=42, zone=[], hold=[])})


ROOMS = {"podziemia": podziemia, "pod_wieza": pod_wieza}
