"""Przedmioty do ekwipunku: ikony 64x48 i arkusze obrotu do oglądania (24 klatki po 160x120, 6 w rzędzie).

    python items.py [revolver ammo book bandage]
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
from kit import bx, flat, lathe, metal, planks, rod, text

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "items"))


def revolver():
    m, d, w = metal((0.22, 0.23, 0.26), .9, .3), metal((0.05, 0.05, 0.06), .9, .4), planks((0.20, 0.09, 0.04), .3, "x")
    rod((-.1, 0, .32), (1.25, 0, .32), .085, m, 14); bx(-.1, -.05, .36, 1.2, .05, .45, m); bx(1.1, -.02, .44, 1.2, .02, .53, d)
    bx(-.62, -.09, .02, .0, .09, .45, m)
    lathe((-.45, 0, .22), [(.17, 0), (.2, .03), (.2, .38), (.17, .41)], m, 12, (1, 0, 0))
    for i in range(6):
        a = i * math.pi / 3
        rod((-.4, .19 * math.cos(a), .22 + .19 * math.sin(a)), (-.1, .19 * math.cos(a), .22 + .19 * math.sin(a)), .035, d)
    kit.beam((-.55, 0, .3), (-.95, 0, -.55), .22, w, .17); kit.beam((-.6, 0, .42), (-.78, 0, .56), .07, d)
    for i in range(7):
        a, b = math.pi * i / 7 + math.pi, math.pi * (i + 1) / 7 + math.pi
        rod((-.28 + .2 * math.cos(a), 0, .0 + .2 * math.sin(a)), (-.28 + .2 * math.cos(b), 0, .2 * math.sin(b)), .025, m)


def ammo():
    c = flat((0.26, 0.05, 0.035), .7, .1, .3)
    bx(-.7, -.4, -.4, .55, .4, .35, c); bx(-.7, -.41, -.1, .55, -.4, .12, flat((0.6, 0.55, 0.42), .7, .1, .2))
    text(".38", (-.07, -.42, .01), .24, flat((0.03, 0.02, 0.02)), "S")
    for x, y, a in ((.85, -.5, 0), (1.05, -.2, 0), (.72, -.75, 1)):
        o = (0, 0, 1) if not a else (1, .3, 0)
        lathe((x, y, -.4 if not a else -.32), [(.09, 0), (.08, .03), (.08, .3), (.075, .31), (.06, .42), (.01, .48)], metal((0.6, 0.38, 0.12), .9, .25), 12, o)


def book():
    c = flat((0.06, 0.035, 0.03), .6, .4, .4)
    bx(-.55, -.12, -.72, .55, .12, .72, c); bx(-.5, -.09, -.76, .58, .09, .69, flat((0.5, 0.45, 0.33), .9, .1, .2)); bx(-.55, -.13, -.72, -.42, .13, .72, flat((0.12, 0.03, 0.02)))
    text("DZIENNIK", (.06, -.13, .28), .17, metal((0.5, 0.36, 0.12), .9, .3), "S"); bx(-.25, -.13, .1, .38, -.12, .12, metal((0.5, 0.36, 0.12), .9, .3))


def bandage():
    w, r = flat((0.62, 0.58, 0.50), .95, .5, .3), flat((0.35, 0.02, 0.02), .9, .3, .2)
    lathe((-.15, .28, 0), [(.1, -.34), (.46, -.34), (.46, .34), (.1, .34)], w, 24, (0, 0, 1))
    bx(-.15, -.2, -.34, .95, -.16, .34, w)
    bx(.35, -.22, -.17, .5, -.2, .17, r); bx(.255, -.22, -.075, .595, -.2, .075, r)


ITEMS = {"revolver": (revolver, 14, 2.75), "ammo": (ammo, 28, 2.5), "book": (book, 22, 2.35), "bandage": (bandage, 24, 2.2)}
TURNS, COLS = 24, 6


def main(only):
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, yaw, size) in ITEMS.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        kit._mats.clear(); kit.FONT.clear()
        s = bpy.context.scene
        fn()
        pivot = bpy.data.objects.new("pivot", None)
        s.collection.objects.link(pivot)
        for o in list(s.collection.all_objects):
            if o != pivot and o.parent is None:
                o.parent = pivot
        c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
        s.collection.objects.link(c)
        s.camera = c
        c.data.type, c.data.ortho_scale = "ORTHO", size
        a = math.radians(yaw)
        p = Vector((math.sin(a) * 5, -math.cos(a) * 5, 2.0)) + Vector((.1, 0, 0))
        c.matrix_world = Matrix.Translation(p) @ (Vector((.1, 0, 0)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        kit.lamp((-2.5, -3.5, 4), (1, .9, .75), 560, .5); kit.lamp((3, -1, 1.5), (.45, .6, 1), 220, .5); kit.lamp((0, 3, 3), (.6, .7, 1), 260, .5)
        w = bpy.data.worlds.new("w"); s.world = w
        s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 64, True
        s.render.film_transparent = True
        s.render.use_persistent_data = True
        s.view_settings.view_transform = "AgX"
        s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 64, 48, 100
        s.render.image_settings.file_format, s.render.image_settings.color_mode = "PNG", "RGBA"
        s.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        # arkusz obrotu
        s.cycles.samples = 24
        s.render.resolution_x, s.render.resolution_y = 160, 120
        c.data.ortho_scale = 3.1
        sheet = Image.new("RGBA", (160 * COLS, 120 * (TURNS // COLS)))
        with tempfile.TemporaryDirectory() as tmp:
            for i in range(TURNS):
                pivot.rotation_euler = (0, 0, 2 * math.pi * i / TURNS)
                s.render.filepath = os.path.join(tmp, "%02d.png" % i)
                bpy.ops.render.render(write_still=True)
                sheet.paste(Image.open(s.render.filepath), (i % COLS * 160, i // COLS * 120))
        alpha = sheet.getchannel("A").point(lambda v: 255 if v > 110 else 0)
        sheet = sheet.convert("RGB").quantize(160, dither=Image.Dither.NONE).convert("RGB")
        sheet.putalpha(alpha)
        sheet.save(os.path.join(OUT, name + "_obrot.png"))


main(sys.argv[1:])
