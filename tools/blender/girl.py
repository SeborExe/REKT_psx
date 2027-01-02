"""Dziewczynka z anomalii w willi (17) oraz rzeczy, które się tam ruszają: wózek i siedzisko huśtawki.

    python girl.py [girl pram swing ball teddy arm hatch_pole ladder villa_plan lalki]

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


def servant_bell():
    """Dzwonek dla służby: klosz z sercem, zawieszony w (0, 0, 0)."""
    import kit
    br, dk = kit.flat((0.24, 0.165, 0.055), .35), kit.flat((0.05, 0.045, 0.04), .6)
    kit.rod((0, 0, 0), (0, 0, -.022), .007, dk, 6)
    kit.lathe((0, 0, -.112), [(.056, 0), (.052, .010), (.043, .030), (.038, .055), (.028, .078), (.008, .092)], br, 14)
    kit.rod((0, 0, -.06), (0, 0, -.118), .004, dk, 5); kit.lathe((0, 0, -.132), [(.0, 0), (.011, .006), (.011, .014), (0, .020)], dk, 8)
    return {"brass": (br.name, (168, 126, 58)), "dark": (dk.name, (40, 36, 32))}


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


def doll(who):
    """Drewniana lalka domownika bez twarzy, ze swoim znakiem. Stoi na podstawce, przodem na południe, dorosły ma .2 m."""
    import kit
    from mathutils import Matrix
    bx, rod, lathe, sweep, flat = kit.bx, kit.rod, kit.lathe, kit.sweep, kit.flat
    wood = kit.timber((0.27, 0.19, 0.115), "z")
    out = {"wood": (wood.name, (176, 138, 96))}
    def paint(name, rgb):
        m = flat(tuple((c / 255) ** 2.2 for c in rgb), .8)
        out[name] = (m.name, rgb)
        return m
    DRESS = {"matka": (74, 104, 66), "corka": (186, 180, 160), "babcia": (74, 88, 128), "gospodyni": (70, 68, 74)}
    HAIR = {"ojciec": (34, 26, 22), "matka": (96, 58, 32), "corka": (22, 18, 20), "dziadek": (150, 146, 138), "gospodyni": (112, 106, 98)}
    rod((0, 0, 0), (0, 0, .03), .15, wood, 14); rod((0, 0, .62), (0, 0, .76), .045, wood, 8)
    ball_ = [(.118 * math.sin(math.pi * i / 7), .118 * 1.15 * (1 - math.cos(math.pi * i / 7))) for i in range(8)]
    lathe((0, 0, .71), ball_, wood, 12)
    if who in HAIR:
        h = paint("hair", HAIR[who])
        lathe((0, .012, .825), [(.126, 0), (.130, .05), (.105, .12), (.05, .158), (0, .165)], h, 12)
        if who in ("matka", "gospodyni"):
            lathe((0, .10, .80), [(0, 0), (.05, .02), (.058, .06), (.04, .10), (0, .115)], h, 8)
        if who == "corka":
            bx(-.11, .05, .50, .11, .125, .86, h); bx(-.125, -.03, .58, -.085, .09, .88, h); bx(.085, -.03, .58, .125, .09, .88, h)
    if who in DRESS:
        d = paint("dress", DRESS[who])
        lathe((0, 0, .05), [(.0, 0), (.20, .0), (.185, .10), (.12, .36), (.115, .42), (.14, .56), (.10, .63), (.045, .66)], d, 14)
        for s in (-1, 1):
            rod((s * .05, -.02, .02), (s * .05, -.02, .08), .03, wood, 6)
    else:
        d, tr = paint("coat", (40, 38, 44) if who == "ojciec" else (104, 98, 88)), paint("trousers", (58, 52, 50) if who == "ojciec" else (70, 60, 48))
        for s in (-1, 1):
            lathe((s * .062, 0, .03), [(.045, 0), (.05, .1), (.058, .34)], tr, 8); bx(s * .062 - .04, -.085, .025, s * .062 + .04, .04, .065, paint("shoe", (26, 20, 18)))
        lathe((0, 0, .32), [(.125, 0), (.118, .08), (.15, .28), (.11, .36), (.045, .39)], d, 14)
        bx(-.03, -.155, .50, .03, -.09, .66, paint("shirt", (190, 182, 162)))
    sleeve = d
    def arms(l, r):
        """Dłonie w punktach l i r, a łokcie lekko na zewnątrz."""
        for s, h in ((1, l), (-1, r)):
            a, e = (s * .135, 0, .63), (s * .215, -.01, .46)
            kit.beam(a, e, .062, sleeve); kit.beam(e, h, .052, sleeve); lathe((h[0], h[1], h[2] - .03), [(0, 0), (.032, .015), (.032, .04), (0, .06)], wood, 7)
    if who == "ojciec":
        belt, br = paint("belt", (150, 84, 40)), paint("brass", (206, 164, 66))
        lathe((0, 0, .385), [(.134, 0), (.140, .005), (.136, .055), (.128, .06)], belt, 16); bx(-.045, -.155, .372, .045, -.125, .458, br); bx(-.024, -.158, .392, .024, -.150, .438, belt)
        arms((.20, -.10, .33), (-.20, -.10, .33)); sweep([(.20, -.11, .38), (.205, -.13, .30), (.19, -.12, .18), (.21, -.10, .07)], .045, .012, belt, (0, 1, 0)); bx(.175, -.125, .035, .245, -.085, .10, br)
    if who == "matka":
        st = paint("steel", (196, 200, 206))
        arms((.20, -.09, .36), (-.12, -.20, .50))
        for s in (-1, 1):
            kit.beam((-.12 - s * .035, -.215, .46), (-.12 + s * .05, -.215, .72), .022, st, .012)
            sweep([(-.12 - s * .05 + .034 * math.cos(a), -.215, .425 + .038 * math.sin(a)) for a in (2 * math.pi * i / 10 for i in range(10))], .016, .016, st, (0, 1, 0), True)
        kit.beam((0, -.118, .42), (0, -.196, .13), .20, paint("apron", (190, 182, 160)), .02)
    if who == "corka":
        fur = paint("fur", (122, 78, 40))
        arms((.06, -.15, .44), (-.08, -.15, .40))
        for z, r in ((.33, .070), (.455, .055)):
            lathe((0, -.19, z), [(r * math.sin(math.pi * i / 6), r * (1 - math.cos(math.pi * i / 6))) for i in range(7)], fur, 9)
        for s in (-1, 1):
            rod((s * .045, -.19, .545), (s * .05, -.19, .575), .024, fur, 7); kit.beam((s * .05, -.19, .43), (s * .10, -.215, .37), .034, fur); kit.beam((s * .035, -.20, .36), (s * .06, -.25, .30), .038, fur)
    if who == "dziadek":
        cane = paint("cane", (92, 50, 26))
        arms((.19, -.05, .36), (-.19, -.13, .43)); rod((-.19, -.15, .03), (-.19, -.15, .46), .016, cane, 7)
        sweep([(-.19, -.15, .45), (-.19, -.155, .51), (-.19, -.19, .535), (-.19, -.225, .51), (-.19, -.23, .48)], .030, .030, cane, (1, 0, 0))
        lathe((0, -.085, .715), [(0, 0), (.05, .02), (.065, .06), (.05, .085)], h, 8)
    if who == "babcia":
        red = paint("shawl", (156, 36, 32))
        arms((.06, -.17, .44), (-.06, -.17, .42))
        sweep([(-.10, -.07, .70), (-.145, -.02, .80), (-.13, .0, .93), (-.06, .0, 1.015), (.06, .0, 1.015), (.13, .0, .93), (.145, -.02, .80), (.10, -.07, .70)], .12, .04, red, (0, 1, 0))
        lathe((0, .045, .76), [(.09, 0), (.125, .05), (.125, .14), (.08, .22), (0, .25)], red, 12); lathe((0, 0, .46), [(.225, 0), (.215, .05), (.16, .16), (.09, .235)], red, 14); bx(-.045, -.20, .33, .045, -.165, .56, red)
    if who == "gospodyni":
        wh, br = paint("apron", (196, 190, 172)), paint("brass", (214, 172, 70))
        kit.beam((0, -.118, .42), (0, -.200, .10), .23, wh, .02); bx(-.07, -.150, .42, .07, -.10, .62, wh); bx(-.09, -.075, .945, .09, .03, .985, wh)
        arms((.20, -.06, .36), (-.19, -.17, .46))
        sweep([(-.19 + .055 * math.cos(a), -.205, .40 + .055 * math.sin(a)) for a in (2 * math.pi * i / 12 for i in range(12))], .018, .018, br, (0, 1, 0), True)
        for k, (dx, L) in enumerate(((-.045, .17), (0, .21), (.045, .15))):
            rod((-.19 + dx, -.205, .35), (-.19 + dx * 1.7, -.205, .35 - L), .011, br, 6); bx(-.19 + dx * 1.7 - .004, -.215, .35 - L, -.19 + dx * 1.7 + .036, -.195, .35 - L + .035, br)
    bpy.context.view_layer.update()
    k = {"corka": .155, "babcia": .18, "dziadek": .185}.get(who, .20)
    for ob in bpy.data.objects:
        ob.matrix_world = Matrix.Scale(k, 4) @ ob.matrix_world
    return out


def ladder():
    """Drabina spuszczona z klapy na strych i czarny otwór nad nią. (0, 0, 0) to podłoga korytarza pod środkiem klapy."""
    import kit
    wd, dk = kit.timber((0.15, 0.085, 0.042), "z"), kit.flat((0.004, 0.004, 0.005), .9)
    x = lambda z: .55 - .25 * z / 3.5
    for s in (-1, 1):
        kit.beam((x(0), s * .21, 0), (x(3.6), s * .21, 3.6), .045, wd, .075)
    for i in range(11):
        z = .28 + i * .30
        kit.beam((x(z), -.21, z), (x(z), .21, z), .032, wd, .032)
    kit.bx(-.495, -.415, 3.425, .495, .415, 3.43, dk)
    return {"wood": (wd.name, (104, 70, 44)), "dark": (dk.name, (3, 3, 4))}


def villa_plan():
    """Plan willi w ramce nad kominkiem. Siatka jest gęsta, bo światło liczy się w wierzchołkach. Środek w (0, 0, 0), przodem na południe."""
    sheet = Image.open(os.path.join(os.path.dirname(os.path.dirname(OUT)), "assets", "ui", "plan_parter.png")).convert("RGB").resize((256, 192), Image.LANCZOS)
    props.texture("villa_plan", np.asarray(sheet, np.float32))
    nx, nz, w, h = 10, 8, .86, .62
    v = [((i / nx - .5) * w, 0, (j / nz - .5) * h) for j in range(nz + 1) for i in range(nx + 1)]
    f, uv = [], []
    for j in range(nz):
        for i in range(nx):
            q = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            f.append([b * (nx + 1) + a for a, b in q]); uv.append([(a / nx, b / nz) for a, b in q])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    props.save("villa_plan", v, f, uv)


DOLLS = {"lalka_" + n: n for n in ("ojciec", "matka", "corka", "dziadek", "babcia", "gospodyni")}


if __name__ == "__main__":
    want = sys.argv[1:] or ["girl", "pram", "swing", "ball", "teddy", "arm", "hatch_pole", "ladder", "servant_bell", "villa_plan"]
    if "girl" in want:
        girl()
    if "villa_plan" in want:
        villa_plan()
    for n in ("pram", "swing", "ball", "teddy", "arm", "hatch_pole", "ladder", "servant_bell"):
        if n in want:
            exported(n, globals()[n])
    for n, who in DOLLS.items():
        if n in want or "lalki" in want:
            exported(n, lambda: doll(who))
