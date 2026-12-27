"""Zbliżenie zegara z salonu burmistrza do zagadki: assets/ui/zegar.png i zegar_otwarty.png (320x240, bez wskazówek).

    python clock.py [próbki]
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector

import houses
import kit
import render
import rooms
from kit import Face, beam, bx, flat, lamp, lathe, rod, sweep

VIEW, MIDDLE = .84, 1.70  # ile metrów w pionie mieści kadr i gdzie jest jego środek; te same liczby ma ui.gd


def build(opened):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear(); kit.FONT.clear(); kit.LIGHTS.clear()
    Face("S", 0).box(-2, 2, -.1, 0, 0, 3, rooms.wallpaper((0.130, 0.036, 0.031), (0.160, 0.052, 0.041)))
    houses.tall_clock(False)
    if opened:
        for o in list(bpy.data.objects):  # szybka i wahadło zostają na otwartych drzwiczkach
            c = o.matrix_world @ (sum((Vector(v) for v in o.bound_box), Vector()) / 8)
            if c.y < -.245 and c.z < 1.5 and abs(c.x) < .02 and max(o.dimensions) < .8 and c.z > .7:
                bpy.data.objects.remove(o)
        bx(-.15, -.262, .74, .15, -.20, 1.46, flat((0.006, 0.005, 0.005), .95))
        wd = kit.timber((0.13, 0.058, 0.028), "z")
        for a, b, c, d in ((-.15, -.12, .74, 1.46), (.12, .15, .74, 1.46), (-.12, .12, 1.43, 1.46)):
            bx(a, -.50, c, b, -.262, d, wd) if a in (.12,) else bx(a, -.27, c, b, -.262, d, wd)
        br = rooms.BRASS()
        rod((0, -.262, 1.415), (0, -.292, 1.42), .004, br, 8)
        ring = [(.024 * math.sin(2 * math.pi * i / 18), -.285, 1.392 + .024 * math.cos(2 * math.pi * i / 18)) for i in range(18)]
        sweep(ring, .007, .007, br, (0, 1, 0), True)
        rod((0, -.285, 1.368), (0, -.285, 1.295), .0045, br, 8)
        bx(0, -.288, 1.300, .022, -.282, 1.312, br); bx(0, -.288, 1.318, .016, -.282, 1.328, br)
    s = render.setup(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
    s.world.node_tree.nodes["Background"].inputs[1].default_value = .15
    lamp((-.9, -1.5, 2.3), rooms.LAMP, 27, .15); lamp((1.1, -1.2, 1.2), rooms.FIRE, 10, .2)
    if opened:
        lamp((-.12, -.62, 1.36), rooms.LAMP, .35, .03)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.type, cam.data.ortho_scale, cam.data.sensor_fit = "ORTHO", VIEW, "VERTICAL"
    p = Vector((0, -3, MIDDLE))
    cam.matrix_world = Matrix.Translation(p) @ Vector((0, 1, 0)).to_track_quat("-Z", "Z").to_matrix().to_4x4()
    rgb, _, _ = render.shoot(s, "/tmp/zegar.exr")
    x = render.tonemap(rgb.reshape(render.H, 2, render.W, 2, 3).mean((1, 3)))
    render.Image.fromarray((x * 255 + .5).astype("uint8")).save(os.path.join(render.ROOT, "assets", "ui", "zegar_otwarty.png" if opened else "zegar.png"))


for o in (False, True):
    build(o)
