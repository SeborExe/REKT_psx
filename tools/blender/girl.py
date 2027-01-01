"""Dziewczynka z anomalii w willi (17) oraz rzeczy, które się tam ruszają: wózek i siedzisko huśtawki.

    python girl.py [girl pram swing ball teddy arm hatch_pole]

Widać ją tylko z daleka, przez chwilę i nigdy od przodu, więc wystarcza prosta bryła: koszula nocna, bose nogi i długie ciemne włosy.
Szkielet ma te same nazwy kości co reszta postaci (characters.py), więc chód i bieg bierze z tych samych nagrań.
"""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

import characters as ch
import props

OUT = ch.OUT
# kość: (rodzic, początek, koniec). 1,24 m wzrostu, przodem do -Y
BONES = {"hips": (None, (0, .01, .62), (0, .01, .74)), "spine": ("hips", (0, .01, .74), (0, .015, .84)), "chest": ("spine", (0, .015, .84), (0, .02, 1.00)), "neck": ("chest", (0, .02, 1.00), (0, .01, 1.05)), "head": ("neck", (0, .01, 1.05), (0, -.005, 1.24))}
for s, k in ((".L", 1), (".R", -1)):
    BONES.update({"arm" + s: ("chest", (k * .105, .02, .965), (k * .135, .02, .77)), "fore" + s: ("arm" + s, (k * .135, .02, .77), (k * .145, .0, .58)), "hand" + s: ("fore" + s, (k * .145, .0, .58), (k * .147, -.01, .50)),
                  "thigh" + s: ("hips", (k * .055, .01, .60), (k * .058, .005, .335)), "shin" + s: ("thigh" + s, (k * .058, .005, .335), (k * .060, .02, .055)), "foot" + s: ("shin" + s, (k * .060, .02, .055), (k * .062, -.09, .02))})
# pola tekstury: lewy dolny i prawy górny róg
SKIN, GOWN, HAIR, DIRTY = (.02, .52, .48, .98), (.52, .02, .98, .98), (.02, .02, .48, .30), (.02, .32, .48, .50)


class Build:
    def __init__(self):
        self.v, self.f, self.uv, self.w = [], [], [], []

    def rings(self, rings, patch, closed=(True, True)):
        """rings: [(środek, pół szerokości, pół głębokości, {kość: waga})], od góry albo od dołu."""
        n, base = 12, len(self.v)
        for (x, y, z), a, b, w in rings:
            for i in range(n):
                t = 2 * math.pi * i / n
                self.v.append((x + a * math.cos(t), y + b * math.sin(t), z)); self.w.append(w)
        u0, v0, u1, v1 = patch
        at = lambda i, j: (u0 + (u1 - u0) * i / n, v1 - (v1 - v0) * j / max(1, len(rings) - 1))
        up = rings[0][0][2] > rings[-1][0][2]
        for j in range(len(rings) - 1):
            for i in range(n):
                k = (i + 1) % n
                q = [(base + j * n + i, at(i, j)), (base + (j + 1) * n + i, at(i, j + 1)), (base + (j + 1) * n + k, at(i + 1, j + 1)), (base + j * n + k, at(i + 1, j))]
                q = q if up else q[::-1]
                self.f.append([e[0] for e in q]); self.uv.append([e[1] for e in q])
        for end, j in zip(closed, (0, len(rings) - 1)):
            if end:
                q = [base + j * n + i for i in range(n)]
                top = (j == 0) == up
                self.f.append(q if top else q[::-1]); self.uv.append([at(i, j) for i in (range(n) if top else reversed(range(n)))])


def girl():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = ch.FPS
    ch.SKELETON.clear()
    ch.SKELETON.update({n: (p, Vector(a), Vector(b)) for n, (p, a, b) in BONES.items()})
    b = Build()
    both = lambda k, n="thigh": {n + ".L": k / 2, n + ".R": k / 2}
    # koszula nocna: od szyi za kolana, dołem idzie trochę za nogami
    b.rings([((0, .02, 1.015), .045, .04, {"chest": 1}), ((0, .02, .985), .105, .060, {"chest": 1}), ((0, .02, .90), .112, .076, {"chest": 1}), ((0, .015, .78), .105, .074, {"spine": 1}), ((0, .01, .66), .118, .086, {"hips": 1}),
             ((0, .01, .52), .134, .105, {"hips": .55, **both(.45)}), ((0, .01, .38), .150, .125, {"hips": .35, **both(.65)}), ((0, .01, .25), .166, .145, {"hips": .25, **both(.55), **both(.20, "shin")})], GOWN, (True, True))
    for s, k in ((".L", 1), (".R", -1)):
        q = lambda n, t: tuple(Vector(BONES[n + s][1]).lerp(Vector(BONES[n + s][2]), t))
        b.rings([(q("arm", -.05), .040, .044, {"arm" + s: 1}), (q("arm", .5), .038, .040, {"arm" + s: 1}), (q("fore", .0), .036, .038, {"arm" + s: .5, "fore" + s: .5}), (q("fore", .75), .044, .046, {"fore" + s: 1})], GOWN)
        b.rings([(q("fore", .7), .019, .019, {"fore" + s: 1}), (q("fore", 1), .016, .018, {"fore" + s: .5, "hand" + s: .5}), (q("hand", .5), .013, .026, {"hand" + s: 1}), (q("hand", 1), .008, .018, {"hand" + s: 1})], SKIN)
        b.rings([(q("thigh", .1), .050, .052, {"thigh" + s: 1}), (q("thigh", 1), .035, .037, {"thigh" + s: .5, "shin" + s: .5}), (q("shin", .3), .035, .040, {"shin" + s: 1}), (q("shin", 1), .021, .024, {"shin" + s: 1})], SKIN)
        x = k * .061
        b.rings([((x, .0, .062), .022, .028, {"foot" + s: 1}), ((x, -.025, .035), .026, .058, {"foot" + s: 1}), ((x, -.03, .004), .028, .068, {"foot" + s: 1})], DIRTY)
    b.rings([((0, .01, 1.06), .028, .030, {"neck": 1}), ((0, .015, .99), .032, .034, {"chest": 1})], SKIN)
    H = {"head": 1}
    b.rings([((0, .0, 1.045), .030, .040, H), ((0, -.012, 1.075), .052, .066, H), ((0, -.012, 1.13), .064, .078, H), ((0, -.005, 1.18), .066, .080, H), ((0, .0, 1.215), .050, .060, H)], SKIN)
    # włosy: czapka i długa zasłona z tyłu i po bokach, aż za łopatki
    b.rings([((0, .012, 1.252), .020, .022, H), ((0, .010, 1.238), .056, .064, H), ((0, .016, 1.19), .078, .086, H), ((0, .026, 1.13), .080, .076, H), ((0, .040, 1.06), .082, .060, H), ((0, .060, .98), .088, .048, {"head": .5, "chest": .5}), ((0, .072, .88), .084, .040, {"head": .2, "chest": .8}), ((0, .075, .76), .056, .026, {"chest": .8, "spine": .2})], HAIR)
    me = bpy.data.meshes.new("girl")
    me.from_pydata(b.v, [], b.f)
    layer = me.uv_layers.new()
    for i, c in enumerate(c for face in b.uv for c in face):
        layer.data[i].uv = c
    me.shade_smooth()
    ob = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(ob)
    groups = {n: ob.vertex_groups.new(name=n) for n in BONES}
    for i, w in enumerate(b.w):
        for n, k in w.items():
            groups[n].add([i], k, "REPLACE")
    ad = bpy.data.armatures.new("rig")
    arm = bpy.data.objects.new("rig", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, (p, a, e) in BONES.items():
        q = ad.edit_bones.new(n)
        q.head, q.tail = a, e
        if p:
            q.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT")
    ob.parent = arm
    ob.modifiers.new("arm", "ARMATURE").object = arm
    skin_texture()
    A = ch.Animator(arm)
    A.make("run", ch.motion("run", .52, 1.0))
    A.make("walk", ch.motion("walk", .92, .9))
    still = {"arm.L": (0, -6, 0), "arm.R": (0, 6, 0), "head": (14, 0, 0)}
    A.make("idle", [(0, still), (1.5, {**still, "head": (16, 3, 0), "chest": (1, 0, 0)}), (3, still)])
    # siedzi na huśtawce: uda poziomo, dłonie na linach
    sit = {"thigh.L": (-84, 0, 0), "thigh.R": (-84, 0, 0), "shin.L": (70, 0, 0), "shin.R": (74, 0, 0), "head": (16, 0, 0), "chest": (4, 0, 0), "arm.L": (-20, -28, 0), "arm.R": (-20, 28, 0), "fore.L": (-96, -8, 0), "fore.R": (-96, 8, 0)}
    A.make("sit", [(0, sit), (1.3, {**sit, "shin.L": (54, 0, 0), "shin.R": (56, 0, 0), "head": (19, 0, 0)}), (2.6, sit)])
    for t in arm.animation_data.nla_tracks:
        t.mute = False
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "girl.glb"), export_format="GLB", export_animation_mode="NLA_TRACKS", export_image_format="NONE", export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
    print("girl", len(me.polygons), flush=True)


def skin_texture():
    n, rng = 128, np.random.default_rng(5)
    a = np.zeros((n, n, 3), np.float32)
    soft = np.asarray(Image.fromarray((rng.random((16, 16)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    fine = rng.random((n, n))
    y, x = np.mgrid[0:n, 0:n]
    v, u = 1 - (y + .5) / n, (x + .5) / n
    def patch(p, col):
        m = (u > p[0] - .02) & (u < p[2] + .02) & (v > p[1] - .02) & (v < p[3] + .02)
        a[m] = col[m]
    patch(SKIN, (138 + 22 * soft + 8 * fine)[..., None] * np.array([1.0, .90, .82]))
    fold = .86 + .14 * np.sin(u * 2 * math.pi * 26)
    hem = np.clip((.30 - v) / .28, 0, 1)
    patch(GOWN, ((168 + 24 * soft + 8 * fine) * fold * (1 - .45 * hem * (.5 + soft)))[..., None] * np.array([1.0, .96, .86]))
    patch(HAIR, ((20 + 16 * (np.sin(u * 2 * math.pi * 40) * .5 + .5) + 8 * fine))[..., None] * np.array([1.0, .80, .62]))
    patch(DIRTY, (92 + 30 * soft)[..., None] * np.array([1.0, .84, .70]))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, "girl.png"))


def exported(name, make):
    """Rzecz zbudowana tymi samymi funkcjami co meble, z jedną małą teksturą, w której każdy materiał ma swój kawałek."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kit
    kit._mats.clear()
    colors = make()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    names = list(colors)
    v, f, uv, rr = [], [], [], random.Random(1)
    for ob in list(bpy.data.objects):
        if ob.type != "MESH":
            continue
        e = ob.evaluated_get(dg)
        me = e.to_mesh()
        key = ob.data.materials[0].name if ob.data.materials else ""
        row = next((i for i, n in enumerate(names) if key == colors[n][0]), 0)
        base = len(v)
        v += [ob.matrix_world @ q.co for q in me.vertices]
        for p in me.polygons:
            f.append([base + i for i in p.vertices])
            u, t = rr.uniform(.08, .7), (row + .5) / len(names)
            uv.append([(u + .2 * math.cos(2 * math.pi * k / len(p.vertices)), t + .25 / len(names) * math.sin(2 * math.pi * k / len(p.vertices))) for k in range(len(p.vertices))])
        e.to_mesh_clear()
    n, rng = 64, np.random.default_rng(2)
    a = np.zeros((n, n, 3), np.float32)
    for i, k in enumerate(names):
        lo, hi = n - round((i + 1) * n / len(names)), n - round(i * n / len(names))
        a[lo:hi] = (.75 + .5 * rng.random((hi - lo, n)))[..., None] * np.array(colors[k][1])
    props.texture(name, a)
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    props.save(name, v, f, uv)


def pram():
    import kit
    import rooms
    import villa
    villa.pram()
    return {"body": (rooms.cloth((0.050, 0.046, 0.060)).name, (52, 48, 60)), "iron": (kit.IRON().name, (40, 38, 38)), "wood": (rooms.timber(rooms.OAK, "x").name, (96, 62, 36))}


def swing():
    """Siedzisko i dwie liny. Zawieszenie jest w (0, 0, 0), siedzisko dwa metry niżej."""
    import kit
    wd, rp = kit.timber((0.15, 0.11, 0.07), "x"), kit.flat((0.20, 0.17, 0.12), .9)
    kit.bx(-.28, -.11, -2.02, .28, .11, -1.985, wd)
    for s in (-1, 1):
        kit.rod((s * .24, 0, 0), (s * .24, 0, -1.9), .012, rp, 6)
        for y in (-.09, .09):
            kit.rod((s * .24, 0, -1.9), (s * .24, y, -2.0), .008, rp, 5)
    return {"wood": (wd.name, (104, 82, 58)), "rope": (rp.name, (128, 112, 84))}


def ball():
    """Gumowa piłka w dwóch kolorach. Środek jest w (0, 0, 0)."""
    import kit
    red, cream = kit.flat((0.17, 0.045, 0.030), .5), kit.flat((0.30, 0.26, 0.18), .5)
    R = .115
    arc = lambda a, b, n: [(R * math.cos(t), R * math.sin(t) + R) for t in (a + (b - a) * i / n for i in range(n + 1))]
    for a, b, m in ((-math.pi / 2, -.30, red), (-.30, .30, cream), (.30, math.pi / 2, red)):
        kit.lathe((0, 0, -R), arc(a, b, 4), m, 16)
    return {"red": (red.name, (128, 40, 30)), "cream": (cream.name, (170, 156, 118))}


def teddy():
    """Ten sam miś co na półce w pokoju zabaw."""
    import kit
    import villa_upper
    c = (0.155, 0.095, 0.045)
    villa_upper.teddy(c, 1.15)
    fur = kit.flat(c, .95, .9, .7)
    return {"fur": (fur.name, (104, 72, 42)), "nose": (kit.flat((0.01, 0.01, 0.01), .2).name, (16, 14, 14)), "snout": (kit.flat(tuple(q * 1.5 for q in c), .95, .8, .5).name, (136, 100, 62))}


def arm():
    """Chuda, za długa ręka, która wysuwa się zza rogu. Łokieć jest w (0, 0), bark za nim na północy, a dłoń sięga w dół na wschód."""
    import kit
    skin, nail = kit.flat((0.30, 0.25, 0.22), .6), kit.flat((0.06, 0.045, 0.04), .5)
    def limb(pts, radii, sides=9):
        for (a, b), (p, q) in zip(zip(pts, pts[1:]), zip(radii, radii[1:])):
            d = Vector(b) - Vector(a)
            kit.lathe(a, [(p, 0), (p * .5 + q * .5, d.length / 2), (q, d.length)], skin, sides, tuple(d))
    def knob(at, r):
        kit.lathe((at[0], at[1], at[2] - r), [(r * math.sin(math.pi * i / 6), r * (1 - math.cos(math.pi * i / 6))) for i in range(7)], skin, 9)
    limb([(-.10, 1.05, 1.22), (-.07, .70, 1.24), (-.03, .34, 1.20), (0, 0, 1.10)], [.036, .034, .038, .026]); knob((0, 0, 1.10), .042)
    limb([(0, 0, 1.10), (.20, -.05, .86), (.48, -.14, .50), (.60, -.19, .34)], [.026, .034, .024, .018]); knob((.60, -.19, .34), .026)
    limb([(.60, -.19, .34), (.66, -.21, .27), (.72, -.23, .235)], [.022, .034, .030])
    for i, (y, k) in enumerate(((-.060, .92), (-.022, 1.1), (.016, 1.06), (.052, .90))):
        at = lambda d, y_, z: (.72 + d, -.23 + y_ - d * .25, z)
        a, b, c, e = at(-.01, y * .8, .235), at(.09 + .03 * k, y * 1.5, .245), at(.17 + .05 * k, y * 2.0, .165), at(.165 + .04 * k, y * 1.9, .085)
        limb([a, b, c, e], [.0125, .011, .0095, .004], 6); knob(b, .0138); knob(c, .0120)
        kit.lathe(e, [(.005, 0), (.003, .012), (0, .018)], nail, 5, (-.1, 0, -1))
    limb([(.66, -.24, .26), (.74, -.33, .20), (.80, -.34, .11)], [.014, .012, .005], 6); knob((.74, -.33, .20), .0145)
    return {"skin": (skin.name, (150, 132, 118)), "nail": (nail.name, (44, 34, 30))}


def hatch_pole():
    """Drążek do klapy na strych. Stoi na podłodze, hakiem do góry."""
    import kit
    wd, br = kit.timber((0.15, 0.085, 0.042), "z"), kit.metal((0.30, 0.20, 0.08), .8, .35)
    kit.lathe((0, 0, 0), [(.0, 0), (.015, .01), (.018, .05), (.015, 1.62)], wd, 8)
    kit.lathe((0, 0, 1.60), [(.020, 0), (.020, .10), (.011, .13), (.010, .20)], br, 8)
    kit.sweep([(0, 0, 1.79), (.02, 0, 1.86), (.06, 0, 1.90), (.11, 0, 1.88), (.12, 0, 1.83)], .016, .016, br, (0, 1, 0))
    return {"wood": (wd.name, (112, 72, 44)), "brass": (br.name, (150, 116, 56))}


if __name__ == "__main__":
    want = sys.argv[1:] or ["girl", "pram", "swing", "ball", "teddy", "arm", "hatch_pole"]
    if "girl" in want:
        girl()
    for n in ("pram", "swing", "ball", "teddy", "arm", "hatch_pole"):
        if n in want:
            exported(n, globals()[n])
