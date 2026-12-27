"""Wielka willa (17), parter: jedno połączone wnętrze bez drzwi po drodze.

Od wejścia (południe) widać wielkie schody, zastawione barykadą. Za nimi, pod galerią, są zamknięte drzwi do piwnicy.
Na prawo (wschód) prowadzi korytarz do pokoju z kominkiem, na lewo jest biblioteka, a z obu wychodzi się do tej samej jadalni na północy.

Zasady jak w houses.py i cellars.py. Każde pomieszczenie ma własne ściany grubości T, a przejścia to dziury w obu sąsiednich.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
from cellars import ladder
from houses import BRASS, blood, block, bottle, cabinet, cam, candles, frame, lancet, oil_lamp, paper, placed, plate, smear, stained, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, material, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, sheet, wallpaper

T = .15
WALLS = []      # ściany zasłaniają widok, więc trafiają też do occluders


@material
def chequer(g, a, b, size=.62):
    """Kamienna posadzka w szachownicę, wypolerowana i wydeptana."""
    pos = g.pos()
    s = g.n("SeparateXYZ", {0: pos})
    q = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", s.outputs[0], math.pi / size)), g.math("SINE", g.math("MULTIPLY", s.outputs[1], math.pi / size)))
    n = g.noise(pos, 3.5, 8.0, .7)
    k = g.step(n, .3, .72, .55, 1.25)
    col = g.mix(g.step(q, -.02, .02), a, b)
    col = g.mix(1.0, col, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    edge = [g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", s.outputs[i], math.pi / size))) for i in (0, 1)]
    gap = g.step(g.math("MINIMUM", *edge), .015, .04)
    g.out(g.mix(gap, (0.012, 0.011, 0.010), col), g.step(n, .35, .7, .22, .55), g.bump(gap, .35, .006))


def side(f, a, b, h, mat, gaps=(), wains=None, trim=None, top=1.0, dark=True):
    """Ściana wzdłuż f od a do b. gaps: (od, do, wysokość do nasady łuku, strzałka łuku), strzałka 0 to proste nadproże."""
    ax = "x" if f.side in "NS" else "y"
    at = a
    for u0, u1, z, rise in sorted(gaps) + [(b, b, 0, 0)]:
        if u0 > at:
            f.box(at, u0, -T, 0, 0, h, mat)
            p, q = f.p(at, -T, 0), f.p(u0, 0, 0)
            block(p[0], p[1], q[0], q[1]); WALLS.append(houses.SOLID[-1])
            if wains:
                f.box(at, u0, 0, .022, 0, top, wains); f.box(at, u0, 0, .05, top - .02, top + .04, timber(DARK, ax))
            if dark:
                f.box(at, u0, 0, .036, 0, .14, timber(DARK, ax))
        if u1 > u0:
            n = 12 if rise else 1
            half, mid = (u1 - u0) / 2, (u0 + u1) / 2
            c = [(u0 + (u1 - u0) * i / n, z + rise * math.sqrt(max(0, 1 - ((u0 + (u1 - u0) * i / n - mid) / half) ** 2))) for i in range(n + 1)]
            for (ua, za), (ub, zb) in zip(c, c[1:]):
                mesh([f.p(ua, -T, za), f.p(ub, -T, zb), f.p(ub, 0, zb), f.p(ua, 0, za), f.p(ua, -T, h), f.p(ub, -T, h), f.p(ub, 0, h), f.p(ua, 0, h)], kit.BOX_F, mat, "nadproze")
            if trim:
                rim(f, u0, u1, z, rise, trim)
        at = u1


def rim(f, u0, u1, z, rise, mat, w=.17, o=.03):
    """Rama wokół przejścia albo ślepego łuku."""
    half, mid = (u1 - u0) / 2 + w / 2, (u0 + u1) / 2
    d = Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0))
    for s in (-1, 1):
        f.box(mid + s * (half - w / 2), mid + s * (half + w / 2), 0, o + .045, 0, z, mat)
        f.box(mid + s * (half - w / 2 - .02), mid + s * (half + w / 2 + .02), 0, o + .075, z - .05, z + .06, mat)
    if rise:
        sweep([f.p(mid + half * math.cos(math.pi * i / 14), o, z + (rise + w / 2) * math.sin(math.pi * i / 14)) for i in range(15)], w, .09, mat, d)
    else:
        f.box(u0 - w - .05, u1 + w + .05, 0, o + .06, z, z + .2, mat)


def floor_and_ceiling(x0, x1, y0, y1, h, floor, ceiling, beams=(), axis="y"):
    bx(x0 - T, y0 - T, -.1, x1 + T, y1 + T, 0, floor)
    bx(x0 - T, y0 - T, h, x1 + T, y1 + T, h + .1, ceiling)
    for q in beams:
        m = timber((0.085, 0.050, 0.028), axis)
        bx(q - .09, y0, h - .2, q + .09, y1, h, m) if axis == "y" else bx(x0, q - .09, h - .2, x1, q + .09, h, m)


def sconce(f, u, z, power=34, two=True):
    """Kinkiet z jedną albo dwiema świecami. power 0: wypalony."""
    br = BRASS()
    lathe(f.p(u, 0, z), [(.07, 0), (.06, .015), (.02, .03)], br, 14, Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0)))
    for s in ((-1, 1) if two else (0,)):
        sweep([f.p(u, .02, z), f.p(u + s * .06, .09, z - .06), f.p(u + s * .11, .15, z - .02), f.p(u + s * .11, .16, z + .05)], .016, .016, br)
        q = Vector(f.p(u + s * .11, .16, z + .05))
        lathe(q, [(.036, 0), (.040, .012), (.015, .02)], br, 10); lathe(q, [(.015, .015), (.014, .12)], flat((0.55, 0.50, 0.38), .5), 8)
        if power:
            lathe(q, [(.003, .125), (.010, .14), (.006, .165), (.001, .18)], glow((1.0, 0.66, 0.28), 30.0), 8).visible_shadow = False
    if power:
        lamp(f.p(u, .24, z + .24), LAMP, power, .08)


def prefab(make, *a):
    """Mebel zbudowany raz, przodem na południe wokół (0, 0). stamp() stawia jego kopie."""
    before = set(bpy.data.objects)
    make(*a)
    bpy.context.view_layer.update()
    obs = [o for o in bpy.data.objects if o not in before]
    return [(o, o.matrix_world.copy()) for o in obs]


def stamp(parts, x, y, rot=0.0, z=0.0, tilt=None, k=1.0):
    M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    if tilt:
        M = M @ Matrix.Rotation(math.radians(tilt[1]), 4, tilt[0])
    M = M @ Matrix.Diagonal((1, 1, k, 1))
    for o, m in parts:
        c = o.copy()
        bpy.context.scene.collection.objects.link(c)
        c.matrix_world = M @ m


def discard(*prefabs):
    for parts in prefabs:
        for o, _ in parts:
            bpy.data.objects.remove(o)


def lifted(z, make, *a):
    before = set(bpy.data.objects)
    make(*a)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = Matrix.Translation((0, 0, z)) @ o.matrix_world


def runner(x0, y0, x1, y1, c, z=.0):
    """Chodnik ze złotym szlakiem."""
    for q, m, k in ((0, (0.20, 0.145, 0.06), .006), (.07, c, .009), (.15, (0.20, 0.145, 0.06), .011), (.18, tuple(v * 1.1 for v in c), .013)):
        bx(x0 + q, y0 + q, z, x1 - q, y1 - q, z + k, cloth(m))


def stool(x, y, z, h, r=.05):
    """Tralka."""
    return lathe((x, y, z), [(r * .75, 0), (r * .75, h * .06), (r * .45, h * .12), (r, h * .36), (r * .42, h * .62), (r * .5, h * .78), (r * .75, h * .92), (r * .75, h)], timber(DARK, "z"), 8)


def tall_window(f, u, z=.9, w=1.15, h=2.3, color=(0.075, 0.020, 0.024), power=20):
    rooms.window(f, u, z, w, h, color); lamp(f.p(u, .34, z + h * .55), COLD, power * .7, .35)


# ------------------------------------------------------------------- meble ---
def shrouded(L, D, top, seed, back=None):
    """Mebel pod prześcieradłem: płaski blat na wysokości top, a płótno spływa do podłogi. back: wysokość oparcia od północy."""
    linen = cloth((0.36, 0.34, 0.29))

    def z(x, y):
        out = max(abs(x) - L / 2, abs(y) - D / 2, 0)
        high = top + ((back - top) * min(1, max(0, (y - D / 2 + .22) / .10)) if back else 0)
        fold = .035 * math.sin(math.atan2(y, x) * 15 + seed)
        return max(.02, high - max(5.2, (back or top) / .15) * max(0, out - .02 + fold * min(1, out * 9)))
    sheet(-L / 2 - .24, -D / 2 - .24, L / 2 + .24, D / 2 + .24, z, linen, seed, .012, 44, .008)


def wheel(x, y, z, r, axis):
    """Koło ze szprychami."""
    ir, a = IRON(), Vector(axis).normalized()
    s = a.cross(Vector((0, 0, 1))).normalized()
    o = Vector((x, y, z))
    p = lambda t, q=r: o + (s * math.cos(t) + Vector((0, 0, 1)) * math.sin(t)) * q
    sweep([p(2 * math.pi * i / 22) for i in range(22)], .018, .018, ir, tuple(a), closed=True)
    for i in range(6):
        rod(o, p(math.pi * i / 3), .006, ir, 6)


def pram():
    """Dziecięcy wózek z budą."""
    body, ir = cloth((0.050, 0.046, 0.060)), IRON()
    for s in (-1, 1):
        for y in (-.24, .24):
            wheel(s * .22, y, .17, .16, (1, 0, 0))
        rod((s * .21, -.24, .17), (s * .17, .06, .42), .010, ir); rod((s * .21, .24, .17), (s * .17, -.06, .42), .010, ir)
    v, f, n, m = [], [], 9, 8
    for i in range(n + 1):
        t = i / n
        for j in range(m + 1):
            a = math.pi * j / m
            w = .19 * (1 - .5 * abs(2 * t - 1) ** 3)
            v.append((w * math.cos(a), -.40 + .80 * t, .66 - .26 * math.sin(a) * (1 - .55 * abs(2 * t - 1) ** 3)))
    for i in range(n):
        for j in range(m):
            k = i * (m + 1) + j
            f.append((k, k + 1, k + m + 2, k + m + 1))
    mesh(v, f, body, "gondola", True).modifiers.new("t", "SOLIDIFY").thickness = .012
    for i in range(5):  # pałąki budy
        t = math.radians(8 + 28 * i)
        sweep([(.19 * math.cos(math.pi * q / 8), .16 + .24 * math.cos(t) * math.sin(math.pi * q / 8), .66 + .30 * math.sin(t) * math.sin(math.pi * q / 8)) for q in range(9)], .012, .012, body)
    v, f = [], []
    for i in range(5):
        t = math.radians(8 + 28 * i)
        v += [(.19 * math.cos(math.pi * q / 8), .16 + .24 * math.cos(t) * math.sin(math.pi * q / 8), .66 + .30 * math.sin(t) * math.sin(math.pi * q / 8)) for q in range(9)]
    for i in range(4):
        for q in range(8):
            k = i * 9 + q
            f.append((k, k + 1, k + 10, k + 9))
    mesh(v, f, body, "buda", True).modifiers.new("t", "SOLIDIFY").thickness = .010
    for s in (-1, 1):
        rod((s * .17, -.38, .62), (s * .17, -.62, .92), .009, ir)
    rod((-.17, -.62, .92), (.17, -.62, .92), .016, timber(OAK, "x"))


def telephone(x, y, z):
    bk, br = flat((0.012, 0.011, 0.011), .25, .1, .3), BRASS()
    box((x, y, z), (.17, .15, .05), bk); lathe((x, y, z + .05), [(.05, 0), (.03, .05), (.028, .10)], bk, 12)
    lathe((x, y + .06, z + .06), [(.045, 0), (.045, .006), (.012, .007)], br, 16, (0, .8, .6))
    # słuchawka zdjęta z widełek, zwisa na sznurze
    sweep([(x + .05, y + .02, z + .03), (x + .20, y + .12, z + .02), (x + .30, y + .27, z - .10), (x + .31, y + .29, z - .42)], .012, .012, bk)
    rod((x + .31, y + .29, z - .42), (x + .31, y + .29, z - .60), .014, bk)
    for k in (-.42, -.60):
        lathe((x + .31, y + .31, z + k), [(.032, 0), (.030, .02), (.012, .03)], bk, 12, (0, -1, 0))


def family(p, f, u, z):
    """Portret rodziny: cztery postacie, a ojcu ktoś wydłubał twarz."""
    f.box(u - .62, u + .62, 0, .04, z - .06, z + .92, timber((0.24, 0.16, 0.05), "y")); f.box(u - .55, u + .55, .04, .045, z, z + .86, flat((0.034, 0.028, 0.022), .5))
    skin, hole = flat((0.22, 0.155, 0.11), .6, .2, .6), flat((0.006, 0.005, 0.005), .95)
    for k, (a, top, w, c) in enumerate(((-.30, .72, .15, (0.020, 0.020, 0.026)), (.0, .62, .13, (0.075, 0.030, 0.032)), (.24, .44, .10, (0.10, 0.085, 0.075)), (.42, .36, .085, (0.045, 0.055, 0.07)))):
        mesh([p(u + a + x, .047 + k * .001, z + y) for x, y in ((-w, 0), (w, 0), (w * .95, top - .28), (w * .5, top - .17), (-w * .5, top - .17), (-w * .95, top - .28))], [tuple(range(6))], flat(c, .6), "postac")
        r = .062 if k < 2 else .050
        q = [p(u + a + r * math.cos(math.pi * i / 9), .048 + k * .001, z + top - .08 + r * 1.35 * math.sin(math.pi * i / 9)) for i in range(18)]
        mesh(q, [tuple(range(18))], hole if k == 0 else skin, "twarz")


# --------------------------------------------------------------------- hol ---
X, Y0, Y1, H = 4.6, -9.0, 2.2, 5.2
STAIRS = (1.5, -2.8, .6, 14, 2.6)   # pół szerokości, początek, koniec, stopnie, wysokość galerii


def great_stairs():
    """Schody na galerię: czerwony chodnik, tralki i słupy z lampami."""
    w, y0, y1, n, top = STAIRS
    d, r = (y1 - y0) / n, top / n
    dk, step = timber(DARK, "x"), timber((0.095, 0.050, 0.028), "x")
    red = cloth((0.105, 0.013, 0.016))
    gold = cloth((0.20, 0.145, 0.06))
    for i in range(n):
        y, z = y0 + i * d, (i + 1) * r
        bx(-w, y, 0, w, y1, z - .03, planks((0.070, 0.036, 0.020), .2, "x", .5)); bx(-w, y - .03, z - .03, w, y + d, z, step)
        for a, m, k in ((.98, gold, .004), (.92, red, .007)):
            bx(-a, y - .034 - k, z - r, a, y - .03, z, m); bx(-a, y - .036 - k, z, a, y + d, z + k, m)
        for s in (-1, 1):
            for q in (.25, .75):
                stool(s * (w - .08), y + q * d, z, .78)
    for s in (-1, 1):
        beam((s * (w - .08), y0, r + .80), (s * (w - .08), y1, top + .80), .13, dk, .09)
        # boki schodów w kasetonach
        F = Face("E" if s > 0 else "W", s * w)
        F.box(y0, y1, 0, .03, 0, .16, timber(DARK, "y"))
        beam(F.p(y0, .02, r - .06), F.p(y1, .02, top - .06), .05, dk, .16)
        for i in range(2, n, 3):
            F.box(y0 + i * d, y0 + i * d + .07, 0, .035, .1, i * r, timber(DARK, "z"))
        # słup z lampą, jak posąg u stóp schodów
        x = s * (w + .06)
        bx(x - .15, y0 - .28, 0, x + .15, y0 + .02, 1.16, timber(DARK, "z")); bx(x - .19, y0 - .32, 1.16, x + .19, y0 + .06, 1.23, dk); bx(x - .19, y0 - .32, 0, x + .19, y0 + .06, .14, dk)
        lathe((x, y0 - .13, 1.23), [(.09, 0), (.05, .05), (.03, .22), (.06, .30), (.03, .36), (.05, .44)], BRASS(), 14)
        lathe((x, y0 - .13, 1.67), [(.05, 0), (.13, .08), (.15, .17), (.11, .27), (.05, .31)], glow((1.0, 0.58, 0.22), 3.2), 16).visible_shadow = False
        lamp((x, y0 - .13, 1.86), LAMP, 22, .14)
    block(-w - .22, y0 - .30, w + .22, y1); WALLS.append((-w, y0 + 1.5, w, y1))


def gallery():
    """Piętro nad holem: strop na słupach i łukach, balustrada, witraż, zamknięte pokoje."""
    w, _, y0, _, top = STAIRS
    st = kit.stone((0.165, 0.155, 0.140), 1.4, False)
    bx(-X, y0, top - .16, X, Y1, top, planks((0.105, 0.058, 0.032), .18, "x", .5))
    bx(-X, y0 - .05, top - .20, -w, y0 + .05, top + .02, timber(DARK, "x")); bx(w, y0 - .05, top - .20, X, y0 + .05, top + .02, timber(DARK, "x"))
    f = Face("S", y0)
    for s in (-1, 1):
        a, b = sorted((s * (w + .32), s * X))
        half, mid = (b - a) / 2, (a + b) / 2
        for i in range(12):  # łuk pod galerią
            q = [(a + (b - a) * (i + k) / 12, 1.70 + .62 * math.sqrt(max(0, 1 - ((a + (b - a) * (i + k) / 12 - mid) / half) ** 2))) for k in (0, 1)]
            mesh([(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[1][0], y0 + .28, q[1][1]), (q[0][0], y0 + .28, q[0][1]), (q[0][0], y0, top - .1), (q[1][0], y0, top - .1), (q[1][0], y0 + .28, top - .1), (q[0][0], y0 + .28, top - .1)], kit.BOX_F, st, "luk")
        x = s * (w + .17)
        bx(x - .17, y0, 0, x + .17, y0 + .28, top - .1, st); block(x - .17, y0, x + .17, y0 + .28)
        for i in range(15):
            stool(s * (w + .12 + (X - w - .2) * i / 14), y0 + .02, top, .86)
        u0, u1 = sorted((s * w, s * X))
        bx(u0, y0 - .05, top + .86, u1, y0 + .09, top + .94, timber(DARK, "x"))
    N = Face("S", Y1)
    lead = metal((0.05, 0.05, 0.055), .4, .5)
    for u, h in ((-1.05, 1.05), (0, 1.35), (1.05, 1.05)):
        lancet(N, u, 3.12, .84, h, stained((0.20, 0.018, 0.016), (0.20, 0.12, 0.025), (0.018, 0.055, 0.15)), lead)
    lamp((0, Y1 - .5, 4.05), (0.95, 0.55, 0.42), 30, .5); lamp((0, Y1 - .9, 3.4), COLD, 20, .5)
    for u in (-3.3, 3.3):
        lifted(top, rooms.door, N, u, 1.0, 2.05)


def barricade():
    """Wszystko, co dało się znieść z pokojów na parterze, i deski przybite w poprzek."""
    w, y0, _, n, top = STAIRS
    d, r = (STAIRS[2] - y0) / n, top / n
    wd, new = planks((0.115, 0.064, 0.036), .16, "x", .5), planks((0.19, 0.135, 0.085), .2, "x")
    z = lambda y: (math.floor((y - y0) / d) + 1) * r
    chair = prefab(rooms.chair, 0, 0, 0)
    before = set(bpy.data.objects)
    cabinet(1.55, .95, .50, None, 2)       # szafa przewrócona na bok w poprzek stopni
    M = Matrix.Translation((-.45, y0 + 1.30, z(y0 + 1.0) + .02)) @ Matrix.Rotation(math.radians(-7), 4, "Z") @ Matrix.Rotation(math.radians(12), 4, "Y")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world
    box((.82, y0 + .95, z(y0 + .75)), (.80, .62, .66), planks((0.13, 0.085, 0.05), .15, "z"), 13); box((.70, y0 + 1.0, z(y0 + .75) + .66), (.55, .44, .38), wd, -17)
    box((-.10, y0 + .55, z(y0 + .3)), (1.75, .06, .82), wd, 5, 24)      # blat stołu na sztorc
    for x, y, q, rot, tilt in ((-1.0, .62, .55, 30, ("X", 158)), (.35, 1.45, 1.5, -40, ("X", 172)), (1.02, .40, .42, 70, ("Y", 96)), (-.75, 1.35, 1.62, 110, ("X", 120))):
        stamp(chair, x, y0 + y, rot, z(y0 + y) + q, tilt)
    discard(chair)
    for i, (a, b, y) in enumerate(((.62, .48, -.16), (.80, 1.02, -.19), (1.34, 1.18, -.17), (1.62, 1.86, -.15), (.30, 1.55, -.23))):
        beam((-w - .05, y0 + y, a), (w + .05, y0 + y, b), .19 if i < 4 else .15, new, .035)
    for x, rot in ((-1.05, 12), (-.35, -8), (.42, 20), (1.08, -14)):
        kit.sack(x, y0 - .52 + .06 * math.sin(x * 7), 0, rot, .82)
    kit.sack(-.70, y0 - .50, .22, 4, .8); kit.sack(.75, y0 - .50, .22, -9, .8)
    block(-w - .3, y0 - .82, w + .3, y0)


def hall(west, east):
    st = kit.stone((0.128, 0.120, 0.104), 1.0, False)
    rim_mat, wains = kit.stone((0.185, 0.172, 0.150), 1.2, False), planks((0.080, 0.043, 0.024), .16, "z", .5)
    N, S, W, E = Face("S", Y1), Face("N", Y0), Face("E", -X), Face("W", X)
    side(N, -X, X, H, st, (), wains); side(S, -X, X, H, st, (), wains)
    side(W, Y0, Y1, H, st, [west], wains, rim_mat); side(E, Y0, Y1, H, st, [east], wains, rim_mat)
    floor_and_ceiling(-X, X, Y0, Y1, H, chequer((0.215, 0.200, 0.172), (0.038, 0.036, 0.034)), planks((0.085, 0.052, 0.030), .2, "x"), (-7.2, -5.2, -3.2, -1.2, .8), "x")
    great_stairs(); gallery(); barricade()
    runner(-1.0, Y0 + .55, 1.0, STAIRS[1] - .02, (0.095, 0.013, 0.016))
    rooms.door(S, 0, 1.30, 2.45)
    for u in (-3.05, 3.05):
        tall_window(S, u, .95, 1.15, 2.5, power=26)
    # ślepe łuki z kinkietami, jak krużganek
    niche = kit.plaster((0.070, 0.064, 0.054), (0.05, 0.04, 0.03), .8)
    for f in (W, E):
        for u in (-7.75, -5.35):
            f.box(u - .75, u + .75, .0, .024, 1.04, 2.2, niche)
            rim(f, u - .75, u + .75, 2.10, .72, rim_mat, .15, .02)
            sconce(f, u, 1.72, 14 if (f is W) == (u < -6) else 0)
        sconce(f, -.55, 1.9, 0 if f is W else 9)
    placed(-X + .46, -6.55, 90, shrouded, 1.7, .62, .46, 3, .95); block(-X, -7.55, -X + .95, -5.55)
    placed(X - .40, -6.55, -90, shrouded, 1.35, .46, .90, 7); block(X - .80, -7.40, X, -5.70)
    # stolik z telefonem i nieotwartą pocztą obok drzwi wejściowych
    placed(1.62, Y0 + .32, 180, table_set, 1.05, .46, .80); block(1.05, Y0, 2.18, Y0 + .62)
    telephone(1.48, Y0 + .30, .80); oil_lamp(2.02, Y0 + .20, .80, 14)
    for i in range(4):
        paper(1.80 + .04 * math.sin(i * 2.2), Y0 + .36 + .03 * math.cos(i * 3), .80 + i * .004, 31 * i, .17, .11)
    for i in range(12):
        heap((-.62 + .11 * i, Y0 + .24, 0), .09, .035, kit.salt(), i, .8)
    # pod galerią: drzwi do piwnicy, łańcuch i dziecięcy wózek
    rooms.door(N, 0, 1.08, 2.0)
    ir = IRON()
    for z in (.62, 1.48):
        N.box(-.66, .66, .06, .085, z, z + .09, ir)
    for a, b in (((-.60, 1.30), (.60, .80)), ((-.60, .78), (.60, 1.28))):
        for i in range(17):
            k = i / 16
            lathe(N.p(a[0] + (b[0] - a[0]) * k, .10, a[1] + (b[1] - a[1]) * k - .05 * math.sin(math.pi * k)), [(.026, 0), (.034, .008), (.026, .016), (.016, .008)], ir, 8, (0, -1, 0) if i % 2 else (1, -.3, 0))
    N.box(-.055, .055, .10, .15, .92, 1.05, BRASS())
    lamp((0, 1.25, 2.28), LAMP, 10, .1); rod((0, 1.25, 2.30), (0, 1.25, 2.44), .006, ir, 6); lathe((0, 1.25, 2.20), [(.03, 0), (.05, .04), (.03, .12)], glow((1.0, .62, .26), 7.0), 12).visible_shadow = False
    placed(-3.95, 1.60, 40, pram); block(-X, 1.10, -3.55, Y1)
    blood(-1.9, -4.6, .30, 4); smear((-1.7, -4.7), (-X - .4, -2.5), .34, 9)


# --------------------------------------------------------------- biblioteka ---
def library(gaps):
    x0, x1, y0, y1, h = -11.4, -4.9, -5.0, 4.2, 3.6
    green, wains = wallpaper((0.058, 0.078, 0.062), (0.080, 0.100, 0.074)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, green, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, green, (), wains)
    side(W, y0, y1, h, green, (), wains); side(E, y0, y1, h, green, gaps["E"], wains, timber(DARK, "z"))
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "y", .45), planks((0.085, 0.052, 0.030), .2, "x"), (-3.2, -1.0, 1.2, 3.2), "x")
    cases = [prefab(rooms.bookcase, -.95, .95, 0, 2.12, .32, k) for k in (31, 32, 33)]
    spots = [(x0, -3.95, 90), (x0, -1.98, 90), (x0, 2.0, 90), (-7.95, y0, 180), (-5.98, y0, 180), (x1, .02, -90), (x1, 2.02, -90), (-10.32, y1, 0), (-5.98, y1, 0), (-8.05, .90, 0), (-8.05, .92, 180), (-10.0, .90, 0), (-10.0, .92, 180)]
    for i, (x, y, rot) in enumerate(spots):
        stamp(cases[i % 3], x, y, rot, 0, None, 1.30)
    discard(*cases)
    for q in ((x0, -4.95, x0 + .36, -1.0), (x0, 1.0, x0 + .36, 3.0), (-8.95, y0, -5.0, y0 + .36), (x1 - .36, -.95, x1, 3.0), (-11.3, y1 - .36, -9.35, y1), (-6.95, y1 - .36, -5.0, y1), (x0, .54, -7.07, 1.28)):
        block(*q)
    WALLS.append((-10.97, .56, -7.1, 1.26))
    tall_window(W, -.32, .95, .86, 2.05, (0.035, 0.050, 0.035), 26)
    rooms.door(S, -10.15, .98, 2.08)       # zamknięty gabinet
    ladder(x1 - .95, 1.45, (.52, 0), 2.6, .22); block(x1 - 1.05, 1.2, x1, 1.7)
    # stół do czytania pod zieloną lampą
    placed(-8.35, -2.75, 0, table_set, 1.95, .95, .78); block(-9.45, -3.95, -7.25, -1.75)
    lathe((-8.35, -2.72, .78), [(.09, 0), (.08, .015), (.018, .03), (.016, .30), (.03, .32)], BRASS(), 16); lathe((-8.35, -2.72, 1.05), [(.15, 0), (.13, .06), (.05, .12)], glow((0.05, 0.30, 0.10), 1.6), 18); lamp((-8.35, -2.72, 1.02), LAMP, 28, .08)
    rooms.chair(-8.85, -3.55, 176); rooms.chair(-7.80, -3.50, 196); rooms.chair(-8.60, -2.0, 8)
    rr = random.Random(9)
    tint = ((0.13, 0.030, 0.025), (0.035, 0.060, 0.045), (0.040, 0.045, 0.085), (0.16, 0.10, 0.045), (0.075, 0.045, 0.028))
    for x, y, z, n in ((-9.0, -2.60, .78, 5), (-7.75, -2.55, .78, 3), (-10.55, -.30, 0, 6), (-10.75, 1.65, 0, 8), (-6.75, .05, 0, 4), (-5.5, -4.15, 0, 7), (-9.35, 1.75, 0, 5), (-6.9, -4.25, 0, 3)):
        for i in range(n):
            box((x + rr.uniform(-.03, .03), y + rr.uniform(-.03, .03), z + i * .046), (.27, .19, .044), flat(tint[rr.randrange(5)], .7), rr.uniform(-28, 28))
    for i in range(26):  # książki zrzucone z półek
        box((rr.uniform(-10.7, -5.6), rr.uniform(-1.4, 3.4), 0), (.26, .18, .035), flat(tint[rr.randrange(5)], .7), rr.uniform(0, 180))
        paper(rr.uniform(-10.6, -5.6), rr.uniform(-4.2, 3.6), .004, rr.uniform(0, 180))
    placed(-5.75, -4.2, 40, rooms.armchair, 0, 0, 0); block(-6.15, -4.65, -5.35, -3.75)
    rooms.chair(-10.45, 3.25, 60); block(-10.7, 3.0, -10.2, 3.5)
    houses.rug(-8.35, -2.75, 3.4, 2.5, (0.045, 0.065, 0.045))
    sconce(N, -8.98 - .22, 2.95, 0); sconce(E, -1.22, 2.1, 10, False)
    placed(-6.9, 2.5, 0, houses.hanging_lamp, 0, 0, 2.75, h, 17)
    blood(-6.5, -.75, .5, 13)


# --------------------------------------------------- korytarz i kominek ---
def corridor(gaps):
    x0, x1, y0, y1, h = 4.9, 11.4, -3.35, -1.5, 3.0
    red, wains = wallpaper((0.105, 0.034, 0.030), (0.130, 0.048, 0.038)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, red, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, red, (), wains)
    side(W, y0, y1, h, red, gaps["W"], wains, timber(DARK, "z")); side(E, y0, y1, h, red, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "x", .45), planks((0.085, 0.052, 0.030), .2, "y"), (6.4, 8.0, 9.6))
    runner(x0 + .15, -2.92, x1 - .3, -1.98, (0.085, 0.018, 0.024))
    rooms.door(S, 7.3, .98, 2.08); rooms.window(S, 9.0, .95, 1.0, 1.45, (0.060, 0.026, 0.024)); lamp((9.0, y0 + .34, 1.75), COLD, 16, .3)
    sconce(N, 7.55, 1.85, 11); sconce(S, 6.2, 1.85, 0, False)
    for u, w, h_ in ((5.75, .52, .68), (6.70, .42, .54)):
        frame(N, u, 1.42, w, h_, flat((0.085, 0.07, 0.05), .6, .4, .9))
    placed(10.85, -2.42, -90, shrouded, 1.35, .60, 1.05, 5); block(10.12, y0, x1, y1)
    marks = flat((0.050, 0.030, 0.026), .9)
    for i in range(7):  # ślady po pięściach
        rr = random.Random(40 + i)
        lathe(S.p(8.12 + rr.uniform(-.35, .45), .004, 1.30 + rr.uniform(-.22, .42)), [(0, .002), (rr.uniform(.025, .05), .002), (.06, .0)], marks, 9, (0, 1, 0))


def fire_room(gaps):
    x0, x1, y0, y1, h = 4.9, 11.4, -1.2, 4.2, 3.4
    brown, wains = wallpaper((0.120, 0.088, 0.058), (0.150, 0.112, 0.074)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, brown, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, brown, gaps["S"], wains, timber(DARK, "z"))
    side(W, y0, y1, h, brown, (), wains); side(E, y0, y1, h, brown, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "y", .45), planks((0.085, 0.052, 0.030), .2, "x"), (.2, 1.9, 3.4), "x")
    placed(x0, 1.45, 90, houses.fireplace, 2.0, 1.35, True, (0.10, 0.09, 0.085), h); block(x0, -.05, x0 + 1.05, 2.95)
    rooms.candle(x0 + .32, .45, 1.72, .14, 0); rooms.candle(x0 + .32, 2.45, 1.72, .10, 7)
    houses.rug(8.45, 1.35, 3.3, 2.6, (0.10, 0.022, 0.026))
    placed(8.45, 1.35, 0, table_set, 1.9, 1.05, .78); block(7.15, .35, 9.75, 2.35)
    for x, y, rot in ((8.0, .55, 178), (8.95, .52, 190), (7.95, 2.18, -6), (8.95, 2.15, 4)):
        rooms.chair(x, y, rot)
    rooms.chair(9.62, 1.45, -82)
    candles([(8.30, 1.38, .78), (8.42, 1.45, .78), (8.52, 1.32, .78)], 7, 4, 1); bottle(8.95, 1.55, .78, (0.05, 0.022, 0.01)); bottle(9.05, 1.42, .78); plate(7.85, 1.05, .78); plate(8.9, 1.02, .78)
    lth = flat((0.055, 0.028, 0.014), .45, .2, .4)     # pas na oparciu krzesła
    sweep([(9.80, 1.30, .50), (9.86, 1.30, .93), (9.90, 1.32, .97), (9.95, 1.33, .90), (9.96, 1.34, .40)], .045, .006, lth, (0, 1, 0)); box((9.80, 1.30, .43), (.012, .055, .07), BRASS())
    placed(5.72, 3.55, 40, rooms.armchair, 0, 0, 0); block(5.25, 3.1, 6.15, y1); placed(5.75, -.62, 130, rooms.armchair, 0, 0, 0); block(5.3, y0, 6.2, -.18)
    tall_window(E, -.25, .95, .95, 1.75, (0.060, 0.030, 0.026), 14); tall_window(E, 3.25, .95, .95, 1.75, (0.060, 0.030, 0.026), 14)
    placed(10.35, y1, 0, cabinet, 1.35, .92, .46, None, 2); block(9.62, y1 - .52, 11.08, y1); oil_lamp(10.75, y1 - .22, .92, 0); bottle(10.0, y1 - .2, .92); bottle(10.12, y1 - .27, .92, (0.03, 0.018, 0.01))
    family(N.p, N, 10.35, 1.62); frame(S, 6.75, 1.45, .56, .72, flat((0.10, 0.085, 0.06), .6, .4, .9)); sconce(S, 7.6, 1.85, 0)
    blood(10.45, 2.15, .55, 21)


# ---------------------------------------------------------------- jadalnia ---
def dining(gaps):
    x0, x1, y0, y1, h = -9.5, 9.5, 4.5, 9.9, 3.8
    blue, wains = wallpaper((0.062, 0.072, 0.092), (0.082, 0.092, 0.110)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, blue, (), wains); side(S, x0, x1, h, blue, gaps["S"], wains, timber(DARK, "z"))
    side(W, y0, y1, h, blue, (), wains); side(E, y0, y1, h, blue, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "x", .45), planks((0.085, 0.052, 0.030), .2, "y"), (-7.5, -5, -2.5, 0, 2.5, 5, 7.5))
    L, y = 5.6, 7.2
    houses.rug(0, y, 13.0, 3.1, (0.055, 0.020, 0.040))
    wd, dk = timber(OAK, "x"), timber(DARK, "z")
    bx(-L, y - .56, .73, L, y + .56, .78, wd); bx(-L + .08, y - .48, .62, L - .08, y + .48, .73, timber(DARK, "x"))
    for i in range(5):
        for s in (-1, 1):
            lathe((-L + .25 + i * (2 * L - .5) / 4, y + s * .40, 0), [(.05, 0), (.06, .05), (.035, .10), (.07, .30), (.04, .50), (.06, .62)], dk, 10)
    bx(-L - .02, y - .24, .781, L + .02, y + .24, .786, cloth((0.30, 0.28, 0.23)))
    chair, dish = prefab(rooms.chair, 0, 0, 0), prefab(plate, 0, 0, 0, .13)
    rr = random.Random(17)
    for i in range(12):
        x = -5.05 + i * .918
        for s in (-1, 1):
            if (i, s) in ((3, -1), (8, 1)):    # dwa krzesła leżą przewrócone
                continue
            stamp(chair, x + rr.uniform(-.05, .05), y + s * rr.uniform(.80, .92), (0 if s > 0 else 180) + rr.uniform(-9, 9))
            stamp(dish, x, y + s * .38, 0, .78)
            if rr.random() < .55:
                q = y + s * .38
                heap((x, q, .80), .085, .035, kit.salt() if rr.random() < .6 else flat((0.07, 0.045, 0.02), .8, .9, .6), i, .9)
            if rr.random() < .5:
                lathe((x + .17, y + s * .30, .78), [(.03, 0), (.006, .01), (.006, .07), (.035, .10), (.032, .16)], kit.glass(), 10)
    for s in (-1, 1):
        stamp(chair, s * (L + .32), y, -90 * s + (6 if s > 0 else -10))
    stamp(chair, -2.55, 5.72, 30, .21, ("Y", 90)); stamp(chair, 2.6, 8.85, -140, .21, ("Y", 90))
    discard(chair, dish)
    block(-L - .62, y - 1.12, L + .62, y + 1.12); block(-2.85, 5.45, -2.1, 6.1); block(2.2, 8.3, 2.95, 9.1)
    for x in (-3.9, 0, 3.9):
        lathe((x, y, .786), [(.10, 0), (.09, .02), (.02, .04), (.02, .34), (.04, .36)], BRASS(), 14)
        for k in range(5):
            a = 2 * math.pi * k / 5
            q = (x + .17 * math.cos(a), y + .17 * math.sin(a), 1.17)
            rod((x, y, 1.10), q, .010, BRASS(), 6); lathe(q, [(.03, 0), (.012, .012), (.012, .10 + .02 * (k % 3))], flat((0.55, 0.50, 0.38), .5), 8)
            if x == 0:
                lathe((q[0], q[1], 1.28 + .02 * (k % 3)), [(.003, 0), (.010, .016), (.006, .036), (.001, .052)], glow((1.0, 0.66, 0.28), 30.0), 8).visible_shadow = False
        if x == 0:
            lamp((x, y, 1.52), LAMP, 24, .16)
    for x in (-5.0, -1.7, 1.7, 5.0):
        tall_window(N, x, .85, 1.15, 2.2, (0.045, 0.045, 0.070), 22)
    rooms.door(E, 5.5, 1.0, 2.08); rooms.door(W, 6.9, 1.0, 2.08)       # kuchnia i pokój służby
    placed(x1, 8.2, -90, cabinet, 2.3, .95, .50, None, 3); block(x1 - .56, 7.0, x1, 9.4)
    lathe((x1 - .28, 8.7, .95), [(.16, 0), (.20, .04), (.17, .16), (.05, .22), (.02, .27)], metal((0.42, 0.40, 0.36), .4, .35), 18); bottle(x1 - .2, 7.45, .95); bottle(x1 - .3, 7.57, .95, (0.05, 0.022, 0.01)); oil_lamp(x1 - .25, 8.1, .95, 0)
    sconce(S, -6.3, 1.9, 0); sconce(S, 6.3, 1.9, 11); sconce(S, 0, 1.9, 0); sconce(W, 8.7, 1.9, 0)
    for u, w, h_ in ((-3.6, .95, .70), (3.6, .95, .70), (-1.5, .5, .66), (1.5, .5, .66)):
        frame(S, u, 1.62, w, h_, flat((0.075, 0.06, 0.045), .6, .4, .9))
    smear((-7.9, 4.7), (-6.6, 8.6), .32, 5); blood(-6.6, 8.7, .42, 6)


def willa():
    houses.SOLID.clear(); WALLS.clear()
    lib_e, cor_w = (-3.25, -1.6, 2.05, .55), (-3.25, -1.6, 2.05, .55)
    n_lib, n_fire, s_fire = (-8.85, -7.15, 2.35, 0), (7.15, 8.85, 2.35, 0), (8.35, 9.95, 2.30, 0)
    hall(lib_e, cor_w)
    library({"N": [n_lib], "E": [lib_e]})
    corridor({"N": [s_fire], "W": [cor_w]})
    fire_room({"N": [n_fire], "S": [s_fire]})
    dining({"S": [n_lib, n_fire]})
    return dict(offset=(300, -150, 0), map=(1110, 255), ambient=(0.022, 0.019, 0.019), fire=True, solid=list(houses.SOLID), start=(0, -6.0), occluders=list(WALLS), cameras={
        "willa_hol": cam((0, -12.3, 3.95), (0, -1.0, 1.55), 47, (-X, -6.85, X, -1.4)) | dict(near=4.15),
        "willa_drzwi": cam((-4.25, -3.75, 3.7), (.75, -8.35, .55), 60, (-X, Y0, X, -6.85)),
        "willa_schody_w": cam((-4.25, -4.35, 3.2), (-2.75, 1.0, .75), 58, (-X, -1.4, -1.5, .75)),
        "willa_schody_e": cam((4.25, -4.35, 3.2), (2.75, 1.0, .75), 58, (1.5, -1.4, X, .75), (3.1, .75, X, Y1)),
        "willa_piwnica": cam((3.9, 1.12, 2.25), (-.5, 1.72, .75), 62, (-X, .75, 3.1, Y1)),
        "willa_biblioteka": cam((-11.0, -4.55, 3.25), (-6.9, -1.3, .6), 60, (-9.4, -5.0, -4.75, .6)),
        "willa_gabinet": cam((-5.1, -1.25, 3.3), (-10.4, -2.2, .4), 64, (-11.4, -5.0, -9.4, .6)),
        "willa_regaly": cam((-5.2, 1.35, 3.35), (-9.0, 2.95, .55), 64, (-11.4, .6, -4.9, 4.35)),
        "willa_korytarz_w": cam((4.98, -1.68, 2.85), (7.3, -2.65, .1), 70, (4.75, -3.35, 7.9, -1.35)),
        "willa_korytarz": cam((11.2, -3.15, 2.80), (7.0, -2.25, .30), 64, (7.9, -3.35, 11.4, -1.35)),
        "willa_kominek": cam((11.05, 3.65, 3.0), (6.9, .35, .6), 62, (4.9, -1.35, 9.7, 1.6)),
        "willa_kominek_2": cam((11.05, -.85, 3.0), (7.1, 3.1, .6), 62, (4.9, 1.6, 9.7, 4.35)),
        "willa_okna": cam((5.3, -.85, 3.05), (10.5, 2.0, .6), 62, (9.7, -1.35, 11.4, 4.2)),
        "willa_jadalnia_w": cam((-3.3, 9.6, 3.35), (-8.0, 5.7, .6), 62, (-9.5, 4.35, -4.6, 9.9)),
        "willa_jadalnia": cam((-9.1, 9.45, 3.35), (-.2, 6.45, .55), 52, (-4.6, 4.5, 4.6, 9.9)),
        "willa_jadalnia_e": cam((3.3, 9.6, 3.35), (8.0, 5.7, .6), 62, (4.6, 4.35, 9.5, 9.9))})
