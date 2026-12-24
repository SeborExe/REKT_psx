"""Animacja przejścia przez bramę, w stylu drzwi z Resident Evil: 40 klatek na czarnym tle."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
from mathutils import Matrix, Vector

import kit
import world

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "door"))
N = 40


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    world.gate_leaves(0.0)
    left, right = [], []
    for o in list(bpy.data.objects):
        xs = [(o.matrix_world @ Vector(v)).x for v in o.bound_box]
        (left if sum(xs) / 8 <= 0.001 else right).append(o)
    hinges = []
    for objs, x in ((left, -1.36), (right, 1.36)):
        h = bpy.data.objects.new("hinge", None)
        h.location = (x, 0, 0)
        s.collection.objects.link(h)
        bpy.context.view_layer.update()
        for o in objs:
            m = o.matrix_world.copy()
            o.parent = h
            o.matrix_parent_inverse = h.matrix_world.inverted()
            o.matrix_world = m
        hinges.append(h)
    st = kit.stone((0.27, 0.25, 0.22), 1.1)
    for k in (-1, 1):
        kit.bx(k * 1.38, -.3, 0, k * 2.4, .5, 3.6, st)
    kit.bx(-3, -6, -.2, 3, .2, 0, kit.cobble())
    kit.lamp((-1.5, -2.6, 3.4), kit.WARM, 190, .15)
    kit.lamp((2.4, -3.6, 2.2), kit.COLD, 50, .4)
    kit.lamp((.6, 2.4, 2.4), kit.COLD, 60, .4)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.data.sensor_fit, cam.data.angle_y = "VERTICAL", math.radians(50)
    s.render.engine, s.cycles.samples, s.cycles.use_denoising = "CYCLES", 32, True
    s.cycles.max_bounces = 2
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 320, 240, 100
    s.world = bpy.data.worlds.new("black")
    s.world.color = (0, 0, 0)
    if s.world.node_tree is None:
        s.world.use_nodes = True
    for n in s.world.node_tree.nodes:
        if n.type == "BACKGROUND":
            n.inputs[0].default_value = (0, 0, 0, 1)
    s.view_settings.view_transform, s.view_settings.look = "AgX", "None"
    s.view_settings.exposure = 1.6
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    os.makedirs(OUT, exist_ok=True)
    ease = lambda t: t * t * (3 - 2 * t)
    for i in range(N):
        t = i / (N - 1)
        a = ease(min(1, max(0, (t - .22) / .6))) * 82
        hinges[0].rotation_euler.z = math.radians(a)
        hinges[1].rotation_euler.z = math.radians(-a * .93)
        y = -4.1 + 3.9 * ease(max(0, (t - .45) / .55))
        p = Vector((0, y, 1.55))
        cam.matrix_world = Matrix.Translation(p) @ Vector((0, 1, -.02 + .0)).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        s.render.filepath = os.path.join(OUT, "gate_%02d.png" % i)
        if len(sys.argv) < 2 or i in map(int, sys.argv[1].split(",")):
            bpy.ops.render.render(write_still=True)


main()
