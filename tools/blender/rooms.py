"""Buduje i renderuje wnętrza, każde osobno, i zapisuje data/rooms.json. Tu są wspólne meble i bezpieczny pokój, reszta domów w houses.py, a to, co pod ziemią, w cellars.py.

  python rooms.py                       wszystkie pokoje
  python rooms.py --dzien               pokoje, do których wchodzi się przed zmrokiem: za oknami szara mgła (NAZWA_dzien.png)
  python rooms.py --rooms schronienie --cams schron_drzwi --samples 8 --out /tmp/podglad

Pokój powstaje wokół punktu (0, 0, 0), a w grze stoi z dala od miasteczka, przesunięty o "offset".
Układ jak w kit.py: X = wschód, Y = północ, Z = góra, metry.
"""
import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector

import kit
import render
import views
from kit import COLD, IRON, Face, beam, box, bx, flat, glow, heap, lamp, lathe, material, mesh, metal, planks, rod, salt, sweep, text, timber

ROOT = render.ROOT
OAK, DARK, PINE = (0.17, 0.105, 0.055), (0.085, 0.048, 0.026), (0.22, 0.15, 0.085)
BRASS = lambda: metal((0.42, 0.29, 0.09), .72, .3)
FIRE = (1.0, 0.40, 0.12)
LAMP = (1.0, 0.62, 0.30)


# --------------------------------------------------------------- materiały ---
@material
def wallpaper(g, a=(0.155, 0.165, 0.105), b=(0.20, 0.195, 0.125)):
    """Stara tapeta w paski z drobnym wzorem, zacieki i sadza pod sufitem."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    u = g.math("ADD", s.outputs[0], s.outputs[1])
    stripe = g.step(g.math("SINE", g.math("MULTIPLY", u, 2 * math.pi / .24)), -.12, .12)
    dots = g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", u, 2 * math.pi / .12)), g.math("SINE", g.math("MULTIPLY", s.outputs[2], 2 * math.pi / .16)))
    col = g.mix(stripe, a, b)
    col = g.mix(g.step(dots, .55, .7, 0, .55), col, (0.10, 0.055, 0.035))
    big, run = g.noise(g.pos(), 1.1, 7, .7), g.noise(g.scaled(g.pos(), (4, 4, .35)), 1.5, 5, .65)
    k = g.step(g.math("ADD", g.math("MULTIPLY", big, .6), g.math("MULTIPLY", run, .6)), .4, .8, .42, 1.15)
    soot = g.step(s.outputs[2], 1.6, 3.2, 1, .5)
    k = g.math("MULTIPLY", k, soot)
    col = g.mix(1.0, col, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    peel = g.step(big, .66, .675)
    g.out(g.mix(peel, col, (0.23, 0.20, 0.155)), .88, g.bump(g.math("ADD", g.math("MULTIPLY", big, .4), peel), .4, .012))


@material
def plaid(g, a, b, c, size=.22):
    """Tkanina w kratę."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    wave = lambda v, k, lo: g.step(g.math("SINE", g.math("MULTIPLY", v, 2 * math.pi / k)), lo, lo + .1)
    col = g.mix(g.math("MULTIPLY", wave(s.outputs[0], size, .2), .6), a, b)
    col = g.mix(g.math("MULTIPLY", wave(s.outputs[1], size, .2), .6), col, b)
    col = g.mix(g.math("MULTIPLY", wave(s.outputs[0], size, .93), .8), col, c)
    col = g.mix(g.math("MULTIPLY", wave(s.outputs[1], size, .93), .8), col, c)
    fuzz = g.noise(g.pos(), 60, 3, .7)
    k = g.step(fuzz, .3, .7, .7, 1.2)
    g.out(g.mix(1.0, col, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY"), .95, g.bump(fuzz, .5, .006))


@material
def cloth(g, c, rough=.95):
    fold, fuzz = g.noise(g.pos(), 5, 4, .6), g.noise(g.pos(), 70, 2, .7)
    k = g.step(g.math("ADD", g.math("MULTIPLY", fold, .8), g.math("MULTIPLY", fuzz, .4)), .35, .85, .6, 1.2)
    g.out(g.mix(1.0, c, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY"), rough, g.bump(g.math("ADD", fold, g.math("MULTIPLY", fuzz, .3)), .5, .012))


@material
def picture(g, path):
    im = g.n("TexImage", {"Vector": g.n("TexCoord").outputs["UV"]})
    im.image = bpy.data.images.load(path)
    g.out(g.mix(1.0, im.outputs[0], (0.55, 0.5, 0.42), "MULTIPLY"), .8)


VIEWS = os.path.join(HERE, "widoki")
ROOM = [""]  # pokój, który właśnie powstaje


@material
def night(g, view="", side="N", eye=None):
    """Szyba, a za nią to, co naprawdę widać z tego okna (obrazy z views.py). Bez widoku: ciemne, brudne szkło.
    eye: skąd zrobiono obraz (wzdłuż ściany, wysokość, gdzie jest grunt, jak daleko stoją domy). Wtedy patrzący z głębi pokoju widzi wszystko w dobrej wielkości."""
    dirt = g.noise(g.pos(), 3.2, 6, .65)
    dim = g.math("MULTIPLY", g.step(dirt, .25, .75, .95, .62), views.FULL * .75)
    if not view:
        return g.t.links.new(g.n("Emission", {0: (0.10, 0.16, 0.24), 1: g.math("MULTIPLY", dim, .05)}).outputs[0], g.n("OutputMaterial").inputs[0])
    look = g.n("SeparateXYZ", {0: g.n("VectorMath", {0: g.n("NewGeometry").outputs["Incoming"], 1: (-1, -1, -1)}, operation="MULTIPLY").outputs[0]})
    x, y, z = look.outputs[0], look.outputs[1], look.outputs[2]
    ahead, right = {"N": (y, x), "S": (g.math("MULTIPLY", y, -1), g.math("MULTIPLY", x, -1)), "E": (x, g.math("MULTIPLY", y, -1)), "W": (g.math("MULTIPLY", x, -1), y)}[side]
    if eye:  # promień biegnie do gruntu albo do domów naprzeciwko i dopiero na ten punkt patrzy się z miejsca, z którego zrobiono obraz
        along, high, ground, far = eye
        at = g.n("SeparateXYZ", {0: g.n("NewGeometry").outputs["Position"]})
        side_u = {"N": (0, 1), "S": (0, -1), "E": (1, -1), "W": (1, 1)}[side]
        here = g.math("MULTIPLY", g.math("SUBTRACT", at.outputs[side_u[0]], along), side_u[1])
        wall_t = g.math("DIVIDE", far, g.math("MAXIMUM", ahead, .02))
        drop = g.math("DIVIDE", g.math("SUBTRACT", at.outputs[2], ground), g.math("MAXIMUM", g.math("MULTIPLY", z, -1), .0001))
        t = g.math("MINIMUM", wall_t, drop)
        ahead, right = g.math("MAXIMUM", g.math("SUBTRACT", g.math("MULTIPLY", ahead, t), .55), .05), g.math("ADD", here, g.math("MULTIPLY", right, t))
        up = g.math("ADD", g.math("SUBTRACT", at.outputs[2], high), g.math("MULTIPLY", z, t))
        ahead = g.math("MAXIMUM", ahead, g.math("ABSOLUTE", up))  # obraz sięga 45 stopni w dół
        long = g.math("SQRT", g.math("ADD", g.math("ADD", g.math("MULTIPLY", ahead, ahead), g.math("MULTIPLY", right, right)), g.math("MULTIPLY", up, up)))
        z = g.math("DIVIDE", up, long)
    u = g.math("ADD", g.math("DIVIDE", g.math("ARCTAN2", right, ahead), math.pi), .5)
    v = g.math("ADD", g.math("DIVIDE", g.math("ARCSINE", z), math.radians(views.TALL)), .5)
    im = g.n("TexImage", {"Vector": g.n("CombineXYZ", {0: u, 1: v}).outputs[0]}, extension="EXTEND")
    im.image = bpy.data.images.load(view)
    glow = g.n("Emission", {0: im.outputs[0], 1: dim})  # czysta emisja: w szybie nie odbija się żadna lampa z pokoju
    g.t.links.new(glow.outputs[0], g.n("OutputMaterial").inputs[0])


def eye(room, side):
    """Miejsce, z którego zrobiono obraz za oknem, w układzie pokoju. Piętra mają własne zero, więc grunt leży pod nimi."""
    _, z, sides, _ = views.WINDOWS[room]
    floor = 3.0 if z > 3 else 0.0
    return sides[side], z - floor, -floor, {"ratusz": 9.0, "ratusz_prog": 9.0}.get(room, 14.0)


def pane(f):
    """Szyba na ścianie f, z widokiem z odpowiedniej strony domu. Ściany pokojów są zwrócone do środka, więc okno patrzy w przeciwną."""
    side = {"N": "S", "S": "N", "E": "W", "W": "E"}[f.side]
    for end in (["_dzien"] if kit.DAY else []) + [""]:
        path = os.path.join(VIEWS, "%s_%s%s.png" % (ROOM[0], side, end))
        if os.path.exists(path):
            return night(path, side, eye(ROOM[0], side))
    return night()


def daylight(p, power, day=3.4):
    """Światło z okna: w nocy zimna poświata, po południu day razy więcej szarego światła. Gra dostaje obie wartości."""
    lamp(p, (0.80, 0.90, 1.0) if kit.DAY else COLD, power * (day if kit.DAY else 1), .3)
    kit.LIGHTS[-1].update(power=power, color=list(COLD), day=day)


# ------------------------------------------------------------------- meble ---
def soft(c, s, mat, rot=0.0, r=.05, tilt=0.0, roll=0.0):
    """Miękka bryła: poduszki, materace, tapicerka."""
    ob = box(c, s, mat, rot, tilt, roll)
    ob.modifiers.clear()
    b = ob.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = min(r, min(s) * .49), 4
    ob.data.shade_smooth()
    return ob


def sheet(x0, y0, x1, y1, z, mat, seed=0, rough=.03, n=36, thick=.012):
    """Pognieciony materiał: z(x, y) podaje wysokość, na którą opada."""
    from mathutils import noise
    v, f = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n
            d = noise.noise(Vector((x * 2.4 + seed, y * 2.4, 0))) + .5 * noise.noise(Vector((x * 6, y * 5 + seed, 1)))
            v.append((x, y, z(x, y) + rough * d))
    for j in range(n):
        for i in range(n):
            k = j * (n + 1) + i
            f.append((k, k + 1, k + n + 2, k + n + 1))
    ob = mesh(v, f, mat, "sheet", True)
    ob.modifiers.new("t", "SOLIDIFY").thickness = thick
    return ob


def curtain(f, u0, u1, z0, z1, mat, waves=5, o=.10):
    """Zasłona w fałdach zawieszona na ścianie f."""
    n, v, q = waves * 8, [], []
    for i in range(n + 1):
        u, a = u0 + (u1 - u0) * i / n, 2 * math.pi * waves * i / n
        for k in range(6):
            t = k / 5
            v.append(f.p(u + .015 * math.sin(a * .5 + t * 2), o + .035 * math.sin(a + .5 * math.sin(3 * t)) * (.5 + .7 * t), z1 + (z0 - z1) * t))
    for i in range(n):
        for k in range(5):
            a = i * 6 + k
            q.append((a, a + 6, a + 7, a + 1))
    ob = mesh(v, q, mat, "curtain", True)
    ob.modifiers.new("t", "SOLIDIFY").thickness = .008


def window(f, u, z, w=.9, h=1.15, color=(0.16, 0.055, 0.045)):
    fr = timber(DARK, "z")
    f.box(u - w / 2, u + w / 2, .0, .012, z, z + h, pane(f))
    for a, b, c, d in ((u - w / 2 - .08, u - w / 2, z - .08, z + h + .08), (u + w / 2, u + w / 2 + .08, z - .08, z + h + .08), (u - w / 2, u + w / 2, z - .08, z), (u - w / 2, u + w / 2, z + h, z + h + .08)):
        f.box(a, b, 0, .07, c, d, fr)
    f.box(u - .02, u + .02, 0, .04, z, z + h, fr)
    for k in (.36, .7):
        f.box(u - w / 2, u + w / 2, 0, .035, z + h * k - .015, z + h * k + .015, fr)
    f.box(u - w / 2 - .14, u + w / 2 + .14, 0, .20, z - .12, z - .08, timber(OAK, "x"))
    for i in range(9):  # sól na parapecie
        heap(f.p(u - w / 2 + (i + .5) * w / 9, .11, z - .08), .07, .018, salt(), i, .6)
    rod(f.p(u - w / 2 - .32, .12, z + h + .17), f.p(u + w / 2 + .32, .12, z + h + .17), .013, BRASS())
    c = cloth(color)
    curtain(f, u - w / 2 - .28, u - w / 2 + .10, z - .42, z + h + .16, c)
    curtain(f, u + w / 2 - .10, u + w / 2 + .28, z - .42, z + h + .16, c)


DOORS = []  # drzwi budowanego pokoju: środek progu, kierunek do pokoju, kierunek od zawiasów do klamki, szerokość i wysokość


def door(f, u, w=.98, h=2.08):
    a, b, c = Vector(f.p(u, 0, 0)), Vector(f.p(u, 1, 0)), Vector(f.p(u + 1, 0, 0))
    DOORS.append((a, b - a, c - a, w, h))
    fr = timber(DARK, "z")
    f.box(u - w / 2, u + w / 2, 0, .03, 0, h, planks((0.15, 0.09, 0.048), .16, "z", .6))
    for s in (-1, 1):
        f.box(u + s * w / 2, u + s * (w / 2 + .12), 0, .08, 0, h + .12, fr)
    f.box(u - w / 2 - .16, u + w / 2 + .16, 0, .10, h, h + .14, timber(DARK, "x"))
    for z in (.32, 1.72):
        f.box(u - w / 2 + .03, u + w / 2 - .06, .03, .055, z, z + .13, timber(OAK, "x"))
        f.box(u - w / 2, u - w / 2 + .5, .055, .065, z + .045, z + .085, IRON())
    f.box(u + w * .30, u + w * .42, .03, .05, .93, 1.13, IRON())
    lathe(f.p(u + w * .36, .05, 1.03), [(.012, 0), (.012, .04), (.03, .05), (.034, .07), (.02, .09)], BRASS(), 10, Vector(f.p(0, 1, 0)) - Vector(f.p(0, 0, 0)))
    f.box(u + w * .16, u + w * .52, .03, .055, 1.36, 1.40, IRON())  # rygiel
    for i in range(14):  # sól na progu
        heap(f.p(u - w / 2 + (i + .5) * w / 14, .20 + .02 * math.sin(i * 2.1), 0), .075, .028, salt(), i, .8)


def frame(f, u, z, w, h, inner):
    f.box(u - w / 2 - .035, u + w / 2 + .035, 0, .02, z - .035, z + h + .035, timber(DARK, "x"))
    p = [f.p(u + a * w / 2, .024, z + b * h) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    ob = mesh(p, [(0, 1, 2, 3)], inner, "picture")
    uv = ob.data.uv_layers.new()
    flip = f.side in "NW"
    for i, (a, b) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[i].uv = (1 - a if flip else a, b)


def bed(x, y, L=2.0, W=.95):
    """Żelazne łóżko z głową na zachodzie: (x, y) to róg przy ścianie zachodniej i południowy bok."""
    ir = metal((0.055, 0.052, 0.05), .66, .4)
    for u, h in ((x, 1.12), (x + L, .82)):
        for v in (y, y + W):
            rod((u, v, 0), (u, v, h), .022, ir, 10); lathe((u, v, h), [(.022, 0), (.036, .02), (.036, .045), (.012, .07)], BRASS(), 10)
        for z in (h - .04, .42):
            rod((u, y, z), (u, y + W, z), .014, ir)
        for i in range(1, 7):
            rod((u, y + W * i / 7, .42), (u, y + W * i / 7, h - .04), .008, ir, 6)
    for v in (y + .02, y + W - .02):
        beam((x, v, .34), (x + L, v, .34), .035, ir)
    soft((x + L / 2, y + W / 2, .33), (L - .06, W - .02, .20), cloth((0.36, 0.33, 0.27)), r=.06)
    soft((x + .27, y + W / 2, .50), (.40, W - .24, .15), cloth((0.44, 0.42, 0.37)), r=.07, roll=-9)
    wool = plaid((0.12, 0.030, 0.026), (0.040, 0.045, 0.030), (0.30, 0.22, 0.10))

    def drop(px, py):  # koc zwisa z brzegu od strony pokoju
        out = max(0, y + .02 - py)
        return .565 - min(out * 3.2, .34) + .012 * math.sin(px * 9)
    sheet(x + .62, y - .10, x + L - .04, y + W - .02, drop, wool, 3, .022, 44)
    sheet(x + .50, y - .06, x + .80, y + W - .02, lambda px, py: drop(px, py) + .016, cloth((0.46, 0.44, 0.39)), 5, .016, 26)


def trunk(x, y, rot=0.0, L=1.25, D=.64, H=.46):
    """Okuty kufer z wypukłym wiekiem. Przód patrzy w lokalne -Y."""
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    before = set(bpy.data.objects)
    wd, ir = planks((0.16, 0.080, 0.036), .15, "x", .6), metal((0.10, 0.085, 0.06), .70, .4)
    bx(-L / 2, -D / 2, .05, L / 2, D / 2, H, wd)
    n, prof = 10, []
    for i in range(n + 1):
        a = math.pi * i / n
        prof.append((-D / 2 * math.cos(a), H + .015 + .05 + .17 * math.sin(a)))
    prof = [(-D / 2, H + .015)] + prof + [(D / 2, H + .015)]
    def shell(u0, u1, grow, mat):
        v = [(u, p * (1 + grow / (D / 2)), z + (grow if 0 < i < len(prof) - 1 else 0)) for u in (u0, u1) for i, (p, z) in enumerate(prof)]
        k = len(prof)
        mesh(v, [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)] + [tuple(range(k))[::-1], tuple(range(k, 2 * k))], mat, "lid")
    shell(-L / 2, L / 2, 0, wd)
    for u in (-L / 2 + .03, -L * .22, L * .22, L / 2 - .03):  # okucia
        shell(u - .03, u + .03, .012, ir)
        bx(u - .03, -D / 2 - .012, .05, u + .03, D / 2 + .012, H, ir)
        for z in (.10, .25, .40, H + .045):
            lathe((u, -D / 2 - .012, z), [(.012, 0), (.008, .008)], BRASS(), 6, (0, -1, 0))
    bx(-L / 2 - .008, -D / 2 - .010, H - .035, L / 2 + .008, D / 2 + .010, H, ir); bx(-L / 2 - .008, -D / 2 - .010, .03, L / 2 + .008, D / 2 + .010, .08, ir)
    bx(-.075, -D / 2 - .03, H - .13, .075, -D / 2 - .008, H + .07, BRASS()); bx(-.012, -D / 2 - .036, H - .075, .012, -D / 2 - .03, H - .03, flat((0.01, 0.01, 0.01)))
    for s in (-1, 1):
        sweep([(s * (L / 2 + .012), -.11, .30), (s * (L / 2 + .05), -.08, .27), (s * (L / 2 + .05), .08, .27), (s * (L / 2 + .012), .11, .30)], .022, .022, flat((0.07, 0.035, 0.02), .7))
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def books(x0, x1, y0, z, h, rr, full=.86):
    """Rząd książek na półce, grzbietami w stronę -Y."""
    tint = [(0.13, 0.030, 0.025), (0.035, 0.060, 0.045), (0.040, 0.045, 0.085), (0.16, 0.10, 0.045), (0.075, 0.045, 0.028), (0.20, 0.17, 0.11), (0.09, 0.02, 0.05)]
    x, end = x0, x0 + (x1 - x0) * full
    while x < end:
        t, k, d = rr.uniform(.022, .058), h * rr.uniform(.62, .93), rr.uniform(.15, .21)
        c, lean = tint[rr.randrange(len(tint))], rr.choice((0, 0, 0, 0, 0, 6))
        if rr.random() < .06:
            x += rr.uniform(.05, .12)
            lean = 14
        box((x + t / 2 + (k * .5 * math.sin(math.radians(lean))), y0 + d / 2, z), (t, d, k), flat(c, .7, .2, .35), roll=lean)
        if t > .034 and not lean:
            for q in (.18, .78):
                bx(x + .002, y0 - .002, z + k * q, x + t - .002, y0 + .001, z + k * q + .012, BRASS())
        x += t + .003 + (k * math.sin(math.radians(lean)) if lean else 0)


def bookcase(x0, x1, y, h=2.12, d=.32, seed=4, gaps=0.0):
    """gaps: jaka część przegródek jest prawie pusta, bo książki leżą na podłodze."""
    wd, rr = timber(DARK, "z"), random.Random(seed)
    bx(x0, y - .02, 0, x1, y, h, planks(DARK, .2, "z"))
    for x in (x0, x1 - .04, (x0 + x1) / 2 - .02):
        bx(x, y - d, 0, x + .04, y, h, wd)
    zs = [.10, .52, .92, 1.30, 1.68]
    for z in zs + [h - .04]:
        bx(x0, y - d, z - .035, x1, y, z, timber(DARK, "x"))
    bx(x0 - .04, y - d - .03, h - .04, x1 + .04, y, h + .03, timber(DARK, "x"))
    for i, z in enumerate(zs):
        top = (zs + [h - .04])[i + 1] - .035
        for j, (a, b) in enumerate(((x0 + .05, (x0 + x1) / 2 - .03), ((x0 + x1) / 2 + .03, x1 - .05))):
            if (i, j) == (3, 1):  # sól, puszka i kilka książek na leżąco
                lathe((a + .13, y - .17, z), [(.055, 0), (.06, .02), (.06, .13), (.045, .15), (.045, .17)], kit.glass(), 14); lathe((a + .13, y - .17, z + .004), [(.05, 0), (.052, .09), (.01, .10)], salt(), 14)
                for k in range(4):
                    box((a + .46, y - .17, z + k * .045), (.24 - k * .015, .17, .042), flat(((0.13, 0.03, 0.025), (0.05, 0.06, 0.09), (0.2, 0.17, 0.11), (0.03, 0.06, 0.04))[k], .7), rr.uniform(-12, 12))
                continue
            full = rr.uniform(.72, .99)
            books(a, b, y - d + .05, z, top - z, rr, full * rr.uniform(.12, .5) if gaps and rr.random() < gaps else full)


def stove(x, y):
    """Żeliwny piecyk z drzwiczkami od zachodu, na kamiennej płycie."""
    ir, hot = metal((0.035, 0.034, 0.036), .72, .5), glow((1.0, 0.30, 0.05), 9.0)
    bx(x - .55, y - .5, 0, x + .42, y + .5, .05, kit.stone((0.20, 0.19, 0.18), .6, False))
    for a in range(4):
        rod((x + .17 * (1 if a & 1 else -1), y + .17 * (1 if a & 2 else -1), .05), (x + .2 * (1 if a & 1 else -1), y + .2 * (1 if a & 2 else -1), .24), .025, ir)
    lathe((x, y, .22), [(.24, 0), (.27, .03), (.27, .07), (.245, .10), (.255, .30), (.245, .52), (.27, .55), (.28, .59), (.20, .63), (.09, .65)], ir, 20)
    for k in range(5):  # szczeliny drzwiczek świecą
        q = bx(x - .262, y - .085, .40 + k * .034, x - .235, y + .085, .418 + k * .034, hot)
        q.lightgroup, q.visible_shadow = "flicker", False
    for a, b, c, d in ((-.12, .12, .36, .385), (-.12, .12, .58, .60), (-.12, -.095, .36, .60), (.095, .12, .36, .60)):
        bx(x - .275, y + a, c, x - .235, y + b, d, ir)
    rod((x, y, .85), (x, y, 3.3), .062, ir, 14)["sciana"] = "rura"
    for z in (1.35, 2.0, 2.6):
        lathe((x, y, z), [(.068, 0), (.072, .02), (.068, .04)], ir, 14)["sciana"] = "rura"
    lathe((x - .1, y - .1, .84), [(.085, 0), (.10, .03), (.09, .10), (.05, .13), (.02, .14), (.025, .165)], metal((0.10, 0.12, 0.13), .6, .35), 16)
    sweep([(x - .18, y - .1, .93), (x - .16, y - .1, 1.02), (x - .1, y - .1, 1.05), (x - .04, y - .1, 1.02), (x - .02, y - .1, .93)], .014, .014, ir, (0, 1, 0))
    lamp((x - .42, y, .50), FIRE, 26, .10, True)


def logs(x, y, rows=4):
    rr, bark, cut = random.Random(8), kit.flat((0.075, 0.05, 0.035), .95, .8, .6), flat((0.27, 0.18, 0.095), .85)
    for j in range(rows):
        for i in range(5 - (j % 2)):
            r, a = rr.uniform(.045, .06), rr.uniform(-.03, .03)
            p, q = Vector((x - .22 + a, y - .24 + (i + (j % 2) * .5) * .115, .06 + j * .098)), Vector((x + .2 + a, y - .24 + (i + (j % 2) * .5) * .115 + rr.uniform(-.02, .02), .06 + j * .098))
            rod(p, q, r, bark, 9); rod(p - Vector((.004, 0, 0)), p + Vector((.002, 0, 0)), r * .9, cut, 9)


def armchair(x, y, rot):
    before = set(bpy.data.objects)
    le, wd = cloth((0.115, 0.075, 0.040), .6), timber(DARK, "z")
    soft((0, 0, .16), (.74, .74, .20), le); soft((0, -.05, .34), (.52, .60, .15), le, r=.07)
    soft((0, .33, .30), (.72, .20, .74), le, r=.09, tilt=-9)
    for s in (-1, 1):
        soft((s * .345, -.03, .20), (.17, .72, .42), le, r=.08)
        for v in (-.3, .3):
            lathe((s * .3, v, 0), [(.02, 0), (.034, .16)], wd, 8)
    soft((-.05, .20, .47), (.38, .13, .34), plaid((0.05, 0.075, 0.06), (0.16, 0.13, 0.075), (0.25, 0.20, 0.10), .12), r=.06, tilt=-18, rot=8)
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def table(x0, y0, x1, y1, z, drawer=True):
    wd, w = timber(OAK, "x"), .055
    bx(x0 - .04, y0 - .04, z - .035, x1 + .04, y1, z, wd)
    bx(x0 + .01, y0 + .01, z - .15, x1 - .01, y1 - .01, z - .035, wd)
    for x in (x0, x1 - w):
        for y in (y0, y1 - w):
            bx(x, y, 0, x + w, y + w, z - .035, timber(OAK, "z"))
    if drawer:
        bx(x0 + .12, y0 - .004, z - .135, x1 - .12, y0 + .012, z - .05, timber(DARK, "x"))
        lathe(((x0 + x1) / 2, y0 - .004, z - .093), [(.008, 0), (.016, .012), (.012, .022)], BRASS(), 8, (0, -1, 0))


def chair(x, y, rot):
    before, wd = set(bpy.data.objects), timber(OAK, "z")
    box((0, 0, .43), (.42, .42, .035), wd)
    for a in (-1, 1):
        rod((a * .18, -.18, 0), (a * .17, -.17, .44), .017, wd); rod((a * .19, .20, 0), (a * .18, .19, .45), .018, wd); rod((a * .18, .19, .45), (a * .17, .25, .95), .017, wd)
        rod((a * .175, -.17, .2), (a * .185, .19, .2), .010, wd)
    for z in (.62, .76, .90):
        sweep([(-.17, .19 + (z - .45) * .12, z), (0, .215 + (z - .45) * .12, z), (.17, .19 + (z - .45) * .12, z)], .016, .07, wd)
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def oil_lamp(x, y, z, power, r=1.0):
    """power 0: zgaszona."""
    lathe((x, y, z), [(.07 * r, 0), (.075 * r, .012), (.03 * r, .03), (.055 * r, .06), (.06 * r, .10), (.03 * r, .13), (.035 * r, .145)], BRASS(), 16)
    b = lathe((x, y, z + .145), [(.028 * r, 0), (.046 * r, .05), (.042 * r, .10), (.024 * r, .17), (.023 * r, .22)], glow((1.0, 0.60, 0.22), 9.0) if power else kit.glass(), 14)
    b.visible_shadow = False
    if power:
        lamp((x, y, z + .24), LAMP, power, .05)


def candle(x, y, z, h, power):
    lathe((x, y, z), [(.055, 0), (.06, .012), (.02, .014)], BRASS(), 14); lathe((x, y, z + .012), [(.016, 0), (.014, h)], flat((0.55, 0.50, 0.38), .5), 10)
    if not power:
        return
    f = lathe((x, y, z + .016 + h), [(.003, 0), (.009, .014), (.006, .032), (.001, .046)], glow((1.0, 0.66, 0.28), 34.0), 8)
    f.visible_shadow = False
    lamp((x, y, z + h + .06), LAMP, power, .03)


def suitcase(c, s, col, rot):
    box(c, s, flat(col, .7, .4, .4), rot)
    a = math.radians(rot)
    for k in (-.3, .3):
        box((c[0] + k * s[0] * math.cos(a), c[1] + k * s[0] * math.sin(a), c[2] - .002), (.035, s[1] + .01, s[2] + .008), flat((0.05, 0.03, 0.018), .6), rot)


def washbasin(x, y):
    """Emaliowana umywalka na nodze przy wschodniej ścianie x: kran, rura, woda na dnie, ręcznik i zmatowiałe lustro. y: środek."""
    white, steel = flat((0.62, 0.61, 0.55), .22, .12, .18), metal((0.42, 0.29, 0.09), .70, .28)
    c = (x - .27, y)
    lathe((*c, 0), [(.15, 0), (.15, .03), (.095, .07), (.075, .30), (.085, .58), (.13, .68)], white, 20)
    lathe((*c, .66), [(.10, 0), (.20, .05), (.245, .13), (.252, .175), (.245, .185), (.222, .182), (.205, .13), (.15, .065), (.05, .045), (0, .045)], white, 28)
    bx(x - .16, y - .235, .78, x - .02, y + .235, .845, white)
    bx(x - .045, y - .26, .80, x - .02, y + .26, 1.06, white)                        # fartuch na ścianie
    lathe((*c, .742), [(.158, 0), (0, .001)], flat((0.20, 0.23, 0.22), .06, .05, .1), 24)   # woda na dnie
    for s in (-1, 1):                                                                # rdzawe zacieki pod kranem
        box((x - .20 - .02 * s, y + .012 * s, .800), (.012, .010, .10), flat((0.20, 0.085, 0.035), .5), 0, 0, 18)
    rod((x - .10, y, .845), (x - .10, y, .985), .014, steel); rod((x - .10, y, .975), (x - .235, y, .960), .013, steel); rod((x - .235, y, .965), (x - .235, y, .915), .012, steel)
    for s in (-1, 1):
        rod((x - .10, y + .13 * s, .845), (x - .10, y + .13 * s, .895), .012, steel)
        for a in (0, 90):
            box((x - .10, y + .13 * s, .897), (.075, .014, .012), steel, 45 + a)
    rod((x - .08, y + .05, .62), (x - .08, y + .05, .02), .016, IRON())
    box((x - .15, y - .185, .852), (.05, .075, .022), flat((0.36, 0.33, 0.20), .5), 12)     # mydło
    w = Face("W", x - .02)
    w.box(y - .21, y + .21, 0, .025, 1.24, 1.78, timber(DARK, "z"))
    w.box(y - .175, y + .175, .025, .029, 1.275, 1.745, metal((0.20, 0.21, 0.20), .62, .42))  # lustro dawno nic nie odbija
    rod((x - .10, y - .42, 1.18), (x - .10, y - .30, 1.18), .009, steel); rod((x - .02, y - .36, 1.18), (x - .10, y - .36, 1.18), .009, steel)
    curtain(w, y - .42, y - .30, .72, 1.19, cloth((0.33, 0.30, 0.24)), 3, .09)


# ------------------------------------------------------------------ pokoje ---
def schronienie():
    """Dom przy kościele (14), piętro: bezpieczny pokój. Drzwi wychodzą na południe, na taras."""
    X0, X1, Y0, Y1, H, RIDGE = -3.3, 3.3, -2.6, 2.6, 2.45, 3.6
    N, S, W, E = Face("S", Y1), Face("N", Y0), Face("E", X0), Face("W", X1)
    T = .25
    bx(X0 - T, Y0 - T, -.1, X1 + T, Y1 + T, 0, planks((0.15, 0.092, 0.050), .19, "x", .55))
    paper, wains = wallpaper(), planks((0.115, 0.068, 0.036), .13, "z", .65)
    for f, a, b in ((N, X0, X1), (S, X0, X1), (W, Y0, Y1), (E, Y0, Y1)):
        f.box(a, b, -T, 0, 0, RIDGE + .2, paper)
        f.box(a, b, 0, .02, 0, .95, wains); f.box(a, b, 0, .045, .93, .99, timber(DARK, "x" if f in (N, S) else "y")); f.box(a, b, 0, .035, 0, .13, timber(DARK, "x" if f in (N, S) else "y"))
    roof, bm = planks((0.12, 0.075, 0.043), .2, "x"), timber((0.105, 0.062, 0.034), "y")
    for s in (-1, 1):
        mesh([(X0 - T, s * 2.75, H - .06), (X1 + T, s * 2.75, H - .06), (X1 + T, 0, RIDGE), (X0 - T, 0, RIDGE), (X0 - T, s * 2.75, H + .2), (X1 + T, s * 2.75, H + .2), (X1 + T, 0, RIDGE + .26), (X0 - T, 0, RIDGE + .26)], kit.BOX_F, roof, "sufit")
        for i in range(7):
            x = X0 + .15 + i * (X1 - X0 - .3) / 6
            beam((x, s * 2.62, H - .08), (x, 0, RIDGE - .07), .13, bm)
    beam((X0, 0, RIDGE - .12), (X1, 0, RIDGE - .12), .16, timber((0.105, 0.062, 0.034), "x"))
    for x in (-1.05, 1.05):
        beam((x, -1.55, 2.92), (x, 1.55, 2.92), .14, bm)

    door(S, .6)
    window(W, -.55, 1.05); window(S, 2.25, 1.05)
    lamp((X0 + .30, -.55, 1.75), COLD, 9, .30); lamp((2.25, Y0 + .30, 1.75), COLD, 6, .30)

    # łóżko, stolik nocny i biurko
    bed(X0 + .08, Y1 - 1.05)
    table(-1.02, Y1 - .42, -.62, Y1 - .02, .60)
    candle(-.90, Y1 - .20, .60, .10, 0)
    frame(N, -.66, .66, .11, .15, flat((0.30, 0.26, 0.19), .5, .2, .7))
    table(-.22, Y1 - .62, 1.02, Y1 - .02, .77)
    oil_lamp(.80, Y1 - .26, .77, 20)
    pg = flat((0.50, 0.46, 0.35), .9, .1, .25)
    box((.30, Y1 - .36, .77), (.17, .24, .022), pg, 6, roll=4); box((.475, Y1 - .345, .77), (.17, .24, .022), pg, 6, roll=-4); box((.387, Y1 - .352, .766), (.37, .26, .008), flat((0.07, 0.03, 0.02)), 6)
    for k, (c, r_) in enumerate((((0.05, 0.06, 0.09), 14), ((0.13, 0.03, 0.025), -6), ((0.16, 0.10, 0.045), 9))):
        box((-.04, Y1 - .25, .77 + k * .042), (.25, .18, .04), flat(c, .7), r_)
    lathe((.60, Y1 - .20, .77), [(.03, 0), (.032, .035), (.014, .045), (.016, .06)], kit.glass(), 10)
    # w zeszycie ktoś liczył dni, a ostatni wpis to kreska przez całą stronę
    ink = flat((0.03, 0.03, 0.05), .8, .1, .3)
    def line(page, u0, u1, v, w=.0022, slope=0.0):
        c, r_ = ((.30, Y1 - .36), 4) if page == 0 else ((.475, Y1 - .345), -4)
        m = Matrix.Translation((*c, .7922)) @ Matrix.Rotation(math.radians(r_), 4, "Z")
        q = [m @ Vector((u0, v - w, 0)), m @ Vector((u1, v - w + slope, 0)), m @ Vector((u1, v + w + slope, 0)), m @ Vector((u0, v + w, 0))]
        mesh(q, [(0, 1, 2, 3)], ink, "wpis")
    rr = random.Random(11)
    for i in range(21):
        page, k = divmod(i, 11)
        u = -.068
        line(page, u, u + .010, .100 - k * .0185); u += .020
        while u < .035 + rr.random() * .03:
            w = rr.uniform(.008, .026)
            line(page, u, min(u + w, .07), .100 - k * .0185 + rr.uniform(-.0008, .0008)); u += w + .006
    line(1, -.066, .070, -.100, .0030, .150)
    # pióra: dwa na stoliku do zabrania i jedno, którym bohater pisze na zbliżeniu
    for k, (at, to) in enumerate((((-.97, Y1 - .36, .604), (.96, .26, .02)), ((-.96, Y1 - .30, .606), (.98, -.10, .05)))):
        for ob in kit.quill(at, to, (0, 0, 1), .30):
            ob["stan"] = 0
    for ob in kit.quill((.452, Y1 - .40, .794), (.62, -.22, .72), (-.3, -.6, .75), .25):
        ob["stan"] = 2
    chair(.36, Y1 - .86, 172)
    frame(N, .38, 1.28, 1.0, .75, picture(os.path.join(ROOT, "assets", "ui", "mapa.png")))
    N.box(-.93, -.63, 0, .008, 1.36, 1.78, flat((0.52, 0.49, 0.40), .9, .1, .2)); N.box(-.93, -.63, .008, .012, 1.66, 1.78, flat((0.24, 0.03, 0.025), .8))
    N.text("1987", -.78, 1.72, .085, flat((0.6, 0.56, 0.46)), .013); N.text("PAŹDZIERNIK", -.78, 1.635, .034, flat((0.04, 0.03, 0.03)), .010)
    for i in range(31):  # skreślone dni
        c, r_ = (i + 3) % 7, (i + 3) // 7
        N.box(-.90 + c * .036, -.878 + c * .036, .008, .011, 1.575 - r_ * .042, 1.592 - r_ * .042, flat((0.35, 0.03, 0.025) if i < 11 else (0.08, 0.07, 0.06)))

    bookcase(1.30, 3.02, Y1 - .01)
    stove(2.78, .62); logs(2.98, -.30)
    lathe((2.45, -.18, 0), [(.11, 0), (.15, .26), (.155, .27)], metal((0.10, 0.10, 0.11), .5), 14); heap((2.45, -.18, .19), .13, .10, flat((0.015, 0.015, 0.016), .7, 1.0), 2)
    washbasin(X1, 1.70)
    armchair(2.42, -1.62, 232)
    trunk(X0 + .42, -.62, 90)
    suitcase((-2.72, -2.18, 0), (.82, .52, .24), (0.10, 0.055, 0.028), 6); suitcase((-2.78, -2.20, .24), (.66, .44, .19), (0.05, 0.065, 0.055), -9)
    lathe((-2.72, -2.2, .43), [(.09, 0), (.10, .02), (.085, .05), (.07, .06)], IRON(), 12); lathe((-2.72, -2.2, .49), [(.06, 0), (.075, .08), (.055, .17)], kit.glass(), 12); lathe((-2.72, -2.2, .66), [(.07, 0), (.03, .05), (.02, .07)], IRON(), 12)

    # wieszak przy drzwiach: płaszcz, kask górnika, buty
    S.box(-1.35, -.35, 0, .03, 1.62, 1.74, timber(OAK, "x"))
    for u in (-1.2, -.95, -.70, -.45):
        rod(S.p(u, .03, 1.68), S.p(u, .11, 1.71), .009, IRON())
    curtain(S, -1.36, -.98, .72, 1.66, cloth((0.115, 0.095, 0.060)), 3, .12)
    lathe(S.p(-.62, .16, 1.60), [(.17, 0), (.15, .012), (.14, .05), (.10, .12), (.03, .15)], metal((0.36, 0.25, 0.05), .62, .5), 16)
    for x, r_ in ((-1.22, 4), (-1.02, -8)):
        soft((x, Y0 + .20, 0), (.11, .28, .09), flat((0.05, 0.032, 0.02), .6), r_, .04); soft((x, Y0 + .12, .03), (.10, .12, .26), flat((0.05, 0.032, 0.02), .6), r_, .04)

    # ściany: krzyż nad łóżkiem, zdjęcia, zegar stojący na 3:07 jak ten na ratuszu, półka z puszkami
    N.box(-2.47, -2.43, 0, .03, 1.52, 1.92, timber(DARK, "z")); N.box(-2.57, -2.33, 0, .032, 1.76, 1.80, timber(DARK, "x"))
    old = flat((0.26, 0.21, 0.14), .6, .3, .8)
    frame(W, .62, 1.42, .30, .38, old); frame(W, 1.02, 1.55, .20, .26, old); frame(W, -1.72, 1.45, .34, .26, old); frame(S, -2.45, 1.40, .42, .32, old)
    ax = (-1, 0, 0)
    lathe(E.p(-.42, 0, 1.82), [(.20, 0), (.20, .05), (.17, .06), (.165, .045)], timber(DARK, "z"), 24, ax); lathe(E.p(-.42, .046, 1.82), [(.163, 0), (.163, .003)], flat((0.55, 0.51, 0.40), .6, .1, .3), 24, ax)
    for a, L, w in ((93, .085, .016), (42, .13, .010)):
        a = math.radians(a)
        beam(E.p(-.42, .054, 1.82), E.p(-.42 - L * math.sin(a), .054, 1.82 + L * math.cos(a)), w, flat((0.02, 0.02, 0.02)), .006)
    for h in range(12):
        a = h * math.pi / 6
        E.box(-.42 + .14 * math.sin(a) - .006, -.42 + .14 * math.sin(a) + .006, .049, .052, 1.82 + .14 * math.cos(a) - .010, 1.82 + .14 * math.cos(a) + .010, flat((0.02, 0.02, 0.02)))
    E.box(-1.75, -.80, 0, .20, 1.42, 1.45, timber(OAK, "y"))
    for u in (-1.6, -.95):
        E.box(u - .015, u + .015, 0, .16, 1.30, 1.42, timber(OAK, "z"))
    for u, r_, h, c in ((-1.62, .045, .11, (0.25, 0.05, 0.03)), (-1.50, .045, .11, (0.06, 0.10, 0.08)), (-1.36, .055, .15, (0.30, 0.26, 0.16)), (-1.22, .035, .19, (0.03, 0.06, 0.03)), (-1.10, .045, .11, (0.25, 0.05, 0.03)), (-.93, .06, .09, (0.13, 0.13, 0.13))):
        lathe(E.p(u, .10, 1.45), [(r_, 0), (r_, h), (r_ * .85, h + .004)], metal(c, .74, .45), 12)

    # skrzynka z radiem, książki przy fotelu
    kit.crate(1.55, Y0 + .30, 0, .50, 4)
    box((1.55, Y0 + .30, .50), (.40, .20, .25), timber((0.14, 0.065, 0.028), "x"), 184); box((1.545, Y0 + .404, .54), (.20, .006, .16), cloth((0.24, 0.19, 0.11)), 184)
    lathe((1.68, Y0 + .40, .64), [(.03, 0), (.028, .02)], BRASS(), 12, (0, 1, 0)); lathe((1.68, Y0 + .40, .56), [(.018, 0), (.016, .02)], BRASS(), 10, (0, 1, 0))
    for k, (c, r_) in enumerate((((0.05, 0.06, 0.09), 20), ((0.13, 0.03, 0.025), 48), ((0.16, 0.10, 0.045), 31), ((0.035, 0.06, 0.045), 12))):
        box((1.72, -1.28, k * .045), (.26, .19, .043), flat(c, .7), r_)

    # dywan
    for k, (dx, dy, m) in enumerate(((1.30, .88, (0.22, 0.17, 0.10)), (1.24, .84, (0.13, 0.028, 0.022)), (1.08, .68, (0.030, 0.036, 0.050)), (1.02, .62, (0.15, 0.035, 0.026)))):
        bx(.12 - dx, -.52 - dy, 0, .12 + dx, -.52 + dy, .006 + k * .0025, cloth(m))
    for i in range(3):
        for s in (-1, 1):
            q = bx(-.16, -.16, .013, .16, .16, .016, cloth((0.24, 0.17, 0.08)))
            q.matrix_world = Matrix.Translation((.12 - .62 + i * .62, -.52, 0)) @ Matrix.Rotation(math.radians(45), 4, "Z") @ Matrix.Diagonal((1 if s > 0 else .6, 1 if s > 0 else .6, 1 if s > 0 else 1.1, 1))
            if s < 0:
                q.data.materials[0] = cloth((0.030, 0.036, 0.050))

    # lampa pod belką
    rod((.1, 0, 2.42), (.1, 0, RIDGE - .2), .008, IRON(), 6)
    lathe((.1, 0, 2.28), [(.26, 0), (.20, .06), (.06, .13), (.03, .16)], metal((0.045, 0.06, 0.05), .7, .5), 18)
    b = lathe((.1, 0, 2.14), [(.03, 0), (.05, .04), (.045, .10), (.03, .16)], glow((1.0, 0.62, 0.26), 5.0), 12)
    b.visible_shadow = False
    lathe((.1, 0, 2.06), [(.04, 0), (.055, .03), (.03, .08)], BRASS(), 12)
    lamp((.1, 0, 2.12), LAMP, 26, .07)

    solid = [(X0 - 1, Y0 - 1, X0 + .02, Y1 + 1), (X1 - .02, Y0 - 1, X1 + 1, Y1 + 1), (X0 - 1, Y0 - 1, X1 + 1, Y0 + .04), (X0 - 1, Y1 - .02, X1 + 1, Y1 + 1),
             (X0, Y1 - 1.13, X0 + 2.12, Y1), (-1.06, Y1 - .46, -.6, Y1), (-.26, Y1 - .68, 1.06, Y1), (.16, Y1 - 1.06, .56, Y1 - .6), (1.26, Y1 - .36, X1, Y1),
             (2.42, .12, X1, 1.12), (X1 - .54, 1.44, X1, 1.96), (2.28, -.62, X1, .1), (1.98, -2.1, X1, -1.16), (X0, -1.28, X0 + .78, .04), (X0, Y0, -2.26, -1.88), (-1.4, Y0, -.92, Y0 + .3), (1.28, Y0, 1.82, Y0 + .58), (1.58, -1.42, 1.98, -1.14)]
    return dict(
        offset=(0, -150, 0), map=(760, 416), ambient=(0.030, 0.023, 0.017), fire=True, solid=solid, start=(.6, -1.9),
        cameras={
            "schron_drzwi": dict(pos=(1.25, 2.12, 2.48), at=(-1.25, -1.35, .55), fov=60, zone=[(X0, Y0, 1.25, .45)], hold=[(X0, Y0, 1.55, .75)]),
            "schron_lozko": dict(pos=(-.05, -2.25, 2.30), at=(-1.25, 1.75, .62), fov=58, zone=[(X0, .45, .85, Y1)], hold=[(X0, .15, 1.15, Y1)]),
            "schron_piec": dict(pos=(-2.75, -2.10, 2.36), at=(1.45, .75, .85), fov=54, zone=[(.85, .45, X1, Y1), (1.25, Y0, X1, .45)], hold=[(.55, .2, X1, Y1), (.95, Y0, X1, .45)]),
            "schron_lozko_po": dict(pos=(-.05, -2.25, 2.30), at=(-1.25, 1.75, .62), fov=58, zone=[], hold=[], stan=1),
            "schron_piec_po": dict(pos=(-2.75, -2.10, 2.36), at=(1.45, .75, .85), fov=54, zone=[], hold=[], stan=1),
            "schron_zeszyt": dict(pos=(.30, 1.70, 1.36), at=(.40, Y1 - .33, .77), fov=44, zone=[], hold=[], stan=2, naswietlenie=.34),
        })


ROOMS = {"schronienie": schronienie}


def sees_window(c):
    m, k = render.cam_matrix(c).inverted(), math.tan(math.radians(c["fov"]) / 2)
    for ob in bpy.data.objects:
        if ob.type == "MESH" and any(q and q.name.startswith("night") for q in ob.data.materials):
            for v in ob.data.vertices:
                p = m @ (ob.matrix_world @ v.co)
                if p.z < -.1 and abs(p.y / p.z) < k * 1.02 and abs(p.x / p.z) < k * 1.36:
                    return True
    return False


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--rooms", default="")
    a.add_argument("--cams", default="")
    a.add_argument("--samples", type=int, default=64)
    a.add_argument("--json-only", action="store_true")
    a.add_argument("--dzien", action="store_true")
    a.add_argument("--klatki", action="store_true", help="same klatki ruchu, bez zwykłych ujęć")
    a.add_argument("--okna", action="store_true", help="tylko ujęcia, w których widać jakieś okno")
    a.add_argument("--spis", action="store_true", help="niczego nie renderuje, wypisuje ujęcia, które by wyrenderował")
    a.add_argument("--kadry", action="store_true", help="niczego nie renderuje, sprawdza, czy kamery pokazują Marka i drogę przed nim, patrz kadry.py")
    a.add_argument("--out", default=os.path.join(ROOT, "assets", "backgrounds"))
    a = a.parse_args()
    kit.DAY = a.dzien
    import cave
    import cellars
    import crypt_room
    import houses
    import kadry
    import parish
    import road
    import town
    import villa
    import villa_attic
    import villa_far
    import villa_cellar
    import villa_rooms
    import villa_upper
    data = dict(rooms={}, cameras={}, lights=[], colliders=[], occluders=[])
    for room, build in {**ROOMS, **houses.ROOMS, **cellars.ROOMS, **crypt_room.ROOMS, **cave.ROOMS, "willa": villa.willa, **villa_rooms.ROOMS, **villa_upper.ROOMS, **villa_attic.ROOMS, **villa_far.ROOMS, **villa_cellar.ROOMS, **town.ROOMS, **parish.ROOMS, **road.ROOMS}.items():
        if (a.kadry or a.out != os.path.join(ROOT, "assets", "backgrounds")) and a.rooms and room not in a.rooms.split(","):  # próba jednego pokoju nie czeka na resztę
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kit._mats.clear(); kit.FONT.clear(); kit.LIGHTS.clear(); houses.rooms.DOORS.clear()
        houses.rooms.ROOM[0] = ROOM[0] = room  # uruchomiony plik i ten zaimportowany przez houses.py to dwa osobne moduły
        d = build()
        bpy.context.view_layer.update()
        o = Vector(d["offset"])
        g = lambda p: render.g3(Vector(p) + o)
        rect = lambda r: render.rects([(r[0] + o.x, r[1] + o.y, r[2] + o.x, r[3] + o.y)])[0]
        data["rooms"][room] = dict(offset=render.g3(o), map=d["map"], ambient=d["ambient"], fire=d["fire"], **({"pulse": True, "fog": d["fog"]} if d.get("pulse") else {}), **({"area": rect(d["area"])} if "area" in d else {}), start=[round(d["start"][0] + o.x, 3), round(-d["start"][1] - o.y, 3)])
        if room.startswith("willa"):  # te drzwi gra potrafi otworzyć w samym obrazku, patrz World.open_door
            data["rooms"][room]["doors"] = [dict(at=g(p), out=render.g3(n), side=render.g3(s), wide=w, high=h) for p, n, s, w, h in houses.rooms.DOORS]
        data["lights"] += [dict(l, pos=g(l["pos"])) for l in kit.LIGHTS]
        data["colliders"] += [["r", *rect(r)] for r in d["solid"]]
        data["colliders"] += [["c", round(x + o.x, 3), round(-y - o.y, 3), r] for x, y, r in d.get("round", [])]
        data["occluders"] += [rect(r) for r in d.get("occluders", [])]
        for name, c in d["cameras"].items():
            c.update(room=room, fill=c.get("fill", []), fog=d.get("fog"))
            m = render.cam_matrix(c)
            data["cameras"][name] = dict(room=room, pos=g(m.translation), right=render.g3(m.col[0]), up=render.g3(m.col[1]), back=render.g3(m.col[2]), fov=c["fov"],
                                         flicker=render.has_flicker(c), zone=[rect(r) for r in c["zone"]], hold=[rect(r) for r in c["hold"]],
                                         fill=[dict(pos=g(p), color=list(k), power=e) for p, k, e in c["fill"]], **({"near": c["near"]} if "near" in c else {}))
        if a.json_only or a.rooms and room not in a.rooms.split(",") or a.dzien and not d.get("day"):
            continue
        if a.kadry:
            kadry.check(room, d, [n for n in a.cams.split(",") if n])
            continue
        s = render.setup(a.samples)
        s.cycles.max_bounces, s.cycles.diffuse_bounces = 6, 4
        s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
        for name, c in d["cameras"].items():
            state = c.get("stan", 0)
            hour = c.get("pora")  # ujęcie, które istnieje tylko przed zmrokiem ("dzien") albo tylko po nim ("noc"), ma jedną wersję pod własną nazwą
            if a.cams and name not in a.cams.split(",") or a.dzien and state == 1 or hour and (hour == "dzien") != a.dzien:
                continue
            if a.okna and not sees_window(c):
                continue
            if a.spis:
                print("ujęcie", name + ("_dzien" if a.dzien and not hour else ""), flush=True)
                continue
            for ob in bpy.data.objects:  # to samo miejsce przed zdarzeniem i po nim: "stan" widać tylko w tym stanie, a "bez" w każdym poza nim
                if any(tag in ob for tag in ("stan", "bez", "tylko", "poza")):  # "tylko" i "poza" zawężają to jeszcze do jednego ujęcia
                    ob.hide_render = "stan" in ob and not render.gone(ob["stan"], state) or render.gone(ob.get("bez"), state) or ob.get("tylko", name) != name or ob.get("poza") == name
            for ob in bpy.data.objects:  # "przez": to, przez co patrzy to ujęcie, rzuca cień, ale go nie widać
                if "sciana" in ob:
                    ob.visible_camera = ob["sciana"] not in c.get("przez", ())
            if not a.klatki:
                render.take(s, name, c, a.out, "_dzien" if a.dzien and not hour else "")
            if "klatki" in c and not a.dzien:
                render.frames(s, name, c, a.out, *c["klatki"])
    if not a.dzien and not a.kadry and a.out == os.path.join(ROOT, "assets", "backgrounds"):  # próbne ujęcia nie ruszają danych gry
        with open(os.path.join(ROOT, "data", "rooms.json"), "w") as f:
            json.dump(data, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
