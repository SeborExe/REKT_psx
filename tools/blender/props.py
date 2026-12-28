"""Rzeczy, które leżą w pokojach, dopóki bohater ich nie weźmie, a których nie nosi potem na sobie: łom, bandaż i nóż rybacki.

    python props.py

Każda ma środek w (0, 0, 0). Łom i nóż leżą wzdłuż osi X, bandaż na podłodze. Łom i bandaż mają własne tekstury (assets/models/NAZWA.png), nóż bierze teksturę bohatera.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "models"))


def save(name, v, f, uv):
    """uv: po jednej parze na każdy róg ściany."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in v], [], f)
    layer = me.uv_layers.new()
    for i, q in enumerate(c for face in uv for c in face):
        layer.data[i].uv = q
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    export(name, ob)


def export(name, ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_image_format="NONE", export_yup=True, export_animations=False)
    print(name, len(ob.data.polygons), flush=True)


def tube(path, seg=6):
    """Rura po punktach (x, y, z, szerokość, grubość). u biegnie wzdłuż, v dookoła."""
    v, f, uv, n = [], [], [], len(path)
    for i, (x, y, z, w, t) in enumerate(path):
        a, b = Vector(path[max(0, i - 1)][:3]), Vector(path[min(n - 1, i + 1)][:3])
        d = (b - a).normalized()
        side = Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))
        up = d.cross(side).normalized()
        for k in range(seg):
            q = 2 * math.pi * k / seg
            v.append(Vector((x, y, z)) + up * w * math.cos(q) + side * t * math.sin(q))
    for i in range(n - 1):
        for k in range(seg):
            j = (k + 1) % seg
            f.append((i * seg + k, i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k))
            uv.append(((i / (n - 1), k / seg), (i / (n - 1), (k + 1) / seg), ((i + 1) / (n - 1), (k + 1) / seg), ((i + 1) / (n - 1), k / seg)))
    for i in (0, n - 1):
        f.append(tuple(i * seg + k for k in (range(seg) if i else reversed(range(seg)))))
        uv.append(tuple((i / (n - 1), k / seg) for k in range(seg)))
    return v, f, uv


def texture(name, a):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"))


def crowbar():
    rng = np.random.default_rng(4)
    y, x = np.mgrid[0:32, 0:64]
    paint = np.array([116, 26, 20]) * (.75 + .4 * rng.random((32, 64)) ** 2)[..., None]
    steel = np.array([92, 90, 88]) * (.7 + .5 * rng.random((32, 64)))[..., None]
    worn = (x < 5) | (x > 55) | (rng.random((32, 64)) > .93) | (np.sin(x * .9) + np.sin(y * 1.3 + x * .3) > 1.72)
    texture("crowbar", np.where(worn[..., None], steel, paint))
    path = [(-.31, 0, 0, .017, .004), (-.27, 0, 0, .014, .009), (-.22, 0, 0, .011, .011), (.22, 0, 0, .011, .011), (.265, .006, 0, .011, .011), (.295, .026, 0, .011, .011), (.305, .055, 0, .012, .010), (.292, .082, 0, .014, .007), (.270, .098, 0, .017, .003)]
    save("crowbar", *tube(path))


def bandage():
    rng = np.random.default_rng(9)
    y, x = np.mgrid[0:32, 0:64]
    weave = 196 + 20 * np.sin(x * 2.1) * np.sin(y * 2.3) + rng.normal(0, 7, (32, 64))
    dirt = np.clip(np.sin(x * .13 + 1) * np.sin(y * .21) * 1.3 - .35, 0, 1)[..., None]
    texture("bandage", weave[..., None] * np.array([1, .965, .87]) * (1 - .35 * dirt * np.array([.6, .9, 1])))
    v, f, uv, seg, r, w = [], [], [], 12, .046, .042
    for s in (-1, 1):  # rolka leży na boku
        v += [(r * math.cos(2 * math.pi * k / seg), s * w, r + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)] + [(0, s * w, r)]
    for k in range(seg):
        j = (k + 1) % seg
        f.append((k, j, seg + 1 + j, seg + 1 + k)); uv.append(((k / seg, 0), ((k + 1) / seg, 0), ((k + 1) / seg, .6), (k / seg, .6)))
        for o, flip in ((0, True), (seg + 1, False)):
            tri = (o + seg, o + k, o + j)
            f.append(tri if not flip else tri[::-1]); uv.append(((.5, .8), (.5 + .4 * math.cos(k), .8 + .15 * math.sin(k)), (.5, .95)))
    n = 9
    for under in (0, 1):  # rozwinięty koniec; spód ma własne wierzchołki, bo na wspólnych normalne znoszą się i taśma robi się czarna
        b = len(v)
        for i in range(n + 1):
            t = i / n
            x, z, turn = r * .3 + .34 * t, .006 + .026 * abs(math.sin(t * 6.5)) * (1 - t * .5) - .002 * under, .10 * t * t
            v += [(x + s * w * turn * 2, s * w + turn, z) for s in (-1, 1)]
        for i in range(n):
            a = b + 2 * i
            face, q = (a, a + 2, a + 3, a + 1), ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, .6), (i / n, .6))
            f.append(face[::-1] if under else face); uv.append(q[::-1] if under else q)
    save("bandage", v, f, uv)


def knife():
    """Ten sam nóż, który bohater trzyma w dłoni, wyjęty z jego modelu i położony na płask."""
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, "hero.glb"))
    ob = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == "knife")
    ob.modifiers.clear(); ob.vertex_groups.clear()
    ob.parent = None
    p = np.array([v.co for v in ob.data.vertices])
    p -= (p.max(0) + p.min(0)) / 2
    axes = np.linalg.svd(p - p.mean(0), full_matrices=False)[2]
    if np.linalg.det(axes) < 0:
        axes[2] *= -1
    for v, q in zip(ob.data.vertices, p @ axes.T):
        v.co = q
    ob.matrix_world = Matrix.Identity(4)
    ob.data.materials.clear()
    ob.name = "noz"
    export("knife", ob)


for make in (crowbar, bandage, knife):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make()
