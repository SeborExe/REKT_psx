"""Rzeczy, które leżą w pokojach, dopóki bohater ich nie weźmie, a których nie nosi potem na sobie: łom, bandaż, nóż rybacki, medalion, klucz sztygara, klucz do stodoły i pudełko naboi.

    python props.py [crowbar bandage knife medal foreman_key barn_key ammo]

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


def merged(*parts):
    """Skleja kilka siatek (wierzchołki, ściany, uv) w jedną."""
    v, f, uv = [], [], []
    for pv, pf, puv in parts:
        f += [tuple(i + len(v) for i in q) for q in pf]
        v += [tuple(p) for p in pv]
        uv += puv
    return v, f, uv


def disc(r, h, seg, face, rim):
    """Krążek leżący na ziemi. face: środek i promień jego lica na teksturze, rim: prostokąt na brzeg."""
    v = [(r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z) for z in (0, h) for k in range(seg)]
    around = [(face[0] + face[2] * math.cos(2 * math.pi * k / seg), face[1] + face[3] * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
    f, uv = [tuple(range(seg, 2 * seg)), tuple(reversed(range(seg)))], [tuple(around), tuple(reversed(around))]
    for k in range(seg):
        j = (k + 1) % seg
        f.append((k, j, seg + j, seg + k)); uv.append(((rim[0], rim[1]), (rim[2], rim[1]), (rim[2], rim[3]), (rim[0], rim[3])))
    return v, f, uv


def cuboid(x0, y0, z0, x1, y1, z1, uvs):
    """uvs: prostokąt tekstury na wierzch, dłuższy bok i krótszy bok."""
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    f = [(4, 5, 6, 7), (3, 2, 1, 0), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (3, 0, 4, 7)]
    q = lambda r: ((r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3]))
    return v, f, [q(uvs[k]) for k in (0, 0, 1, 1, 2, 2)]


def medal():
    """Ten sam medalion, który widać w ekwipunku: krzyż głową w dół w kręgu z kropek."""
    rng, n = np.random.default_rng(3), 64
    y, x = np.mgrid[0:n, 0:n]
    u, w = (x - 31.5) / 31.5, -(y - 31.5) / 31.5
    d, a = np.hypot(u, w), np.arctan2(w, u)
    tone = .62 + .20 * rng.random((n, n)) + .10 * (u * -.5 + w * .6)
    tone = np.where(d > .88, tone * 1.35, np.where(d > .80, tone * .55, tone))
    dots = (np.abs(d - .70) < .055) & (np.cos(a * 20) > .2)
    tone = np.where(dots, tone * .45, tone)
    cross = (np.abs(u) < .085) & (np.abs(w) < .56) | (np.abs(w + .25) < .085) & (np.abs(u) < .34)
    edge = (np.abs(u) < .13) & (np.abs(w) < .61) | (np.abs(w + .25) < .13) & (np.abs(u) < .39)
    tone = np.where(cross, 1.18, np.where(edge, tone * .42, tone))
    texture("medal", np.clip(tone, 0, 1.4)[..., None] * np.array([186, 128, 52]))
    save("medal", *disc(.104, .020, 20, (.5, .5, .49, .49), (.48, .93, .52, .97)))


def foreman_key():
    """Klucz z papierową zawieszką z numerem 16."""
    rng = np.random.default_rng(6)
    px = (70 + 34 * rng.random((32, 64)))[..., None] * np.array([1.0, .88, .70])
    px[:, 40:] = (196 + 14 * rng.random((32, 24)))[..., None] * np.array([1, .93, .76])
    for r0, r1, c0, c1 in ((9, 23, 47, 49), (9, 11, 54, 60), (9, 23, 54, 56), (15, 17, 54, 60), (21, 23, 54, 60), (15, 23, 58, 60)):  # 1 i 6
        px[r0:r1, c0:c1] = (38, 24, 18)
    texture("foreman_key", px)
    iron = lambda q: (q[0], q[1], [tuple((a * .55, b) for a, b in face) for face in q[2]])
    ring = [(-.052 + .026 * math.cos(k * math.pi / 5), .026 * math.sin(k * math.pi / 5), .006, .006, .005) for k in range(11)]
    dark = (.05, .1, .5, .9)
    parts = [iron(tube(ring, 5)), iron(tube([(-.026, 0, .006, .006, .006), (.075, 0, .006, .006, .006)])), cuboid(.048, 0, .002, .058, .030, .010, (dark,) * 3), cuboid(.064, 0, .002, .073, .036, .010, (dark,) * 3)]
    tag = cuboid(-.165, -.040, .002, -.095, .004, .005, ((.64, .02, .98, .98), (.63, .0, .66, .1), (.63, .0, .66, .1)))
    save("foreman_key", *merged(*parts, iron(tube([(-.076, 0, .004, .0025, .002), (-.100, -.014, .004, .0025, .002)], 4)), tag))


def barn_key():
    """Klucz do stodoły na haku z drutu, ze słomą w kółku. Hak idzie w stronę -X, więc po obrocie klucz wisi."""
    rng = np.random.default_rng(7)
    px = (84 + 46 * rng.random((32, 64)))[..., None] * np.array([1.0, .90, .76])
    px[:, 40:52] = (46 + 16 * rng.random((32, 12)))[..., None] * np.array([1, .95, .9])
    px[:, 52:] = (176 + 40 * rng.random((32, 12)))[..., None] * np.array([1, .78, .36])
    texture("barn_key", px)
    def part(q, u0, u1):
        return q[0], [face[::-1] for face in q[1]], [tuple((u0 + (u1 - u0) * a, b) for a, b in face)[::-1] for face in q[2]]  # ściany przodem na zewnątrz
    iron, wire, straw = (.02, .60), (.65, .79), (.84, .98)
    ring = [(-.070 + .036 * math.cos(k * math.pi / 5), .036 * math.sin(k * math.pi / 5), 0, .0085, .007) for k in range(11)]
    dark = (.05, .1, .5, .9)
    hook = [(-.092, .012, 0), (-.112, .010, 0), (-.118, 0, 0), (-.150, 0, 0), (-.240, 0, 0), (-.262, .012, 0), (-.274, .030, 0), (-.262, .048, 0), (-.240, .050, 0)]
    stalks = [((-.100, .01, .008), (-.052, -.056, .012)), ((-.104, -.01, -.008), (-.040, .050, -.012)), ((-.098, 0, .010), (-.030, -.034, .014))]
    v, f, uv = merged(
        part(tube(ring, 5), *iron), part(tube([(-.034, 0, 0, .0085, .0085), (.110, 0, 0, .0085, .0085)]), *iron),
        cuboid(.066, 0, -.006, .082, .044, .006, (dark,) * 3), cuboid(.090, 0, -.006, .106, .054, .006, (dark,) * 3),
        part(tube([(*q, .0045, .0045) for q in hook], 4), *wire),
        *(part(tube([(*a, .0025, .0025), (*b, .0015, .0015)], 3), *straw) for a, b in stalks))
    save("barn_key", [tuple(c * 1.4 for c in p) for p in v], f, uv)  # trochę większy, żeby było go widać z drugiego końca sklepu


def ammo():
    """Kartonowe pudełko naboi do rewolweru, a obok trzy luzem."""
    rng = np.random.default_rng(8)
    px = (.80 + .28 * rng.random((32, 64)))[..., None] * np.array([92, 22, 17])
    px[20:28, 0:40] = np.array([188, 172, 134]) * (.9 + .15 * rng.random((8, 40)))[..., None]
    for c0, c1, r0, r1 in ((14, 15, 25, 27), (17, 21, 21, 22), (20, 21, 21, 27), (18, 21, 24, 25), (17, 21, 26, 27), (23, 27, 21, 22), (23, 24, 21, 27), (26, 27, 21, 27), (23, 27, 24, 25), (23, 27, 26, 27)):  # .38
        px[r0:r1, c0:c1] = (30, 18, 14)
    px[:, 44:] = (.75 + .4 * rng.random((32, 20)))[..., None] * np.array([190, 132, 52])
    px[:, 58:] = (.7 + .3 * rng.random((32, 6)))[..., None] * np.array([120, 104, 92])
    texture("ammo", px)
    red = (.02, .55, .60, .98)
    parts = [cuboid(-.062, -.038, 0, .062, .038, .046, (red, (.0, .10, .62, .52), (.02, .55, .4, .9)))]
    def round_(x, y, turn):  # nabój na leżąco
        c, s_ = math.cos(turn), math.sin(turn)
        path = [(x + c * d, y + s_ * d, .0065, r, r) for d, r in ((0, .0065), (.004, .0065), (.005, .0055), (.028, .0055), (.036, .0045), (.041, .001))]
        v, f, uv = tube(path, 6)
        return v, f, [tuple((.70 + a * .29, b) for a, b in face) for face in uv]
    save("ammo", *merged(*parts, round_(.085, -.02, 1.9), round_(.095, .02, .4), round_(-.02, -.075, -.3)))


for make in (crowbar, bandage, knife, medal, foreman_key, barn_key, ammo):
    if len(sys.argv) > 1 and make.__name__ not in sys.argv[1:]:
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    make()
