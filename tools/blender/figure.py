"""Z uproszczonego modelu ze scan.py robi postać do gry: ustawia ją w pozie spoczynkowej, zwija kości do kilkunastu
i maluje jedną teksturę 512x512 z zapieczonym cieniem, brudem i krwią.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree
from PIL import Image

import human

ATLAS = 512
# kość w grze -> początki nazw kości MakeHuman; kolejność ma znaczenie
FOLD = [("hand", ("wrist", "metacarpal", "finger")), ("fore", ("lowerarm",)), ("arm", ("upperarm",)), ("foot", ("foot", "toe")), ("shin", ("lowerleg",)),
        ("thigh", ("upperleg",)), ("hips", ("root", "pelvis", "spine05")), ("spine", ("spine04", "spine03")), ("chest", ("spine", "clavicle", "shoulder", "breast")),
        ("neck", ("neck",)), ("head", ("",))]
PARENT = {"hips": None, "spine": "hips", "chest": "spine", "neck": "chest", "head": "neck", "arm": "chest", "fore": "arm", "hand": "fore", "thigh": "hips", "shin": "thigh", "foot": "shin"}


def fold(bone):
    side = bone[-2:] if bone[-2:] in (".L", ".R") else ""
    for name, starts in FOLD:
        if bone.startswith(starts):
            return name + (side if name in ("hand", "fore", "arm", "foot", "shin", "thigh") else "")


# ------------------------------------------------------------- poza spoczynkowa ---
def between(a, b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())


def rot(axis, deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, Vector(axis)))


def rest_pose(h, curl):
    """Opuszcza ręce, prostuje nogi i zgina palce. Zwraca macierze (obrót, przesunięcie) dla każdej kości MakeHuman."""
    J = {k: (np.array(a), np.array(b)) for k, (a, b) in h.joint.items()}
    world = {}  # docelowy obrót kości w osiach świata, jeśli nie dziedziczy po rodzicu
    for s, x in ((".L", 1), (".R", -1)):
        sh, el, wr = J["upperarm01" + s][0], J["lowerarm01" + s][0], J["wrist" + s][0]
        world["clavicle" + s] = rot((0, 1, 0), 7 * x)
        world["upperarm01" + s] = between(el - sh, (.10 * x, .02, -.98))
        world["lowerarm01" + s] = between(wr - el, (.07 * x, -.10, -.98))
        tip = J["finger3-1" + s][0]
        world["wrist" + s] = between(tip - wr, (.02 * x, -.03, -1))
        hip, kn, an = J["upperleg01" + s][0], J["lowerleg01" + s][0], J["foot" + s][0]
        world["upperleg01" + s] = between(kn - hip, (.045 * x, -.02, -1))
        world["lowerleg01" + s] = between(an - kn, (.02 * x, .06, -1))
        toe = J["foot" + s][1] - an
        world["foot" + s] = rot((0, 0, 1), math.degrees(math.atan2(toe[0], -toe[1])) * -1 + 7 * x)
    R, T = {}, {}

    def get(b):
        if b in R:
            return
        p = h.parent[b]
        if p:
            get(p)
        pr, pt = (R[p], T[p]) if p else (np.eye(3), np.zeros(3))
        r = world.get(b)
        if r is None:
            r = pr
            s, x = b[-2:], 1 if b.endswith(".L") else -1
            if b.startswith("finger"):
                f, k = int(b[6]), int(b[8])
                a, e = J[b]
                if f == 1:  # kciuk zamyka się w stronę palców
                    ax, ang = np.cross(e - a, J["finger3-2" + s][0] - a), (6, 12, 16)[k - 1] * curl[s][0]
                else:
                    ax, ang = (J["finger5-1" + s][0] - J["finger2-1" + s][0]) * x, (32, 38, 26)[k - 1] * curl[s][1 if f == 2 else 2]
                r = pr @ rot(ax / np.linalg.norm(ax), ang)
        a = J[b][0]
        R[b], T[b] = r, pr @ a + pt - r @ a
    for b in h.bones:
        get(b)
    return R, T


def posed(part, h, R, T):
    M = np.stack([R[b] for b in h.bones])
    t = np.stack([T[b] for b in h.bones])
    part.v = np.einsum("nb,bij,nj->ni", part.w, M, part.v) + part.w @ t
    return part


# ------------------------------------------------------------------- atlas ---
class Atlas:
    def __init__(self):
        self.im = np.zeros((ATLAS, ATLAS, 4), np.float32)
        self.jobs = []

    def add(self, part, density):
        """density: ile tekseli atlasu na cały bok źródłowej tekstury."""
        uv = np.concatenate([part.uvs[f] for f in part.fuv])
        lo, hi = uv.min(0), uv.max(0)
        part.at = [None] * len(part.faces)
        w, h = (max(3, math.ceil((hi[i] - lo[i]) * density)) for i in (0, 1))
        self.jobs.append([h + 4, w + 4, lo, hi, part, part.tex.convert("RGBA")])

    def pack(self):
        """Układa tekstury na półkach, od najwyższej. Zmniejsza wszystko, jeśli się nie mieszczą."""
        for turn in range(20):
            self.jobs.sort(key=lambda j: (-j[0], -j[1]))
            shelves, spots, y = [], [], 0
            for h, w, *_ in self.jobs:
                for s in shelves:
                    if s[1] + w <= ATLAS and h <= s[2]:
                        spots.append((s[1], s[0]))
                        s[1] += w
                        break
                else:
                    spots.append((0, y))
                    shelves.append([y, w, h])
                    y += h
            if y <= ATLAS:
                break
            for j in self.jobs:
                j[0], j[1] = max(6, int(j[0] * .95)), max(6, int(j[1] * .95))
        else:
            raise SystemExit("atlas za mały")
        for (h, w, lo, hi, part, im), (x, y) in zip(self.jobs, spots):
            iw, ih = w - 4, h - 4
            W, H = im.size
            box = (lo[0] * W, (1 - hi[1]) * H, max(hi[0] * W, lo[0] * W + 1), max((1 - lo[1]) * H, (1 - hi[1]) * H + 1))
            # margines dookoła wyspy bierze się z sąsiedztwa w źródle
            px, py = (box[2] - box[0]) / iw * 2, (box[3] - box[1]) / ih * 2
            big = (box[0] - px, box[1] - py, box[2] + px, box[3] + py)
            crop = lambda q: np.asarray(q.crop(tuple(int(round(v)) for v in big)).resize((w, h), Image.LANCZOS), np.float32) / 255
            a = crop(im)
            self.im[y:y + h, x:x + w] = a
            for i in range(len(part.faces)):
                u = (part.uvs[part.fuv[i]] - lo) / np.maximum(hi - lo, 1e-6)
                part.at[i] = np.stack([(x + 2 + u[:, 0] * iw) / ATLAS, 1 - (y + 2 + (1 - u[:, 1]) * ih) / ATLAS], 1)
        print("  atlas: wiersz %d z %d, zmniejszeń %d" % (y, ATLAS, turn), flush=True)


# ------------------------------------------------------------------- siatka ---
def mesh(part, h, name):
    """Obiekt Blendera z grupami kości i uv w atlasie."""
    keep = [i for i, u in enumerate(part.at) if u is not None]
    faces = [part.faces[i] for i in keep]
    used = np.unique(np.concatenate(faces))
    back = np.full(len(part.v), -1)
    back[used] = np.arange(len(used))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in part.v[used]], [], [[int(back[v]) for v in f] for f in faces])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([part.at[i] for i in keep]).astype(np.float32).ravel())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    names = [fold(b) for b in h.bones]
    for g in sorted(set(names)):
        w = part.w[used][:, [i for i, n in enumerate(names) if n == g]].sum(1)
        if w.max() > .01:
            vg = ob.vertex_groups.new(name=g)
            for i in np.nonzero(w > .01)[0]:
                vg.add([int(i)], float(w[i]), "REPLACE")
    me = ob.data
    me.shade_smooth()
    return ob


def finished(ob):
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.vertex_group_limit_total(limit=4)
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
    return ob


# ----------------------------------------------------------------- malowanie ---
def occlusion(me, rays=40):
    """Zasłonięcie nieba dla wierzchołków: ciemniej pod pachami, brodą i połami kurtki."""
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    dirs = []
    for i in range(rays):
        z, a = 1 - 2 * (i + .5) / rays, i * 2.39996
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    out = np.zeros(len(me.vertices))
    for v in me.vertices:
        hit = tot = 0
        for d in dirs:
            k = d.dot(v.normal)
            if k > .1:
                k *= 1.0 + .5 * d.z
                tot += k
                if tree.ray_cast(v.co + v.normal * .012, d, .35)[0]:
                    hit += k
        out[v.index] = 1 - hit / max(tot, 1e-6)
    return out


def rasterize(me, ao):
    """Położenie, normalna i zasłonięcie dla każdego teksela atlasu."""
    n = ATLAS
    pos, nor = (np.zeros((n, n, 3), np.float32) for _ in range(2))
    sky, mask = np.ones((n, n), np.float32), np.zeros((n, n), bool)
    uv = me.uv_layers.active.data
    for t in me.polygons:
        q = np.array([uv[l].uv[:] for l in t.loop_indices])
        p = np.stack([q[:, 0] * n, (1 - q[:, 1]) * n], 1)
        x0, y0 = np.maximum(np.floor(p.min(0) - 1.5), 0).astype(int)
        x1, y1 = np.minimum(np.ceil(p.max(0) + 1.5), n).astype(int)
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        a, b, c = p
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9 or not gx.size:
            continue
        v = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / d
        w = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / d
        inside = (v >= 0) & (w >= 0) & (v + w <= 1)
        slack = 2.0 / math.sqrt(abs(d))  # brzeg trochę poza trójkąt, żeby nie było szwów
        near = (v >= -slack) & (w >= -slack) & (v + w <= 1 + slack) & ~mask[y0:y1, x0:x1]
        co = np.array([me.vertices[i].co[:] for i in t.vertices])
        no = np.array([me.vertices[i].normal[:] for i in t.vertices])
        s = ao[list(t.vertices)]
        for m, final in ((near & ~inside, False), (inside, True)):
            if not m.any():
                continue
            W = np.stack([1 - v[m] - w[m], v[m], w[m]], 1)
            pos[y0:y1, x0:x1][m], nor[y0:y1, x0:x1][m] = W @ co, W @ no
            sky[y0:y1, x0:x1][m] = np.clip(W @ s, 0, 1)
            if final:
                mask[y0:y1, x0:x1][m] = True
    return pos, nor, sky


def cloud(pos, size, seed, octaves=3):
    """Szum przestrzenny liczony w położeniu na ciele, więc plamy nie rwą się na szwach."""
    n = ATLAS
    out = np.zeros((n, n), np.float32)
    ys, xs = np.nonzero(np.abs(pos).sum(-1) > 0)
    for y, x in zip(ys, xs):
        p = pos[y, x]
        out[y, x] = noise.fractal(Vector((p[0] / size + seed * 7.3, p[1] / size, p[2] / size)), 1.0, 2.0, octaves)
    return out * .5 + .5


def finish(atlas, me, look, path):
    """Cień z zasłonięcia, potem brud, krew i 15 bitów koloru jak na PlayStation."""
    pos, nor, sky = rasterize(me, occlusion(me))
    c, alpha = atlas.im[..., :3].copy(), atlas.im[..., 3]
    c *= (.42 + .58 * sky ** 1.2)[..., None] * (.92 + .12 * nor[..., 2:])
    look(c, pos, nor)
    a = (np.clip(c, 0, 1) * 255).astype(np.uint8)
    im = Image.fromarray((np.round(a / 255 * 31) / 31 * 255).astype(np.uint8))
    im.putalpha(Image.fromarray(np.where(alpha > .42, 255, 0).astype(np.uint8)))
    im.save(path)


# --------------------------------------------------------- odrywane ręce i nogi ---
def stump(at, d, r, bone, bones):
    """Kikut: poszarpane mięso z obu stron cięcia, kość w środku. Należy do kości gry trzymającej ranę."""
    n = 40
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    rad, rng = np.hypot(x, y), np.random.default_rng(4)
    speck = rng.random((n, n))
    im = np.array([92, 12, 12]) + (speck[..., None] - .5) * [70, 16, 14]
    im[rad > .80] = [150, 104, 70]                                  # tłuszcz pod skórą
    im[(rad > .72) & (speck > .5)] = [96, 10, 10]
    im[rad < .30] = [196, 178, 140]
    im[rad < .15] = [104, 30, 24]                                   # szpik
    im[(np.abs(np.sin(np.arctan2(y, x) * 5)) < .16) & (rad > .3) & (rad < .8)] = [48, 4, 6]
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
    side = np.cross(d, (0, 1, 0))
    side /= np.linalg.norm(side)
    other, v, uv, faces, seg = np.cross(d, side), [], [], [], 10
    rings = ((1.02, -.030), (.96, .012), (.62, .026), (.27, .016), (.22, .062))
    jag = rng.uniform(-.014, .014, (len(rings), seg))
    for j, (k, z) in enumerate(rings):
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append(np.array(at) + (side * math.cos(a) + other * math.sin(a)) * r * k + np.array(d) * (z + (jag[j, i] if j in (1, 2) else 0)))
            uv.append((.5 + .48 * min(k, 1) * math.cos(a), .5 + .48 * min(k, 1) * math.sin(a)))
    for j in range(len(rings) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            faces.append([j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i])
    faces.append([(len(rings) - 1) * seg + i for i in range(seg)])
    w = np.zeros((len(v), bones), np.float32)
    w[:, bone] = 1
    return human.Part(np.array(v), faces, faces, np.array(uv), w, im)


def sever(body, at, d, bone):
    """Przecina siatkę w poprzek kończyny i odkłada odciętą część do osobnego obiektu."""
    side, chain = bone[-2:], ("arm", "fore", "hand") if bone.startswith("arm") else ("thigh", "shin", "foot")
    ids = {body.vertex_groups[c + side].index for c in chain}
    bm = bmesh.new()
    bm.from_mesh(body.data)
    lay = bm.verts.layers.deform.active
    ours = lambda f: all(sum(w for g, w in v[lay].items() if g in ids) > .5 for v in f.verts)
    faces = [f for f in bm.faces if ours(f)]
    geom = list({v for f in faces for v in f.verts} | {e for f in faces for e in f.edges}) + faces
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=at, plane_no=d)
    cut = [f for f in bm.faces if (f.calc_center_median() - Vector(at)).dot(Vector(d)) > 0 and ours(f)]
    part = body.copy()
    part.data = body.data.copy()
    part.name = "cut_" + bone.replace(".", "_")
    bpy.context.scene.collection.objects.link(part)
    bm.faces.index_update()
    marks = {f.index for f in cut}
    other = bm.copy()
    other.faces.ensure_lookup_table()
    bmesh.ops.delete(other, geom=[f for f in other.faces if f.index not in marks], context="FACES")
    bmesh.ops.delete(bm, geom=cut, context="FACES")
    for q, me in ((bm, body.data), (other, part.data)):
        bmesh.ops.triangulate(q, faces=[f for f in q.faces if len(f.verts) > 3])
        q.to_mesh(me)
        q.free()
    return part


# ------------------------------------------------------------------ rewolwer ---
def revolver(hand, w):
    """Lufa w dół wzdłuż opuszczonej ręki, chwyt w dłoni. hand: położenie nadgarstka."""
    im = Image.new("RGB", (32, 32), (62, 64, 70))
    im.paste((34, 35, 40), (0, 10, 32, 20))
    im.paste((92, 52, 28), (0, 22, 32, 32))
    v, faces, uv, fuv = [], [], [], []

    def tube(a, b, r, n, row, flat=1.0):
        a, b = Vector(a), Vector(b)
        ax = (b - a).normalized()
        s = Vector((1, 0, 0))
        t = ax.cross(s).normalized()
        k = len(v)
        for e, p in enumerate((a, b)):
            for i in range(n):
                g = 2 * math.pi * (i + .5) / n
                v.append(np.array(p + s * math.cos(g) * r * flat + t * math.sin(g) * r)); uv.append(((i + .5) / n, 1 - (row + e * 6 + 1) / 32))
        for i in range(n):
            j = (i + 1) % n
            faces.append([k + i, k + j, k + n + j, k + n + i])
        faces.append([k + i for i in range(n)][::-1]); faces.append([k + n + i for i in range(n)])
        fuv.extend(faces[-n - 2:])
    x, y, z = hand
    y -= .035
    z -= .085
    tube((x, y - .028, z - .03), (x, y - .028, z - .215), .0095, 6, 1)          # lufa
    tube((x, y - .012, z - .06), (x, y - .012, z - .19), .006, 4, 11)
    tube((x, y - .020, z - .015), (x, y - .020, z - .065), .021, 8, 11)          # bęben
    tube((x, y - .018, z + .03), (x, y - .018, z - .07), .024, 4, 1, .45)        # szkielet
    tube((x, y + .005, z + .012), (x, y + .075, z + .035), .019, 6, 22, .75)     # chwyt
    tube((x, y - .043, z - .205), (x, y - .036, z - .212), .005, 4, 11)          # muszka
    tube((x, y + .0, z + .032), (x, y - .02, z + .045), .006, 4, 11)             # kurek
    W = np.zeros((len(v), len(w)), np.float32)
    W[:, w.index("wrist.R")] = 1
    return human.Part(np.array(v), faces, fuv, np.array(uv), W, im)


# ------------------------------------------------------- dwururka i nóż ---
TILT = math.radians(46)  # broń długa i nóż leżą w dłoni skośnie, bo pięść obejmuje kolbę, a nie wskazuje celu
AHEAD, OVER = np.array([0, -math.sin(TILT), -math.cos(TILT)]), np.array([0, -math.cos(TILT), math.sin(TILT)])
PALM = np.array([0, .004, -.062])  # środek pięści względem nadgarstka
HINGE = .088                       # od pięści do zawiasu, wzdłuż lufy


class Lathe:
    """Skleja bryły o przekroju elipsy, opisane w układzie broni: (do przodu, w górę, w lewo) od środka pięści."""

    def __init__(self, hand, im):
        self.o, self.im = np.array(hand) + PALM, im
        self.v, self.faces, self.uv = [], [], []

    def at(self, f, u, s):
        return self.o + AHEAD * f + OVER * u + np.array([s, 0, 0])

    def loft(self, rings, n, box, phase=.5):
        """rings: [(do przodu, w górę, w bok, pół wysokości, pół szerokości)], box: kawałek tekstury (u0, v0, u1, v1) w pikselach od góry."""
        k, (w, h) = len(self.v), self.im.size
        for j, (f, u, s, a, b) in enumerate(rings):
            for i in range(n + 1):
                g = 2 * math.pi * (i + phase) / n
                self.v.append(self.at(f, u + a * math.cos(g), s + b * math.sin(g)))
                t = j / (len(rings) - 1)
                self.uv.append(((box[0] + .5 + (box[2] - box[0] - 1) * t) / w, 1 - (box[1] + .5 + (box[3] - box[1] - 1) * (.5 - .5 * math.cos(g))) / h))
        for j in range(len(rings) - 1):
            for i in range(n):
                a, b = k + j * (n + 1) + i, k + (j + 1) * (n + 1) + i
                self.faces.append([a, a + 1, b + 1, b])
        self.faces.append([k + i for i in range(n)][::-1])
        self.faces.append([k + (len(rings) - 1) * (n + 1) + i for i in range(n)])

    def part(self, w):
        W = np.zeros((len(self.v), len(w)), np.float32)
        W[:, w.index("wrist.R")] = 1
        return human.Part(np.array(self.v), self.faces, self.faces, np.array(self.uv), W, self.im)


def gun_paint():
    """Tekstura dwururki: czarne lufy z odblaskiem, ciemna baskila i kolba z rudobrązowego drewna."""
    rng, im = np.random.default_rng(9), np.zeros((64, 64, 3))
    y, x = np.mgrid[0:64, 0:64]
    steel = lambda rows, c: np.array(c) * (.55 + .9 * np.exp(-((y - rows[0]) / (rows[1] - rows[0]) - .22) ** 2 / .012))[..., None]
    im[0:12] = steel((0, 12), (38, 40, 46))[0:12]
    im[12:26] = steel((12, 26), (58, 58, 62))[12:26]
    grain = np.sin(y * 1.9 + 2.2 * np.sin(x * .11) + rng.normal(0, .35, (64, 64))) * .5 + .5
    im[26:] = (np.array([84, 36, 20]) * (.72 + .5 * grain)[..., None] * (1.25 - (y - 26) / 38 * .55)[..., None])[26:]
    im[12:14, :] *= .7
    return Image.fromarray(np.clip(im + rng.normal(0, 3, (64, 64, 1)), 0, 255).astype(np.uint8))


def shotgun(hand, w):
    """Dwururka z kurkami na wierzchu. Zwraca kolbę z baskilą i osobno lufy, które łamią się na zawiasie."""
    im = gun_paint()
    body, tubes = Lathe(hand, im), Lathe(hand, im)
    BLACK, STEEL, WOOD = (0, 0, 64, 12), (0, 12, 64, 26), (0, 26, 64, 64)
    # kolba: szyjka w pięści, dalej coraz wyższa aż do stopki
    body.loft([(.050, .012, 0, .024, .019), (.0, .002, 0, .021, .018), (-.055, -.014, 0, .023, .018), (-.11, -.024, 0, .032, .020), (-.20, -.036, 0, .045, .022), (-.315, -.052, 0, .060, .023)], 8, WOOD)
    body.loft([(-.313, -.052, 0, .061, .024), (-.326, -.053, 0, .058, .022)], 8, BLACK)
    body.loft([(.035, .012, 0, .026, .024), (.060, .018, 0, .030, .028), (.100, .016, 0, .027, .028)], 8, STEEL)              # baskila
    for s in (-1, 1):
        body.loft([(.058, .030, .026 * s, .012, .006), (.045, .058, .026 * s, .008, .006), (.030, .068, .026 * s, .005, .006)], 4, STEEL)  # kurki
    body.loft([(.060, .046, 0, .005, .007), (.022, .042, 0, .004, .007)], 4, STEEL)                                          # dźwignia otwierania
    body.loft([(.068, -.012, 0, .004, .006), (.050, -.040, 0, .004, .006), (.020, -.044, 0, .004, .006), (-.004, -.022, 0, .004, .006)], 4, BLACK)  # kabłąk
    for f in (.030, .046):
        body.loft([(f, -.010, 0, .004, .004), (f - .006, -.032, 0, .003, .003)], 4, STEEL)
    for s in (-1, 1):
        tubes.loft([(.098, .027, .0145 * s, .0155, .0155), (.34, .027, .0140 * s, .0142, .0142), (.60, .027, .0135 * s, .0135, .0135)], 8, BLACK)
        tubes.loft([(.602, .027, .0135 * s, .0085, .0085), (.6021, .027, .0135 * s, .003, .003)], 6, (0, 9, 6, 12))
        tubes.loft([(.0975, .027, .0145 * s, .010, .010), (.0970, .027, .0145 * s, .003, .003)], 6, (0, 9, 6, 12))
    tubes.loft([(.11, .040, 0, .004, .005), (.592, .038, 0, .003, .004)], 4, STEEL)
    tubes.loft([(.586, .044, 0, .004, .004), (.594, .044, 0, .004, .004)], 4, STEEL)
    tubes.loft([(.112, .002, 0, .016, .022), (.20, .000, 0, .020, .024), (.29, .004, 0, .017, .021), (.325, .010, 0, .010, .014)], 8, WOOD)
    return body.part(w), tubes.part(w)


def pipe(hand, w):
    """Metalowa rura z odzysku: matowa stal z rdzą, gwint przy dłoniach i złączka na końcu."""
    rng, im = np.random.default_rng(21), np.zeros((48, 64, 3))
    y, x = np.mgrid[0:48, 0:64]
    shine = .88 + .80 * np.exp(-((y % 24) / 24 - .24) ** 2 / .014)
    rust = sum(np.sin(x * a + y * b + c) for a, b, c in rng.uniform([-.5, -.7, 0], [.5, .7, 6.3], (7, 3))) / 3.2 + x / 64 * .3 - .15
    im[:] = np.array([128, 132, 138]) * shine[..., None]
    im = np.where((rust > .62)[..., None], np.array([104, 58, 34]) * (.6 + .5 * shine)[..., None], im)
    im[24:] *= .72 + .30 * (x[24:] % 4 < 2)[..., None]
    k = Lathe(hand, Image.fromarray(np.clip(im + rng.normal(0, 5, (48, 64, 1)), 0, 255).astype(np.uint8)))
    PLAIN, THREAD = (0, 0, 64, 24), (0, 24, 64, 48)
    k.loft([(-.175, 0, 0, .0150, .0150), (-.135, 0, 0, .0150, .0150)], 8, THREAD)
    k.loft([(-.135, 0, 0, .0165, .0165), (.10, 0, 0, .0165, .0165), (.36, 0, 0, .0165, .0165), (.60, 0, 0, .0165, .0165)], 8, PLAIN)
    k.loft([(.595, 0, 0, .0220, .0220), (.602, 0, 0, .0245, .0245), (.652, 0, 0, .0245, .0245), (.660, 0, 0, .0220, .0220)], 8, THREAD)
    for f, d in ((.6605, .001), (-.1755, -.001)):  # otwory
        k.loft([(f, 0, 0, .0150 if d > 0 else .0110, .0150 if d > 0 else .0110), (f + d * .1, 0, 0, .003, .003)], 8, (0, 46, 2, 48))
    return k.part(w)


def knife(hand, w):
    """Nóż rybacki: prosta klinga z jasnym ostrzem, drewniana rękojeść w pięści."""
    im = Image.new("RGB", (32, 32), (138, 142, 148))
    im.paste((196, 200, 204), (0, 10, 32, 16))
    im.paste((78, 80, 84), (0, 0, 32, 4))
    im.paste((86, 50, 26), (0, 16, 32, 32))
    for i in range(18, 32, 4):
        im.paste((60, 33, 17), (0, i, 32, i + 1))
    k = Lathe(hand, im)
    k.loft([(-.062, 0, 0, .016, .011), (-.02, 0, 0, .013, .010), (.03, 0, 0, .013, .010), (.052, 0, 0, .016, .011)], 6, (0, 16, 32, 32))
    k.loft([(.052, 0, 0, .022, .010), (.060, 0, 0, .022, .010)], 4, (0, 0, 32, 4))
    k.loft([(.060, .001, 0, .017, .004), (.17, .002, 0, .018, .0035), (.215, .006, 0, .012, .003), (.245, .014, 0, .002, .001)], 4, (0, 0, 32, 16), 0)
    return k.part(w)
