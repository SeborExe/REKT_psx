"""Droga do medalionu z kościoła: mała stodoła (11) i dom księdza (15), a do tego kasetka na klucz do kościoła.

Zasady jak w houses.py. Kasetkę stawia się tu w sypialni, a boards.py robi z niej obrazek do zagadki.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
import signs
from cellars import tagged, wall
from houses import (Shell, big_bed, bale, block, blood, boards, bottle, cabinet, cam, chair_down, cocoon, garment, hanging_lamp, hay_heap, jar, moon_window, old_floor, paper, placed, plate, rug,
                    scatter, shelf, silk, smear, table_set, tin, wardrobe, warped, web)
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, text, timber
from rooms import BRASS, DARK, LAMP, OAK, PINE, cloth, curtain, frame, oil_lamp, soft, wallpaper
from town import doorway, shifted


def crucifix(f, u, z, h=.55, fallen=0.0):
    """Drewniany krzyż z mosiężną figurką. fallen: o ile stopni się przekręcił."""
    t = math.radians(fallen)
    at = lambda a, b, o: f.p(u + a * math.cos(t) - b * math.sin(t), o, z + a * math.sin(t) + b * math.cos(t))
    wd, br = timber((0.060, 0.034, 0.018), "z"), BRASS()
    beam(at(0, -h / 2, .02), at(0, h / 2, .02), h * .10, wd, .03); beam(at(-h * .29, h * .20, .021), at(h * .29, h * .20, .021), h * .10, wd, .03)
    rod(at(0, -h * .24, .045), at(0, h * .20, .045), h * .032, br, 8)
    for s in (-1, 1):
        rod(at(0, h * .16, .045), at(s * h * .22, h * .22, .042), h * .014, br, 6)
    lathe(at(0, h * .25, .045), [(0, -.02), (h * .035, -.01), (h * .035, .012), (0, .025)], br, 10)


# -------------------------------------------------------------------- 11 ---
def stodola11():
    """Mała stodoła (11): bele słomy, narzędzia i drabina. Wrota od wschodu. Hak do bel tkwi w środkowej beli, rysuje go gra."""
    x0, x1, y0, y1, h = -3.3, 3.3, -2.5, 2.5, 2.7
    wall_, dk, bm = planks((0.120, 0.052, 0.036), .20, "z"), timber((0.080, 0.050, 0.030), "z"), timber((0.095, 0.058, 0.034), "y")
    s = Shell(x0, x1, y0, y1, h, wall_, planks((0.092, 0.064, 0.041), .25, "x", .95), None, None)
    top = 4.3
    for a in (-1, 1):  # dach
        e, k = a * (y1 + .35), h - .22
        mesh([(x0 - .3, e, k), (x1 + .3, e, k), (x1 + .3, 0, top), (x0 - .3, 0, top), (x0 - .3, e, k + .2), (x1 + .3, e, k + .2), (x1 + .3, 0, top + .2), (x0 - .3, 0, top + .2)], kit.BOX_F, planks((0.070, 0.046, 0.029), .22, "x"), "dach")
    for f in (s.W, s.E):
        f.box(y0 - .3, y1 + .3, -.25, 0, h, top + .1, wall_)
    for x in (-3.0, -1.0, 1.0, 3.0):
        beam((x, y0, h - .10), (x, y1, h - .10), .16, bm); beam((x, 0, h - .1), (x, 0, top - .1), .11, dk)
        for a in (-1, 1):
            beam((x, a * (y1 - .02), h - .12), (x, 0, top - .10), .13, bm)
            f = s.N if a > 0 else s.S
            f.box(x - .08, x + .08, 0, .11, 0, h, dk)
    for f in (s.N, s.S):
        f.box(x0, x1, 0, .07, 1.05, 1.17, timber((0.080, 0.050, 0.030), "x"))
    s.W.box(y0, y1, 0, .07, 1.05, 1.17, timber((0.080, 0.050, 0.030), "y"))
    # wrota od środka
    pale = timber((0.150, 0.110, 0.070), "z")
    s.E.box(-1.25, 1.25, 0, .06, 0, 2.35, planks((0.125, 0.056, 0.038), .20, "z")); s.E.box(-1.42, 1.42, 0, .14, 2.35, 2.50, bm)
    for a, b in ((-1.42, -1.25), (1.25, 1.42), (-.06, .06)):
        s.E.box(a, b, 0, .12, 0, 2.4, pale if a == -.06 else dk)
    for a in (-1, 1):
        for z in (.25, 1.15, 2.08):
            s.E.box(a * .08, a * 1.23, .06, .10, z, z + .12, timber((0.150, 0.110, 0.070), "y"))
        s.E.beam(a * .12, .36, a * 1.18, 1.16, .11, pale, .09); s.E.beam(a * 1.18, 1.26, a * .12, 2.09, .11, pale, .09)
    s.E.beam(-.36, .92, .36, .95, .06, IRON(), .15)
    # ściana z bel pod zachodnią ścianą: niższa z przodu, żeby było gdzie wbić hak
    rr = random.Random(3)
    for row, z, x, ys in ((0, .0, -2.92, (-1.75, -.72, .31, 1.34)), (1, .40, -2.90, (-1.45, -.42, .61)), (2, .80, -2.95, (-1.75, -.80)), (3, 1.20, -2.92, (-1.35,)), (4, .0, -2.28, (-.95, .10, 1.15)), (5, .40, -2.30, (-.40, .62))):
        for i, y in enumerate(ys):
            bale(x, y, z, 90 + rr.uniform(-4, 4), row * 7 + i, 1.0, .62 if row < 4 else .56, .40)
    block(x0, -2.30, -1.98, 1.90)
    hay_heap(-2.55, 2.15, 0, .65, .40, 4); hay_heap(-1.75, -2.05, 0, .60, .28, 9); hay_heap(-2.75, -2.15, .1, .5, .8, 12)
    def hook():  # hak wbity w belę z przodu, znika, gdy Marek go zabierze
        # bokiem do kamery, więc widać cały łuk: kolec siedzi w sianie, a trzonek z uchwytem sterczy nad belą
        turn = math.atan2(.88, .47)
        kit.hook_iron(None, .44, M=Matrix.Translation((-2.42, -.12, 1.02)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Rotation(math.radians(-7), 4, "Y") @ Matrix.Scale(.44, 4), st=metal((0.42, 0.41, 0.39), .75, .30))
    tagged(0, hook, whole=True)
    # drabina oparta o bele
    for a in (-.20, .20):
        beam((-1.25, 1.55 + a, 0), (-2.55, 1.55 + a, 2.45), .050, timber(OAK, "z"), .070)
    for i in range(8):
        t = (i + .8) / 9
        rod((-1.25 - 1.30 * t, 1.36, 2.45 * t), (-1.25 - 1.30 * t, 1.74, 2.45 * t), .018, timber(OAK, "y"), 8)
    block(-2.0, 1.28, -1.12, 1.82)
    # narzędzia na północnej ścianie, a pod nimi ława z latarnią i półka, na której leży bandaż
    ir, hf = metal((0.14, 0.14, 0.15), .62, .40), timber((0.20, 0.135, 0.080), "z")
    s.N.box(-.55, 2.25, .0, .035, 1.55, 1.68, timber((0.105, 0.066, 0.038), "x"))
    for u, L in ((-.30, 1.35), (.12, 1.30), (.52, 1.42)):  # widły, grabie, łopata
        for q in (-.05, .05):
            rod(s.N.p(u + q, .02, 1.64), s.N.p(u + q, .10, 1.66), .007, ir, 6)
        rod(s.N.p(u, .075, 1.72), s.N.p(u, .075, 1.72 - L), .016, hf, 8)
    for k in (-.09, -.03, .03, .09):
        rod(s.N.p(-.30 + k, .075, 1.72), s.N.p(-.30 + k, .085, 2.08), .007, ir, 6)
    s.N.box(-.40, -.20, .06, .09, 1.70, 1.735, ir); s.N.box(-.08, .32, .05, .10, 1.72, 1.77, timber(OAK, "x"))
    for k in range(7):
        rod(s.N.p(-.06 + k * .06, .09, 1.74), s.N.p(-.06 + k * .06, .19, 1.75), .006, ir, 6)
    s.N.box(.42, .62, .055, .085, 1.72, 2.02, ir)
    for u, r in ((1.05, .16), (1.45, .11)):  # obręcze i podkowa
        ring = [s.N.p(u + r * math.cos(a), .06, 1.42 + r * math.sin(a)) for a in (2 * math.pi * k / 18 for k in range(18))]
        sweep(ring, .012, .03, ir, s.N.p(0, 1, 0) and (0, 1, 0), closed=True)
    sweep([s.N.p(1.90 + .07 * math.cos(a), .06, 1.44 + .09 * math.sin(a)) for a in (math.pi * (-.25 + 1.5 * k / 12) + math.pi * .0 for k in range(13))], .022, .012, ir, (0, 1, 0))

    def bench():
        w, d, z = 1.75, .55, .80
        t, l = planks((0.165, 0.112, 0.066), .21, "x"), timber((0.105, 0.066, 0.038), "z")
        bx(-w / 2, -d, z - .06, w / 2, 0, z, t); bx(-w / 2 + .05, -d + .06, .20, w / 2 - .05, -.03, .23, t)
        for a in (-1, 1):
            for b in (-d + .07, -.07):
                beam((a * (w / 2 - .08), b, 0), (a * (w / 2 - .08), b, z - .06), .08, l)
        oil_lamp(.62, -.22, z, 26, .95)
        tin(-.66, -.14, z, .05, .11, (0.16, 0.10, 0.05)); tin(-.52, -.12, z, .04, .08, (0.10, 0.12, 0.11)); jar(.22, -.13, z, .05, .14, flat((0.20, 0.13, 0.04), .6))
        kit.sack(-.45, -.28, .23, 15, .7); kit.crate(.40, -.28, .23, .34, 6)
        box((-.18, -.26, z), (.30, .22, .13), flat((0.26, 0.245, 0.20), .7, .3, .5), 8); box((-.18, -.26, z + .13), (.31, .23, .03), flat((0.24, 0.225, 0.185), .7, .3, .5), 8)
        for a, b in ((.10, .03), (.03, .10)):  # blaszana apteczka z krzyżem
            box((-.18, -.26, z + .160), (a, b, .002), flat((0.30, 0.03, 0.02), .7), 8)
    placed(1.35, y1, 0, bench); block(.42, y1 - .62, 2.28, y1)
    # południowa ściana: koło od wozu, beczka, chomąto
    c = Vector((.35, y0 + .16, .62))
    sweep([tuple(c + Vector((.58 * math.cos(a), .05 * math.sin(a), .58 * math.sin(a)))) for a in (2 * math.pi * k / 26 for k in range(26))], .055, .07, timber((0.12, 0.080, 0.050), "x"), (0, 1, 0), closed=True)
    lathe(tuple(c + Vector((0, .10, 0))), [(.09, 0), (.10, .05), (.09, .18), (.05, .19)], timber((0.10, 0.065, 0.04), "y"), 14, (0, -1, 0))
    for k in range(10):
        a = 2 * math.pi * k / 10
        beam(tuple(c), tuple(c + Vector((.57 * math.cos(a), 0, .57 * math.sin(a)))), .035, timber((0.12, 0.080, 0.050), "z"))
    block(-.30, y0, 1.0, y0 + .30)
    kit.barrel(1.75, y0 + .42, 0, .31, .92); block(1.40, y0, 2.10, y0 + .76)
    kit.crate(2.70, y0 + .42, 0, .58, -9, (0.15, 0.10, 0.06)); kit.sack(2.72, y0 + .42, .58, 30, .8); block(2.32, y0, x1, y0 + .80)
    col = flat((0.045, 0.026, 0.016), .6)
    sweep([s.S.p(-1.35 + .19 * math.cos(a), .10, 1.42 + .30 * math.sin(a)) for a in (2 * math.pi * k / 20 for k in range(20))], .07, .09, col, (0, 1, 0), closed=True)
    # z belki zwisa ucięta lina: tu ktoś już próbował
    hemp = flat((0.22, 0.165, 0.095), .95, .8, .5)
    kit.rope((-.15, -.35, h - .18), (-.15, -.35, 1.72), .016, hemp, 0.0, 6)
    for k in range(5):
        rod((-.15, -.35, 1.74), (-.15 + .03 * math.cos(k * 1.26), -.35 + .03 * math.sin(k * 1.26), 1.66), .004, hemp, 4)
    for i in range(3):
        lathe((-.15, -.35, h - .20 + .045 * i), [(.030, 0), (.034, .02), (.030, .04)], hemp, 10)
    web((x0, y1, 2.55), (x0 + 1.5, y1 - .05, 2.6), (x0 + .03, y1 - .1, 1.6), 7, 6, 5); web((x1, y0, 2.6), (x1 - 1.3, y0 + .04, 2.6), (x1 - .04, y0 + 1.1, 2.5), 7, 6, 8)
    scatter(lambda r_: ((r_.uniform(x0, x1), r_.uniform(y0, y1), .002), (0, 0, 1)), 1500, 40, .20, .008)
    scatter(lambda r_: ((r_.gauss(-1.5, .5), r_.gauss(-.1, 1.1), .002), (0, 0, 1)), 1100, 41, .20, .008)
    moon_window(s.S, -1.85, 1.45, .7, .8, 14); moon_window(s.W, 1.75, 1.30, .7, .8, 10); moon_window(s.N, -1.65, 1.55, .7, .8, 20)
    hanging_lamp(.75, .15, 2.0, h, 26)
    return dict(offset=(360, -150, 0), map=(490, 354), ambient=(0.020, 0.020, 0.020), fire=False, solid=list(houses.SOLID), start=(2.55, 0), cameras={
        "mala_wrota": cam((-1.05, 1.95, 2.42), (2.55, -.75, .55), 62, (-.35, y0, x1, y1)),
        "mala_siano": dict(cam((2.05, -1.75, 2.30), (-2.05, .45, .62), 54, (x0, y0, -.35, y1)), fill=[((.2, -.6, 2.3), (.9, .8, .66), 9)]),
        "mala_siano_po": dict(cam((2.05, -1.75, 2.30), (-2.05, .45, .62), 54), fill=[((.2, -.6, 2.3), (.9, .8, .66), 9)], stan=1)})


# -------------------------------------------------------------------- 15 ---
def bolt(f, u, inside=False):
    """Drzwi na schody w domu księdza. Rygiel jest po drugiej stronie, stąd widać tylko gołe deski i zadrapania."""
    rooms.door(f, u, 1.0, 2.08)
    scratch = flat((0.24, 0.165, 0.095), .9)
    rr = random.Random(9)
    for k in range(4):
        a, z = u - .10 + .055 * k, 1.28 + rr.uniform(-.05, .05)
        f.beam(a, z, a + rr.uniform(-.03, .05), z - rr.uniform(.30, .55), .010, scratch, .034)


def grave_boards(f, u):
    """Kąt, w którym ksiądz robił znaki na groby: puszka czarnej farby, pędzel i deski po próbach."""
    ink, wood = flat((0.012, 0.010, 0.009), .5), planks((0.22, 0.155, 0.090), .34, "z", .6)
    for k, (d, kind, tilt) in enumerate(((-.30, "gwiazda", 6), (.12, "ryba", -5))):
        M = Matrix.Translation(f.p(u + d, .09 + .10 * k, 0)) @ Matrix.Rotation(math.radians(8), 4, "X") @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        def one(kind=kind):
            box((0, 0, 0), (.36, .03, .62), wood)
            signs.emblem(Face("S", -.015), 0, .36, .26, kind, ink, wood)
        shifted(M, one)


def ksiadz():
    """Dom księdza (15), parter: kuchnia z wejściem od południa i kancelaria. Drzwi na schody w kancelarii są zaryglowane od środka."""
    x0, x1, y0, y1, h, xi = -4.8, 4.8, -3.3, 3.3, 2.65, .95
    lime = kit.plaster((0.225, 0.215, 0.180), (0.115, 0.085, 0.060), .70)
    s = Shell(x0, x1, y0, y1, h, lime, old_floor((0.110, 0.074, 0.045), .20), planks((0.082, 0.050, 0.030), .15, "z", .55), beams=(-3.2, -1.3, 2.9), top=.95)
    wall(xi, y0, xi + .12, y1, h, lime, [(-.55, .60, 2.08)]); doorway(-.55, .60, xi + .06, .10, 2.08, "y")
    for f in (Face("W", xi), Face("E", xi + .12)):
        for a, b in ((y0, -.62), (.67, y1)):
            f.box(a, b, 0, .02, 0, .95, planks((0.082, 0.050, 0.030), .15, "z", .55)); f.box(a, b, 0, .045, .93, .99, timber(DARK, "y"))
    # --- kuchnia
    rooms.door(s.S, -1.15); crucifix(s.S, -1.15, 2.42, .30)
    shifted(Matrix.Translation((-4.0, 2.55, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), rooms.stove, 0, 0); block(-4.62, 1.95, -3.40, y1)
    placed(-2.35, y1, 0, cabinet, 1.35, .90, .48, None, 3); block(-3.06, y1 - .54, -1.62, y1)
    placed(-2.35, y1, 0, lambda: shelf(1.35, 1.50, .24, timber(OAK, "x")))
    for i in range(5):
        (tin if i % 2 else jar)(-2.90 + i * .27, y1 - .12, 1.53, .050, .11 + .03 * (i % 2), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3] if i % 2 else (kit.salt() if i == 2 else flat((0.18, 0.09, 0.03), .6)))
    lathe((-2.05, y1 - .26, .90), [(.10, 0), (.15, .05), (.17, .10), (.165, .10), (.09, .01)], flat((0.36, 0.34, 0.29), .35, .1, .3), 18)  # misa
    box((-2.72, y1 - .26, .90), (.34, .20, .11), flat((0.28, 0.185, 0.085), .9, .8, .5), 6)  # zeschnięty chleb
    # stół nakryty dla jednej osoby, nietknięty: talerz, sztućce, kubek, świeca i mszalik zamiast towarzystwa
    placed(-2.45, -.15, 0, table_set, 1.45, .92, .76); block(-3.24, -.68, -1.66, .38)
    bx(-3.05, -.58, .760, -1.85, .28, .766, cloth((0.34, 0.325, 0.285))); mesh([(-3.05, -.585, .765), (-1.85, -.585, .765), (-1.85, -.592, .60), (-3.05, -.592, .585)], [(0, 1, 2, 3)], cloth((0.32, 0.305, 0.265)), "obrus")
    plate(-2.45, -.34, .767, .14); heap((-2.45, -.34, .785), .075, .035, flat((0.13, 0.085, 0.045), .8, 1.0), 3)
    for d, L in ((-.21, .17), (.20, .19), (.235, .16)):
        box((-2.45 + d, -.34, .767), (.014, L, .005), metal((0.34, 0.33, 0.31), .4, .3))
    lathe((-2.12, -.12, .767), [(.035, 0), (.042, .09), (.037, .09), (.03, .01)], flat((0.10, 0.13, 0.15), .35), 14); rooms.candle(-2.72, .02, .767, .12, 13)
    box((-2.45, .10, .767), (.15, .21, .035), flat((0.030, 0.014, 0.012), .55), 24)
    rooms.chair(-2.45, -.98, 180); block(-2.70, -1.23, -2.20, -.75)
    placed(-3.85, -.10, 78, chair_down); block(-4.10, -.35, -3.60, .15)
    # pod zachodnim oknem zlew, wiadro i drewno
    placed(x0, -1.95, 90, cabinet, 1.25, .82, .52, None, 2); block(x0, -2.62, x0 + .58, -1.28)
    lathe((x0 + .27, -1.95, .82), [(.18, 0), (.21, .10), (.22, .10), (.19, .01)], metal((0.24, 0.235, 0.22), .55, .4), 18); rod((x0 + .02, -1.95, 1.20), (x0 + .24, -1.95, 1.20), .014, IRON()); rod((x0 + .24, -1.95, 1.21), (x0 + .24, -1.95, 1.12), .012, IRON())
    rooms.window(s.W, -.35, 1.05, .85, 1.05, (0.055, 0.060, 0.075)); lamp((x0 + .45, -.35, 1.6), COLD, 10, .3)
    lathe((-3.75, -2.92, 0), [(.12, 0), (.15, .26), (.14, .26), (.11, .02)], metal((0.16, 0.16, 0.165), .7, .45), 16); block(-3.92, y0, -3.56, -2.74)
    shifted(Matrix.Translation((-.25, y0 + .30, 0)), lambda: soft((0, 0, 0), (.12, .30, .10), flat((0.022, 0.018, 0.016), .55), 10, .04)); soft((-.06, y0 + .32, 0), (.12, .30, .10), flat((0.022, 0.018, 0.016), .55), -8, .04)
    s.S.box(-.15, .75, 0, .04, 1.62, 1.72, timber(OAK, "x")); curtain(s.S, .05, .60, .32, 1.66, cloth((0.018, 0.017, 0.019)), 4, .13)  # sutanna na wieszaku
    placed(.45, 2.35, -90, lambda: rooms.bookcase(-.55, .55, 0, 1.75, .30, 12, .5)); block(.55, 1.72, xi, 2.96)
    rug(-1.05, -1.75, 1.1, 1.5, (0.060, 0.048, 0.034)); hanging_lamp(-1.05, .55, 2.05, h, 52)
    blood(-.55, 1.25, .30, 5); smear((-.55, 1.25), (.55, .15), .24, 3); warped(((-3.6, 1.0, .9, 8, 1.2), (.2, -1.6, 1.0, 86, 1.2)))
    # --- kancelaria
    I = Face("E", xi + .12)
    dx, dy = 3.05, -1.75
    placed(dx, dy, 0, table_set, 1.65, .78, .77); block(dx - .90, dy - .46, dx + .90, dy + .46)
    bx(dx - .72, dy - .26, .772, dx + .72, dy + .28, .778, flat((0.022, 0.050, 0.030), .8, .2, .3))  # zielone sukno
    oil_lamp(dx + .60, dy + .16, .77, 30)
    shifted(Matrix.Translation((dx - .08, dy - .02, .779)) @ Matrix.Rotation(math.radians(4), 4, "Z"), lambda: (box((0, 0, 0), (.42, .29, .014), flat((0.018, 0.014, 0.014), .55)), box((-.10, 0, .014), (.19, .26, .012), flat((0.50, 0.46, 0.35), .9, .1, .25)), box((.10, 0, .014), (.19, .26, .012), flat((0.50, 0.46, 0.35), .9, .1, .25))))
    lathe((dx + .30, dy + .20, .779), [(.030, 0), (.032, .035), (.016, .045), (.018, .055)], kit.glass(), 12)  # kałamarz, pióro rysuje gra
    for i, (a, b, q) in enumerate(((-.62, .10, 14), (-.55, -.12, -20), (.42, -.18, 35))):
        paper(dx + a, dy + b, .780 + .001 * i, q)
    rooms.chair(dx + .02, dy - .82, 178); block(dx - .24, dy - 1.08, dx + .26, dy - .58)
    rooms.window(s.S, 3.05, 1.05, .95, 1.10, (0.085, 0.030, 0.026)); lamp((3.05, y0 + .42, 1.65), COLD, 11, .3)
    crucifix(s.E, -1.75, 1.95, .75, 180)  # odwrócony, nie sam
    s.E.box(-1.98, -1.52, 0, .003, 1.55, 2.34, flat((0.30, 0.285, 0.235), .9, .1, .2))
    placed(x1, .35, -90, lambda: rooms.bookcase(-1.0, 1.0, 0, 2.1, .36, 21, .82)); block(x1 - .44, -.72, x1, 1.42)
    bolt(s.N, 3.55); lamp((3.55, y1 - .9, 2.2), LAMP, 5, .2)
    placed(1.95, y1, 0, cabinet, 1.15, 1.25, .46, None, 4); block(1.32, y1 - .52, 2.58, y1)  # szafka z aktami parafii
    for i in range(4):
        box((1.55 + .26 * i, y1 - .24, 1.25), (.20, .30, .09 + .03 * (i % 2)), flat(((0.11, 0.055, 0.035), (0.05, 0.055, 0.05), (0.14, 0.10, 0.055), (0.07, 0.03, 0.028))[i], .7), 4 * i)
    grave_boards(I, 2.10); block(xi, 1.55, xi + .42, 2.62)
    lathe((1.42, 1.32, 0), [(.075, 0), (.078, .13), (.070, .13), (.066, .10), (0, .10)], metal((0.10, 0.10, 0.10), .6, .4), 14); lathe((1.42, 1.32, .095), [(.066, 0), (0, .002)], flat((0.010, 0.009, 0.008), .15), 14); rod((1.36, 1.30, .16), (1.56, 1.36, .15), .009, timber(PINE, "x"), 6)
    frame(I, -1.30, 1.40, .46, .62, flat((0.13, 0.12, 0.10), .6, .3, .8)); frame(I, -2.15, 1.50, .30, .40, flat((0.20, 0.17, 0.12), .6, .3, .8))
    def kneeler():  # klęcznik
        wd = timber((0.075, 0.042, 0.022), "x")
        bx(-.30, -.52, 0, .30, -.02, .16, wd); soft((0, -.30, .16), (.52, .32, .07), cloth((0.12, 0.028, 0.024)), 0, .03); bx(-.30, -.10, .16, .30, -.02, .86, wd); mesh([(-.32, -.24, .84), (.32, -.24, .84), (.32, .02, .94), (-.32, .02, .94), (-.32, -.24, .87), (.32, -.24, .87), (.32, .02, .97), (-.32, .02, .97)], kit.BOX_F, wd, "pulpit")
    placed(xi + .14, -2.60, 90, kneeler); block(xi, -2.95, xi + .70, -2.25)
    rug(2.95, .35, 2.2, 1.5, (0.085, 0.030, 0.026)); hanging_lamp(2.75, .75, 2.05, h, 24)
    for i, (x, y) in enumerate(((2.0, -.6), (3.6, .9), (2.7, 1.9), (1.6, .2))):
        paper(x, y, .016 + .001 * i, 67 * i)
    return dict(offset=(360, -220, 0), map=(746, 340), ambient=(0.024, 0.021, 0.018), fire=True, solid=list(houses.SOLID), start=(-1.15, -2.45), occluders=[(xi, y0, xi + .12, -.55), (xi, .60, xi + .12, y1)], cameras={
        "ksp_drzwi": cam((-4.45, 1.50, 2.42), (.15, -1.75, .55), 60, (-3.35, y0, xi + .06, -.72), (-1.62, -.72, xi + .06, .95)),
        "ksp_kuchnia": cam((.60, -2.95, 2.42), (-3.25, 1.15, .60), 62, (x0, -.72, -1.62, y1), (x0, y0, -3.35, -.72), (-1.62, .95, xi + .06, y1)),
        "ksp_kancelaria": cam((1.35, 2.85, 2.42), (3.55, -1.85, .60), 60, (xi + .06, y0, x1, .10)),
        "ksp_schody": cam((1.35, -2.75, 2.42), (3.75, 2.15, .75), 58, (xi + .06, .10, x1, y1))})


def casket(kinds=("ryba", "ryba", "ryba"), opened=False, big=False):
    """Kasetka na klucz do kościoła: ciemny dąb, mosiężne okucia i trzy okienka, a w każdym bęben ze znakiem. Przodem na południe, spodem na (0, 0, 0), szerokość 0.42."""
    wd, br, ir = timber((0.070, 0.036, 0.018), "x"), metal((0.34, 0.225, 0.070), .62, .38), metal((0.050, 0.048, 0.046), .8, .5)
    w, d, h = .42, .24, .20
    if opened:
        lining = cloth((0.10, 0.018, 0.022))
        bx(-w / 2, -d / 2, 0, w / 2, d / 2, .02, wd); bx(-w / 2, d / 2 - .02, 0, w / 2, d / 2, h, wd); bx(-w / 2, -d / 2, 0, -w / 2 + .02, d / 2, h, wd); bx(w / 2 - .02, -d / 2, 0, w / 2, d / 2, h, wd); bx(-w / 2, -d / 2, 0, w / 2, -d / 2 + .02, h, wd)
        bx(-w / 2 + .02, -d / 2 + .02, .10, w / 2 - .02, d / 2 - .02, .12, lining)
    else:
        bx(-w / 2, -d / 2, 0, w / 2, d / 2, h, wd)
    lid = lambda: (bx(-w / 2 - .008, -d - .008, 0, w / 2 + .008, .0, .035, wd), [bx(a - .012, -d - .012, -.003, a + .012, .004, .039, ir) for a in (-.165, .165)])
    shifted(Matrix.Translation((0, d / 2, h)) @ Matrix.Rotation(math.radians(-104 if opened else 0), 4, "X"), lid)
    for a in (-w / 2, w / 2):
        for b in (-d / 2, d / 2):
            bx(a - .008, b - .008, 0, a + .008, b + .008, h, ir)
    F = Face("S", -d / 2)
    F.box(-w / 2, w / 2, 0, .004, 0, .022, ir); F.box(-w / 2, w / 2, 0, .004, h - .020, h, ir)
    drum, ink = flat((0.44, 0.395, 0.290), .55, .15, .35), flat((0.020, 0.014, 0.010), .7)
    for i, kind in enumerate(kinds):
        u, z = (i - 1) * .125, .104
        F.box(u - .049, u + .049, 0, .008, z - .056, z + .056, br); F.box(u - .038, u + .038, .008, .0095, z - .043, z + .043, drum)
        for a, b, c, e in ((u - .042, u - .038, z - .046, z + .046), (u + .038, u + .042, z - .046, z + .046), (u - .042, u + .042, z - .046, z - .042), (u - .042, u + .042, z + .042, z + .046)):
            F.box(a, b, .008, .013, c, e, br)
        for a in (-.043, .043):
            for b in (-.050, .050):
                lathe(F.p(u + a, .008, z + b), [(.004, 0), (.003, .003), (0, .004)], ir, 8, (0, -1, 0))
        signs.emblem(F, u, z, .066, kind, ink, drum, .0105)


def fallen_priest(x, y, z):
    """Ksiądz: kokon pod sufitem, głową w dół. Spod nici wystaje koloratka i rękaw sutanny."""
    L = 1.62
    cocoon(x, y, z, L, 5)
    neck = z - .45 - L * .845
    black, white = cloth((0.012, 0.011, 0.013)), flat((0.70, 0.68, 0.60), .6, .2, .2)
    lathe((x, y, neck - .030), [(.104, 0), (.112, .010), (.112, .085), (.104, .095)], black, 22)
    lathe((x, y, neck - .014), [(.1135, 0), (.1150, .004), (.1150, .056), (.1135, .060)], white, 22)
    for a in (-.05, .05):  # nici na koloratce
        rod((x - .10, y - .06 + a, neck + .05), (x + .10, y - .08 - a, neck - .03), .004, silk(), 4)
    sweep([(x - .20, y - .05, z - .45 - L * .60), (x - .30, y - .10, z - .45 - L * .72), (x - .33, y - .12, z - .45 - L * .90), (x - .31, y - .13, z - .45 - L * 1.04)], .10, .08, black, (0, 1, 0))
    skin = flat((0.30, 0.255, 0.215), .7, .3, .5)
    hand = z - .45 - L * 1.04
    lathe((x - .31, y - .13, hand - .10), [(.012, 0), (.034, .03), (.036, .07), (.024, .11)], skin, 10)
    for k in range(4):
        rod((x - .335 + .018 * k, y - .13, hand - .08), (x - .345 + .024 * k, y - .145, hand - .175), .0075, skin, 6)


HOLE = (.32, -2.62, 1.72, -1.12)  # dziura w suficie sypialni, którą schodzi pająk (Parish.BEHIND w grze)


def ceiling_hole(x0, x1, y0, y1, h, beams, hole):
    """Sufit z wyłamaną dziurą: poszarpane deski, ciemny strych nad nimi, pajęczyna na brzegach i gruz na podłodze."""
    a, b, c, d = hole
    t, rr = .25, random.Random(17)
    wood, bm = planks((0.10, 0.063, 0.036), .2, "x"), timber((0.095, 0.056, 0.031), "y")
    for q in ((x0 - t, y0 - t, x1 + t, b), (x0 - t, d, x1 + t, y1 + t), (x0 - t, b, a, d), (c, b, x1 + t, d)):
        bx(q[0], q[1], h, q[2], q[3], h + .1, wood)
    for x in beams:
        bx(x - .08, y0, h - .17, x + .08, y1, h, bm)
    raw, old = timber((0.27, 0.185, 0.105), "x"), timber((0.085, 0.055, 0.033), "x")
    n = 8
    for i in range(n):  # każda deska urywa się gdzie indziej, a jej koniec wisi
        y, w = b + (i + .5) * (d - b) / n, (d - b) / n * .47
        for side in (-1, 1):
            edge, L = (a if side < 0 else c), rr.uniform(.04, .15 if 1 < i < n - 2 else .42)
            drop = rr.uniform(.0, .10)
            tip = edge - side * L
            v = [(edge + side * .06, y - w, h + .005), (edge + side * .06, y + w, h + .005), (tip, y + w * .7, h - drop), (tip - side * rr.uniform(.02, .10), y + rr.uniform(-.4, .4) * w, h - drop - .01), (tip, y - w * .7, h - drop + .01)]
            m = len(v)
            up = [(p[0], p[1], p[2] + .026) for p in v]
            f = [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)]
            mesh(v + up, f, raw if rr.random() < .55 else old, "drzazga")
    # strych: krokwie i deski dachu, na które pada odrobina zimnego światła
    dk = planks((0.050, 0.034, 0.022), .2, "x")
    top = h + 1.55
    mesh([(a - 1.2, y0 - .3, h + .25), (c + 1.2, y0 - .3, h + .25), (c + 1.2, d + 1.0, top), (a - 1.2, d + 1.0, top)], [(0, 1, 2, 3)], dk, "dach")
    bx(a - 1.2, d + .9, h + .1, c + 1.2, d + 1.0, top, dk); bx(a - 1.3, y0 - .3, h + .1, a - 1.2, d + 1.0, top, dk); bx(c + 1.2, y0 - .3, h + .1, c + 1.3, d + 1.0, top, dk)
    for x in (a - .15, (a + c) / 2 + .1, c + .3):
        beam((x, y0 - .2, h + .22), (x, d + .95, top - .08), .12, timber((0.075, 0.048, 0.028), "y"))
    lamp((a + .3, d + .3, h + .75), COLD, 5, .2)
    # nici na brzegach i kłaki zwisające z dziury
    for k in range(4):
        x, y = rr.uniform(a + .1, c - .1), rr.choice((b + .08, d - .08))
        rod((x, y, h - .01), (x + rr.uniform(-.05, .05), y, h - rr.uniform(.18, .45)), .0035, silk(), 4)
    web((a, d, h - .01), (a + .62, d, h - .01), (a, d - .55, h - .01), 6, 6, 21); web((c, b, h - .01), (c - .60, b, h - .01), (c, b + .50, h - .01), 6, 6, 22)
    # gruz pod dziurą
    cx, cy = (a + c) / 2, (b + d) / 2
    for k in range(9):
        L = rr.uniform(.16, .50)
        box((cx + rr.uniform(-.75, .75), cy + rr.uniform(-.45, .70), .012 + .012 * (k % 3)), (L, rr.uniform(.05, .13), .022), raw if k % 2 else old, rr.uniform(0, 180), rr.uniform(-4, 4))
    for k in range(26):
        r = rr.uniform(.012, .045)
        heap((cx + rr.gauss(0, .38), cy + rr.gauss(0, .34), .002), r, r * .7, flat((0.21, 0.195, 0.165), .95, .8, .5), k)


def balcony(u, y0):
    """To, co widać przez otwarte drzwi: deski balkonu, poręcz z sutanną, a za nią nocne miasteczko z wieżą kościoła."""
    wd, dk = planks((0.12, 0.08, 0.05), .2, "z"), planks((0.17, 0.12, 0.075), .2, "x")
    far = y0 - 1.75
    bx(u - 3.2, far, -.14, u + 3.2, y0 - .25, -.02, dk); bx(u - .55, y0 - .27, -.02, u + .55, y0, .004, timber(OAK, "x"))
    beam((u - 3.2, far + .05, .93), (u + 3.2, far + .05, .93), .08, wd)
    beam((u - 3.2, far + .05, .12), (u + 3.2, far + .05, .12), .06, wd)
    for i in range(16):
        beam((u - 3.15 + i * .42, far + .05, -.02), (u - 3.15 + i * .42, far + .05, .93), .045, wd)
    curtain(Face("N", far + .08), u - .62, u + .02, .10, 1.00, cloth((0.018, 0.017, 0.019)), 4, .10)
    lamp((u + .9, far + .7, 2.3), COLD, 9, .3)
    bx(u - 9, far - .62, -4, u + 9, far - .60, 6, rooms.pane(Face("N", far - .6)))


def ksiadz_gora():
    """Dom księdza (15), piętro: sień ze schodami i sypialnia z balkonem od południa, cała w pajęczynach."""
    x0, x1, y0, y1, h, xi = -4.6, 3.8, -3.0, 2.6, 2.55, -1.75
    pap = wallpaper((0.095, 0.105, 0.085), (0.120, 0.128, 0.100))
    wd = old_floor((0.105, 0.070, 0.042), .20)
    s = Shell(x0, x1, y0, y1, h, pap, None, planks((0.078, 0.046, 0.027), .15, "z", .5), None, (), .90, (.40, 1.50, 2.12))
    ceiling_hole(x0, x1, y0, y1, h, (-2.9, -.12, 2.3), HOLE)
    # schody w dół pod zachodnią ścianą, schodzi się na północ
    ox, oy0, n, run, up = -3.55, -1.35, 11, .265, .255
    oy1 = min(y1, oy0 + n * run + .10)
    bx(ox, y0 - .25, -.1, x1 + .25, y1 + .25, 0, wd); bx(x0 - .25, y0 - .25, -.1, ox, oy0, 0, wd); bx(x0 - .25, oy1, -.1, ox, y1 + .25, 0, wd)
    low = planks((0.100, 0.066, 0.040), .22, "y", .7)
    bx(x0 - .2, oy0 - .2, -3, x0, oy1 + .2, .01, low); bx(ox, oy0, -3, ox + .1, oy1, -.1, low); bx(x0, oy1, -3, ox, oy1 + .1, .0, low); bx(x0, oy0, -3, ox, oy1, -2.9, wd)
    bx(ox - .02, oy0, -.24, ox + .05, oy1, .005, timber(DARK, "y")); bx(x0, oy0 - .10, -.045, ox, oy0 + .03, .006, timber(OAK, "x")); bx(x0, oy0 - .05, -.24, ox, oy0, -.045, timber(DARK, "x"))
    for i in range(n):
        y, z = oy0 + i * run, -(i + 1) * up
        bx(x0, y - .01, z - .045, ox - .02, y + run + .035, z, timber(tuple(v * 1.15 for v in OAK), "x")); bx(x0, y + run - .03, z - up, ox - .02, y + run, z - .045, timber(DARK, "x"))
    for y in (oy0, oy0 + 1.3, oy1 - .06):
        beam((ox + .02, y, 0), (ox + .02, y, 1.0), .085, timber(DARK, "z")); lathe((ox + .02, y, 1.0), [(.05, 0), (.065, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 14)
    beam((ox + .02, oy0, .92), (ox + .02, oy1, .92), .06, timber(DARK, "y"), .08)
    for i in range(22):
        beam((ox + .02, oy0 + .16 + i * .17, 0), (ox + .02, oy0 + .16 + i * .17, .90), .030, timber(OAK, "z"))
    beam((x0, oy1 - .03, .92), (ox, oy1 - .03, .92), .06, timber(DARK, "x"), .08)
    for i in range(6):
        beam((x0 + .10 + i * .165, oy1 - .03, 0), (x0 + .10 + i * .165, oy1 - .03, .90), .030, timber(OAK, "z"))
    block(x0, oy0 + .14, ox + .08, y1); lamp((x0 + .5, .6, .2), LAMP, 8, .15); oil_lamp(x0 + .10, 1.0, -1.30, 16); bx(x0, .90, -1.34, x0 + .22, 1.10, -1.30, timber(OAK, "y"))
    # ścianka z przejściem do sypialni
    wall(xi, y0, xi + .12, y1, h, pap, [(-2.15, -1.05, 2.05)]); doorway(-2.15, -1.05, xi + .06, .10, 2.05, "y")
    # sień: drzwi drugiej sypialni na końcu, stolik z figurką bez głowy
    rooms.door(s.N, -2.62, .92, 2.02)
    bx(-2.07, y1 - .20, 1.30, -1.81, y1, 1.34, timber(OAK, "x")); oil_lamp(-1.94, y1 - .10, 1.34, 18)  # żeby drzwi było widać od schodów
    rug(-2.65, -.2, .85, 3.0, (0.075, 0.030, 0.027)); hanging_lamp(-2.7, -.9, 2.0, h, 26)
    placed(-2.75, y0, 180, cabinet, .75, .82, .36, None, 1); block(-3.18, y0, -2.32, y0 + .42)
    lathe((-2.75, y0 + .18, .82), [(.075, 0), (.08, .02), (.05, .04), (.065, .12), (.055, .24), (.07, .30), (.03, .345), (.0, .34)], flat((0.40, 0.385, 0.34), .5, .2, .4), 14)
    boards(s.W, -2.2, 1.0, .8, 1.0, 6); lamp((x0 + .34, -2.2, 1.55), COLD, 6, .3)
    # --- sypialnia. Drzwi balkonowe od południa, uchylone, z wybitą szybą
    bu = .95
    fr = timber((0.13, 0.105, 0.080), "z")
    balcony(bu, y0)
    for a, b in ((-.62, -.50), (.50, .62)):
        s.S.box(bu + a, bu + b, 0, .08, 0, 2.22, fr)
    s.S.box(bu - .62, bu + .62, 0, .08, 2.10, 2.22, timber((0.13, 0.105, 0.080), "x")); s.S.box(bu - .5, bu + .5, 0, .10, 0, .05, timber(OAK, "x"))
    def leaf(w):
        for a, b, c, e in ((0, .07, 0, 2.02), (w - .07, w, 0, 2.02), (0, w, 0, .34), (0, w, 1.95, 2.02), (0, w, 1.12, 1.18)):
            bx(a, -.045, c, b, 0, e, fr)
        bx(w / 2 - .015, -.03, .34, w / 2 + .015, -.01, 1.95, fr); lathe((w - .035, -.045, 1.02), [(.012, 0), (.012, .035), (.028, .045), (.02, .065)], BRASS(), 10, (0, -1, 0))
    shifted(Matrix.Translation((bu - .49, y0 + .06, .05)) @ Matrix.Rotation(math.radians(70), 4, "Z"), leaf, .49); shifted(Matrix.Translation((bu + .49, y0 + .06, .05)) @ Matrix.Rotation(math.radians(116), 4, "Z"), leaf, .49)
    block(bu - .60, y0, bu - .44, y0 + .50); block(bu + .32, y0, bu + .60, y0 + .50)
    rod(s.S.p(bu - .95, .12, 2.32), s.S.p(bu + .95, .12, 2.32), .013, BRASS())
    curtain(s.S, bu - .92, bu - .60, .25, 2.31, cloth((0.30, 0.285, 0.245))); curtain(s.S, bu + .60, bu + .86, .25, 2.31, cloth((0.30, 0.285, 0.245)))
    lamp((bu, y0 + .55, 1.7), (0.42, 0.58, 1.0), 30, .35); lamp((bu - .1, y0 + .7, 2.3), LAMP, 5, .3)
    houses.shards(bu + .05, y0 + .75, .45, 22, kit.glass(), 4)
    # łóżko pod północną ścianą, stolik nocny z antidotum (rysuje je gra), komoda z kasetką pod wschodnią
    bed = -.45
    placed(bed, y1, 0, big_bed); block(bed - 1.0, y1 - 2.15, bed + 1.0, y1)
    placed(.88, y1, 0, cabinet, .48, .60, .40, None, 1); block(.60, y1 - .46, 1.16, y1); rooms.candle(1.02, y1 - .14, .60, .07, 0)
    placed(x1, -1.35, -90, cabinet, 1.35, .88, .50, None, 3); block(x1 - .56, -2.08, x1, -.62)
    for opened in (False, True):
        tagged(int(opened), lambda: shifted(Matrix.Translation((x1 - .27, -1.40, .88)) @ Matrix.Rotation(math.radians(-90), 4, "Z"), casket, ("ryba",) * 3, opened), whole=True)
    paper(x1 - .30, -1.02, .884, 96); oil_lamp(x1 - .20, -1.86, .88, 46)
    crucifix(s.E, -1.35, 1.75, .50, -14)
    placed(-1.61, .35, 90, wardrobe); block(-1.63, -.45, -.98, 1.15)
    placed(2.55, -2.45, 146, chair_down); block(2.30, -2.70, 2.80, -2.20)
    garment(.25, -.55, 60, (0.012, 0.011, 0.013), 4, 1.0)
    # ksiądz w rogu, a dookoła pajęczyna
    px, py = 2.75, 1.55
    fallen_priest(px, py, h - .02); block(px - .34, py - .30, px + .34, py + .30)
    web((x1, y1, 2.35), (px - 1.0, y1 - .02, 2.45), (x1 - .02, y1 - .1, .35), 9, 9, 1); web((x1, y1, 2.45), (x1 - .02, y1 - 2.4, 2.45), (x1 - .05, y1 - .1, .8), 9, 9, 2); web((px, py, 2.3), (x1 - .02, .35, 2.0), (1.55, y1 - .03, 2.2), 8, 7, 3); web((px, py, 1.1), (x1 - .02, .9, .4), (1.9, y1 - .03, .5), 8, 7, 7)
    web((-1.6, y1, 2.45), (.5, y1 - .03, 2.45), (-1.58, y1 - .06, 1.4), 7, 6, 4); web((x1, y0, 2.45), (2.2, y0 + .03, 2.45), (x1 - .03, y0 + 1.3, 2.4), 7, 6, 6); web((-1.6, y0, 2.4), (-.1, y0 + .03, 2.45), (-1.58, y0 + 1.0, 2.35), 7, 6, 9); web((1.7, y1 - .04, 2.45), (.2, .6, 2.44), (3.0, .2, 2.44), 9, 8, 11)
    heap((px, py, 0), .32, .05, silk(), 3); blood(px - .1, py - .12, .42, 9); smear((bed + 1.2, .1), (px - .2, py - .2), .30, 5)
    rr = random.Random(8)
    for i in range(12):
        paper(rr.uniform(-.8, 2.6), rr.uniform(-2.4, .4), .008 + .001 * i, rr.uniform(0, 180), .11, .16)
    frame(s.N, 1.55, 1.40, .42, .54, flat((0.16, 0.14, 0.11), .6, .3, .8))
    rug(.75, -1.35, 2.3, 1.5, (0.055, 0.040, 0.060))
    return dict(offset=(360, -290, 0), map=(746, 340), ambient=(0.021, 0.021, 0.023), fire=False, solid=list(houses.SOLID), start=(bu, y0 + .72), occluders=[(xi, y0, xi + .12, -2.15), (xi, -1.05, xi + .12, y1)], cameras={
        "ksg_sypialnia": dict(cam((-1.30, -2.65, 2.38), (2.05, .75, .75), 60, (.35, -2.0, x1, y1), (xi + .06, -.2, .35, y1)), fill=[((1.2, -.4, 2.3), (.80, .85, 1.0), 20)]),
        "ksg_sypialnia_po": dict(cam((-1.30, -2.65, 2.38), (2.05, .75, .75), 60), fill=[((1.2, -.4, 2.3), (.80, .85, 1.0), 20)], stan=1),
        "ksg_balkon": cam((3.35, .55, 2.35), (.15, -2.25, .65), 60, (xi + .06, y0, x1, -2.0), (xi + .06, -2.0, .35, -.2)),
        "ksg_sien": cam((-4.32, -2.76, 2.40), (-2.38, 1.0, .28), 64, (x0, y0, xi + .06, y1)),
        "ksg_cialo": dict(pos=(1.70, .10, 1.30), at=(2.72, 1.60, 1.02), fov=46, zone=[], hold=[], fill=[((1.7, .1, 1.7), (.86, .88, 1.0), 62), ((2.1, .5, .6), LAMP, 26)]),
        "ksg_za_plecami": dict(pos=(2.75, .75, 1.08), at=(.70, -2.10, 1.78), fov=60, zone=[], hold=[], fill=[((2.2, .2, 1.9), LAMP, 10)]),
        "ksg_kasetka": dict(pos=(x1 - 1.05, -1.38, 1.36), at=(x1 - .27, -1.38, .96), fov=40, zone=[], hold=[])})


def ksiadz_gosc():
    """Dom księdza (15), druga sypialnia: zamknięta na klucz, pusta od lat, nieobowiązkowa. Drzwi od południa."""
    x0, x1, y0, y1, h = -2.1, 2.1, -1.8, 1.8, 2.55
    pap = wallpaper((0.120, 0.085, 0.080), (0.145, 0.105, 0.095))
    s = Shell(x0, x1, y0, y1, h, pap, old_floor((0.105, 0.070, 0.042), .20), planks((0.078, 0.046, 0.027), .15, "z", .5), beams=(-.8, .9), top=.90)
    rooms.door(s.S, -.95, .92, 2.02)
    shifted(Matrix.Translation((x1 - .02, y1 - .10, 0)) @ Matrix.Rotation(math.radians(180), 4, "Z"), rooms.bed, 0, 0, 2.0, .95); block(x1 - 2.10, y1 - 1.12, x1, y1)
    placed(x1, -1.05, -90, cabinet, .95, .85, .46, None, 2); block(x1 - .52, -1.58, x1, -.52)
    rooms.window(s.W, .45, 1.0, .85, 1.05, (0.12, 0.055, 0.050)); lamp((x0 + .45, .45, 1.6), COLD, 12, .3)
    rooms.trunk(.25, y0 + .42, 0, 1.0, .52, .42); block(-.30, y0, .82, y0 + .74)
    white = cloth((0.33, 0.32, 0.28))
    soft((-1.55, y1 - .50, 0), (.72, .72, .80), white, 12, .14); soft((-1.62, y1 - .30, .55), (.62, .26, .62), white, 12, .12); block(x0, y1 - .95, -1.15, y1)  # fotel pod prześcieradłem
    crucifix(s.N, .95, 1.75, .50); frame(s.S, .55, 1.45, .40, .30, flat((0.24, 0.19, 0.13), .6, .3, .8))
    lathe((x1 - .24, -1.28, .85), [(.055, 0), (.075, .06), (.055, .16), (.03, .20), (.04, .24)], flat((0.10, 0.13, 0.15), .3), 14); rooms.candle(x1 - .22, -.72, .85, .09, 6)
    web((x0, y1, 2.45), (x0 + 1.2, y1 - .03, 2.45), (x0 + .03, y1 - 1.0, 2.4), 7, 6, 3)
    rug(-.35, -.25, 1.7, 1.1, (0.045, 0.040, 0.060)); hanging_lamp(-.2, -.2, 2.0, h, 18)
    return dict(offset=(420, -290, 0), map=(746, 325), ambient=(0.022, 0.020, 0.020), fire=False, solid=list(houses.SOLID), start=(-.95, -1.15), cameras={
        "ksn_pokoj": cam((x0 + .28, y1 - .28, 2.38), (.95, -1.0, .45), 68, (x0, y0, x1, y1))})


ROOMS = {"stodola11": stodola11, "ksiadz": ksiadz, "ksiadz_gora": ksiadz_gora, "ksiadz_gosc": ksiadz_gosc}
