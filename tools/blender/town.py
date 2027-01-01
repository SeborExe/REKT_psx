"""Droga do medalionu z ratusza: ratusz z wieżą zegarową, dom sztygara, mała kopalnia pod domem przy kościele i piętro domu burmistrza.

Zasady jak w houses.py. Tablicę ze znaczkami i piece stawia się tu w pokoju, a boards.py robi z nich obrazki do zagadek.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import flame
import houses
import kit
import rooms
from cellars import ladder, medal, paint, on_wall, puddle, tagged, wall
from houses import (Shell, big_bed, block, blood, boards, bottle, cabinet, cam, candles, chair_down, chandelier, dropped, garment, hanging_lamp, jar, old_floor, paper, placed, rock_salt,
                    rug, shards, shelf, smear, table_set, tin, wardrobe, warped)
from kit import COLD, IRON, Face, material, beam, box, bx, cog, flat, glow, heap, lamp, lathe, mesh, metal, planks, rod, sweep, text, timber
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
    text("KOPALNIA SOLI SALT TOWN", (0, -.055, 1.945), .082, cut, "S", True, .003); text("ZNACZKI GÓRNIKÓW", (0, -.055, 1.815), .098, cut, "S", True, .003)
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


def smashed(f, w, h, view, side):
    """Wyłamane drzwi, od środka: pusta futryna, za nią to, co jest po drugiej stronie, a na podłodze deski."""
    fr, plank = timber(DARK, "z"), planks((0.15, 0.09, 0.048), .16, "z", .6)
    path = rooms.os.path.join(rooms.VIEWS, view + ".png")
    f.box(-w / 2, w / 2, 0, .054, 0, h, rooms.night(path, side, rooms.eye("ratusz_prog", side)) if rooms.os.path.exists(path) else rooms.night())
    for s in (-1, 1):
        f.box(s * w / 2, s * (w / 2 + .12), 0, .10, 0, h + .12, fr)
    f.box(-w / 2 - .16, w / 2 + .16, 0, .12, h, h + .14, timber(DARK, "x"))
    rr = random.Random(17)
    for z in (.32, 1.72):  # zawiasy, na których została jedna deska
        f.box(-w / 2, -w / 2 + .34, .088, .100, z + .045, z + .085, IRON())
    mesh([f.p(a, o, z) for o in (.056, .086) for a, z in ((-w / 2, .0), (-w / 2 + .15, .0), (-w / 2 + .17, 1.30), (-w / 2 + .11, 1.52), (-w / 2 + .08, 1.44), (-w / 2 + .03, 1.86), (-w / 2, 1.80))], [tuple(range(7)), tuple(range(13, 6, -1))] + [(i, i + 7, (i + 1) % 7 + 7, (i + 1) % 7) for i in range(7)], plank, "deska")
    for i in range(9):  # reszta leży w środku, tak jak wpadła
        L, a = rr.uniform(.55, 1.75), rr.uniform(-55, 55) + 90
        q = f.p(rr.uniform(-.95, .95), rr.uniform(.35, 1.75), .012 + .024 * (i % 4))
        inward = Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0))
        box(q, (L, rr.uniform(.12, .17), .026), planks((0.15, 0.09, 0.048), .16, "x", .6), a + math.degrees(math.atan2(inward.y, inward.x)) - 90, rr.uniform(-3, 3))
    for i in range(34):  # drzazgi
        box(f.p(rr.uniform(-1.3, 1.3), rr.uniform(.15, 2.3), .006), (rr.uniform(.05, .22), rr.uniform(.008, .022), .008), flat((0.30, 0.20, 0.11), .9), rr.uniform(0, 180))
    for i in range(10):
        heap(f.p(rr.uniform(-.8, .8), rr.uniform(.05, .6), 0), rr.uniform(.05, .11), .015, kit.salt(), i, .8)
    lamp(f.p(0, .55, 1.4), COLD, 16, .4)


_board = []  # tablica bez pięciu znaczków, już odsunięta: bryła i jej miejsce


def slides_board(k):
    """k-ta klatka: tablica jedzie po szynie w prawo i odsłania przejście. Rusza ciężko, a na końcu dobija do ogranicznika."""
    t = min(1.0, k / (SLIDE - 1))
    t = t * t * (3 - 2 * t)
    for o, m in _board:
        o.matrix_world = Matrix.Translation(((t - 1) * 1.36, 0, 0)) @ m


SLIDE = 12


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
    before = set(bpy.data.objects)
    rooms.door(W, 0, 1.25, 2.25)
    for o in set(bpy.data.objects) - before:
        o["bez"] = 2
    tagged(2, smashed, W, 1.25, 2.25, "ratusz_prog_W", "W", whole=True)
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
    before = set(bpy.data.objects)
    tagged(1, placed, u + 1.36, y1 - .05, 0, panel, LOST, whole=True)
    _board[:] = [(o, o.matrix_world.copy()) for o in set(bpy.data.objects) - before]
    tagged(2, placed, u + 1.36, y1 - .05, 0, panel, LOST, whole=True)
    for a in (gb[0], gb[1]):  # przejście: schody na wieżę w grubości muru i za nim
        bx(a - .03 if a == gb[0] else a - .06, y1 - .02, 0, a + .06 if a == gb[0] else a + .03, y1 + t, 2.12, timber(DARK, "z"))
    st = kit.stone((0.135, 0.125, 0.112), .6, False)
    bx(gb[0] - .3, y1 + t, 0, gb[0], y1 + 2.6, 5, st); bx(gb[1], y1 + t, 0, gb[1] + .3, y1 + 2.6, 5, st); bx(gb[0], y1 + 2.4, 0, gb[1], y1 + 2.6, 5, st)
    for i in range(8):
        bx(gb[0], y1 + .30 + i * .26, 0, gb[1], y1 + .30 + (i + 1) * .26, .20 * (i + 1), kit.stone((0.165, 0.152, 0.135), .5, False))
    glowing = lamp((u, y1 + 1.5, 3.0), COLD, 46, .2, export=False); glowing["bez"] = 0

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
    views = {"rat_drzwi": ((1.95, -3.45, 2.90), (-4.35, .95, .45), 66), "rat_sala": ((-6.15, -3.45, 2.90), (.05, .75, .60), 58), "rat_tablica": ((2.10, -1.70, 2.75), (-.70, 3.30, .85), 60)}
    return dict(offset=(60, -290, 0), map=(742, 645), ambient=(0.024, 0.021, 0.018), fire=False, solid=list(houses.SOLID), start=(-5.75, 0), occluders=[
        (xi, y0, xi + .2, -2.55), (xi, -1.45, xi + .2, 1.45), (xi, 2.55, xi + .2, y1), (xi + .2, -.1, x1, .1)], cameras={
        "rat_drzwi": cam(*views["rat_drzwi"], (x0, y0, -2.9, y1)),
        "rat_sala": cam(*views["rat_sala"], (-2.9, y0, xi + .1, 1.15)),
        "rat_tablica": cam(*views["rat_tablica"], (-2.9, 1.15, xi + .1, y1)),
        "rat_archiwum": cam((6.05, -3.10, 2.75), (3.55, -1.05, .72), 68, (xi + .1, y0, x1, 0)),
        "rat_gabinet": cam((6.15, .45, 2.75), (4.19, 2.23, 0.5), 69, (xi + .1, 0, x1, y1)),
        **{k + "_po": dict(cam(*views[k]), stan=1) for k in ("rat_drzwi", "rat_sala", "rat_tablica")},
        "rat_przejscie": dict(pos=(.35, 1.10, 1.95), at=(-1.05, 3.9, 1.18), fov=50, zone=[], hold=[], stan=0),
        "rat_drzwi_wylom": dict(cam(*views["rat_drzwi"]), stan=2),
        "rat_przejscie_po": dict(pos=(.35, 1.10, 1.95), at=(-1.05, 3.9, 1.18), fov=50, zone=[], hold=[], stan=1, klatki=(SLIDE, slides_board, SLIDE - 1))})


# --------------------------------------------------------- wieża zegarowa ---
MODULE = .0125                 # promień koła na jeden ząb, więc wszystkie zęby są tej samej wielkości i pasują do siebie
PODIUM = .14
MACHINE = (.45, .75)
HUB = (-.52, -.18, .80)        # wielkie koło: na jego piaście burmistrz zawiesił medalion
MISSING = (.06, -.18, .97)     # tu brakuje koła
WHEELS = ((HUB, 28, 7), (MISSING, 24, 6), ((.53, -.18, .77), 20, 5), ((.68, -.18, 1.16), 16, 4))  # każde kolejne zazębia się z poprzednim
BELL, SWING = (1.75, 1.45, 3.60), 8
_turning = []                  # to, co rusza się w klatkach: bryła, środek, obrót na klatkę w stopniach
_swinging = []                 # i to, co się buja: bryła, oś, wychylenie w stopniach


def moving(where, make, *a):
    """Zapamiętuje nowe bryły jako ruchome. where: lista i dwie liczby, które do niej idą razem z bryłą."""
    before = set(bpy.data.objects)
    make(*a)
    out = [o for o in bpy.data.objects if o not in before]
    where[0].extend((o, *where[1:]) for o in out)


def in_mesh():
    """Obroty kół, przy których zęby trafiają między zęby sąsiada."""
    M = Vector((0, 1, 0)).to_track_quat("Z", "Y").to_matrix()
    e1, e2 = M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0))
    turns = [0.0]
    for (c0, n0, _), (c1, n1, _) in zip(WHEELS, WHEELS[1:]):
        d = (Vector(c1) - Vector(c0)).normalized()
        phi, p0, p1 = math.atan2(d @ e2, d @ e1), 2 * math.pi / n0, 2 * math.pi / n1
        turns.append(phi + math.pi - p1 * (.5 - (phi - turns[-1]) / p0))
    return [math.degrees(t) for t in turns]


def works(gear=False):
    """Mechanizm zegara wieżowego w żelaznej ramie, przodem na południe. Każda oś leży w łożyskach na pionowych szynach. Bez gear dwa łożyska pośrodku są puste i otwarte."""
    ir, br, st = metal((0.060, 0.056, 0.053), .70, .42), metal((0.40, 0.265, 0.080), .70, .34), metal((0.17, 0.165, 0.16), .6, .35)
    old = metal((0.30, 0.20, 0.070), .62, .40)
    top, low = 1.52, .30
    for y in (-.40, .40):  # dwie ramy
        for x in (-1.0, 1.0):
            beam((x, y, 0), (x, y, top), .085, ir); box((x, y, 0), (.20, .16, .05), ir)
            lathe((x, y, top + .03), [(.055, 0), (.06, .03), (.03, .07), (.045, .11), (.0, .15)], br, 14)
        beam((-1.08, y, top), (1.08, y, top), .09, ir); beam((-1.0, y, low), (1.0, y, low), .08, ir)
        for s_ in (-1, 1):  # zastrzały w narożnikach
            sweep([(s_ * (1.0 - .34 * math.sin(k * math.pi / 12)), y, top - .34 + .34 * (1 - math.cos(k * math.pi / 12))) for k in range(7)], .035, .035, ir, (0, 1, 0))
        o = y - .055 if y < 0 else y + .055
        for (x, _, z), n, _ in WHEELS[:3]:  # szyny z łożyskami
            bx(x - .020, y - .022, low, x + .020, y + .022, top, ir)
        x, _, z = WHEELS[3][0]
        bx(x - .020, y - .022, z - .09, x + .020, y + .022, top, ir)
        for i, ((x, _, z), n, _) in enumerate(WHEELS):
            y0, y1 = sorted((y - .04, y + .04))
            bx(x - .062, y0, z - .056, x + .062, y1, z - .022, br)
            for s_ in (-1, 1):  # boki łożyska, między nimi leży czop
                bx(x + s_ * .026, y0, z - .022, x + s_ * .062, y1, z + .024, br)
            if i != 1 or gear:
                bx(x - .062, y0, z + .024, x + .062, y1, z + .048, br)
                for s_ in (-1, 1):
                    lathe((x + s_ * .046, y, z + .048), [(.010, 0), (.010, .014)], st, 6, smooth=False)
            else:  # otwarte łożysko: pokrywa odkręcona, zwisa na jednej śrubie
                shifted(Matrix.Translation((x + .046, y - .045 if y < 0 else y + .045, z + .02)) @ Matrix.Rotation(math.radians(74), 4, "Y"), lambda: bx(-.02, -.012, -.012, .11, .012, .012, br))
    for x in (-1.0, 1.0):
        for z in (top, low):
            beam((x, -.40, z), (x, .40, z), .07, ir)
    turns, way = in_mesh(), 1
    for i, ((c, n, spokes), turn) in enumerate(zip(WHEELS, turns)):
        step, way = way * 180.0 / n, -way  # pół zęba na klatkę, sąsiedzi w przeciwne strony
        if i == 1 and not gear:
            continue
        spin = (_turning, c, step)
        moving(spin, cog, c, n * MODULE, n, .055, br if i in (1, 3) else old, (0, 1, 0), spokes, turn)
        moving(spin, lambda: (rod((c[0], -.47, c[2]), (c[0], .47, c[2]), .021, st, 12), rod((c[0], -.24, c[2]), (c[0], -.12, c[2]), .040, st, 12)))
        if i == 0:  # bęben z liną, na której wisi ciężar
            moving(spin, lathe, (c[0], -.06, c[2]), [(.0, 0), (.17, 0), (.17, .025), (.115, .03), (.115, .27), (.17, .275), (.17, .30), (.0, .30)], timber(OAK, "y"), 24, (0, 1, 0))
            for k in range(8):
                moving(spin, lambda: sweep([(c[0] + .124 * math.cos(2 * math.pi * j / 18), -.015 + .024 * k, c[2] + .124 * math.sin(2 * math.pi * j / 18)) for j in range(18)], .022, .022, flat((0.20, 0.15, 0.085), .95), (0, 1, 0), True))
        if i == 1:  # stożek, który obraca wał do tarczy
            moving(spin, cog, (c[0], .16, c[2]), .11, 12, .05, old, (0, 1, 0), 0)
    rope = flat((0.20, 0.15, 0.085), .95)
    rod((HUB[0] - .124, .10, HUB[2]), (HUB[0] - .124, .10, 4.0), .011, rope, 6)
    # wał do tarczy stoi na mosiężnym łożysku w poprzecznej belce, więc widać, na czym się trzyma
    x = MISSING[0]
    beam((x, -.40, top), (x, .40, top), .075, ir); lathe((x, .245, top - .05), [(.055, 0), (.055, .12), (.035, .14)], br, 16)
    lathe((x, .245, MISSING[2] + .10), [(.0, 0), (.13, 0), (.13, .03), (.05, .06), (.03, .10)], old, 20)
    rod((x, .245, MISSING[2] + .10), (x, .245, 2.18 - PODIUM), .022, st, 12)
    # wahadło: wisi na ostatnim kole, przed ramą
    x, _, z = WHEELS[3][0]
    def pendulum():
        beam((x, -.50, z + .02), (x, -.50, .24), .020, st, .012); lathe((x, -.515, .20), [(.0, -.03), (.10, -.025), (.14, 0), (.10, .025), (.0, .03)], br, 28, (0, 1, 0)); lathe((x, -.52, z), [(.035, 0), (.035, .05)], br, 14, (0, 1, 0))
    moving((_swinging, (x, -.50, z), 7.0), pendulum)


def runs(k):
    """Ustawia ruchome części mechanizmu i dzwon w k-tej klatce. Po ośmiu koła wyglądają znów tak samo, bo mają po cztery zęby na szprychę."""
    if not any("rest_at" in o for o, *_ in _turning + _swinging):
        kit.anchor([o for o, *_ in _turning + _swinging])
        for o, *_ in _turning + _swinging:
            o["rest_at"] = [v for row in o.matrix_world for v in row]
    swing = math.sin(2 * math.pi * k / SWING)
    for objects, turning in ((_turning, True), (_swinging, False)):
        for o, c, a in objects:
            q = o["rest_at"]
            home, at = Matrix([q[i * 4:i * 4 + 4] for i in range(4)]), Matrix.Translation(c)
            o.matrix_world = at @ Matrix.Rotation(math.radians(a * (k if turning else swing)), 4, "Y") @ at.inverted() @ home
    bpy.context.view_layer.update()


def bell():
    """Dzwon z brązu: gruby, wywinięty brzeg, wałki, napis dookoła i korona przykuta do dębowego jarzma."""
    x, y, top = BELL
    z = top - .86
    bronze, worn = metal((0.30, 0.190, 0.075), .60, .36), metal((0.44, 0.300, 0.125), .64, .30)
    outer = [(.405, .0), (.445, .015), (.450, .045), (.425, .085), (.385, .140), (.345, .210), (.315, .290), (.292, .380), (.278, .470), (.268, .540), (.245, .585), (.195, .615), (.10, .630), (.0, .632)]
    lathe((x, y, z), outer, bronze, 56)
    lathe((x, y, z), [(.0, .575), (.17, .56), (.225, .51), (.245, .42), (.265, .31), (.30, .20), (.35, .10), (.395, .02), (.405, .0)], metal((0.085, 0.052, 0.024), .7, .4), 56)
    for h, q in ((.030, .452), (.105, .413), (.125, .398), (.395, .291), (.412, .289), (.545, .268), (.560, .262)):  # wałki
        lathe((x, y, z + h - .008), [(q - .012, 0), (q + .006, .004), (q + .006, .012), (q - .012, .016)], worn, 56)
    words = "VIVOS · VOCO · MORTVOS · PLANGO · "
    for i, t in enumerate(words):
        if t == " ":
            continue
        a = -2 * math.pi * i / len(words)
        ob = text(t, (0, 0, 0), .085, worn, "S", True, .010)
        n = Vector((math.cos(a), math.sin(a), 0))
        ob.matrix_world = Matrix.Translation(Vector((x, y, z + .472)) + n * .282) @ Matrix(((-math.sin(a), 0, n.x, 0), (math.cos(a), 0, n.y, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    for a in (0, math.pi / 2, math.pi / 4, -math.pi / 4):  # korona
        sweep([(x + .095 * math.cos(k) * math.cos(a), y + .095 * math.cos(k) * math.sin(a), z + .625 + .125 * math.sin(k)) for k in (j * math.pi / 8 for j in range(9))], .030, .026, bronze, (0, 0, 1))
    oak = timber((0.135, 0.080, 0.042), "y")
    bx(x - .085, y - .43, top - .075, x + .085, y + .43, top + .085, oak); bx(x - .070, y - .20, top + .085, x + .070, y + .20, top + .130, oak)
    for v in (-.30, -.075, .075, .30):  # żelazne obejmy
        low = z + .66 if abs(v) < .1 else top - .080
        bx(x - .092, y + v - .018, low, x + .092, y + v + .018, top + (.137 if abs(v) < .2 else .092), IRON())
        for q in (-1, 1):
            lathe((x + q * .092, y + v, top), [(.013, 0), (.013, .008), (.006, .013)], IRON(), 8, (q, 0, 0))
    rod((x, y - .56, top), (x, y + .56, top), .022, IRON(), 12)
    # koło i lina, którą kiedyś się dzwoniło
    ring = [(x + .33 * math.cos(k), y - .40, top + .33 * math.sin(k)) for k in (j * math.pi / 16 for j in range(32))]
    sweep(ring, .045, .030, timber(OAK, "x"), (0, 1, 0), True)
    for k in range(4):
        a = k * math.pi / 4
        beam((x - .32 * math.cos(a), y - .40, top - .32 * math.sin(a)), (x + .32 * math.cos(a), y - .40, top + .32 * math.sin(a)), .022, timber(OAK, "x"), .034)


def clapper():
    x, y, top = BELL
    z = top - .86
    rod((x, y, z + .56), (x, y, z + .02), .016, IRON(), 10); lathe((x, y, z - .10), [(.0, 0), (.030, .008), (.058, .045), (.062, .085), (.045, .125), (.018, .150)], IRON(), 20)


PANE = (-1.35, 1.0, 1.42, 1.55)   # okno wieży: środek, szerokość, parapet i wysokość
SMASH = 10                        # tyle klatek leci szkło
_glass = []


def tower_window(f):
    u, w, z, h = PANE
    ir, st = IRON(), kit.stone((0.20, 0.19, 0.175), .5, False)
    for a, b, c, d, out in ((u - w / 2 - .15, u - w / 2, z, z + h, .09), (u + w / 2, u + w / 2 + .15, z, z + h, .09), (u - w / 2 - .20, u + w / 2 + .20, z - .14, z, .16), (u - w / 2 - .20, u + w / 2 + .20, z + h, z + h + .18, .11)):
        f.box(a, b, 0, out, c, d, st)
    cols, rows_ = 3, 4
    moon = glow((0.46, 0.57, 0.72), .42)
    def whole():
        f.box(u - w / 2, u + w / 2, .0, .010, z, z + h, moon)
        for i in range(1, cols):
            f.box(u - w / 2 + w * i / cols - .013, u - w / 2 + w * i / cols + .013, .010, .040, z, z + h, ir)
        for i in range(1, rows_):
            f.box(u - w / 2, u + w / 2, .010, .036, z + h * i / rows_ - .011, z + h * i / rows_ + .011, ir)
    before, lit = set(bpy.data.objects), len(kit.LIGHTS)
    whole()
    for o in set(bpy.data.objects) - before:
        o["bez"] = 2
    def broken():
        rr = random.Random(5)
        f.box(u - w / 2, u + w / 2, .0, .004, z, z + h, glow((0.09, 0.13, 0.20), .16))  # noc
        edge = []  # poszarpany brzeg: szkło zostało tylko przy ramie
        for k in range(26):
            t = k / 26 * 2 * (w + h)
            a, b = (t, 0) if t < w else (w, t - w) if t < w + h else (w - (t - w - h), h) if t < 2 * w + h else (0, h - (t - 2 * w - h))
            edge.append((u - w / 2 + a, z + b))
        for k, (a, b) in enumerate(edge):
            c, d = edge[(k + 1) % len(edge)]
            deep = rr.uniform(.05, .30)
            m = ((a + c) / 2 + (u - (a + c) / 2) * deep * 1.5, (b + d) / 2 + (z + h / 2 - (b + d) / 2) * deep)
            if rr.random() < .86:
                mesh([f.p(a, .012, b), f.p(c, .012, d), f.p(m[0], .014, m[1])], [(0, 1, 2), (2, 1, 0)], moon, "odlamek")
        for a, b, c, d in ((u - w / 6, z, u - w / 6 + .05, z + .34), (u + w / 6, z + h, u + w / 6 - .10, z + h - .30), (u - w / 2, z + h * .25, u - w / 2 + .22, z + h * .25 - .05), (u + w / 2, z + h * .5, u + w / 2 - .16, z + h * .5 + .06), (u - w / 6, z + h, u - w / 6 + .02, z + h - .18), (u + w / 6, z, u + w / 6 + .03, z + .16)):
            beam(f.p(a, .025, b), f.p(c, .14, d), .024, ir)
        for k in range(46):
            q = rr.uniform(.035, .12)
            shape = [(rr.uniform(.5, 1) * q * math.cos(t), rr.uniform(.5, 1) * q * math.sin(t), 0) for t in (0, 1.9 + rr.uniform(-.4, .4), 4.1 + rr.uniform(-.4, .4))]
            from_ = Vector(f.p(u + rr.uniform(-.42, .42), .05, z + rr.uniform(.15, h - .1)))
            to = Vector((from_.x + rr.uniform(-.75, .75), rr.uniform(-1.3, 2.35), .008 + .0004 * k))
            to.x = min(max(to.x, -2.75), -1.0 if to.y > -.02 else .4)
            ob = mesh(shape, [(0, 1, 2), (2, 1, 0)], glow((0.46, 0.57, 0.72), .20), "szklo")
            _glass.append((ob, from_, to, rr.uniform(0, 6.28), Vector((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-1, 1))).normalized(), rr.uniform(6, 16)))
    _glass.clear()
    tagged(2, broken, whole=True)
    bursts(SMASH - 1)
    shine = lamp(f.p(u, .55, z + h * .55), COLD, 26, .5)
    shine.visible_camera = shine.visible_glossy = False  # w wybitym oknie wyglądało jak księżyc za szybą


def bursts(k):
    """Szkło w k-tej klatce: leci łukiem od okna w głąb wieży i zostaje na podłodze."""
    t = .05 + .085 * k
    for ob, a, b, turn, axis, spin in _glass:
        fall = math.sqrt(2 * a.z / 9.8) * 1.12
        q = 1 if k >= SMASH - 1 else min(1.0, t / fall)
        at = a.lerp(b, q)
        at.z = b.z if q >= 1 else a.z - (a.z - b.z) * q * q
        ob.matrix_world = Matrix.Translation(at) @ (Matrix.Rotation(turn, 4, "Z") if q >= 1 else Matrix.Rotation(turn + spin * t, 4, axis))
    bpy.context.view_layer.update()


def wieza():
    """Wieża ratusza (7): komora zegara. Tarczę widać od środka, w mechanizmie brakuje jednego koła, a pod tarczą stoi biurko zegarmistrza."""
    _turning.clear(); _swinging.clear()
    x0, x1, y0, y1, h = -2.9, 2.9, -2.7, 2.7, 4.3
    brick = kit.brick((0.120, 0.062, 0.045), (0.085, 0.046, 0.036), (0.13, 0.12, 0.105), .9)
    s = Shell(x0, x1, y0, y1, h, brick, None, None, (0.070, 0.046, 0.028), (-1.45, 0, 1.45))
    hole, wood = (.80, y0, 2.20, -1.58), planks((0.105, 0.072, 0.045), .22, "y", .7)  # otwór w podłodze na schody w dół
    bx(x0 - .25, y0 - .25, -.1, hole[0], y1 + .25, 0, wood); bx(hole[0], hole[3], -.1, x1 + .25, y1 + .25, 0, wood); bx(hole[2], y0 - .25, -.1, x1 + .25, hole[3], 0, wood)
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
    tagged(0, hands, 187, whole=True); tagged(1, hands, 720, whole=True)
    lamp((x0 + .75, 0, z), COLD, 62, .8); lamp((x0 + .55, 0, .8), COLD, 9, .4)
    # mechanizm na podeście, a od niego wał do tarczy: pionowo w górę i ukośnie do środka wskazówek
    pos, st, br = MACHINE, metal((0.17, 0.165, 0.16), .6, .35), metal((0.40, 0.265, 0.080), .70, .34)
    bx(pos[0] - 1.28, pos[1] - .66, 0, pos[0] + 1.28, pos[1] + .62, PODIUM, planks((0.085, 0.055, 0.032), .18, "x", .6))
    bx(pos[0] - 1.31, pos[1] - .69, 0, pos[0] + 1.31, pos[1] - .66, PODIUM + .015, timber(DARK, "x"))
    M = Matrix.Translation((*pos, PODIUM))
    tagged(0, shifted, M, works, False, whole=True)
    _turning.clear(); _swinging.clear()  # w klatkach rusza się tylko ten, który ma wszystkie koła
    tagged(1, shifted, M, works, True, whole=True)
    for q in (_turning, _swinging):
        q[:] = [(o, tuple(M @ Vector(c)), a) for o, c, a in q]
    block(pos[0] - 1.28, pos[1] - .66, pos[0] + 1.28, pos[1] + .62)
    a, b = Vector((x0 + .05, 0, z)), Vector((pos[0] + MISSING[0], pos[1] + .245, z))
    d = (a - b).normalized()
    rod(b, a, .022, st, 12); cog(b + d * .10, .11, 12, .05, br, tuple(d), 0); lathe(b - Vector((0, 0, .12)), [(.0, 0), (.12, 0), (.12, .03), (.05, .06), (.03, .10)], br, 20)
    m = b.lerp(a, .5)
    rod(m, (m.x, m.y, h), .010, IRON(), 6); lathe(m - d * .05, [(.045, 0), (.045, .10)], br, 14, d)
    # dzwon na jarzmie pod belką
    beam((1.75, y0, 3.86), (1.75, y1, 3.86), .20, timber((0.095, 0.056, 0.031), "y"))
    moving((_swinging, BELL, 15.0), bell); moving((_swinging, BELL, 6.0), clapper)
    for y in (BELL[1] - .52, BELL[1] + .52):  # wieszaki, w których obraca się jarzmo
        bx(BELL[0] - .05, y - .02, BELL[2] - .07, BELL[0] + .05, y + .02, 3.80, IRON()); lathe((BELL[0], y - .035, BELL[2]), [(.0, 0), (.055, 0), (.055, .07), (.0, .07)], BRASS(), 16, (0, 1, 0))
    # okno w północnej ścianie: całe albo wybite, a szkło leży wtedy na podłodze
    for o in bpy.data.objects:  # po uruchomieniu zegara mechanizm chodzi też wtedy, gdy okno jest już wybite
        if o.get("stan") == 1:
            del o["stan"]; o["bez"] = 0
    for l in kit.LIGHTS:
        if l.get("stan") == 1:
            del l["stan"]; l["bez"] = 0
    tower_window(s.N)
    # schody w dół przy południowej ścianie: prawdziwy otwór, a z dołu bije światło z sali. Schodzi się od wschodu, przodem do kamery, więc widać stopnie
    pit, step = kit.stone((0.150, 0.138, 0.122), .6, False), kit.stone((0.215, 0.198, 0.175), .5, False)
    far = hole[0] - 1.6
    bx(far, hole[3], -3.2, hole[2] + .2, hole[3] + .2, -.1, pit); bx(far, y0 - .2, -3.2, hole[2] + .2, y0, -.1, pit); bx(hole[2], y0, -3.2, hole[2] + .2, hole[3], -.1, pit); bx(far - .2, y0, -3.2, far, hole[3], -.1, pit)
    for i in range(11):
        x = hole[2] - .28 * i
        bx(x - .28, y0, -3.2, x, hole[3], -.19 * (i + 1), step); bx(x - .28, y0, -.19 * (i + 1) - .035, x - .235, hole[3], -.19 * (i + 1) + .004, timber(OAK, "y"))
    lamp((hole[0] + .10, (y0 + hole[3]) / 2, -.50), LAMP, 46, .12, export=False)
    dk = timber(DARK, "z")
    bx(hole[0] - .10, y0, -.10, hole[0], hole[3] + .08, .03, timber(DARK, "y")); bx(hole[0] - .10, hole[3], -.10, hole[2] + .04, hole[3] + .08, .03, timber(DARK, "x")); bx(hole[2], y0, -.10, hole[2] + .10, hole[3] + .08, .012, timber(OAK, "y"))
    for x, y in ((hole[0] - .05, hole[3] + .04), (hole[2], hole[3] + .04), (hole[0] - .05, y0 + .06)):
        beam((x, y, 0), (x, y, .98), .08, dk)
        lathe((x, y, .98), [(.05, 0), (.055, .02), (.02, .05), (.04, .08), (.0, .12)], timber(OAK, "z"), 12)
    for q in (.50, .90):  # cienkie poręcze, przez które widać schody
        rod((hole[0] - .05, hole[3] + .04, q), (hole[2], hole[3] + .04, q), .014, IRON(), 8); rod((hole[0] - .05, y0, q), (hole[0] - .05, hole[3] + .04, q), .014, IRON(), 8)
    lathe((x1 - .02, -2.1, 1.70), [(.05, 0), (.05, .02), (.02, .05)], IRON(), 10, (-1, 0, 0)); beam((x1, -2.1, 1.74), (x1 - .24, -2.1, 1.74), .022, IRON())
    lathe((x1 - .24, -2.1, 1.44), [(.05, 0), (.055, .02), (.05, .20), (.02, .27)], glow((1.0, 0.62, 0.26), 8.0), 10).visible_shadow = False
    lathe((x1 - .24, -2.1, 1.66), [(.10, 0), (.03, .07)], IRON(), 10); lamp((x1 - .34, -2.1, 1.50), LAMP, 26, .08)
    block(hole[0] - .12, y0, hole[2] - .06, hole[3] + .10)
    # biurko pod tarczą: tu ktoś zostawił klucz sztygara i naboje, więc blat jest w tym miejscu pusty
    placed(x0 + .36, -.98, 90, table_set, 1.35, .64, .78); block(x0, -1.68, x0 + .70, -.28)
    oil_lamp(x0 + .22, -1.50, .78, 24); rooms.chair(-1.93, -.92, -100); block(-2.15, -1.15, -1.70, -.68)
    box((x0 + .20, -.98, .78), (.24, .34, .035), flat((0.10, 0.030, 0.022), .7), 4); box((x0 + .20, -.98, .815), (.22, .31, .012), flat((0.46, 0.42, 0.31), .9, .1, .3), 4)
    paper(x0 + .47, -1.06, .782, 20); paper(x0 + .20, -.50, .782, 78)
    # warsztat zegarmistrza, części, ciężary
    placed(1.55, y1 - .34, 0, table_set, 1.6, .62, .82); block(.72, y1 - .68, 2.42, y1)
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
    kit.coil(-2.3, -2.25, 0, .30, 4); kit.crate(-1.62, -2.32, 0, .56, 14); block(x0, y0, -1.25, -1.90)
    for i in range(6):
        a = i * 1.05
        sweep([(-.15 + .22 * math.cos(a + k * .5), -2.35 + .16 * math.sin(a + k * .5), .03 + .02 * (i % 3)) for k in range(5)], .012, .012, flat((0.15, 0.11, 0.06), .95))
    s.S.box(-.85, -.45, .0, .006, 1.35, 1.80, flat((0.44, 0.40, 0.29), .9, .1, .3))
    for i in range(6):
        s.S.box(-.80, -.53 - .02 * (i % 3), .006, .008, 1.71 - i * .055, 1.716 - i * .055, flat((0.08, 0.06, 0.05)))
    rr = random.Random(9)
    for i in range(14):
        heap((rr.uniform(-2.0, .6), rr.uniform(-2.3, -.2), 0), rr.uniform(.02, .06), .012, flat((0.30, 0.29, 0.26), .95), i)
    for i in range(5):
        paper(-1.5 + i * .5, -1.35 - .4 * math.sin(i * 2), .006 + .001 * i, 47 * i)
    hanging_lamp(-.35, -1.55, 2.75, h, 36)
    A, B = ((2.55, -1.20, 3.05), (-1.25, .30, .95), 68), ((-2.45, -2.15, 2.95), (1.15, -.55, .45), 68)
    near = dict(pos=(-.30, -1.62, 1.55), at=(.36, .55, .98), fov=52, zone=[], hold=[], fill=[((.2, -1.1, 1.9), LAMP, 16)])
    low = dict(pos=(-1.25, -2.45, 1.35), at=(-.15, -.10, .45), fov=50, zone=[], hold=[], stan=1, fill=[((-.6, -1.2, 1.7), LAMP, 16)])
    top = dict(pos=(.12, -.62, 2.42), at=(1.72, 1.42, 3.22), fov=44, zone=[], hold=[], stan=1, fill=[((.55, -.10, 2.55), LAMP, 34), ((2.65, .35, 3.3), COLD, 12), ((1.3, 1.1, 1.9), LAMP, 6)])
    pane = dict(pos=(-2.25, -2.25, 1.62), at=(-1.12, 2.7, 1.86), fov=54, zone=[], hold=[], fill=[((-1.0, -1.2, 2.2), LAMP, 14)])
    return dict(offset=(120, -290, 0), map=(728, 645), ambient=(0.022, 0.024, 0.028), fire=False, solid=list(houses.SOLID), start=(2.45, -1.12), cameras={
        "wieza_tarcza": cam(*A, (x0, y0, .15, y1)), "wieza_warsztat": cam(*B, (.15, y0, x1, y1)),
        "wieza_tarcza_po": dict(cam(*A), stan=1), "wieza_warsztat_po": dict(cam(*B), stan=1),
        "wieza_mechanizm": near, "wieza_mechanizm_po": dict(near, stan=1, klatki=(SWING, runs)),
        "wieza_dzwon": dict(top, klatki=(SWING, runs)), "wieza_medal": low,
        "wieza_okno": dict(pane, stan=1), "wieza_okno_szklo": dict(pane, stan=2, klatki=(SMASH, bursts, SMASH - 1)),
        "wieza_tarcza_szklo": dict(cam(*A), stan=2), "wieza_warsztat_szklo": dict(cam(*B), stan=2)})


# -------------------------------------------------------------------- 16 ---
def cutters():
    """Nożyce do łańcuchów, na ścianie, rączkami w dół."""
    red, ir = flat((0.20, 0.030, 0.020), .55, .3, .5), metal((0.12, 0.12, 0.125), .7, .4)
    for s_ in (-1, 1):
        rod((s_ * .10, -.03, -.55), (s_ * .025, -.03, -.05), .016, red, 10); rod((s_ * .102, -.03, -.56), (s_ * .085, -.03, -.42), .022, flat((0.02, 0.02, 0.02)), 10)
        mesh([(s_ * a, y, b) for y in (-.045, -.015) for a, b in ((.0, -.07), (.045, -.05), (.05, .05), (.02, .15), (.004, .08))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], ir, "szczeka")
    lathe((0, -.045, 0), [(.022, 0), (.018, .010)], BRASS(), 12, (0, -1, 0))


def flight(n, run, up, w, top_rail=True, side=None):
    """Bieg schodów w górę, na wschód od (0, 0), przy ścianie po północnej stronie (y = w). Od południa zabudowany bok i balustrada."""
    side = side or planks((0.105, 0.070, 0.042), .16, "z", .6)
    wd, dk, rail = timber(OAK, "y"), timber(DARK, "y"), timber(DARK, "x")
    for i in range(n):
        x, z = i * run, (i + 1) * up
        bx(x - .035, -.03, z - .045, x + run + .005, w, z, wd); bx(x, 0, z - up, x + .03, w, z - .045, dk); bx(x, .01, 0, x + run, .06, z - .045, side)
        for u in (.06, .19):
            beam((x + u, .03, z), (x + u, .03, z + .80 + (u - .13) / run * up), .030, timber(OAK, "z"))
    beam((0, .03, up * .5 + .84), (n * run, .03, n * up + up * .5 + .82), .055, rail, .07); beam((0, .0, .05), (n * run, .0, n * up), .03, rail, .22)
    bx(-.06, -.02, 0, .04, .08, 1.12, timber(DARK, "z")); lathe((-.01, .03, 1.12), [(.05, 0), (.065, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 14)


def sztygar():
    """Dom sztygara (16), parter: sień z salonikiem i schodami na piętro, za nią kuchnia, a od wschodu warsztat na całą głębokość domu. Drzwi od południa."""
    x0, x1, y0, y1, h, xi, yi = -5.4, 5.4, -4.2, 4.2, 2.7, 1.3, .75
    logs_ = lambda ax: planks((0.130, 0.086, 0.052), .26, ax, .75)
    s = Shell(x0, x1, y0, y1, h, logs_, old_floor((0.105, 0.070, 0.042), .24), None, None)
    # sufit z otworem na schody
    sx, sy, n, run, up = -4.36, -3.75, 11, .265, .255
    oy0, oy1 = sy + 4 * run, sy + n * run
    cl, bm = planks((0.10, 0.063, 0.036), .2, "x"), timber((0.095, 0.056, 0.031), "y")
    bx(sx, y0 - .25, h, x1 + .25, y1 + .25, h + .1, cl); bx(x0 - .25, y0 - .25, h, sx, oy0, h + .1, cl); bx(x0 - .25, oy1, h, sx, y1 + .25, h + .1, cl)
    for x in (sx + .08, -2.4, -.5, 3.3):
        bx(x - .08, y0, h - .17, x + .08, y1, h, bm)
    shaft = planks((0.090, 0.060, 0.036), .22, "y", .7)
    bx(x0 - .2, oy0, h + .2, x0, oy1, 4.9, shaft); bx(sx, oy0, h + .1, sx + .1, oy1, 4.9, shaft); bx(x0, oy0 - .1, h + .1, sx, oy0, 4.9, shaft); bx(x0, oy0, 4.9, sx, oy1 + 1, 5, shaft); bx(x0, oy1 + .9, h + .1, sx, oy1 + 1, 4.9, shaft)
    shifted(Matrix.Translation((sx, sy, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), flight, n, run, up, sx - x0); block(x0, sy + .10, sx + .10, oy1 + .04)
    # ścianki: kuchnia od północy, warsztat od wschodu
    pl = planks((0.115, 0.076, 0.046), .22, "z", .7)
    wall(x0, yi, xi, yi + .12, h, pl, [(-1.35, -.25, 2.08)]); doorway(-1.35, -.25, yi + .06, .10, 2.08)
    wall(xi, y0, xi + .12, y1, h, pl, [(-2.35, -1.25, 2.08), (2.35, 3.45, 2.08)]); doorway(-2.35, -1.25, xi + .06, .10, 2.08, "y"); doorway(2.35, 3.45, xi + .06, .10, 2.08, "y")
    rooms.door(s.S, -2.3)
    # sień: ława, wieszak, fotel przy oknie i kredens ze zdjęciami
    placed(-.45, y0, 180, lambda: hall_bench(1.5)); block(-1.25, y0, .35, y0 + .50)
    rug(-1.55, -1.65, 2.6, 1.6, (0.075, 0.045, 0.030)); hanging_lamp(-1.7, -1.75, 2.12, h, 46)
    s.S.box(.55, 1.2, 0, .04, 1.62, 1.74, timber(OAK, "x")); curtain(s.S, .62, 1.02, .75, 1.68, cloth((0.045, 0.050, 0.038)), 3, .12)
    lathe((1.10, y0 + .16, 1.72), [(.15, 0), (.13, .012), (.125, .05), (.09, .11), (.03, .14)], metal((0.36, 0.25, 0.05), .62, .5), 16)
    soft((.72, y0 + .30, 0), (.12, .30, .20), flat((0.035, 0.026, 0.020), .6), 12, .04); soft((.92, y0 + .32, 0), (.12, .30, .20), flat((0.035, 0.026, 0.020), .6), -6, .04)
    I = Face("S", yi)  # południowa strona ścianki kuchennej
    placed(-3.0, yi, 0, cabinet, 1.5, .92, .46, None, 3); block(-3.78, yi - .50, -2.22, yi)
    frame(I, -3.0, 1.35, .70, .52, flat((0.24, 0.19, 0.13), .6, .3, .8)); frame(I, -2.25, 1.45, .30, .38, flat((0.20, 0.19, 0.14), .6, .3, .8))
    rooms.candle(-3.45, yi - .22, .92, .12, 9); tin(-2.62, yi - .20, .92, .05, .08, (0.25, 0.17, 0.05))
    placed(.62, .05, -32, rooms.armchair, 0, 0, 0); block(.16, -.40, 1.08, .52)
    blood(-.80, -.35, .34, 4); smear((-.8, -.35), (-.85, 2.1), .30, 9); warped(((-3.1, -1.4, 1.0, 88, 1.3), (.2, -2.3, .9, 4, 1.2)))
    for i, (x, y) in enumerate(((-2.7, -2.7), (-.2, -1.2), (-1.9, -.4))):
        paper(x, y, .014 + .001 * i, 59 * i)
    # kuchnia: piec, stół, kredens, nieumyte naczynia
    shifted(Matrix.Translation((-4.55, 3.45, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), rooms.stove, 0, 0); block(-5.15, 2.85, -3.95, y1)
    shifted(Matrix.Translation((-5.05, 2.05, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"), rooms.logs, 0, 0, 5); block(x0, 1.75, -4.70, 2.40)
    placed(-2.35, 2.45, 4, table_set, 1.55, .85); block(-3.18, 1.98, -1.52, 2.92)
    for x, y, q in ((-2.75, 1.65, 176), (-1.95, 3.25, 8)):
        rooms.chair(x, y, q); block(x - .24, y - .24, x + .24, y + .24)
    houses.plate(-2.75, 2.30, .76); houses.plate(-2.0, 2.62, .76); tin(-2.42, 2.72, .76, .045, .09, (0.20, 0.20, 0.19)); bottle(-2.2, 2.22, .76, (0.03, 0.018, 0.01)); oil_lamp(-2.5, 2.52, .76, 24)
    heap((-2.75, 2.30, .775), .06, .03, kit.salt(), 3)
    placed(-.35, y1, 0, cabinet, 1.5, .88, .48, None, 3); block(-1.15, y1 - .54, .45, y1)
    lathe((-.75, y1 - .24, .88), [(.16, 0), (.19, .09), (.20, .09), (.17, .01)], metal((0.24, 0.235, 0.22), .55, .4), 18); jar(-.2, y1 - .20, .88, .055, .17, kit.salt()); jar(.05, y1 - .22, .88, .055, .17, flat((0.18, 0.07, 0.03), .6))
    placed(-.35, y1, 0, lambda: shelf(1.4, 1.55, .22, timber(OAK, "x")))
    for i in range(5):
        tin(-.90 + i * .27, y1 - .11, 1.58, .048, .10 + .02 * (i % 2), ((0.25, 0.05, 0.03), (0.06, 0.10, 0.08), (0.30, 0.26, 0.16))[i % 3])
    boards(s.N, -2.35, 1.05, 1.0, 1.05, 4); lamp((-2.35, y1 - .34, 1.6), COLD, 6, .3); hanging_lamp(-.55, 2.3, 2.12, h, 24)
    barrel_ = lathe((.85, 3.72, 0), [(.24, 0), (.29, .30), (.29, .45), (.24, .76), (.20, .76), (.20, .70), (.0, .70)], planks((0.13, 0.085, 0.05), .10, "z"), 18); barrel_.name = "beczka"; heap((.85, 3.72, .68), .19, .07, kit.salt(), 4); block(.55, 3.42, 1.16, y1)
    # warsztat: długi stół pod wschodnią ścianą, tablica z narzędziami, regały i skrzynie z częściami
    wd = timber((0.115, 0.075, 0.042), "y")
    bx(x1 - .74, -3.25, .80, x1 - .02, -.35, .88, wd)
    for y in (-3.15, -1.8, -.50):
        for x in (x1 - .68, x1 - .10):
            beam((x, y, 0), (x, y, .80), .08, wd)
    bx(x1 - .72, -3.18, .22, x1 - .06, -.44, .26, wd); block(x1 - .80, -3.32, x1, -.28)
    ir = metal((0.10, 0.10, 0.105), .7, .4)
    box((x1 - .50, -.80, .88), (.16, .24, .16), ir); rod((x1 - .72, -.80, .96), (x1 - .30, -.80, .96), .016, ir); rod((x1 - .72, -.90, .96), (x1 - .72, -.70, .96), .010, ir)  # imadło
    rr = random.Random(6)
    for i in range(14):
        lathe((rr.uniform(x1 - .66, x1 - .14), rr.uniform(-2.75, -1.15), .88), [(.018, 0), (.018, .012), (.008, .014)], ir, 8)
    box((x1 - .42, -2.60, .88), (.32, .22, .16), flat((0.13, 0.030, 0.022), .6), 8); oil_lamp(x1 - .30, -3.02, .88, 20)
    s.E.box(-3.05, -.75, 0, .025, 1.12, 2.02, planks((0.105, 0.068, 0.040), .15, "y", .6))
    for u, L in ((-2.80, .34), (-2.58, .42), (-2.38, .28), (-1.00, .30)):  # narzędzia
        rod(s.E.p(u, .05, 1.85), s.E.p(u, .05, 1.85 - L), .014, timber(OAK, "z"), 8); box(s.E.p(u, .05, 1.80), (.05, .14, .06), ir)
    cog(s.E.p(-2.02, .04, 1.62), .13, 14, .03, metal((0.20, 0.13, 0.06), .8, .5), (1, 0, 0), 4)
    s.E.box(-1.72, -1.38, .025, .030, 1.18, 1.92, flat((0.14, 0.10, 0.065), .95))  # jaśniejszy ślad po nożycach
    tagged(0, shifted, Matrix.Translation((x1 - .03, -1.55, 1.62)) @ Matrix.Rotation(math.radians(-90), 4, "Z"), cutters, whole=True)
    placed(x1, 1.75, -90, lambda: rooms.bookcase(-1.0, 1.0, 0, 2.1, .42, 31, .75)); block(x1 - .50, .70, x1, 2.80)
    for i in range(7):
        cog((x1 - .22, .95 + .27 * i, .62 + .42 * (i % 3)), .09, 10, .04, metal((0.20, 0.14, 0.07), .8, .5), (1, 0, 0), i)
    for k, (x, y, z, q, a) in enumerate(((4.75, 3.72, 0, .62, 8), (4.05, 3.78, 0, .55, -12), (4.70, 3.74, .62, .46, 20), (2.05, y0 + .45, 0, .60, 5), (2.70, y0 + .42, 0, .50, -9), (2.20, y0 + .44, .60, .44, 16))):
        box((x, y, z), (q, q * .92, q), planks((0.12, 0.080, 0.048), .13, "x", .7), a)
    block(3.68, 3.38, x1, y1); block(1.72, y0, 3.02, y0 + .78)
    sweep([(3.0 + .02 * k, 3.86 + .30 * math.cos(k * .7), .06 + .012 * k) for k in range(26)], .035, .035, metal((0.12, 0.12, 0.13), .55))  # zwój łańcucha
    boards(s.E, 3.35, 1.0, .85, 1.0, 9); lamp((x1 - .34, 3.35, 1.5), COLD, 6, .3); boards(s.S, 3.6, 1.05, 1.0, 1.0, 12); lamp((3.6, y0 + .34, 1.55), COLD, 6, .3)
    hanging_lamp(3.35, -1.75, 2.05, h, 36); hanging_lamp(3.15, 2.35, 2.10, h, 28)
    garment(2.55, .55, 30, (0.055, 0.060, 0.072), 4, .9)
    for i, (x, y) in enumerate(((2.05, 1.35), (3.4, -.35), (3.9, -3.4))):
        paper(x, y, .012 + .001 * i, 59 * i)
    block(.45, .87, 1.30, 1.32)                 # kąt pod samą kamerą, w którym nie byłoby widać Marka
    return dict(offset=(180, -290, 0), map=(745, 130), ambient=(0.022, 0.019, 0.016), fire=True, solid=list(houses.SOLID), start=(-2.3, -3.40), occluders=[
        (xi, y0, xi + .12, -2.35), (xi, -1.25, xi + .12, 2.35), (xi, 3.45, xi + .12, y1), (x0, yi, -1.35, yi + .12), (-.25, yi, xi, yi + .12)], cameras={
        "szt_drzwi": cam((-3.50, .42, 2.46), (.15, -2.95, .62), 66, (x0, y0, xi + .06, -1.35)),  # widać i drzwi wejściowe, i przejście do warsztatu
        "szt_schody": cam((1.05, -3.70, 2.45), (-3.30, -.70, 1.05), 60, (x0, -1.35, xi + .06, yi + .06)),
        "szt_kuchnia": cam((1.05, 1.10, 2.45), (-1.36, 3.33, 0.5), 76, (x0, yi + .06, xi + .06, y1)),
        "szt_warsztat": cam((1.65, .95, 2.48), (4.02, -2.11, 0.5), 66, (xi + .06, y0, x1, .20)), "szt_warsztat_po": dict(cam((1.65, .95, 2.48), (4.02, -2.11, 0.5), 66), stan=1),
        "szt_magazyn": cam((1.65, -.55, 2.45), (3.65, 2.08, 0.5), 66, (xi + .06, .20, x1, y1))})


def sztygar_gora():
    """Dom sztygara (16), piętro: korytarz ze schodami, sypialnia sztygara z biurkiem i pokój wnuczki."""
    x0, x1, y0, y1, h, xi, yi = -4.6, 4.8, -3.6, 3.6, 2.6, -1.55, .10
    logs_, wd = lambda ax: planks((0.125, 0.084, 0.052), .26, ax, .75), old_floor((0.110, 0.073, 0.044), .22)
    s = Shell(x0, x1, y0, y1, h, logs_, None, None, beams=(-1.95, .2, 2.0, 3.6))
    # otwór na schody pod zachodnią ścianą: wchodzi się nimi na północ
    ox, ey, n, run, up = -3.56, .55, 11, .265, .255
    oy = ey - n * run - .10
    bx(ox, y0 - .25, -.1, x1 + .25, y1 + .25, 0, wd); bx(x0 - .25, ey, -.1, ox, y1 + .25, 0, wd); bx(x0 - .25, y0 - .25, -.1, ox, oy, 0, wd)
    low = planks((0.100, 0.066, 0.040), .22, "y", .7)
    bx(x0 - .2, oy - .2, -3, x0, ey + .2, .01, low); bx(ox, oy, -3, ox + .1, ey, -.1, low); bx(x0, oy - .1, -3, ox, oy, -.1, low); bx(x0, oy, -3, ox, ey, -2.9, wd)
    bx(ox - .02, oy, -.24, ox + .05, ey, .005, timber(DARK, "y")); bx(x0, ey - .03, -.045, ox, ey + .10, .006, timber(OAK, "x")); bx(x0, ey, -.24, ox, ey + .05, -.045, timber(DARK, "x"))
    for i in range(n):
        y, z = ey - i * run, -(i + 1) * up
        bx(x0, y - run - .035, z - .045, ox - .02, y + .01, z, timber(tuple(v * 1.15 for v in OAK), "x")); bx(x0, y - run, z - up, ox - .02, y - run + .03, z - .045, timber(DARK, "x"))
    for y in (oy, oy + 1.0, oy + 2.0, ey):
        beam((ox + .02, y, 0), (ox + .02, y, 1.0), .085, timber(DARK, "z")); lathe((ox + .02, y, 1.0), [(.05, 0), (.065, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 14)
    beam((ox + .02, oy, .92), (ox + .02, ey, .92), .06, timber(DARK, "y"), .08); beam((x0, oy, .92), (ox + .02, oy, .92), .06, timber(DARK, "x"), .08)
    for i in range(17):
        beam((ox + .02, oy + .16 + i * .17, 0), (ox + .02, oy + .16 + i * .17, .90), .030, timber(OAK, "z"))
    for i in range(5):
        beam((x0 + .14 + i * .17, oy, 0), (x0 + .14 + i * .17, oy, .90), .030, timber(OAK, "z"))
    block(x0, oy - .08, ox + .08, ey - .14); lamp((x0 + .5, -1.6, .2), LAMP, 7, .15); oil_lamp(x0 + .10, -2.05, -1.35, 16); bx(x0, -2.15, -1.39, x0 + .22, -1.95, -1.35, timber(OAK, "y"))
    # ścianki i dwoje drzwi
    pl = planks((0.120, 0.080, 0.050), .20, "z", .65)
    wall(xi, y0, xi + .12, y1, h, pl, [(-1.95, -.90, 2.05), (1.35, 2.40, 2.05)]); doorway(-1.95, -.90, xi + .06, .10, 2.05, "y"); doorway(1.35, 2.40, xi + .06, .10, 2.05, "y")
    wall(xi + .12, yi, x1, yi + .12, h, pl, [])
    # korytarz
    rug(-2.45, .2, .95, 3.6, (0.060, 0.048, 0.034)); hanging_lamp(-2.5, 1.2, 2.02, h, 32)
    placed(-3.0, y1, 0, cabinet, 1.15, .90, .44, None, 2); block(-3.62, y1 - .48, -2.38, y1); rooms.candle(-3.35, y1 - .2, .90, .10, 8); frame(s.N, -3.0, 1.35, .55, .42, flat((0.24, 0.19, 0.13), .6, .3, .8))
    boards(s.W, 2.1, 1.0, .9, 1.05, 14); lamp((x0 + .34, 2.1, 1.55), COLD, 6, .3)
    soft((-1.80, .72, 0), (.10, .22, .12), flat((0.12, 0.03, 0.03), .6), 5, .04); soft((-1.80, .56, 0), (.10, .22, .12), flat((0.12, 0.03, 0.03), .6), -4, .04)  # małe buciki
    # sypialnia sztygara (południowy wschód): łóżko, biurko z zeszytem pod oknem, szafa
    placed(x1 - .04, yi - .03, 180, lambda: rooms.bed(0, 0)); block(x1 - 2.12, yi - 1.12, x1, yi)
    P = Face("S", yi)
    ink = flat((0.32, 0.02, 0.015), .8)
    for i in range(9):  # kreski nad łóżkiem
        P.beam(3.1 + .09 * i, 1.30, 3.12 + .09 * i, 1.48, .014, ink, .008)
    P.beam(3.80, 1.42, 3.92, 1.36, .014, ink, .010)
    dx, dy = 1.25, y0 + .37
    placed(dx, dy, 180, table_set, 1.45, .66); block(dx - .80, y0, dx + .80, y0 + .74)
    shifted(Matrix.Translation((dx - .10, dy + .04, .76)) @ Matrix.Rotation(math.radians(183), 4, "Z"), lambda: (box((0, 0, 0), (.40, .28, .014), flat((0.05, 0.03, 0.02), .7)), box((-.095, 0, .014), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25)), box((.095, 0, .014), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25))))
    oil_lamp(dx + .52, dy - .06, .76, 22); tin(dx - .55, dy - .10, .76, .04, .09, (0.20, 0.20, 0.19)); bottle(dx + .30, dy - .16, .76, (0.03, 0.018, 0.01))
    rooms.chair(dx, dy + .72, 4); block(dx - .24, dy + .48, dx + .24, dy + .96)
    frame(s.S, dx - .45, 1.45, .34, .26, flat((0.26, 0.21, 0.14), .6, .3, .8)); frame(s.S, dx + .10, 1.40, .26, .34, flat((0.20, 0.19, 0.14), .6, .3, .8))
    boards(s.S, 3.05, 1.05, .95, 1.05, 21); lamp((3.05, y0 + .34, 1.6), COLD, 7, .3); boards(s.E, -2.2, 1.05, .9, 1.05, 8); lamp((x1 - .34, -2.2, 1.6), COLD, 6, .3)
    placed(4.25, y0, 180, cabinet, .95, 1.85, .52, None, 2); block(3.75, y0, x1, y0 + .58)
    rug(2.1, -1.55, 2.2, 1.4, (0.040, 0.052, 0.060)); garment(.35, -.75, 70, (0.055, 0.060, 0.072), 6, .9); hanging_lamp(1.6, -1.45, 2.02, h, 24)
    # pokój wnuczki (północny wschód): małe łóżko, konik, rysunki, a na podłodze klocki z numerami
    placed(x1 - .04, y1 - .02, 180, lambda: rooms.bed(0, 0, 1.55, .80)); block(x1 - 1.66, y1 - .95, x1, y1)
    soft((x1 - .42, y1 - .42, .56), (.16, .14, .16), cloth((0.16, 0.10, 0.055)), 20, .05); soft((x1 - .42, y1 - .42, .70), (.13, .12, .12), cloth((0.16, 0.10, 0.055)), 20, .05)  # miś
    N = s.N
    pg, green, ink2 = flat((0.55, 0.51, 0.40), .9, .1, .2), flat((0.05, 0.16, 0.07), .8), flat((0.04, 0.03, 0.03), .8)
    def drawing(f, u, z, w, hh):
        f.box(u - w / 2, u + w / 2, 0, .006, z, z + hh, pg)
    drawing(N, 1.15, 1.10, .84, .62)  # hydra: tułów i dwanaście głów w dwóch rzędach
    body = [N.p(1.15 + .20 * math.cos(q), .010, 1.20 + .08 * math.sin(q)) for q in (2 * math.pi * k / 16 for k in range(16))]
    mesh(body, [tuple(range(16))], green, "tulow")
    for k in range(12):
        u, z = 1.15 + .125 * (k % 6 - 2.5), 1.58 - .15 * (k // 6)
        N.beam(1.15 + .05 * (k % 6 - 2.5), 1.25, u, z - .02, .012, green, .012)
        mesh([N.p(u + .040 * math.cos(q), .014, z + .032 * math.sin(q)) for q in (2 * math.pi * j / 12 for j in range(12))], [tuple(range(12))], green, "glowa")
        N.beam(u - .012, z + .010, u - .010, z + .012, .008, ink2, .018); N.beam(u + .010, z + .010, u + .012, z + .012, .008, ink2, .018)
    drawing(N, .25, 1.30, .30, .38); N.beam(.18, 1.36, .18, 1.52, .012, ink2, .010); N.beam(.32, 1.36, .32, 1.46, .012, flat((0.30, 0.03, 0.02), .8), .010)
    for u in (.18, .32):
        z = 1.545 if u < .2 else 1.485
        mesh([N.p(u + .025 * math.cos(q), .012, z + .025 * math.sin(q)) for q in (2 * math.pi * j / 10 for j in range(10))], [tuple(range(10))], ink2, "glowka")
    placed(.75, y1 - .28, 0, table_set, .90, .50, .56); block(.26, y1 - .56, 1.24, y1); oil_lamp(1.05, y1 - .20, .56, 18)
    for i in range(4):  # kredki i kartki
        rod((.45 + .06 * i, y1 - .40, .568), (.52 + .06 * i, y1 - .28, .568), .006, flat(((0.35, 0.03, 0.02), (0.04, 0.16, 0.07), (0.05, 0.07, 0.25), (0.40, 0.28, 0.04))[i], .6), 6)
    box((.78, y1 - .34, .562), (.22, .16, .002), pg, 12)
    rooms.window(s.E, 1.75, 1.0, .85, 1.05, (0.12, 0.055, 0.050)); lamp((x1 - .34, 1.75, 1.55), COLD, 9, .3)
    placed(2.35, y1, 0, cabinet, .80, .95, .42, None, 2); block(1.92, y1 - .46, 2.78, y1)
    rug(1.9, 1.75, 2.0, 1.3, (0.10, 0.045, 0.050)); hanging_lamp(1.7, 1.65, 2.02, h, 26)
    for i, (x, y, a) in enumerate(((2.45, 1.25, 20), (2.62, 1.38, -30), (2.30, 1.48, 55), (2.48, 1.30, 8))):  # klocki
        z = .11 if i == 3 else .012
        box((x, y, z), (.10, .10, .10), flat(((0.30, 0.05, 0.03), (0.06, 0.10, 0.20), (0.34, 0.24, 0.05), (0.07, 0.16, 0.08))[i], .7), a)
    wdh = timber((0.16, 0.095, 0.05), "x")  # konik na biegunach
    def horse():
        for q in (-.13, .13):
            sweep([(.42 * math.sin(a), q, .38 - .36 * math.cos(a)) for a in (-.95 + .19 * k for k in range(11))], .03, .04, wdh, (0, 1, 0))
            for x in (-.18, .18):
                beam((x, q, .05), (x * .8, q * .6, .42), .04, wdh)
        soft((0, 0, .40), (.50, .18, .20), cloth((0.24, 0.20, 0.15), .8), 0, .07); beam((.20, 0, .50), (.34, 0, .78), .11, wdh); box((.40, 0, .74), (.24, .10, .11), wdh)
    placed(-.85, 2.95, -38, horse); block(-1.20, 2.55, -.45, y1)
    block(-3.05, y0, -1.55, y0 + .15); block(4.50, yi + .12, x1, .56)      # tuż pod kamerami nie byłoby widać Marka
    return dict(offset=(300, -290, 0), map=(745, 130), ambient=(0.022, 0.019, 0.017), fire=False, solid=list(houses.SOLID), start=(-4.05, 1.05), occluders=[
        (xi, y0, xi + .12, -1.95), (xi, -.90, xi + .12, 1.35), (xi, 2.40, xi + .12, y1), (xi, yi, x1, yi + .12)], cameras={
        "szg_schody": cam((-3.05, -3.30, 2.50), (-3.31, -1.47, .5), 76, (x0, y0, xi + .06, .95)),
        "szg_korytarz": cam((-1.80, -1.05, 2.42), (-3.05, 2.60, .55), 62, (x0, .95, xi + .06, y1)),
        "szg_sypialnia": cam((4.50, -.25, 2.42), (.55, -2.85, .45), 62, (xi + .06, y0, 2.0, yi + .06)),
        "szg_lozko": cam((-1.15, -3.25, 2.42), (3.75, -.75, .45), 58, (2.0, y0, x1, yi + .06)),
        "szg_wnuczka": cam((4.50, .45, 2.42), (2.29, 2.4, 0.5), 68, (xi + .06, yi + .06, x1, y1))})


# -------------------------------------------------------------------- 14 ---
@material
def joint(g, burnt=False):
    """Udziec: czerwone mięso z czapą tłuszczu. burnt: zwęglona skorupa, a w pęknięciach żar."""
    pos = g.pos()
    fib, lump = g.noise(g.scaled(pos, (26, 26, 7)), 1.0, 5.0, .6), g.noise(pos, 9.0, 6.0, .65)
    if burnt:
        cracks = g.step(g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(pos, 13.0, 4.0, .55), .5)), .022, .005)
        hot = g.math("MULTIPLY", cracks, g.step(lump, .36, .58))
        col = g.mix(g.step(lump, .35, .65), (0.020, 0.009, 0.005), (0.13, 0.036, 0.013))
        g.out(col, .30, g.bump(g.math("ADD", fib, lump), 1.0, .03), emit=(1.0, 0.24, 0.03), estr=g.math("MULTIPLY", hot, 2.2))
        return
    red = g.mix(g.step(fib, .34, .66), (0.105, 0.007, 0.007), (0.30, 0.026, 0.020))
    red = g.mix(g.step(g.math("ABSOLUTE", g.math("SUBTRACT", lump, .47)), .030, .010), red, (0.40, 0.25, 0.18))
    up = g.n("SeparateXYZ", {0: g.n("NewGeometry").outputs["Normal"]}).outputs[2]
    cap = g.step(g.math("ADD", up, g.math("MULTIPLY", lump, .7)), .78, .92)
    g.out(g.mix(cap, red, (0.46, 0.34, 0.22)), .26, g.bump(g.math("ADD", fib, lump), .8, .02))


def meat_lump(x, y, z, k=1.0, seed=0, burnt=False, hung=False):
    """Udziec z kością, który mieści się w piecu. Leży kością w prawo albo wisi nią do góry."""
    rr = random.Random(seed)
    along = [(-.10, 0, .118), (-.03, .008, .125), (.045, .004, .100), (.105, -.006, .070), (.150, -.010, .048)]
    turn = Matrix.Translation((x, y, z + .10 * k)) @ (Matrix.Rotation(math.radians(-90), 4, "Y") if hung else Matrix.Rotation(math.radians(rr.uniform(-14, 14)), 4, "Z")) @ Matrix.Scale(k, 4)
    at = lambda *q: tuple(turn @ Vector(q))
    houses.growth([(*at(a, rr.uniform(-.012, .012), b), q * k) for a, b, q in along], .016, .5, joint(burnt))
    bone = flat((0.10, 0.055, 0.030) if burnt else (0.55, 0.48, 0.36), .5, .2, .3)
    rod(at(.13, 0, -.010), at(.235, 0, -.014), .020 * k, bone, 10)
    for s_ in (-1, 1):
        heap(at(.238, s_ * .016, -.014), .026 * k, .022 * k, bone, 2); lathe(at(.232, s_ * .016, -.014), [(.0, 0), (.022 * k, .006), (.024 * k, .016), (.0, .030)], bone, 10, turn.to_3x3() @ Vector((1, 0, 0)))


def flames(x, y, z, w, h, seed):
    """Karta z obrazkiem ognia, przodem na południe, świeci sama z siebie."""
    name = "ogien_%d" % seed
    m = bpy.data.materials.get(name)
    if m is None:
        path = flame.picture("/tmp/%s_%d.png" % (name, rooms.os.getpid()), seed, .13 * seed)
        m = bpy.data.materials.new(name)
        if m.node_tree is None:
            m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        im, em, tr, mix, out = (t.nodes.new("ShaderNode" + k) for k in ("TexImage", "Emission", "BsdfTransparent", "MixShader", "OutputMaterial"))
        im.image = bpy.data.images.load(path)
        im.extension = "CLIP"
        em.inputs[1].default_value = 3.4
        for a, b in ((im.outputs[0], em.inputs[0]), (im.outputs[1], mix.inputs[0]), (tr.outputs[0], mix.inputs[1]), (em.outputs[0], mix.inputs[2]), (mix.outputs[0], out.inputs[0])):
            t.links.new(a, b)
    q = mesh([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)], [(0, 1, 2, 3)], m, "plomien")
    uv = q.data.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = c
    q.lightgroup, q.visible_shadow = "flicker", False
    return q


def furnace_row(pitch=.94):
    """Środki drzwiczek: x i wysokość, od pieca nr 1."""
    return [(pitch * (i % 6 - 2.5), 1.86 - .98 * (i // 6)) for i in range(12)]


FURNACE = furnace_row()


def furnaces(fire=(), meat=(), pitch=.94, cards=True):
    """Dwanaście pieców w dwóch rzędach, przodem na południe, środek w (0, 0). Tam, gdzie leży mięso, drzwiczki są otwarte na bok. cards: czy stoją w nich płomienie, bo w zagadce rysuje je gra."""
    at, end = furnace_row(pitch), 2.5 * pitch + .67
    br, ir = kit.brick((0.150, 0.066, 0.046), (0.10, 0.046, 0.034), (0.10, 0.09, 0.08), .75), metal((0.050, 0.048, 0.048), .72, .46)
    num, black = flat((0.62, 0.50, 0.26), .7, .1, .2), flat((0.010, 0.008, 0.007), .95)
    w, soot = .29, kit.brick((0.070, 0.036, 0.026), (0.040, 0.023, 0.018), (0.030, 0.026, 0.023), .55)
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
        for s_ in (-1, 1):  # osmalona cegła w środku
            bx(x + s_ * (w - .025), .02, z - w, x + s_ * w, .50, z + w, soot)
        bx(x - w, .02, z - w, x + w, .50, z - w + .025, soot); bx(x - w, .02, z + w - .025, x + w, .50, z + w, soot); bx(x - w, .47, z - w, x + w, .50, z + w, soot)
        for k in range(16 if n in meat else 7):
            hot = lit or n in meat and k % 4 == 0  # pod mięsem coś się jeszcze żarzy
            q = heap((x + rr.uniform(-.21, .21), .08 + rr.uniform(0, .34), z - w + .050), rr.uniform(.035, .065), .045, glow((1.0, 0.22, 0.03), (3.2 if lit else .7) * rr.uniform(.6, 1.3)) if hot and k % 3 else flat((0.030, 0.026, 0.024), .95, .8, .6), 10 * n + k)
            if lit and k % 3:
                q.lightgroup, q.visible_shadow = "flicker", False
        if n in meat:
            meat_lump(x - .02, .17, z - w + .085, 1.12, n, lit)
            lamp((x, .05, z + .16), FIRE, 5.0 if lit else 1.0, .10, lit, export=False)
            if lit:
                lamp((x - .10, .30, z - .16), FIRE, 3.0, .10, True, export=False)
        if lit and cards:
            flames(x, .36, z - w + .04, .54, .54, n % 4); flames(x + .03, .045, z - w + .03, .50, .34, n % 4 + 4)
        if n in meat:  # drzwiczki odchylone na zawiasie z lewej
            shifted(Matrix.Translation((x - w - .02, -.045, 0)) @ Matrix.Rotation(math.radians(-112), 4, "Z"), furnace_door, .02, z, w, ir)
        else:
            shifted(Matrix.Translation((x - w - .02, -.045, 0)), furnace_door, .02, z, w, ir)


def furnace_door(o, z, w, ir):
    bx(o, -.032, z - w, o + 2 * w, 0, z + w, ir)
    for a, b, c, d in ((o + .02, o + 2 * w - .02, z - w + .02, z - w + .06), (o + .02, o + 2 * w - .02, z + w - .06, z + w - .02), (o + .02, o + .06, z - w + .02, z + w - .02), (o + 2 * w - .06, o + 2 * w - .02, z - w + .02, z + w - .02)):
        bx(a, -.042, c, b, -.030, d, ir)  # rama z nitami, a od środka osmalona płyta
    for a in (o + .04, o + w, o + 2 * w - .04):
        for q in (z - w + .04, z + w - .04):
            lathe((a, -.040, q), [(.013, 0), (.011, .007), (.0, .010)], metal((0.20, 0.19, 0.18), .6, .4), 8, (0, -1, 0))
    bx(o + .05, 0, z - w + .05, o + 2 * w - .05, .022, z + w - .05, flat((0.028, 0.022, 0.018), .95, .6, .5))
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
            meat_lump(x, 0, 1.50, 1.0, 40 + i, hung=True)


def kopalnia14():
    """Mała kopalnia pod domem przy kościele (14): chodnik z dwiema odnogami, a na końcu komora z dwunastoma piecami i kratą."""
    houses.SOLID.clear()
    h, t = 2.35, .28
    st = kit.stone((0.128, 0.112, 0.094), .7, False)
    mud, vault, salt_ = kit.stone((0.082, 0.068, 0.052), .9, False), kit.stone((0.100, 0.088, 0.075), .6, False), rock_salt()
    X0, X1 = -10.6, 2.3
    N1, S1 = (-7.9, 1.38, -5.1, 6.0), (-3.0, -6.2, -.2, -1.38)   # odnogi: z notatnikiem i ze składem
    C = (2.6, -3.5, 9.6, 3.5)                                    # komora z piecami
    bx(X0 - .3, -1.4, -.1, X1 + .3, 1.4, 0, mud); bx(N1[0] - .3, 1.1, -.1, N1[2] + .3, N1[3] + .3, -.001, mud); bx(S1[0] - .3, S1[1] - .3, -.1, S1[2] + .3, -1.1, -.001, mud)
    bx(C[0] - .3, C[1] - .3, -.1, C[2] + t, C[3] + .9, -.002, kit.slabs((0.105, 0.092, 0.080), .9, .6))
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
    bx(X0 - .3, -5, -.2, -7.5, -1.385, 3, flat((0.004, 0.004, 0.004), .95))  # kamera za drzwiami nie może zajrzeć za mur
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
    tagged(0, grate, 0, whole=True); tagged(2, grate, 1.86, whole=True)
    rising, falling = [], {}
    moving((rising, 0, 0), tagged, 1, grate, 1.86)
    for o, *_ in rising:
        o["stan"] = 1
    doorway(gate[0], gate[1], C[2] + .1, .16, 2.05, "y")
    # szyb za kratą: winda na łańcuchu, a na niej sól i koło. Gdy koło zniknie, łańcuch pęka i winda spada
    q = (C[2] + t, gate[0] - .25, C[2] + 1.5, gate[1] + .25)
    bx(q[2], q[1], -9, q[2] + .3, q[3], 5, st); bx(q[0], q[1] - .3, -9, q[2], q[1], 5, st); bx(q[0], q[3], -9, q[2], q[3] + .3, 5, st); bx(q[0] - .1, q[1], -9, q[0], q[3], -.1, st)
    lamp((q[0] + .6, -1.45, 3.4), COLD, 70, .2)
    mx, my = (q[0] + q[2]) / 2, (q[1] + q[3]) / 2
    for y in (q[1] + .05, q[3] - .05):  # prowadnice windy
        bx(mx - .05, y - .03, -9, mx + .05, y + .03, 5, ir)
    link = lambda c, k: sweep([(c[0] + (.022 * math.cos(a_) if k % 2 else 0), c[1] + (0 if k % 2 else .022 * math.cos(a_)), c[2] + .042 * math.sin(a_)) for a_ in (j * math.pi / 5 for j in range(10))], .012, .012, IRON(), (0, 1, 0) if k % 2 else (1, 0, 0), True)
    ring = 1.55
    def lift():
        bx(q[0] + .05, q[1] + .10, -.09, q[2] - .06, q[3] - .10, -.03, planks((0.095, 0.062, 0.038), .16, "y", .7))
        for a, b in ((q[0] + .05, q[2] - .06),):
            for y in (q[1] + .10, q[3] - .10):
                bx(a, y - .03, -.10, b, y + .03, .05, ir)
        for x in (q[0] + .07, q[2] - .08):
            for y in (q[1] + .12, q[3] - .12):
                rod((x, y, 0), (mx, my, ring - .04), .012, ir, 6)
        lathe((mx, my, ring - .06), [(.03, 0), (.05, .03), (.03, .07)], ir, 12)
        heap((mx + .02, my, -.03), .56, .46, salt_, 8, 1.15)
        for i in range(2):
            link((mx, my, ring + .06 + .066 * i), i)
    def upper():
        for i in range(2, 50):
            link((mx, my, ring + .06 + .066 * i), i)
    def wheel():
        cog((mx - .33, my + .02, .50), .235, 28, .045, metal((0.42, 0.28, 0.085), .7, .34), (-.80, .15, .45), 6)
    def spill():
        for i in range(70):
            heap((mx + rr.uniform(-.42, .42), my + rr.uniform(-.5, .5), 0), rr.uniform(.010, .036), rr.uniform(.010, .035), salt_, i)
    for name, make in (("winda", lift), ("lancuch", upper), ("sol", spill)):
        falling[name] = []
        moving((falling[name], 0, 0), tagged, 1, make)
        for o, *_ in falling[name]:
            o["stan"] = 1
    tagged(0, lift, whole=True); tagged(0, upper, whole=True); tagged(0, wheel, whole=True)
    wheels = []
    moving((wheels, 0, 0), tagged, 1, wheel)
    for o, *_ in wheels:
        o["stan"] = 1
    def broken():  # zerwany łańcuch zostaje na górze
        for i in range(5, 50):
            link((mx, my, ring + .06 + .066 * i), i)
    tagged(2, broken, whole=True)
    for o, *_ in falling["sol"]:
        o["tylko"] = "k14_szyb"
    bpy.context.view_layer.update()
    start_at = {o: o.matrix_world.copy() for o in [k for k, *_ in rising] + [k for g_ in falling.values() for k, *_ in g_]}
    LIFT = 10
    def lifts_grate(k):  # rusza ociężale, zacina się i idzie dalej
        up = (0, .03, .10, .22, .30, .30, .33, .50, .72, .92, 1.0)[k]
        for o, *_ in rising:
            o.matrix_world = Matrix.Translation((0, 0, -1.86 * (1 - up))) @ start_at[o]
        bpy.context.view_layer.update()
    lifts_grate(LIFT)
    TILT = (0, 2, -3, 4, -7, 9, 12, 15, 18, 20, 20, 20, 20, 20)
    DROP = (0, .02, .04, .07, .16, .40, .85, 1.55, 2.6, 4.2, 9, 9, 9, 9)
    def drops_lift(k):
        first = k < 4  # łańcuch jeszcze trzyma
        hang = Matrix.Translation((mx, my, ring + 1.5))
        for o, *_ in falling["winda"]:
            o.matrix_world = Matrix.Translation((0, 0, -DROP[k])) @ Matrix.Translation((mx, my, ring)) @ Matrix.Rotation(math.radians(TILT[k]), 4, "X") @ Matrix.Rotation(math.radians(TILT[k] * .4), 4, "Y") @ Matrix.Translation((-mx, -my, -ring)) @ start_at[o]
        for o, *_ in falling["lancuch"]:
            swing = 0 if first else (0, 0, 0, 0, 5, 11, 8, 0, -7, -9, -5, 2, 5, 2)[k]
            o.matrix_world = Matrix.Translation((0, 0, -DROP[k] if first else (.10, .22, .30, .26, .22, .22, .22, .22, .22, .22)[k - 4])) @ hang @ Matrix.Rotation(math.radians(swing), 4, "X") @ hang.inverted() @ start_at[o]
        fall = random.Random(5)
        for o, *_ in falling["sol"]:
            late, side = fall.uniform(2, 11), fall.uniform(-.2, .2)
            t_ = max(0, k - late) * .11
            o.matrix_world = Matrix.Translation((0, side * t_, (.35 if k > late else -12) - 4.9 * t_ * t_)) @ start_at[o]
        for o, *_ in wheels:
            o.hide_render = True
        bpy.context.view_layer.update()
    drops_lift(0)
    heap((8.8, -3.0, 0), .75, .60, salt_, 4, .7); block(8.25, -3.5, C[2], -2.55)
    for i, (x, y) in enumerate(((3.2, -3.1), (3.75, -3.05), (3.45, -3.12))):
        kit.sack(x, y, .24 if i == 2 else 0, 20 * i)
    block(C[0], C[1], 4.15, -2.75)
    candles([(C[2] - .22, .75, 0), (C[2] - .32, .62, 0), (C[2] - .20, .55, 0)], 11, 6, 2); hanging_lamp(4.25, .55, 2.35, H, 58); hanging_lamp(7.55, .55, 2.35, H, 52)
    for x in (-8.7, -.9):
        lathe((x, .92, 1.55), [(.05, 0), (.05, .02), (.03, .04), (.04, .12), (.05, .14), (.02, .18)], BRASS(), 12)
        lathe((x, .92, 1.585), [(.033, 0), (.033, .08)], glow((1.0, 0.60, 0.22), 8.0), 12).visible_shadow = False
        beam((x, 1.10, 1.76), (x, .90, 1.76), .02, IRON()); lamp((x, .74, 1.60), LAMP, 19, .06)
    x = -4.95  # trzecia lampa, przy wejściu do odnogi sztygara, żeby było widać, że tam coś jest
    lathe((x, -.92, 1.55), [(.05, 0), (.05, .02), (.03, .04), (.04, .12), (.05, .14), (.02, .18)], BRASS(), 12)
    lathe((x, -.92, 1.585), [(.033, 0), (.033, .08)], glow((1.0, 0.60, 0.22), 8.0), 12).visible_shadow = False
    beam((x, -1.10, 1.76), (x, -.90, 1.76), .02, IRON()); lamp((x, -.74, 1.60), LAMP, 24, .06)
    lamp((-6.45, 1.95, 1.75), LAMP, 30, .10, export=False)  # blask z odnogi pada na chodnik
    board = timber((0.21, 0.145, 0.085), "y")
    beam((-7.16, 1.10, 1.93), (-7.16, .30, 1.93), .05, IRON(), .03)  # szyld wisi w poprzek chodnika, nad wejściem do odnogi
    bx(-7.18, .34, 1.52, -7.14, 1.04, 1.80, board)
    for y in (.46, .92):
        rod((-7.16, y, 1.80), (-7.16, y, 1.92), .008, IRON(), 6)
    text("SZTYGAR", (-7.184, .69, 1.70), .125, flat((0.022, 0.016, 0.012), .8), "W", True, .003)
    dk_ = flat((0.022, 0.016, 0.012), .8)
    beam((-7.183, .46, 1.585), (-7.183, .90, 1.585), .022, dk_, .006)  # strzałka w lewo, w stronę odnogi
    for s_ in (-1, 1):
        beam((-7.183, .92, 1.585), (-7.183, .82, 1.585 + s_ * .045), .022, dk_, .006)
    puddle(-4.0, -.35, .60, 2); puddle(-8.6, .35, .45, 5); smear((-9.6, .1), (-6.6, .6), .30, 2)
    for i in range(26):
        x = rr.uniform(X0 + .5, X1 - .2)
        heap((x, rr.choice((-1, 1)) * rr.uniform(.72, .98), 0), rr.uniform(.05, .15), rr.uniform(.03, .10), rock_salt() if i % 2 else kit.salt(), i)
    K = ((3.15, -2.55, 2.75), (6.55, 2.75, 1.02), 62)
    Q = ((9.00, 2.55, 2.80), (4.05, -1.05, .55), 58)
    G = ((5.70, 1.75, 2.45), (9.05, -1.65, .72), 58)
    return dict(offset=(240, -290, 0), map=(760, 418), ambient=(0.020, 0.018, 0.016), fire=False, solid=list(houses.SOLID), start=(-9.7, 0), occluders=[
        (X0, 1.10, -7.0, 1.38), (-5.9, 1.10, X1, 1.38), (X0, -1.38, -2.2, -1.10), (-1.1, -1.38, X1, -1.10), (X1, C[1], C[0], -.65), (X1, .65, C[0], C[3])], cameras={
        # po wejściu kamera patrzy zza pleców w głąb chodnika, a w drodze powrotnej na drzwi. Rozstrzygają o tym szersze strefy "hold"
        "k14_start": dict(pos=(-12.35, -.62, 2.02), at=(-6.6, .22, .66), fov=46, near=2.12, zone=[(X0, -1.38, -8.6, 1.24)], hold=[(X0, -1.38, -6.7, 1.24)]),
        "k14_wejscie": dict(pos=(-5.35, -.80, 2.08), at=(-9.4, .20, .75), fov=58, zone=[(-8.6, -1.38, -7.2, 1.24)], hold=[(X0, -1.38, -6.9, 1.24)]),
        "k14_chodnik": dict(pos=(-9.35, -.74, 2.08), at=(-3.4, .18, .72), fov=50, zone=[(-7.2, -1.24, -1.65, 1.24)], hold=[(-7.5, -1.24, -1.35, 1.24)]),
        "k14_koniec": cam((-3.05, .78, 2.08), (1.6, -.15, .75), 54, (-1.65, -1.24, X1 + .15, 1.24)),
        "k14_odnoga": cam((-5.25, 4.12, 2.18), (-6.95, 2.05, .55), 68, (N1[0], 1.24, N1[2], N1[3])),
        "k14_sklad": cam((-.42, -5.95, 2.20), (-2.23, -2.46, 0.5), 62, (S1[0], S1[1], S1[2], -1.24)),
        "k14_komora": cam(*Q, (X1 + .15, C[1], 6.35, .75)), "k14_piece": cam(*K, (X1 + .15, .75, C[2], C[3])), "k14_krata": cam(*G, (6.35, C[1], C[2], .75)),
        "k14_koniec_po": dict(pos=(-3.05, .78, 2.08), at=(1.6, -.15, .75), fov=54, zone=[], hold=[], stan=1), "k14_koniec_pusta": dict(pos=(-3.05, .78, 2.08), at=(1.6, -.15, .75), fov=54, zone=[], hold=[], stan=2),
        "k14_komora_po": dict(cam(*Q), stan=1, fill=fl, migocze=True), "k14_piece_po": dict(cam(*K), stan=1, fill=fl, migocze=True), "k14_krata_po": dict(cam(*G), stan=1, fill=fl, migocze=True), "k14_krata_pusta": dict(cam(*G), stan=2, fill=fl, migocze=True),
        "k14_za_krata": dict(pos=(8.05, -.55, 1.45), at=(10.1, -1.48, .75), fov=44, naswietlenie=1.8, zone=[], hold=[]),
        "k14_za_krata_po": dict(pos=(8.05, -.55, 1.45), at=(10.1, -1.48, .75), fov=44, naswietlenie=1.8, zone=[], hold=[], stan=1, klatki=(LIFT + 1, lifts_grate, LIFT)),
        "k14_szyb": dict(pos=(8.45, -1.02, 1.55), at=(10.4, -1.48, 1.10), fov=62, naswietlenie=1.8, zone=[], hold=[], stan=1, klatki=(len(DROP), drops_lift))})


# ------------------------------------------------------ piętro burmistrza ---
def pietro9():
    """Dom burmistrza (9), piętro: sypialnia, w której zamknął się na klucz. Schody wychodzą z otworu w podłodze pod północną ścianą, schodzi się nimi na zachód."""
    x0, x1, y0, y1, h = -3.7, 3.7, -2.9, 2.9, 2.75
    wd = planks((0.120, 0.064, 0.034), .16, "y", .45)
    paper_ = wallpaper((0.075, 0.070, 0.105), (0.100, 0.092, 0.130))
    s = Shell(x0, x1, y0, y1, h, paper_, None, planks((0.095, 0.050, 0.028), .15, "z", .5), beams=(-2.0, 0, 2.0), top=.90)
    # klatka schodowa: prawdziwy otwór, a w nim stopnie aż do podestu piętro niżej
    ex, ey, n, run, up = -.70, 1.85, 11, .262, .231
    bx(x0 - .25, y0 - .25, -.1, x1 + .25, ey, 0, wd); bx(ex, ey, -.1, x1 + .25, y1 + .25, 0, wd)
    low, red = planks((0.105, 0.056, 0.030), .15, "z", .5), wallpaper((0.130, 0.036, 0.031), (0.160, 0.052, 0.041))
    bx(x0 - .25, y1, -3.3, ex + .3, y1 + .2, .01, red); bx(x0 - .25, ey, -3.3, x0, y1, .01, red); bx(x0, ey - .12, -3.3, ex, ey, -.10, low); bx(x0, ey, -3.3, ex, y1, -3.2, wd)
    bx(x0, ey - .06, -.24, ex + .02, ey + .02, .005, timber(DARK, "x")); bx(ex - .03, ey, -.045, ex + .10, y1, .006, timber(OAK, "y")); bx(ex, ey, -.24, ex + .05, y1, -.045, timber(DARK, "y"))
    for i in range(n):
        x, z = ex - i * run, -(i + 1) * up
        bx(x - run - .035, ey + .02, z - .045, x + .01, y1, z, timber(tuple(v * 1.15 for v in OAK), "y")); bx(x - run, ey + .02, z - up, x - run + .03, y1, z - .045, timber(DARK, "y"))
    beam((ex, y1 - .05, .80), (ex - n * run, y1 - .05, .80 - n * up), .045, timber(DARK, "x"), .06)  # poręcz na ścianie
    for x in (x0 + .06, -2.70, -1.70, ex):
        beam((x, ey - .02, 0), (x, ey - .02, 1.0), .085, timber(DARK, "z")); lathe((x, ey - .02, 1.0), [(.05, 0), (.065, .03), (.045, .08), (.01, .11)], timber(DARK, "z"), 14)
    beam((x0, ey - .02, .92), (ex, ey - .02, .92), .06, timber(DARK, "x"), .08); beam((x0, ey - .02, .10), (ex, ey - .02, .10), .045, timber(DARK, "x"), .05)
    for i in range(18):
        x = x0 + .22 + i * .162
        if min(abs(x - q) for q in (-2.70, -1.70, ex)) > .07:
            stool_ = lathe((x, ey - .02, .12), [(.016, 0), (.016, .08), (.026, .22), (.014, .42), (.016, .70), (.020, .78)], timber(OAK, "z"), 8); stool_.name = "tralka"
    block(x0, ey - .10, ex - .12, y1)
    bx(-3.42, y1 - .14, -1.30, -3.18, y1, -1.26, timber(OAK, "x")); oil_lamp(-3.30, y1 - .08, -1.26, 20); lamp((-2.2, 2.35, .35), rooms.LAMP, 7, .15)  # światło z dołu wyciąga stopnie z ciemności
    # łóżko, szafa, toaletka z lustrem zasłoniętym prześcieradłem
    bed = 2.18
    placed(bed, y1, 0, big_bed); block(bed - 1.0, y1 - 2.15, bed + 1.0, y1)
    for x in (.84, 3.45):
        placed(x, y1, 0, cabinet, .46, .58, .38, None, 1); block(x - .26, y1 - .44, x + .26, y1)
    oil_lamp(.84, y1 - .20, .58, 20); jar(3.45, y1 - .2, .58, .045, .13, kit.salt())
    placed(x0 + .02, -.25, 90, wardrobe); block(x0, -1.05, x0 + .66, .55); block(x0 + .6, -1.10, x0 + 1.02, -.88); block(x0 + .6, .38, x0 + 1.02, .62)
    placed(1.35, y0 + .36, 180, table_set, 1.5, .66, .78); block(.52, y0, 2.18, y0 + .72)
    rooms.chair(1.35, y0 + 1.06, 2); block(1.10, y0 + .82, 1.60, y0 + 1.30)
    shifted(Matrix.Translation((1.30, y0 + .32, .78)) @ Matrix.Rotation(math.radians(184), 4, "Z"), lambda: (box((0, 0, 0), (.40, .28, .016), flat((0.10, 0.022, 0.018), .6)), box((-.095, 0, .016), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25)), box((.095, 0, .016), (.18, .25, .012), flat((0.50, 0.46, 0.35), .9, .1, .25))))
    rooms.candle(.80, y0 + .26, .78, .10, 14); bottle(1.90, y0 + .22, .78, (0.05, 0.022, 0.01), .24)
    lathe((1.72, y0 + .30, .78), [(.03, 0), (.035, .07), (.032, .07)], kit.glass(), 12)
    s.S.box(.75, 1.95, 0, .03, 1.45, 1.52, timber(OAK, "x"))
    # fotel w kącie, w którym siedział i nasłuchiwał, a obok stolik ze świecą
    placed(-2.95, -2.20, 128, rooms.armchair, 0, 0, 0); block(-3.42, -2.66, -2.50, -1.76)
    placed(-1.95, y0, 180, cabinet, .50, .60, .40, None, 1); block(-2.24, y0, -1.66, y0 + .46); rooms.candle(-1.95, y0 + .20, .60, .09, 9)
    # drzwi zastawione od środka komodą, sól w progu, zdjęcia bez twarzy
    placed(x1, -1.55, -90, cabinet, 1.25, .92, .48, None, 3); block(x1 - .54, -2.25, x1, -.88)
    lathe((x1 - .26, -1.85, .92), [(.055, 0), (.075, .06), (.055, .16), (.03, .20), (.04, .24)], flat((0.10, 0.13, 0.15), .3), 14); tin(x1 - .24, -1.35, .92, .05, .07, (0.25, 0.17, 0.05))
    boards(s.E, .15, 1.0, 1.0, 1.3, 7); lamp((x1 - .34, .15, 1.65), COLD, 8, .3); boards(s.N, -2.25, 1.15, .9, 1.1, 3); lamp((-2.25, y1 - .34, 1.65), COLD, 6, .3)
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(s.N, -1.05, 1.35, .50, .64, old); frame(s.N, -.30, 1.45, .36, .46, old); frame(s.S, -.65, 1.40, .44, .34, old)
    red_ = flat((0.32, 0.02, 0.015), .8)
    for i in range(3):  # trzy koła narysowane na ścianie nad biurkiem
        c = (1.0 + .35 * i, 2.02)
        for k in range(20):
            a, b = 2 * math.pi * k / 20, 2 * math.pi * (k + 1) / 20
            s.S.beam(c[0] + .12 * math.cos(a), c[1] + .12 * math.sin(a), c[0] + .12 * math.cos(b), c[1] + .12 * math.sin(b), .014, red_, .006)
    rug(-.45, -.35, 2.6, 1.7, (0.045, 0.040, 0.075))
    rr = random.Random(5)
    for i in range(26):  # krąg z soli wokół łóżka
        a = math.pi + math.pi * i / 25
        if bed + 1.55 * math.cos(a) < x1 - .1:
            heap((bed + 1.55 * math.cos(a), 1.75 + 1.75 * math.sin(a), 0), .09, .03, kit.salt(), i, .8)
    blood(.0, .15, .48, 6); smear((0, .15), (-.45, 1.95), .32, 4)
    garment(-1.45, .85, 40, (0.018, 0.018, 0.024), 2, 1.0)
    for i in range(9):
        paper(rr.uniform(-1.2, 2.6), rr.uniform(-1.9, .2), .012 + .001 * i, rr.uniform(0, 180))
    placed(-.45, -.35, 0, chandelier, 2.15, 5, .40, 30)
    return dict(offset=(300, -220, 0), map=(500, 455), ambient=(0.024, 0.021, 0.024), fire=False, solid=list(houses.SOLID), start=(-.22, 2.38), cameras={
        "p9_schody": cam((-3.45, 1.25, 2.58), (-.55, 2.20, .02), 64, (-1.95, .60, .62, y1)),
        "p9_szafa": cam((3.20, 1.15, 2.48), (-1.95, -1.25, .60), 62, (x0, y0, -.35, .60), (x0, .60, -1.95, y1)),
        "p9_lozko": cam((-2.55, -1.55, 2.50), (1.75, .95, .55), 60, (-.35, -1.15, x1, .60), (.62, .60, x1, y1)),
        "p9_biurko": cam((-1.30, 1.55, 2.45), (1.75, -1.95, .70), 56, (-.35, y0, x1, -1.15))})


ROOMS = {"ratusz": ratusz, "wieza": wieza, "sztygar": sztygar, "sztygar_gora": sztygar_gora, "kopalnia14": kopalnia14, "pietro9": pietro9}
