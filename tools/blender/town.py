"""Droga do medalionu z ratusza: ratusz z wieżą zegarową, dom sztygara, mała kopalnia pod domem przy zboczu i piętro domu burmistrza.

Zasady jak w houses.py. Tablicę ze znaczkami i piece stawia się tu w pokoju, a boards.py robi z nich obrazki do zagadek.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import rooms
from cellars import ladder, medal, paint, on_wall, puddle, tagged, wall
from houses import (Shell, big_bed, block, blood, boards, bottle, cabinet, cam, candles, chair_down, chandelier, dropped, garment, hanging_lamp, jar, old_floor, paper, placed, rock_salt,
                    rug, shards, shelf, smear, table_set, tin, wardrobe, warped)
from kit import COLD, IRON, Face, beam, box, bx, cog, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, text, timber
from rooms import BRASS, DARK, FIRE, LAMP, OAK, PINE, cloth, curtain, frame, oil_lamp, soft, wallpaper

## Znaczki czternastu z komory 307, od lewej, górny rząd i dolny. Te same liczby zna Story.TAGS.
TAGS = (4, 7, 9, 12, 15, 18, 21), (23, 26, 29, 31, 34, 37, 40)
MEAT = (4, 8, 11)  # w tych piecach ma być mięso


def shifted(M, make, *a, **k):
    """Buduje coś i przestawia to razem ze światłami."""
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    make(*a, **k)
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world
    for l in kit.LIGHTS[lit:]:
        l["pos"] = list(M @ Vector(l["pos"]))


def only(state, cameras, make, *a, **k):
    """Rzecz widoczna tylko w tym stanie i tylko w podanym ujęciu."""
    before = set(bpy.data.objects)
    tagged(state, make, *a, whole=True, **k)
    for o in set(bpy.data.objects) - before:
        o["tylko"] = cameras


def doorway(x0, x1, y, w=.12, h=2.12, along="x"):
    """Obramowanie przejścia w ściance działowej. along: wzdłuż której osi idzie ścianka."""
    fr = timber(DARK, "z")
    for a in (x0, x1):
        if along == "x":
            bx(a - .05, y - w, 0, a + .05, y + w, h + .08, fr)
        else:
            bx(y - w, a - .05, 0, y + w, a + .05, h + .08, fr)
    if along == "x":
        bx(x0 - .10, y - w - .02, h, x1 + .10, y + w + .02, h + .13, timber(DARK, "x"))
    else:
        bx(y - w - .02, x0 - .10, h, y + w + .02, x1 + .10, h + .13, timber(DARK, "y"))


# --------------------------------------------------------------------- 7 ---
LOST = (9, 18, 23, 31, 34)  # ci, którzy nie wyjechali: ich znaczki zdejmuje gracz


def tag_board(tags=True, without=()):
    """Tablica ze znaczkami górników, przodem na południe, środek na wysokości 1,45 m."""
    wd, dk, br = planks((0.105, 0.060, 0.032), .20, "z", .6), timber(DARK, "x"), metal((0.40, 0.27, 0.085), .62, .36)
    bx(-1.02, -.05, .80, 1.02, 0, 2.10, wd)
    for a, b, c, d in ((-1.06, 1.06, .76, .84), (-1.06, 1.06, 2.06, 2.14), (-1.06, -.98, .76, 2.14), (.98, 1.06, .76, 2.14)):
        bx(a, -.085, c, b, 0, d, dk)
    ink, cut = flat((0.022, 0.016, 0.012), .8), flat((0.40, 0.33, 0.20), .8, .1, .3)
    text("KTO NIE WRÓCIŁ,", (0, -.055, 1.945), .098, cut, "S", True, .003); text("TEN NIE POTRZEBUJE ZNACZKA", (0, -.055, 1.815), .072, cut, "S", True, .003)
    for j, row in enumerate(TAGS):
        for i, n in enumerate(row):
            x, z = -.78 + i * .26, 1.60 - j * .40
            lathe((x, -.05, z + .005), [(.020, 0), (.020, .006), (.006, .010), (.006, .035)], IRON(), 10, (0, -1, 0)); rod((x, -.083, z + .003), (x, -.090, z + .022), .006, IRON(), 6)
            bx(x - .055, -.054, z - .245, x + .055, -.050, z - .215, flat((0.34, 0.29, 0.19), .9))
            if tags and n not in without:
                lean = (-3, 4, -1, 2, -4, 1, 3)[i] * (1 if j else -1)
                q = Matrix.Translation((x, 0, z)) @ Matrix.Rotation(math.radians(lean), 4, "Y") @ Matrix.Translation((-x, 0, -z))
                shifted(q, lambda: (lathe((x, -.062, z - .095), [(.088, 0), (.092, .003), (.092, .008), (.084, .011), (.080, .008), (.0, .008)], br, 30, (0, -1, 0)),
                                    lathe((x, -.066, z - .006), [(.020, 0), (.020, .008), (.011, .008), (.011, 0)], br, 14, (0, -1, 0)),
                                    text(str(n), (x, -.0715, z - .097), .088, ink, "S", True, .001)))


def hall_bench(L=2.2):
    """Długa ława dla petentów, przodem na południe."""
    wd = timber((0.105, 0.058, 0.030), "x")
    bx(-L / 2, -.46, .42, L / 2, -.02, .47, wd); bx(-L / 2, -.05, .47, L / 2, 0, .98, wd); bx(-L / 2 - .02, -.07, .96, L / 2 + .02, .02, 1.02, timber(DARK, "x"))
    for s in (-1, 0, 1):
        x = s * (L / 2 - .06)
        bx(x - .04, -.44, 0, x + .04, 0, .42, timber(DARK, "z"))


def ratusz():
    """Ratusz (7): sala obrad, a za nią archiwum i gabinet burmistrza. Drzwi od zachodu, za tablicą ze znaczkami są schody na wieżę."""
    houses.SOLID.clear()
    x0, x1, y0, y1, h, xi, t = -6.6, 6.6, -3.9, 3.9, 3.3, 2.35, .25
    gb = (-1.75, -.65)  # przejście za tablicą
    pl, wains = kit.plaster((0.20, 0.185, 0.145), (0.115, 0.085, 0.060), .66), planks((0.095, 0.052, 0.028), .15, "z", .5)
    floor, wood = kit.slabs((0.150, 0.138, 0.120), .85, .38), planks((0.110, 0.070, 0.040), .17, "x", .5)
    bx(x0 - t, y0 - t, -.1, xi, y1 + t + 2.4, 0, floor); bx(xi, y0 - t, -.1, x1 + t, y1 + t, .001, wood)
    wall(x0 - t, y1, x1 + t, y1 + t, h + .2, pl, [(*gb, 2.12)])
    wall(x0 - t, y0 - t, x1 + t, y0, h + .2, pl); wall(x0 - t, y0 - t, x0, y1 + t, h + .2, pl); wall(x1, y0 - t, x1 + t, y1 + t, h + .2, pl)
    wall(xi, y0, xi + .2, y1, h + .2, pl, [(-2.55, -1.45, 2.12), (1.45, 2.55, 2.12)])
    wall(xi + .2, -.1, x1, .1, h + .2, pl)
    houses.SOLID.append((x0 - 1.2, y0 - 1.2, x0, y1 + 1)); houses.SOLID.append((gb[0], y1 + .30, gb[1], y1 + 1))
    doorway(-2.55, -1.45, xi + .1, .13, 2.12, "y"); doorway(1.45, 2.55, xi + .1, .13, 2.12, "y")
    bx(x0 - t, y0 - t, h, x1 + t, y1 + t, h + .1, planks((0.085, 0.055, 0.032), .24, "x"))
    for x in (-5.2, -3.5, -1.8, -.1, 1.6, 3.6, 5.2):
        bx(x - .10, y0, h - .22, x + .10, y1, h, timber((0.080, 0.047, 0.026), "y"))
    N, S, W, E, I = Face("S", y1), Face("N", y0), Face("E", x0), Face("W", x1), Face("W", xi)
    for f, a, b in ((N, x0, gb[0] - .1), (N, gb[1] + .1, xi), (S, x0, xi), (W, y0, y1), (I, y0, -2.6), (I, -1.4, 1.4), (I, 2.6, y1)):
        ax = "x" if f in (N, S) else "y"
        f.box(a, b, 0, .025, 0, 1.05, wains); f.box(a, b, 0, .05, 1.03, 1.10, timber(DARK, ax)); f.box(a, b, 0, .045, 0, .14, timber(DARK, ax))
    rooms.door(W, 0, 1.25, 2.25)
    for y in (-2.45, 2.45):
        rooms.window(W, y, 1.15, 1.0, 1.45, (0.060, 0.018, 0.016)); lamp((x0 + .34, y, 1.95), COLD, 13, .35)

    # tablica ze znaczkami na szynie: najpierw zasłania przejście, potem stoi z boku
    u = (gb[0] + gb[1]) / 2
    bx(gb[0] - .25, y1 - .10, 2.24, gb[1] + 1.75, y1 - .02, 2.30, metal((0.09, 0.085, 0.08), .7, .4))
    def panel(without=()):
        bx(-.80, -.045, .02, .80, 0, .80, planks((0.095, 0.054, 0.029), .16, "z", .6)); bx(-.80, -.045, 2.10, .80, 0, 2.22, timber(DARK, "x"))
        for s in (-1, 1):
            lathe((s * .55, -.06, 2.27), [(.05, 0), (.05, .04)], IRON(), 14, (0, 1, 0))
        tag_board(True, without)
    tagged(0, placed, u, y1 - .05, 0, panel, whole=True)
    tagged(1, placed, u + 1.36, y1 - .05, 0, panel, LOST, whole=True)
    for a in (gb[0], gb[1]):  # przejście: schody na wieżę w grubości muru i za nim
        bx(a - .03 if a == gb[0] else a - .06, y1 - .02, 0, a + .06 if a == gb[0] else a + .03, y1 + t, 2.12, timber(DARK, "z"))
    st = kit.stone((0.135, 0.125, 0.112), .6, False)
    bx(gb[0] - .3, y1 + t, 0, gb[0], y1 + 2.6, 5, st); bx(gb[1], y1 + t, 0, gb[1] + .3, y1 + 2.6, 5, st); bx(gb[0], y1 + 2.4, 0, gb[1], y1 + 2.6, 5, st)
    for i in range(8):
        bx(gb[0], y1 + .30 + i * .26, 0, gb[1], y1 + .30 + (i + 1) * .26, .20 * (i + 1), kit.stone((0.165, 0.152, 0.135), .5, False))
    glowing = lamp((u, y1 + 1.5, 3.0), COLD, 46, .2, export=False); glowing["stan"] = 1

    # sala: ławy, stół rady, sztandar i portrety burmistrzów
    placed(-3.65, y1 - .02, 0, hall_bench, 2.3); block(-4.85, y1 - .52, -2.45, y1)
    placed(-3.9, y0 + .02, 180, hall_bench, 2.6); block(-5.25, y0, -2.55, y0 + .52)
    placed(-.35, -.55, 90, table_set, 3.0, 1.15, .78); block(-.98, -2.08, .28, 1.0)
    felt = flat((0.030, 0.052, 0.036), .85, .1, .3)
    bx(-.86, -1.98, .781, .16, .88, .787, felt)
    for x, y, r in ((-1.28, -1.55, 92), (-1.30, .35, 84), (.62, -1.35, -88), (.60, .52, -96)):
        rooms.chair(x, y, r)
    block(-1.5, -1.75, -1.0, -1.32); block(-1.5, .12, -1.0, .58); block(.36, -1.6, .84, -1.12); block(.36, .28, .84, .76)
    shifted(Matrix.Translation((-2.1, -.55, .20)) @ Matrix.Rotation(math.radians(74), 4, "Z") @ Matrix.Rotation(math.radians(88), 4, "X"), chair_down); block(-2.50, -.95, -1.72, -.25)
    for i, (x, y) in enumerate(((-.55, -1.5), (-.10, -1.15), (-.50, -.35), (-.15, .15), (-.52, .55), (-.2, -.7))):
        paper(x, y, .79 + .001 * i, 90 + 23 * i - 40)
    lathe((-.35, -.95, .787), [(.055, 0), (.05, .03), (.015, .035), (.02, .10), (.03, .15), (.01, .17)], BRASS(), 16)  # dzwonek przewodniczącego
    rooms.candle(-.60, -.05, .787, .12, 11); rooms.candle(-.12, -1.72, .787, .07, 7)
    glass = kit.glass()
    for x, y in ((-.72, .22), (-.02, .42), (-.70, -1.05)):
        lathe((x, y, .787), [(.028, 0), (.032, .09), (.029, .09), (.026, .01)], glass, 12)
    I.box(-.95, .95, .03, .05, 1.35, 2.85, cloth((0.100, 0.018, 0.018))); I.box(-1.0, 1.0, .02, .07, 2.82, 2.88, BRASS())
    gold = metal((0.45, 0.31, 0.10), .6, .4)
    for a, b in (((-.34, 1.72), (.34, 2.36)), ((.34, 1.72), (-.34, 2.36))):  # skrzyżowane kilofy
        I.beam(a[0], a[1], b[0], b[1], .05, gold, .07)
        q = [(b[0] * k - .24 * math.cos(s) * (1 if b[0] > 0 else -1), b[1] + .02 + .16 * math.sin(s) - .10) for k, s in ((1, .2), (1, .9), (1, 1.6))]
        sweep([I.p(p[0], .075, p[1]) for p in q], .05, .03, gold, (1, 0, 0))
    I.text("SÓL NAS KARMI", 0, 2.60, .17, gold, .055); I.text("SÓL NAS CHRONI", 0, 1.50, .17, gold, .055)
    dark = flat((0.030, 0.026, 0.022), .5)
    for i, x in enumerate((-5.4, -3.9, -2.4, -.9, .6)):  # poprzedni burmistrzowie na południowej ścianie
        frame(S, x, 1.55, .56, .74, dark)
        q = [S.p(x + a, .03, 1.60 + b) for a, b in ((-.22, 0), (.22, 0), (.20, .16), (.07, .24), (-.07, .24), (-.20, .16))]
        mesh(q, [tuple(range(6))], flat(((0.020, 0.020, 0.028), (0.035, 0.022, 0.018), (0.020, 0.028, 0.022), (0.03, 0.03, 0.03), (0.026, 0.018, 0.026))[i], .7), "surdut")
        mesh([S.p(x + .075 * math.cos(k * math.pi / 9), .031, 1.95 + .105 * math.sin(k * math.pi / 9)) for k in range(18)], [tuple(range(18))], flat((0.20, 0.135, 0.095), .6, .2, .7), "twarz")
    frame(N, .95, 1.55, 1.0, .72, rooms.picture(rooms.os.path.join(rooms.ROOT, "assets", "ui", "mapa.png")))
    placed(-2.3, -.4, 0, chandelier, 2.45, 8, .62, 34); placed(.9, 2.45, 0, chandelier, 2.50, 5, .40, 32)
    lathe((-6.15, 3.45, 0), [(.16, 0), (.18, .04), (.05, .10), (.04, .80), (.14, .86), (.15, .90)], IRON(), 16); block(-6.4, 3.2, -5.9, y1)
    for i in range(12):
        a = i * 2.4
        p = [Vector((-6.15, 3.45, .90)), Vector((-6.15 + .16 * math.cos(a), 3.45 + .13 * math.sin(a), 1.20)), Vector((-6.15 + .30 * math.cos(a), 3.45 + .22 * math.sin(a), 1.16))]
        sweep(p, .03, .006, flat((0.050, 0.042, 0.020), .85, .3, .6))
    blood(-4.35, .55, .50, 3); smear((-4.35, .55), (-1.9, 2.45), .34, 8); smear((-1.9, 2.45), (-1.25, 3.55), .30, 12); blood(1.25, -2.7, .32, 5)
    for i, (x, y) in enumerate(((-5.1, -1.35), (-2.9, 1.65), (.95, 1.75), (1.55, -1.1), (-3.4, -2.1), (-.2, 2.55))):
        paper(x, y, .008 + .001 * i, 61 * i + 20)
    rr = random.Random(12)
    for i in range(20):
        heap((rr.uniform(x0 + .3, xi - .3), rr.choice((rr.uniform(y0 + .6, -2.2), rr.uniform(1.6, y1 - .3))), 0), rr.uniform(.02, .06), .014, flat((0.22, 0.20, 0.17), .95), i)

    # archiwum: regały, stół z księgami i rozsypane akta
    for x in (3.62, 5.46):
        placed(x, y0, 180, lambda: rooms.bookcase(-.88, .88, 0, 2.45, .34, int(x * 7), .35))
    block(2.6, y0, 6.4, y0 + .40)
    placed(x1, -1.05, -90, lambda: rooms.bookcase(-.80, .80, 0, 2.45, .34, 31, .5)); block(x1 - .40, -1.9, x1, -.2)
    placed(4.45, -.55, 0, table_set, 1.75, .78, .78); block(3.52, -.96, 5.36, -.1)
    kraft = lambda c: flat(c, .75, .2, .35)
    def ledger(c, w=.42, d=.30):  # otwarta księga
        box((0, 0, 0), (w + .03, d + .03, .018), kraft(c))
        for s in (-1, 1):
            box((s * w / 4, 0, .018), (w / 2 - .006, d, .016), flat((0.50, 0.46, 0.35), .9, .1, .25), 0, 0, s * -3)
            for k in range(7):
                box((s * w / 4, d * (.34 - k * .11), .0365), (w / 2 - .07, .006, .001), flat((0.10, 0.08, 0.07)), 0, 0, s * -3)
    shifted(Matrix.Translation((4.05, -.58, .78)) @ Matrix.Rotation(math.radians(6), 4, "Z"), ledger, (0.10, 0.022, 0.018), .50, .34)
    shifted(Matrix.Translation((4.72, -.62, .78)) @ Matrix.Rotation(math.radians(-9), 4, "Z"), ledger, (0.030, 0.045, 0.032))
    paper(5.10, -.52, .782, 14); oil_lamp(4.40, -.28, .78, 26, 1.1); hanging_lamp(3.75, -2.15, 2.25, h, 30)
    for i, (x, y, r) in enumerate(((3.1, -1.05, 30), (5.0, -1.55, -50), (4.1, -2.3, 80), (5.75, -2.55, 10))):
        dropped(x, y, r, i + 3, 0, i % 2 == 0)
    for i in range(16):
        paper(rr.uniform(2.8, 6.0), rr.uniform(-3.3, -1.1), .006 + .001 * i, rr.uniform(0, 180))
    E.box(-3.2, -2.2, 0, .012, 1.35, 2.05, flat((0.05, 0.055, 0.05), .85)); chalk = flat((0.42, 0.42, 0.38), .9)
    E.text("KOMORA 307", -2.7, 1.88, .11, chalk, .014); E.text("ZESZŁO  14", -2.7, 1.68, .11, chalk, .014); E.text("WYSZŁO", -2.7, 1.49, .11, chalk, .014)
    kit.crate(6.15, -2.75, 0, .72, 12); kit.crate(6.18, -2.78, .72, .50, -10); block(5.62, y0, x1, -2.25)

    # gabinet burmistrza
    kit.crate(6.15, .50, 0, .62, -8); kit.crate(5.55, .42, 0, .50, 14)  # spakowane akta, których nikt już nie wywiózł
    for i in range(4):
        box((6.12, .50, .62 + i * .05), (.34, .25, .048), flat(((0.13, 0.030, 0.025), (0.05, 0.06, 0.09), (0.2, 0.17, 0.11), (0.03, 0.06, 0.04))[i], .7), 12 * i - 20)
    block(5.22, .1, x1, .86)
    rug(4.6, 1.75, 2.9, 1.9, (0.045, 0.055, 0.075))
    placed(4.62, 2.15, 0, table_set, 1.9, .85, .78); block(3.64, 1.68, 5.58, 2.60)
    box((4.62, 2.10, .78), (.62, .42, .006), felt, 0); paper(4.59, 2.08, .787, 8); oil_lamp(5.32, 2.35, .78, 22, 1.1)
    placed(4.75, 3.15, 0, rooms.armchair, 0, 0, 0); block(4.3, 2.75, 5.2, y1)
    s_ = metal((0.055, 0.058, 0.052), .75, .45)  # sejf, otwarty i pusty
    bx(5.75, 3.20, 0, 6.45, 3.85, .95, s_); bx(5.82, 3.18, .08, 6.38, 3.22, .87, flat((0.006, 0.005, 0.005), .95)); block(5.65, 2.75, 6.6, y1)
    q = Matrix.Translation((5.80, 3.20, 0)) @ Matrix.Rotation(math.radians(-104), 4, "Z")
    shifted(q, lambda: (bx(0, -.05, .06, .60, 0, .89, s_), lathe((.32, -.05, .52), [(.05, 0), (.05, .02), (.02, .03)], BRASS(), 16, (0, -1, 0)), rod((.46, -.07, .42), (.46, -.07, .60), .012, BRASS())))
    placed(xi + .2, .48, 90, cabinet, .70, .95, .42, None, 2); block(xi, .1, xi + .66, .86)
    bottle(xi + .38, .30, .95); lathe((xi + .38, .66, .95), [(.05, 0), (.07, .06), (.05, .15), (.03, .19)], metal((0.30, 0.29, 0.27), .4, .4), 14)
    placed(3.35, y1, 0, lambda: rooms.bookcase(-.70, .70, 0, 2.3, .32, 44, .2)); block(2.6, y1 - .38, 4.12, y1)
    rooms.window(E, 1.35, 1.1, 1.1, 1.4, (0.035, 0.045, 0.060)); lamp((x1 - .34, 1.35, 1.9), COLD, 11, .35)
    M_ = Face("N", .1)  # tabliczka z hakami na klucze, na ściance od strony archiwum
    M_.box(4.55, 5.45, 0, .03, 1.42, 1.72, timber(OAK, "x")); M_.text("KLUCZE", 5.0, 1.665, .062, flat((0.05, 0.03, 0.02)), .033)
    for i in range(5):
        lathe(M_.p(4.67 + i * .165, .03, 1.575), [(.010, 0), (.006, .03), (.010, .04)], BRASS(), 8, (0, 1, 0))
        if i in (1, 3):
            rod(M_.p(4.67 + i * .165, .045, 1.565), M_.p(4.67 + i * .165, .045, 1.47), .006, BRASS() if i == 1 else IRON(), 6); sweep([M_.p(4.67 + i * .165 + .020 * math.cos(k), .045, 1.555 + .020 * math.sin(k)) for k in (j * .7 for j in range(9))], .007, .007, BRASS() if i == 1 else IRON(), (0, 1, 0), True)
    frame(N, 5.05, 1.55, .62, .82, dark)
    mesh([N.p(5.05 + a, .03, 1.62 + b) for a, b in ((-.25, 0), (.25, 0), (.23, .18), (.08, .27), (-.08, .27), (-.23, .18))], [tuple(range(6))], flat((0.018, 0.018, 0.024), .6), "surdut")
    mesh([N.p(5.05 + .085 * math.cos(k * math.pi / 9), .031, 2.01 + .12 * math.sin(k * math.pi / 9)) for k in range(18)], [tuple(range(18))], flat((0.22, 0.145, 0.10), .6, .2, .7), "twarz")
    for a, b in ((-.10, -.02), (-.07, .05), (-.04, -.05)):
        N.beam(5.05 + a, 2.04 + b, 5.05 - a, 2.04 - b * .6, .020, flat((0.30, 0.27, 0.21), .9), .034)
    blood(3.45, 1.15, .30, 9); smear((3.45, 1.15), (2.0, 2.0), .28, 6)
    views = {"rat_drzwi": ((1.95, -3.45, 2.85), (-5.0, .10, .35), 58), "rat_sala": ((-6.15, -3.45, 2.90), (.05, .75, .60), 58), "rat_tablica": ((2.10, -1.70, 2.75), (-.70, 3.30, .85), 60)}
    return dict(offset=(60, -290, 0), map=(742, 645), ambient=(0.024, 0.021, 0.018), fire=False, solid=list(houses.SOLID), start=(-5.75, 0), occluders=[
        (xi, y0, xi + .2, -2.55), (xi, -1.45, xi + .2, 1.45), (xi, 2.55, xi + .2, y1), (xi + .2, -.1, x1, .1)], cameras={
        "rat_drzwi": cam(*views["rat_drzwi"], (x0, y0, -2.9, y1)),
        "rat_sala": cam(*views["rat_sala"], (-2.9, y0, xi + .1, 1.15)),
        "rat_tablica": cam(*views["rat_tablica"], (-2.9, 1.15, xi + .1, y1)),
        "rat_archiwum": cam((6.05, -3.10, 2.75), (3.55, -1.05, .72), 68, (xi + .1, y0, x1, 0)),
        "rat_gabinet": cam((6.15, .45, 2.75), (3.95, 2.45, .72), 66, (xi + .1, 0, x1, y1)),
        **{k + "_po": dict(cam(*views[k]), stan=1) for k in ("rat_sala", "rat_tablica")},
        "rat_przejscie": dict(pos=(.35, 1.10, 1.95), at=(-1.05, 3.9, 1.18), fov=50, zone=[], hold=[], stan=0),
        "rat_przejscie_po": dict(pos=(.35, 1.10, 1.95), at=(-1.05, 3.9, 1.18), fov=50, zone=[], hold=[], stan=1)})


# --------------------------------------------------------- wieża zegarowa ---
def works(gear=False):
    """Mechanizm zegara wieżowego w żelaznej ramie, przodem na południe. Bez gear jedno łożysko jest puste."""
    ir, br, st = metal((0.055, 0.052, 0.050), .66, .42), metal((0.36, 0.24, 0.075), .66, .36), metal((0.16, 0.155, 0.15), .6, .35)
    for y in (-.36, .36):  # dwie ramy z łukami
        for x in (-.95, .95):
            beam((x, y, 0), (x, y, 1.45), .07, ir)
        beam((-1.0, y, 1.45), (1.0, y, 1.45), .08, ir); beam((-.95, y, .42), (.95, y, .42), .06, ir)
        sweep([(.92 * math.cos(math.pi * i / 16), y, 1.45 + .30 * math.sin(math.pi * i / 16)) for i in range(17)], .05, .05, ir, (0, 1, 0))
    for x in (-.95, .95):
        beam((x, -.36, 1.45), (x, .36, 1.45), .06, ir); beam((x, -.36, .10), (x, .36, .10), .06, ir)
    for x, z, r, n, y, m in ((-.55, .95, .34, 34, -.20, br), (-.55, .95, .13, 14, .06, st), (.62, 1.02, .30, 30, -.05, br), (.62, 1.02, .11, 12, -.24, st), (.62, .62, .16, 18, -.24, br), (.05, 1.45 + .02, .15, 16, .20, br)):
        cog((x, y, z), r, n, .045, m, (0, 1, 0), 5 if r > .2 else 0, 7 * n); rod((x, -.42, z), (x, .42, z), .020, st, 10)
    for x, z in ((-.55, .95), (.62, 1.02), (.62, .62), (.04, .93)):
        lathe((x, -.40, z), [(.055, 0), (.055, .03), (.03, .045)], br, 14, (0, -1, 0))
    if gear:
        cog((.04, -.16, .93), .285, 28, .050, br, (0, 1, 0), 6, 4); rod((.04, -.46, .93), (.04, .42, .93), .022, st, 10)
    lathe((-.55, .16, .95), [(.09, 0), (.12, .01), (.12, .03), (.09, .03), (.09, .17), (.12, .17), (.12, .19), (.09, .20)], timber(OAK, "y"), 20, (0, 1, 0))  # bęben z liną
    for i in range(6):
        sweep([(-.55 + .097 * math.cos(2 * math.pi * k / 14), .20 + .022 * i, .95 + .097 * math.sin(2 * math.pi * k / 14)) for k in range(14)], .018, .018, flat((0.20, 0.15, 0.085), .95), (0, 1, 0), True)
    rod((-.65, .26, .95), (-.65, .26, 3.9), .010, flat((0.20, 0.15, 0.085), .95), 6)
    rod((.05, .20, 1.47), (.05, .20, 2.2), .022, st, 10)  # wał idzie do tarczy
    beam((.62, -.52, 1.02), (.62, -.52, .18), .016, st); lathe((.62, -.545, .14), [(.13, 0), (.145, .02), (.13, .05), (.05, .06)], br, 24, (0, 1, 0))  # wahadło


def wieza():
    """Wieża ratusza (7): komora zegara. Tarczę widać od środka, a w mechanizmie brakuje jednego koła."""
    x0, x1, y0, y1, h = -2.9, 2.9, -2.7, 2.7, 4.3
    brick = kit.brick((0.120, 0.062, 0.045), (0.085, 0.046, 0.036), (0.13, 0.12, 0.105), .9)
    s = Shell(x0, x1, y0, y1, h, brick, planks((0.105, 0.072, 0.045), .22, "y", .7), None, (0.070, 0.046, 0.028), (-1.45, 0, 1.45))
    # tarcza na zachodniej ścianie, podświetlona księżycem; z tej strony wszystko jest odwrócone
    z, r = 2.18, 1.28
    lathe(s.W.p(0, .0, z), [(r + .16, 0), (r + .16, .07), (r + .02, .10), (r, .05), (r, .0)], kit.stone((0.20, 0.19, 0.175), .5, False), 48, (1, 0, 0))
    lathe(s.W.p(0, .012, z), [(r, 0), (r, .004), (.0, .004)], glow((0.50, 0.60, 0.72), .60), 48, (1, 0, 0))
    ink = flat((0.010, 0.010, 0.012), .9)
    at = lambda a, q, o=.03: s.W.p(-q * math.sin(a), o, z + q * math.cos(a))
    for k in range(2):
        sweep([at(i * math.pi / 24, (r - .06, r - .40)[k]) for i in range(48)], .022, .012, ink, (1, 0, 0), True)
    for i, t in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        a = i * math.pi / 6
        ob = text(t, (0, 0, 0), .27, ink, "S", True, .004)
        ob.matrix_world = Matrix.Translation(at(a, r - .23)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Scale(-1, 4, (1, 0, 0))
    for i in range(6):  # żebra szyby
        a = i * math.pi / 6 + math.pi / 12
        rod(at(a, r, .02), at(a + math.pi, r, .02), .012, ink, 6)
    def hands(minutes):
        for a, L, w in ((minutes / 60 * 2 * math.pi, r - .16, .055), (minutes / 720 * 2 * math.pi, r - .52, .085)):
            beam(at(a + math.pi, .16, .06), at(a, L, .06), .02, ink, w)
        lathe(s.W.p(0, .03, z), [(.09, 0), (.09, .06), (.05, .08)], ink, 18, (1, 0, 0))
    tagged(0, hands, 187, whole=True); tagged(1, hands, 720 - 1, whole=True)
    lamp((x0 + .75, 0, z), COLD, 62, .8); lamp((x0 + .55, 0, .8), COLD, 9, .4)
    st = metal((0.16, 0.155, 0.15), .6, .35)
    rod((x0 + .03, 0, z), (-.55, 0, z), .024, st, 10); cog((-.55, 0, z), .16, 16, .05, metal((0.36, 0.24, 0.075), .66, .36), (1, 0, 0), 0)
    # mechanizm na podeście
    pos = (.45, .75)
    bx(pos[0] - 1.25, pos[1] - .62, 0, pos[0] + 1.25, pos[1] + .62, .14, planks((0.085, 0.055, 0.032), .18, "x", .6))
    tagged(0, placed, *pos, 0, lambda: shifted(Matrix.Translation((0, 0, .14)), works, False), whole=True); tagged(1, placed, *pos, 0, lambda: shifted(Matrix.Translation((0, 0, .14)), works, True), whole=True)
    block(pos[0] - 1.22, pos[1] - .60, pos[0] + 1.22, pos[1] + .60)
    beam((-.55, .0, z), (.50, .95, z), .03, st)
    # przegródka, z której wypada medalion: w podeście otwiera się klapka
    def tray(opened):
        q = metal((0.13, 0.10, 0.05), .7, .4)
        bx(.24, .105, .02, .74, .125, .125, q if not opened else flat((0.004, 0.004, 0.004), .95))
        if opened:
            bx(.24, -.06, .004, .74, .11, .018, q)
    tagged(0, tray, False, whole=True); tagged(1, tray, True, whole=True); tagged(2, tray, True, whole=True)
    only(1, "wieza_medal", medal, (.50, -.10, .055), 12)
    # dzwon na belce
    br = metal((0.24, 0.165, 0.06), .55, .42)
    beam((1.75, y0, 3.72), (1.75, y1, 3.72), .20, timber((0.095, 0.056, 0.031), "y"))
    lathe((1.75, 1.45, 2.98), [(.44, 0), (.42, .03), (.34, .16), (.27, .36), (.24, .50), (.15, .58), (.06, .60)], br, 32); lathe((1.75, 1.45, 2.985), [(.40, 0), (.30, .16), (.01, .3)], flat((0.02, 0.018, 0.015)), 32); rod((1.75, 1.45, 3.5), (1.75, 1.45, 2.95), .018, IRON()); lathe((1.75, 1.45, 2.86), [(.02, 0), (.065, .05), (.03, .12)], IRON(), 12)
    # schody w dół w południowo-wschodnim rogu
    hole = (1.55, y0, x1, -1.55)
    bx(hole[0], hole[1], .003, hole[2], hole[3], .006, flat((0.004, 0.004, 0.004), .95))
    for i in range(3):
        bx(hole[0] + .06 + i * .22, hole[1] + .05, .007, hole[0] + .24 + i * .22, hole[3] - .05, .012, kit.stone((0.10 - .028 * i, 0.092 - .026 * i, 0.082 - .023 * i), .5, False))
    for x, y in ((hole[0], hole[3]), (hole[2] - .06, hole[3])):
        beam((x, y, 0), (x, y, 1.0), .08, timber(DARK, "z"))
    beam((hole[0], hole[3], .96), (hole[2], hole[3], .96), .055, timber(DARK, "x"), .07)
    for i in range(6):
        beam((hole[0] + .2 + i * .2, hole[3], 0), (hole[0] + .2 + i * .2, hole[3], .95), .03, timber(OAK, "z"))
    block(hole[0] + .45, hole[1], hole[2] + 1, hole[3] + .06); block(hole[0], hole[3] - .05, hole[2] + 1, hole[3] + .06)
    # warsztat zegarmistrza, części, ciężary i gniazdo
    placed(1.55, y1, 0, table_set, 1.6, .62, .82); block(.72, y1 - .68, 2.42, y1)
    placed(1.55, y1, 0, lambda: shelf(1.5, 1.45, .24, timber(OAK, "x")))
    bs = metal((0.36, 0.24, 0.075), .66, .36)
    for x, y, r_, n in ((1.05, y1 - .24, .10, 12), (1.32, y1 - .30, .07, 10), (1.58, y1 - .16, .12, 14)):
        cog((x, y, .845), r_, n, .025, bs, (0, 0, 1), 0)
    oil_lamp(2.15, y1 - .22, .82, 19); box((1.85, y1 - .30, .82), (.20, .14, .10), flat((0.10, 0.045, 0.030), .7), 12)
    for i in range(5):
        tin(.95 + i * .28, y1 - .12, 1.48, .045, .09 + .02 * (i % 3), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    for x, y, k in ((-2.35, 2.2, 1.0), (-1.95, 2.38, .8), (-2.45, 1.75, .7)):  # ciężary zegara
        lathe((x, y, 0), [(.15, 0), (.15, .55 * k), (.04, .58 * k), (.03, .66 * k)], metal((0.06, 0.06, 0.062), .75, .5), 20)
    block(x0, 1.55, -1.72, y1)
    kit.coil(-2.3, -2.15, 0, .30, 4); kit.crate(-1.62, -2.28, 0, .56, 14); block(x0, y0, -1.25, -1.85)
    for i in range(6):
        a = i * 1.05
        sweep([(-.15 + .22 * math.cos(a + k * .5), -2.35 + .16 * math.sin(a + k * .5), .03 + .02 * (i % 3)) for k in range(5)], .012, .012, flat((0.15, 0.11, 0.06), .95))
    s.S.box(-.85, -.45, .0, .006, 1.35, 1.80, flat((0.44, 0.40, 0.29), .9, .1, .3))
    for i in range(6):
        s.S.box(-.80, -.53 - .02 * (i % 3), .006, .008, 1.71 - i * .055, 1.716 - i * .055, flat((0.08, 0.06, 0.05)))
    rr = random.Random(9)
    for i in range(14):
        heap((rr.uniform(-2.5, .9), rr.uniform(-2.3, -.2), 0), rr.uniform(.02, .06), .012, flat((0.30, 0.29, 0.26), .95), i)
    for i in range(5):
        paper(-1.5 + i * .55, -1.0 - .4 * math.sin(i * 2), .006 + .001 * i, 47 * i)
    hanging_lamp(-.35, -2.05, 2.55, h, 30)
    A, B = ((2.55, -1.20, 3.05), (-1.10, .55, 1.05), 66), ((-2.35, -2.25, 2.85), (.95, .70, .80), 62)
    return dict(offset=(120, -290, 0), map=(728, 645), ambient=(0.022, 0.024, 0.028), fire=False, solid=list(houses.SOLID), start=(1.25, -2.05), cameras={
        "wieza_tarcza": cam(*A, (x0, y0, .15, y1)), "wieza_warsztat": cam(*B, (.15, y0, x1, y1)),
        "wieza_tarcza_po": dict(cam(*A), stan=1), "wieza_warsztat_po": dict(cam(*B), stan=1),
        "wieza_mechanizm": dict(pos=(.10, -1.70, 1.72), at=(.50, .35, 1.02), fov=46, zone=[], hold=[]),
        "wieza_mechanizm_po": dict(pos=(.10, -1.70, 1.72), at=(.50, .35, 1.02), fov=46, zone=[], hold=[], stan=1),
        "wieza_medal": dict(pos=(.10, -.95, .80), at=(.50, .02, .08), fov=36, zone=[], hold=[], stan=1, fill=[((-.25, -.75, .95), LAMP, 9)])})


# -------------------------------------------------------------------- 16 ---
def cutters():
    """Nożyce do łańcuchów, na ścianie, rączkami w dół."""
    red, ir = flat((0.20, 0.030, 0.020), .55, .3, .5), metal((0.12, 0.12, 0.125), .7, .4)
    for s_ in (-1, 1):
        rod((s_ * .10, -.03, -.55), (s_ * .025, -.03, -.05), .016, red, 10); rod((s_ * .102, -.03, -.56), (s_ * .085, -.03, -.42), .022, flat((0.02, 0.02, 0.02)), 10)
        mesh([(s_ * a, y, b) for y in (-.045, -.015) for a, b in ((.0, -.07), (.045, -.05), (.05, .05), (.02, .15), (.004, .08))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], ir, "szczeka")
    lathe((0, -.045, 0), [(.022, 0), (.018, .010)], BRASS(), 12, (0, -1, 0))


def sztygar():
    """Dom sztygara (16): kuchnia, a za ścianką sypialnia z warsztatem. Drzwi od południa."""
    x0, x1, y0, y1, h, xi = -4.7, 4.7, -3.2, 3.2, 2.5, 1.05
    logs_ = planks((0.130, 0.086, 0.052), .26, "x", .75)
    s = Shell(x0, x1, y0, y1, h, logs_, old_floor((0.105, 0.070, 0.042), .24), None, beams=(-3.2, -1.4, .3, 2.6))
    wall(xi, y0, xi + .12, y1, h, planks((0.115, 0.076, 0.046), .22, "z", .7), [(-.75, .35, 2.05)]); doorway(-.75, .35, xi + .06, .10, 2.05, "y")
    rooms.door(s.S, -2.3)
    # kuchnia: piec, stół, umywalnia, nieumyte naczynia
    shifted(Matrix.Translation((-3.55, 2.45, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), rooms.stove, 0, 0); block(-4.15, 1.85, -2.95, y1)
    shifted(Matrix.Translation((-4.35, 1.05, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), rooms.logs, 0, 0, 5); block(x0, .75, -4.0, 1.40)
    placed(-1.35, 1.35, 4, table_set, 1.55, .85); block(-2.18, .88, -.52, 1.82)
    for x, y, r in ((-1.75, .55, 176), (-.95, 2.15, 8)):
        rooms.chair(x, y, r); block(x - .24, y - .24, x + .24, y + .24)
    houses.plate(-1.75, 1.20, .76); houses.plate(-1.0, 1.52, .76); tin(-1.42, 1.62, .76, .045, .09, (0.20, 0.20, 0.19)); bottle(-1.2, 1.12, .76, (0.03, 0.018, 0.01)); oil_lamp(-1.5, 1.42, .76, 23)
    heap((-1.75, 1.20, .775), .06, .03, kit.salt(), 3)
    placed(-.35, y1, 0, cabinet, 1.5, .88, .48, None, 3); block(-1.15, y1 - .54, .45, y1)
    lathe((-.75, y1 - .24, .88), [(.16, 0), (.19, .09), (.20, .09), (.17, .01)], metal((0.24, 0.235, 0.22), .55, .4), 18); jar(-.2, y1 - .20, .88, .055, .17, kit.salt()); jar(.05, y1 - .22, .88, .055, .17, flat((0.18, 0.07, 0.03), .6))
    placed(-.35, y1, 0, lambda: shelf(1.4, 1.55, .22, timber(OAK, "x")))
    for i in range(5):
        tin(-.90 + i * .27, y1 - .11, 1.58, .048, .10 + .02 * (i % 2), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    boards(s.W, -.6, 1.0, .85, 1.0, 4); rooms.daylight((x0 + .3, -.6, 1.5), 0)
    lamp((x0 + .34, -.6, 1.55), COLD, 6, .3)
    s.W.box(-2.75, -1.65, 0, .04, 1.62, 1.74, timber(OAK, "y"))  # wieszak: kurtka, kask i lampa
    curtain(s.W, -2.65, -2.25, .75, 1.68, cloth((0.045, 0.050, 0.038)), 3, .12)
    helmet = lathe((x0 + .16, -1.90, 1.72), [(.15, 0), (.13, .012), (.125, .05), (.09, .11), (.03, .14)], metal((0.36, 0.25, 0.05), .62, .5), 16); helmet.name = "kask"
    soft((-3.72, -2.75, 0), (.12, .30, .20), flat((0.035, 0.026, 0.020), .6), 12, .04); soft((-3.52, -2.72, 0), (.12, .30, .20), flat((0.035, 0.026, 0.020), .6), -6, .04)
    placed(.15, y0, 180, lambda: hall_bench(1.4)); block(-.6, y0, .9, y0 + .50)
    rug(-2.25, -1.45, 1.7, 1.1, (0.075, 0.045, 0.030)); hanging_lamp(-2.75, -1.35, 1.98, h, 20); warped(((-3.1, .25, 1.0, 88, 1.3), (.3, -1.6, .9, 4, 1.2)))
    blood(-.55, -.55, .38, 4); smear((-.55, -.55), (1.6, -.25), .30, 9)
    # sypialnia: łóżko, biurko z zeszytem, stół warsztatowy i nożyce na ścianie
    placed(x1 - .04, y1 - .02, 180, lambda: rooms.bed(0, 0)); block(x1 - 2.12, y1 - 1.12, x1, y1)
    placed(xi + .12, 2.05, 90, table_set, 1.1, .55); block(xi, 1.45, xi + .74, 2.65)
    shifted(Matrix.Translation((xi + .42, 1.92, .76)) @ Matrix.Rotation(math.radians(96), 4, "Z"), lambda: (box((0, 0, 0), (.36, .25, .014), flat((0.05, 0.03, 0.02), .7)), box((-.085, 0, .014), (.165, .23, .012), flat((0.50, 0.46, 0.35), .9, .1, .25)), box((.085, 0, .014), (.165, .23, .012), flat((0.50, 0.46, 0.35), .9, .1, .25))))
    oil_lamp(xi + .30, 2.42, .76, 17)
    wd = timber((0.115, 0.075, 0.042), "y")
    bx(x1 - .72, -2.95, .80, x1 - .02, -.65, .88, wd)
    for y in (-2.85, -.80):
        for x in (x1 - .66, x1 - .10):
            beam((x, y, 0), (x, y, .80), .08, wd)
    bx(x1 - .70, -2.88, .22, x1 - .06, -.74, .26, wd); block(x1 - .78, y0, x1, -.58)
    ir = metal((0.10, 0.10, 0.105), .7, .4)
    box((x1 - .50, -1.05, .88), (.16, .24, .16), ir); rod((x1 - .72, -1.05, .96), (x1 - .30, -1.05, .96), .016, ir); rod((x1 - .72, -1.15, .96), (x1 - .72, -.95, .96), .010, ir)  # imadło
    rr = random.Random(6)
    for i in range(12):
        lathe((rr.uniform(x1 - .66, x1 - .14), rr.uniform(-2.75, -1.35), .88), [(.018, 0), (.018, .012), (.008, .014)], ir, 8)
    box((x1 - .42, -2.60, .88), (.32, .22, .16), flat((0.13, 0.030, 0.022), .6), 8)
    s.E.box(-2.85, -.75, 0, .025, 1.12, 2.02, planks((0.105, 0.068, 0.040), .15, "y", .6))
    for u, L in ((-2.60, .34), (-2.38, .42), (-2.18, .28)):  # narzędzia
        rod(s.E.p(u, .05, 1.85), s.E.p(u, .05, 1.85 - L), .014, timber(OAK, "z"), 8); box(s.E.p(u, .05, 1.80), (.05, .14, .06), ir)
    cog(s.E.p(-1.00, .04, 1.62), .13, 14, .03, metal((0.20, 0.13, 0.06), .8, .5), (1, 0, 0), 4)
    s.E.box(-1.72, -1.38, .025, .030, 1.18, 1.92, flat((0.14, 0.10, 0.065), .95))  # jaśniejszy ślad po nożycach
    tagged(0, shifted, Matrix.Translation((x1 - .03, -1.55, 1.62)) @ Matrix.Rotation(math.radians(-90), 4, "Z"), cutters, whole=True)
    placed(2.35, y0, 180, cabinet, 1.0, 1.85, .50, None, 2); block(1.75, y0, 2.95, y0 + .56)
    frame(s.N, 1.75, 1.45, .34, .26, flat((0.26, 0.21, 0.14), .6, .3, .8)); frame(s.N, 2.35, 1.40, .26, .34, flat((0.20, 0.19, 0.14), .6, .3, .8))
    boards(s.E, 1.0, 1.0, .85, 1.0, 9); lamp((x1 - .34, 1.0, 1.5), COLD, 6, .3)
    garment(2.45, .55, 30, (0.055, 0.060, 0.072), 4, .9); hanging_lamp(3.05, -1.55, 1.92, h, 26)
    ink = flat((0.32, 0.02, 0.015), .8)
    for i in range(9):  # kreski nad łóżkiem
        s.N.beam(3.1 + .09 * i, 1.30, 3.12 + .09 * i, 1.48, .014, ink, .008)
    for i, (x, y) in enumerate(((-2.9, -.6), (2.05, 1.35), (3.2, -.35), (-.2, .35))):
        paper(x, y, .012 + .001 * i, 59 * i)
    return dict(offset=(180, -290, 0), map=(745, 130), ambient=(0.022, 0.019, 0.016), fire=True, solid=list(houses.SOLID), start=(-2.3, -2.45), occluders=[(xi, y0, xi + .12, -.75), (xi, .35, xi + .12, y1)], cameras={
        "szt_drzwi": cam((.70, 2.65, 2.30), (-2.55, -1.55, .55), 60, (x0, y0, xi + .06, .05)),
        "szt_kuchnia": cam((-4.25, -2.75, 2.28), (-1.35, 1.75, .62), 58, (x0, .05, xi + .06, y1)),
        "szt_warsztat": cam((1.45, 2.80, 2.30), (3.55, -1.70, .72), 58, (xi + .06, y0, x1, .30)), "szt_warsztat_po": dict(cam((1.45, 2.80, 2.30), (3.55, -1.70, .72), 58), stan=1),
        "szt_lozko": cam((1.55, -2.45, 2.30), (3.10, 1.80, .55), 58, (xi + .06, .30, x1, y1))})


# -------------------------------------------------------------------- 14 ---
def meat_lump(x, y, z, k=1.0, seed=0):
    """Połeć mięsa, który mieści się w piecu."""
    rr = random.Random(seed)
    houses.growth([(x + rr.uniform(-.10, .10) * k, y + rr.uniform(-.05, .05) * k, z + (.08 + rr.uniform(-.06, .08)) * k, rr.uniform(.085, .125) * k) for _ in range(7)], .022, .5)


def furnace_row(pitch=.94):
    """Środki drzwiczek: x i wysokość, od pieca nr 1."""
    return [(pitch * (i % 6 - 2.5), 1.86 - .98 * (i // 6)) for i in range(12)]


FURNACE = furnace_row()


def furnaces(fire=(), meat=(), pitch=.94):
    """Dwanaście pieców w dwóch rzędach, przodem na południe, środek w (0, 0). Tam, gdzie leży mięso, drzwiczki są otwarte na bok."""
    at, end = furnace_row(pitch), 2.5 * pitch + .67
    br, ir = kit.brick((0.150, 0.066, 0.046), (0.10, 0.046, 0.034), (0.10, 0.09, 0.08), .75), metal((0.050, 0.048, 0.048), .72, .46)
    num, black = flat((0.62, 0.50, 0.26), .7, .1, .2), flat((0.010, 0.008, 0.007), .95)
    w = .29
    xs = sorted({x for x, _ in at})
    zs = sorted({z for _, z in at})
    for z0, z1 in ((0, zs[0] - w), (zs[0] + w, zs[1] - w), (zs[1] + w, 2.72)):
        bx(-end, -.02, z0, end, .55, z1, br)
    for z in zs:
        for a, b in zip([-end] + [x + w for x in xs], [x - w for x in xs] + [end]):
            bx(a, -.02, z - w, b, .55, z + w, br)
    bx(-end, .50, 0, end, .60, 2.72, black)
    bx(-end - .06, -.10, 2.66, end + .06, .1, 2.80, kit.stone((0.14, 0.13, 0.12), .5, False)); bx(-end - .06, -.07, 0, end + .06, 0, .16, kit.stone((0.12, 0.11, 0.10), .5, False))
    for i, (x, z) in enumerate(at):
        n = i + 1
        for s_ in (-1, 1):
            bx(x + s_ * w - .03, -.045, z - w - .03, x + s_ * w + .03, 0, z + w + .03, ir); bx(x - w - .03, -.045, z + s_ * w - .03, x + w + .03, 0, z + s_ * w + .03, ir)
        bx(x - .13, -.052, z + w + .033, x + .13, -.02, z + w + .187, ir); text(str(n), (x, -.056, z + w + .108), .150, num, "S", True, .004)
        lit = n in fire
        for k in range(6):  # ruszt
            rod((x - w, .06 + k * .07, z - w + .05), (x + w, .06 + k * .07, z - w + .05), .010, ir, 6)
        rr = random.Random(n)
        for k in range(7):
            q = heap((x + rr.uniform(-.2, .2), .10 + rr.uniform(0, .3), z - w + .055), rr.uniform(.05, .08), .05, glow((1.0, 0.26, 0.04), 9.0) if lit else flat((0.030, 0.026, 0.024), .95, .8, .6), 10 * n + k)
            if lit:
                q.lightgroup, q.visible_shadow = "flicker", False
        if lit:
            for k, (a, t, m) in enumerate(((-.16, .24, .8), (-.05, .36, 1.1), (.07, .30, 1.0), (.17, .22, .8))):
                q = sweep([(x + a + .04 * math.sin(k) * t_ * t_, .20, z - w + .07 + t * t_) for t_ in (0, .25, .5, .75, 1)], .09 * m, .05, glow((1.0, 0.32, 0.05), 5.0), (0, 1, 0), cut=.45)
                for j, v in enumerate(q.data.vertices):
                    mid = x + a + .04 * math.sin(k) * ((j // 8) / 4) ** 2
                    v.co.x = mid + (v.co.x - mid) * (.75, 1.1, .8, .42, .04)[j // 8]
                q.lightgroup, q.visible_shadow = "flicker", False
        if n in meat:
            meat_lump(x, .18, z - w + .08, 1.15, n)
        if n in meat:  # drzwiczki odchylone na zawiasie z lewej
            shifted(Matrix.Translation((x - w - .02, -.045, 0)) @ Matrix.Rotation(math.radians(-112), 4, "Z"), furnace_door, .02, z, w, ir)
        else:
            shifted(Matrix.Translation((x - w - .02, -.045, 0)), furnace_door, .02, z, w, ir)


def furnace_door(o, z, w, ir):
    bx(o, -.03, z - w, o + 2 * w, 0, z + w, ir)
    for k in range(4):
        bx(o + .09, -.036, z - .17 + k * .09, o + 2 * w - .15, -.028, z - .145 + k * .09, flat((0.006, 0.005, 0.005), .95))
    rod((o + 2 * w - .06, -.06, z - .09), (o + 2 * w - .06, -.06, z + .09), .013, metal((0.22, 0.21, 0.20), .6, .35), 8)
    for s_ in (-1, 1):
        lathe((o + .01, -.02, z + s_ * .19 - .03), [(.018, 0), (.018, .06)], ir, 8)


def lever(down=False):
    """Dźwignia przy piecach, przodem na południe."""
    ir = metal((0.055, 0.052, 0.050), .7, .45)
    bx(-.13, -.10, .75, .13, 0, 1.35, ir); bx(-.03, -.104, .82, .03, -.098, 1.28, flat((0.005, 0.005, 0.005), .95))
    a = math.radians(-48 if down else 48)
    p, q = Vector((0, -.08, 1.05)), Vector((0, -.08 - .42 * math.cos(a), 1.05 + .42 * math.sin(a)))
    rod(p, q, .020, metal((0.18, 0.175, 0.17), .6, .35), 10); lathe(q, [(.02, 0), (.045, .02), (.045, .06), (.02, .08)], flat((0.24, 0.030, 0.020), .45), 14, q - p)


def hook_meat(n=3, full=True):
    """Szyna z hakami, na każdym połeć mięsa. Idzie wzdłuż osi X, haki co 45 cm."""
    ir = metal((0.10, 0.10, 0.105), .65, .4)
    rod((-.45 * n / 2 - .1, 0, 2.05), (.45 * n / 2 + .1, 0, 2.05), .020, ir)
    for i in range(n):
        x = (i - (n - 1) / 2) * .45
        rod((x, 0, 2.05), (x, 0, 1.90), .008, ir, 6); sweep([(x, 0, 1.90), (x + .035, 0, 1.86), (x + .02, 0, 1.81), (x - .02, 0, 1.83)], .012, .012, ir, (0, 1, 0))
        if full:
            meat_lump(x, 0, 1.52, 1.05, 40 + i)


def kopalnia14():
    """Mała kopalnia pod domem przy zboczu (14): chodnik z dwiema odnogami, a na końcu komora z dwunastoma piecami i kratą."""
    houses.SOLID.clear()
    h, t = 2.35, .28
    st = kit.stone((0.128, 0.112, 0.094), .7, False)
    mud, vault, salt_ = kit.stone((0.082, 0.068, 0.052), .9, False), kit.stone((0.100, 0.088, 0.075), .6, False), rock_salt()
    X0, X1 = -10.6, 2.3
    N1, S1 = (-7.9, 1.38, -5.1, 6.0), (-3.0, -6.2, -.2, -1.38)   # odnogi: z notatnikiem i ze składem
    C = (2.6, -3.5, 9.6, 3.5)                                    # komora z piecami
    bx(X0 - .3, -1.4, -.1, X1 + .3, 1.4, 0, mud); bx(N1[0] - .3, 1.1, -.1, N1[2] + .3, N1[3] + .3, -.001, mud); bx(S1[0] - .3, S1[1] - .3, -.1, S1[2] + .3, -1.1, -.001, mud)
    bx(C[0] - .3, C[1] - .3, -.1, C[2] + 1.6, C[3] + .9, -.002, kit.slabs((0.105, 0.092, 0.080), .9, .6))
    wall(X0, 1.10, X1, 1.38, h, st, [(-7.0, -5.9, 2.02)]); wall(X0, -1.38, X1, -1.10, h, st, [(-2.2, -1.1, 2.02)])
    wall(X0 - t, -1.4, X0, 1.4, h, st)
    for q in ((N1[0] - t, N1[1], N1[0], N1[3] + t), (N1[2], N1[1], N1[2] + t, N1[3] + t), (N1[0], N1[3], N1[2], N1[3] + t)):
        wall(*q, h, st)
    for q in ((S1[0] - t, S1[1] - t, S1[0], S1[3]), (S1[2], S1[1] - t, S1[2] + t, S1[3]), (S1[0], S1[1] - t, S1[2], S1[1])):
        wall(*q, h, st)
    H = 3.25
    wall(X1, C[1] - t, C[0], C[3] + t, H, st, [(-.65, .65, 2.05)])
    wall(C[0], C[1] - t, C[2] + t, C[1], H, st); bx(C[0], C[3], 0, C[2] + t, C[3] + t, H, st); block(C[0] - .3, C[3] - .02, C[2] + 2, C[3] + 1)
    gate = (-2.05, -.85)
    wall(C[2], C[1], C[2] + t, C[3], H, st, [(*gate, 2.05)]); block(C[2] + .05, gate[0], C[2] + 1, gate[1])
    bx(X0, -1.3, h, X1 + .1, 1.3, h + .2, vault); bx(N1[0], N1[1], h, N1[2], N1[3], h + .2, vault); bx(S1[0], S1[1], h, S1[2], S1[3], h + .2, vault); bx(C[0], C[1], H, C[2] + .3, C[3] + .3, H + .2, vault)
    # stemple i stropnice
    old = lambda ax: timber((0.115, 0.074, 0.044), ax)
    for x in (-9.4, -8.05, -4.6, -3.3, -.15, 1.35):
        for s_ in (-1, 1):
            beam((x, s_ * 1.0, 0), (x, s_ * .96, h - .14), .17, old("z")); block(x - .09, s_ * 1.10, x + .09, s_ * .90)
        beam((x, -1.10, h - .08), (x, 1.10, h - .06), .18, old("y"))
    for x0, x1, y in ((-7.0, -5.9, 1.24), (-2.2, -1.1, -1.24)):
        doorway(x0, x1, y, .18, 2.02)
    doorway(-.65, .65, (X1 + C[0]) / 2, .20, 2.05, "y")
    for x, y0_, y1_ in ((4.9, C[1], C[3] - .3), (7.4, C[1], C[3] - .3)):
        beam((x, y0_, H - .10), (x, y1_, H - .10), .20, old("y")); beam((x, y0_ + .10, 0), (x, y0_ + .10, H - .2), .18, old("z")); block(x - .1, y0_, x + .1, y0_ + .2)
    # drzwi od podwórza, z zerwanym łańcuchem
    W = Face("E", X0)
    rooms.door(W, 0, 1.15, 2.1)
    for i, (a, b) in enumerate(((-.95, .70), (-1.0, 1.35))):
        for k in range(9):
            lathe(W.p(a + .06 + .05 * k + .02 * math.sin(k), .12 + .03 * (k % 2), .02 + .004 * k), [(.026, 0), (.026, .008), (.016, .008), (.016, 0)], IRON(), 10, (k % 2, 0, 1))
    # tory i wózek z solą
    rail, sleeper = metal((0.10, 0.085, 0.075), .8, .45), timber((0.085, 0.058, 0.036), "y")
    for y in (-.30, .30):
        beam((X0 + 1.3, y, .055), (C[0] + 2.0, y, .055), .045, rail, .05)
    for i in range(20):
        bx(-9.2 + i * .68, -.48, -.01, -9.02 + i * .68, .48, .032, sleeper)
    def tub():  # wózek kopalniany
        ir = metal((0.080, 0.062, 0.048), .82, .5)
        mesh([(-.42, -.30, .30), (.42, -.30, .30), (.42, .30, .30), (-.42, .30, .30), (-.56, -.42, .92), (.56, -.42, .92), (.56, .42, .92), (-.56, .42, .92)], kit.BOX_F, ir, "wanna")
        for x in (-.28, .28):
            for y in (-.30, .30):
                lathe((x, y - .03, .20), [(.13, 0), (.15, .015), (.15, .03), (.12, .06)], ir, 18, (0, 1, 0))
        heap((0, 0, .86), .44, .26, salt_, 3, .75)
    shifted(Matrix.Translation((4.35, 0, 0)), tub); block(3.76, -.44, 4.94, .44)
    # odnoga północna: miejsce sztygara i zawał na końcu
    rr = random.Random(33)
    for i in range(70):
        k = rr.random()
        x, y, z = rr.uniform(N1[0] + .1, N1[2] - .1), 4.55 + 1.4 * k, max(0, (k * 2.7 - .15) * rr.uniform(.75, 1.05))
        s_ = rr.uniform(.26, .60)
        box((x, y, z), (s_, s_ * rr.uniform(.6, 1.1), s_ * rr.uniform(.5, .9)), st if i % 3 else salt_, rr.uniform(0, 180), rr.uniform(-35, 35), rr.uniform(-35, 35))
    heap((-6.5, 5.6, 0), 1.6, 1.9, salt_, 5, .7); heap((-5.9, 4.4, 0), .5, .22, kit.salt(), 7, .8); block(N1[0], 4.25, N1[2], N1[3])
    kit.crate(-7.35, 2.75, 0, .74, 6); kit.crate(-5.55, 3.55, 0, .60, -14); block(-7.9, 2.30, -6.92, 3.22); block(-5.95, 3.15, -5.1, 4.0)
    box((-7.35, 2.75, .74), (.34, .24, .03), flat((0.05, 0.03, 0.02), .7), 20); box((-7.34, 2.75, .77), (.31, .22, .008), flat((0.50, 0.46, 0.35), .9, .1, .25), 20)
    lathe((-7.55, 3.02, .74), [(.07, 0), (.07, .02), (.04, .04), (.05, .14), (.07, .16), (.02, .22)], BRASS(), 12); lathe((-7.55, 3.02, .78), [(.045, 0), (.045, .09)], glow((1.0, 0.60, 0.22), 9.0), 12).visible_shadow = False
    lamp((-7.42, 2.95, 1.10), LAMP, 24, .06)
    shifted(Matrix.Translation((-6.55, 3.05, 0)), rooms.chair, 0, 0, 110); block(-6.8, 2.8, -6.3, 3.3)
    paint(on_wall(Face("W", N1[2]), 2.9, .95, .8), "kreski", .030, 4, flat((0.42, 0.40, 0.36), .9), False)
    # odnoga południowa: skład
    for x, y, s_, a in ((-2.55, -5.75, .72, 5), (-1.75, -5.80, .66, -9), (-2.50, -5.70, .56, 24)):
        kit.crate(x, y, .72 if s_ == .56 else 0, s_, a)
    block(S1[0], S1[1], -1.35, -5.35); kit.barrel(-.60, -5.75, 0, .32, .92); kit.barrel(-.62, -5.05, 0, .32, .92); block(-1.0, S1[1], -.2, -4.70)
    for i in range(3):
        kit.sack(-2.62, -3.0 - .48 * i, 0, 85 + 9 * i)
    kit.sack(-2.60, -3.25, .24, 70, .95); block(S1[0], -4.30, -2.28, -2.65)
    lathe((-.62, -5.05, .93), [(.07, 0), (.07, .02), (.04, .04), (.05, .14), (.07, .16), (.02, .22)], BRASS(), 12); lathe((-.62, -5.05, .97), [(.045, 0), (.045, .09)], glow((1.0, 0.60, 0.22), 7.0), 12).visible_shadow = False
    lamp((-.78, -4.90, 1.34), LAMP, 20, .06)
    for a in (-.05, .10, .24):
        beam((-.42 - a, -3.6 - a, .02), (-.28, -3.5 - a, 1.45 - a), .035, timber(OAK, "z"))
    block(-.75, -4.05, -.2, -3.35); blood(-1.5, -3.6, .45, 5); smear((-1.55, -3.5), (-1.65, -1.2), .30, 6)
    # komora: piece, dźwignia, haki, krata z kołem za nią
    fx, fy = 5.95, C[3] - .06
    bx(fx - 3.02, C[3] - .04, 0, fx + 3.02, C[3] + .62, .01, st)
    block(fx - 3.1, fy - .10, fx + 3.1, C[3] + .5)
    tagged(0, placed, fx, fy, 0, furnaces, whole=True); tagged(1, placed, fx, fy, 0, furnaces, MEAT, MEAT, whole=True)
    fl = [((fx + FURNACE[n - 1][0], fy - .40, FURNACE[n - 1][1] - .05), FIRE, 26) for n in MEAT]
    for p, c, w in fl:
        q = lamp(p, c, w, .12, True, export=False); q["stan"] = 1
    tagged(0, placed, C[2] - .03, 2.35, -90, lever, whole=True); tagged(1, placed, C[2] - .03, 2.35, -90, lever, True, whole=True); block(C[2] - .30, 2.05, C[2], 2.65)
    tagged(0, placed, 3.02, 1.62, 90, hook_meat, 3, True, whole=True); tagged(1, placed, 3.02, 1.62, 90, hook_meat, 3, False, whole=True)
    for y in (.84, 2.40):
        beam((3.02, y, 0), (3.02, y, 2.10), .10, old("z"))
    block(C[0], .78, 3.20, 2.48); blood(3.15, 1.6, .46, 9); puddle(5.9, .4, .55, 3); smear((3.2, 1.5), (5.4, 2.7), .30, 11)
    ir = metal((0.060, 0.055, 0.050), .75, .45)
    def grate(z):
        for i in range(9):
            y = gate[0] + .06 + i * (gate[1] - gate[0] - .12) / 8
            rod((C[2] + .12, y, z), (C[2] + .12, y, z + 2.05), .018, ir)
        for a in (.10, .75, 1.40, 1.98):
            bx(C[2] + .095, gate[0], z + a, C[2] + .145, gate[1], z + a + .045, ir)
    tagged(0, grate, 0, whole=True); tagged(1, grate, 1.86, whole=True); tagged(2, grate, 1.86, whole=True)
    doorway(gate[0], gate[1], C[2] + .1, .16, 2.05, "y")
    q = (C[2] + t, gate[0] - .25, C[2] + 1.5, gate[1] + .25)  # szyb za kratą, z góry sypie się sól i światło
    bx(q[2], q[1], 0, q[2] + .3, q[3], 5, st); bx(q[0], q[1] - .3, 0, q[2], q[1], 5, st); bx(q[0], q[3], 0, q[2], q[3] + .3, 5, st)
    heap((q[0] + .75, -1.45, 0), .72, .46, salt_, 8); lamp((q[0] + .6, -1.45, 3.4), COLD, 70, .2)
    def wheel():
        cog((C[2] + .62, -1.43, .52), .235, 28, .045, metal((0.42, 0.28, 0.085), .7, .34), (-.80, .15, .55), 6)
    for k in (0, 1):
        tagged(k, wheel, whole=True)
    heap((8.8, -3.0, 0), .75, .60, salt_, 4, .7); block(8.25, -3.5, C[2], -2.55)
    for i, (x, y) in enumerate(((3.2, -3.1), (3.75, -3.05), (3.45, -3.12))):
        kit.sack(x, y, .24 if i == 2 else 0, 20 * i)
    block(C[0], C[1], 4.15, -2.75)
    candles([(C[2] - .22, .75, 0), (C[2] - .32, .62, 0), (C[2] - .20, .55, 0)], 11, 6, 2); hanging_lamp(4.25, .55, 2.35, H, 58); hanging_lamp(7.55, .55, 2.35, H, 52)
    for x in (-8.7, -.9):
        lathe((x, .92, 1.55), [(.05, 0), (.05, .02), (.03, .04), (.04, .12), (.05, .14), (.02, .18)], BRASS(), 12)
        lathe((x, .92, 1.585), [(.033, 0), (.033, .08)], glow((1.0, 0.60, 0.22), 8.0), 12).visible_shadow = False
        beam((x, 1.10, 1.76), (x, .90, 1.76), .02, IRON()); lamp((x, .74, 1.60), LAMP, 19, .06)
    puddle(-4.0, -.35, .60, 2); puddle(-8.6, .35, .45, 5); smear((-9.6, .1), (-6.6, .6), .30, 2)
    for i in range(26):
        x = rr.uniform(X0 + .5, X1 - .2)
        heap((x, rr.choice((-1, 1)) * rr.uniform(.72, .98), 0), rr.uniform(.05, .15), rr.uniform(.03, .10), rock_salt() if i % 2 else kit.salt(), i)
    K = ((3.15, -2.55, 2.75), (6.55, 2.75, 1.02), 62)
    Q = ((9.00, 2.55, 2.80), (4.05, -1.05, .55), 58)
    G = ((5.70, 1.75, 2.45), (9.05, -1.65, .72), 58)
    return dict(offset=(240, -290, 0), map=(760, 418), ambient=(0.020, 0.018, 0.016), fire=False, solid=list(houses.SOLID), start=(-9.7, 0), occluders=[
        (X0, 1.10, -7.0, 1.38), (-5.9, 1.10, X1, 1.38), (X0, -1.38, -2.2, -1.10), (-1.1, -1.38, X1, -1.10), (X1, C[1], C[0], -.65), (X1, .65, C[0], C[3])], cameras={
        "k14_wejscie": cam((-5.35, -.80, 2.08), (-9.4, .20, .75), 58, (X0, -1.38, -6.45, 1.24)),
        "k14_chodnik": cam((-7.75, .72, 2.08), (-2.6, -.25, .70), 52, (-6.45, -1.24, -1.65, 1.24)),
        "k14_koniec": cam((-3.05, .78, 2.08), (1.6, -.15, .75), 54, (-1.65, -1.24, X1 + .15, 1.24)),
        "k14_odnoga": cam((-5.25, 4.12, 2.18), (-6.95, 2.05, .55), 68, (N1[0], 1.24, N1[2], N1[3])),
        "k14_sklad": cam((-.42, -5.95, 2.20), (-1.75, -2.55, .62), 62, (S1[0], S1[1], S1[2], -1.24)),
        "k14_komora": cam(*Q, (X1 + .15, C[1], 6.35, .75)), "k14_piece": cam(*K, (X1 + .15, .75, C[2], C[3])), "k14_krata": cam(*G, (6.35, C[1], C[2], .75)),
        "k14_komora_po": dict(cam(*Q), stan=1, fill=fl), "k14_piece_po": dict(cam(*K), stan=1, fill=fl), "k14_krata_po": dict(cam(*G), stan=1, fill=fl), "k14_krata_pusta": dict(cam(*G), stan=2, fill=fl),
        "k14_za_krata": dict(pos=(8.05, -.55, 1.45), at=(10.1, -1.48, .75), fov=44, zone=[], hold=[]),
        "k14_za_krata_po": dict(pos=(8.05, -.55, 1.45), at=(10.1, -1.48, .75), fov=44, zone=[], hold=[], stan=1)})


# ------------------------------------------------------ piętro burmistrza ---
def pietro9():
    """Dom burmistrza (9), piętro: sypialnia, w której zamknął się na klucz. Schody w południowo-zachodnim rogu."""
    x0, x1, y0, y1, h = -3.7, 3.7, -2.9, 2.9, 2.75
    s = Shell(x0, x1, y0, y1, h, wallpaper((0.075, 0.070, 0.105), (0.100, 0.092, 0.130)), planks((0.120, 0.064, 0.034), .16, "y", .45), planks((0.095, 0.050, 0.028), .15, "z", .5), beams=(-2.0, 0, 2.0), top=.90)
    # klatka schodowa
    hole = (x0, y0, -1.75, -1.75)
    bx(hole[0], hole[1], .003, hole[2], hole[3], .006, flat((0.004, 0.004, 0.004), .95))
    for i in range(4):
        bx(hole[2] - .30 - i * .27, hole[1] + .02, .007, hole[2] - .06 - i * .27, hole[3] - .04, .012, timber(tuple(v * (1 - .24 * i) for v in OAK), "y"))
    for x in (hole[0] + .05, -2.75, hole[2]):
        beam((x, hole[3], 0), (x, hole[3], 1.0), .08, timber(DARK, "z")); lathe((x, hole[3], 1.0), [(.05, 0), (.06, .03), (.03, .08)], timber(DARK, "z"), 12)
    beam((hole[0], hole[3], .94), (hole[2], hole[3], .94), .055, timber(DARK, "x"), .07)
    for i in range(9):
        beam((hole[0] + .22 + i * .20, hole[3], 0), (hole[0] + .22 + i * .20, hole[3], .92), .028, timber(OAK, "z"))
    block(x0, y0, -2.05, hole[3] + .06); lamp((-2.7, y0 + .45, -.2 + .5), FIRE, 6, .3)
    # łóżko, szafa, toaletka z lustrem zasłoniętym prześcieradłem
    placed(1.55, y1, 0, big_bed); block(.55, y1 - 2.15, 2.56, y1)
    for x in (.30, 2.82):
        placed(x, y1, 0, cabinet, .46, .58, .38, None, 1); block(x - .26, y1 - .44, x + .26, y1)
    oil_lamp(.30, y1 - .20, .58, 20); jar(2.82, y1 - .2, .58, .045, .13, kit.salt())
    placed(x0 + .02, 1.55, 90, wardrobe); block(x0, .75, x0 + .66, 2.35); block(x0 + .6, .70, x0 + 1.02, .92); block(x0 + .6, 2.18, x0 + 1.02, 2.42)
    placed(1.35, y0, 180, table_set, 1.5, .66, .78); block(.52, y0, 2.18, y0 + .72)
    rooms.chair(1.35, y0 + 1.02, 2); block(1.10, y0 + .80, 1.60, y0 + 1.26)
    shifted(Matrix.Translation((1.30, y0 + .32, .78)) @ Matrix.Rotation(math.radians(184), 4, "Z"), lambda: (box((0, 0, 0), (.40, .28, .016), flat((0.10, 0.022, 0.018), .6)), box((-.095, 0, .016), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25)), box((.095, 0, .016), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25))))
    rooms.candle(.80, y0 + .26, .78, .10, 14); bottle(1.90, y0 + .22, .78, (0.05, 0.022, 0.01), .24)
    lathe((1.72, y0 + .30, .78), [(.03, 0), (.035, .07), (.032, .07)], kit.glass(), 12)
    s.S.box(.75, 1.95, 0, .03, 1.45, 1.52, timber(OAK, "x"))
    # drzwi zastawione od środka komodą, sól w progu, zdjęcia bez twarzy
    placed(x1, -1.55, -90, cabinet, 1.25, .92, .48, None, 3); block(x1 - .54, -2.25, x1, -.88)
    lathe((x1 - .26, -1.85, .92), [(.055, 0), (.075, .06), (.055, .16), (.03, .20), (.04, .24)], flat((0.10, 0.13, 0.15), .3), 14); tin(x1 - .24, -1.35, .92, .05, .07, (0.25, 0.17, 0.05))
    boards(s.E, .15, 1.0, 1.0, 1.3, 7); lamp((x1 - .34, .15, 1.65), COLD, 8, .3); boards(s.W, -.45, 1.0, .9, 1.2, 3); lamp((x0 + .34, -.45, 1.6), COLD, 6, .3)
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(s.N, -.75, 1.35, .50, .64, old); frame(s.N, -1.75, 1.45, .36, .46, old); frame(s.S, -.65, 1.40, .44, .34, old)
    red = flat((0.32, 0.02, 0.015), .8)
    for i in range(3):  # trzy koła narysowane na ścianie nad biurkiem
        c = (1.0 + .35 * i, 2.02)
        for k in range(20):
            a, b = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
            s.S.beam(c[0] + .12 * math.cos(a), c[1] + .12 * math.sin(a), c[0] + .12 * math.cos(b), c[1] + .12 * math.sin(b), .014, red, .006)
    rug(-.45, -.35, 2.6, 1.7, (0.045, 0.040, 0.075))
    rr = random.Random(5)
    for i in range(26):  # krąg z soli wokół łóżka
        a = math.pi + math.pi * i / 25
        heap((1.55 + 1.55 * math.cos(a), 1.75 + 1.75 * math.sin(a), 0), .09, .03, kit.salt(), i, .8)
    blood(.0, .15, .48, 6); smear((0, .15), (-1.35, -1.45), .32, 4)
    garment(-1.45, .85, 40, (0.018, 0.018, 0.024), 2, 1.0)
    for i in range(9):
        paper(rr.uniform(-1.2, 2.6), rr.uniform(-1.9, .2), .012 + .001 * i, rr.uniform(0, 180))
    placed(-.45, -.35, 0, chandelier, 2.15, 5, .40, 30)
    return dict(offset=(300, -220, 0), map=(500, 455), ambient=(0.024, 0.021, 0.024), fire=False, solid=list(houses.SOLID), start=(-1.45, -2.30), cameras={
        "p9_schody": cam((3.20, 1.15, 2.48), (-1.95, -1.25, .60), 62, (x0, y0, -.35, y1)),
        "p9_lozko": cam((-2.85, -1.35, 2.50), (1.55, .85, .55), 60, (-.35, -1.15, x1, y1)),
        "p9_biurko": cam((-1.30, 1.55, 2.45), (1.75, -1.95, .70), 56, (-.35, y0, x1, -1.15))})


ROOMS = {"ratusz": ratusz, "wieza": wieza, "sztygar": sztygar, "kopalnia14": kopalnia14, "pietro9": pietro9}
