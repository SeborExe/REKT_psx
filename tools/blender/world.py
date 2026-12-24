"""Salt Town: geometria miasteczka, kolizje, kamery i strefy.

Tylko opis świata. Renderowaniem i eksportem zajmuje się render.py.
"""
import math

import bpy
from mathutils import Vector

import kit
from kit import *

COL = []  # kolizje 2D: ("r", x0, y0, x1, y1) albo ("c", x, y, r)


def cr(x0, y0, x1, y1):
    COL.append(("r", min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def cc(x, y, r):
    COL.append(("c", x, y, r))


def hs(x0, y0, x1, y1, *a, **k):
    cr(x0, y0, x1, y1)
    house(x0, y0, x1, y1, *a, **k)


RED = ((0.20, 0.075, 0.05), (0.11, 0.045, 0.035))
DARKRED = ((0.12, 0.055, 0.042), (0.06, 0.032, 0.028))
DOORWOOD = lambda c=(0.10, 0.055, 0.03): planks(c, 0.16, "z")
GREEN = (0.05, 0.085, 0.07)
BLUE = (0.05, 0.075, 0.11)
OXBLOOD = (0.13, 0.035, 0.03)


def port():
    # morze, nabrzeże i molo
    bx(-80, -120, -1.6, 80, -8.0, -1.35, water())
    bx(-30, -8, -4, 24, 4.2, 0, slabs())
    st = stone((0.26, 0.25, 0.23), 1.4, False)
    bx(-30, -8.35, -0.16, -1.7, -7.55, 0.05, st)
    bx(1.7, -8.35, -0.16, 24, -7.55, 0.05, st)
    dk = planks((0.19, 0.14, 0.09), 0.24, "x")
    bx(-1.6, -24.2, -0.1, 1.6, -7.9, 0.0, dk)
    pw = flat((0.09, 0.065, 0.045), 0.8, 0.8)
    for y in range(-24, -7, 3):
        for x in (-1.5, 1.5):
            lathe((x, y, -4), [(0.14, 0), (0.13, 4.62 if y % 2 == 0 else 4.25)], pw, 9)
        beam((-1.6, y, -0.25), (1.6, y, -0.25), 0.2, pw)
    for x in (-1.5, 1.5):
        rope((x, -24, 0.5), (x, -18, 0.5), 0.025, flat((0.3, 0.25, 0.16), 0.95), 0.18)
    cr(-3, -26, -1.35, -7.6); cr(1.35, -26, 3, -7.6); cr(-3, -26, 3, -23.8)
    cr(-30, -9, -1.35, -7.45); cr(1.35, -9, 24, -7.45)
    boat(2.75, -21.2, -1.45, 6)
    boat(-9.5, -11.2, -1.45, 84, 5.2, (0.16, 0.05, 0.04))
    boat(10.2, -10.0, -1.45, 95, 4.8, (0.17, 0.15, 0.12))
    rope((1.5, -21, 0.4), (2.3, -21.5, -0.7), 0.02, flat((0.3, 0.25, 0.16), 0.95), 0.1)
    coil(-1.0, -22.6); crate(-0.95, -15.2, s=0.6, rot=12); cr(-1.35, -15.55, -0.6, -14.85)
    for x in (-10, -5.2, 4.6, 12.0):
        bollard(x, -6.9); cc(x, -6.9, 0.3)
    lamp_post(-1.9, -8.6 + 1.6, True, WARM, 330); cc(-1.9, -7.0, 0.2)
    lamp_post(1.45, -23.4, True, COLD, 110, h=2.7)

    # kapitanat portu
    pl = plaster((0.30, 0.33, 0.31))
    hs(-13, -1, -7, 4.4, 3.1, pl, "y", 1.7, chimney=True)
    e, s = Face("E", -7), Face("S", -1)
    e.door(1.3, mat=DOORWOOD(GREEN)); e.window(-0.0, 1.0, 0.7, 1.0, shutters=DOORWOOD(GREEN))
    e.window(2.9, 1.0, 0.8, 1.1, lit=False, boarded=True)
    s.window(-8.6, 1.0, 0.9, 1.15, lit=True, shutters=DOORWOOD(GREEN)); s.window(-11.0, 1.0, 0.9, 1.15, shutters=DOORWOOD(GREEN))
    e.box(-0.55, 3.2, 0.05, 0.12, 2.55, 2.98, flat((0.035, 0.05, 0.055), 0.6))
    e.text("KAPITANAT PORTU", 1.32, 2.765, 0.30, flat((0.6, 0.58, 0.5), 0.6), 0.13)
    e.lantern(2.05, 2.25, True, WARM, 150)
    kit.lamp((-8.6, -1.9, 1.5), WARM, 45, 0.3)
    barrel(-6.5, 3.6); barrel(-6.45, 2.85); cr(-7, 2.4, -6.1, 4.2)
    crate(-5.9, -2.6, s=0.75, rot=8); cr(-6.3, -3.0, -5.5, -2.2)
    crate(-8.4, -3.2, s=1.0, rot=-5); crate(-8.3, -3.1, 1.0, 0.7, 20); cr(-9, -3.8, -7.8, -2.6)
    coil(-4.6, -5.9); cc(-4.6, -5.9, 0.35)
    cr(-30, -9, -10.5, 5)

    # magazyny soli i brama
    for i, x in enumerate((-10.6, -7.4, -4.4)):
        f = Face("S", 4.4); f.window(x, 4.1, 1.0, 1.4, boarded=(i == 1))
    hs(-16, 4.4, -2.2, 10, 6.4, brick(*RED), "x", 2.6)
    hs(2.2, 4.4, 18, 9, 6.4, brick(*DARKRED), "x", 2.4)
    f = Face("S", 4.4)
    f.cornice(-16, -2.2, 6.1, 0.25); f.cornice(2.2, 18, 6.1, 0.25)
    for x in (4.2, 9.6, 12.4):
        f.window(x, 3.9, 1.0, 1.4, boarded=x == 9.6)
    f.window(4.0, 1.1, 1.0, 1.3)
    f.box(5.4, 8.6, -0.05, 0.05, 0, 3.0, DOORWOOD((0.12, 0.10, 0.08)))
    f.box(5.25, 5.4, 0, 0.14, 0, 3.15, IRON()); f.box(8.6, 8.75, 0, 0.14, 0, 3.15, IRON()); f.box(5.25, 8.75, 0, 0.14, 3.0, 3.2, IRON())
    f.beam(5.5, 0.2, 7.0, 2.8, 0.14, DOORWOOD((0.09, 0.075, 0.06)), 0.08); f.beam(7.0, 0.2, 8.5, 2.8, 0.14, DOORWOOD((0.09, 0.075, 0.06)), 0.08)
    f.box(6.985, 7.015, 0, 0.09, 0, 3.0, IRON())
    f.box(4.9, 9.1, 0.03, 0.1, 3.36, 3.86, flat((0.10, 0.095, 0.085), 0.7))
    f.text("MAGAZYN SOLI  No 2", 7.0, 3.61, 0.36, flat((0.55, 0.53, 0.47), 0.7), 0.11)
    f.lantern(9.35, 2.6, True, SODIUM, 230, flicker=True)
    f.pipe(-2.6, 6.2); f.pipe(2.7, 6.2)
    gate_wall()

    # towary na wschodnim nabrzeżu
    for q in ((9.6, 3.4, 0, 1.1, 4), (10.8, 3.5, 0, 1.1, -7), (9.9, 3.45, 1.1, 0.95, 14), (10.9, 2.2, 0, 1.0, 25), (12.2, 3.0, 0, 1.2, 0)):
        crate(*q)
    cr(9.0, 1.6, 24, 5)
    for i, (x, y) in enumerate(((3.1, 3.7), (3.9, 3.75), (4.6, 3.6), (3.45, 3.2))):
        sack(x, y, 0, i * 40); sack(x + .25, y + .05, .24, i * 70 + 20)
    sack(3.9, 3.6, .48, 10); cr(2.6, 2.9, 5.0, 4.4)
    heap((11.6, -1.2, 0), 1.9, 1.25, salt(), 3); cc(11.6, -1.2, 1.55)
    heap((13.2, 0.4, 0), 1.6, 1.0, salt(), 5); cr(11.4, -3, 24, 2)
    box((10.3, -2.4, 0.42), (1.35, 0.05, 0.36), DOORWOOD(), 60, -50)
    crane(8.6, -5.2)
    barrel(3.6, -6.4, lying=20); cc(3.6, -6.4, 0.5); barrel(4.5, -5.8); cc(4.5, -5.8, 0.38)
    lamp_post(6.9, 0.6 + 2.9, False); cc(6.9, 3.5, 0.2)
    plank_pile(5.6, -4.6, 15)
    cr(13, -9, 24, 5)
    # zabudowa domykająca nabrzeże z obu stron
    house(17, -9, 30, 4.4, 5.0, brick(*RED), "y", 2.2)
    f = Face("W", 17); f.box(-5.6, -3.0, -.05, .05, 0, 2.8, DOORWOOD((0.12, 0.10, 0.08))); f.window(-1.0, 1.1, 1.0, 1.3, boarded=True); f.window(-7.2, 1.1, 1.0, 1.3)
    house(-26, -7.6, -17.5, 9, 3.6, planks((0.13, 0.095, 0.065), .22, "z"), "y", 1.9, chimney=False)
    f = Face("E", -17.5); f.box(-4.2, -1.6, -.05, .06, 0, 2.7, DOORWOOD((0.09, 0.075, 0.06))); f.window(1.2, 1.1, 1.0, 1.2, boarded=True); f.lantern(-1.0, 2.4, True, SODIUM, 130)
    for q in ((-15.2, -5.6, 0, 1.1, 8), (-14.0, -5.9, 0, 1.0, -6), (-15.0, -5.6, 1.1, .9, 30)):
        crate(*q)
    boat(-15.0, 1.4, .45, 78, 4.4, (0.14, 0.13, 0.11))
    kit.R.seed(4)
    for _ in range(26):
        x, y = kit.R.uniform(-6, 9), kit.R.uniform(-6.5, 3.6)
        box((x, y, 0), (kit.R.uniform(.05, .22), kit.R.uniform(.03, .1), .02), planks((0.2, 0.15, 0.1), .2, "x"), kit.R.uniform(0, 180))


def gate_wall():
    st = stone((0.27, 0.25, 0.22), 1.1)
    for s in (-1, 1):
        bx(s * 1.35, 4.0, 0, s * 2.35, 4.9, 3.5, st)
        bx(s * 1.25, 3.9, 3.0, s * 2.45, 5.0, 3.16, st)
        heap((s * 2.15, 3.9, 0), 0.6, 0.3, salt(), 8 + s)
    cr(-2.4, 3.95, -1.3, 5); cr(1.3, 3.95, 2.4, 5)
    n = 14  # łuk nad bramą
    for i in range(n):
        a, b = math.pi * i / n, math.pi * (i + 1) / n
        ri, ro, z = 1.36, 1.95, 3.1
        P = lambda r, t, y: (r * math.cos(t), y, z + r * 0.62 * math.sin(t))
        v = [P(ri, a, 4.05), P(ro, a, 4.05), P(ro, b, 4.05), P(ri, b, 4.05), P(ri, a, 4.85), P(ro, a, 4.85), P(ro, b, 4.85), P(ri, b, 4.85)]
        mesh(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], st)
    bx(-1.75, 3.84, 4.42, 1.75, 3.98, 5.02, planks((0.13, 0.085, 0.05), 0.3, "x"))
    text("SALT TOWN", (0, 3.82, 4.72), 0.46, flat((0.66, 0.63, 0.55), 0.7), "S")
    for s in (-1, 1):
        rod((s * 1.5, 4.0, 5.0), (s * 1.5, 4.0, 5.8), 0.025, IRON())
    for s in (-1, 1):
        lamp_head((s * 1.85, 4.45, 3.5), s < 0, SODIUM, 240)
    gate_leaves(4.45)


def gate_leaves(y):
    """Kuta brama. Osobna funkcja, bo ta sama brama gra w animacji przejścia."""
    m = metal((0.045, 0.045, 0.05), 0.5)
    for s in (-1, 1):
        for x in (0.03, 1.28):
            bx(s * x, y - .03, .06, s * (x + .06), y + .03, 2.95, m)
        for z in (.08, 1.05, 1.25, 2.85):
            bx(s * .03, y - .025, z, s * 1.33, y + .025, z + .07, m)
        bx(s * .08, y - .008, .14, s * 1.3, y + .008, 1.06, metal((0.05, 0.05, 0.05), 0.42))
        for i in range(1, 8):
            x = s * (.06 + i * 1.24 / 8)
            rod((x, y, 1.3), (x, y, 3.0 + .25 * math.sin(i / 8 * math.pi * .5 + (0 if s > 0 else 0))), .014, m, 6)
    bx(-.16, y - .07, 1.02, .16, y + .07, 1.32, metal((0.12, 0.1, 0.06), 0.55))


def crane(x, y):
    m, wd = metal((0.11, 0.09, 0.04), 0.46), planks((0.14, 0.1, 0.065), .2, "z")
    box((x, y, 0), (1.5, 1.5, .5), stone((0.2, 0.2, 0.2), 1, False))
    beam((x, y, .5), (x, y, 5.2), .3, wd)
    tip = (x + 1.6, y - 3.4, 6.6)
    beam((x, y, 1.2), tip, .22, wd)
    rod((x, y, 5.1), tip, .03, m); rod((x, y, 5.1), (x - .7, y + .7, .5), .03, m)
    rod(tip, (tip[0], tip[1], 2.6), .015, m)
    lathe((tip[0], tip[1], 2.2), [(.02, 0), (.12, .1), (.12, .3), (.02, .42)], m, 8)
    lathe((x + .2, y - .55, 1.4), [(.22, -.35), (.22, .35)], m, 12, (1, .4, 0))
    cr(x - .8, y - .8, x + .8, y + .8)


def street():
    bx(-3, 4.2, -0.3, 15, 25, 0.0, cobble())
    gut = stone((0.2, 0.2, 0.2), 1.3, False)
    # chodniki wzdłuż murów
    for q in ((-2.25, 5, -1.75, 17), (1.75, 5, 2.25, 13), (-2.2, 16.5, 10, 17), (2.2, 13, 14, 13.5), (13.5, 13, 14, 25), (10, 17, 10.45, 24)):
        bx(q[0], q[1], -.1, q[2], q[3], 0.045, gut)
    ch = (0.36, 0.30, 0.20)
    hs(-11, 10, -2.2, 18.5, 5.6, plaster(ch), "y", 2.8)
    w = Face("E", -2.2)
    w.box(10, 18.5, 0, .35, 2.95, 3.1, DOORWOOD()); beamwork(w, 10, 18.5, 3.1, 5.6)
    w.door(11.2, mat=DOORWOOD(OXBLOOD)); w.window(13.0, 1.0, shutters=DOORWOOD(BLUE), lit=False)
    w.window(15.6, 1.0, shutters=DOORWOOD(BLUE), boarded=True); w.window(11.6, 3.6, lit=True); w.window(14.6, 3.6); w.window(16.8, 3.6)
    w.lantern(14.2, 2.75, True, WARM, 120)
    w4 = Face("E", -2.2); w4.window(7.2, 3.6, 1.0, 1.3, boarded=True); w4.window(7.2, 1.0, 1.0, 1.2); w4.pipe(9.6, 6.2)
    w4.box(5.4, 6.1, .01, .02, 1.2, 2.1, flat((0.45, 0.40, 0.28), 0.9)); w4.text("ZAGINĄŁ", 5.75, 1.95, .13, flat((0.05, 0.02, 0.02)), .025)

    hs(2.2, 9, 14, 13, 5.2, plaster((0.25, 0.28, 0.30), wear=0.56), "x", 2.0)
    e = Face("W", 2.2); e.window(10.9, 1.0, shutters=DOORWOOD(GREEN)); e.window(10.9, 3.5, lit=False); e.pipe(9.2, 5.0)
    e1 = Face("W", 2.2); e1.window(6.8, 3.7, 1.0, 1.4); e1.door(7.4, 1.1, 2.2, DOORWOOD((0.07, 0.065, 0.06)))
    n = Face("N", 13)
    n.window(3.9, 1.0, shutters=DOORWOOD(OXBLOOD)); n.door(6.2, mat=DOORWOOD(BLUE)); n.window(8.4, 1.0, shutters=DOORWOOD(OXBLOOD), boarded=True)
    n.window(11.6, 1.0, shutters=DOORWOOD(OXBLOOD)); n.window(4.0, 3.4); n.window(6.8, 3.4); n.window(9.6, 3.4, lit=True); n.window(12.2, 3.4)
    n.lantern(7.3, 2.6, True, SODIUM, 170, flicker=True); n.cornice(2.2, 14, 2.95, .12); n.pipe(13.4, 5)

    hs(-2.6, 17, 4.6, 24, 5.8, brick(*DARKRED), "x", 2.4)
    s = Face("S", 17)
    s.window(-1.0, 1.0, shutters=DOORWOOD(GREEN)); s.door(1.2, mat=DOORWOOD((0.09, 0.07, 0.05))); s.window(3.2, 1.0, 1.1, 1.3, lit=True, shutters=DOORWOOD(GREEN))
    s.window(-.8, 3.7); s.window(1.4, 3.7, boarded=True); s.window(3.4, 3.7)
    s.box(-.1, 2.5, .05, .12, 2.5, 2.95, flat((0.09, 0.035, 0.03), .6)); s.text("PIEKARNIA", 1.2, 2.72, .32, flat((0.7, 0.62, 0.42), .6), .13)
    kit.lamp((3.2, 16.4, 1.5), WARM, 60, .3)
    hs(4.6, 17, 10, 23.6, 5.0, plaster((0.33, 0.24, 0.17)), "y", 2.4)
    s.window(6.0, 1.0, shutters=DOORWOOD()); s.door(8.0, mat=DOORWOOD(GREEN)); beamwork(s, 4.6, 10, 2.9, 5.0); s.window(6.0, 3.35, h=1.1); s.window(8.6, 3.35, h=1.1, boarded=True)
    x = Face("E", 10); x.window(18.6, 1.0, shutters=DOORWOOD()); x.window(21.4, 1.0, shutters=DOORWOOD()); beamwork(x, 17, 23.6, 2.9, 5.0); x.window(20, 3.35, h=1.1)
    hs(14, 9, 24, 24, 6.0, brick((0.17, 0.10, 0.07), (0.10, 0.06, 0.045)), "y", 2.8)
    v = Face("W", 14)
    v.window(14.8, 1.0, shutters=DOORWOOD(BLUE), boarded=True); v.window(15.0, 3.7, lit=True); v.door(18.4, mat=DOORWOOD(OXBLOOD)); v.window(21, 1.0, shutters=DOORWOOD(BLUE)); v.window(18.4, 3.7); v.window(21.2, 3.7)
    v.lantern(19.9, 2.7, True, WARM, 150); v.cornice(9, 24, 3.0, .14)

    # zagracenie
    for q in ((1.75, 5.7), (1.72, 6.4)):
        barrel(*q); cc(*q, .35)
    crate(-1.65, 6.75, s=.8, rot=5); crate(-1.6, 6.75, .8, .55, 30); cr(-2.2, 6.3, -1.2, 7.2)
    cart(4.7, 16.0, 176); cr(3.4, 15.35, 6.0, 17)
    crate(12.9, 13.9, s=.85, rot=12); barrel(13.6, 14.9); cr(12.4, 13, 14, 15.2)
    sack(12.0, 13.8, 0, 30); cc(12, 13.8, .35)
    barrel(-1.7, 15.9, lying=70); cr(-2.2, 15.3, -1.2, 17)
    for a, b, h in (((-2.2, 8.4), (2.2, 9.6), 4.7), ((3.0, 13), (3.4, 17), 4.6), ((9.0, 13), (9.6, 17), 4.4)):
        rope((*a, h), (*b, h), .012, IRON(), .3)
    cl = [flat(c, .95, .9) for c in ((0.35, 0.34, 0.31), (0.14, 0.16, 0.2), (0.28, 0.12, 0.1))]
    for i, t in enumerate((.3, .47, .66)):
        zz = 4.6 - .3 * 4 * t * (1 - t)
        bx(3.0 + .4 * t - .012, 13 + 4 * t - .28, zz - .85 - .1 * i, 3.0 + .4 * t + .012, 13 + 4 * t + .28, zz, cl[i])
    kit.R.seed(9)
    for _ in range(34):
        x, y = (kit.R.uniform(-2, 2), kit.R.uniform(5, 17)) if _ % 2 else (kit.R.uniform(0, 14), kit.R.uniform(13.2, 16.9))
        box((x, y, 0), (kit.R.uniform(.05, .2), kit.R.uniform(.04, .15), .015), flat((0.3, 0.27, 0.2)) if _ % 3 else planks((0.2, 0.15, 0.1), .2, "x"), kit.R.uniform(0, 180))
    cr(-2.4, 4.0, 2.4, 4.7)


def beamwork(f, a, b, z0, z1):
    m = planks((0.065, 0.042, 0.028), .3, "z")
    f.box(a, b, 0, .06, z0, z0 + .16, m); f.box(a, b, 0, .06, z1 - .16, z1, m)
    n = max(2, round((b - a) / 1.7))
    for i in range(n + 1):
        u = a + (b - a) * i / n
        f.box(max(a, u - .07), min(b, u + .07), 0, .055, z0, z1, m)
    for u, s in ((a, 1), (b, -1)):
        f.beam(u, z0 + .1, u + s * (b - a) / n * .9, z1 - .1, .13, m, .01)


def square():
    bx(-20, 24, -.3, 27, 50, 0.0, cobble((0.15, 0.145, 0.14), 4.6, .5))
    ground_mesh()
    # południowa pierzeja
    n = Face("N", 24); n.window(-1, 1.0, shutters=DOORWOOD(GREEN)); n.door(1.2); n.window(3.2, 1.0, shutters=DOORWOOD(GREEN)); n.window(-1, 3.7); n.window(1.2, 3.7, lit=True); n.window(3.2, 3.7)
    m = Face("N", 23.6); m.window(6, 1.0); m.window(8.4, 1.0, boarded=True); beamwork(m, 4.6, 10, 2.9, 5.0); m.window(7.3, 3.35, h=1.1)
    q = Face("N", 24); q.window(15.6, 1.0, shutters=DOORWOOD(OXBLOOD)); q.door(17.6); q.window(19.6, 1.0, shutters=DOORWOOD(OXBLOOD), boarded=True); q.window(16, 3.7); q.window(19, 3.7, lit=True); q.lantern(18.6, 2.6, False)
    hs(23.9, 18, 34, 26, 5.6, plaster((0.27, 0.29, 0.26)), "x", 2.4)
    hs(-16, 18.6, -2.6, 27, 5.4, plaster((0.34, 0.27, 0.2)), "x", 2.4)
    k = Face("N", 27); k.window(-4.4, 1.0, shutters=DOORWOOD(BLUE)); k.window(-4.4, 3.5); k.window(-3.2, 3.5) ; cr(-6, 24, -2.6, 27)
    kk = Face("E", -2.6); kk.window(25.5, 1.0, shutters=DOORWOOD(BLUE)); kk.window(25.5, 3.5, lit=True)
    cr(-20, 26, -6, 29); cr(-20, 42.5, -6, 50); cr(25.8, 24, 27, 48); cr(-6, 47, 26, 50)
    for a, b, c in (((-6, 43.4), (3.0, 43.4), (3.0, 47)), ((26, 41.8), (18.8, 41.8), (18.8, 47))):
        fence((*a, 0), (*b, 0), 1.2); fence((*b, 0), (*c, 0), 1.2)  # zapuszczone ogródki w narożnikach
        cr(a[0], a[1], b[0], c[1]); bx(a[0], a[1], -.1, b[0], c[1], .06, ground())
    dead_tree(-2.6, 45.2, 5.0, 11); dead_tree(23.8, 45.0, 4.5, 12)
    town_hall()
    church()
    east_side()
    fountain(10, 34.5)
    stall(1.2, 39.5, 20, OXBLOOD); cr(-.3, 38.3, 2.7, 40.7)
    stall(20.2, 29.6, -80, GREEN); cr(19, 28, 21.4, 31.2)
    cart(21.2, 42.4, 30); cr(20, 41.4, 22.9, 43.5)
    for x, y, l, fl in ((4.2, 30.6, True, False), (16.4, 41.2, True, False), (16.2, 27.6, True, True), (4.2, 43.4, False, False)):
        lamp_post(x, y, l, WARM, 420, fl); cc(x, y, .22)
    for x, y, r in ((6.6, 30.4, 0), (13.4, 30.4, 0), (15.0, 37.6, 90)):
        bench(x, y, r); cr(x - (.85 if r == 0 else .3), y - (.3 if r == 0 else .85), x + (.85 if r == 0 else .3), y + (.3 if r == 0 else .85))
    crate(-1.6, 28.6, s=.9, rot=9); barrel(-.7, 28.4); cr(-2.6, 27, -.3, 29.2)
    kit.R.seed(12)
    for _ in range(50):
        x, y = kit.R.uniform(-5, 25), kit.R.uniform(24, 45)
        box((x, y, 0), (kit.R.uniform(.06, .24), kit.R.uniform(.05, .18), .015), flat((0.32, 0.29, 0.22)) if _ % 3 else planks((0.2, 0.15, 0.1), .2, "x"), kit.R.uniform(0, 180))


def bench(x, y, rot):
    wd = planks((0.12, 0.08, 0.045), .14, "x")
    a = math.radians(rot)
    P = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    for v in (-.18, 0, .18):
        box(P(0, v, .43), (1.6, .15, .04), wd, rot)
    for z in (.6, .78):
        box(P(0, -.27, z), (1.6, .04, .13), wd, rot)
    for u in (-.7, .7):
        box(P(u, 0, 0), (.06, .5, .43), IRON(), rot); box(P(u, -.27, .4), (.05, .05, .55), IRON(), rot)


def stall(x, y, rot, col):
    a = math.radians(rot)
    P = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    wd = planks((0.15, 0.10, 0.06), .18, "x")
    box(P(0, 0, .75), (2.3, 1.1, .07), wd, rot); box(P(0, -.5, 0), (2.3, .05, .8), wd, rot)
    for u in (-1.1, 1.1):
        for v, h in ((-.6, 2.0), (.6, 2.5)):
            beam(P(u, v, 0), P(u, v, h), .07, wd)
    cl, wh = flat(col, .95, .6), flat((0.36, 0.33, 0.27), .95, .6)
    for i in range(8):  # pasiasta plandeka
        u0, u1 = -1.35 + i * .3375, -1.35 + (i + 1) * .3375
        sag = lambda u: -.07 * math.sin((u + 1.35) / 2.7 * math.pi * 3) ** 2
        mesh([P(u0, -.95, 1.86 + sag(u0)), P(u1, -.95, 1.86 + sag(u1)), P(u1, .75, 2.56 + sag(u1)), P(u0, .75, 2.56 + sag(u0)),
              P(u0, -.97, 1.62), P(u1, -.97, 1.62 + .05 * (i % 2))], [(0, 1, 2, 3), (4, 5, 1, 0)], cl if i % 2 else wh)
    for u in (-.8, -.35, .3, .8):
        heap(P(u, 0, .82), .2, .14, salt() if u < 0 else flat((0.2, 0.1, 0.05)), int(u * 10))


def fountain(x, y):
    st = stone((0.30, 0.29, 0.27), .8, False)
    lathe((x, y, 0), [(2.7, 0), (2.7, .16), (2.35, .16), (2.35, .62), (2.5, .66), (2.5, .8), (2.12, .8), (2.12, .4)], st, 8, smooth=False)
    lathe((x, y, .4), [(2.12, 0), (2.12, .12)], water(), 8, smooth=False)
    lathe((x, y, .4), [(.75, 0), (.7, .9), (.85, .95), (.85, 1.1), (.55, 1.2), (.5, 2.0), (.62, 2.06), (.62, 2.2)], st, 8, smooth=False)
    b = metal((0.07, 0.10, 0.085), .6, .4)  # pomnik górnika z kilofem i lampą
    z = 2.6
    for s in (-1, 1):
        lathe((x + s * .15, y, z), [(.14, 0), (.1, .12), (.1, .5), (.14, .95)], b, 8)
        rod((x + s * .3, y, z + 1.55), (x + s * .42, y - .18, z + 1.15), .075, b)
    lathe((x, y, z + .85), [(.22, 0), (.24, .25), (.33, .72), (.2, .85), (.09, .9), (.09, 1.0)], b, 10)
    lathe((x, y, z + 1.82), [(.07, 0), (.14, .08), (.15, .22), (.2, .24), (.13, .34), (.02, .4)], b, 10)
    rod((x - .42, y - .18, z + 1.15), (x - .55, y - .45, z + 1.7), .07, b)
    beam((x - .5, y - .55, z + .9), (x - .6, y - .35, z + 2.5), .05, b); beam((x - 1.0, y - .38, z + 2.3), (x - .15, y - .33, z + 2.42), .07, b)
    rod((x + .42, y - .18, z + 1.15), (x + .46, y - .35, z + .95), .06, b)
    lathe((x + .46, y - .36, z + .62), [(.07, 0), (.08, .2), (.02, .3)], b, 8)
    heap((x + 1.5, y - 1.3, .45), .6, .22, salt(), 2)
    cc(x, y, 2.85)


def town_hall():
    w = plaster((0.38, 0.34, 0.26), wear=.64)
    hs(-17, 28.6, -6, 43, 8.2, w, "y", 3.0, roof=tiles((0.05, 0.055, 0.065), "y"), chimney=False)
    f = Face("E", -6)
    tr = stone((0.33, 0.31, 0.28), 1.0, False)
    for u in (28.7, 32.0, 39.6, 42.7):
        f.box(u - .22, u + .22, 0, .14, 0, 8.0, tr)
    f.cornice(28.6, 43, 4.0, .25, tr); f.cornice(28.6, 43, 7.95, .45, tr)
    for u in (30.4, 33.6, 38.0, 41.2):
        f.window(u, 1.3, 1.1, 1.9, boarded=u == 30.4); f.window(u, 5.1, 1.1, 1.9, lit=u == 38.0)
    f.window(35.8, 5.1, 1.5, 2.1)
    f.door(35.8, 1.7, 2.8, DOORWOOD((0.08, 0.05, 0.03))); f.box(35.78, 35.82, 0, .05, 0, 2.8, IRON())
    for u in (34.4, 37.2):
        o = f.p(u, 1.0, 0)
        lathe(o, [(.28, 0), (.28, .2), (.2, .3), (.18, 3.3), (.28, 3.45), (.28, 3.6)], tr, 12); cc(o[0], o[1], .35)
    f.box(33.9, 37.7, 0, 1.4, 3.6, 3.95, tr); f.box(34.0, 37.6, .2, 1.6, 0, .13, tr)
    f.text("RATUSZ", 35.8, 3.78, .34, flat((0.05, 0.045, 0.04), .6), 1.41)
    f.lantern(33.0, 2.9, True, WARM, 260); f.lantern(38.6, 2.9, False)
    # wieżyczka z zegarem zatrzymanym o 3:07
    bx(-9.4, 34.2, 8.2, -6.2, 37.4, 13.2, w); t = Face("E", -6.2)
    t.cornice(34.2, 37.4, 13.0, .3, tr)
    lathe(t.p(35.8, 0, 11.4), [(1.05, 0), (1.05, .08)], tr, 24, (1, 0, 0)); lathe(t.p(35.8, .08, 11.4), [(.92, 0), (.92, .02)], glow((0.85, 0.8, 0.55), .5), 24, (1, 0, 0))
    for i in range(12):
        a = i * math.pi / 6
        t.beam(35.8 + .74 * math.sin(a), 11.4 + .74 * math.cos(a), 35.8 + .87 * math.sin(a), 11.4 + .87 * math.cos(a), .04, IRON(), .12)
    for a, l in ((93.5, .45), (42, .72)):
        a = math.radians(a); t.beam(35.8, 11.4, 35.8 + l * math.sin(a), 11.4 + l * math.cos(a), .06, IRON(), .13)
    lathe((-7.8, 35.8, 13.2), [(2.4, 0), (1.5, .9), (1.3, 1.8), (.1, 4.2)], tiles((0.05, 0.055, 0.065)), 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)


def church():
    st = stone((0.24, 0.225, 0.21), 1.5)
    bx(5.2, 50, 0, 14.8, 72, 8.5, st); cr(5, 46.2, 15, 60)
    house(5.2, 50, 14.8, 72, 8.5, st, "y", 5.5, chimney=False, roof=tiles((0.055, 0.05, 0.055), "y"))
    bx(7.4, 46.4, 0, 12.6, 51, 17.5, st)
    f = Face("S", 46.4)
    tr = stone((0.33, 0.31, 0.29), .8, False)
    for u in (7.4, 12.6):
        for k, h in ((.9, 5.5), (.6, 10.5), (.35, 15)):
            f.box(u - .35, u + .35, 0, k, 0, h, st)
    for z in (5.6, 11.0, 17.0):
        f.cornice(7.1, 12.9, z, .22, tr)
    for k in range(4):  # ostrołukowy portal
        w = 1.75 - k * .2
        arch(f, 10, w, 2.4, .55 - k * .13, tr if k % 2 == 0 else st)
    f.box(8.95, 11.05, -.1, .03, 0, 3.8, DOORWOOD((0.09, 0.045, 0.025))); f.box(9.985, 10.015, 0, .06, 0, 4, IRON())
    for z in (.6, 1.6, 2.6):
        f.box(9.0, 9.8, .02, .06, z, z + .09, IRON()); f.box(10.2, 11.0, .02, .06, z, z + .09, IRON())
    for i in range(3):
        bx(7.6 - i * .0 + i * .3, 45.0 + i * .4, 0, 12.4 - i * .3, 46.6, .08 + i * .08, tr)
    cr(7.3, 45.5, 12.7, 47)
    lathe(f.p(10, .02, 8.2), [(1.55, 0), (1.55, .16), (1.25, .16), (1.25, 0)], tr, 24, (0, -1, 0))
    lathe(f.p(10, .0, 8.2), [(1.25, 0), (1.25, .06)], glow((0.75, 0.12, 0.05), 1.3), 24, (0, -1, 0))
    for i in range(8):
        a = i * math.pi / 8
        f.beam(10 - 1.3 * math.cos(a), 8.2 - 1.3 * math.sin(a), 10 + 1.3 * math.cos(a), 8.2 + 1.3 * math.sin(a), .08, tr, .1)
    for u in (9.0, 11.0):
        f.box(u - .5, u + .5, -.1, .04, 12.2, 15.6, flat((0.004, 0.004, 0.005)))
        for z in (12.6, 13.1, 13.6, 14.1, 14.6, 15.1):
            f.box(u - .5, u + .5, .0, .1, z, z + .12, DOORWOOD())
        for s in (-1, 1):
            f.box(u + s * .5, u + s * .66, 0, .12, 12.1, 15.7, tr)
    lathe((10, 48.7, 17.5), [(3.9, 0), (3.0, 1.3), (.06, 12)], tiles((0.05, 0.05, 0.06)), 4, smooth=False).rotation_euler = (0, 0, math.pi / 4)
    rod((10, 48.7, 29), (10, 48.7, 31.4), .06, IRON()); beam((9.4, 48.7, 30.6), (10.6, 48.7, 30.6), .1, IRON())
    f.lantern(8.0, 2.8, True, WARM, 330); f.lantern(12.0, 2.8, True, WARM, 330)
    # cmentarz za ogrodzeniem
    for a, b in ((-6, 5), (15, 25.9)):
        fence((a, 47, 0), (b, 47, 0), 1.7); cr(a, 46.8, b, 50)
        for x in (a, (a + b) / 2, b):
            box((x, 47, 0), (.45, .45, 1.9), st); lathe((x, 47, 1.9), [(.34, 0), (.34, .1), (.02, .4)], tr, 4, smooth=False)
    kit.R.seed(31)
    for i in range(26):
        x = kit.R.uniform(-5, 4.2) if i % 2 else kit.R.uniform(15.8, 25)
        y = kit.R.uniform(48.6, 57)
        box((x, y, 0), (kit.R.uniform(.5, .8), .16, kit.R.uniform(.7, 1.3)), stone((0.25, 0.25, 0.24), .8, False), kit.R.uniform(-9, 9), kit.R.uniform(-10, 10))
        if i % 4 == 0:
            beam((x + 1, y, 0), (x + 1, y, 1.6), .12, tr); beam((x + .65, y, 1.15), (x + 1.35, y, 1.15), .12, tr)
    for x, y, h, s in ((-3.2, 52, 7.5, 1), (2.8, 55, 6.5, 2), (18.4, 51, 8, 3), (23.6, 54, 7, 4)):
        dead_tree(x, y, h, s)


def arch(f, u, w, z, o, mat):
    n, pts = 8, []
    for s in (-1, 1):
        f.box(u + s * w, u + s * (w - .2), 0, o, 0, z, mat)
        prev = None
        for i in range(n + 1):
            t = i / n * math.radians(62)
            r = w * 1.9
            p = (u + s * (w - r + r * math.cos(t)), z + r * math.sin(t))
            if s * (p[0] - u) < 0:
                p = (u, p[1])
            if prev:
                a, b = f.p(prev[0], o / 2, prev[1]), f.p(p[0], o / 2, p[1])
                beam(a, b, .2, mat, o) if f.side in "EW" else beam(a, b, .2, mat, o)
            prev = p


def ground_mesh():
    """Wzgórza za miasteczkiem, na których stoją willa i szyb kopalni."""
    v, f, n, m = [], [], 40, 40
    H = lambda x, y: (max(0, x - 34) * .24 if x < 78 else 10.5) * (1 + .12 * math.sin(y * .13)) + .7 * math.sin(x * .4) * math.sin(y * .33) * min(1, max(0, x - 34) / 10) - .05
    for i in range(n + 1):
        for j in range(m + 1):
            x, y = 26 + 90 * i / n, 14 + 96 * j / m
            v.append((x, y, H(x, y)))
    for i in range(n):
        for j in range(m):
            a = i * (m + 1) + j
            f.append((a, a + m + 1, a + m + 2, a + 1))
    mesh(v, f, ground(), "hill", True)
    bx(-60, 46, -.4, 60, 110, -.04, ground())


def east_side():
    hs(26, 26, 35, 32, 5.6, brick(*RED), "x", 2.4)
    hs(26, 39, 35, 47, 6.0, plaster((0.22, 0.27, 0.29)), "x", 2.4)
    w = Face("W", 26)
    w.window(27.4, 1.0, shutters=DOORWOOD(GREEN)); w.door(29.4, mat=DOORWOOD(BLUE)); w.window(31, 1.0, .7, 1.2); w.window(27.6, 3.6, lit=True); w.window(30.4, 3.6)
    w.window(42.8, 1.0, shutters=DOORWOOD()); w.door(40.4, mat=DOORWOOD(OXBLOOD)); w.window(45, 1.0, shutters=DOORWOOD(), boarded=True); w.window(41, 3.7); w.window(44.4, 3.7)
    w.box(39.2, 41.6, .05, .13, 2.55, 3.0, flat((0.05, 0.06, 0.045), .6)); w.text("GOSPODA", 40.4, 2.77, .32, flat((0.62, 0.55, 0.36), .6), .14)
    w.lantern(31.6, 2.7, True, SODIUM, 300)
    # droga do kopalni, zabarykadowana
    mesh([(26, 32.6, .02), (26, 38.4, .02), (34, 38, .05), (34, 33.4, .05), (62, 41, 6.9), (62, 38, 6.9)], [(0, 3, 2, 1), (3, 5, 4, 2)], cobble((0.12, 0.11, 0.1), 4.6, .5))
    wd = planks((0.19, 0.13, 0.08), .2, "x")
    for i in range(7):
        y = 32.8 + i * .85
        beam((27.2 + (i % 2) * .5, y - .7, .1), (27.0 + (i % 3) * .3, y + .7, 1.5), .16, wd, .07)
    for z in (.6, 1.2):
        beam((27.2, 32.2, z), (27.3, 38.8, z + .1), .2, wd, .08)
    crate(28.2, 34, s=1.1, rot=20); barrel(28.0, 36.4); barrel(28.4, 37.2)
    cr(26.4, 32, 30, 39.5)
    beam((25.6, 39.0, 0), (25.6, 39.0, 2.9), .12, wd)
    box((25.4, 38.4, 2.2), (.06, 1.9, .42), planks((0.22, 0.16, 0.1), .5, "y")); text("KOPALNIA", (25.36, 38.4, 2.41), .30, flat((0.03, 0.025, 0.02)), "W", depth=.006); cc(25.6, 39, .2)
    headframe(54, 45.5, 5.2)
    villa(70, 36, 9.5)


def headframe(x, y, z):
    """Wieża szybowa kopalni soli."""
    m = metal((0.05, 0.05, 0.055), .5)
    top = z + 15
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam((x + sx * 2.6, y + sy * 2.2, z), (x + sx * .9, y + sy * .9, top), .34, m)
    for i in range(6):
        t, u = i / 6, (i + 1) / 6
        a, b, zz, zy = 2.6 - 1.7 * t, 2.6 - 1.7 * u, z + 15 * t, z + 15 * u
        for sy in (-1, 1):
            k = (2.2 - 1.3 * t) * sy, (2.2 - 1.3 * u) * sy
            beam((x - a, y + k[0], zz), (x + b, y + k[1], zy), .15, m); beam((x + a, y + k[0], zz), (x - b, y + k[1], zy), .15, m); beam((x - a, y + k[0], zz), (x + a, y + k[0], zz), .15, m)
        beam((x - a, y - 2.2, zz), (x - b, y + 2.2, zy), .15, m)
    box((x, y, top), (3.2, 3.0, .3), m)
    for d in (-.6, .6):
        c = Vector((x + d, y, top + 2.0))
        lathe(c, [(1.5, 0), (1.7, 0), (1.7, .14), (1.5, .14), (1.5, 0)], m, 26, (1, 0, 0))
        for i in range(6):
            a = i * math.pi / 3
            rod(c, c + Vector((0, math.cos(a), math.sin(a))) * 1.6, .05, m)
    for s in (-1, 1):
        beam((x - 1, y + s, top + 2), (x - 10, y + s * 2.6, z), .3, m)
    house(x - 9, y - 4, x + 8, y + 9, 5 + z, brick(*DARKRED), "x", 2, chimney=False)
    lamp_head((x - 1.4, y - 1.2, top + .3), True, (1.0, .08, .03), 500)


def villa(x, y, z):
    w = plaster((0.30, 0.30, 0.31), wear=.7)
    r = tiles((0.045, 0.045, 0.055), "y")
    for q in ((x, y - 8, x + 9, y + 8, 9, 3.5), (x - 2, y - 11, x + 6, y - 5, 10.5, 4), (x - 2, y + 5, x + 6, y + 11, 10.5, 4)):
        bx(q[0], q[1], z - 2, q[2], q[3], z + q[4], w)
        house(q[0], q[1], q[2], q[3], z + q[4], w, "x" if q[4] > 10 else "y", q[5], roof=r)
    f, g = Face("W", x), Face("W", x - 2)
    for u in (y - 3.4, y, y + 3.4):
        f.window(u, z + 1, 1.3, 2.3); f.window(u, z + 5.2, 1.3, 2.3)
    for u in (y - 8, y + 8):
        g.window(u, z + 1, 1.5, 2.4); g.window(u, z + 5.4, 1.5, 2.4, lit=(1.0, .35, .08) if u > y else False)
    fence((x - 9, y - 14, z - 1.6), (x - 9, y + 14, z - 1.6), 2.6, .5)
    for i, (a, b) in enumerate(((x - 7, y - 14), (x - 6, y + 15), (x - 10, y + 5))):
        dead_tree(a, b, 9, 20 + i)
        bpy.context.view_layer.update()


# ------------------------------------------------------------------ kamery ---
# zone: prostokąty (x0, y0, x1, y1), w których obowiązuje dane ujęcie. Strefy lekko
# zachodzą na siebie, dzięki czemu kamera nie skacze w kółko na granicy.
# fill: dodatkowe światła "filmowe" widoczne tylko w tym ujęciu.
CAMERAS = {
    "port_molo": dict(room="port", pos=(4.9, -11.6, 3.7), at=(0.4, -20.6, -0.2), fov=52, zone=[(-1.6, -25, 1.6, -14.2)],
                      fill=[((4, -17, 4.5), COLD, 420)]),
    "port_wejscie": dict(room="port", pos=(-4.6, -17.6, 1.5), at=(0.6, -6.5, 1.5), fov=48, zone=[(-1.6, -14.6, 1.6, -7.3)],
                         fill=[((-3, -14, 4), COLD, 130)]),
    "port_kapitanat": dict(room="port", pos=(6.4, -7.3, 4.9), at=(-4.6, 0.2, 0.4), fov=50, zone=[(-11, -7.6, 2.7, -1.0), (-11, -1.2, -3.0, 4.4)],
                           fill=[((-3, -4, 5), COLD, 130)]),
    "port_magazyn": dict(room="port", pos=(-1.2, -6.9, 4.4), at=(6.8, -0.4, 0.3), fov=54, zone=[(2.4, -8, 14, 4.4)],
                         fill=[((5, -5, 5), COLD, 160)]),
    "port_brama": dict(room="port", pos=(1.4, -5.9, 0.6), at=(-0.35, 4.2, 2.35), fov=52, zone=[(-3.2, -1.4, 2.7, 4.4)],
                       fill=[((0, -2, 4), COLD, 130)]),
    "ulica_wejscie": dict(room="town", pos=(1.55, 13.4, 4.3), at=(-0.35, 6.6, 0.3), fov=52, zone=[(-2.4, 4.4, 2.4, 10.6)],
                          fill=[((0, 8, 5), COLD, 90)]),
    "ulica_zakret": dict(room="town", pos=(-1.7, 8.1, 0.85), at=(1.0, 16.2, 1.65), fov=52, zone=[(-2.4, 10.0, 2.7, 17)],
                         fill=[((0, 13, 5), COLD, 80)]),
    "zaulek": dict(room="town", pos=(12.6, 15.3, 3.3), at=(5.0, 14.75, 0.3), fov=50, zone=[(2.1, 13, 10.5, 17)],
                   fill=[((8, 15, 5), COLD, 100)]),
    "zaulek_zblizenie": dict(room="town", pos=(6.9, 14.35, 0.62), at=(9.0, 15.25, 0.95), fov=42, zone=[],
                             fill=[((7.2, 16, 2.6), COLD, 60)]),
    "przejscie": dict(room="town", pos=(10.5, 13.4, 0.75), at=(11.9, 22.0, 2.4), fov=56, zone=[(10.3, 13, 14, 25.6)],
                      fill=[((12, 17, 5), COLD, 80)]),
    "rynek_gora": dict(room="town", pos=(13.0, 21.6, 6.8), at=(11.4, 32.5, 0.6), fov=58, zone=[(7.4, 25.5, 17.8, 39.4)],
                       fill=[((10, 28, 9), COLD, 500)]),
    "rynek_ratusz": dict(room="town", pos=(10.4, 26.0, 2.3), at=(-5.0, 36.2, 3.9), fov=58, zone=[(-6, 27.0, 5.2, 43.4), (5.1, 29.0, 7.6, 41.5)],
                         fill=[((0, 33, 8), COLD, 420)]),
    "rynek_kosciol": dict(room="town", pos=(13.7, 33.4, 0.9), at=(10.0, 45.6, 5.0), fov=64, zone=[(7.4, 39.0, 18.8, 47), (3.0, 41.2, 7.6, 47)],
                          fill=[((10, 41, 7), COLD, 420)]),
    "rynek_kopalnia": dict(room="town", pos=(13.4, 29.4, 2.0), at=(28.0, 37.8, 3.9), fov=58, zone=[(17.6, 31.0, 26, 42)],
                           fill=[((20, 35, 8), COLD, 420)]),
    "rynek_poludnie": dict(room="town", pos=(18.9, 45.9, 6.2), at=(13.8, 28.6, 0.4), fov=58, zone=[(-6, 23.6, 10.4, 29.1), (13.9, 23.6, 26, 31.2)],
                           fill=[((14, 34, 9), COLD, 500)]),
}

CAMERAS["tytul"] = dict(room="title", pos=(-13.5, -31.0, 6.4), at=(6.5, 12.0, 6.2), fov=46, zone=[], fill=[((-2, -12, 9), COLD, 900)])

SKY = (0.018, 0.027, 0.040)
FOG = dict(color=(0.030, 0.041, 0.052), start=7.0, density=0.022)


def build():
    port(); street(); square()
    sun = bpy.data.lights.new("moon", "SUN")
    sun.color, sun.energy, sun.angle = (0.55, 0.72, 1.0), 0.32, math.radians(3)
    ob = bpy.data.objects.new("moon", sun)
    ob.rotation_euler = (math.radians(48), 0, math.radians(-38))
    bpy.context.scene.collection.objects.link(ob)
