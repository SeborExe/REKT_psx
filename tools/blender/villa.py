"""Wielka willa (17), środek parteru: hol, biblioteka, korytarz, pokój z kominkiem i jadalnia. To jedno połączone wnętrze bez drzwi po drodze, bo obchodzi je Niemy.

Współrzędne są takie jak na planie willi: (0, 0) to próg drzwi wejściowych, x rośnie na wschód, y na północ, a wszystko w metrach. Obrys jest ten sam, co z zewnątrz (world.py, villa()).
Od wejścia widać wielkie schody, zastawione barykadą. Pod podestem, za schodami, jest zejście do piwnicy. Na lewo jest biblioteka, na prawo korytarz do pokoju z kominkiem, a z obu wychodzi się do tej samej jadalni na północy.
Pokoje za drzwiami są osobno w villa_rooms.py.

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

T = .10
BEZ_CORKI, KRZESLA, OTWARTA, OBA, ZEJSCIE = 1, 2, 3, 4, 5   # stany tych samych ujęć: na portrecie brakuje córki, krzesła w jadalni patrzą na drzwi, deski z drzwi do kuchni zerwane, krzesła i deski naraz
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
    """Portret rodziny: pięć postaci, a ojcu ktoś wydłubał twarz. Córka siedzi z przodu i znika z obrazu w stanie BEZ_CORKI."""
    f.box(u - .62, u + .62, 0, .04, z - .06, z + .92, timber((0.24, 0.16, 0.05), "y")); f.box(u - .55, u + .55, .04, .045, z, z + .86, flat((0.034, 0.028, 0.022), .5))
    skin, hole = flat((0.22, 0.155, 0.11), .6, .2, .6), flat((0.006, 0.005, 0.005), .95)
    who = ((-.17, .76, .15, (0.020, 0.020, 0.026)), (.15, .68, .13, (0.075, 0.030, 0.032)), (-.43, .60, .125, (0.060, 0.056, 0.050)), (.42, .55, .12, (0.050, 0.044, 0.060)), (.02, .40, .085, (0.16, 0.15, 0.13)))
    for k, (a, top, w, c) in enumerate(who):    # ojciec, matka, dziadek, babcia, córka
        o = mesh([p(u + a + x, .047 + k * .001, z + y) for x, y in ((-w, 0), (w, 0), (w * .95, top - .28), (w * .5, top - .17), (-w * .5, top - .17), (-w * .95, top - .28))], [tuple(range(6))], flat(c, .6), "postac")
        r = .062 if k < 4 else .050
        q = [p(u + a + r * math.cos(math.pi * i / 9), .048 + k * .001, z + top - .08 + r * 1.35 * math.sin(math.pi * i / 9)) for i in range(18)]
        t = mesh(q, [tuple(range(18))], hole if k == 0 else skin, "twarz")
        if k == 4:
            o["bez"] = t["bez"] = BEZ_CORKI


# --------------------------------------------------------------------- hol ---
X, Y0, Y1, H = 5.0, .2, 14.3, 8.2
STAIRS = (2.0, 6.3, 11.4, 23, 4.2)   # pół szerokości, początek, koniec, stopnie, wysokość podestu
EDGE = 9.2                           # odtąd na północ jest nad głową podest pierwszego piętra
CELLAR = (-2.3, 11.5, 2.3)           # skrzynia zejścia do piwnicy, od schodów do północnej ściany


def great_stairs():
    """Schody na podest: czerwony chodnik, tralki i słupy z lampami."""
    w, y0, y1, n, top = STAIRS
    d, r = (y1 - y0) / n, top / n
    dk, step = timber(DARK, "x"), timber((0.095, 0.050, 0.028), "x")
    red = cloth((0.105, 0.013, 0.016))
    gold = cloth((0.20, 0.145, 0.06))
    for i in range(n):
        y, z = y0 + i * d, (i + 1) * r
        bx(-w, y, 0, w, y1, z - .03, planks((0.070, 0.036, 0.020), .2, "x", .5)); bx(-w, y - .03, z - .03, w, y + d, z, step)
        for a, m, k in ((1.28, gold, .004), (1.21, red, .007)):
            bx(-a, y - .034 - k, z - r, a, y - .03, z, m); bx(-a, y - .036 - k, z, a, y + d, z + k, m)
        for s in (-1, 1):
            stool(s * (w - .08), y + d * .5, z, .78)
    for s in (-1, 1):
        beam((s * (w - .08), y0, r + .80), (s * (w - .08), y1, top + .80), .13, dk, .09)
        F = Face("E" if s > 0 else "W", s * w)      # boki schodów w kasetonach
        F.box(y0, y1, 0, .03, 0, .16, timber(DARK, "y"))
        beam(F.p(y0, .02, r - .06), F.p(y1, .02, top - .06), .05, dk, .16)
        for i in range(3, n, 4):
            F.box(y0 + i * d, y0 + i * d + .07, 0, .035, .1, i * r, timber(DARK, "z"))
        x = s * (w + .06)                           # słup z lampą, jak posąg u stóp schodów
        bx(x - .17, y0 - .32, 0, x + .17, y0 + .02, 1.22, timber(DARK, "z")); bx(x - .21, y0 - .36, 1.22, x + .21, y0 + .06, 1.29, dk); bx(x - .21, y0 - .36, 0, x + .21, y0 + .06, .14, dk)
        lathe((x, y0 - .15, 1.29), [(.10, 0), (.05, .05), (.03, .26), (.07, .36), (.03, .44), (.05, .54)], BRASS(), 14)
        lathe((x, y0 - .15, 1.83), [(.05, 0), (.14, .08), (.17, .19), (.12, .30), (.05, .35)], glow((1.0, 0.58, 0.22), 3.2), 16).visible_shadow = False
        lamp((x, y0 - .15, 2.06), LAMP, 30, .14)
    block(-w - .24, y0 - .34, w + .24, y1); WALLS.append((-w, y0 + 1.3, w, y1))


def landing(through=False):
    """Podest pierwszego piętra nad północnym końcem holu, na słupach i łukach. Schody wychodzą w jego środek. through: przejście na korytarz jest prawdziwe."""
    w, _, y1, _, top = STAIRS
    st, wood = kit.stone((0.165, 0.155, 0.140), 1.4, False), planks((0.105, 0.058, 0.032), .18, "x", .5)
    hand = timber(DARK, "x")
    for a, b, c in ((-X, EDGE, -w), (w, EDGE, X)):
        bx(a, b, top - .18, c, Y1, top, wood); bx(a, b - .05, top - .24, c, b + .05, top + .02, hand)
    bx(-w, y1, top - .18, w, Y1, top, wood)
    for y in (10.9, 12.6):
        bx(-X, y - .09, top - .36, -w if y < y1 else X, y + .09, top - .18, hand)
        if y < y1:
            bx(w, y - .09, top - .36, X, y + .09, top - .18, hand)
    for s in (-1, 1):
        a, b = sorted((s * (w + .30), s * X))
        half, mid = (b - a) / 2, (a + b) / 2
        for i in range(12):     # łuk pod podestem
            q = [(a + (b - a) * (i + k) / 12, 2.75 + .82 * math.sqrt(max(0, 1 - ((a + (b - a) * (i + k) / 12 - mid) / half) ** 2))) for k in (0, 1)]
            mesh([(q[0][0], EDGE, q[0][1]), (q[1][0], EDGE, q[1][1]), (q[1][0], EDGE + .28, q[1][1]), (q[0][0], EDGE + .28, q[0][1]), (q[0][0], EDGE, top - .1), (q[1][0], EDGE, top - .1), (q[1][0], EDGE + .28, top - .1), (q[0][0], EDGE + .28, top - .1)], kit.BOX_F, st, "luk")
        x = s * (w + .17)
        bx(x - .15, EDGE, 0, x + .15, EDGE + .28, top - .1, st); block(x - .15, EDGE, x + .15, EDGE + .28)
        for i in range(19):
            stool(s * (w + .10 + (X - w - .16) * i / 18), EDGE + .02, top, .90)
        for i in range(1, 14):  # i wzdłuż otworu schodów
            stool(s * (w + .08), EDGE + (y1 - EDGE) * i / 14, top, .90)
        u0, u1 = sorted((s * w, s * X))
        bx(u0, EDGE - .05, top + .90, u1, EDGE + .09, top + .98, hand); bx(min(s * w, s * (w + .15)), EDGE, top + .90, max(s * w, s * (w + .15)), y1, top + .98, timber(DARK, "y"))
    N = Face("S", Y1)
    lifted(top, rooms.door, N, 2.8, 1.10, 2.10)
    rim(Face("S", Y1), -3.4, -1.6, top + 2.25, 0, hand, .14)     # przejście na korytarz pierwszego piętra, za którym jest ciemno
    if not through:
        N.box(-3.4, -1.6, 0, .012, top, top + 2.25, flat((0.004, 0.004, 0.005), .95))
    old = flat((0.060, 0.050, 0.038), .6, .4, .9)
    frame(N, .35, top + 1.15, 1.15, 1.45, old); frame(N, 4.35, top + 1.3, .6, .8, old)
    lamp((-2.5, Y1 - .6, top + 2.6), COLD, 16, .4); lamp((3.6, EDGE + 1.6, top + 2.7), LAMP, 20, .2)


def cellar_entry():
    """Skrzynia z boazerii za schodami. Drzwi do piwnicy patrzą na zachód i są na łańcuchu."""
    x0, y0, x1 = CELLAR
    top = STAIRS[4] - .18
    wd = planks((0.080, 0.043, 0.024), .16, "z", .5)
    W, E = Face("W", x0), Face("E", x1)
    for f in (W, E):
        f.box(y0, Y1, -T, 0, 0, top, wd); f.box(y0, Y1, 0, .036, 0, .14, timber(DARK, "y")); f.box(y0, Y1, 0, .05, 1.0, 1.06, timber(DARK, "y")); f.box(y0, Y1, 0, .05, 2.52, 2.60, timber(DARK, "y"))
        bx(min(f.c, f.c + (.3 if f is W else -.3)), y0, 0, max(f.c, f.c + (.3 if f is W else -.3)), y0 + .1, top, wd)
    block(x0, y0 - .2, x1, Y1); WALLS.append((x0, y0 - .2, x1, Y1))
    rooms.door(W, 13.0, 1.08, 2.0)
    ir = IRON()
    for z in (.62, 1.48):
        W.box(13 - .66, 13 + .66, .06, .085, z, z + .09, ir)
    for a, b in (((-.60, 1.30), (.60, .80)), ((-.60, .78), (.60, 1.28))):
        for i in range(17):
            k = i / 16
            lathe(W.p(13 + a[0] + (b[0] - a[0]) * k, .10, a[1] + (b[1] - a[1]) * k - .05 * math.sin(math.pi * k)), [(.026, 0), (.034, .008), (.026, .016), (.016, .008)], ir, 8, (-1, 0, 0) if i % 2 else (0, 1, .3))
    W.box(13 - .055, 13 + .055, .10, .15, .92, 1.05, BRASS())
    q = (x0 - .75, 13.0, 2.85)
    lamp(q, LAMP, 15, .1); rod((q[0], q[1], 2.98), (q[0], q[1], top), .006, ir, 6); lathe((q[0], q[1], 2.80), [(.03, 0), (.05, .04), (.03, .12)], glow((1.0, .62, .26), 7.0), 12).visible_shadow = False


def barricade():
    """Wszystko, co dało się znieść z pokojów na parterze, i deski przybite w poprzek."""
    w, y0, y1, n, top = STAIRS
    d, r = (y1 - y0) / n, top / n
    wd, new = planks((0.115, 0.064, 0.036), .16, "x", .5), planks((0.19, 0.135, 0.085), .2, "x")
    z = lambda y: (math.floor((y - y0) / d) + 1) * r
    chair = prefab(rooms.chair, 0, 0, 0)

    def thrown(make, x, y, h, turn, axis, tilt):
        before = set(bpy.data.objects)
        make()
        bpy.context.view_layer.update()
        M = Matrix.Translation((x, y, h)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, axis)
        for o in set(bpy.data.objects) - before:
            o.matrix_world = M @ o.matrix_world
    thrown(lambda: cabinet(1.9, 1.05, .52, None, 2), -.72, y0 + 1.45, z(y0 + 1.15) + .02, -7, "Y", 11)     # szafa w poprzek stopni
    thrown(lambda: cabinet(1.3, .85, .46, None, 2), 1.15, y0 + 2.0, z(y0 + 1.75) + .05, 14, "Y", -24)
    box((1.28, y0 + 1.0, z(y0 + .8)), (.86, .66, .70), planks((0.13, 0.085, 0.05), .15, "z"), 13); box((1.14, y0 + 1.05, z(y0 + .8) + .70), (.58, .46, .40), wd, -17)
    box((-.15, y0 + .55, z(y0 + .3)), (2.3, .06, .92), wd, 4, 24)      # blat stołu na sztorc
    for x, y, q, rot, tilt in ((-1.45, .62, .55, 30, ("X", 158)), (.35, 1.55, 1.45, -40, ("X", 172)), (1.55, .40, .42, 70, ("Y", 96)), (-1.05, 1.45, 1.70, 110, ("X", 120)), (1.0, 2.1, 1.6, 15, ("X", 150)), (-1.5, 2.3, .5, -70, ("Y", 88))):
        stamp(chair, x, y0 + y, rot, z(y0 + y) + q, tilt)
    discard(chair)
    for i, (a, b, y) in enumerate(((.62, .44, -.16), (.80, 1.06, -.19), (1.38, 1.18, -.17), (1.66, 1.98, -.15), (.30, 1.65, -.23), (2.25, 2.05, -.13))):
        beam((-w - .05, y0 + y, a), (w + .05, y0 + y, b), .20 if i < 4 else .15, new, .035)
    for x, rot in ((-1.55, 12), (-.85, -8), (-.12, 6), (.62, 20), (1.38, -14)):
        kit.sack(x, y0 - .56 + .06 * math.sin(x * 7), 0, rot, .86)
    for x, rot in ((-1.2, 4), (-.48, -9), (1.0, -9)):
        kit.sack(x, y0 - .54, .23, rot, .82)
    block(-w - .3, y0 - .88, w + .3, y0)


def rubble():
    """Barykada, która puściła: meble zjechały na dół i rozsypały się na boki, a środkiem da się przejść."""
    w, y0, y1, n, top = STAIRS
    d, r = (y1 - y0) / n, top / n
    wd, new = planks((0.115, 0.064, 0.036), .16, "x", .5), planks((0.19, 0.135, 0.085), .2, "x")
    z = lambda y: max(0, (math.floor((y - y0) / d) + 1) * r)

    def thrown(make, x, y, h, turn, axis, tilt):
        before = set(bpy.data.objects)
        make()
        bpy.context.view_layer.update()
        M = Matrix.Translation((x, y, h)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, axis)
        for o in set(bpy.data.objects) - before:
            o.matrix_world = M @ o.matrix_world
    thrown(lambda: cabinet(1.9, 1.05, .52, None, 2), -1.50, y0 - .30, .30, 78, "X", 84)
    thrown(lambda: cabinet(1.3, .85, .46, None, 2), 1.62, y0 - .42, .25, -66, "X", 80)
    chair = prefab(rooms.chair, 0, 0, 0)
    for x, y, q, rot, tilt in ((-1.45, 1.10, .25, 30, ("X", 96)), (1.45, 1.35, .25, -40, ("X", 92)), (1.62, .30, .55, 70, ("Y", 96)), (-1.60, 2.35, .30, 110, ("X", 88)), (1.95, -.85, .22, 15, ("X", 94))):
        stamp(chair, x, y0 + y, rot, z(y0 + y) + q, tilt)
    discard(chair)
    box((1.50, y0 + .75, z(y0 + .9)), (.70, .56, .58), planks((0.13, 0.085, 0.05), .15, "z"), 31)
    for a, b in (((-2.05, y0 - .75, .03), (-.55, y0 - 1.0, .03)), ((.75, y0 - .80, .04), (2.1, y0 - .45, .30)), ((-1.9, y0 + .8, z(y0 + .8) + .05), (-1.0, y0 + .1, .24)), ((1.0, y0 + .15, .24), (1.9, y0 + 1.9, z(y0 + 1.9) + .05)), ((-.75, y0 + 2.6, z(y0 + 2.6) + .03), (-1.55, y0 + 3.2, z(y0 + 3.2) + .05))):
        beam(a, b, .18, new, .035)
    for x, y, rot in ((-1.85, -.62, 40), (-1.0, -.66, -8), (1.2, -.70, 20), (1.95, -.20, 84)):
        kit.sack(x, y0 + y, 0, rot, .82)
    for i in range(9):
        heap((-1.2 + .31 * i, y0 - .75 - .12 * (i % 3), 0), .17, .05, kit.salt(), i, .8)


def fallen_or_not():
    """Dwa stany schodów: z barykadą i po tym, jak się zawaliła."""
    for make, tag in ((barricade, "bez"), (rubble, "stan")):
        before, kept = set(bpy.data.objects), len(houses.SOLID)
        make()
        for o in set(bpy.data.objects) - before:
            o[tag] = [ZEJSCIE]
        if tag == "stan":
            del houses.SOLID[kept:]


def hall(west, east):
    st = kit.stone((0.128, 0.120, 0.104), 1.0, False)
    rim_mat, wains = kit.stone((0.185, 0.172, 0.150), 1.2, False), planks((0.080, 0.043, 0.024), .16, "z", .5)
    N, S, W, E = Face("S", Y1), Face("N", Y0), Face("E", -X), Face("W", X)
    side(N, -X, X, H, st, (), wains); side(S, -X, X, H, st, (), wains)
    side(W, Y0, Y1, H, st, [west], wains, rim_mat); side(E, Y0, Y1, H, st, [east], wains, rim_mat)
    floor_and_ceiling(-X, X, Y0, Y1, H, chequer((0.215, 0.200, 0.172), (0.038, 0.036, 0.034)), planks((0.085, 0.052, 0.030), .2, "x"), (2.2, 4.6, 7.0, 9.4, 11.8), "x")
    great_stairs(); landing(); cellar_entry()
    fallen_or_not()
    runner(-1.1, Y0 + .55, 1.1, STAIRS[1] - .02, (0.095, 0.013, 0.016))
    rooms.door(S, 0, 1.50, 2.75)
    for u in (-3.4, 3.4):
        tall_window(S, u, .95, 1.2, 2.5, power=30); tall_window(S, u, 5.0, 1.2, 2.1, power=14)
    tall_window(S, 0, 4.9, 1.5, 2.3, power=18)
    for s in (W, E):            # gzyms na wysokości piętra
        s.box(Y0, EDGE, 0, .10, 4.02, 4.20, rim_mat)
    S.box(-X, X, 0, .10, 4.02, 4.20, rim_mat)
    niche = kit.plaster((0.070, 0.064, 0.054), (0.05, 0.04, 0.03), .8)      # ślepe łuki z kinkietami, jak krużganek
    old = flat((0.055, 0.046, 0.036), .6, .4, .9)
    for f in (W, E):
        for u in (1.35, 3.45):
            f.box(u - .75, u + .75, .0, .024, 1.04, 2.2, niche)
            rim(f, u - .75, u + .75, 2.10, .72, rim_mat, .15, .02)
            sconce(f, u, 1.72, 16 if (f is W) == (u < 2) else 0)
        sconce(f, 8.25, 2.0, 12 if f is E else 0)
        for u in (2.4, 6.3):
            frame(f, u, 5.1, 1.05, 1.5, old)
    sconce(W, 10.6, 1.95, 0); sconce(E, 12.9, 1.95, 11)
    placed(-X + .46, 2.35, 90, shrouded, 1.7, .62, .46, 3, .95); block(-X, 1.35, -X + .95, 3.35)
    placed(X - .40, 2.35, -90, shrouded, 1.35, .46, .90, 7); block(X - .80, 1.50, X, 3.20)
    # stolik z telefonem i nieotwartą pocztą obok drzwi wejściowych
    placed(1.78, Y0 + .32, 180, table_set, 1.05, .46, .80); block(1.21, Y0, 2.34, Y0 + .62)
    telephone(1.64, Y0 + .30, .80); oil_lamp(2.18, Y0 + .20, .80, 16)
    for i in range(4):
        paper(1.96 + .04 * math.sin(i * 2.2), Y0 + .36 + .03 * math.cos(i * 3), .80 + i * .004, 31 * i, .17, .11)
    sweep([(1.72, Y0 + .10, .82), (1.95, Y0 + .05, .50), (2.02, Y0 + .10, .12), (2.35, Y0 + .30, .012), (2.62, Y0 + .24, .012)], .010, .010, flat((0.012, 0.011, 0.011), .4))    # wyrwany kabel
    for i in range(14):
        heap((-.72 + .11 * i, Y0 + .24, 0), .09, .035, kit.salt(), i, .8)
    blood(-2.7, 4.6, .30, 4); smear((-2.6, 4.7), (-X - .4, 6.2), .34, 9)


# --------------------------------------------------------------- biblioteka ---
def library(gaps):
    x0, x1, y0, y1, h = -15.6, -5.2, .2, 14.3, 3.9
    green, wains = wallpaper((0.058, 0.078, 0.062), (0.080, 0.100, 0.074)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, green, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, green, (), wains)
    side(W, y0, y1, h, green, (), wains); side(E, y0, y1, h, green, gaps["E"], wains, timber(DARK, "z"))
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "y", .45), planks((0.085, 0.052, 0.030), .2, "x"), (2.0, 4.6, 7.2, 9.8, 12.4), "x")
    cases = [prefab(rooms.bookcase, -.95, .95, 0, 2.12, .32, k) for k in (31, 32, 33)]
    rows = [(y, x) for y in (9.0, 11.8) for x in (-12.55, -10.62)]
    spots = [(x0, 1.20, 90), (x0, 5.45, 90), (x0, 7.42, 90), (x0, 12.95, 90), (-14.25, y0, 180), (-12.28, y0, 180), (x1, 1.20, -90), (x1, 3.17, -90), (x1, 8.85, -90), (x1, 10.82, -90), (x1, 12.79, -90), (-12.30, y1, 0), (-6.55, y1, 0)]
    spots += [(x, y - .01, 0) for y, x in rows] + [(x, y + .01, 180) for y, x in rows]
    for i, (x, y, rot) in enumerate(spots):
        stamp(cases[i % 3], x, y, rot, 0, None, 1.34)
    discard(*cases)
    for q in ((x0, .25, x0 + .36, 2.17), (x0, 4.45, x0 + .36, 8.42), (x0, 11.95, x0 + .36, 13.95), (-15.25, y0, -11.3, y0 + .36), (x1 - .36, .25, x1, 4.15), (x1 - .36, 7.88, x1, 13.78), (-13.28, y1 - .36, -11.33, y1), (-7.52, y1 - .36, -5.58, y1)):
        block(*q)
    for y in (9.0, 11.8):
        block(-13.55, y - .36, -9.64, y + .36); WALLS.append((-13.50, y - .34, -9.69, y + .34))
    tall_window(S, -9.0, .95, 1.2, 2.3, (0.035, 0.050, 0.035), 46)
    houses.boards(S, -6.9, 1.0, 1.2, 2.2, 5)
    rooms.door(W, 3.4, 1.0, 2.15)        # gabinet ojca
    rooms.door(W, 10.7, 1.0, 2.15)       # pokój muzyczny
    ladder(x1 - .95, 9.75, (.52, 0), 2.6, .22); block(x1 - 1.05, 9.5, x1, 10.0)
    # stół do czytania pod zieloną lampą
    X0, Y = -10.5, 4.3
    placed(X0, Y, 0, table_set, 2.5, 1.1, .78); block(X0 - 1.4, Y - 1.25, X0 + 1.4, Y + 1.1)
    for s in (-.72, .72):
        lit = s < 0
        lathe((X0 + s, Y + .03, .78), [(.09, 0), (.08, .015), (.018, .03), (.016, .30), (.03, .32)], BRASS(), 16); lathe((X0 + s, Y + .03, 1.05), [(.15, 0), (.13, .06), (.05, .12)], glow((0.05, 0.30, 0.10), 1.6) if lit else kit.glass(), 18)
        if lit:
            lamp((X0 + s, Y + .03, 1.02), LAMP, 46, .08)
    rooms.chair(X0 - .8, Y - .88, 176); rooms.chair(X0 + .25, Y - .82, 196); rooms.chair(X0 - .45, Y + .88, 8); rooms.chair(X0 + .75, Y + .92, -14)
    rr = random.Random(9)
    tint = ((0.13, 0.030, 0.025), (0.035, 0.060, 0.045), (0.040, 0.045, 0.085), (0.16, 0.10, 0.045), (0.075, 0.045, 0.028))
    for x, y, z, n in ((X0 - .1, Y + .25, .78, 5), (X0 + 1.0, Y - .25, .78, 3), (-14.6, 8.9, 0, 6), (-14.7, 11.3, 0, 8), (-9.2, 9.9, 0, 4), (-14.2, 1.1, 0, 7), (-13.3, 10.2, 0, 5), (-7.4, 1.0, 0, 3), (-9.3, 12.5, 0, 7)):
        for i in range(n):
            box((x + rr.uniform(-.03, .03), y + rr.uniform(-.03, .03), z + i * .046), (.27, .19, .044), flat(tint[rr.randrange(5)], .7), rr.uniform(-28, 28))
    for i in range(46):  # książki zrzucone z półek
        box((rr.uniform(-15.0, -5.8), rr.uniform(6.6, 13.8), 0), (.26, .18, .035), flat(tint[rr.randrange(5)], .7), rr.uniform(0, 180))
        paper(rr.uniform(-15.0, -5.8), rr.uniform(.8, 13.9), .004, rr.uniform(0, 180))
    placed(-6.55, 1.55, 40, rooms.armchair, 0, 0, 0); block(-7.0, 1.1, -6.1, 2.0)
    placed(-14.4, 2.1, 118, rooms.armchair, 0, 0, 0); block(-14.85, 1.65, -13.95, 2.5)
    # globus na trójnogu
    wd = timber(OAK, "z")
    for a in (90, 210, 330):
        rod((-7.0 + .24 * math.cos(math.radians(a)), 4.5 + .24 * math.sin(math.radians(a)), 0), (-7.0, 4.5, .62), .018, wd)
    lathe((-7.0, 4.5, .60), [(.02, 0), (.17, .07), (.25, .20), (.27, .29), (.25, .38), (.17, .51), (.02, .58)], flat((0.13, 0.115, 0.07), .5, .5, .9), 24)
    sweep([(-7.0 + .31 * math.cos(math.pi * 2 * i / 24), 4.5, .89 + .31 * math.sin(math.pi * 2 * i / 24)) for i in range(24)], .016, .03, BRASS(), (0, 1, 0), closed=True); block(-7.25, 4.25, -6.75, 4.75)
    houses.rug(X0, Y, 4.2, 3.0, (0.045, 0.065, 0.045))
    sconce(N, -8.15, 2.05, 18); sconce(E, 7.45, 2.1, 15, False); sconce(W, 9.35, 2.1, 0); sconce(W, 11.45, 2.1, 15, False); sconce(N, -13.7, 2.05, 14)
    placed(-7.6, 9.8, 0, houses.hanging_lamp, 0, 0, 2.95, h, 44); placed(-14.5, 8.9, 0, houses.hanging_lamp, 0, 0, 2.95, h, 26)
    blood(-7.55, 8.25, .5, 13)


# --------------------------------------------------- korytarz i kominek ---
def corridor(gaps):
    x0, x1, y0, y1, h = 5.2, 17.5, 5.5, 7.7, 3.5
    red, wains = wallpaper((0.105, 0.034, 0.030), (0.130, 0.048, 0.038)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, red, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, red, (), wains)
    side(W, y0, y1, h, red, gaps["W"], wains, timber(DARK, "z")); side(E, y0, y1, h, red, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "x", .45), planks((0.085, 0.052, 0.030), .2, "y"), (7.0, 9.2, 11.4, 13.6, 15.8))
    runner(x0 + .15, 6.05, x1 - .3, 7.15, (0.085, 0.018, 0.024))
    rooms.door(S, 11.0, 1.0, 2.15)       # salonik matki, zamknięty na zawsze
    rooms.door(E, 6.6, 1.5, 2.35)        # sala balowa
    E.box(6.58, 6.62, .03, .06, 0, 2.35, timber(DARK, "z"))
    sconce(N, 8.2, 1.85, 20); sconce(S, 8.9, 1.85, 0, False); sconce(N, 14.6, 1.85, 26); sconce(S, 12.35, 1.95, 40); sconce(S, 16.2, 1.85, 0, False)
    old = flat((0.085, 0.07, 0.05), .6, .4, .9)
    for f, u, w, h_ in ((N, 6.35, .52, .68), (N, 7.15, .42, .54), (S, 7.0, .62, .8), (S, 13.3, .9, .66), (N, 13.1, .46, .6), (N, 16.1, .5, .66)):
        frame(f, u, 1.42, w, h_, old)
    placed(6.35, y0, 180, cabinet, 1.1, .82, .34, None, 2); block(5.78, y0, 6.92, y0 + .38); oil_lamp(6.1, y0 + .17, .82, 0); bottle(6.6, y0 + .16, .82)
    placed(15.1, y0 + .30, 180, shrouded, 1.35, .46, .5, 5, 1.0); block(14.35, y0, 15.9, y0 + .62)
    marks = flat((0.050, 0.030, 0.026), .9)
    for i in range(9):  # ślady po pięściach na drzwiach saloniku
        rr = random.Random(40 + i)
        lathe(S.p(11.0 + rr.uniform(-.38, .38), .034, 1.25 + rr.uniform(-.30, .42)), [(0, .002), (rr.uniform(.025, .05), .002), (.06, .0)], marks, 9, (0, 1, 0))


PLAN_AT = (15.835, 11.1, 2.27)   # środek ramy na okapie kominka


def fire_room(gaps):
    x0, x1, y0, y1, h = 5.2, 16.3, 7.9, 14.3, 3.7
    brown, wains = wallpaper((0.120, 0.088, 0.058), (0.150, 0.112, 0.074)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, brown, gaps["N"], wains, timber(DARK, "z")); side(S, x0, x1, h, brown, gaps["S"], wains, timber(DARK, "z"))
    side(W, y0, y1, h, brown, (), wains); side(E, y0, y1, h, brown, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "y", .45), planks((0.085, 0.052, 0.030), .2, "x"), (9.4, 11.1, 12.8), "x")
    placed(x1, 11.1, -90, houses.fireplace, 2.0, 1.35, True, (0.10, 0.09, 0.085), h); block(x1 - 1.05, 9.6, x1, 12.6)
    rooms.candle(x1 - .32, 10.1, 1.72, .14, 0); rooms.candle(x1 - .32, 12.1, 1.72, .10, 9)
    # rama nad kominkiem: sam plan willi wisi w niej w grze, dopóki Marek go nie zabierze (scripts/villa.gd, hang_plan)
    before = set(bpy.data.objects)
    gilt = timber((0.26, 0.17, 0.05), "x")
    bx(-.49, -.018, -.37, .49, 0, .37, flat((0.050, 0.040, 0.030), .9))
    for s in (-1, 1):
        bx(-.56, -.060, s * .36 - .05, .56, .01, s * .36 + .05, gilt); bx(s * .49 - .06, -.066, -.41, s * .49 + .06, .01, .41, gilt)
        bx(-.44, -.040, s * .305 - .008, .44, -.01, s * .305 + .008, BRASS())
    lathe((0, -.01, .56), [(.022, 0), (.03, .01), (.012, .03)], BRASS(), 10, (0, -1, 0))
    for s in (-1, 1):
        rod((0, -.03, .56), (s * .40, -.02, .40), .006, IRON(), 6)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = Matrix.Translation(PLAN_AT) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Rotation(-.07, 4, "X") @ o.matrix_world
    lamp((15.05, 11.1, 2.75), LAMP, 11, .15)           # blask świec z gzymsu pada na ramę
    cx, cy = 10.9, 11.4
    houses.rug(cx, cy, 4.0, 3.0, (0.10, 0.022, 0.026))
    placed(cx, cy, 0, table_set, 2.2, 1.15, .78); block(cx - 1.45, cy - 1.05, cx + 1.45, cy + 1.05)
    for x, y, rot in ((-.55, -.86, 178), (.55, -.88, 190), (-.60, .88, -6), (.50, .86, 4)):
        rooms.chair(cx + x, cy + y, rot)
    rooms.chair(cx + 1.36, cy + .10, -82)
    candles([(cx - .15, cy + .03, .78), (cx - .03, cy + .10, .78), (cx + .07, cy - .03, .78)], 11, 4, 1); bottle(cx + .5, cy + .2, .78, (0.05, 0.022, 0.01)); bottle(cx + .6, cy + .07, .78); plate(cx - .6, cy - .3, .78); plate(cx + .45, cy - .33, .78)
    lth, q = flat((0.055, 0.028, 0.014), .45, .2, .4), (cx + 1.35, cy - .05)     # pas na oparciu krzesła
    sweep([(q[0] + .19, q[1], .50), (q[0] + .25, q[1], .93), (q[0] + .29, q[1] + .02, .97), (q[0] + .34, q[1] + .03, .90), (q[0] + .35, q[1] + .04, .40)], .045, .006, lth, (0, 1, 0)); box((q[0] + .19, q[1], .43), (.012, .055, .07), BRASS())
    placed(14.55, 9.15, -140, rooms.armchair, 0, 0, 0); block(14.1, 8.7, 15.05, 9.6); placed(14.45, 13.3, -52, rooms.armchair, 0, 0, 0); block(14.0, 12.85, 14.95, 13.75)
    placed(x0, 10.4, 90, cabinet, 1.7, .92, .46, None, 2); block(x0, 9.5, x0 + .52, 11.3); oil_lamp(x0 + .22, 10.9, .92, 0); bottle(x0 + .2, 9.95, .92); bottle(x0 + .27, 10.07, .92, (0.03, 0.018, 0.01))
    placed(7.3, y0, 180, houses.tall_clock); block(7.0, y0, 7.6, y0 + .36)
    family(N.p, N, 11.0, 1.55); sconce(N, 9.5, 1.9, 9, False); sconce(N, 12.5, 1.9, 0, False); sconce(S, 13.3, 1.9, 0); sconce(W, 12.8, 1.9, 16)
    old = flat((0.10, 0.085, 0.06), .6, .4, .9)
    frame(S, 8.6, 1.45, .56, .72, old); frame(S, 12.45, 1.45, .8, .6, old); frame(W, 9.0, 1.45, .5, .66, old); frame(E, 13.6, 1.5, .5, .66, old)
    placed(15.3, y1, 0, cabinet, 1.3, 1.05, .46, None, 2); block(14.6, y1 - .52, x1, y1)
    blood(13.6, 9.0, .55, 21)


# ---------------------------------------------------------------- jadalnia ---
def dining(gaps):
    x0, x1, y0, y1, h = -13.9, 8.0, 14.5, 23.3, 3.9
    blue, wains = wallpaper((0.062, 0.072, 0.092), (0.082, 0.092, 0.110)), planks((0.085, 0.046, 0.026), .16, "z", .5)
    N, S, W, E = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1)
    side(N, x0, x1, h, blue, (), wains); side(S, x0, x1, h, blue, gaps["S"], wains, timber(DARK, "z"))
    side(W, y0, y1, h, blue, (), wains); side(E, y0, y1, h, blue, (), wains)
    floor_and_ceiling(x0, x1, y0, y1, h, planks((0.115, 0.064, 0.036), .17, "x", .45), planks((0.085, 0.052, 0.030), .2, "y"), [x0 + 2.19 * k for k in range(1, 10)])
    L, x, y = 6.5, -2.95, 18.9
    houses.rug(x, y, 15.4, 3.6, (0.055, 0.020, 0.040))
    wd, dk = timber(OAK, "x"), timber(DARK, "z")
    bx(x - L, y - .62, .73, x + L, y + .62, .78, wd); bx(x - L + .08, y - .54, .62, x + L - .08, y + .54, .73, timber(DARK, "x"))
    for i in range(6):
        for s in (-1, 1):
            lathe((x - L + .25 + i * (2 * L - .5) / 5, y + s * .44, 0), [(.05, 0), (.06, .05), (.035, .10), (.07, .30), (.04, .50), (.06, .62)], dk, 10)
    bx(x - L - .02, y - .26, .781, x + L + .02, y + .26, .786, cloth((0.30, 0.28, 0.23)))
    chair, dish = prefab(rooms.chair, 0, 0, 0), prefab(plate, 0, 0, 0, .13)
    rr = random.Random(17)
    door = Vector((gaps["S"][0][0] + .85, y0))       # w stanie KRZESLA wszystkie patrzą na to przejście

    def seat(px, py, rot, *tip):
        before = set(bpy.data.objects)
        stamp(chair, px, py, rot, *tip)
        for o in set(bpy.data.objects) - before:
            o["bez"] = [KRZESLA, OBA]
        before = set(bpy.data.objects)
        v = door - Vector((px, py))
        stamp(chair, px + (rr.uniform(-.04, .04)), py, math.degrees(math.atan2(v.x, -v.y)))
        for o in set(bpy.data.objects) - before:
            o["stan"] = [KRZESLA, OBA]
    for i in range(12):
        px = x - 5.83 + i * 1.06
        for s in (-1, 1):
            stamp(dish, px, y + s * .42, 0, .78)
            if rr.random() < .55:
                heap((px, y + s * .42, .80), .085, .035, kit.salt() if rr.random() < .6 else flat((0.07, 0.045, 0.02), .8, .9, .6), i, .9)
            if rr.random() < .5:
                lathe((px + .17, y + s * .34, .78), [(.03, 0), (.006, .01), (.006, .07), (.035, .10), (.032, .16)], kit.glass(), 10)
            if (i, s) in ((2, -1), (9, 1)):    # dwa krzesła leżą przewrócone
                seat(px + .3 * s, y + s * 1.55, 30 - 170 * (s > 0), .21, ("Y", 90))
            else:
                seat(px + rr.uniform(-.05, .05), y + s * rr.uniform(.88, 1.0), (0 if s > 0 else 180) + rr.uniform(-9, 9))
    for s in (-1, 1):
        seat(x + s * (L + .36), y, -90 * s + (6 if s > 0 else -10))
    discard(chair, dish)
    block(x - L - .66, y - 1.22, x + L + .66, y + 1.22)
    for k in (-4.4, 0, 4.4):
        px = x + k
        lathe((px, y, .786), [(.10, 0), (.09, .02), (.02, .04), (.02, .34), (.04, .36)], BRASS(), 14)
        for j in range(5):
            a = 2 * math.pi * j / 5
            q = (px + .17 * math.cos(a), y + .17 * math.sin(a), 1.17)
            rod((px, y, 1.10), q, .010, BRASS(), 6); lathe(q, [(.03, 0), (.012, .012), (.012, .10 + .02 * (j % 3))], flat((0.55, 0.50, 0.38), .5), 8)
            if k <= 0 and (k == 0 or j < 2):
                lathe((q[0], q[1], 1.28 + .02 * (j % 3)), [(.003, 0), (.010, .016), (.006, .036), (.001, .052)], glow((1.0, 0.66, 0.28), 30.0), 8).visible_shadow = False
        if k <= 0:
            lamp((px, y, 1.56), LAMP, 46 if k == 0 else 30, .16)
    rooms.ROOM[0], was = "", rooms.ROOM[0]           # za tymi oknami jest galeria dla służby, a nie ogród
    for u in (-11.6, -8.2, -4.8, -1.4, 2.0, 5.4):
        tall_window(N, u, .85, 1.2, 2.35, (0.045, 0.045, 0.070), 42)
    rooms.ROOM[0] = was
    rooms.door(W, 18.5, 1.0, 2.15); rooms.door(E, 18.5, 1.0, 2.15)       # pokój służby i kuchnia
    new = planks((0.19, 0.135, 0.085), .2, "y")      # drzwi do kuchni ktoś zabił gwoździami
    for a, b in ((.45, .62), (.98, .86), (1.42, 1.60), (1.95, 1.80)):
        beam(E.p(17.72, .12, a), E.p(19.28, .12, b), .17, new, .035)["bez"] = [OTWARTA, OBA]
    for k, (a, b) in enumerate((((7.5, 17.1), (6.6, 16.0)), ((7.2, 17.0), (7.7, 15.6)), ((6.9, 16.5), (5.5, 16.9)), ((7.75, 19.6), (7.3, 20.0)))):      # a potem leżą na podłodze
        beam((*a, .02 + .03 * (k % 2)), (*b, .02 + .03 * (k % 2)), .17, new, .035)["stan"] = [OTWARTA, OBA]
    placed(x1, 21.4, -90, cabinet, 2.3, .95, .50, None, 3); block(x1 - .56, 20.2, x1, 22.6)
    lathe((x1 - .28, 21.9, .95), [(.16, 0), (.20, .04), (.17, .16), (.05, .22), (.02, .27)], metal((0.42, 0.40, 0.36), .4, .35), 18); bottle(x1 - .2, 20.65, .95); bottle(x1 - .3, 20.77, .95, (0.05, 0.022, 0.01)); oil_lamp(x1 - .25, 21.3, .95, 0)
    placed(-3.1, y0, 180, cabinet, 2.6, 1.0, .50, None, 3); block(-4.45, y0, -1.75, y0 + .56)
    for k, r in ((-3.9, .15), (-3.1, .17), (-2.3, .15)):
        lathe((k, y0 + .26, 1.0), [(r, 0), (r * 1.2, .03), (r * .3, .05), (r * .3, .12)], metal((0.42, 0.40, 0.36), .4, .35), 18)
    sconce(S, -6.3, 1.9, 0); sconce(S, 4.6, 1.9, 20); sconce(S, -12.3, 1.9, 0); sconce(W, 20.6, 1.9, 16); sconce(E, 16.0, 1.9, 14)
    for u, w, h_ in ((-7.3, .8, .9), (.4, .95, .70), (-5.2, .6, .76), (2.6, .6, .76), (-3.1, 1.3, .9)):
        frame(S, u, 1.62, w, h_, flat((0.075, 0.06, 0.045), .6, .4, .9))
    smear((-11.9, 15.0), (-10.6, 20.6), .32, 5); blood(-10.6, 20.8, .42, 6)


def later(cams, state, *names):
    """Te same ujęcia po zdarzeniu, pod nazwami z końcówką _po."""
    return cams | {n + "_po": dict(cams[n], zone=[], hold=[], stan=state) for n in names}


def willa():
    houses.SOLID.clear(); WALLS.clear()
    lib_e, cor_w = (5.1, 6.9, 2.35, .55), (5.7, 7.5, 2.30, .50)
    n_lib, n_fire, s_fire = (-10.35, -8.65, 2.40, 0), (5.75, 7.45, 2.40, 0), (9.85, 11.55, 2.35, 0)
    hall(lib_e, cor_w)
    library({"N": [n_lib], "E": [lib_e]})
    corridor({"N": [s_fire], "W": [cor_w]})
    fire_room({"N": [n_fire], "S": [s_fire]})
    dining({"S": [n_lib, n_fire]})
    views = {
        "willa_hol": cam((0, -6.5, 5.0), (0, 8, 2.6), 50, (-X, 3.5, X, 7.2)) | dict(near=7.95),
        "willa_drzwi": cam((-4.7, 7.0, 3.9), (.62, .43, .5), 60, (-X, Y0, X, 3.5)),
        "willa_schody_w": cam((-4.75, 4.4, 3.5), (-3.3, 10.2, .7), 56, (-X, 7.2, -2.0, 11.3)),
        "willa_schody_e": cam((4.75, 4.4, 3.5), (3.3, 10.2, .7), 56, (2.0, 7.2, X, 11.3)),
        "willa_piwnica": cam((-4.75, 9.9, 3.2), (-3.2, 13.6, .7), 64, (-X, 11.3, -2.0, Y1)),
        "willa_wozek": cam((4.75, 9.9, 3.2), (3.2, 13.6, .7), 64, (2.0, 11.3, X, Y1)),
        "willa_luk": cam((3.7, 2.6, 1.75), (-5.2, 6.1, 1.35), 42),
        "willa_biblioteka": cam((-5.65, .65, 3.5), (-11.2, 5.0, .6), 62, (-15.6, .2, -9.0, 7.4)),
        "willa_czytelnia": cam((-11.6, .5, 3.5), (-6.4, 4.0, .6), 62, (-9.0, .2, -5.1, 7.4)),
        "willa_regaly": cam((-9.3, 14.0, 3.55), (-6.9, 8.6, .5), 62, (-9.5, 7.4, -5.2, 12.0)),
        "willa_regaly_n": cam((-5.6, 9.9, 3.5), (-9.3, 13.9, .5), 64, (-10.6, 12.0, -5.2, 14.45)),
        "willa_muzyka": cam((-13.8, 6.2, 3.5), (-14.7, 11.3, .3), 62, (-15.6, 8.7, -13.5, 14.3)),
        "willa_rzedy": cam((-15.45, 10.0, 3.5), (-10.6, 10.5, .2), 62, (-13.5, 9.3, -9.5, 11.5)),
        "willa_rzedy_n": cam((-8.7, 13.9, 3.5), (-14.0, 12.9, .2), 62, (-13.5, 12.1, -10.6, 14.3)),
        "willa_rzedy_s": cam((-7.4, 6.9, 3.5), (-13.6, 8.0, .2), 58, (-15.6, 7.4, -9.5, 8.7)),
        "willa_korytarz_w": cam((13.2, 7.55, 3.3), (7.5, 6.5, .3), 56, (5.1, 5.5, 10.9, 7.8)),
        "willa_korytarz": cam((8.6, 5.65, 3.3), (14.4, 6.8, .3), 56, (10.9, 5.5, 17.5, 7.8)),
        "willa_kominek": cam((5.55, 8.2, 3.3), (11.6, 11.9, .6), 60, (9.0, 7.8, 16.3, 14.3)),
        "willa_kominek_2": cam((13.9, 8.2, 3.3), (7.2, 12.2, .5), 60, (5.2, 7.9, 9.0, 14.4)),
        "willa_jadalnia_w": cam((-5.4, 23.1, 3.6), (-11.7, 18.6, .6), 62, (-13.9, 14.4, -8.0, 23.3)),
        "willa_jadalnia": cam((-13.5, 22.9, 3.5), (-4.0, 18.0, .5), 54, (-8.0, 14.5, -2.9, 23.3)),
        "willa_jadalnia_2": cam((7.6, 22.9, 3.5), (-1.9, 18.0, .5), 54, (-2.9, 14.5, 2.6, 23.3)),
        "willa_jadalnia_e": cam((-.5, 23.1, 3.6), (5.8, 18.6, .6), 62, (2.6, 14.4, 8.0, 23.3))}
    opened = {n + "_otw" + k: dict(views[n], zone=[], hold=[], stan=state) for n in ("willa_jadalnia", "willa_jadalnia_e") for k, state in (("", OTWARTA), ("_po", OBA))}
    return dict(offset=(600, -150, 0), area=(-16, -4, 18, 24), map=(1110, 255), ambient=(0.022, 0.019, 0.019), fire=True, solid=list(houses.SOLID), start=(0, 2.0), occluders=list(WALLS), cameras={
        **later(later(views, BEZ_CORKI, "willa_kominek", "willa_kominek_2"), KRZESLA, "willa_jadalnia_w", "willa_jadalnia", "willa_jadalnia_2", "willa_jadalnia_e"), **opened,
        **{n + "_zej": dict(views[n], zone=[], hold=[], stan=ZEJSCIE) for n in ("willa_hol", "willa_schody_w", "willa_schody_e")}})
