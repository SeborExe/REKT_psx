"""Wielka willa (17), parter: hol z zastawionymi schodami i sypialnia za szerokim przejściem. Drzwi do łazienki są zamknięte, a spod nich pada światło.

Zasady jak w houses.py i cellars.py.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
from cellars import wall
from houses import BRASS, Shell, blood, block, bottle, cabinet, cam, chair_down, chandelier, frame, hanging_lamp, oil_lamp, paper, placed, plate, rug, smear, table_set
from kit import COLD, IRON, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, curtain, sheet, soft, wallpaper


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


def stairs(x0, x1, y0, y1, n, rise):
    """Schody wzdłuż zachodniej ściany, w górę na północ. Dolne stopnie giną pod meblami."""
    wd, dk = timber(OAK, "x"), timber(DARK, "x")
    d = (y1 - y0) / n
    for i in range(n):
        bx(x0, y0 + i * d, 0 if i < 4 else i * rise - .2, x1, y0 + (i + 1) * d, (i + 1) * rise - .035, planks((0.10, 0.056, 0.031), .2, "x", .5))
        bx(x0, y0 + i * d - .03, (i + 1) * rise - .035, x1 + .03, y0 + (i + 1) * d, (i + 1) * rise, wd)
        bx(x0 + .25, y0 + i * d - .034, (i + 1) * rise - .034, x1 - .22, y0 + (i + 1) * d, (i + 1) * rise + .006, cloth((0.11, 0.022, 0.024)))
        for k in (.25, .75):  # tralki
            y = y0 + (i + k) * d
            lathe((x1 - .03, y, (i + 1) * rise), [(.020, 0), (.014, .12), (.026, .30), (.014, .46), (.018, .80)], dk, 8)
    beam((x1 - .03, y0 + .1, rise + .84), (x1 - .03, y1, n * rise + .84), .06, timber(DARK, "y"))
    bx(x1 - .11, y0 - .13, 0, x1 + .05, y0 + .03, 1.18, timber(DARK, "z")); lathe((x1 - .03, y0 - .05, 1.18), [(.05, 0), (.09, .06), (.08, .13), (.02, .17)], dk, 14)


def willa():
    x0, x1, y0, y1, h = -4.2, 4.2, -4.8, 4.8, 3.2
    P, B = (1.10, 1.32), (-2.75, -2.55)     # ściana między holem a sypialnią i zachodnia ściana sypialni
    gate = (.75, 2.35, 2.42)
    green, blue = wallpaper((0.070, 0.092, 0.072), (0.096, 0.116, 0.086)), wallpaper((0.112, 0.092, 0.108), (0.142, 0.118, 0.128))
    s = Shell(x0, x1, y0, y1, h, green, planks((0.115, 0.066, 0.038), .17, "y", .45), planks((0.085, 0.046, 0.026), .16, "z", .5), beams=(-2.8, -1.2, .4, 2.0, 3.5), top=1.0)
    wall(B[0], P[0], x1, P[1], h, green, [gate]); wall(B[0], P[1], B[1], y1, h, blue); bx(x0, P[0], 0, B[0], y1, h, flat((0.012, 0.010, 0.009), .95)); block(x0, P[0], B[0], y1)
    inner = houses.Face("S", y1 - .012), houses.Face("W", x1 - .012), houses.Face("N", P[1] + .004), houses.Face("E", B[1])
    for f, a, b in ((inner[0], B[1], x1), (inner[1], P[1], y1)):  # w sypialni jest inna tapeta niż w holu
        f.box(a, b, -.004, .004, 1.0, h, blue)
    inner[2].box(B[1], gate[0], 0, .004, 0, h, blue); inner[2].box(gate[1], x1, 0, .004, 0, h, blue)
    wains, dk = planks((0.085, 0.046, 0.026), .16, "z", .5), timber(DARK, "x")
    front = houses.Face("S", P[0])
    for f, a, b in ((front, B[0], gate[0]), (front, gate[1], x1), (inner[2], B[1], gate[0]), (inner[2], gate[1], x1), (inner[3], P[1], y1)):
        f.box(a, b, 0, .022, 0, 1.0, wains); f.box(a, b, 0, .045, .98, 1.04, dk); f.box(a, b, 0, .036, 0, .13, dk)
    for f in (front, inner[2]):  # szeroka rama przejścia, skrzydeł już nie ma
        for u in (gate[0], gate[1]):
            f.box(u - .09, u + .09, 0, .06, 0, gate[2] + .02, timber(DARK, "z"))
        f.box(gate[0] - .16, gate[1] + .16, 0, .08, gate[2], gate[2] + .18, dk)
    bx(gate[0], P[0] - .02, .0, gate[1], P[1] + .02, .012, timber(OAK, "x"))

    # hol
    rooms.door(s.S, -1.3, 1.10, 2.25)
    rooms.window(s.S, 1.55, 1.05, 1.0, 1.55, (0.060, 0.030, 0.026)); lamp((1.55, y0 + .34, 1.85), COLD, 13, .35)
    houses.boards(s.E, -1.7, 1.05, 1.0, 1.45, 8)
    rug(-.10, -2.05, 2.1, 3.4, (0.085, 0.020, 0.026))
    stairs(x0, -2.95, -1.75, P[0], 11, .19)
    lamp((-3.45, .75, 2.75), COLD, 16, .3)               # z piętra spływa blade światło
    # barykada: szafa w poprzek schodów, krzesła i deski
    placed(-3.55, -1.95, 6, cabinet, 1.20, 1.55, .50, None, 2); block(x0, -2.55, -2.86, P[0])
    box((-3.55, -.62, .95), (.95, .46, .42), planks((0.12, 0.075, 0.042), .15, "x"), 9, 0, -9)
    placed(-3.35, -2.20, 24, lambda: _tipped(.02, 1.62))
    for a, b in (((-4.1, -2.52, .55), (-2.86, -2.40, 1.10)), ((-4.1, -2.46, 1.35), (-2.84, -2.53, .62))):
        beam(a, b, .15, planks((0.17, 0.12, 0.075), .2, "x"), .03)
    # meble pod prześcieradłami i zasłonięte lustro
    placed(3.45, -3.55, -72, shrouded, 1.55, .62, .46, 3, .92); block(2.95, y0, x1, -2.60)
    placed(3.72, -.10, -90, shrouded, 1.35, .50, .88, 7); block(3.28, -.95, x1, .72)
    placed(-1.0, P[0] - .26, 0, shrouded, .95, .32, 1.62, 11); block(-1.55, P[0] - .50, -.45, P[0])
    # stolik przy wejściu z telefonem i nieotwartą pocztą
    placed(-3.35, y0 + .34, 180, table_set, 1.15, .48, .80); block(x0, y0, -2.72, y0 + .66)
    telephone(-3.55, y0 + .33, .80)
    for i in range(5):
        paper(-3.16 + .05 * math.sin(i * 2.2), y0 + .33 + .03 * math.cos(i * 3), .80 + i * .004, 31 * i, .19, .11)
    # portret rodziny z dziurą w miejscu jednej głowy
    family(s.E.p, s.E, .42, 1.62); frame(front, 3.25, 1.55, .46, .60, flat((0.10, 0.085, 0.06), .6, .4, .9)); frame(front, -1.95, 1.52, .52, .66, flat((0.085, 0.07, 0.05), .6, .4, .9))
    marks = flat((0.055, 0.045, 0.036), .9)
    for i in range(6):  # ślady po pięściach przy przejściu
        rr = random.Random(40 + i)
        q = front.p(.18 + rr.uniform(-.32, .28), .004, 1.30 + rr.uniform(-.22, .42))
        lathe(q, [(0, .002), (rr.uniform(.025, .05), .002), (.06, .0)], marks, 9, (0, -1, 0))
    placed(.45, -1.55, 0, chandelier, 2.74, 8, .62, 78); oil_lamp(-2.92, y0 + .20, .80, 30)
    blood(.9, -.9, .36, 4); smear((.9, -.9), (1.6, 2.1), .36, 9)
    for i in range(9):
        heap((-1.9 + .15 * i, y0 + .24, 0), .09, .035, kit.salt(), i, .8)

    # sypialnia: podwójne łóżko, dwa różne światy po obu jego stronach
    placed(x1 - .04, 3.60, -90, big_bed); block(2.12, 2.72, x1, 4.48)
    placed(3.95, 2.38, -90, cabinet, .52, .60, .42, None, 1); block(3.70, 2.10, x1, 2.68); placed(3.95, 4.62, -90, cabinet, .30, .60, .42, None, 1)
    oil_lamp(4.02, 2.28, .60, 26)
    placed(.35, y1, 0, cabinet, 1.45, .92, .50, None, 3); block(-.40, y1 - .56, 1.10, y1); mirror(s.N, .35, 1.12)
    plate(.70, y1 - .26, .92); bottle(-.18, y1 - .20, .92); bottle(-.08, y1 - .28, .92, (0.03, 0.018, 0.01))
    # wózek pod ścianą, klocki i pas przewieszony przez krzesło
    placed(-2.18, 1.86, 32, pram); block(B[1], P[1], -1.70, 2.36)
    for i in range(5):
        rr = random.Random(70 + i)
        box((-1.35 + rr.uniform(-.3, .5), 1.72 + rr.uniform(-.2, .3), 0), (.075, .075, .075), flat(((0.24, 0.05, 0.035), (0.05, 0.10, 0.17), (0.26, 0.19, 0.06), (0.06, 0.12, 0.06), (0.30, 0.27, 0.20))[i], .6), rr.uniform(0, 90))
    rooms.chair(3.75, 1.72, -100); block(3.45, P[1], x1, 2.02)
    lth = flat((0.055, 0.028, 0.014), .45, .2, .4)
    sweep([(3.52, 1.60, .47), (3.55, 1.60, .55), (3.62, 1.62, .93), (3.68, 1.64, .97), (3.74, 1.66, .90), (3.76, 1.67, .42)], .045, .006, lth, (0, 1, 0)); box((3.50, 1.60, .40), (.012, .055, .07), BRASS())
    rug(.55, 3.05, 2.2, 1.5, (0.050, 0.045, 0.075))
    # drzwi do łazienki: światło w szparze i zasuwa od tej strony
    rooms.door(s.N, -1.62, .92, 2.05)
    s.N.box(-2.06, -1.18, .031, .036, .004, .026, glow((1.0, 0.72, 0.38), 7.0)); lamp((-1.62, y1 - .20, .05), LAMP, 9, .10); lamp((-1.62, y1 - .55, .04), LAMP, 4, .20, export=False)
    bolt = IRON()
    for z in (.55, 1.62):
        s.N.box(-1.28, -1.02, .05, .075, z, z + .05, bolt); s.N.box(-1.13, -1.06, .03, .095, z - .02, z + .07, bolt)
    for i in range(9):  # paznokcie przy progu
        rr = random.Random(i)
        s.N.beam(-1.95 + i * .075, .08 + rr.uniform(.0, .25), -1.93 + i * .075, .02 + rr.uniform(0, .06), .006, flat((0.30, 0.24, 0.16), .9), .034)
    rooms.window(s.E, 3.60, 1.35, .9, 1.25, (0.055, 0.045, 0.062)); lamp((x1 - .34, 3.60, 1.95), COLD, 12, .3)
    hanging_lamp(-.45, 2.55, 2.10, h, 34)
    return dict(offset=(300, -150, 0), map=(1110, 255), ambient=(0.040, 0.034, 0.031), fire=False, solid=list(houses.SOLID), start=(-1.3, -3.9), occluders=[(B[0], P[0], gate[0], P[1]), (gate[1], P[0], x1, P[1])], cameras={
        "willa_drzwi": cam((2.55, .55, 2.95), (-1.05, -3.75, .55), 60, (x0, y0, x1, -2.55)),
        "willa_hol": cam((-2.55, -4.45, 2.90), (1.15, .30, .85), 62, (x0, -2.55, x1, P[0] + .11)),
        "willa_sypialnia": cam((-2.25, 4.50, 2.75), (1.55, 1.75, .75), 64, (.35, P[0] + .11, x1, y1)),
        "willa_lazienka": cam((3.35, 1.62, 2.75), (-1.25, 4.05, .70), 58, (B[1], P[0] + .11, .35, y1))})


def _tipped(x, z):
    """Krzesło rzucone nogami do góry na szafę."""
    before = set(bpy.data.objects)
    rooms.chair(0, 0, 0)
    M = Matrix.Translation((x, .1, z + .92)) @ Matrix.Rotation(math.radians(172), 4, "X")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def telephone(x, y, z):
    bk, br = flat((0.012, 0.011, 0.011), .25, .1, .3), BRASS()
    box((x, y, z), (.17, .15, .05), bk); lathe((x, y, z + .05), [(.05, 0), (.03, .05), (.028, .10)], bk, 12)
    lathe((x, y + .06, z + .06), [(.045, 0), (.045, .006), (.012, .007)], br, 16, (0, .8, .6))
    # słuchawka zdjęta z widełek, zwisa na sznurze
    sweep([(x + .05, y + .02, z + .03), (x + .20, y + .12, z + .02), (x + .30, y + .27, z - .10), (x + .31, y + .29, z - .42)], .012, .012, bk)
    rod((x + .31, y + .29, z - .42), (x + .31, y + .29, z - .60), .014, bk)
    for k in (-.42, -.60):
        lathe((x + .31, y + .31, z + k), [(.032, 0), (.030, .02), (.012, .03)], bk, 12, (0, -1, 0))


def big_bed():
    """Podwójne łóżko, wezgłowiem do ściany (na północ). Jedna strona zasłana, druga rozkopana."""
    dk, linen, quilt = timber(DARK, "x"), cloth((0.33, 0.31, 0.26)), cloth((0.085, 0.060, 0.088))
    bx(-.86, -.07, 0, .86, 0, 1.20, planks((0.10, 0.055, 0.030), .22, "x", .4)); bx(-.90, -.09, 1.20, .90, .0, 1.26, dk)
    bx(-.86, -2.05, 0, .86, -1.99, .62, planks((0.10, 0.055, 0.030), .22, "x", .4)); bx(-.84, -2.0, .18, .84, -.06, .34, dk)
    bx(-.80, -1.98, .34, .80, -.08, .50, linen)
    soft((-.40, -.36, .57), (.62, .40, .15), linen, 4, .06); soft((.41, -.34, .56), (.62, .38, .12), linen, -9, .05)
    sheet(-.86, -1.98, .02, -.62, lambda x, y: .53 if x > -.80 else .53 - 4 * (-.80 - x), quilt, 3, .018, 30)
    sheet(.0, -1.98, .92, -1.10, lambda x, y: .55 + .10 * math.exp(-((x - .5) / .25) ** 2 - ((y + 1.4) / .22) ** 2) - (5 * (x - .80) if x > .80 else 0), quilt, 8, .06, 30)


def mirror(f, u, z):
    """Lustro nad komodą, stłuczone jednym uderzeniem."""
    br = timber((0.22, 0.15, 0.05), "x")
    f.box(u - .36, u + .36, 0, .03, z - .04, z + .94, br); f.box(u - .31, u + .31, .03, .034, z, z + .90, flat((0.055, 0.062, 0.066), .08, .02, .15))
    rr, ln = random.Random(12), flat((0.40, 0.41, 0.40), .5)
    for i in range(11):
        a, L = i * 2 * math.pi / 11 + rr.uniform(-.2, .2), rr.uniform(.16, .52)
        q = (u + .05, z + .55)
        e = (max(u - .30, min(u + .30, q[0] + L * math.cos(a))), max(z + .01, min(z + .89, q[1] + L * math.sin(a))))
        f.beam(q[0], q[1], e[0], e[1], .005, ln, .035)


def family(p, f, u, z):
    """Portret rodziny: cztery postacie, a ojcu ktoś wydłubał twarz."""
    f.box(u - .62, u + .62, 0, .04, z - .06, z + .92, timber((0.24, 0.16, 0.05), "y")); f.box(u - .55, u + .55, .04, .045, z, z + .86, flat((0.034, 0.028, 0.022), .5))
    skin, hole = flat((0.22, 0.155, 0.11), .6, .2, .6), flat((0.006, 0.005, 0.005), .95)
    for k, (a, top, w, c) in enumerate(((-.30, .72, .15, (0.020, 0.020, 0.026)), (.0, .62, .13, (0.075, 0.030, 0.032)), (.24, .44, .10, (0.10, 0.085, 0.075)), (.42, .36, .085, (0.045, 0.055, 0.07)))):
        mesh([p(u + a + x, .047 + k * .001, z + y) for x, y in ((-w, 0), (w, 0), (w * .95, top - .28), (w * .5, top - .17), (-w * .5, top - .17), (-w * .95, top - .28))], [tuple(range(6))], flat(c, .6), "postac")
        r = .062 if k < 2 else .050
        q = [p(u + a + r * math.cos(math.pi * i / 9), .048 + k * .001, z + top - .08 + r * 1.35 * math.sin(math.pi * i / 9)) for i in range(18)]
        mesh(q, [tuple(range(18))], hole if k == 0 else skin, "twarz")
