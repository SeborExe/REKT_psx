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


# ------------------------------------------------------------------- broń ---
TILT = math.radians(46)  # broń długa i nóż leżą w dłoni skośnie, bo pięść obejmuje kolbę, a nie wskazuje celu
AHEAD, OVER = np.array([0, -math.sin(TILT), -math.cos(TILT)]), np.array([0, -math.cos(TILT), math.sin(TILT)])
PALM = np.array([0, .004, -.062])  # środek pięści względem nadgarstka
HINGE = .088                       # od pięści do zawiasu, wzdłuż lufy
LEVEL = (np.array([0, 0, -1.]), np.array([0, -1., 0]))  # rewolwer leży w dłoni prosto: lufa przedłuża przedramię
HEFT = (np.array([0, -.94, -.342]), np.array([0, .342, -.94]))  # siekiera: trzonek w poprzek pięści, ostrze od strony kostek, czyli przy opuszczonej ręce w dół
def stock(tilt, roll):
    """Szyjka kolby w prawej pięści: im mniejszy tilt, tym prostszy nadgarstek, a roll obraca dłoń na szyjce, żeby łokieć mógł odejść w bok."""
    (c, s), (cr, sr) = ((math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (tilt, roll))
    return np.array([0, -s, -c]), np.array([0, -c, s]) * cr + np.array([sr, 0, 0])


STOCK = stock(26, 18)
PINCH = np.array([-.044, -.008, -.150])  # między palcami lewej dłoni, licząc od nadgarstka: stąd wystaje trzymany nabój
BOTTLE = .165  # od środka dłoni do ust butelki
CRANE, DRUM = (.060, .036, .012), (.060, .063, 0)  # zawias i oś bębna w rewolwerze: do przodu, w górę, w lewo


class Lathe:
    """Skleja bryły o przekroju elipsy, opisane w układzie broni: (do przodu, w górę, w lewo) od środka pięści."""

    def __init__(self, hand, im, axes=None, origin=PALM):
        self.o, self.im = np.array(hand) + origin, im
        self.f, self.u = axes or (AHEAD, OVER)
        self.s = np.cross(self.u, self.f)
        self.s *= math.copysign(1, self.s[0])
        self.v, self.faces, self.uv = [], [], []

    def at(self, f, u, s):
        return self.o + self.f * f + self.u * u + self.s * s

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

    def plate(self, outline, box):
        """Klinga: płaski kształt [(do przodu, w górę, pół grubości)], im cieńszy brzeg, tym ostrzejszy."""
        k, n, (w, h) = len(self.v), len(outline), self.im.size
        q = np.array(outline, float)
        lo, hi = q[:, :2].min(0), q[:, :2].max(0)
        for s in (1, -1):
            for f, u, t in outline:
                a, b = (np.array([f, u]) - lo) / (hi - lo)
                self.v.append(self.at(f, u, s * t))
                self.uv.append(((box[0] + .5 + (box[2] - box[0] - 1) * a) / w, 1 - (box[1] + .5 + (box[3] - box[1] - 1) * (1 - b)) / h))
        ccw = np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) > 0
        one, two = [k + i for i in range(n)], [k + n + i for i in range(n)]
        self.faces += [one[::-1] if ccw else one, two if ccw else two[::-1]]
        for i in range(n):
            j = (i + 1) % n
            q = [k + i, k + j, k + n + j, k + n + i]
            self.faces.append(q if ccw else q[::-1])

    def part(self, w):
        W = np.zeros((len(self.v), len(w)), np.float32)
        W[:, w.index("wrist.R")] = 1
        return human.Part(np.array(self.v), self.faces, self.faces, np.array(self.uv), W, self.im)


def whisky():
    """Malowana butelka: bursztynowe szkło, korek i etykieta."""
    im = np.zeros((48, 48, 3))
    y, x = np.mgrid[0:48, 0:48]
    im[:] = np.array([112, 58, 16]) * (.55 + .9 * np.exp(-((y - 12) / 7.0) ** 2))[..., None]  # bursztyn za szkłem
    im[:, :9] *= .55
    im[:, 40:] = np.array([40, 34, 26]) * (.7 + .5 * np.exp(-((y[:, 40:] - 12) / 7.0) ** 2))[..., None]
    paper = (x > 11) & (x < 26) & (y > 3) & (y < 40)
    im[paper] = np.array([188, 172, 132]) * .82
    im[paper & (y % 7 < 2) & (x > 13) & (x < 24)] = (62, 40, 28)
    return im


def bottle(left, w):
    """Butelka whisky w lewej ręce: szyjka wychodzi przy kciuku, więc przy piciu wskazuje usta."""
    b = Lathe(left, Image.fromarray(np.clip(whisky() + np.random.default_rng(8).normal(0, 3, (48, 48, 1)), 0, 255).astype(np.uint8)), (np.array([0, -1., 0]), np.array([0, 0, -1.])))
    flask(b)
    return b.part(w)


def flask(b):
    b.loft([(-.085, 0, 0, .030, .030), (-.080, 0, 0, .035, .035), (.030, 0, 0, .036, .036), (.060, 0, 0, .030, .030), (.085, 0, 0, .015, .015), (.150, 0, 0, .0125, .0125), (BOTTLE, 0, 0, .0145, .0145)], 10, (0, 0, 48, 48))


def remedy():
    """Malowana butelka z apteki: granatowe szkło, korek i biała etykieta z czerwonym krzyżem."""
    im = np.zeros((48, 64, 3))
    y, x = np.mgrid[0:48, 0:64]
    im[:] = np.array([26, 58, 128]) * (.50 + 1.0 * np.exp(-((y - 11) / 6.0) ** 2))[..., None]
    im[:, :6] *= .6
    im[:, 55:] = np.array([150, 108, 66]) * (.75 + .1 * ((x + y * 3) % 5 < 2))[:, 55:, None]  # korek
    paper = (x > 8) & (x < 34) & (y > 2) & (y < 46)
    im[paper] = (206, 200, 178)
    im[paper & ((x < 11) | (x > 31))] = (150, 26, 20)
    red = (abs(x - 17) < 3) & (abs(y - 24) < 9) | (abs(x - 17) < 5) & (abs(y - 24) < 4)
    im[red & paper] = (170, 22, 18)
    im[paper & (x > 23) & (x < 31) & (x % 3 < 1) & (abs(y - 24) < 16)] = (60, 48, 40)
    return im


def medicine(left, w):
    """Lekarstwo w lewej ręce: płaska butelka z apteki, trzymana tak samo jak whisky."""
    b = Lathe(left, Image.fromarray(np.clip(remedy() + np.random.default_rng(10).normal(0, 3, (48, 64, 1)), 0, 255).astype(np.uint8)), (np.array([0, -1., 0]), np.array([0, 0, -1.])))
    b.loft([(-.085, 0, 0, .022, .034), (-.080, 0, 0, .027, .040), (.044, 0, 0, .027, .040), (.060, 0, 0, .021, .030), (.072, 0, 0, .0135, .0135), (.112, 0, 0, .0130, .0130), (.114, 0, 0, .0165, .0165), (.124, 0, 0, .0165, .0165), (.125, 0, 0, .0110, .0110), (.146, 0, 0, .0125, .0125)], 12, (0, 0, 64, 48))
    return b.part(w)


def antidote(left, w):
    """Antidotum w lewej ręce: wąska fiolka z zielonym płynem, korkiem i żółtą etykietą."""
    im = np.zeros((48, 64, 3))
    y, x = np.mgrid[0:48, 0:64]
    im[:] = np.array([58, 132, 46]) * (.45 + 1.1 * np.exp(-((y - 11) / 6.0) ** 2))[..., None]
    im[:, 36:44] = np.array([120, 138, 112]) * (.5 + .9 * np.exp(-((y[:, 36:44] - 11) / 6.0) ** 2))[..., None]  # puste szkło nad płynem
    im[:, 52:] = np.array([150, 108, 66]) * (.75 + .1 * ((x + y * 3) % 5 < 2))[:, 52:, None]
    paper = (x > 11) & (x < 28)
    im[paper] = np.array([198, 172, 74]) * .92
    im[paper & (np.hypot(x - 19.5, (y - 24) * .5) < 3.2)] = (34, 24, 18)
    im[paper & (abs(abs(x - 19.5) - abs(y - 24) * .35) < .8) & (abs(y - 24) < 16)] = (34, 24, 18)
    b = Lathe(left, Image.fromarray(np.clip(im + np.random.default_rng(12).normal(0, 3, (48, 64, 1)), 0, 255).astype(np.uint8)), (np.array([0, -1., 0]), np.array([0, 0, -1.])))
    b.loft([(-.078, 0, 0, .010, .010), (-.072, 0, 0, .0185, .0185), (.080, 0, 0, .0185, .0185), (.094, 0, 0, .0125, .0125), (.112, 0, 0, .0120, .0120), (.114, 0, 0, .0150, .0150), (.124, 0, 0, .0150, .0150), (.126, 0, 0, .0105, .0105), (.146, 0, 0, .0120, .0120)], 10, (0, 0, 64, 48))
    return b.part(w)


def rucksack():
    """Malowany plecak: płótno, skórzana klapa z paskami i klamrami, a obok pasek i zrolowany koc."""
    rng = np.random.default_rng(21)
    im = np.zeros((96, 192, 3))
    y, x = np.mgrid[0:96, 0:192]
    im[:] = np.array([92, 88, 62]) * (.82 + .10 * ((x + y) % 2) + .10 * np.sin(x * .23 + 2 * np.sin(y * .11)))[..., None]  # płótno, kolumna po kolumnie dookoła
    body = x < 128
    edge = 40 + 4 * np.cos((x - 64) * .12)
    flap = body & (abs(x - 64) < 44) & (y < edge)
    im[flap] = (np.array([74, 44, 24]) * (.86 + .14 * np.sin(y * .35 + x * .09))[..., None])[flap]
    im[flap & (y > edge - 2)] = (38, 22, 12)
    im[body & (abs(abs(x - 64) - 44) < 1.2)] = (44, 40, 28)
    for c in (46, 82):  # paski z klamrami
        im[body & (abs(x - c) < 3.2) & (y > 8) & (y < 70)] = (50, 28, 15)
        im[body & (abs(x - c) < 4.6) & (abs(y - 50) < 5)] = (150, 128, 78)
        im[body & (abs(x - c) < 2.4) & (abs(y - 50) < 2.6)] = (50, 28, 15)
    im[body & (y > 58)] *= .86
    im[body & (y > 88)] *= .7
    im[:48, 128:160] = np.array([66, 38, 20])  # skórzany pasek z przeszyciem
    im[:48, 131] = im[:48, 156] = np.array([120, 90, 54])
    im[:48, 128:160] *= (.88 + .12 * np.sin(y[:48, 128:160] * .8))[..., None]
    r = slice(48, 96), slice(128, 192)  # koc
    im[r] = np.array([96, 34, 28]) * (.80 + .16 * np.sin(y[r] * .9))[..., None]
    im[r][:, 13:18] = im[r][:, 46:51] = (50, 28, 15)
    im[r][:, 28:31] = im[r][:, 34:36] = (150, 134, 96)
    return Image.fromarray(np.clip(im + rng.normal(0, 5, (96, 192, 1)), 0, 255).astype(np.uint8))


def backpack(skin, bones):
    """Plecak na plecach: sztywny worek z kocem, a szelki leżą na kurtce i ruszają się razem z nią. Zwraca część i środek dna worka."""
    from mathutils.bvhtree import BVHTree
    from mathutils.kdtree import KDTree
    im = rucksack()
    W, H = im.size
    limbs = [i for i, b in enumerate(bones) if fold(b).split(".")[0] in ("arm", "fore", "hand")]
    trunk = skin.w[:, limbs].sum(1) < .45
    tree = BVHTree.FromPolygons([tuple(p) for p in skin.v], [[int(i) for i in f] for f in skin.faces if all(trunk[i] for i in f)])
    near = KDTree(len(skin.v))
    for i, p in enumerate(skin.v):
        if trunk[i]:
            near.insert(tuple(p), i)
    near.balance()
    v, faces, uv, w = [], [], [], []
    stiff = np.zeros(len(bones), np.float32)
    stiff[bones.index("spine02")] = 1

    def put(p, u, t, weight=stiff):
        v.append(p); uv.append(((u + .5) / W, 1 - (t + .5) / H)); w.append(weight)
        return len(v) - 1

    def sack(cx, cy, rings, box, n=16):
        """rings: [(z, pół szerokości, pół głębokości, o ile dalej od pleców)]"""
        k = len(v)
        for j, (z, a, b, off) in enumerate(rings):
            for i in range(n + 1):
                g = 2 * math.pi * i / n - math.pi / 2  # zaczyna się od strony pleców, więc środek obrazka patrzy do tyłu
                c, s = math.cos(g), math.sin(g)
                q = lambda t: math.copysign(abs(t) ** .45, t)
                put((cx - a * q(c), cy + off + b * q(s), z), box[0] + (box[2] - box[0] - 1) * i / n, box[1] + (box[3] - box[1] - 1) * (rings[-1][0] - z) / (rings[-1][0] - rings[0][0]))
        for j in range(len(rings) - 1):
            for i in range(n):
                a = k + j * (n + 1) + i
                faces.append([a, a + n + 1, a + n + 2, a + 1])
        faces.append([k + i for i in range(n)]); faces.append([k + (len(rings) - 1) * (n + 1) + i for i in range(n)][::-1])
    back = .178
    sack(0, back + .068, [(1.060, .105, .050, -.012), (1.075, .128, .064, -.006), (1.17, .140, .074, 0), (1.30, .138, .070, -.002), (1.42, .126, .058, -.010), (1.455, .100, .040, -.022)], (0, 0, 128, 96))
    sack(0, back + .150, [(1.095, .070, .016, -.010), (1.11, .080, .026, 0), (1.20, .080, .026, -.002), (1.225, .066, .014, -.012)], (30, 52, 98, 96), 10)
    k, n, roll = len(v), 10, [(-.165, .030), (-.160, .043), (0, .047), (.160, .043), (.165, .030)]
    for x, r in roll:  # zrolowany koc na wierzchu
        for i in range(n + 1):
            g = 2 * math.pi * i / n
            put((x, back + .058 + r * math.cos(g), 1.492 + r * math.sin(g)), 128 + 63 * (x + .165) / .33, 48 + 47 * i / n)
    for j in range(len(roll) - 1):
        for i in range(n):
            a = k + j * (n + 1) + i
            faces.append([a, a + 1, a + n + 2, a + n + 1])
    faces.append([k + i for i in range(n)][::-1]); faces.append([k + (len(roll) - 1) * (n + 1) + i for i in range(n)])
    for side in (-1, 1):
        path = []
        for deg in range(28, 214, 12):  # z pleców przez ramię na pierś
            t, a = (deg - 28) / 185, math.radians(deg)
            path.append((Vector((side * (.092 + .030 * t), 0, 1.30)), Vector((0, math.cos(a), math.sin(a)))))
        for deg in range(48, 150, 14):  # i pod pachą z powrotem do dna plecaka
            a = math.radians(deg)
            path.append((Vector((0, 0, 1.165 - .055 * (deg - 48) / 98)), Vector((side * math.sin(a), -math.cos(a), 0))))
        pts = []
        for c, d in path:
            hit, normal, *_ = tree.ray_cast(c + d * .7, -d)
            if hit:
                pts.append((hit, d))
        for _ in range(2):  # wygładza drogę, a potem odsuwa ją od fałd kurtki
            pts = [pts[0]] + [((a[0] + b[0] * 2 + c[0]) / 4, b[1]) for a, b, c in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
        k = len(v)
        for i, (p, d) in enumerate(pts):
            way = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized()
            out = (d - way * d.dot(way)).normalized()
            across = way.cross(out)
            weight = skin.w[near.find(p)[1]]
            for s in (-1, 1):
                for up in (-.006, .011):
                    put(tuple(p + across * s * .0185 + out * up), 128 + 31 * (s + 1) / 2, 47 * ((i * .25) % 1), weight)
        for i in range(len(pts) - 1):
            a, b = k + 4 * i, k + 4 * i + 4
            for q in ((a + 1, a + 3, b + 3, b + 1), (a, a + 1, b + 1, b), (a + 3, a + 2, b + 2, b + 3)):
                faces.append(list(q))
    return human.Part(np.array([tuple(p) for p in v]), faces, faces, np.array(uv), np.array(w), im), (0, back + .068, 1.060)


def torch(skin, bones):
    """Wojskowa latarka kątowa przypięta klipsem do kurtki na prawej piersi. Światło rysuje gra, tu jest tylko obudowa i szkło."""
    from mathutils.bvhtree import BVHTree
    im = np.zeros((48, 96, 3))
    y, x = np.mgrid[0:48, 0:96]
    im[:] = np.array([64, 68, 48]) * (.62 + .75 * np.exp(-((y - 20) / 9.0) ** 2))[..., None]  # oliwkowa obudowa
    im[:, 4:9] *= .55
    im[:, 40:44] *= .6
    im[:, 48:72] = np.array([112, 112, 108]) * (.45 + .9 * np.exp(-((y[:, 48:72] - 18) / 8.0) ** 2))[..., None]  # metalowy kołnierz
    im[:, 72:] = np.array([236, 226, 190])
    paint = Image.fromarray(np.clip(im + np.random.default_rng(5).normal(0, 4, (48, 96, 1)), 0, 255).astype(np.uint8))
    tree = BVHTree.FromPolygons([tuple(p) for p in skin.v], [[int(i) for i in f] for f in skin.faces])
    hit = [tree.ray_cast(Vector((-.088, -.7, z)), Vector((0, 1, 0)))[0] for z in (1.24, 1.30, 1.36)]
    at = np.array([-.088, min(p.y for p in hit if p) - .017, 1.30])
    up, ahead = np.array([0, 0, 1.]), np.array([0, -1., 0])
    can = Lathe(at, paint, (up, ahead), 0)
    can.loft([(-.066, 0, 0, .0150, .0150), (-.062, 0, 0, .0180, .0180), (-.040, 0, 0, .0180, .0180), (-.038, 0, 0, .0165, .0165), (.034, 0, 0, .0165, .0165), (.050, 0, 0, .0120, .0120)], 10, (0, 0, 48, 48))
    can.loft([(-.030, -.014, 0, .004, .006), (.036, -.018, 0, .004, .006)], 4, (48, 0, 72, 48))  # klips
    head = Lathe(at, paint, (ahead, up), 0)
    head.loft([(-.016, .030, 0, .0150, .0150), (.010, .030, 0, .0170, .0170), (.022, .030, 0, .0235, .0235), (.036, .030, 0, .0245, .0245)], 12, (48, 0, 72, 48))
    head.loft([(.0362, .030, 0, .0205, .0205), (.0385, .030, 0, .0190, .0190)], 12, (72, 0, 96, 48))
    n = len(can.v)
    v, faces = np.array(can.v + head.v), can.faces + [[i + n for i in f] for f in head.faces]
    w = np.zeros((len(v), len(bones)), np.float32)
    w[:, bones.index("spine02")] = 1
    return human.Part(v, faces, faces, np.array(can.uv + head.uv), w, paint)


def molotov(at, w):
    """Koktajl Mołotowa w prawej ręce: ta sama butelka, a z szyjki zwisa nasączony bandaż."""
    im = np.zeros((48, 96, 3))
    im[:, :48] = whisky()
    y, x = np.mgrid[0:48, 0:48]
    im[:, 48:] = np.array([172, 160, 134]) * (.72 + .22 * np.sin(y * .9) * np.cos(x * .5) + .12 * (y % 5 < 2))[..., None]
    im[:, 48:60] *= np.array([.66, .52, .34])  # przy szyjce mokry od alkoholu
    im[:, 88:] *= .30                          # koniec już osmalony
    b = Lathe(at, Image.fromarray(np.clip(im + np.random.default_rng(9).normal(0, 4, (48, 96, 1)), 0, 255).astype(np.uint8)), (np.array([0, -1., 0]), np.array([0, 0, -1.])))
    flask(b)
    e = BOTTLE
    b.loft([(e - .030, 0, 0, .0175, .0175), (e - .012, 0, 0, .021, .019), (e + .004, 0, 0, .0165, .0165), (e + .022, .004, .002, .019, .010), (e + .044, .013, .006, .023, .007), (e + .064, .026, .005, .020, .006), (e + .078, .038, .001, .011, .004)], 8, (48, 0, 48, 48))
    return b.part(w)


def revolver_paint():
    """Oksydowana stal z jaśniejszą krawędzią, mosiądz i orzechowe okładki."""
    rng, im = np.random.default_rng(4), np.zeros((48, 48, 3))
    y, x = np.mgrid[0:48, 0:48]
    im[0:16] = np.array([50, 53, 62]) * (.62 + 1.0 * np.exp(-((y[0:16] - 4) / 3.0) ** 2))[..., None]
    im[16:24] = np.array([30, 31, 36]) * (.7 + .6 * ((x[16:24] // 4) % 2))[..., None]
    im[24:30] = np.array([176, 128, 56]) * (.7 + .5 * np.exp(-((y[24:30] - 26) / 1.4) ** 2))[..., None]
    im[30:] = np.array([104, 58, 30]) * (.72 + .22 * np.sin(y[30:] * 1.7 + 1.6 * np.sin(x[30:] * .2)) + .25 * ((x[30:] + y[30:]) % 4 == 0))[..., None]
    return Image.fromarray(np.clip(im + rng.normal(0, 3, (48, 48, 1)), 0, 255).astype(np.uint8))


def revolver(hand, left, w):
    """Rewolwer z bębnem odchylanym na lewą stronę. Zwraca szkielet, bęben, spłonki w bębnie i nabój w palcach lewej ręki."""
    im = revolver_paint()
    STEEL, DARK, BRASS, WOOD = (0, 0, 48, 16), (0, 16, 48, 24), (0, 24, 48, 30), (0, 30, 48, 48)
    b, d, r = (Lathe(hand, im, LEVEL) for _ in range(3))
    b.loft([(.088, .070, 0, .0120, .0105), (.10, .070, 0, .0105, .0100), (.245, .070, 0, .0095, .0090)], 8, STEEL)       # lufa
    b.loft([(.2452, .070, 0, .0055, .0055), (.2454, .070, 0, .002, .002)], 6, (0, 17, 4, 19))
    b.loft([(.090, .054, 0, .0075, .0070), (.165, .056, 0, .0060, .0055), (.172, .060, 0, .003, .003)], 6, DARK)          # osłona wyrzutnika
    b.loft([(.020, .090, 0, .0050, .0075), (.050, .092, 0, .0050, .0075), (.100, .088, 0, .0060, .0080)], 4, STEEL)      # mostek nad bębnem
    b.loft([(.012, .058, 0, .034, .0105), (.030, .060, 0, .036, .0125), (.0345, .060, 0, .035, .0120)], 6, STEEL)        # tarcza za bębnem
    b.loft([(.024, .030, 0, .0090, .0110), (.060, .034, 0, .0060, .0095), (.098, .040, 0, .0090, .0095)], 4, STEEL)      # dół szkieletu
    b.loft([(.0875, .066, 0, .028, .0100), (.100, .066, 0, .024, .0100)], 6, STEEL)
    b.loft([(.232, .080, 0, .004, .0025), (.243, .086, 0, .005, .0025)], 4, STEEL); b.loft([(.020, .097, 0, .003, .007), (.030, .098, 0, .003, .007)], 4, DARK)  # muszka i szczerbina
    b.loft([(.016, .078, 0, .006, .005), (.004, .096, 0, .005, .0045), (-.010, .104, 0, .0045, .006)], 4, DARK)          # kurek
    b.loft([(.070, .028, 0, .0025, .004), (.062, .004, 0, .0025, .004), (.036, -.004, 0, .0025, .004), (.018, .008, 0, .0025, .004)], 4, STEEL)  # kabłąk
    b.loft([(.046, .028, 0, .003, .003), (.040, .008, 0, .002, .0025)], 4, DARK)
    b.loft([(.026, .050, 0, .020, .0120), (.010, .022, 0, .021, .0150), (-.006, -.006, 0, .021, .0165), (-.020, -.036, 0, .023, .0170), (-.026, -.058, 0, .021, .0165)], 8, WOOD)  # rękojeść
    f, u, _ = DRUM
    d.loft([(f - .024, u, 0, .0205, .0205), (f - .004, u, 0, .0210, .0210), (f + .016, u, 0, .0195, .0195), (f + .026, u, 0, .0165, .0165)], 12, DARK)
    d.loft([(f + .026, u, 0, .005, .005), (f + .060, u, 0, .0035, .0035)], 6, STEEL)                                      # pręt wyrzutnika
    d.loft([(f + .018, u - .004, .004, .004, .006), (f + .018, CRANE[1], CRANE[2], .005, .004)], 4, STEEL)                # ramię, na którym się odchyla
    for i in range(6):
        g = 2 * math.pi * i / 6
        a, c = u + .0128 * math.cos(g), .0128 * math.sin(g)
        d.loft([(f - .0242, a, c, .0050, .0050), (f - .0243, a, c, .002, .002)], 6, (0, 18, 3, 21))                       # komory
        r.loft([(f - .0238, a, c, .0060, .0060), (f - .0262, a, c, .0060, .0060), (f - .0263, a, c, .002, .002)], 6, BRASS)
    n = Lathe(left, im, LEVEL, PINCH)
    for k in (0, 1):  # nabój w palcach i drugi, który czeka w dłoni
        n.loft([(-.010 - .012 * k, -.015 * k, .013 * k, .0062, .0062), (.020 - .012 * k, -.015 * k, .013 * k, .0060, .0060)], 6, BRASS)
        n.loft([(.020 - .012 * k, -.015 * k, .013 * k, .0054, .0054), (.029 - .012 * k, -.015 * k, .013 * k, .0040, .0040), (.034 - .012 * k, -.015 * k, .013 * k, .001, .001)], 6, DARK)
    return {"revolver": b.part(w), "revolver_drum": d.part(w), "revolver_brass": r.part(w), "revolver_round": n.part(w)}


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
    body, tubes = Lathe(hand, im, STOCK), Lathe(hand, im, STOCK)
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


def rifle(hand, left, w):
    """Strzelba myśliwska: jedna bardzo długa lufa, zamek z kurkiem z prawej strony i orzechowe łoże okute mosiądzem."""
    rng, im = np.random.default_rng(17), np.zeros((64, 64, 3))
    y, x = np.mgrid[0:64, 0:64]
    im[0:14] = np.array([44, 43, 45]) * (.55 + 1.1 * np.exp(-((y[0:14] - 3.5) / 2.2) ** 2))[..., None]
    im[14:26] = np.array([96, 94, 88]) * (.8 + .35 * (np.sin(x[14:26] * 1.3) * np.sin(y[14:26] * 1.5 + x[14:26] * .4) > .35))[..., None]  # rytowana blacha zamka
    im[26:32] = np.array([168, 126, 62]) * (.65 + .6 * np.exp(-((y[26:32] - 28) / 1.3) ** 2))[..., None]
    grain = np.sin(y * 1.7 + 2.6 * np.sin(x * .10 + .5) + rng.normal(0, .3, (64, 64))) * .5 + .5
    im[32:] = (np.array([70, 36, 20]) * (.66 + .55 * grain)[..., None] * (1.35 - (y - 32) / 32 * .6)[..., None])[32:]
    im = Image.fromarray(np.clip(im + rng.normal(0, 3, (64, 64, 1)), 0, 255).astype(np.uint8))
    IRON, PLATE, BRASS, WOOD = (0, 0, 64, 14), (0, 14, 64, 26), (0, 26, 64, 32), (0, 32, 64, 64)
    b = Lathe(hand, im, STOCK)
    b.loft([(.070, .010, 0, .025, .021), (.030, .008, 0, .024, .019), (.0, .002, 0, .021, .018), (-.055, -.016, 0, .022, .018), (-.12, -.030, 0, .033, .020), (-.22, -.044, 0, .048, .022), (-.335, -.060, 0, .062, .023)], 8, WOOD)
    b.loft([(-.333, -.060, 0, .063, .024), (-.345, -.061, 0, .060, .022)], 8, BRASS)                                      # stopka
    b.plate([(-.17, -.030, .0225), (-.20, -.018, .0232), (-.255, -.026, .0240), (-.275, -.046, .0240), (-.25, -.062, .0236), (-.19, -.052, .0228)], IRON)  # ciemna wstawka na kolbie
    b.loft([(.065, .008, 0, .026, .022), (.20, .004, 0, .021, .020), (.40, .008, 0, .016, .016), (.545, .013, 0, .013, .0135)], 8, WOOD)
    b.loft([(.543, .013, 0, .0145, .0148), (.560, .014, 0, .0135, .0140)], 8, BRASS)
    b.loft([(.072, .034, 0, .0170, .0165), (.16, .034, 0, .0155, .0150), (.24, .034, 0, .0130, .0130), (.60, .034, 0, .0112, .0112), (.930, .034, 0, .0100, .0100)], 8, IRON)  # lufa
    b.loft([(.9302, .034, 0, .0062, .0062), (.9304, .034, 0, .002, .002)], 6, (0, 11, 4, 14))
    b.loft([(.40, .0135, 0, .0042, .0042), (.905, .0165, 0, .0042, .0042)], 6, (0, 48, 64, 64))                           # wycior
    for f in (.63, .76, .885):
        b.loft([(f, .017, 0, .0080, .0075), (f + .030, .017, 0, .0080, .0075)], 6, BRASS)
    b.plate([(.150, .024, .0238), (.120, .032, .0250), (.045, .030, .0250), (.000, .014, .0215), (-.018, .000, .0205), (.030, -.004, .0236), (.120, .004, .0246)], PLATE)  # zamek
    b.loft([(.072, .020, -.027, .010, .005), (.066, .045, -.028, .007, .005), (.074, .066, -.027, .006, .005), (.094, .070, -.024, .006, .006), (.104, .060, -.020, .006, .006)], 5, PLATE)  # kurek
    b.loft([(.066, .066, -.028, .004, .005), (.048, .082, -.028, .003, .005)], 4, PLATE); b.loft([(.108, .044, -.016, .006, .006), (.108, .056, -.019, .005, .005)], 5, BRASS)
    b.loft([(.100, -.014, 0, .003, .007), (.076, -.022, 0, .003, .007), (.066, -.046, 0, .003, .006), (.034, -.052, 0, .003, .006), (.012, -.040, 0, .003, .006), (-.012, -.046, 0, .003, .005), (-.030, -.034, 0, .003, .005)], 4, BRASS)  # kabłąk
    b.loft([(.048, -.012, 0, .004, .003), (.040, -.036, 0, .003, .003)], 4, IRON)
    b.loft([(.215, .050, 0, .005, .007), (.228, .049, 0, .005, .007)], 4, IRON); b.loft([(.905, .046, 0, .006, .002), (.917, .045, 0, .005, .002)], 4, BRASS)
    n = Lathe(left, im, LEVEL, PINCH)
    for k in (0, 1):
        n.loft([(-.016 - .010 * k, -.019 * k, .016 * k, .0088, .0088), (.034 - .010 * k, -.019 * k, .016 * k, .0082, .0082)], 6, BRASS)
        n.loft([(.034 - .010 * k, -.019 * k, .016 * k, .0072, .0072), (.052 - .010 * k, -.019 * k, .016 * k, .0050, .0050), (.058 - .010 * k, -.019 * k, .016 * k, .001, .001)], 6, IRON)
    return {"rifle": b.part(w), "rifle_round": n.part(w)}


def axe(hand, w):
    """Siekiera: krótki jesionowy trzonek i kuta głowica z wytartym do jasnej stali ostrzem."""
    rng, im = np.random.default_rng(33), np.zeros((48, 64, 3))
    y, x = np.mgrid[0:48, 0:64]
    im[0:24] = np.array([74, 72, 74]) * (.85 + .25 * np.sin(x[0:24] * .7 + 3 * np.sin(y[0:24] * .5)))[..., None]
    edge = np.clip((7 - y[0:24]) / 2.0, 0, 1)[..., None]
    im[0:24] = im[0:24] * (1 - edge) + np.array([188, 190, 192]) * edge
    rust = np.sin(x * .31 + 1.2 * np.sin(y * .5)) + np.sin(y * .7 + x * .13 + 2) > 1.05
    im[0:24] = np.where((rust & (y > 6))[0:24][..., None], np.array([92, 48, 28]), im[0:24])
    im[24:] = np.array([140, 98, 58]) * (.70 + .30 * np.sin(y[24:] * 1.5 + 1.3 * np.sin(x[24:] * .16)))[..., None]
    im[24:, :14] *= .55  # dół trzonka ściemniał od rąk
    k = Lathe(hand, Image.fromarray(np.clip(im + rng.normal(0, 4, (48, 64, 1)), 0, 255).astype(np.uint8)), (HEFT[0], -HEFT[1]))
    WOOD = (0, 24, 64, 48)
    k.loft([(-0.165, 0.016, 0, 0.023, 0.015), (-0.145, 0.012, 0, 0.021, 0.014), (-0.09, 0.002, 0, 0.0165, 0.0125), (0.02, -0.002, 0, 0.0165, 0.0125), (0.16, 0.004, 0, 0.017, 0.0125), (0.3, 0, 0, 0.0175, 0.012), (0.405, -0.002, 0, 0.0185, 0.0105)], 8, WOOD)
    k.plate([(0.306, -0.066, 0.009), (0.268, -0.112, 0.001), (0.318, -0.126, 0.001), (0.38, -0.128, 0.001), (0.428, -0.118, 0.001), (0.4, -0.07, 0.009), (0.392, -0.022, 0.0165), (0.392, 0.03, 0.0175), (0.372, 0.036, 0.018), (0.312, 0.034, 0.018), (0.318, -0.02, 0.017)], (0, 24, 64, 0))
    return k.part(w)
