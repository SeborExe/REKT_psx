"""Wielka willa (17), pierwsze piętro za ścianą mięsa: druga połowa korytarza ze szczytem wielkich schodów, pokój córki, sypialnia rodziców i garderoba matki.

Współrzędne jak w villa.py, a podłoga piętra jest na wysokości 0. Hol widać z podestu o 4,2 m niżej.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
import villa
from houses import BRASS, blood, block, bottle, cabinet, cam, frame, growth, oil_lamp, paper, placed, smear, table_set
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, timber
from rooms import DARK, LAMP, OAK, cloth, soft, wallpaper
from villa import WALLS, chequer, runner, sconce, side, tall_window
from villa_attic import travel_trunk
from villa_rooms import CEIL, FLOOR, OFF, WAINS, begin, box_room, iron_bed, pane, room
from villa_upper import H, at, dried, mannequin, moved, teddy, veins

ZAWALONA = 1    # stan schodów po tym, jak barykada puściła
OFF |= {"willa_wschod": (1000, -310, 0), "willa_corki": (1100, -230, 0), "willa_rodzice": (1100, -310, 0), "willa_garderoba": (700, -390, 0)}
DOWN = villa.STAIRS[4]


def apart(make):
    """Buduje coś, przez co gracz i tak nie przejdzie, więc nie trafia to do kolizji ani do zasłon."""
    a, b = len(houses.SOLID), len(WALLS)
    make()
    del houses.SOLID[a:], WALLS[b:]


# ------------------------------------------------------------------- meble ---
def gown(c, k=1.0, seed=0, cut=.30):
    """Suknia na wieszaku: haczyk w (0, 0, 0), a materiał zwisa w dół. Płaska w osi y."""
    m, v, n = cloth(c), [], 26
    prof = [(-.10, .05, .03), (-.15, .16, .05), (-.22, .19, .06), (-.40, .16, .06), (-.58, .13, .06), (-.80, .19, .09), (-1.15, .25, .11), (-1.30 - cut * k, .29, .12)]
    for z, a, b in prof:
        for i in range(n):
            t = 2 * math.pi * i / n
            w = 1 + max(0, -z - .5) * .16 * math.sin(7 * t + seed)
            v.append((a * w * math.cos(t), b * w * math.sin(t), z))
    mesh(v, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], m, "suknia", True)
    for s in (-1, 1):                  # rękawy
        sweep([(s * .15, 0, -.18), (s * .22, .01, -.34), (s * .21, .02, -.62)], .085, .06, m)
    sweep([(0, 0, -.11), (0, 0, -.03), (.02, 0, .015), (0, 0, .03)], .006, .006, IRON())


def rail(x0, x1, y, seed, gaps=(), h=1.92):
    """Drążek z rzędem sukien wzdłuż osi x. gaps: odcinki, na których wieszaki są puste."""
    rr = random.Random(seed)
    for x in (x0, x1):
        bx(x - .035, y - .26, 0, x + .035, y + .26, .05, timber(DARK, "y")); bx(x - .03, y - .03, 0, x + .03, y + .03, h + .05, timber(DARK, "z"))
    rod((x0, y, h), (x1, y, h), .016, BRASS(), 10)
    dyes = ((0.10, 0.030, 0.035), (0.045, 0.055, 0.085), (0.19, 0.17, 0.13), (0.055, 0.070, 0.050), (0.13, 0.085, 0.045), (0.08, 0.045, 0.075), (0.25, 0.235, 0.20), (0.030, 0.030, 0.034))
    x = x0 + .18
    while x < x1 - .12:
        if not any(a < x < b for a, b in gaps):
            moved(at(x, y, 90 + rr.uniform(-9, 9), h), gown, rr.choice(dyes), 1.0, rr.uniform(0, 6), rr.uniform(.05, .22))
        x += rr.uniform(.13, .20)
    bx(x0, y - .22, h + .30, x1, y + .22, h + .33, planks((0.110, 0.068, 0.038), .2, "x", .6))
    for x in (x0, x1):
        bx(x - .03, y - .03, h, x + .03, y + .03, h + .30, timber(DARK, "z"))
    x = x0 + .25
    while x < x1 - .2:                 # pudła na kapelusze
        r = rr.uniform(.13, .19)
        lathe((x, y, h + .33), [(r, 0), (r, .17), (r + .01, .17), (r + .01, .21), (0, .215)], flat(rr.choice(((0.13, 0.10, 0.075), (0.085, 0.045, 0.045), (0.06, 0.07, 0.08))), .8, .3, .5), 18)
        x += r * 2 + rr.uniform(.05, .5)


def shoes(x, y, rot, c=(0.05, 0.022, 0.018)):
    for s in (-.07, .07):
        q = at(x, y, rot) @ Vector((s, 0, .035))
        soft(tuple(q), (.08, .23, .07), flat(c, .5, .3, .4), rot, .03)


def dry_wall(x, y0, y1, toward, seed):
    """Zeschłe mięso ze szczeliną, widziane od tyłu: to samo, przez które Marek się przeciska."""
    rr, balls = random.Random(seed), []
    for i in range(210):
        y, z = rr.uniform(y0 - .1, y1 + .1), rr.uniform(-.1, H + .1)
        edge = min(y - y0, y1 - y, z, H - z)
        balls.append((x + rr.uniform(-.35, .5) + toward * .75 * math.exp(-max(0, edge) * 2.2), y, z, rr.uniform(.22, .42) * .78))
    for i in range(15):
        yy, far, kind = rr.uniform(y0 + .15, y1 - .15), rr.uniform(1.0, 4.2), i % 3
        for k in range(24):
            t = k / 23
            w = .11 * math.sin(k * .55 + i)
            u = x + toward * (.15 + far * t)
            p = (u, yy + w, .02) if kind == 0 else (u, yy + w, H - .03) if kind == 1 else (u, (y0 + .03 if i % 2 else y1 - .03), .5 + (i * .37) % 2.4 + w)
            balls.append((*p, .14 * (1 - .75 * t)))
    growth([b for b in balls if b[3] < .15 or ((b[1] - 16.3) / .92) ** 2 + ((b[2] - .95) / 1.62) ** 2 > 1 + .25 * math.sin(7 * b[1] + 3 * b[2])], .05, mat=dried())


# --------------------------------------------------- korytarz i szczyt schodów ---
def below():
    """Hol widziany z podestu: podłoga, ściany i okna o piętro niżej, wielkie schody i to, co na nich leży."""
    X, Y0, Y1, h = villa.X, villa.Y0, villa.Y1, villa.H
    st, trim = kit.stone((0.128, 0.120, 0.104), 1.0, False), kit.stone((0.185, 0.172, 0.150), 1.2, False)
    wains = planks((0.080, 0.043, 0.024), .16, "z", .5)
    S, W, E, N = Face("N", Y0), Face("E", -X), Face("W", X), Face("S", Y1)
    for f, a, b in ((S, -X, X), (W, Y0, Y1), (E, Y0, Y1)):
        side(f, a, b, h, st, (), wains)
    N.box(-X, X, -.1, 0, 0, DOWN, st)
    bx(-X, Y0, -.1, X, Y1, 0, chequer((0.215, 0.200, 0.172), (0.038, 0.036, 0.034))); bx(-X, Y0, h, X, Y1, h + .1, planks((0.085, 0.052, 0.030), .2, "x"))
    for y in (2.2, 4.6, 7.0, 9.4, 11.8):
        bx(-X, y - .10, h - .22, X, y + .10, h, timber(DARK, "x"))
    villa.great_stairs(); villa.landing(True)
    for make, tag in ((villa.barricade, "bez"), (villa.rubble, "stan")):
        before = set(bpy.data.objects)
        make()
        for o in set(bpy.data.objects) - before:
            o[tag] = [ZAWALONA]
    runner(-1.1, Y0 + .55, 1.1, villa.STAIRS[1] - .02, (0.095, 0.013, 0.016))
    for u in (-3.4, 3.4):
        tall_window(S, u, .95, 1.2, 2.5, power=30); tall_window(S, u, 5.0, 1.2, 2.1, power=30)
    tall_window(S, 0, 4.9, 1.5, 2.3, power=40); rooms.door(S, 0, 1.50, 2.75)
    for f in (W, E):
        f.box(Y0, villa.EDGE, 0, .10, 4.02, 4.20, trim)
        for u in (2.4, 6.3, 12.0):
            frame(f, u, 5.1 if u < 10 else 5.35, 1.05, 1.5, flat((0.055, 0.046, 0.036), .6, .4, .9))
    S.box(-X, X, 0, .10, 4.02, 4.20, trim)
    lamp((0, 3.4, 2.6), COLD, 60, .5, export=False)


def wschod():
    """Za szczeliną w mięsie: korytarz do końca, drzwi trzech pokojów i podest nad holem."""
    begin()
    x0, x1, y0, y1, h = -7.4, 16.3, 15.0, 17.5, H
    X, Y1, EDGE, (w, _, top, _, _) = villa.X, villa.Y1, villa.EDGE, villa.STAIRS
    wall = wallpaper((0.105, 0.070, 0.055), (0.135, 0.092, 0.070))
    gap = (-3.4, -1.6, 2.25, 0)
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("x"), CEIL("y"), [x0 + 2.1 * k for k in range(1, 12)], "y", {"S": [gap]})
    for f, u in ((N, 3.4), (N, 12.0), (S, 10.8)):
        rooms.door(f, u, .98, 2.10)
    tall_window(E, 16.25, .8, 1.15, 2.2, (0.075, 0.022, 0.026), 60)
    runner(-3.6, 15.72, 15.9, 16.78, (0.085, 0.022, 0.024), .001)
    dry_wall(-5.15, y0, y1, 1, 8); block(x0, y0, -4.55, y1)
    vein = flat((0.050, 0.026, 0.020), .8, .3, .3)
    veins(N, 6.0, -4.3, .6, 3.2, 22, 3, vein, -1); veins(S, 5.0, -4.3, .6, 3.2, 20, 4, vein, -1); veins(N, 2.0, 4.9, 1.0, 3.2, 14, 9, vein)
    growth([(3.4 + 1.05 * math.cos(a) * (1 + .12 * math.sin(5 * a)), y1 + .01, 1.15 + 1.30 * math.sin(a), .085 + .035 * math.sin(3 * a)) for a in [math.pi * (-.12 + 1.24 * i / 40) for i in range(41)]], .05, mat=dried())     # wyszło stąd, spod drzwi pokoju córki
    heap((3.4, y1 - .22, 0), .55, .05, flat((0.06, 0.03, 0.022), .9), 5, .5)
    # jej rysunek przybity do drzwi: dom, słońce i jedna postać
    N.box(3.04, 3.34, .032, .036, 1.28, 1.66, flat((0.62, 0.57, 0.46), .9, .1, .3))
    for a, b, c, d in ((3.09, 3.21, 1.34, 1.45), (3.115, 3.185, 1.45, 1.49), (3.27, 3.285, 1.34, 1.43), (3.255, 3.30, 1.43, 1.475)):
        N.box(a, b, .036, .038, c, d, flat((0.05, 0.05, 0.10), .8))
    N.box(3.25, 3.31, .036, .038, 1.55, 1.61, flat((0.45, 0.06, 0.04), .8))
    # ------------- meble
    placed(7.4, y1, 0, cabinet, 1.3, .92, .40, None, 2); block(6.7, y1 - .44, 8.1, y1); oil_lamp(7.1, y1 - .2, .92, 40)
    lathe((7.75, y1 - .2, .92), [(.05, 0), (.075, .05), (.06, .14), (.035, .19), (.05, .23)], flat((0.13, 0.15, 0.17), .3, .2, .4), 16)
    for i in range(3):
        sweep([(7.75, y1 - .2, 1.12), (7.75 + .06 * (i - 1), y1 - .22, 1.28), (7.75 + .16 * (i - 1), y1 - .26, 1.34 - .05 * abs(i - 1))], .006, .006, flat((0.06, 0.045, 0.02), .9))
    rooms.chair(9.6, y1 - .34, 8); block(9.35, y1 - .6, 9.85, y1); rooms.chair(14.0, y0 + .32, 176); block(13.75, y0, 14.25, y0 + .55)
    placed(6.3, y0, 180, cabinet, 1.1, 1.9, .42, None, 2); block(5.7, y0, 6.9, y0 + .46)
    old = flat((0.075, 0.06, 0.045), .6, .4, .9)
    frame(N, 9.6, 1.55, .7, .9, old); frame(S, 8.5, 1.5, .55, .7, old); frame(S, 13.0, 1.5, .6, .8, old); frame(N, 14.6, 1.5, .5, .65, old); frame(S, 2.2, 1.5, .8, 1.0, old)
    sconce(N, 2.15, 1.9, 26, False); sconce(S, 4.3, 1.9, 0, False); sconce(S, 9.5, 1.9, 24, False); sconce(N, 13.6, 1.9, 22, False); sconce(N, -2.4, 1.9, 20, False)
    smear((4.6, 16.3), (9.5, 16.6), .24, 21); blood(10.1, 16.5, .34, 14)
    # ------------- przejście na podest
    st, hall_wall = kit.stone((0.185, 0.172, 0.150), 1.2, False), kit.stone((0.128, 0.120, 0.104), 1.0, False)
    for a, b in ((-3.75, -3.4), (-1.6, -1.25)):
        bx(a, Y1, 0, b, y0, 2.5, st); block(a, Y1, b, y0)
    bx(-3.75, Y1, 2.25, -1.25, y0, 2.5, st); bx(-3.4, Y1 - .02, -.05, -1.6, y0 + .02, 0, FLOOR("x"))
    up = Face("S", Y1)
    side(up, -X, X, villa.H - DOWN, hall_wall, [gap], planks((0.080, 0.043, 0.024), .16, "z", .5))
    block(-X - .2, EDGE - .1, -X, Y1); block(X, EDGE - .1, X + .2, Y1)
    moved(Matrix.Translation((0, 0, -DOWN)), lambda: apart(below))
    block(-X, EDGE - .5, X, EDGE + .16); block(-w - .16, EDGE - .5, w + .16, top)
    placed(-X, 12.6, 90, cabinet, 1.4, .92, .42, None, 2); block(-X, 11.85, -X + .46, 13.35); oil_lamp(-X + .2, 12.3, .92, 44)
    rooms.chair(3.4, 13.95, 4); block(3.15, 13.65, 3.65, Y1)
    runner(-3.05, 12.15, 3.0, 13.75, (0.095, 0.013, 0.016), .001)
    lathe((X - .34, 10.2, 0), [(.16, 0), (.16, .03), (.04, .06), (.03, .80), (.20, .84), (.20, .87), (0, .87)], timber(DARK, "z"), 16); block(X - .55, 9.95, X, 10.45)
    lathe((X - .34, 10.2, .87), [(.09, 0), (.12, .05), (.07, .16), (.10, .26), (.05, .36), (0, .38)], flat((0.24, 0.22, 0.19), .5, .2, .4), 14)     # popiersie bez twarzy
    lamp((-3.0, 11.0, 3.2), COLD, 30, .4); lamp((3.4, 12.9, 2.9), LAMP, 36, .2); lamp((3.7, 16.1, 2.95), LAMP, 30, .3)
    views = {
        "wsch_mieso": cam((2.9, 16.05, 3.15), (-4.2, 16.35, .3), 58, (-4.6, 14.66, .2, y1)),
        "wsch_srodek": cam((6.0, 15.2, 3.05), (2.6, 16.95, .8), 62, (.2, y0, 4.7, y1)),
        "wsch_okno": cam((2.6, 16.1, 3.05), (11.0, 16.2, .4), 50, (4.7, y0, 11.0, y1)),
        "wsch_koniec": cam((7.0, 15.3, 3.05), (14.2, 16.5, .4), 56, (11.0, y0, x1, y1)),
        "wsch_podest": cam((4.6, 9.6, 3.3), (-2.2, 13.4, .2), 64, (-X, EDGE, .3, 14.66)),
        "wsch_podest_e": cam((-4.6, 9.6, 3.3), (2.6, 13.2, .2), 64, (.3, EDGE, X, 14.66)),
        "wsch_schody": dict(pos=(0, 13.7, 2.5), at=(0, 6.4, -3.2), fov=58, zone=[], hold=[]),
    }
    return room("willa_wschod", (-3.6, 16.3), (x0 - .4, EDGE - 1.0, x1 + .4, y1 + .5), views | {n + "_zej": dict(views[n], zone=[], hold=[], stan=ZAWALONA) for n in ("wsch_podest", "wsch_podest_e", "wsch_schody")}, (0.021, 0.017, 0.016))


# ------------------------------------------------------------- pokój córki ---
def corki():
    """Małe łóżko, z którego wyrosło całe mięso w domu, i lekarstwa, których nikt nie podał."""
    begin()
    x0, x1, y0, y1, h = -1.1, 7.45, 17.7, 25.7, H
    wall = wallpaper((0.165, 0.130, 0.120), (0.200, 0.160, 0.145))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, planks((0.170, 0.150, 0.125), .12, "z", .6), FLOOR("y"), CEIL("x"), (19.7, 21.7, 23.7), "x")
    rooms.door(S, 3.4, .98, 2.10)
    for u in (1.2, 5.2):
        tall_window(N, u, .85, 1.1, 2.1, (0.115, 0.095, 0.095), 54)
    # ------------- łóżko w północno-zachodnim kącie, zarośnięte
    M = at(.55, 25.35)
    moved(M, iron_bed, 1.6, .85); block(-.2, 23.4, 1.3, y1)
    rr, balls = random.Random(31), []
    for i in range(95):
        a, r = rr.uniform(0, 6.28), rr.random() ** .6
        balls.append((.55 + .62 * r * math.cos(a), 24.55 + .95 * r * math.sin(a), .42 + .34 * (1 - r) + rr.uniform(-.05, .08), rr.uniform(.12, .24)))
    for i in range(18):                # korzenie: po ścianach, po podłodze do drzwi i po suficie
        kind, far, q, turn = i % 4, rr.uniform(1.4, 5.8), 0.0, rr.uniform(-.03, .03)
        for k in range(44):
            t = k / 43
            turn = turn * .86 + rr.uniform(-.022, .022)
            q += turn
            if kind == 0:
                p = (.9 + far * .55 * t + q, 23.7 - far * 1.02 * t, .02)
            elif kind == 1:
                p = (x0 + .03, 24.6 - far * t, .5 + (i * .29) % 1.6 + (.2 + (i * .37) % 1.5) * t + q)
            elif kind == 2:
                p = (.9 + far * t, y1 - .03, .6 + (i * .23) % 1.2 + (.3 + (i * .41) % 1.4) * t + q)
            else:
                p = (.2 + far * t * .8, 25.2 - far * t * .6 + q, h - .03)
            balls.append((*p, (.10 + .05 * ((i * 7) % 3) / 2) * (1 - .72 * t)))
    for k in range(14):                # pień od łóżka pod sufit, w samym kącie
        balls.append((-.62 + .05 * math.sin(k), 25.3, .5 + k * .24, .26 - .05 * math.sin(k * .8)))
    growth(balls, .05, mat=dried())
    dry = flat((0.050, 0.026, 0.020), .8, .3, .3)
    veins(W, 18.0, 25.0, .6, 3.2, 26, 5, dry); veins(N, 7.2, 0, .8, 3.2, 26, 6, dry)
    growth([(.55 + .10 * math.cos(i), 24.95 + .08 * math.sin(i * 1.7), .80 + .02 * (i % 3), .11) for i in range(7)], .035)      # jedno miejsce na poduszce jest jeszcze żywe
    lamp((.55, 24.75, 1.15), (1.0, .22, .12), 5, .1)
    # ------------- szafka z lekarstwami i krzesło, na którym ktoś czuwał
    placed(1.75, y1, 0, cabinet, .70, .68, .42, None, 1); block(1.35, y1 - .46, 2.15, y1); oil_lamp(1.95, y1 - .26, .68, 34)
    glassy = ((0.030, 0.014, 0.006), (0.012, 0.03, 0.016), (0.030, 0.014, 0.006), (0.05, 0.05, 0.055))
    for i in range(8):
        bottle(1.48 + .075 * (i % 4), y1 - .34 + .15 * (i // 4), .68, glassy[i % 4], .15 + .03 * (i % 3))
    rooms.chair(2.55, 24.55, 118); block(2.30, 24.30, 2.80, 24.80)
    soft((2.53, 24.55, .47), (.36, .36, .04), cloth((0.10, 0.045, 0.045)), 118, .02)
    # ------------- biurko z dziennikiem choroby
    placed(x1 - .36, 21.9, -90, table_set, 1.35, .66, .74); block(x1 - .72, 21.15, x1, 22.65); rooms.chair(6.32, 21.9, 92); block(6.05, 21.65, 6.6, 22.15)
    for s in (-1, 1):                  # otwarty zeszyt
        box((x1 - .36, 21.9 + s * .085, .755), (.24, .165, .014), flat((0.50, 0.46, 0.36), .9, .15, .3), 0)
        for i in range(9):             # pismo matki, na prawej stronie urwane w połowie
            if s < 0 or i < 5:
                bx(x1 - .455 + i * .021, 21.9 + s * .085 - .065, .7692, x1 - .450 + i * .021, 21.9 + s * .085 + (.02 + .045 * ((i * 7) % 5) / 5), .7699, flat((0.03, 0.03, 0.05), .8))
    rod((x1 - .22, 22.12, .75), (x1 - .40, 22.20, .755), .004, flat((0.02, 0.02, 0.025), .3))
    oil_lamp(x1 - .20, 21.45, .74, 42)
    for i in range(5):
        paper(x1 - .5 + .07 * (i % 3), 22.35 + .05 * (i % 2), .742 + .003 * i, 20 * i)
    # ------------- zabawki ustawione równo, jak w sklepie
    wd = planks((0.170, 0.150, 0.125), .12, "x", .6)
    for z in (.35, .80, 1.25):
        bx(4.55, y0, z, 6.85, y0 + .34, z + .03, wd)
    for x in (4.55, 5.70, 6.85):
        bx(x - .02, y0, 0, x + .02, y0 + .34, 1.55, wd)
    block(4.5, y0, 6.9, y0 + .38)
    for i, (x, z, c) in enumerate(((4.85, .83, (0.155, 0.095, 0.045)), (5.35, .83, (0.20, 0.17, 0.12)), (6.05, .83, (0.10, 0.075, 0.055)), (6.5, .83, (0.17, 0.10, 0.06)))):
        moved(at(x, y0 + .17, 180, z), teddy, c, .9)
    for i in range(9):
        box((4.75 + i * .24, y0 + .15, 1.28 + .09), (.06, .18, .18 + .03 * (i % 3)), flat(((0.12, 0.03, 0.03), (0.04, 0.06, 0.09), (0.16, 0.13, 0.06))[i % 3], .7, .3, .5), 2 * (i % 3))
    for i in range(4):
        box((4.85 + i * .5, y0 + .17, .44), (.15, .15, .15), flat(((0.17, 0.045, 0.030), (0.06, 0.085, 0.12), (0.20, 0.145, 0.05), (0.075, 0.095, 0.05))[i], .7, .3, .6), 11 * i)
    houses.rug(3.7, 21.6, 2.5, 3.1, (0.085, 0.055, 0.065))
    # fotel na kółkach pod wschodnim oknem
    ch = metal((0.16, 0.16, 0.16), .3, .4)
    for s in (-1, 1):
        q = [(5.35 + .30 * s, 24.35 + .29 * math.cos(2 * math.pi * i / 24), .30 + .29 * math.sin(2 * math.pi * i / 24)) for i in range(25)]
        sweep(q, .025, .025, ch)
        for i in range(0, 24, 4):
            rod((5.35 + .30 * s, 24.35, .30), q[i], .004, ch, 5)
        sweep([(5.35 + .25 * s, 24.10, .62), (5.35 + .25 * s, 24.55, .62), (5.35 + .25 * s, 24.62, .98), (5.35 + .25 * s, 24.76, 1.0)], .02, .02, ch)
        rod((5.35 + .22 * s, 24.05, .45), (5.35 + .20 * s, 23.80, .10), .012, ch, 6)
    soft((5.35, 24.32, .46), (.46, .44, .06), cloth((0.05, 0.045, 0.055)), 0, .02); soft((5.35, 24.58, .76), (.46, .05, .52), cloth((0.05, 0.045, 0.055)), 0, .02); bx(5.15, 23.70, .09, 5.55, 23.86, .11, timber(DARK, "x"))
    soft((5.38, 24.30, .52), (.40, .36, .05), cloth((0.24, 0.10, 0.10)), 9, .02); block(4.98, 23.7, 5.72, 24.8)
    placed(x1, 24.35, -90, cabinet, 1.7, 2.0, .55, None, 2); block(x1 - .60, 23.45, x1, y1); placed(x1, 18.5, -90, cabinet, 1.35, .55, .50, None, 2); block(x1 - .55, y0, x1, 19.25)
    # rysunki na ścianie, coraz mniejsze i coraz ciemniejsze
    for i in range(11):
        u, z = 18.5 + i * .33, 1.45 + .18 * math.sin(i * 2.1)
        k = 1 - .055 * i
        E.box(u, u + .24 * k, 0, .004, z, z + .30 * k, flat((0.44 * k, 0.40 * k, 0.31 * k), .95, .15, .4))
        for j in range(3):
            E.box(u + .05 * k + .05 * j, u + .07 * k + .05 * j, .004, .006, z + .05, z + .13 + .03 * j, flat((0.10, 0.03, 0.03) if j == 1 else (0.03, 0.03, 0.05), .9))
    sconce(W, 19.5, 1.9, 26, False); sconce(S, 1.6, 1.9, 0, False)
    lamp((4.4, 20.2, 2.7), COLD, 26, .4)
    return room("willa_corki", (3.4, 18.7), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wcor_drzwi": cam((7.1, 25.1, 3.1), (2.7, 19.5, .4), 66, (x0, y0, x1, 21.3)),
        "wcor_lozko": cam((6.9, 18.3, 3.1), (1.6, 24.0, .5), 62, (x0, 21.3, x1, y1)),
    }, (0.022, 0.019, 0.019))


# -------------------------------------------------------- sypialnia rodziców ---
def rodzice():
    """Jedno szerokie łóżko, zaścielone z jednej strony, i drugie posłanie na podłodze, pod samymi drzwiami."""
    begin()
    x0, x1, y0, y1, h = 7.7, 16.3, 17.7, 25.7, H
    wall = wallpaper((0.055, 0.075, 0.062), (0.075, 0.098, 0.080))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("y"), CEIL("x"), (19.7, 21.7, 23.7), "x")
    rooms.door(S, 12.0, .98, 2.10)
    tall_window(N, 9.0, .85, 1.1, 2.1, (0.055, 0.020, 0.022), 50); tall_window(N, 15.0, .85, 1.1, 2.1, (0.055, 0.020, 0.022), 50)
    # ------------- łoże z wezgłowiem i baldachimem
    wd, dk = planks((0.11, 0.054, 0.027), .18, "x", .6), timber(DARK, "z")
    a, b, c, d = 11.05, 23.45, 12.95, y1 - .04
    bx(a, d - .08, .0, c, d, 1.45, wd); bx(a - .05, d - .10, 1.45, c + .05, d, 1.56, timber(DARK, "x")); bx(a, b, .16, c, b + .07, .62, wd)
    for x in (a, c):
        bx(x - .05, b, .22, x + .05, d, .40, timber(OAK, "y"))
        for y in (b + .03, d - .06):
            lathe((x, y, 0), [(.06, 0), (.06, .55), (.035, .62), (.05, .9), (.032, 1.5), (.045, 2.1), (.03, 2.3), (.055, 2.36), (0, 2.44)], dk, 12)
    for p, q in (((a, b + .03), (c, b + .03)), ((a, d - .06), (c, d - .06)), ((a, b + .03), (a, d - .06)), ((c, b + .03), (c, d - .06))):
        beam((*p, 2.28), (*q, 2.28), .05, dk)
    soft(((a + c) / 2, (b + d) / 2, .47), (c - a - .1, d - b - .14, .24), cloth((0.27, 0.25, 0.20)), 0, .06)
    soft((a + .48, (b + d) / 2 - .25, .62), (.88, 1.60, .07), cloth((0.075, 0.016, 0.018)), 1, .035); soft((a + .48, d - .42, .68), (.72, .44, .15), cloth((0.34, 0.32, 0.27)), 3, .06)      # jego strona: równa
    soft((c - .50, d - .42, .66), (.72, .44, .13), cloth((0.33, 0.31, 0.26)), -2, .06)      # jej strona: pusta, sama poduszka
    for s, x in ((-1, a), (1, c)):     # zasłony łoża
        for i in range(9):
            sweep([(x + s * .02, d - .10 - i * .05, 2.26), (x + s * (.03 + .02 * (i % 2)), d - .11 - i * .045, 1.2), (x + s * (.03 + .03 * ((i + 1) % 2)), d - .10 - i * .05, .12)], .045, .03, cloth((0.060, 0.014, 0.016)))
    block(a - .1, b - .05, c + .1, y1)
    # ------------- szafki nocne: w jego leży klucz
    placed(10.45, y1, 0, cabinet, .62, .66, .44, None, 1); block(10.1, y1 - .48, 10.8, y1); oil_lamp(10.45, y1 - .2, .66, 40)
    placed(13.55, y1, 0, cabinet, .62, .66, .44, None, 1); block(13.2, y1 - .48, 13.9, y1)
    lathe((13.5, y1 - .22, .66), [(.035, 0), (.04, .02), (.035, .10), (.036, .11)], pane(), 12); paper(13.65, y1 - .28, .662, 20, .12, .17)
    bx(10.28, y1 - .40, .662, 10.36, y1 - .28, .70, flat((0.02, 0.02, 0.02), .3))
    # ------------- posłanie na podłodze po wschodniej stronie, przy drzwiach
    soft((14.55, 18.75, .07), (1.95, .85, .14), cloth((0.28, 0.26, 0.22)), 2, .05); soft((14.35, 18.72, .18), (1.45, .84, .07), cloth((0.10, 0.045, 0.060)), 5, .035); soft((15.35, 18.80, .20), (.40, .58, .12), cloth((0.33, 0.31, 0.26)), 12, .05)
    block(13.5, 18.25, 15.6, 19.25)
    lathe((15.95, 18.5, 0), [(.05, 0), (.05, .02), (.012, .04), (.012, .10)], BRASS(), 12); lathe((15.95, 18.5, .10), [(.011, 0), (.010, .05)], flat((0.55, 0.50, 0.38), .5), 8)
    shoes(13.25, 18.15, 8)
    # ------------- ściana ojca: szafa, kołek z pasami, buty w rządku
    placed(x0, 20.6, 90, cabinet, 1.7, 2.1, .58, None, 2); block(x0, 19.7, x0 + .64, 21.5)
    W.box(22.0, 23.3, 0, .04, 1.62, 1.72, timber(DARK, "y"))
    for i in range(5):
        u = 22.12 + i * .265
        rod(W.p(u, .04, 1.67), W.p(u, .12, 1.69), .010, BRASS(), 8)
        if i != 2:                     # jeden hak jest pusty
            lth = flat(((0.045, 0.022, 0.012), (0.02, 0.016, 0.014), (0, 0, 0), (0.065, 0.035, 0.018), (0.035, 0.018, 0.012))[i], .5, .3, .4)
            for s in (-1, 1):
                sweep([W.p(u, .09, 1.69), W.p(u + s * .022, .06, 1.35), W.p(u + s * .028, .05, .78 + .06 * s)], .034, .006, lth)
            W.box(u + .005, u + .055, .045, .06, .80, .86, BRASS())
    for i in range(4):
        shoes(x0 + .24, 22.15 + i * .30, 90, (0.018, 0.012, 0.010))
    block(x0, 21.95, x0 + .42, 23.3)
    # ------------- jej toaletka: lustro zasłonięte chustą
    placed(x1 - .28, 21.9, -90, table_set, 1.25, .52, .76); block(x1 - .58, 21.2, x1, 22.6); rooms.chair(15.35, 21.9, 92); block(15.1, 21.65, 15.6, 22.15)
    E.box(21.5, 22.3, .03, .08, .80, 1.75, timber(DARK, "y"))
    soft((x1 - .10, 21.9, 1.32), (.07, .92, .98), cloth((0.16, 0.145, 0.12)), 0, .03)
    for i, r in enumerate((.022, .03, .018, .026)):
        lathe((x1 - .28 - .05 * (i % 2), 21.45 + i * .24, .76), [(r, 0), (r * 1.2, .04), (r * .5, .07), (r * .6, .11), (0, .12)], flat((0.10 + .05 * i, 0.08, 0.10), .1, .1, .2), 12)
    moved(at(x0 + .36, 18.95, 90), travel_trunk, (0.060, 0.045, 0.040)); block(x0, y0, x0 + .75, 19.65); placed(x1, 24.8, -90, cabinet, 1.7, .82, .46, None, 2); block(x1 - .52, 23.85, x1, y1)
    lathe((x1 - .24, 24.95, .82), [(.10, 0), (.16, .07), (.17, .08), (.14, .05), (0, .03)], flat((0.30, 0.29, 0.26), .25, .1, .2), 20)
    placed(9.0, y0, 180, cabinet, 1.5, .95, .48, None, 3); block(8.2, y0, 9.8, y0 + .52)
    frame(S, 9.0, 1.45, .7, .55, flat((0.10, 0.085, 0.06), .6, .4, .9)); frame(W, 24.5, 1.5, .6, .8, flat((0.07, 0.055, 0.04), .6, .4, .9))
    houses.rug(12.0, 21.2, 2.8, 3.4, (0.055, 0.020, 0.024))
    blood(10.1, 22.5, .42, 5); smear((10.1, 22.4), (11.7, 19.4), .26, 6)
    sconce(E, 24.3, 1.9, 22, False); sconce(S, 14.5, 1.9, 24, False); sconce(W, 19.0, 1.9, 0, False)
    lamp((12.4, 20.6, 2.9), COLD, 20, .4)
    return room("willa_rodzice", (12.0, 18.7), (x0 - .4, y0 - .4, x1 + .4, y1 + .4), {
        "wrod_drzwi": cam((8.1, 25.1, 3.1), (13.4, 19.3, .4), 62, (x0, y0, x1, 21.4)),
        "wrod_loze": cam((15.9, 18.1, 3.1), (11.2, 23.8, .5), 62, (x0, 21.4, x1, y1)),
    }, (0.020, 0.021, 0.020))


# --------------------------------------------------------- garderoba matki ---
GLASS = (10.35, 12.25, .10, 2.45)      # lustro w południowej ścianie: od, do, dół, góra


def garderoba():
    """Rzędy sukien i lustro w pełnej wysokości. Lustro to dziura w ścianie, za którą stoi odwrócony pokój, więc odbija też to, co się rusza."""
    begin()
    x0, x1, y0, y1, h = 5.25, 17.3, 0.0, 14.8, H
    u0, u1, z0, z1 = GLASS
    wall = wallpaper((0.120, 0.085, 0.095), (0.150, 0.108, 0.118))
    N, S, W, E = box_room(x0, x1, y0, y1, h, wall, WAINS(), FLOOR("y"), CEIL("x"), [2.1 * k for k in range(1, 7)], "x", {"S": [(u0, u1, z1, 0)]})
    rooms.door(N, 10.8, .98, 2.10)
    for u in (4.0, 8.5):
        tall_window(E, u, .85, 1.2, 2.2, (0.095, 0.060, 0.070), 60)
    rail(5.7, 9.3, 11.4, 1); block(5.6, 11.1, 9.4, 11.7); rail(5.7, 9.3, 8.6, 2); block(5.6, 8.3, 9.4, 8.9); rail(5.7, 9.3, 5.8, 3, [(7.2, 7.75)]); block(5.6, 5.5, 9.4, 6.1)
    rail(13.6, 16.8, 11.4, 4); block(13.5, 11.1, 16.9, 11.7); rail(13.2, 16.0, 6.3, 5); block(13.1, 6.0, 16.1, 6.6)
    moved(at(7.45, 5.45, 12), travel_trunk, (0.075, 0.030, 0.026)); block(6.9, 5.1, 8.0, 5.8)          # spakowana torba, schowana za suknią
    moved(at(16.6, 10.35, 120), mannequin, (0.27, 0.22, 0.16), (0.30, 0.285, 0.25)); block(16.15, 9.9, x1, 11.1)
    placed(x0, 2.6, 90, cabinet, 1.9, 2.1, .6, None, 2); block(x0, 1.6, x0 + .66, 3.6)
    placed(15.6, y0, 180, cabinet, 1.4, .95, .48, None, 3); block(14.85, y0, 16.35, y0 + .52); oil_lamp(15.2, .24, .95, 42)
    lathe((15.95, .24, .95), [(.05, 0), (.075, .05), (.06, .14), (.035, .19), (.05, .23)], flat((0.15, 0.12, 0.13), .3, .2, .4), 16)
    for i in range(7):
        shoes(6.2 + i * .42, y1 - .30, 180 + 4 * (i % 3), ((0.05, 0.022, 0.018), (0.02, 0.018, 0.02), (0.10, 0.085, 0.07))[i % 3])
    block(5.9, y1 - .5, 9.2, y1)
    soft((11.3, 5.0, .22), (1.15, .62, .30), cloth((0.095, 0.035, 0.042)), 0, .08)                       # pufa przed lustrem
    for sx in (-.45, .45):
        for sy in (-.22, .22):
            lathe((11.3 + sx, 5.0 + sy, 0), [(.02, 0), (.03, .08)], BRASS(), 8)
    block(10.7, 4.65, 11.9, 5.35)
    houses.rug(11.3, 3.0, 2.9, 2.4, (0.070, 0.026, 0.032)); houses.rug(11.3, 9.4, 2.2, 5.4, (0.070, 0.026, 0.032))
    sconce(N, 12.6, 1.9, 24, False); sconce(W, 10.0, 1.9, 24, False); sconce(W, 7.2, 1.9, 0, False); sconce(E, 1.6, 1.9, 24, False)
    lamp((11.3, 8.6, 3.0), LAMP, 34, .2); lamp((11.3, 2.4, 3.0), LAMP, 60, .2); sconce(S, 9.6, 1.75, 22, False); sconce(S, 13.0, 1.75, 22, False)
    veins(N, 13.5, 9.0, 1.8, 3.2, 8, 12, flat((0.050, 0.026, 0.020), .8, .3, .3))
    # ------------- druga strona lustra
    bpy.context.view_layer.update()
    M, lit = Matrix.Scale(-1, 4, (0, 1, 0)), list(kit.LIGHTS)
    for o in list(bpy.data.objects):
        if o.type in ("MESH", "CURVE", "LIGHT") and not (o.type == "MESH" and max((o.matrix_world @ Vector(c)).y for c in o.bound_box) < .06):       # bez samej ściany z lustrem
            c = o.copy()
            bpy.context.scene.collection.objects.link(c)
            c.matrix_world = M @ o.matrix_world
    for l in lit:
        if l["pos"][1] < 9:
            kit.LIGHTS.append(dict(l, pos=[l["pos"][0], -l["pos"][1], l["pos"][2]]))
    gold = flat((0.24, 0.16, 0.05), .4, .3, .6)
    bx(u0 - .14, -.05, 0, u1 + .14, .07, z0, gold); bx(u0 - .20, -.05, z1, u1 + .20, .08, z1 + .16, gold)
    for s, u in ((-1, u0), (1, u1)):
        bx(min(u, u + s * .14), -.05, 0, max(u, u + s * .14), .07, z1, gold)
    lathe(((u0 + u1) / 2, .02, z1 + .10), [(.0, 0), (.16, .02), (.22, .10), (.10, .22), (0, .30)], gold, 16)
    rr = random.Random(4)
    for i in range(26):                # czarne plamy na brzegach szkła
        side_, t = rr.random(), rr.random()
        x, z = (u0 + rr.uniform(0, .12) if side_ < .4 else u1 - rr.uniform(0, .12), z0 + t * (z1 - z0)) if side_ < .8 else (u0 + t * (u1 - u0), z1 - rr.uniform(0, .10))
        r = rr.uniform(.008, .034)
        lathe((x, -.006, z), [(r, 0), (r * .8, .001), (0, .002)], flat((0.014, 0.012, 0.010), .8), 9, (0, 1, 0))
    block(u0 - .2, -.3, u1 + .2, .12)
    return room("willa_garderoba", (10.8, 13.8), (x0 - .4, y0 - .5, x1 + .4, y1 + .4), {
        "wgar_drzwi": cam((16.9, 14.4, 3.2), (9.6, 10.6, .2), 62, (x0, 10.0, 12.6, y1)),
        "wgar_srodek": cam((16.9, 10.0, 3.2), (9.6, 5.5, .2), 66, (x0, 5.4, 12.6, 10.0), (9.0, 3.9, 13.2, 5.4)),
        "wgar_szafy": cam((12.0, 14.4, 3.2), (15.8, 12.2, .2), 66, (12.6, 11.5, x1, y1)),
        "wgar_wschod": cam((12.7, 10.9, 3.2), (15.6, 7.4, .2), 66, (12.6, 5.4, 13.2, 11.5), (13.2, 5.2, x1, 11.5)),
        "wgar_lustro": cam((12.9, 5.7, 2.75), (11.1, .2, 1.0), 62, (9.0, y0, 13.2, 3.9)),
        "wgar_szafa": cam((9.9, .5, 3.2), (6.7, 4.0, .3), 66, (x0, y0, 9.0, 5.4)),
        "wgar_komoda": cam((13.3, .35, 3.2), (15.9, 3.7, .2), 68, (13.2, y0, x1, 5.2)),
    }, (0.022, 0.018, 0.019))


ROOMS = {"willa_wschod": wschod, "willa_corki": corki, "willa_rodzice": rodzice, "willa_garderoba": garderoba}
