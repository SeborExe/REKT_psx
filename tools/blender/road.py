"""Droga do klucza do willi: dom gospodyni (8), dom doktora (4), szopa przy stodole (13) i jaskinia pod basenem.

Zasady jak w houses.py. Jaskinia to jedna siatka z funkcji odległości: air() mówi, gdzie jest powietrze, a sculpt.skin() robi z tego skałę.
"""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import houses
import kit
import rooms
import sculpt
from cellars import puddle, tagged, wall
from crypt_room import cave_rock, chunk, spike
from houses import (Shell, block, blood, boards, bottle, cabinet, cam, chair_down, garment, hanging_lamp, jar, old_floor, paper, placed, plate, rug, shelf, smear, sofa, table_set, tin, tall_clock, wardrobe, warped)
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, material, mesh, metal, planks, rod, sweep, text, timber
from rooms import BRASS, DARK, LAMP, OAK, PINE, cloth, curtain, frame, oil_lamp, soft, wallpaper
from town import doorway, flight, hall_bench, shifted

PAGE = (0.50, 0.46, 0.35)
WHITE = lambda: flat((0.60, 0.59, 0.53), .24, .12, .2)
CHROME = lambda: metal((0.42, 0.29, 0.09), .70, .28)
STEEL = lambda: metal((0.30, 0.30, 0.295), .5, .34)


def drawer_spill(x, y, seed, n=6):
    for i in range(n):
        r = random.Random(seed * 31 + i)
        paper(x + r.uniform(-.5, .5), y + r.uniform(-.4, .4), .012 + .001 * i, r.uniform(0, 180))


# --------------------------------------------------------------------- 8 ---
def bathtub(L=1.55, W=.72):
    """Wanna na lwich łapach, dłuższym bokiem wzdłuż x, przy ścianie od północy. Na dnie rdzawa woda."""
    wh, n = WHITE(), 40
    v, f = [], []
    rings = ((.30, .16), (.42, .20), (.47, .34), (.50, .58), (.53, .60), (.51, .61), (.46, .57), (.42, .36), (.36, .24), (.0, .22))
    for k, z in rings:
        for i in range(n):
            a = 2 * math.pi * i / n
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 2.6 + abs(s) ** 2.6) ** (-1 / 2.6)
            v.append((c * q * k * L, -W / 2 - .04 + s * q * k * W, z + .05 * (max(0, -c) ** 3 if z > .5 else 0)))
    for j in range(len(rings) - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    mesh(v, f, wh, "wanna", True)
    lathe((0, -W / 2 - .04, 0), [(.30, .30), (0, .30)], flat((0.10, 0.040, 0.022), .06, .05, .2), 28).scale = (1.9, .9, 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lathe((sx * L * .33, -W / 2 - .04 + sy * W * .27, 0), [(.045, 0), (.03, .06), (.05, .18)], IRON(), 10)
    for s in (-1, 1):
        rod((-L / 2 - .02, -W / 2 - .04 + s * .09, .0), (-L / 2 - .02, -W / 2 - .04 + s * .09, .80), .013, CHROME())
    rod((-L / 2 - .02, -W / 2 - .13, .80), (-L / 2 - .02, -W / 2 + .05, .80), .015, CHROME()); rod((-L / 2 - .02, -W / 2 - .04, .80), (-L / 2 + .16, -W / 2 - .04, .78), .015, CHROME())


def apron(f, u, z):
    """Fartuch gospodyni na kołku: kieszeń z przodu odstaje, bo coś w niej leży."""
    f.box(u - .22, u + .22, 0, .03, z, z + .07, timber(OAK, "x"))
    for s in (-.15, .15):
        f.beam(u + s, z + .02, u + s, z + .03, .02, BRASS(), .09)
    curtain(f, u - .26, u - .03, z - 1.02, z + .02, cloth((0.34, 0.325, 0.29)), 3, .10)
    f.box(u - .23, u - .06, .12, .155, z - .62, z - .44, cloth((0.30, 0.285, 0.25)))
    curtain(f, u + .08, u + .24, z - .70, z + .02, cloth((0.17, 0.045, 0.035)), 2, .08)


def gospodyni():
    """Dom gospodyni (8): salon, za barkiem kuchnia, w głębi łazienka. Czysto i skromnie, a wszystko spakowane do wyjazdu, do którego nie doszło."""
    x0, x1, y0, y1, h = -4.8, 4.8, -3.4, 3.4, 2.6
    xi, bx0, by0 = 1.25, 2.05, .55  # kuchnia zaczyna się za xi, łazienka to róg od (bx0, by0)
    pap = wallpaper((0.120, 0.145, 0.120), (0.155, 0.175, 0.140))
    s = Shell(x0, x1, y0, y1, h, pap, old_floor((0.120, 0.080, 0.048), .18), planks((0.155, 0.140, 0.105), .14, "z", .5), beams=(-3.0, -.9), top=.90)
    tiles = kit.plaster((0.26, 0.275, 0.255), (0.13, 0.115, 0.080), .55)
    wall(bx0, by0, bx0 + .12, y1, h, pap, [(1.05, 2.05, 2.05)]); doorway(1.05, 2.05, bx0 + .06, .10, 2.05, "y")
    wall(bx0 + .12, by0, x1, by0 + .12, h, pap, [])
    rooms.door(s.S, -.08)
    # --- salon: kanapa, na której ktoś spał w ubraniu, walizka i zegar, który dawno stanął
    rug(-2.35, .95, 2.9, 1.9, (0.060, 0.075, 0.050))
    placed(-2.75, y1, 0, sofa); block(-3.80, y1 - .95, -1.70, y1)
    soft((-3.35, y1 - .48, .50), (.52, .40, .15), cloth((0.38, 0.36, 0.30)), 12, .06)
    rooms.sheet(-3.0, y1 - 1.02, -1.75, y1 - .22, lambda x, y: .56 + .04 * abs(math.sin(x * 8 + y * 3)) - 1.6 * max(0, (y1 - .88) - y), rooms.plaid((0.05, 0.075, 0.06), (0.16, 0.13, 0.075), (0.25, 0.20, 0.10), .22), 6, .04, 40, .02)
    placed(-2.45, 1.15, 5, table_set, 1.10, .62, .48); block(-3.02, .82, -1.88, 1.48)
    lathe((-2.70, 1.20, .48), [(.032, 0), (.040, .075), (.036, .075), (.03, .01)], WHITE(), 14); lathe((-2.70, 1.20, .48), [(.075, 0), (.08, .008), (0, .006)], WHITE(), 18)
    rooms.candle(-2.15, 1.25, .48, .06, 10)
    placed(-4.05, .85, 62, rooms.armchair, 0, 0, 0); block(-4.50, .40, -3.60, 1.30)
    placed(-.35, y1, 0, tall_clock); block(-.68, y1 - .40, -.02, y1)
    placed(1.00, y1, 0, lambda: rooms.bookcase(-.52, .52, 0, 1.85, .32, 17, .55)); block(.44, y1 - .38, 1.56, y1)
    # biurko pod zachodnim oknem: tu pisała list
    dx, dy = x0 + .40, -1.35
    placed(dx, dy, 90, table_set, 1.30, .66, .76); block(x0, dy - .70, x0 + .78, dy + .70)
    oil_lamp(x0 + .22, dy + .46, .76, 34); lathe((x0 + .30, dy - .34, .76), [(.030, 0), (.032, .035), (.016, .045), (.018, .055)], kit.glass(), 12)
    for i, (a, b, q) in enumerate(((.42, -.42, 14), (.24, .22, -20), (.52, .32, 35))):
        paper(x0 + a, dy + b, .761 + .001 * i, q)
    rooms.chair(x0 + 1.12, dy + .10, -84); block(x0 + .88, dy - .15, x0 + 1.36, dy + .35)
    rooms.window(s.W, .60, 1.0, .90, 1.10, (0.17, 0.155, 0.115)); lamp((x0 + .40, .60, 1.6), COLD, 9, .3)
    rooms.window(s.S, -2.90, 1.0, .95, 1.10, (0.17, 0.155, 0.115)); lamp((-2.90, y0 + .40, 1.6), COLD, 10, .3)
    # walizki przy drzwiach, płaszcz i kapelusz: miała wyjść rano
    rooms.suitcase((-1.42, y0 + .30, .26), (.70, .22, .48), (0.105, 0.058, 0.032), 4); rooms.suitcase((-1.60, y0 + .60, .17), (.52, .36, .17), (0.060, 0.050, 0.045), -18); block(-1.85, y0, -1.02, y0 + .78)
    s.S.box(.62, 1.10, 0, .04, 1.62, 1.72, timber(OAK, "x")); curtain(s.S, .66, 1.04, .55, 1.66, cloth((0.055, 0.050, 0.058)), 4, .13)
    frame(s.W, -2.55, 1.35, .34, .44, flat((0.26, 0.21, 0.14), .6, .3, .8)); frame(s.N, -3.25, 1.45, .50, .38, flat((0.20, 0.19, 0.14), .6, .3, .8)); frame(s.N, -2.40, 1.50, .32, .42, flat((0.24, 0.19, 0.13), .6, .3, .8))
    # radio na szafce
    placed(x0, 2.65, 90, cabinet, .95, .80, .42, None, 2); block(x0, 2.12, x0 + .48, 3.18)
    box((x0 + .23, 2.65, .80), (.26, .52, .34), timber((0.13, 0.058, 0.028), "y"), 0); Face("E", x0 + .36).box(2.44, 2.72, 0, .006, .86, 1.08, cloth((0.24, 0.19, 0.11)))
    for u in (2.78, 2.86):
        lathe((x0 + .36, u, .88), [(.020, 0), (.018, .02)], BRASS(), 10, (1, 0, 0))
    hanging_lamp(-2.35, 1.45, 1.98, h, 34)  # nie na linii między kamerą a drzwiami
    # --- barek między salonem a kuchnią
    wd = timber((0.115, 0.068, 0.036), "y")
    bx(xi - .02, y0 + .02, 0, xi + .34, -1.35, 1.02, planks((0.150, 0.130, 0.095), .14, "z", .5)); bx(xi - .10, y0, 1.02, xi + .44, -1.28, 1.08, wd); block(xi - .10, y0, xi + .44, -1.28)
    lathe((xi + .10, -1.62, 1.08), [(.032, 0), (.036, .08), (.034, .08), (.028, .01)], kit.glass(), 14); lathe((xi + .16, -2.72, 1.08), [(.13, 0), (.17, .06), (.16, .06), (.10, .01)], flat((0.36, 0.34, 0.29), .35, .1, .3), 18)
    for i in range(4):
        soft((xi + .12 + .05 * (i % 2), -2.78 + .05 * i, 1.10 + .03 * (i % 2)), (.085, .085, .075), flat((0.10, 0.085, 0.030), .5), 20 * i, .035)
    # --- kuchnia: piec, zlew pod ścianą, kredens i stół
    shifted(Matrix.Translation((x1 - .62, -2.68, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z"), rooms.stove, 0, 0); block(x1 - 1.10, y0, x1, -2.05)
    placed(x1, -1.05, -90, cabinet, 1.45, .86, .52, None, 3); block(x1 - .58, -1.80, x1, -.30)
    lathe((x1 - .28, -1.35, .86), [(.18, 0), (.21, .10), (.22, .10), (.19, .01)], metal((0.24, 0.235, 0.22), .55, .4), 18); rod((x1 - .02, -1.35, 1.22), (x1 - .26, -1.35, 1.22), .014, IRON()); rod((x1 - .26, -1.35, 1.23), (x1 - .26, -1.35, 1.14), .012, IRON())
    placed(x1, -1.05, -90, lambda: shelf(1.4, 1.55, .22, timber(OAK, "x")))
    for i in range(5):
        (jar if i % 2 else tin)(x1 - .11, -1.62 + i * .27, 1.58, .048, .11 + .03 * (i % 2), kit.salt() if i == 1 else ((0.25, 0.05, 0.03), flat((0.18, 0.09, 0.03), .6), (0.06, 0.10, 0.08), flat((0.20, 0.12, 0.05), .6), (0.30, 0.26, 0.16))[i])
    plate(x1 - .30, -.62, .86, .12); plate(x1 - .30, -.62, .872, .115); oil_lamp(x1 - .24, -.42, .86, 13)
    placed(3.05, by0, 0, cabinet, 1.35, .90, .46, None, 3); block(2.34, by0 - .52, 3.76, by0)
    placed(3.05, by0, 0, lambda: shelf(1.30, 1.52, .22, timber(OAK, "x")))
    for i in range(4):
        plate(2.62 + .28 * i, by0 - .12, 1.55, .10)
    box((2.75, by0 - .25, .90), (.30, .20, .02), timber(OAK, "x"), 8); lathe((3.35, by0 - .24, .90), [(.10, 0), (.13, .12), (.12, .16), (.05, .17), (.02, .20)], flat((0.10, 0.13, 0.15), .3), 18)
    hanging_lamp(3.45, -.62, 1.98, h, 30)
    garment(3.0, -2.55, 60, (0.30, 0.285, 0.25), 3, .8)
    # --- łazienka: wanna, umywalka, fartuch na kołku
    for f, a, b in ((s.N, bx0 + .12, x1), (s.E, by0 + .12, y1), (Face("E", bx0 + .12), by0 + .12, 1.0), (Face("E", bx0 + .12), 2.1, y1), (Face("N", by0 + .12), bx0 + .12, x1)):
        f.box(a, b, 0, .024, 0, 1.45, tiles); f.box(a, b, 0, .036, 1.43, 1.48, flat((0.055, 0.075, 0.070), .4))
    bx(bx0 + .12, by0 + .12, 0, x1, y1, .010, kit.stone((0.20, 0.205, 0.195), .32, False))
    placed(3.75, y1, 0, bathtub); block(2.85, y1 - .86, x1, y1)
    rooms.washbasin(x1, 1.45); block(x1 - .56, 1.14, x1, 1.76)
    apron(Face("N", by0 + .12), 3.05, 1.72)
    placed(2.60, by0 + .12, 180, cabinet, .55, .72, .32, None, 1); block(2.30, by0, 2.90, by0 + .48)
    soft((2.60, by0 + .28, .72), (.36, .22, .09), cloth((0.36, 0.34, 0.30)), 6, .04)
    puddle(3.25, 2.05, .42, 7, (0.030, 0.012, 0.008)); hanging_lamp(3.35, 1.75, 2.02, h, 24)
    blood(.15, -.85, .30, 6); smear((.15, -.85), (-.05, -2.6), .26, 5)
    warped(((-1.2, -.6, 1.0, 6, 1.2), (.5, .9, .9, 88, 1.2)))
    drawer_spill(-3.3, -1.9, 4, 5)
    return dict(offset=(420, -220, 0), map=(640, 558), ambient=(0.023, 0.021, 0.018), fire=False, solid=list(houses.SOLID), start=(-.08, -2.55), occluders=[
        (bx0, by0, bx0 + .12, 1.05), (bx0, 2.05, bx0 + .12, y1), (bx0 + .12, by0, x1, by0 + .12)], cameras={
        # każde ujęcie patrzy z przeciwnego końca: widać Marka, to, co ma przed sobą, i wszystkie wyjścia. Pilnuje tego rooms.py --kadry
        "gosp_salon": cam((-4.50, 2.00, 2.42), (-.90, -2.05, .40), 66, (x0, y0, xi, -.35)),
        "gosp_kanapa": cam((-4.50, -3.10, 2.42), (-.55, 1.60, .55), 60, (x0, -.35, bx0 + .06, y1)),
        "gosp_kuchnia": dict(cam((4.50, -3.15, 2.44), (1.95, -.80, .50), 64, (xi, y0, x1, -.35), (bx0 + .06, -.35, x1, by0)), przez=("rura",)),
        "gosp_lazienka": cam((4.60, 3.20, 2.42), (3.05, 1.50, .45), 66, (bx0 + .06, by0 + .06, x1, y1))})


# --------------------------------------------------------------------- 4 ---
def couch():
    """Leżanka do badań, dłuższym bokiem wzdłuż x, środek w (0, 0). Skóra jest pęknięta, prześcieradło całe we krwi."""
    st, le = STEEL(), cloth((0.050, 0.030, 0.022), .5)
    for x in (-.80, .80):
        for y in (-.28, .28):
            rod((x, y, 0), (x, y, .62), .018, st, 8)
        rod((x, -.28, .18), (x, .28, .18), .012, st, 8)
    for y in (-.28, .28):
        rod((-.80, y, .18), (.80, y, .18), .012, st, 8)
    soft((.16, 0, .62), (1.50, .66, .12), le, 0, .04); soft((-.78, 0, .70), (.48, .64, .11), le, 0, .04, 0, 24)
    rooms.sheet(-.35, -.42, .72, .40, lambda x, y: .752 + .010 * abs(math.sin(x * 9 + y * 6)) - 2.6 * max(0, abs(y) - .33), cloth((0.40, 0.375, 0.33)), 9, .02, 34, .012)
    before = set(bpy.data.objects)
    blood(.15, -.05, .26, 12, .772)
    for o in set(bpy.data.objects) - before:
        o.name = "plama"


def eye_chart(f, u, z):
    f.box(u - .20, u + .20, 0, .010, z, z + .72, flat((0.50, 0.475, 0.39), .8, .1, .3))
    ink = flat((0.015, 0.015, 0.015), .8)
    for row, (line, size) in enumerate((("E", .15), ("FP", .105), ("TOZ", .080), ("LPED", .062), ("PECFD", .048))):
        w = size * 1.15
        for i, c in enumerate(line):
            text(c, f.p(u + (i - (len(line) - 1) / 2) * w * (-1 if f.side in "NW" else 1), .012, z + .56 - (.0, .15, .275, .375, .455)[row]), size, ink, f.side, True, .001)


def glass_case(L=1.15, h=1.75):
    """Przeszklona szafa na leki, prawie pusta. Przodem na południe."""
    wh = flat((0.36, 0.36, 0.32), .45, .3, .5)
    bx(-L / 2, -.03, .08, L / 2, 0, h, wh); bx(-L / 2, -.40, .08, L / 2, 0, .62, wh); bx(-L / 2 - .02, -.42, h, L / 2 + .02, 0, h + .05, wh); bx(-L / 2 + .03, -.36, 0, L / 2 - .03, -.03, .08, IRON())
    for x in (-L / 2, 0, L / 2):
        bx(x - .02, -.40, .62, x + .02, -.36, h, wh)
    for s in (-1, 1):
        bx(s * L / 2, -.40, .62, s * (L / 2 - .025), 0, h, wh)
        lathe((s * .06, -.405, .38), [(.010, 0), (.018, .014), (.010, .026)], CHROME(), 8, (0, -1, 0))
    for z in (.98, 1.34):
        bx(-L / 2 + .03, -.36, z, L / 2 - .03, -.03, z + .015, kit.glass())
    rr = random.Random(3)
    for z in (.62, .995, 1.355):
        for i in range(5):
            if rr.random() < .62:
                x, y = -L / 2 + .14 + i * .22, rr.uniform(-.28, -.12)
                if rr.random() < .5:
                    bottle(x, y, z, ((0.05, 0.022, 0.01), (0.012, 0.03, 0.016), (0.02, 0.03, 0.05))[i % 3], rr.uniform(.13, .20))
                else:
                    tin(x, y, z, .035, rr.uniform(.05, .09), ((0.30, 0.28, 0.22), (0.25, 0.05, 0.03))[i % 2])


def doktor():
    """Dom doktora (4), parter: od północy poczekalnia ze schodami na piętro, od południa gabinet z drzwiami do ogrodu."""
    x0, x1, y0, y1, h, yi = -4.6, 4.6, -5.8, 5.8, 2.75, .55
    lime = kit.plaster((0.215, 0.225, 0.205), (0.110, 0.090, 0.062), .62)
    wains = planks((0.085, 0.052, 0.031), .15, "z", .5)
    s = Shell(x0, x1, y0, y1, h, lime, old_floor((0.165, 0.118, 0.078), .20), wains, None, (), .98)
    # schody pod wschodnią ścianą: wchodzi się nimi na południe, więc w suficie jest otwór
    n, run, up, sx = 11, .265, .262, x1 - 1.04
    ya = 4.55
    oy1, oy0 = ya - 3.2 * run, ya - n * run
    cl, bm = planks((0.10, 0.063, 0.036), .2, "x"), timber((0.095, 0.056, 0.031), "y")
    bx(x0 - .25, y0 - .25, h, sx, y1 + .25, h + .1, cl); bx(sx, y0 - .25, h, x1 + .25, oy0, h + .1, cl); bx(sx, oy1, h, x1 + .25, y1 + .25, h + .1, cl)
    for x in (-2.9, -.7, 1.5):
        bx(x - .08, y0, h - .17, x + .08, y1, h, bm)
    shaft = planks((0.090, 0.060, 0.036), .22, "y", .7)
    bx(x1, oy0 - 1, h + .2, x1 + .2, oy1, 4.95, shaft); bx(sx - .1, oy0 - 1, h + .1, sx, oy1, 4.95, shaft); bx(sx, oy1, h + .1, x1, oy1 + .1, 4.95, shaft); bx(sx, oy0 - 1, 4.95, x1, oy1, 5.05, shaft); bx(sx, oy0 - 1.1, h + .1, x1, oy0 - 1, 4.95, shaft)
    shifted(Matrix.Translation((sx, ya, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z"), flight, n, run, up, x1 - sx); block(sx - .10, oy0 - .04, x1, ya - .10)
    lamp((sx + .5, 2.4, 3.9), LAMP, 9, .2)
    pl = lime
    wall(x0, yi, x1, yi + .12, h, pl, [(-2.75, -1.65, 2.08)]); doorway(-2.75, -1.65, yi + .06, .10, 2.08)
    for f in (Face("S", yi), Face("N", yi + .12)):
        for a, b in ((x0, -2.83), (-1.57, x1)):
            f.box(a, b, 0, .02, 0, .98, wains); f.box(a, b, 0, .045, .96, 1.02, timber(DARK, "x"))
    # --- poczekalnia: ławy, wieszak, stolik z gazetami, biurko, przy którym zapisywano pacjentów
    rooms.door(s.N, -2.08)
    placed(x0, 3.55, 90, lambda: hall_bench(2.0)); block(x0, 2.50, x0 + .50, 4.60)
    placed(-.25, yi + .12, 180, lambda: hall_bench(1.7)); block(-1.15, yi, .65, yi + .62)
    placed(-3.05, 2.35, 3, table_set, .80, .52, .46); block(-3.48, 2.06, -2.62, 2.64)
    for i in range(4):
        paper(-3.08 + .05 * i, 2.35 + .03 * (i % 2), .461 + .002 * i, 12 * i - 18, .20, .28)
    placed(.90, 4.55, 0, table_set, 1.45, .68, .77); block(.12, 4.18, 1.68, 4.92)
    box((.62, 4.60, .77), (.34, .24, .05), flat((0.09, 0.022, 0.018), .7), 6); oil_lamp(1.42, 4.68, .77, 34); paper(1.02, 4.42, .771, -8); paper(1.06, 4.46, .773, 14)
    lathe((.28, 4.45, .77), [(.045, 0), (.05, .01), (.035, .04), (.006, .055)], BRASS(), 16)  # dzwonek
    rooms.chair(.95, 5.22, 4); block(.70, 4.98, 1.20, 5.48)
    s.N.box(-.95, -.05, 0, .04, 1.62, 1.72, timber(OAK, "x")); curtain(s.N, -.88, -.52, .60, 1.66, cloth((0.050, 0.055, 0.045)), 4, .13); lathe((-.22, y1 - .14, 1.70), [(.15, 0), (.13, .012), (.125, .05), (.09, .11), (.03, .14)], flat((0.030, 0.026, 0.024), .8), 16)
    rug(-1.35, 3.05, 1.5, 2.6, (0.055, 0.040, 0.030)); hanging_lamp(-1.05, 4.15, 2.08, h, 44)  # obok linii między kamerami a schodami
    frame(s.W, 1.65, 1.45, .42, .56, flat((0.20, 0.19, 0.14), .6, .3, .8)); frame(Face("N", yi + .12), -.65, 1.50, .52, .40, flat((0.24, 0.19, 0.13), .6, .3, .8)); frame(Face("N", yi + .12), .25, 1.45, .32, .42, flat((0.26, 0.21, 0.14), .6, .3, .8))
    boards(s.W, 3.55, 1.05, .95, 1.10, 5); lamp((x0 + .34, 3.55, 1.6), COLD, 6, .3)
    placed(2.72, y1, 0, cabinet, .95, .92, .44, None, 2); block(2.20, y1 - .5, 3.24, y1); tall = lathe((2.72, y1 - .22, .92), [(.07, 0), (.10, .10), (.08, .22), (.05, .26), (.07, .30)], flat((0.10, 0.13, 0.15), .3), 16); tall.name = "wazon"; oil_lamp(3.06, y1 - .24, .92, 26)  # oświetla pierwszy stopień schodów
    # --- gabinet: biurko z kartoteką, leżanka, szafa z lekami, umywalka i drzwi do ogrodu
    I = Face("S", yi)
    dx, dy = 2.55, -.95
    placed(dx, dy, 0, table_set, 1.75, .85, .78); block(dx - .95, dy - .50, dx + .95, dy + .50)
    bx(dx - .55, dy - .30, .782, dx + .40, dy + .24, .787, flat((0.022, 0.030, 0.050), .8, .2, .3))
    shifted(Matrix.Translation((dx - .06, dy - .04, .788)) @ Matrix.Rotation(math.radians(5), 4, "Z"), lambda: (box((0, 0, 0), (.44, .31, .010), flat((0.20, 0.14, 0.075), .8)), box((-.105, 0, .010), (.20, .28, .006), flat(PAGE, .9, .1, .25)), box((.105, 0, .010), (.20, .28, .006), flat(PAGE, .9, .1, .25))))
    oil_lamp(dx + .68, dy + .20, .78, 40)
    box((dx - .68, dy + .16, .78), (.24, .34, .18), timber(OAK, "y"), 4)
    for i in range(9):  # karty w skrzynce
        box((dx - .68, dy + .03 + .03 * i, .80), (.20, .004, .20 + .02 * (i % 3 == 1)), flat(PAGE, .9, .1, .25), 4)
    rooms.chair(dx + .05, dy - .88, 174); block(dx - .20, dy - 1.14, dx + .30, dy - .62)
    placed(x1, -.95, -90, lambda: rooms.bookcase(-.80, .80, 0, 2.1, .36, 41, .82)); block(x1 - .42, -1.80, x1, -.10)
    placed(.10, yi, 0, glass_case); block(-.52, yi - .46, .72, yi)
    eye_chart(I, 1.35, 1.40)
    placed(-1.05, -3.35, 90, couch); block(-1.42, -4.35, -.68, -2.30)
    lathe((-2.05, -2.45, 0), [(.16, 0), (.16, .02), (.03, .04), (.025, .55), (.15, .57), (.15, .60), (0, .60)], STEEL(), 18); block(-2.24, -2.64, -1.86, -2.26)  # stolik na narzędzia
    for i in range(4):
        rod((-2.13 + .05 * i, -2.52, .61), (-2.12 + .05 * i, -2.36, .61), .005, STEEL(), 6)
    st = STEEL()  # lampa zabiegowa na statywie, przewrócona głową do okna
    rod((-.10, -4.75, 0), (-.10, -4.75, 1.55), .016, st); rod((-.10, -4.75, 1.55), (-.55, -4.35, 1.80), .013, st); lathe((-.10, -4.75, 0), [(.20, 0), (.18, .03), (.03, .05)], st, 16); block(-.30, -4.95, .10, -4.55)
    lathe((-.60, -4.30, 1.72), [(.17, 0), (.15, .06), (.06, .13), (.02, .15)], flat((0.36, 0.36, 0.32), .45, .3, .5), 18); lamp((-.62, -4.28, 1.62), LAMP, 24, .06)
    lathe((-.60, -4.30, 1.735), [(.13, 0), (0, .002)], glow((1.0, 0.72, 0.42), 7.0), 16).visible_shadow = False
    rooms.washbasin(x1, -3.35); block(x1 - .56, -3.66, x1, -3.04)
    placed(x1, -4.85, -90, cabinet, 1.15, .90, .48, None, 3); block(x1 - .54, -5.48, x1, -4.22)
    lathe((x1 - .26, -5.10, .90), [(.10, 0), (.15, .05), (.17, .10), (.165, .10), (.09, .01)], WHITE(), 18); tin(x1 - .28, -4.62, .90, .05, .09, (0.30, 0.28, 0.22)); bottle(x1 - .20, -4.45, .90, (0.05, 0.022, 0.01), .20)
    rooms.window(s.S, 1.70, 1.05, 1.05, 1.15, (0.30, 0.285, 0.245)); lamp((1.70, y0 + .45, 1.7), COLD, 13, .3)
    rooms.window(s.W, -2.30, 1.05, 1.0, 1.15, (0.30, 0.285, 0.245)); lamp((x0 + .45, -2.30, 1.7), COLD, 12, .3)
    # drzwi do ogrodu: uchylone, przez szparę widać noc
    rooms.door(s.W, -4.64)
    placed(-3.10, y0, 180, cabinet, 1.10, .85, .42, None, 2); block(-3.70, y0, -2.50, y0 + .48); box((-3.2, y0 + .20, .85), (.40, .22, .24), flat((0.045, 0.026, 0.018), .5), 5)
    # krew: od leżanki do drzwi, a po drodze odbite dłonie
    blood(-1.55, -3.70, .50, 21); smear((-1.55, -3.70), (-3.0, -4.35), .44, 22); smear((-2.9, -4.30), (-4.50, -4.62), .46, 23); blood(-3.55, -4.45, .26, 24)
    up = Matrix.Translation((x0 + .062, -4.64, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # podłoga postawiona na skrzydle drzwi
    shifted(up, lambda: (smear((.10, 1.55), (-.16, .30), .34, 25), blood(.16, 1.40, .15, 26), smear((-.95, 1.05), (-.60, .80), .17, 27)))
    lamp((-3.45, -3.55, 2.05), LAMP, 20, .15).visible_glossy = False  # żeby ślad do drzwi było widać spod leżanki
    garment(-2.55, -3.35, 25, (0.36, 0.34, 0.30), 5, .75)
    placed(.65, -2.55, 118, chair_down); block(.40, -2.80, .90, -2.30)
    drawer_spill(1.4, -2.2, 9, 8); drawer_spill(.2, -.9, 11, 4)
    houses.shards(.35, -.25, .40, 18, kit.glass(), 8)
    warped(((-3.4, -1.0, 1.0, 8, 1.2), (.6, 2.4, 1.0, 85, 1.3)))
    hanging_lamp(2.50, -1.30, 2.10, h, 26)
    return dict(offset=(420, -150, 0), map=(600, 906), ambient=(0.023, 0.022, 0.020), fire=False, solid=list(houses.SOLID), start=(-2.08, 4.95), occluders=[
        (x0, yi, -2.75, yi + .12), (-1.65, yi, x1, yi + .12)], cameras={
        "dok_drzwi": cam((3.20, 3.30, 2.55), (-2.0, 3.15, .35), 60, (x0, yi + .06, -.2, y1)),
        "dok_poczekalnia": cam((-4.35, 1.75, 2.55), (1.6, 3.15, .55), 62, (-.2, yi + .06, x1, y1)),
        "dok_gabinet": cam((-4.35, -2.60, 2.55), (1.9, -2.65, .45), 60, (.2, y0, x1, yi + .06)),
        "dok_lezanka": cam((4.10, -2.60, 2.55), (-1.9, -2.7, .35), 60, (x0, y0, .2, yi + .06))})


def doktor_gora():
    """Dom doktora (4), piętro: sypialnia, a z niej oszklone drzwi na taras nad ogrodem."""
    x0, x1, y0, y1, h, xi = -4.4, 4.4, -3.4, 3.6, 2.6, 1.55
    pap = wallpaper((0.085, 0.095, 0.115), (0.110, 0.120, 0.140))
    wd = old_floor((0.105, 0.070, 0.042), .20)
    s = Shell(x0, x1, y0, y1, h, pap, None, planks((0.085, 0.052, 0.031), .15, "z", .5), beams=(-2.9, -.9, 2.6), top=.90)
    # otwór na schody pod wschodnią ścianą, wychodzi się z nich na południe
    ox, ya, n, run, up = x1 - 1.04, -.15, 11, .265, .262
    yb = ya + n * run + .10
    bx(x0 - .25, y0 - .25, -.1, ox, y1 + .25, 0, wd); bx(ox, y0 - .25, -.1, x1 + .25, ya, 0, wd); bx(ox, yb, -.1, x1 + .25, y1 + .25, 0, wd)
    low = planks((0.100, 0.066, 0.040), .22, "y", .7)
    bx(x1, ya - .2, -3, x1 + .2, yb + .2, .01, low); bx(ox - .1, ya, -3, ox, yb, -.1, low); bx(ox, yb, -3, x1, yb + .1, -.1, low); bx(ox, ya, -3, x1, yb, -2.95, wd)
    bx(ox - .05, ya, -.24, ox + .02, yb, .005, timber(DARK, "y")); bx(ox, ya - .10, -.045, x1, ya + .03, .006, timber(OAK, "x")); bx(ox, ya - .05, -.24, x1, ya, -.045, timber(DARK, "x"))
    for i in range(n):
        y, z = ya + i * run, -(i + 1) * up
        bx(ox + .02, y - .01, z - .045, x1, y + run + .035, z, timber(tuple(v * 1.15 for v in OAK), "x")); bx(ox + .02, y + run - .03, z - up, x1, y + run, z - .045, timber(DARK, "x"))
    for y in (ya, ya + 1.45, yb):
        beam((ox - .02, y, 0), (ox - .02, y, 1.0), .085, timber(DARK, "z")); lathe((ox - .02, y, 1.0), [(.05, 0), (.065, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 14)
    beam((ox - .02, ya, .92), (ox - .02, yb, .92), .06, timber(DARK, "y"), .08); beam((ox, yb, .92), (x1, yb, .92), .06, timber(DARK, "x"), .08)
    for i in range(17):
        beam((ox - .02, ya + .16 + i * .17, 0), (ox - .02, ya + .16 + i * .17, .90), .030, timber(OAK, "z"))
    for i in range(5):
        beam((ox + .16 + i * .17, yb, 0), (ox + .16 + i * .17, yb, .90), .030, timber(OAK, "z"))
    block(ox - .10, ya + .14, x1, yb + .08); lamp((x1 - .5, 1.6, .2), LAMP, 8, .15); oil_lamp(x1 - .10, 2.0, -1.35, 16); bx(x1 - .22, 1.9, -1.39, x1, 2.1, -1.35, timber(OAK, "y"))
    # korytarz i ścianka z przejściem do sypialni
    wall(xi, y0, xi + .12, y1, h, pap, [(-1.75, -.65, 2.05)]); doorway(-1.75, -.65, xi + .06, .10, 2.05, "y")
    rug(2.45, .2, .85, 3.4, (0.045, 0.050, 0.075)); hanging_lamp(2.45, -1.25, 2.02, h, 30)
    placed(3.45, y0, 180, cabinet, 1.10, .90, .44, None, 2); block(2.86, y0, 4.04, y0 + .50); lathe((3.70, y0 + .22, .90), [(.05, 0), (.07, .08), (.05, .18), (.06, .22)], flat((0.10, 0.13, 0.15), .3), 14)
    placed(2.35, y1, 0, tall_clock); block(2.05, y1 - .4, 2.66, y1)
    boards(s.S, 2.35, 1.0, .80, 1.0, 6); lamp((2.35, y0 + .34, 1.55), COLD, 6, .3)
    frame(Face("E", xi + .12), 1.15, 1.40, .44, .58, flat((0.20, 0.19, 0.14), .6, .3, .8))
    # sypialnia: łóżko pod północną ścianą, szafa, toaletka i drzwi na taras od zachodu
    bed = -.35
    placed(bed, y1, 0, houses.big_bed); block(bed - 1.0, y1 - 2.15, bed + 1.0, y1)
    placed(bed - 1.35, y1, 0, cabinet, .48, .60, .40, None, 1); block(bed - 1.64, y1 - .46, bed - 1.06, y1); oil_lamp(bed - 1.42, y1 - .20, .60, 30)
    placed(-1.55, y0 + .02, 180, wardrobe); block(-2.35, y0, -.75, y0 + .66); block(-2.62, y0 + .6, -2.38, y0 + 1.02); block(-.72, y0 + .6, -.48, y0 + 1.02)
    placed(xi, 1.55, -90, cabinet, 1.20, .84, .48, None, 3); block(xi - .54, .90, xi, 2.20)
    frame(Face("W", xi), 1.55, 1.10, .56, .74, metal((0.20, 0.21, 0.20), .62, .42)); rooms.candle(xi - .22, 1.95, .84, .08, 9); box((xi - .24, 1.45, .84), (.20, .28, .10), timber(OAK, "y"), 6)
    bu, fr = .62, timber((0.30, 0.285, 0.25), "z")  # drzwi na taras
    f = s.W
    f.box(bu - .60, bu + .60, -.01, .010, .06, 2.10, rooms.pane(f))
    for a, b in ((bu - .72, bu - .60), (bu + .60, bu + .72), (bu - .035, bu + .035)):
        f.box(a, b, 0, .07, 0, 2.22, fr)
    f.box(bu - .72, bu + .72, 0, .07, 2.10, 2.22, fr); f.box(bu - .72, bu + .72, 0, .09, 0, .06, timber(OAK, "y"))
    for q in (-1, 1):
        f.box(bu + q * .60, bu + q * .035, 0, .045, .06, .34, fr)
        for z in (.92, 1.50):
            f.box(bu + q * .60, bu + q * .035, 0, .035, z, z + .035, fr)
        f.box(bu + q * .31 - .015, bu + q * .31 + .015, 0, .035, .34, 2.10, fr)
    lathe(f.p(bu + .035, .06, 1.05), [(.012, 0), (.012, .03), (.028, .04), (.02, .06)], BRASS(), 10, (1, 0, 0))
    rod(f.p(bu - 1.0, .13, 2.32), f.p(bu + 1.0, .13, 2.32), .013, BRASS())
    curtain(f, bu - .98, bu - .62, .05, 2.31, cloth((0.045, 0.055, 0.080))); curtain(f, bu + .62, bu + .98, .05, 2.31, cloth((0.045, 0.055, 0.080)))
    lamp((x0 + .55, bu, 1.6), (0.42, 0.58, 1.0), 34, .35)
    placed(-3.65, -1.35, 58, rooms.armchair, 0, 0, 0); block(-4.10, -1.80, -3.20, -.90)
    placed(x0 + .28, -2.45, 90, table_set, .50, .46, .56); block(x0, -2.72, x0 + .54, -2.18); bottle(x0 + .30, -2.38, .56, (0.05, 0.022, 0.01), .24); lathe((x0 + .24, -2.56, .56), [(.03, 0), (.035, .07), (.032, .07)], kit.glass(), 12)
    rug(-1.45, -.35, 2.4, 1.6, (0.050, 0.045, 0.080)); hanging_lamp(-1.55, -.60, 2.02, h, 26)
    block(x0, y0, -3.30, y0 + .15)                # pod samym oknem nie byłoby widać Marka
    garment(-1.95, -1.75, 40, (0.055, 0.060, 0.072), 4, .9); garment(-1.20, .30, -30, (0.36, 0.34, 0.30), 8, .8)
    s.S.box(.25, 1.20, 0, .03, 1.45, 1.52, timber(OAK, "x")); drawer_spill(.4, -1.4, 6, 5)
    warped(((-3.2, 1.9, .9, 6, 1.1),))
    return dict(offset=(420, -80, 0), map=(600, 870), ambient=(0.022, 0.021, 0.022), fire=False, solid=list(houses.SOLID), start=(3.86, -.85), occluders=[
        (xi, y0, xi + .12, -1.75), (xi, -.65, xi + .12, y1)], cameras={
        "dog_schody": cam((4.15, 3.35, 2.44), (2.65, -1.30, .25), 60, (xi + .06, y0, x1, .6)),
        "dog_zegar": cam((3.95, -3.15, 2.44), (2.55, 1.50, .45), 60, (xi + .06, .6, x1, y1)),
        "dog_lozko": cam((-4.15, 3.35, 2.44), (-.15, -.20, .35), 62, (-1.6, y0, xi + .06, y1), (-2.4, y0, -1.6, -1.8)),
        "dog_sypialnia": cam((1.25, -.70, 2.44), (-2.85, .32, .30), 68, (x0, -1.8, -1.6, y1), (x0, y0, -2.4, -1.8))})


# ----------------------------------------------------------- szopa przy 13 ---
def szopa():
    """Mała szopa przy stodole (13): narzędzia ogrodowe i warsztat dozorcy basenu. Drzwi od zachodu. Korbę rysuje gra."""
    x0, x1, y0, y1, h = -2.7, 2.7, -1.75, 1.75, 2.35
    wl, dk = planks((0.115, 0.080, 0.052), .18, "z"), timber((0.080, 0.050, 0.030), "z")
    s = Shell(x0, x1, y0, y1, h, wl, planks((0.085, 0.060, 0.040), .24, "x", .95), None, (0.070, 0.046, 0.029), (-1.6, 0, 1.6))
    for x in (x0 + .08, -.9, .9, x1 - .08):
        for f in (s.N, s.S):
            f.box(x - .06, x + .06, 0, .09, 0, h, dk)
    rooms.door(s.W, .24, .92, 2.0)
    # warsztat pod wschodnią ścianą
    wd = timber((0.115, 0.075, 0.042), "y")
    bx(x1 - .68, -1.35, .80, x1 - .02, 1.20, .87, wd); block(x1 - .74, -1.45, x1, 1.30)
    for y in (-1.25, 1.10):
        for x in (x1 - .62, x1 - .10):
            beam((x, y, 0), (x, y, .80), .08, wd)
    ir = metal((0.13, 0.12, 0.115), .7, .42)
    s.E.box(-1.10, .95, 0, .025, 1.15, 1.95, planks((0.105, 0.068, 0.040), .15, "y", .6))
    for u, L in ((-.85, .40), (-.60, .30), (.30, .46), (.62, .28)):
        rod(s.E.p(u, .05, 1.85), s.E.p(u, .05, 1.85 - L), .013, timber(OAK, "z"), 8); box(s.E.p(u, .05, 1.80), (.05, .13, .05), ir)
    # ręcznie malowany plan basenu z zaworem, przybity do deski
    s.E.box(-.38, .12, .026, .030, 1.25, 1.80, flat((0.42, 0.385, 0.29), .9, .1, .4))
    ink = flat((0.03, 0.05, 0.10), .8)
    for a, b, c, d in ((-.30, 1.36, .02, 1.36), (.02, 1.36, .02, 1.58), (.02, 1.58, -.30, 1.58), (-.30, 1.58, -.30, 1.36), (-.14, 1.58, -.14, 1.70)):
        s.E.beam(a, b, c, d, .010, ink, .034)
    for k in range(12):
        t, q = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        s.E.beam(-.14 + .045 * math.cos(t), 1.715 + .045 * math.sin(t), -.14 + .045 * math.cos(q), 1.715 + .045 * math.sin(q), .009, flat((0.30, 0.03, 0.02), .8), .034)
    oil_lamp(x1 - .30, 1.02, .87, 30); tin(x1 - .28, -1.12, .87, .06, .12, (0.06, 0.10, 0.08)); tin(x1 - .45, -1.18, .87, .045, .09, (0.25, 0.05, 0.03))
    box((x1 - .36, .55, .87), (.30, .22, .15), flat((0.13, 0.030, 0.022), .6), 10)
    def crank():  # korba do zaworu, leży na blacie
        st = metal((0.24, 0.17, 0.10), .7, .38)
        rod((x1 - .50, -.42, .915), (x1 - .28, -.42, .915), .034, st, 12); beam((x1 - .48, -.42, .915), (x1 - .46, -.06, .905), .040, st, .026); rod((x1 - .46, -.08, .905), (x1 - .28, -.08, .905), .021, timber((0.24, 0.14, 0.07), "x"), 10)
    tagged(0, crank, whole=True)
    # kosz z siatką do liści, chlor w workach, wąż, taczka
    for i, (x, z, a) in enumerate(((-.35, 0, 4), (.30, 0, -8), (-.02, .20, 12))):
        soft((x, y0 + .36, z), (.62, .44, .22), cloth((0.27, 0.26, 0.23), .8), a, .08)
    block(-.70, y0, .66, y0 + .62)
    sweep([(1.35 + .24 * math.cos(k * .5), y0 + .40 + .24 * math.sin(k * .5), .05 + .0065 * k) for k in range(56)], .030, .030, flat((0.030, 0.055, 0.035), .5)); block(1.08, y0, 1.64, y0 + .68)
    placed(-.20, y1, 0, lambda: shelf(1.8, 1.45, .28, timber(OAK, "x")))
    for i in range(6):
        (jar if i % 3 == 1 else tin)(-.98 + .31 * i, y1 - .14, 1.48, .05 + .012 * (i % 2), .10 + .04 * (i % 3), kit.salt() if i % 3 == 1 else ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    for x, a in ((-1.05, 5), (-.72, -3), (.55, 4), (.95, -5)):  # łopata, grabie, tyczki
        rod((x, y1 - .30, .0), (x + .02 * a, y1 - .06, 1.42 if abs(a) > 3 else 1.36), .016, timber(PINE, "z"), 8)
    box((-1.05, y1 - .34, .16), (.20, .03, .30), ir, 0, 0, 10)
    for k in range(7):
        rod((.42 + .045 * k, y1 - .34, .14), (.42 + .045 * k, y1 - .36, .0), .006, ir, 6)
    beam((.40, y1 - .33, .14), (.72, y1 - .33, .14), .022, ir); block(-1.25, y1 - .42, 1.15, y1)
    moon = (-1.75, 1.25)
    houses.moon_window(s.S, moon[0], moon[1], .60, .55, 20)
    houses.web((x1, y1, h - .02), (x1 - .7, y1, h - .02), (x1, y1 - .7, h - .02), 6, 6, 4)
    puddle(-.55, .15, .42, 3); hanging_lamp(.15, .05, 1.78, h, 26)
    drawer_spill(-1.6, -.9, 13, 4)
    return dict(offset=(360, -80, 0), map=(664, 368), ambient=(0.022, 0.019, 0.016), fire=False, solid=list(houses.SOLID), start=(-1.85, .24), cameras={
        "szopa_drzwi": cam((2.35, -1.40, 2.12), (-1.90, .55, .55), 66, (x0, y0, -.35, y1)),
        "szopa_warsztat": cam((-2.35, -1.42, 2.12), (2.10, .35, .75), 62, (-.35, y0, x1, y1)), "szopa_warsztat_po": dict(cam((-2.35, -1.42, 2.12), (2.10, .35, .75), 62), stan=1)})


# ------------------------------------------------------ jaskinia pod basenem ---
WATER = .40                                  # tafla: Marek brodzi po kolana
SHAFT, ARENA, PILLAR = (-7.6, -1.6), (7.9, .9), (7.75, 1.35)
BODY = (8.75, -.70)                          # tu unosi się doktor
# korytarze: punkty, a w nich połowa szerokości i wysokość stropu
WAYS = (((-7.6, -1.6, 1.9, 2.9), (-5.2, -1.2, 1.15, 2.35), (-3.0, .1, 1.15, 2.3), (-.6, 0.0, 1.55, 2.75)),
        ((-.6, 0.0, 1.5, 2.7), (-.35, 2.6, 1.25, 2.25), (-1.6, 4.5, 1.25, 2.25), (-3.2, 5.5, 1.6, 2.45)),
        ((-.6, 0.0, 1.5, 2.7), (-.9, -2.6, 1.05, 2.2), (.7, -4.5, 1.25, 2.25), (2.6, -5.35, 1.75, 2.5)),
        ((-.6, 0.0, 1.5, 2.7), (1.9, .9, 1.1, 2.3), (4.0, .1, 1.05, 2.25), (5.6, .7, 1.4, 2.5)))


def air(p, rough=True):
    """Odległość ze znakiem od ściany jaskini, ujemna w powietrzu. p: tablica (n, 3)."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    d = np.full(x.shape, 9.0, np.float32)
    if rough:
        wob = np.stack([sculpt.lumps(p, 1.1, 5), sculpt.lumps(p, 1.1, 6)], -1) * .16
        x, y = x + wob[..., 0], y + wob[..., 1]
    mid = .85
    def tunnel(q, w, h):  # przekrój: elipsa o połowie szerokości w i stropie h, u dołu ściany idą prosto
        up = np.where(z > mid, (z - mid) / (h - mid), 0)
        return (np.sqrt((q / w) ** 2 + up ** 2) - 1) * np.minimum(w, h - mid)
    for way in WAYS:
        for (ax, ay, aw, ah), (bx_, by, bw, bh) in zip(way, way[1:]):
            dx, dy = bx_ - ax, by - ay
            t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            d = sculpt.melt(d, tunnel(np.hypot(x - ax - t * dx, y - ay - t * dy), aw + (bw - aw) * t, ah + (bh - ah) * t), .5)
    d = sculpt.melt(d, tunnel(np.hypot((x - ARENA[0]) / 1.06, y - ARENA[1]), 3.15, 3.6), .5)
    # studnia pod kratą basenu
    r = np.hypot(x - SHAFT[0], y - SHAFT[1])
    d = sculpt.melt(d, np.maximum(r - .62 - .10 * np.sin(z * 2.1), 1.5 - z), .6)
    # filar pośrodku ostatniej komory: da się wokół niego krążyć
    c = np.hypot(p[..., 0] - PILLAR[0], p[..., 1] - PILLAR[1]) - (.42 + .30 * np.abs((z - 1.5) / 1.8) ** 2.2)
    d = np.maximum(d, -c)
    if rough:
        d = d + sculpt.lumps(p, .75, 1) * .17 + sculpt.lumps(p, .30, 2) * .075 + sculpt.lumps(p, .11, 3) * .022 + .10 * np.abs(sculpt.lumps(p * np.array((.6, .6, 2.4), np.float32), .5, 4))
    floor = -.22 + (sculpt.lumps(p, .9, 8) * .10 if rough else 0) - z
    return np.maximum(d, floor)


def cave_solid(cell=.24):
    """Ściany dla gracza: kratki, w których na wysokości od kolan do głowy jest skała, sklejone w pasy."""
    xs, ys = np.arange(-11.9, 11.9, cell), np.arange(-7.6, 7.6, cell)
    X, Y = np.meshgrid(xs + cell / 2, ys + cell / 2, indexing="ij")
    worst = np.max([air(np.stack([X, Y, np.full_like(X, z)], -1).reshape(-1, 3).astype(np.float32)).reshape(X.shape) for z in (.45, .8, 1.2, 1.6)], 0)
    rock = worst > -.04
    near = np.zeros_like(rock)
    for i in range(-3, 4):
        for j in range(-3, 4):
            near |= np.roll(~rock, (i, j), (0, 1))
    rock &= near
    out = []
    for j in range(len(ys)):
        i = 0
        while i < len(xs):
            if not rock[i, j]:
                i += 1; continue
            k = i
            while k < len(xs) and rock[k, j]:
                k += 1
            out.append((float(xs[i]), float(ys[j]), float(xs[i] + (k - i) * cell), float(ys[j] + cell)))
            i = k
    return out


@material
def dark_water(g):
    """Czarna, stojąca woda. Odbija światło latarki i niczego spod siebie nie pokazuje."""
    h = g.math("ADD", g.noise(g.pos(), 1.3, 4.0, .6), g.math("MULTIPLY", g.noise(g.pos(), 5.0, 3.0), .25))
    scum = g.step(g.noise(g.pos(), 1.7, 7.0, .7), .56, .66, 0.0, .8)
    g.out(g.mix(scum, (0.007, 0.012, 0.011), (0.045, 0.050, 0.030)), g.step(scum, 0.0, .8, .06, .62), g.bump(h, .35, .10))


def bag():
    """Torba lekarska: otwarta, przodem na południe."""
    le = flat((0.055, 0.026, 0.014), .45, .5, .5)
    soft((0, 0, 0), (.44, .22, .24), le, 0, .05)
    for s in (-1, 1):
        beam((-.20, s * .05, .25), (.20, s * .05, .25), .018, BRASS(), .02); sweep([(-.09, s * .06, .26), (-.07, s * .09, .34), (.07, s * .09, .34), (.09, s * .06, .26)], .014, .014, le)
    box((0, -.112, .15), (.06, .012, .05), BRASS())


def pond(z, cell=.12):
    """Tafla tylko tam, gdzie jest jaskinia: kamery patrzą z góry przez skałę i nie mogą widzieć wody poza nią."""
    xs, ys = np.arange(-10.8, 12.0, cell), np.arange(-8.2, 8.0, cell)
    X, Y = np.meshgrid(xs + cell / 2, ys + cell / 2, indexing="ij")
    wet = air(np.stack([X, Y, np.full_like(X, z)], -1).reshape(-1, 3).astype(np.float32)).reshape(X.shape) < .10
    v, f, ids = [], [], {}
    def at(i, j):
        if (i, j) not in ids:
            ids[i, j] = len(v); v.append((float(-10.8 + i * cell), float(-8.2 + j * cell), z))
        return ids[i, j]
    for i, j in np.argwhere(wet).tolist():
        f.append((at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)))
    mesh(v, f, dark_water(), "woda", True)


def jaskinia_basen():
    """Jaskinia pod basenem doktora: studnia z liną, rozstaje, dwie ślepe odnogi i komora, w której pływa doktor. Wszędzie stoi woda."""
    houses.SOLID.clear()
    rock = cave_rock()
    v, f = sculpt.skin(lambda p: -air(p), (-10.6, -8.2, -.5), (12.0, 7.9, 6.6), .072)
    lift = np.array((0, 0, .12), np.float32)
    roof = ((air(v + lift, False) - air(v - lift, False)) / .24 > .38
            ) | (np.hypot(v[:, 0] - SHAFT[0], v[:, 1] - SHAFT[1]) < 1.5) & (v[:, 2] > 1.9) | (np.hypot(v[:, 0] - PILLAR[0], v[:, 1] - PILLAR[1]) < 1.1) & (v[:, 2] > 1.25)
    roof = roof[f].mean(1) > .5  # strop, studnia i góra filara osobno, bo kamery patrzą przez nie z góry
    for k, name in ((roof, "strop"), (~roof, "ściany")):
        ids, part = np.unique(f[k], return_inverse=True)
        o = mesh([tuple(q) for q in v[ids].tolist()], [tuple(q) for q in part.reshape(-1, f.shape[1]).tolist()], cave_rock(cut=True), name, True)
        o["przezierna"], o["sciana"] = 1, name
    bx(-40, -40, -2, 40, 40, -1.9, glow((0, 0, 0), 0)).visible_shadow = False  # czerń zamiast nieba tam, gdzie kamera patrzy poza jaskinię
    pond(WATER)
    # krata i noc nad studnią: jedyne światło z zewnątrz
    x, y = SHAFT
    bx(x - 1.5, y - 1.5, 6.55, x + 1.5, y + 1.5, 6.6, glow((0.10, 0.16, 0.30), .9))
    lamp((x, y, 6.2), (0.42, 0.58, 1.0), 420, .35); lamp((x + .2, y + .1, 3.0), (0.42, 0.58, 1.0), 110, .4).visible_glossy = False
    hemp = flat((0.20, 0.145, 0.075), .9, .8, .4)
    line = [(x + .10, y + .16, 6.5), (x + .10, y + .16, WATER + .10), (x + .16, y + .12, WATER + .01), (x + .42, y - .05, WATER + .012), (x + .60, y + .16, WATER + .008), (x + .40, y + .34, WATER + .006)]
    rod(line[0], line[1], .022, hemp, 8)
    sweep([(x + .10, y + .16, WATER + .12)] + [(x + .10 + .05 * k * .4 + (.10 + .012 * k) * math.sin(k * .55), y + .16 - (.10 + .012 * k) * (1 - math.cos(k * .55)), WATER + .012) for k in range(22)], .044, .044, hemp)
    rr, wet = random.Random(17), cave_rock(.8)
    # nacieki: szukam stropu w losowych miejscach
    done = 0
    while done < 74:
        q = np.array([[rr.uniform(-9.5, 11.3), rr.uniform(-6.8, 6.9), 1.7]], np.float32)
        if air(q)[0] > -.25 or math.hypot(q[0, 0] - x, q[0, 1] - y) < 1.0:
            continue
        up = np.repeat(q, 60, 0); up[:, 2] = np.linspace(1.6, 4.2, 60)
        top = up[np.argmax(air(up) > 0), 2]
        L = min(rr.choice((.18, .28, .4, .65, .95)) * rr.uniform(.8, 1.2), max(.12, top - 1.95 if top > 2.6 else .22))
        spike((float(q[0, 0]), float(q[0, 1]), float(top) + .05), L, .035 + .08 * L, done, wet)["sciana"] = "strop"; done += 1
    stones = []
    def ledge(cx, cy, s, h, seed):  # głaz wystający z wody
        chunk((cx, cy, h / 2 - .1), (s, s * .8, h + .25), rock, seed, (4, -5, 37 * seed), s * .13, 6); stones.append((cx, cy, s * .42))
    # odnoga północna: skrzynka z nabojami na głazie; południowa: torba doktora
    ledge(-3.85, 6.05, .85, .62, 3); ledge(-4.05, 5.05, .5, .45, 4)
    ledge(3.35, -6.0, .85, .60, 5); ledge(1.35, -6.15, .45, .5, 6)
    shifted(Matrix.Translation((3.30, -5.92, .62)) @ Matrix.Rotation(math.radians(-38), 4, "Z"), bag)
    ledge(5.65, 2.75, .7, .75, 7); ledge(10.55, .25, .8, .62, 8); ledge(8.6, -1.85, .75, .55, 9); ledge(-8.9, -.55, .6, .6, 10)
    # to, co spłynęło z basenu: liście, but, szmata, deski
    for k in range(26):
        a, b = rr.uniform(-9, 10), rr.uniform(-2.6, 3.4)
        if air(np.array([[a, b, .8]], np.float32))[0] < -.2:
            heap((a, b, WATER), rr.uniform(.03, .06), .006, flat((0.075, 0.055, 0.020), .8, .5, .6), k, .7)
    box((-6.35, -.75, WATER - .02), (.95, .13, .03), timber((0.15, 0.105, 0.065), "x"), 24); box((1.6, 1.15, WATER - .02), (.70, .12, .03), timber((0.12, 0.085, 0.055), "x"), -36)
    # świece w ostatniej komorze: ktoś tu przychodził
    houses.candles([(10.45, .20, .72), (10.62, .10, .72), (10.56, .34, .70)], 9.0, 5, 2)
    houses.candles([(8.55, -1.80, .64), (8.70, -1.92, .62)], 7.0, 6, 1)
    for at, k, c in (((-.6, .1, 2.35), 62, COLD), ((-4.3, -.7, 2.0), 34, COLD), ((-.5, 2.9, 1.9), 30, COLD), ((-3.1, 5.3, 2.0), 52, COLD), ((-.6, -3.0, 1.9), 30, COLD), ((2.0, -5.1, 2.0), 52, COLD), ((3.0, .5, 1.95), 34, COLD),
                     ((5.3, .6, 2.1), 46, COLD), ((8.6, .6, 3.1), 95, (0.35, 0.50, 0.75))):  # przedostatnia świeci w przejściu, którym się z komory wychodzi
        lamp(at, c, k, .5).visible_glossy = False  # rozproszony blask, bez odbicia lampy w wodzie
        kit.LIGHTS[-1]["ukryte"] = True  # ani poświaty w miejscu, w którym wisi
    AX, AY = ARENA
    return dict(offset=(0, -360, 0), map=(547, 929), ambient=(0.016, 0.018, 0.020), fog=dict(color=(0, 0, 0), start=9.0, density=.05), fire=True, solid=cave_solid(), round=stones, start=(-7.0, -1.75), cameras={
        # kamery stoją za południową ścianą i patrzą na północ, jak na mapie: widać całą odnogę i wszystkie przejścia, także to, którym się wraca
        "jb_studnia": above((-7.35, -1.55), (-10.4, -4.2, -5.15, 1.2)),
        "jb_korytarz": above((-3.55, -.45), (-5.15, -3.2, -2.05, 2.2)),
        "jb_rozstaje": above((-.35, .15), (-2.05, -1.55, 1.15, 1.75)),
        "jb_polnoc": above((-.85, 3.05), (-5.0, 1.75, 1.15, 3.95)),
        "jb_polnoc_koniec": above((-2.55, 5.05), (-5.4, 3.95, 1.15, 7.4)),
        "jb_poludnie": above((-.20, -2.95), (-2.4, -3.95, 4.4, -1.55)),
        "jb_poludnie_koniec": above((1.75, -5.00), (-2.4, -7.6, 4.6, -3.95)),
        "jb_przesmyk": above((3.05, .45), (1.15, -1.55, 5.0, 2.6)),
        "jb_komora": above((7.75, .55), (5.0, -2.7, 11.6, 4.4), 7.6, 52),
        "jb_doktor": dict(pos=(7.35, -1.75, 1.75), at=(8.70, -.55, .60), fov=54, zone=[], hold=[])})  # ręka w kieszeni fartucha


def above(at, zone, far=6.1, fov=50, pitch=40):
    """Ujęcie z góry przez strop, far metrów od miejsca at."""
    a = math.radians(pitch)
    c = cam((at[0], at[1] - far * math.cos(a), .75 + far * math.sin(a)), (at[0], at[1], .75), fov, zone)
    return dict(c, przez=("strop",))


ROOMS = {"gospodyni": gospodyni, "doktor": doktor, "doktor_gora": doktor_gora, "szopa": szopa, "jaskinia_basen": jaskinia_basen}
