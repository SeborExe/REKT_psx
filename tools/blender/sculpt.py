"""Rzeźbienie potworów bez skanów: bryły opisane wzorem zlewają się w jedno ciało, z którego powstaje siatka,
wagi kości i tekstura. Wszystkie wymiary w metrach, postać patrzy w -Y.

Każda bryła należy do jednej kości gry. Te same wzory mówią potem, która kość porusza danym kawałkiem skóry
i jak mocno zasłaniają go sąsiednie fałdy.
"""
import math

import bpy
import numpy as np

import figure

ROOM = .905  # wyżej w atlasie zostaje pas na wygląd rany
WOUND = 44   # bok obrazka rany w tekselach


def unit(v):
    v = np.array(v, float)
    return v / np.linalg.norm(v)


def ball(c, r, turn=None):
    """Elipsoida. r: promienie w osiach x, y, z, turn: macierz obrotu."""
    c, r = np.array(c, np.float32), np.broadcast_to(np.array(r, np.float32), 3)

    def f(p):
        q = p - c
        if turn is not None:
            q = q @ np.asarray(turn, np.float32)
        k = np.sqrt(((q / r) ** 2).sum(-1))
        return k * (k - 1) / np.maximum(np.sqrt(((q / r ** 2) ** 2).sum(-1)), 1e-6)
    return f


def limb(a, b, ra, rb):
    """Stożek z zaokrąglonymi końcami od a do b."""
    a, b = np.array(a, np.float32), np.array(b, np.float32)
    ab = b - a
    n = float(ab @ ab)

    def f(p):
        t = np.clip((p - a) @ ab / n, 0, 1)
        return np.sqrt(((p - a - t[..., None] * ab) ** 2).sum(-1)) - (ra + (rb - ra) * t)
    return f


def tube(points, radii):
    """Wijąca się rurka przez podane punkty."""
    parts = [limb(a, b, ra, rb) for a, b, ra, rb in zip(points, points[1:], radii, radii[1:])]
    return lambda p: np.minimum.reduce([f(p) for f in parts])


def slab(c, half, turn=None, bow=0.0, soft=.01):
    """Płyta o zaokrąglonych brzegach, bow: o ile wygina się do tyłu ku bokom."""
    c, half = np.array(c, np.float32), np.array(half, np.float32)

    def f(p):
        q = p - c
        if turn is not None:
            q = q @ np.asarray(turn, np.float32)
        q = np.stack([q[..., 0], q[..., 1] - bow * q[..., 0] ** 2, q[..., 2]], -1)
        d = np.abs(q) - half + soft
        return np.sqrt((np.maximum(d, 0) ** 2).sum(-1)) + np.minimum(d.max(-1), 0) - soft
    return f


def melt(a, b, k):
    """Łączy dwie bryły z miękkim przejściem szerokości k."""
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


def carve(a, b, k):
    """Wycina b z a."""
    return -melt(-a, b, k)


def lumps(p, size, seed):
    """Tani szum bez losowania po punktach: suma krzywych w przypadkowych kierunkach, od -1 do 1."""
    rng = np.random.default_rng(seed)
    out = np.zeros(p.shape[:-1], np.float32)
    for _ in range(7):
        d = unit(rng.normal(0, 1, 3)).astype(np.float32) * (2 * math.pi / size * rng.uniform(.6, 1.5))
        out += np.sin(p @ d + np.float32(rng.uniform(0, 6.28)))
    return out / 3.5


SIDED = ("arm", "fore", "hand", "thigh", "shin", "foot", "flap", "wing", "wingfore", "winghand")


class Clay:
    """Ciało z brył. add() dokleja, cut() wycina. Bryły po lewej można odbić na prawą stronę."""

    def __init__(self):
        self.steps, self.bump = [], None

    def add(self, bone, f, k=.04):
        self.steps.append((bone, f, k, False))

    def cut(self, f, k=.015):
        self.steps.append((None, f, k, True))

    def both(self, bone, make, k=.04):
        """make(s) zwraca bryłę dla strony s: 1 to lewa, -1 prawa."""
        for s, side in ((1, ".L"), (-1, ".R")):
            self.add(bone + side if bone in SIDED else bone, make(s), k)

    def __call__(self, p):
        p = np.asarray(p, np.float32)
        d = None
        for _, f, k, away in self.steps:
            q = f(p)
            d = q if d is None else (carve(d, q, k) if away else melt(d, q, k))
        return d + self.bump(p) if self.bump else d

    def owners(self, p, bones, soft):
        """Wagi: im bliżej powierzchni bryły danej kości, tym więcej ma do powiedzenia."""
        p = np.asarray(p, np.float32)
        near = np.full((len(p), len(bones)), 9.0, np.float32)
        for b, f, _, away in self.steps:
            if not away:
                near[:, bones.index(b)] = np.minimum(near[:, bones.index(b)], f(p))
        w = np.exp(-(near - near.min(1, keepdims=True)) / soft)
        w[w < .03] = 0
        return w / w.sum(1, keepdims=True)


def skin(f, lo, hi, h):
    """Siatka powierzchni f = 0: w każdej kratce, przez którą przechodzi, jeden wierzchołek."""
    ax = [np.arange(a, b + h, h, dtype=np.float32) for a, b in zip(lo, hi)]
    n = tuple(len(a) for a in ax)
    V = np.empty(n, np.float32)
    for i in range(0, n[0], 16):
        g = np.stack(np.meshgrid(ax[0][i:i + 16], ax[1], ax[2], indexing="ij"), -1)
        V[i:i + 16] = f(g.reshape(-1, 3)).reshape(g.shape[:3])
    inside = V < 0
    total, count = np.zeros((*n, 3), np.float32), np.zeros(n, np.int16)
    quads = []
    for d in range(3):
        a, b = [slice(None)] * 3, [slice(None)] * 3
        a[d], b[d] = slice(0, -1), slice(1, None)
        i = np.argwhere(inside[tuple(a)] != inside[tuple(b)])
        j = i.copy()
        j[:, d] += 1
        va, vb = V[tuple(i.T)], V[tuple(j.T)]
        p = i.astype(np.float32)
        p[:, d] += va / (va - vb)
        e, g = (d + 1) % 3, (d + 2) % 3
        ring = []
        for de, dg in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
            c = i.copy()
            c[:, e] += de
            c[:, g] += dg
            np.add.at(total, tuple(c.T), p)
            np.add.at(count, tuple(c.T), 1)
            ring.append(np.ravel_multi_index(c.T, n))
        q = np.stack(ring, 1)
        q[va > 0] = q[va > 0][:, ::-1]
        quads.append(q)
    quads = np.concatenate(quads)
    used, back = np.unique(quads, return_inverse=True)
    v = total.reshape(-1, 3)[used] / count.reshape(-1)[used][:, None] * h + np.array(lo, np.float32)
    return v, back.reshape(-1, 4)


def slim(v, faces, goals, region):
    """Upraszcza siatkę osobno w każdej okolicy. goals: ile trójkątów zostaje, region(v): numer okolicy."""
    me = bpy.data.meshes.new("body")
    me.from_pydata(v.tolist(), [], faces.tolist())
    me.validate()
    ob = bpy.data.objects.new("body", me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    m = ob.modifiers.new("t", "TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier="t")
    for k, goal in enumerate(goals):
        me = ob.data
        part = region(verts(me))
        f = np.array([p.vertices[:] for p in me.polygons])
        ours = int((part[f] == k).all(1).sum())
        g = ob.vertex_groups.new(name="_cut")
        g.add([int(i) for i in np.nonzero(part == k)[0]], 1.0, "REPLACE")
        m = ob.modifiers.new("d", "DECIMATE")
        m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = "_cut", 1.0, True
        m.ratio = max(.001, 1 - max(0, ours - goal) / len(f))
        bpy.ops.object.modifier_apply(modifier="d")
        ob.vertex_groups.remove(ob.vertex_groups["_cut"])
    return ob


def verts(me):
    v = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", v)
    return v.reshape(-1, 3)


def spike(points, radii, n=5):
    """Ząb, kieł, pazur albo żebro: ostra rurka z kilku pierścieni. Zwraca wierzchołki i ściany."""
    P, v, f = [np.array(p, float) for p in points], [], []
    for i, (p, r) in enumerate(zip(P, radii)):
        d = unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)])
        s = unit(np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)))
        t = np.cross(d, s)
        for j in range(n):
            g = 2 * math.pi * j / n
            v.append(p + r * (s * math.cos(g) + t * math.sin(g)))
    for i in range(len(P) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f += [[a, b, b + n], [a, b + n, a + n]]
    f += [[(len(P) - 1) * n + j for j in (0, k, k + 1)] for k in range(1, n - 1)]
    return np.array(v), f


def bead(c, r, n=8, m=5):
    """Gałka oczna."""
    v, f = [], []
    for i in range(m + 1):
        a = math.pi * i / m
        for j in range(n):
            b = 2 * math.pi * j / n
            v.append(np.array(c) + r * np.array([math.sin(a) * math.cos(b), -math.cos(a), math.sin(a) * math.sin(b)]))
    for i in range(m):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            f += [[a, b + n, b], [a, a + n, b + n]]
    return np.array(v), f


class Model:
    """Siatka z wagami, uv i numerem materiału na każdej ścianie, gotowa do malowania."""

    def __init__(self, clay, bones, box, h, goals, region, soft=.03):
        v, q = skin(clay, *box, h)
        self.body = slim(v, q, goals, region)
        me = self.body.data
        self.v = verts(me)
        self.f = [list(p.vertices) for p in me.polygons]
        self.w = self.smooth(clay.owners(self.v, bones, soft), 3)
        self.clay, self.bones, self.region = clay, bones, region
        self.kind = [0] * len(self.f)
        bpy.data.objects.remove(self.body, do_unlink=True)

    def smooth(self, w, turns):
        a = np.array(self.f)
        e = np.concatenate([a[:, [0, 1]], a[:, [1, 2]], a[:, [2, 0]]])
        e = np.concatenate([e, e[:, ::-1]])
        n = np.bincount(e[:, 0], minlength=len(self.v))[:, None]
        for _ in range(turns):
            s = np.zeros_like(w)
            np.add.at(s, e[:, 0], w[e[:, 1]])
            w = w * .5 + s / np.maximum(n, 1) * .5
        return w

    def stick(self, shape, bone, kind):
        """Dokłada twardy element przypięty do jednej kości albo z własnymi wagami."""
        v, f = shape
        k = len(self.v)
        w = np.zeros((len(v), len(self.bones)), np.float32)
        w[:, self.bones.index(bone)] = 1
        self.v, self.w = np.concatenate([self.v, v.astype(np.float32)]), np.concatenate([self.w, w])
        self.f += [[a + k for a in t] for t in f]
        self.kind += [kind] * len(f)

    def build(self, name, dense=lambda c, kind: 1.0, limbs=False):
        """Obiekt Blendera z rozłożoną teksturą. dense(środki ścian, rodzaje): ile razy więcej tekseli dostaje dana ściana.

        limbs: potwór może stracić rękę albo nogę, więc w atlasie zostaje miejsce na ranę."""
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v.tolist(), [], self.f)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        for i, b in enumerate(self.bones):
            j = np.nonzero(self.w[:, i] > .01)[0]
            if len(j):
                g = ob.vertex_groups.new(name=b)
                for q in j:
                    g.add([int(q)], float(self.w[q, i]), "REPLACE")
        figure.finished(ob)
        me.uv_layers.new(name="UVMap")
        me.shade_smooth()
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.004, area_weight=.6)
        bpy.ops.object.mode_set(mode="OBJECT")
        uv = np.zeros(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 3, 2)
        # wyspy: ściany połączone wspólną krawędzią w uv; każda dostaje jedną gęstość
        key = {}
        parent = list(range(len(uv)))

        def root(i):
            while parent[i] != i:
                parent[i] = parent[parent[i]]
                i = parent[i]
            return i
        for i, t in enumerate(uv):
            for c in range(3):
                e = tuple(sorted((tuple(np.round(t[c], 5)), tuple(np.round(t[(c + 1) % 3], 5)))))
                if e in key:
                    parent[root(i)] = root(key[e])
                key[e] = i
        isle = np.array([root(i) for i in range(len(uv))])
        want = dense(self.v[np.array(self.f)].mean(1), np.array(self.kind))
        for n in np.unique(isle):
            m = isle == n
            uv[m] = (uv[m] - uv[m].reshape(-1, 2).mean(0)) * float(np.mean(want[m])) + uv[m].reshape(-1, 2).mean(0)
        me.uv_layers.active.data.foreach_set("uv", uv.ravel())
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method="FRACTION", margin=.003)
        bpy.ops.object.mode_set(mode="OBJECT")
        if limbs:
            uv = np.zeros(len(me.loops) * 2)
            me.uv_layers.active.data.foreach_get("uv", uv)
            uv[1::2] *= ROOM
            me.uv_layers.active.data.foreach_set("uv", uv)
        return ob

    def paint(self, ob, color, path):
        """color(położenie, normalna, rodzaj, szum) zwraca kolor. Cień w fałdach bierze się z kształtu, a na końcu zostaje 15 bitów jak na PlayStation."""
        from PIL import Image
        me = ob.data
        n = figure.ATLAS
        kind = np.zeros(len(me.vertices))
        for t, k in zip(me.polygons, self.kind):
            kind[list(t.vertices)] = k / 10
        pos, nor, kinds = figure.rasterize(me, kind)
        on = np.abs(nor).sum(-1) > 0
        P, N, K = pos[on], nor[on], np.round(kinds[on] * 10).astype(int)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
        shade = np.ones(len(P), np.float32)
        for d, k in ((.015, .30), (.04, .30), (.10, .28)):
            shade *= 1 - k * np.clip(1 - self.clay(P + N * d) / d, 0, 1)
        shade = np.where(K == 0, shade, .5 + .5 * shade)
        c = np.clip(color(P, N, K), 0, 1) * (shade * (.90 + .14 * N[:, 2]))[:, None]
        out = np.zeros((n, n, 3), np.float32)
        out[on] = c
        save(out, on, path)
        print("  tekstura zajęta w %d%%" % (100 * on.mean()), flush=True)


def save(out, full, path):
    """Rozlewa kolor poza wyspy, dokłada wygląd rany i zostawia 15 bitów jak na PlayStation."""
    from PIL import Image
    n, room, full = len(out), not full[:WOUND, :WOUND].any(), full.copy()
    for _ in range(4):
        total, count = np.zeros_like(out), np.zeros((n, n), np.float32)
        for ax, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            g = np.roll(full, by, ax)
            total += np.roll(out, by, ax) * g[..., None]
            count += g
        new = ~full & (count > 0)
        out[new], full = total[new] / count[new][:, None], full | new
    if room:
        raw = figure.stump((0., 0., 0.), (0., 0., 1.), 1, 0, 1).tex.convert("RGB").resize((WOUND, WOUND), Image.BILINEAR)
        out[:WOUND, :WOUND] = np.asarray(raw, np.float32) / 255
    Image.fromarray((np.round(np.clip(out, 0, 1) * 31) / 31 * 255).astype(np.uint8)).convert("RGBA").save(path)


def severed(ob, bones, cuts=(("arm", "fore", .52), ("thigh", "shin", .70))):
    """Odcina ręce i nogi do osobnych siatek. Zwraca je razem z kikutami, które gra pokazuje dopiero po stracie kończyny.

    bones: kość: (rodzic, początek, koniec), cuts: kość, następna kość i w którym miejscu między nimi wypada cięcie."""
    out = []
    side = {i: g.name for i, g in enumerate(ob.vertex_groups)}
    for s in (".L", ".R"):
        for name, after, t in cuts:
            p, q = (np.array(bones[b + s][1], float) for b in (name, after))
            at, d, v = p + (q - p) * t, unit(q - p), verts(ob.data).astype(float)
            ours = np.array([sum(g.weight for g in w.groups if side[g.group] in (name + s, after + s)) > .5 for w in ob.data.vertices])
            r = v - at
            wide = np.linalg.norm(r - np.outer(r @ d, d), axis=1)[ours & (np.abs(r @ d) < .035)]
            cap = figure.stump(at, d, float(np.quantile(wide, .5)), 0, 1)
            me = bpy.data.meshes.new("stump")
            me.from_pydata(cap.v.tolist(), [], cap.faces)
            uv = np.concatenate([cap.uvs[f] for f in cap.fuv]) * (WOUND - 4) + 2
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.stack([uv[:, 0], figure.ATLAS - WOUND + uv[:, 1]], 1).ravel() / figure.ATLAS)
            me.shade_smooth()
            stump = bpy.data.objects.new("stump_" + (name + s).replace(".", "_"), me)
            bpy.context.scene.collection.objects.link(stump)
            stump.vertex_groups.new(name=name + s).add(list(range(len(cap.v))), 1.0, "REPLACE")
            out += [figure.sever(ob, tuple(at), tuple(d), name + s), stump]
    return out


def spots(p, size, seed, level, soft=.12):
    """Plamy: 0 poza nimi, 1 w środku. Większy level, tym mniej plam."""
    n = lumps(p, size, seed) * .6 + lumps(p, size * .37, seed + 1) * .3 + lumps(p, size * .13, seed + 2) * .18
    return np.clip((n - level) / soft, 0, 1)


def veins(p, size, seed, width=.05):
    """Cienkie żyły tam, gdzie szum przechodzi przez zero."""
    n = lumps(p + .012 * np.stack([lumps(p, size * .4, seed + i) for i in (3, 4, 5)], -1), size, seed)
    return np.clip(1 - np.abs(n) / width, 0, 1)


def mix(c, d, k):
    return c * (1 - k[..., None]) + np.array(d, np.float32) * k[..., None]
