"""Przejścia przez drzwi jak w Resident Evil: dla każdych drzwi 24 klatki po 320x240 (6 w rzędzie) w assets/ui/drzwi_NAZWA.png.
Drzwi wyglądają tak, jak na zewnątrz budynku (world.py), a które są czyje, mówi Story.DOORS.

  python door.py [nazwa…] [--klatki 0,9,14 --out KATALOG]
"""
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector
from PIL import Image

import kit
import render
import world
from kit import IRON, WARM, Face, brick, bx, lamp, lathe, metal, planks, plaster, stone, timber

FRAMES, COLS = 24, 6
WALL = Face("S", 0)  # patrzymy na tę ścianę z ulicy: u w prawo, o do kamery, z w górę


def rivets(us, o, z):
    for u in us:
        lathe(WALL.p(u, o, z), [(.016, 0), (.010, .010)], metal((0.3, 0.3, 0.32), .8, .35), 8, (0, -1, 0))


def knob(u, o, z):
    brass = metal((0.42, 0.29, 0.09), .72, .3)
    WALL.box(u - .06, u + .06, o, o + .012, z - .16, z + .10, IRON())
    lathe(WALL.p(u, o + .01, z + .02), [(.014, 0), (.014, .04), (.034, .052), (.040, .075), (.022, .095)], brass, 16, (0, -1, 0))
    WALL.box(u - .006, u + .006, o + .012, o + .015, z - .115, z - .075, kit.flat((0.005, 0.005, 0.005)))


def ring(u, o, z, r=.085):
    """Kołatka: żelazny pierścień na okrągłej blasze."""
    lathe(WALL.p(u, o, z), [(.060, 0), (.055, .012), (.020, .020), (.020, .045), (.0, .050)], IRON(), 14, (0, -1, 0))
    p = [WALL.p(u + r * math.sin(a), o + .035, z - r + r * math.cos(a)) for a in (k * math.tau / 14 for k in range(15))]
    for a, b in zip(p, p[1:]):
        kit.rod(a, b, .011, IRON(), 6)


def strap(a, b, o, z, t=.075):
    """Zawias pasowy od krawędzi a w stronę b, z rozszerzoną końcówką."""
    WALL.box(min(a, b), max(a, b), o, o + .012, z, z + t, IRON())
    lathe(WALL.p(b, o + .006, z + t / 2), [(t * .85, -.006), (t * .85, .006)], IRON(), 12, (0, -1, 0))
    n = max(3, int(abs(b - a) / .17))
    rivets([a + (b - a) * (k + .5) / n for k in range(n)], o + .012, z + t / 2)


# ------------------------------------------------------- skrzydła drzwi (a, b: krawędzie, a po stronie zawiasów) ---
def boards(a, b, h, c):
    """Deski z dwoma zawiasami i mosiężną gałką, jak Face.door na domach."""
    s = 1 if b > a else -1
    WALL.box(min(a, b), max(a, b), -.03, .03, .01, h, planks(c, .16, "z", .6, .62))
    for z in (.35, h - .38):
        strap(a, a + (b - a) * .74, .03, z)
    knob(b - s * .12, .03, 1.05)
    if h >= 2.6:  # ratusz, dom burmistrza i willa
        ring((a + b) / 2, .03, 1.62)


def inner(a, b, h, c):
    """Drzwi w środku domów: deski na trzech poprzeczkach."""
    s = 1 if b > a else -1
    WALL.box(min(a, b), max(a, b), -.03, .03, .01, h, planks(c, .17, "z", .55))
    for z in (.30, 1.05, 1.80):
        WALL.box(min(a, b) + .03, max(a, b) - .03, .03, .055, z, z + .14, timber((0.12, 0.07, 0.036), "x"))
    for z in (.345, 1.845):
        strap(a, a + s * .62, .055, z, .05)
    knob(b - s * .13, .055, 1.06)


def barn(a, b, h, c):
    """Połowa wrót stodoły: jasna rama i krzyż z desek, jak barn() w world.py."""
    s, tr = 1 if b > a else -1, planks((0.30, 0.26, 0.20), .3, "z")
    lo, hi = min(a, b) + .01, max(a, b) - .01
    WALL.box(lo, hi, -.04, .03, .03, h - .02, planks(c, .2, "z", .8, .6))
    for u in (lo, hi - .12):
        WALL.box(u, u + .12, .03, .065, .03, h - .02, tr)
    for z in (.03, h - .16):
        WALL.box(lo, hi, .03, .07, z, z + .14, planks((0.30, 0.26, 0.20), .3, "x"))
    WALL.beam(lo + .1, .2, hi - .1, h - .2, .13, tr, .05); WALL.beam(lo + .1, h - .2, hi - .1, .2, .13, tr, .06)
    for z in (.42, h - .60):
        strap(a, a + s * .55, .07, z, .06)
    WALL.box(b - s * .20 - .015, b - s * .20 + .015, .07, .13, 1.02, 1.34, IRON()); rivets((b - s * .20,), .07, .98)


def gate(a, b, h, c):
    """Połowa wrót kościoła: ciemne deski nabijane ćwiekami, długie okucia i kołatka."""
    s = 1 if b > a else -1
    lo, hi = min(a, b) + .006, max(a, b) - .006
    WALL.box(lo, hi, -.05, .03, .01, h, planks(c, .19, "z", .7, .6))
    for z in (.40, 1.55, 2.60):
        strap(a, b - s * .22, .03, z, .10)
        WALL.box(a + s * .30 - .02, a + s * .30 + .02, .03, .040, z - .16, z + .26, IRON())
    for z in (.90, 1.20, 2.10, 2.32):
        rivets([lo + (hi - lo) * (k + .5) / 6 for k in range(6)], .03, z)
    WALL.box(b - s * .02, b - s * .07, .03, .055, .01, h, IRON())
    ring(b - s * .17, .03, 1.28)


# --------------------------------------------------------------------- ościeża ---
def stones(w, h, wall):
    """Kamienna rama i próg jak przy Face.door, a dookoła ściana domu."""
    fr = stone((0.24, 0.23, 0.21), .6, False)
    for s in (-1, 1):
        WALL.box(*sorted((s * w / 2, s * (w / 2 + .16))), -.12, .12, 0, h + .16, fr)
        WALL.box(*sorted((s * (w / 2 + .15), s * (w / 2 + 4))), -.12, 0, -.2, h + 4, wall)
    WALL.box(-w / 2 - .2, w / 2 + .2, -.12, .17, h, h + .2, fr)
    WALL.box(-w / 2 - .16, w / 2 + .16, -.12, 0, h + .19, h + 4, wall)
    WALL.box(-w / 2 - .12, w / 2 + .12, -.12, .32, -.12, .0, fr)


def wood(w, h, wall):
    fr = timber((0.075, 0.042, 0.023), "z")
    for s in (-1, 1):
        WALL.box(*sorted((s * w / 2, s * (w / 2 + .16))), -.12, .10, 0, h + .16, fr)
        WALL.box(*sorted((s * (w / 2 + .15), s * (w / 2 + 4))), -.12, 0, -.2, h + 4, wall)
    WALL.box(-w / 2 - .2, w / 2 + .2, -.12, .13, h, h + .2, timber((0.075, 0.042, 0.023), "x"))
    WALL.box(-w / 2 - .16, w / 2 + .16, -.12, 0, h + .19, h + 4, wall)
    WALL.box(-w / 2 - .16, w / 2 + .16, -.2, .3, -.12, 0, stone((0.24, 0.23, 0.21), .6, False))


def rails(w, h, wall):
    tr = planks((0.30, 0.26, 0.20), .3, "z")
    for s in (-1, 1):
        WALL.box(*sorted((s * w / 2, s * (w / 2 + .14))), -.12, .11, 0, h + .12, tr)
        WALL.box(*sorted((s * (w / 2 + .13), s * (w / 2 + 4))), -.12, 0, -.2, h + 4, wall)
    WALL.box(-w / 2 - .14, w / 2 + .14, -.12, .12, h, h + .15, planks((0.30, 0.26, 0.20), .3, "x"))
    WALL.box(-w / 2 - .14, w / 2 + .14, -.12, 0, h + .14, h + 4, wall)
    WALL.box(-w / 2 - .14, w / 2 + .14, -.3, .25, -.12, 0, planks((0.12, 0.085, 0.055), .2, "x"))


def portal(w, h, wall):
    """Ostrołukowy portal kościoła z trzech uskoków."""
    tr = stone((0.34, 0.32, 0.30), .8, False)
    for k in range(3):
        kit.arch(WALL, 0, w / 2 + .56 - k * .2, 2.4, .62 - k * .16, tr if k % 2 == 0 else wall)
        for s in (-1, 1):  # gzyms, na którym wspiera się łuk
            WALL.box(*sorted((s * (w / 2 + .34 - k * .2), s * (w / 2 + .72 - k * .2))), 0, .66 - k * .16, 2.22, 2.50, tr)
    for s in (-1, 1):
        WALL.box(*sorted((s * (w / 2 + .3), s * (w / 2 + 4))), -.12, 0, -.2, h + 4, wall)
    WALL.box(-w / 2 - .1, w / 2 + .1, -.5, .45, -.12, 0, tr)


# nazwa: szerokość, wysokość, skrzydło, kolor desek, ile skrzydeł, ościeże, ściana
KINDS = {
    "pokoj": (1.05, 2.15, inner, (0.17, 0.10, 0.052), 1, wood, lambda: planks((0.085, 0.052, 0.030), .2, "z")),
    "chata": (.95, 2.10, boards, world.BLUE, 1, stones, lambda: planks((0.20, 0.165, 0.12), .22, "z")),
    "dom": (.95, 2.10, boards, world.OXBLOOD, 1, stones, lambda: brick(*world.RED)),
    "sklep": (1.2, 2.20, boards, world.GREEN, 1, stones, lambda: planks((0.10, 0.060, 0.038), .24, "x")),
    "ratusz": (1.8, 2.80, boards, (0.08, 0.05, 0.03), 1, stones, lambda: stone((0.30, 0.285, 0.26), 1.2)),
    "burmistrz": (1.5, 2.60, boards, world.OXBLOOD, 1, stones, lambda: brick(*world.DARKRED)),
    "kosciol": (2.1, 3.80, gate, (0.09, 0.045, 0.025), 2, portal, lambda: stone((0.26, 0.245, 0.225), 1.4)),
    "stodola11": (2.6, 2.60, barn, (0.12, 0.085, 0.055), 2, rails, lambda: planks((0.17, 0.055, 0.04), .24, "z")),
    "stodola": (3.4, 3.20, barn, (0.12, 0.085, 0.055), 2, rails, lambda: planks((0.20, 0.135, 0.08), .24, "z")),
    "kopalnia14": (1.4, 2.40, boards, world.BROWN, 1, stones, lambda: stone((0.23, 0.22, 0.205), 1.1)),
    "schronienie": (1.0, 2.05, boards, world.BROWN, 1, stones, lambda: stone((0.23, 0.22, 0.205), 1.1)),
    "ksiadz": (1.2, 2.30, boards, (0.06, 0.045, 0.04), 1, stones, lambda: plaster((0.46, 0.44, 0.40), wear=.62)),
    "sztygar": (1.3, 2.40, boards, world.OXBLOOD, 1, stones, lambda: planks((0.17, 0.12, 0.075), .26, "x")),
    "gospodyni": (1.1, 2.20, boards, world.GREEN, 1, stones, lambda: plaster((0.36, 0.30, 0.20), wear=.5)),
    "doktor": (1.2, 2.35, boards, (0.05, 0.10, 0.075), 1, stones, lambda: plaster((0.40, 0.385, 0.34), wear=.5)),
    "szopa": (1.1, 2.05, barn, (0.12, 0.085, 0.055), 1, rails, lambda: planks((0.15, 0.105, 0.065), .22, "z")),
    "willa": (1.9, 3.00, boards, (0.07, 0.035, 0.025), 1, stones, lambda: stone((0.34, 0.32, 0.29), 1.1, False)),
}


def build(kind):
    w, h, leaf, c, n, around, wall = KINDS[kind]
    around(w, h, wall())
    hinges = []
    for s in ((-1,) if n == 1 else (-1, 1)):
        hinge = bpy.data.objects.new("zawias", None)
        hinge.location = (s * w / 2, 0, 0)
        bpy.context.scene.collection.objects.link(hinge)
        bpy.context.view_layer.update()
        before = set(bpy.data.objects)
        leaf(s * w / 2, -s * w / 2 if n == 1 else 0, h, c)
        kit.anchor(set(bpy.data.objects) - before)
        for o in set(bpy.data.objects) - before:
            m = o.matrix_world.copy()
            o.parent = hinge
            o.matrix_world = m
        hinges.append((hinge, -s))
    return hinges, max(2.75, (h + .28) / .93, (w + .55) / 1.24)


def shoot(kind, frames, out=None):
    """Kamera stoi tak daleko, żeby drzwi mieściły się w kadrze, a potem wchodzi w nie na wysokości oczu."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear()
    kit.R.seed(5)
    (hinges, far), s = build(kind), render.setup(40)
    k, h = far / 2.75, KINDS[kind][1]
    lamp((.75 * k, -1.5 * k, 2.5 * k), WARM, 95 * k * k, .12)
    lamp((-1.6 * k, -2.0 * k, 1.2 * k), (0.45, 0.6, 1.0), 26 * k * k, .4)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    s.render.resolution_x, s.render.resolution_y = 320, 240
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit, cam.data.angle_y = "VERTICAL", math.radians(50)
    sheet = Image.new("RGB", (320 * COLS, 240 * (FRAMES // COLS)))
    ease = lambda t: t * t * (3 - 2 * t)
    with tempfile.TemporaryDirectory() as tmp:
        for i in frames:
            t = i / (FRAMES - 1)
            for n, (hinge, turn) in enumerate(hinges):  # drugie skrzydło rusza chwilę później
                hinge.rotation_euler = (0, 0, turn * math.radians(100) * ease(min(1, max(0, (t - .16 - .05 * n) / .72))))
            go = ease(max(0, (t - .30) / .70))
            p = Vector((.10, -far * (1 - go), 1.32 + (max(1.32, h * .50) - 1.32) * (1 - go)))
            aim = Vector((.05, 3, max(1.22, h * .49) * (1 - go) + 1.22 * go))
            cam.matrix_world = Matrix.Translation(p) @ (aim - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            rgb, _, _ = render.shoot(s, os.path.join(tmp, "k.exr"))
            sheet.paste(Image.fromarray((render.tonemap(rgb) * 255 + .5).astype("uint8")), (i % COLS * 320, i // COLS * 240))
    if out:
        for i in frames:
            sheet.crop((i % COLS * 320, i // COLS * 240, i % COLS * 320 + 320, i // COLS * 240 + 240)).save(os.path.join(out, "%s_%02d.png" % (kind, i)))
    else:
        sheet.quantize(200).convert("RGB").save(os.path.join(render.ROOT, "assets", "ui", "drzwi_%s.png" % kind))


args = sys.argv[1:]
option = lambda name: args[args.index(name) + 1] if name in args else None
only = [a for a in args if a in KINDS] or list(KINDS)
for kind in only:
    shoot(kind, [int(i) for i in option("--klatki").split(",")] if option("--klatki") else range(FRAMES), option("--out"))
    print(kind)
