"""Postać z Meshy: model GLB ze szkieletem (zadanie rigging, skeleton_template mixamo, include_fingers) zamieniony na to,
czego oczekuje figure.py, czyli kości o nazwach MakeHuman i jeden kawałek siatki z własną teksturą.

Gęsta siatka (około 60 tysięcy trójkątów) jest upraszczana osobno dla głowy, dłoni, butów i reszty, dostaje nową siatkę uv,
a kolor przepisuje się na nią z tekstury oryginału. Pliki źródłowe leżą w tools/cache/meshy/<nazwa>.glb.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image

import figure
import human

SOURCE = os.path.join(human.CACHE, "meshy")
SIZE = 1024  # tekstura robocza, dwa razy gęstsza niż atlas gry
SIDES = {"Shoulder": "clavicle", "Arm": "upperarm01", "ForeArm": "lowerarm01", "Hand": "wrist", "UpLeg": "upperleg01", "Leg": "lowerleg01", "Foot": "foot", "ToeBase": "toe1-1"}
CENTER = {"Hips": "root", "Spine": "spine04", "Spine1": "spine02", "Spine2": "spine01", "Neck": "neck01", "Head": "head"}
FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")
# część ciała: (kości gry, ile trójkątów, ile razy gęstsza tekstura)
REGIONS = {"head": (("head", "neck"), 1000, 2.1), "hand": (("hand",), 520, 1.15), "foot": (("foot",), 330, .8), "leg": (("thigh", "shin"), 750, .8), "body": (("hips", "spine", "chest", "arm", "fore"), 1500, 1.0)}


def rename(bone):
    """mixamorig:LeftHandIndex2 -> finger2-2.L"""
    b = bone.split(":")[-1]
    if b in CENTER:
        return CENTER[b]
    for word, side in (("Left", ".L"), ("Right", ".R")):
        if b.startswith(word):
            b = b[len(word):]
            if b in SIDES:
                return SIDES[b] + side
            for i, f in enumerate(FINGERS):
                if b.startswith("Hand" + f) and b[-1] in "123":
                    return "finger%d-%s%s" % (i + 1, b[-1], side)
    return None


def picture():
    """Tekstura wczytanego modelu jako tablica."""
    image = next(i for i in bpy.data.images if i.size[0] >= 1024)
    px = np.zeros(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(image.size[1], image.size[0], 4)[::-1, :, :3]
    return np.asarray(Image.fromarray((np.clip(px, 0, 1) * 255).astype(np.uint8)).resize((2048, 2048), Image.BOX), np.float32) / 255


class Scan:
    def __init__(self, name):
        source = os.path.join(SOURCE, name + ".glb")
        if not os.path.exists(source):
            raise SystemExit("brak modelu z Meshy: " + source)
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=source)
        new = [o for o in bpy.data.objects if o not in old]
        rig = next(o for o in new if o.type == "ARMATURE")
        ob = max((o for o in new if o.type == "MESH"), key=lambda o: len(o.data.polygons))
        M = np.array(rig.matrix_world)
        point = lambda p: M[:3, :3] @ np.array(p) + M[:3, 3]
        self.bones, self.parent, self.joint, known = [], {}, {}, {}
        for b in rig.data.bones:
            n = rename(b.name)
            up = b.parent
            while up and up.name not in known:
                up = up.parent
            if n is None:  # końcówki i kości dodatkowe oddają wagi rodzicowi
                if up:
                    known[b.name] = known[up.name]
                continue
            known[b.name] = n
            self.bones.append(n)
            self.parent[n] = known[up.name] if up else None
            kid = next((c for c in b.children if rename(c.name)), None)
            self.joint[n] = (point(b.head_local), point(kid.head_local if kid else b.tail_local))
        me = ob.data
        W = np.array(ob.matrix_world)
        v = np.array([p.co[:] for p in me.vertices]) @ W[:3, :3].T + W[:3, 3]
        w = np.zeros((len(v), len(self.bones)), np.float32)
        col = {g.index: self.bones.index(known[g.name]) for g in ob.vertex_groups if g.name in known}
        for p in me.vertices:
            for g in p.groups:
                if g.group in col:
                    w[p.index, col[g.group]] += g.weight
        w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
        me.calc_loop_triangles()
        t = np.array([q.vertices[:] for q in me.loop_triangles])
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        self.uv = uv.reshape(-1, 2)[np.array([q.loops[:] for q in me.loop_triangles])]
        self.tex = picture()
        # sklejone szwy uv
        _, first, back = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True)
        self.v, self.w, self.t = v[first], w[first], back.reshape(-1)[t]
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        for side in (".L", ".R"):
            if "toe1-1" + side not in self.bones:  # szkielet bez palców: kierunek stopy z kształtu buta
                n = "foot" + side
                shoe = self.v[self.w[:, self.bones.index(n)] > .5]
                tip = shoe[shoe[:, 1] < np.quantile(shoe[:, 1], .12)].mean(0)
                self.joint[n] = (self.joint[n][0], np.array([tip[0], tip[1], .02]))
        self.peel()

    def peel(self, rays=36):
        """Usuwa to, czego nigdy nie widać: wnętrze kurtki, nogawek i butów."""
        tree = BVHTree.FromPolygons(self.v.tolist(), self.t.tolist())
        n = np.zeros_like(self.v)
        a, b, c = (self.v[self.t[:, i]] for i in range(3))
        flat = np.cross(b - a, c - a)
        for i in range(3):
            np.add.at(n, self.t[:, i], flat)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        k = np.arange(rays)
        z = 1 - 2 * (k + .5) / rays
        d = np.stack([np.sqrt(1 - z * z) * np.cos(k * 2.39996), np.sqrt(1 - z * z) * np.sin(k * 2.39996), z], 1)
        dirs, seen = [Vector(q) for q in d], np.zeros(len(self.v), bool)
        for i, (p, m) in enumerate(zip(self.v, n)):
            o = Vector(p + m * .002)
            seen[i] = any(tree.ray_cast(o, dirs[j])[0] is None for j in np.nonzero(d @ m > .12)[0])
        keep = seen[self.t].any(1)
        for _ in range(2):
            near = np.zeros(len(self.v), bool)
            near[self.t[keep]] = True
            keep = near[self.t].any(1)
        print("  niewidoczne trójkąty: %d z %d" % ((~keep).sum(), len(keep)), flush=True)
        self.t, self.uv = self.t[keep], self.uv[keep]

    def region(self, w):
        """Numer części ciała dla każdego wierzchołka."""
        names = [figure.fold(b).split(".")[0] for b in self.bones]
        return np.stack([w[:, [i for i, n in enumerate(names) if n in r[0]]].sum(1) for r in REGIONS.values()], 1).argmax(1)

    def simple(self):
        """Uproszczona siatka jako obiekt Blendera z grupami kości."""
        me = bpy.data.meshes.new("low")
        ok = (self.t[:, 0] != self.t[:, 1]) & (self.t[:, 1] != self.t[:, 2]) & (self.t[:, 0] != self.t[:, 2])
        me.from_pydata(self.v.tolist(), [], self.t[ok].tolist())
        me.validate()
        ob = bpy.data.objects.new("low", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        for i, b in enumerate(self.bones):
            g = ob.vertex_groups.new(name=b)
            for j in np.nonzero(self.w[:, i] > .004)[0]:
                g.add([int(j)], float(self.w[j, i]), "REPLACE")
        for k, (_, goal, _) in enumerate(REGIONS.values()):
            me = ob.data
            part = self.region(self.weights(ob))
            f = np.array([p.vertices[:] for p in me.polygons])
            ours = int((np.stack([part[f[:, i]] for i in range(3)], 1) == k).all(1).sum())
            g = ob.vertex_groups.new(name="_cut")
            g.add([int(i) for i in np.nonzero(part == k)[0]], 1.0, "REPLACE")
            m = ob.modifiers.new("d", "DECIMATE")
            m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = "_cut", 1.0, True
            m.ratio = max(.001, 1 - max(0, ours - goal) / len(f))
            bpy.ops.object.modifier_apply(modifier="d")
            ob.vertex_groups.remove(ob.vertex_groups["_cut"])
        return ob

    def weights(self, ob):
        w = np.zeros((len(ob.data.vertices), len(self.bones)), np.float32)
        for p in ob.data.vertices:
            for g in p.groups:
                if g.group < len(self.bones):
                    w[p.index, g.group] = g.weight
        return w / np.maximum(w.sum(1, keepdims=True), 1e-6)

    def unwrap(self, ob, w):
        """Każda część ciała rozkładana osobno; twarz dostaje najwięcej miejsca."""
        me = ob.data
        me.uv_layers.new(name="UVMap")
        part = self.region(w)
        f = np.array([p.vertices[:] for p in me.polygons])
        votes = part[f]
        own = np.where(votes[:, 1] == votes[:, 2], votes[:, 1], votes[:, 0])
        v = np.array([p.co[:] for p in me.vertices])
        flat = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        area = np.linalg.norm(flat, axis=1) / 2
        label = self.sides(v, f, own, flat / np.maximum(2 * area, 1e-12)[:, None], area)
        across = {}
        for i, q in enumerate(f):
            for j in range(3):
                across.setdefault(tuple(sorted((int(q[j]), int(q[(j + 1) % 3])))), []).append(i)
        for turn in range(6):
            for e in me.edges:
                e.use_seam = len({label[i] for i in across.get(tuple(sorted(e.vertices)), ())}) > 1  # krawędź bez ścian zostaje po upraszczaniu
            me.polygons.foreach_set("select", np.ones(len(f), bool))
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=.002)
            bpy.ops.object.mode_set(mode="OBJECT")
            me = ob.data
            uv = np.zeros(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 3, 2)
            a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]
            size = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2
            twice = self.doubled(uv, label, v[f].mean(1), size)
            if not twice.any():
                break
            for n in np.unique(label[twice]):  # płat zachodzi na siebie: to, co się dubluje, idzie do osobnego
                label[twice & (label == n)] = label.max() + 1
        dense = np.array([r[2] for r in REGIONS.values()])
        for n in np.unique(label):
            m = label == n
            uv[m] = uv[m] * dense[own[m][0]] * math.sqrt(area[m].sum() / max(size[m].sum(), 1e-12)) + [n * 5, 0]
        me.uv_layers.active.data.foreach_set("uv", uv.ravel())
        me.polygons.foreach_set("select", np.ones(len(f), bool))
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.004)
        bpy.ops.object.mode_set(mode="OBJECT")
        return ob.data

    def doubled(self, uv, label, center, size):
        """Trójkąty, które po rozłożeniu leżą na innych trójkątach tego samego płata."""
        out = np.zeros(len(uv), bool)
        for n in np.unique(label):
            m = np.nonzero(label == n)[0]
            tri = uv[m]
            mid = tri.mean(1)
            a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]
            side = lambda p, q: (q[:, 0] - p[:, 0])[None] * (mid[:, 1:] - p[:, 1]) - (q[:, 1] - p[:, 1])[None] * (mid[:, :1] - p[:, 0])
            s = np.stack([side(a, b), side(b, c), side(c, a)])
            on = (s > 1e-12).all(0) | (s < -1e-12).all(0)
            on[np.arange(len(m)), np.arange(len(m))] = False
            on |= on.T
            for i in np.argsort(size[m]):  # mniejszy trójkąt ustępuje większemu
                if (on[i] & ~out[m]).any():
                    out[m[i]] = True
        return out

    def sides(self, v, f, own, normal, area):
        """Dzieli siatkę na duże płaty: przód, tył, boki. Drobne ścinki dołącza do sąsiadów."""
        kinds = np.array([(0, -1, 0), (0, 1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)], float)
        score = normal @ kinds.T
        names = list(REGIONS)
        for k, drop in (("head", (5,)), ("leg", (4, 5)), ("body", (4, 5)), ("hand", (0, 1, 4, 5)), ("foot", (0, 1))):
            for i in drop:
                score[own == names.index(k), i] -= .9
        near = [[] for _ in f]
        edge = {}
        for i, q in enumerate(f):
            for j in range(3):
                e = tuple(sorted((int(q[j]), int(q[(j + 1) % 3]))))
                for o in edge.setdefault(e, []):
                    if own[o] == own[i]:
                        n = float(np.linalg.norm(v[e[0]] - v[e[1]]))
                        near[i].append((o, n))
                        near[o].append((i, n))
                edge[e].append(i)
        lab = score.argmax(1)
        for _ in range(12):
            s = score.copy()
            for i, q in enumerate(near):
                total = sum(n for _, n in q) or 1
                for o, n in q:
                    s[i, lab[o]] += .8 * n / total
            lab = s.argmax(1)
        while True:
            comp, todo = np.full(len(f), -1), 0
            for i in range(len(f)):
                if comp[i] < 0:
                    comp[i], stack = todo, [i]
                    while stack:
                        for o, _ in near[stack.pop()]:
                            if comp[o] < 0 and lab[o] == lab[i]:
                                comp[o] = todo
                                stack.append(o)
                    todo += 1
            size = np.bincount(comp, area)
            moved = False
            for c in np.argsort(size):
                m = np.nonzero(comp == c)[0]
                if size[c] > .0045 * (.3 if own[m[0]] in (0, 1) else 1):
                    break
                votes = np.zeros(6)
                for i in m:
                    for o, n in near[i]:
                        if comp[o] != c:
                            votes[lab[o]] += n
                if votes.max() > 0:
                    lab[m], moved = votes.argmax(), True
                    break
            if not moved:
                return comp

    def paint(self, me):
        """Kolor każdego teksela z najbliższego miejsca oryginału zwróconego w tę samą stronę."""
        keep, figure.ATLAS = figure.ATLAS, SIZE
        pos, nor, *_ = figure.rasterize(me, np.ones(len(me.vertices)))
        figure.ATLAS = keep
        tree = BVHTree.FromPolygons(self.v.tolist(), self.t.tolist())
        a, b, c = (self.v[self.t[:, i]] for i in range(3))
        ys, xs = np.nonzero(np.abs(nor).sum(-1) > 0)
        at, face = np.zeros((len(ys), 3)), np.zeros(len(ys), int)
        for i, (y, x) in enumerate(zip(ys, xs)):
            p, n = Vector(pos[y, x]), Vector(nor[y, x]).normalized()
            h, m, f, _ = tree.find_nearest(p)
            if m.dot(n) < .2:  # druga strona cienkiej poły kurtki
                for q, d in ((p + n * .012, -n), (p, n)):
                    g = tree.ray_cast(q, d, .03)
                    if g[0] and g[1].dot(n) > .2:
                        h, f = g[0], g[2]
                        break
            at[i], face[i] = h, f
        e1, e2, r = (b - a)[face], (c - a)[face], at - a[face]
        d11, d12, d22, r1, r2 = (np.einsum("ij,ij->i", *q) for q in ((e1, e1), (e1, e2), (e2, e2), (r, e1), (r, e2)))
        k = np.maximum(d11 * d22 - d12 * d12, 1e-18)
        s, t = np.clip((d22 * r1 - d12 * r2) / k, 0, 1), np.clip((d11 * r2 - d12 * r1) / k, 0, 1)
        u = self.uv[face]
        u = u[:, 0] + (u[:, 1] - u[:, 0]) * s[:, None] + (u[:, 2] - u[:, 0]) * t[:, None]
        n = len(self.tex)
        out, full = np.zeros((SIZE, SIZE, 3), np.float32), np.zeros((SIZE, SIZE), bool)
        out[ys, xs] = self.tex[np.clip((1 - u[:, 1]) * n, 0, n - 1).astype(int), np.clip(u[:, 0] * n, 0, n - 1).astype(int)]
        full[ys, xs] = True
        for _ in range(6):  # rozlanie koloru poza wyspy, żeby zmniejszanie nie ciągnęło tła
            total, count = np.zeros_like(out), np.zeros((SIZE, SIZE), np.float32)
            for ax, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
                g = np.roll(full, by, ax)
                total += np.roll(out, by, ax) * g[..., None]
                count += g
            new = ~full & (count > 0)
            out[new], full = total[new] / count[new][:, None], full | new
        return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8))

    def part(self):
        ob = self.simple()
        w = self.weights(ob)
        me = self.unwrap(ob, w)
        im = self.paint(me)
        f = [list(p.vertices) for p in me.polygons]
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        v = np.array([p.co[:] for p in me.vertices])
        print("  trójkąty:", dict(zip(REGIONS, np.bincount(np.median(self.region(w)[np.array(f)], 1).astype(int), minlength=5).tolist())), flush=True)
        print("  siatka:", len(f), "trójkątów, tekstura zajęta w %d%%" % (100 * np.mean(np.asarray(im).sum(-1) > 0)), flush=True)
        bpy.data.objects.remove(ob, do_unlink=True)
        uv[:, 1] *= .9  # pod spodem zostaje pas na broń i kikuty
        im = im.resize((SIZE, int(SIZE * .9)), Image.LANCZOS)
        tall = Image.new("RGB", (SIZE, SIZE))
        tall.paste(im, (0, SIZE - im.size[1]))
        return human.Part(v, f, [[i * 3, i * 3 + 1, i * 3 + 2] for i in range(len(f))], uv, w, tall)


class Statue(Scan):
    """Model z Meshy bez szkieletu, bo automat nie zna postaci o pięciu rękach. Kości i wagi dokłada ten, kto go używa."""

    def __init__(self, name, height, top=.03):
        """height: wysokość czubka głowy, czyli najwyższego punktu nie dalej niż top od osi ciała."""
        source = os.path.join(SOURCE, name + ".glb")
        if not os.path.exists(source):
            raise SystemExit("brak modelu z Meshy: " + source)
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=source)
        new = [o for o in bpy.data.objects if o not in old]
        ob = max((o for o in new if o.type == "MESH"), key=lambda o: len(o.data.polygons))
        me, W = ob.data, np.array(ob.matrix_world)
        v = np.array([p.co[:] for p in me.vertices]) @ W[:3, :3].T + W[:3, 3]
        v[:, 2] -= v[:, 2].min()
        v *= height / v[np.abs(v[:, 0]) < top, 2].max()
        me.calc_loop_triangles()
        t = np.array([q.vertices[:] for q in me.loop_triangles])
        uv = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers.active.data.foreach_get("uv", uv)
        self.uv = uv.reshape(-1, 2)[np.array([q.loops[:] for q in me.loop_triangles])]
        self.tex = picture()
        _, first, back = np.unique(np.round(v, 5), axis=0, return_index=True, return_inverse=True)
        self.v, self.t = v[first], back.reshape(-1)[t]
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        self.peel()

    def twin(self, faces, place):
        """Dokłada kopię wybranych trójkątów, przestawioną przez place(wierzchołki)."""
        used, back = np.unique(self.t[faces], return_inverse=True)
        self.t = np.concatenate([self.t, back.reshape(-1, 3) + len(self.v)])
        self.v = np.concatenate([self.v, place(self.v[used])])
        self.uv = np.concatenate([self.uv, self.uv[faces]])
