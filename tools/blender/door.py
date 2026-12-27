"""Przejście przez drzwi jak w Resident Evil: 24 klatki po 320x240 (6 w rzędzie) w assets/ui/drzwi.png.

  python door.py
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
from kit import IRON, WARM, bx, lamp, lathe, metal, planks, timber

FRAMES, COLS = 24, 6
W, H = 1.05, 2.15


def build():
    fr, wd = timber((0.075, 0.042, 0.023), "z"), planks((0.17, 0.10, 0.052), .17, "z", .55)
    for s in (-1, 1):
        bx(s * W / 2, -.10, 0, s * (W / 2 + .16), .12, H + .16, fr)
    bx(-W / 2 - .2, -.13, H, W / 2 + .2, .12, H + .2, timber((0.075, 0.042, 0.023), "x"))
    bx(-W / 2 - .16, -.3, -.12, W / 2 + .16, .2, 0, kit.stone((0.24, 0.23, 0.21), .6, False))
    hinge = bpy.data.objects.new("zawias", None)
    hinge.location = (-W / 2, 0, 0)
    bpy.context.scene.collection.objects.link(hinge)
    bpy.context.view_layer.update()
    before = set(bpy.data.objects)
    bx(-W / 2, -.03, .01, W / 2, .03, H, wd)
    for z in (.30, 1.05, 1.80):
        bx(-W / 2 + .03, -.055, z, W / 2 - .03, -.03, z + .14, timber((0.12, 0.07, 0.036), "x"))
    for z in (.345, 1.845):
        bx(-W / 2, -.066, z, -W / 2 + .62, -.055, z + .05, IRON())
        lathe((-W / 2 + .62, -.060, z + .025), [(.045, -.006), (.045, .006)], IRON(), 12, (0, -1, 0))
        for i in range(4):
            lathe((-W / 2 + .08 + i * .15, -.066, z + .025), [(.013, 0), (.008, .008)], metal((0.3, 0.3, 0.32), .8, .35), 8, (0, -1, 0))
    brass = metal((0.42, 0.29, 0.09), .72, .3)
    bx(W * .32, -.066, .90, W * .43, -.055, 1.16, IRON())
    lathe((W * .375, -.066, 1.08), [(.014, 0), (.014, .04), (.034, .052), (.040, .075), (.022, .095)], brass, 16, (0, -1, 0))
    bx(W * .375 - .006, -.069, .945, W * .375 + .006, -.066, .985, kit.flat((0.005, 0.005, 0.005)))
    kit.anchor(set(bpy.data.objects) - before)
    for o in set(bpy.data.objects) - before:
        m = o.matrix_world.copy()
        o.parent = hinge
        o.matrix_world = m
    lamp((.75, -1.5, 2.5), WARM, 95, .12)
    lamp((-1.6, -2.0, 1.2), (0.45, 0.6, 1.0), 26, .4)
    return hinge


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    hinge, s = build(), render.setup(40)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    s.render.resolution_x, s.render.resolution_y = 320, 240
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit, cam.data.angle_y = "VERTICAL", math.radians(50)
    out = Image.new("RGB", (320 * COLS, 240 * (FRAMES // COLS)))
    ease = lambda t: t * t * (3 - 2 * t)
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(FRAMES):
            t = i / (FRAMES - 1)
            hinge.rotation_euler = (0, 0, math.radians(100) * ease(min(1, max(0, (t - .16) / .72))))
            p = Vector((.10, -2.75 + 2.75 * ease(max(0, (t - .30) / .70)), 1.32))
            cam.matrix_world = Matrix.Translation(p) @ (Vector((.05, 3, 1.22)) - p).to_track_quat("-Z", "Y").to_matrix().to_4x4()
            rgb, _, _ = render.shoot(s, os.path.join(tmp, "k.exr"))
            im = Image.fromarray((render.tonemap(rgb) * 255 + .5).astype("uint8"))
            out.paste(im, (i % COLS * 320, i // COLS * 240))
    out.quantize(200).convert("RGB").save(os.path.join(render.ROOT, "assets", "ui", "drzwi.png"))


main()
