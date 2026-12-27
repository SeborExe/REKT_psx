"""Niemy: wysoka, chuda postać w obdartej wełnianej sukience, z gołymi nogami. Z karku i piersi wyrosły jej dodatkowe ręce, które zasłaniają oczy i usta.

Kształt i kolor pochodzą z Meshy (tools/cache/meshy/niemy.glb, zdjęcie, potem image-to-3d), w pozie z rękami z dala od głowy.
Na twarz kładzie je dopiero animacja. Kości, wagi, rozcięte usta i rękę z piersi dokłada ten plik.
"""
import math
import os

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import characters as ch
import figure
from characters import LIE_BACK, LIE_FRONT, SKELETON, add, alive, merge, mir, motion
from scan import Statue
from sculpt import Clay, Model, ball, limb, lumps, mix, save, severed, slim, spike, verts

BONES = {"hips": (None, (0, .02, .99), (0, .02, 1.14)), "spine": ("hips", (0, .02, 1.14), (0, .03, 1.36)), "chest": ("spine", (0, .03, 1.36), (0, .03, 1.65)),
         "neck": ("chest", (0, .03, 1.65), (0, .0, 1.77)), "head": ("neck", (0, .0, 1.77), (0, -.02, 2.03))}
for s, x in ((".L", 1), (".R", -1)):
    BONES.update({"arm" + s: ("chest", (.205 * x, .04, 1.585), (.31 * x, .065, 1.17)), "fore" + s: ("arm" + s, (.31 * x, .065, 1.17), (.365 * x, .06, .66)), "hand" + s: ("fore" + s, (.365 * x, .06, .66), (.38 * x, .035, .46)),
                  "thigh" + s: ("hips", (.095 * x, .02, .96), (.115 * x, .0, .55)), "shin" + s: ("thigh" + s, (.115 * x, .0, .55), (.12 * x, .06, .09)), "foot" + s: ("shin" + s, (.12 * x, .06, .09), (.15 * x, -.15, .02))})
# para z karku sterczy w pozie spoczynkowej w górę i na boki, a ręka z piersi wprost przed siebie
EXTRA = {}
for s, x in ((".L", 1), (".R", -1)):
    EXTRA.update({"wing" + s: ("chest", (.10 * x, .10, 1.64), (.36 * x, .10, 2.10)), "wingfore" + s: ("wing" + s, (.36 * x, .10, 2.10), (.60 * x, .095, 2.44)), "winghand" + s: ("wingfore" + s, (.60 * x, .095, 2.44), (.72 * x, .09, 2.62))})
EXTRA.update({"mid": ("chest", (-.03, -.09, 1.42), (-.02, -.43, 1.40)), "midhand": ("mid", (-.02, -.43, 1.40), (-.01, -.60, 1.39)), "jaw": ("head", (0, -.005, 1.805), (0, -.13, 1.77))})
ALL = {**BONES, **EXTRA}


MOUTH = 1.799   # na tej wysokości rozchodzą się wargi
KNOB = np.array([.36, .10, 2.10])  # łokieć ręki z karku, od niego odrasta kopia, która sterczy z piersi


def shape():
    """Bryły w miejscach kości. Mówią tylko, która kość porusza danym kawałkiem skóry."""
    c = Clay()
    c.add("chest", ball((0, .03, 1.50), (.20, .15, .175)))
    c.add("chest", limb((-.15, .035, 1.585), (.15, .035, 1.585), .09, .09))
    c.add("spine", limb((0, .02, 1.34), (0, .02, 1.18), .19, .20))
    c.add("hips", limb((0, .02, 1.06), (0, .02, .98), .20, .20))
    c.add("neck", limb((0, .03, 1.66), (0, -.005, 1.77), .062, .055))
    c.add("head", ball((0, -.02, 1.91), (.11, .13, .13)))
    c.add("head", limb((0, .06, 1.86), (0, .08, 1.74), .09, .07))      # włosy na karku i po bokach
    c.both("head", lambda s: limb((.09 * s, -.02, 1.90), (.09 * s, -.02, 1.72), .025, .020))
    c.add("jaw", ball((0, -.075, 1.772), (.050, .055, .026)))
    for s, x in ((".L", 1), (".R", -1)):
        c.add("arm" + s, limb((.225 * x, .04, 1.55), (.31 * x, .065, 1.19), .070, .045))
        c.add("fore" + s, limb((.31 * x, .065, 1.17), (.365 * x, .06, .67), .045, .026))
        c.add("hand" + s, limb((.365 * x, .055, .635), (.38 * x, .035, .47), .045, .040))
        c.add("shin" + s, limb((.115 * x, .0, .52), (.12 * x, .055, .13), .060, .035))
        c.add("foot" + s, limb((.12 * x, .06, .06), (.15 * x, -.14, .02), .045, .045))
        c.add("thigh" + s, limb((.095 * x, .02, .95), (.115 * x, .0, .56), .075, .062))
        c.add("wing" + s, limb((.12 * x, .10, 1.68), (.36 * x, .10, 2.09), .050, .040))
        c.add("wingfore" + s, limb((.36 * x, .10, 2.11), (.595 * x, .095, 2.43), .040, .026))
        c.add("winghand" + s, limb((.61 * x, .095, 2.47), (.72 * x, .09, 2.60), .045, .055))
    return c


def dress(v):
    """Od pasa w dół: 1 na sukience, 0 na nogach pod nią."""
    x = np.abs(v[:, 0])
    leg = np.stack([.115 - .02 * (v[:, 2] - .53) / .43, .02 * (v[:, 2] - .53) / .43], 1)
    return (np.hypot(x - leg[:, 0], v[:, 1] - leg[:, 1] - .02) > .090) & (v[:, 2] > .30) & (v[:, 2] < 1.0) & (x < .275)


def region(v):
    """0: głowa, 1: dłonie, 2: stopy, 3: gołe nogi i ręce, 4: sukienka."""
    x, y, z = np.abs(v[:, 0]), v[:, 1], v[:, 2]
    r = np.full(len(v), 4)
    r[(x > .27) & (z < 1.30) | (z > 1.72) | (z < .95) & ~dress(v) | (y < -.20)] = 3
    r[(z < .13) & (x < .30)] = 2
    r[(x > .32) & (z < .67) | (x > .585) & (z > 2.42) | (y < -.42)] = 1
    r[(z > 1.735) & (x < .118) & (y < .125) & (y > -.2)] = 0
    return r


class Body(Model):
    """Siatka z Meshy uproszczona osobno w każdej okolicy, z wagami z shape() i rozciętymi ustami."""

    def __init__(self, scan, clay, bones, goals):
        ob = slim(scan.v, scan.t, goals, region)
        self.lips(ob)
        self.v, self.f = verts(ob.data), [list(p.vertices) for p in ob.data.polygons]
        bpy.data.objects.remove(ob, do_unlink=True)
        self.clay, self.bones, self.region = clay, bones, region
        self.kind = [0] * len(self.f)
        self.w = self.weigh()

    def lips(self, ob):
        """Przecina twarz wzdłuż ust, żeby żuchwa mogła opaść."""
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        near = [f for f in bm.faces if all(abs(v.co.x) < .075 and -.2 < v.co.y < -.045 and abs(v.co.z - MOUTH) < .06 for v in f.verts)]
        geom = near + list({e for f in near for e in f.edges}) + list({v for f in near for v in f.verts})
        cut = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, MOUTH), plane_no=(0, 0, 1))["geom_cut"]
        edges = [e for e in cut if isinstance(e, bmesh.types.BMEdge) and all(abs(v.co.x) < .062 and v.co.y < -.060 for v in e.verts)]
        bmesh.ops.split_edges(bm, edges=edges)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
        bm.to_mesh(ob.data)
        bm.free()

    def weigh(self):
        v, i = self.v, self.bones.index
        x, y, z = v.T
        w = self.clay.owners(v, self.bones, .016)
        # ręka z piersi jest osobną bryłą
        mid = y < -.19
        w[mid] = 0
        end = np.clip((-y - .42) / .05 + .5, 0, 1)
        w[mid, i("mid")], w[mid, i("midhand")] = (1 - end)[mid], end[mid]
        # sukienka idzie za obiema nogami naraz, a im niżej, tym mocniej
        robe = dress(v) & ~mid
        down, left = np.clip((1.0 - z) / .22, 0, 1), np.clip(.5 + x / .22, 0, 1)
        w[robe] = 0
        w[robe, i("hips")] = (1 - down)[robe]
        w[robe, i("thigh.L")], w[robe, i("thigh.R")] = (down * left)[robe], (down * (1 - left))[robe]
        w = self.smooth(w, 3)
        # żuchwa: na wargach granica jest ostra, a policzki się rozciągają
        face = (np.abs(x) < .072) & (y < .0) & (y > -.2) & (z < MOUTH + .03) & (z > 1.735)
        front = np.clip((-.010 - y) / .055, 0, 1) * np.clip((z - 1.735) / .018, 0, 1)
        middle = np.array([v[f].mean(0)[2] for f in self.f])
        upper = np.zeros(len(v), bool)
        for f, m in zip(self.f, middle):
            upper[f] |= m > MOUTH
        low = np.where(upper, 0, 1) * front * face
        w = w * (1 - low)[:, None]
        w[:, i("jaw")] += low
        stray = np.where(low == 0, w[:, i("jaw")], 0)  # co przypadło żuchwie poza nią, wraca do głowy
        w[:, i("jaw")] -= stray
        w[:, i("head")] += stray
        return w / w.sum(1, keepdims=True)

    def paint(self, ob, scan, path):
        """Kolor z tekstury Meshy, cień z zasłonięcia, brud i krew z gry, a na końcu 15 bitów jak na PlayStation."""
        me = ob.data
        c = np.asarray(scan.paint(me).resize((figure.ATLAS,) * 2, Image.LANCZOS), np.float32) / 255
        kind = np.zeros(len(me.vertices))
        for t, k in zip(me.polygons, self.kind):
            kind[list(t.vertices)] = k / 10
        pos, nor, kinds = figure.rasterize(me, kind)
        *_, sky = figure.rasterize(me, figure.occlusion(me))
        on = np.abs(nor).sum(-1) > 0
        P, K = pos[on], np.round(kinds[on] * 10).astype(int)
        q = np.clip(c[on], 0, 1) ** 1.12 * 1.02
        x, y, z = P.T
        fine = lumps(P, .016, 71)
        out = np.linalg.norm((P - [-.03, -.13, 1.42]) / [1, 1.3, 1], axis=1)              # tu z piersi wyrasta ręka
        q = mix(q, (.16, .020, .016), np.clip(1.5 - out / .060 + .5 * lumps(P, .03, 87), 0, 1) * .85 * (y > -.20))
        q = mix(q, (.15, .020, .016), np.clip(1.25 - np.linalg.norm((P - [.01, -.13, 1.50]) / [.09, .2, .15], axis=1) + .5 * lumps(P * [1, 1, .4], .05, 88), 0, 1) * .55 * (z < 1.66) * (y > -.19))   # zaciek spod brody
        q = mix(q, (.13, .105, .085), np.clip(1 - z / .22, 0, 1) * (.45 + .25 * lumps(P, .05, 91)))   # stopy czarne od ziemi
        q *= (.50 + .50 * sky[on] ** 1.1)[:, None] * (1 + .06 * fine)[:, None]
        tooth = np.array([.56, .47, .31], np.float32) * (.8 + .2 * lumps(P, .01, 61))[:, None]
        q = np.where((K == 1)[:, None], tooth, np.where((K == 2)[:, None], np.array([.055, .012, .012], np.float32), q))
        im = np.zeros_like(c)
        im[on] = np.clip(q, 0, 1)
        save(im, on, path)


def throat():
    """Ciemna ścianka za zębami, żeby przez otwarte usta nie było widać wnętrza głowy."""
    v, f = [], []
    for z, r in ((MOUTH + .040, .052), (MOUTH, .056), (MOUTH - .045, .046)):
        for k in range(7):
            a = math.radians(-78 + 26 * k)
            v.append((r * math.sin(a), -.020 - r * 1.15 * math.cos(a), z))
    for j in range(2):
        for k in range(6):
            a = j * 7 + k
            f += [[a, a + 1, a + 8], [a, a + 8, a + 7]]
    return np.array(v), f


# --------------------------------------------------------------------- pozy ---
def frame(d, n):
    d = Vector(d).normalized()
    n = Vector(n)
    n = (n - d * n.dot(d)).normalized()
    return Matrix((d.cross(n), n, d)).transposed()


def euler(m):
    return tuple(math.degrees(a) for a in m.to_euler("XYZ"))


# łańcuch rąk: kości, dokąd wskazują palce w pozie spoczynkowej i gdzie patrzy wtedy wnętrze dłoni
CHAINS = {**{"arm" + s: (("arm" + s, "fore" + s, "hand" + s), (.06 * x, -.14, -1), (-x, -.10, 0)) for s, x in ((".L", 1), (".R", -1))},
          **{"wing" + s: (("wing" + s, "wingfore" + s, "winghand" + s), (.55 * x, -.08, .82), (0, -1, 0)) for s, x in ((".L", 1), (".R", -1))}}


def reach(chain, wrist, pole, fingers, palm_to):
    """Obroty trzech kości, przy których nadgarstek trafia w punkt podany względem nieruchomej klatki piersiowej."""
    names, f0, p0 = CHAINS[chain]
    A, E, W = (Vector(ALL[names[0]][1]), Vector(ALL[names[1]][1]), Vector(ALL[names[2]][1]))
    a, b = (E - A).length, (W - E).length
    to = Vector(wrist) - A
    d = min(to.length, (a + b) * .998)
    u = to.normalized()
    k = (a * a + d * d - b * b) / (2 * d)
    side = Vector(pole) - u * Vector(pole).dot(u)
    elbow = A + u * k + side.normalized() * math.sqrt(max(0.0, a * a - k * k))
    end = A + u * d
    R1 = (E - A).rotation_difference(elbow - A).to_matrix()
    R2 = (W - E).rotation_difference(end - elbow).to_matrix()
    R3 = frame(fingers, palm_to) @ frame(f0, p0).transposed()
    return {names[0]: euler(R1), names[1]: euler(R1.transposed() @ R2), names[2]: euler(R2.transposed() @ R3)}


def both(chain, wrist, pole, fingers, palm_to):
    """To samo dla lewej i prawej ręki, w odbiciu."""
    m = lambda v: (-v[0], v[1], v[2])
    return {**reach(chain + ".L", wrist, pole, fingers, palm_to), **reach(chain + ".R", m(wrist), m(pole), m(fingers), m(palm_to))}


def anims(A):
    ch.RAD.update({"jaw": -.05, "wing": -.05, "wingfore": -.05, "winghand": -.05, "mid": -.05, "midhand": -.05, "hips": .11, "spine": .10, "chest": .11, "neck": .06, "head": .09, "arm": .035, "fore": .03, "hand": .02, "thigh": .07, "shin": .05})
    legs = {"thigh.L": (-3, -2, 0), "shin.L": (6, 0, 0), "foot.L": (-3, 0, 8), "thigh.R": (1, 2, 0), "shin.R": (4, 0, 0), "foot.R": (-5, 0, -10)}
    # ręce na twarzy: górna para na oczach, dolna jedna na drugiej na ustach, a ta z piersi trzyma lewy łokieć
    cover = merge(both("wing", (.082, -.150, 2.012), (.9, .0, .9), (-.42, -.02, -1), (-.15, 1, -.1)),
                  reach("arm.L", (.105, -.185, 1.765), (1, -.1, -.9), (-1, -.10, .42), (-.1, 1, .1)),
                  reach("arm.R", (-.105, -.175, 1.775), (-1, -.1, -.9), (1, -.10, .30), (.1, 1, .1)),
                  {"mid": (0, 0, 60), "midhand": (0, 0, 34)})
    H = merge(legs, {"spine": (2, 0, 0), "chest": (4, 0, 0), "neck": (4, 0, 0), "head": (6, 0, 4)}, cover)
    A.make("hush", alive(H, 5.0, {"chest": (.8, 0, .4), "head": (.6, .4, .8)}, 5))
    extra = [b for b in EXTRA]

    def walk(*a, **k):
        kept = {b: SKELETON.pop(b) for b in extra}
        try:
            return motion(*a, **k)
        finally:
            SKELETON.update(kept)
    keep = lambda q, pose: merge(q, {b: v for b, v in pose.items() if b.split(".")[0] in ("arm", "fore", "hand", "wing", "wingfore", "winghand", "mid", "midhand", "jaw")})
    A.make("hush_walk", walk("walk", 1.15, .55, over=lambda q, p: add(merge(keep(q, H), {"spine": (4, 2 * math.sin(p), 0), "chest": (6, 0, 2 * math.sin(p)), "neck": (4, 0, 0), "head": (6, 0, 4)}), {"hips": (0, 2.5 * math.sin(p), 0)})))
    # odsłonięty: górne ręce rozpostarte jak skrzydła, dolne przed sobą, usta otwarte
    P = merge(legs, {"spine": (10, 0, 0), "chest": (12, 0, 0), "neck": (4, 0, 0), "head": (-14, 0, 0), "jaw": (22, 0, 0), "thigh.L": (-16, -3, 0), "shin.L": (24, 0, 0), "foot.L": (-8, 0, 8), "thigh.R": (-4, 3, 0), "shin.R": (16, 0, 0), "foot.R": (-12, 0, -10)},
              both("wing", (.56, -.26, 2.02), (.5, .5, 1), (.15, -.75, -.60), (-.2, -.6, -.8)), both("arm", (.36, -.50, 1.30), (1, .3, -.8), (-.10, -1, .10), (-.4, 0, -1)), {"mid": (-14, 0, 0), "midhand": (22, 0, 0)})
    sway = {"wing.L": (4, 3, 4), "wing.R": (4, 3, 4), "wingfore.L": (5, 3, 5), "wingfore.R": (5, 3, 5), "arm.L": (4, 0, 3), "arm.R": (4, 0, 3), "head": (4, 5, 6), "mid": (6, 0, 8), "jaw": (5, 0, 0)}
    A.make("idle", alive(P, 3.2, sway, 9))
    shake = lambda q, p, k: add(q, {"wing.L": (5 * k * math.sin(p + 1), 0, 4 * k * math.sin(2 * p)), "wing.R": (5 * k * math.sin(p + 4), 0, 4 * k * math.sin(2 * p + 2)), "wingfore.L": (6 * k * math.sin(2 * p), 0, 0), "wingfore.R": (6 * k * math.sin(2 * p + 2), 0, 0), "mid": (0, 0, 9 * k * math.sin(p))})
    A.make("walk", walk("walk", 1.0, .9, over=lambda q, p: shake(add(merge(keep(q, P), {"spine": (10, 0, 0), "chest": (12, 0, 4 * math.sin(p)), "neck": (4, 0, 0), "head": (-14, 0, -3 * math.sin(p))}), {"hips": (3, 4 * math.sin(p), 0)}), p, 1.0)))
    A.make("run", walk("walk", .56, 1.25, over=lambda q, p: shake(add(merge(keep(q, P), {"spine": (17, 0, 0), "chest": (18, 0, 7 * math.sin(p)), "neck": (2, 0, 0), "head": (-28 + 3 * math.cos(2 * p), 0, -5 * math.sin(p)), "jaw": (30, 0, 0)}), {"hips": (8, 5 * math.sin(p), 0), "arm.L": (-12 + 10 * math.sin(p), 0, 0), "arm.R": (-12 - 10 * math.sin(p), 0, 0)}), p, 1.8)))
    # ręce odrywają się od twarzy, a potem krzyczy bez głosu
    wide = merge(legs, {"spine": (-8, 0, 0), "chest": (-12, 0, 0), "neck": (-10, 0, 0), "head": (-16, 0, 0), "jaw": (46, 0, 0)}, both("wing", (.74, .06, 2.16), (.2, .6, 1), (.75, -.2, .60), (0, -1, 0)), both("arm", (.62, -.16, 1.36), (.3, .8, -.8), (.75, -.6, .25), (-.2, -.6, .8)), {"mid": (24, 0, 0), "midhand": (30, 0, 0)})
    peel = merge(H, both("wing", (.13, -.30, 2.06), (.9, .0, .9), (-.10, -.25, -1), (-.1, 1, -.2)), reach("arm.L", (.16, -.36, 1.70), (1, -.1, -.9), (-.8, -.45, .35), (-.1, 1, .1)), reach("arm.R", (-.16, -.34, 1.70), (-1, -.1, -.9), (.8, -.45, .25), (.1, 1, .1)), {"head": (14, 0, 0), "jaw": (8, 0, 0)})
    A.make("roar", [(0, H), (.18, add(H, {"head": (6, 0, 0), "chest": (4, 0, 0)})), (.42, peel), (.70, add(wide, {"head": (12, 0, 0), "jaw": (-14, 0, 0)}))]
           + [(.82 + .09 * i, add(wide, {"head": (0, 5 - 10 * (i % 2), 7 - 14 * (i % 2)), "jaw": (3 - 6 * (i % 2), 0, 0), "wing.L": (0, 0, 5 * (i % 2)), "wing.R": (0, 0, -5 * (i % 2)), "chest": (0, 0, 3 - 6 * (i % 2))})) for i in range(9)] + [(1.85, P)])
    # zamach górną ręką znad głowy, dolna idzie zaraz za nią
    wind = add(merge(P, reach("wing.R", (-.42, .30, 2.18), (-.6, .5, .8), (-.2, .4, 1), (0, -1, .3)), reach("arm.R", (-.52, .10, 1.42), (-1, .5, -.5), (-.4, -.5, .8), (.2, -1, .2))), {"spine": (-6, 0, -12), "chest": (-6, 0, -20), "head": (0, 0, 28), "jaw": (10, 0, 0)})
    rip = add(merge(P, reach("wing.R", (.16, -.62, 1.52), (-.8, .0, .8), (.35, -.70, -.60), (.2, .3, -1)), reach("arm.R", (.20, -.60, 1.32), (-1, .1, -.6), (.60, -.80, .0), (.8, .5, 0))), {"hips": (3, 0, 10), "spine": (8, 0, 14), "chest": (8, 0, 22), "head": (0, 0, -34), "jaw": (22, 0, 0), "thigh.R": (10, 0, 0)})
    A.make("claw", [(0, P), (.20, wind), (.29, wind), (.40, rip), (.52, add(rip, {"chest": (3, 0, 8)})), (.86, P)])
    A.make("claw_left", [(0, P), (.18, swap(wind)), (.27, swap(wind)), (.38, swap(rip)), (.50, add(swap(rip), {"chest": (3, 0, -8)})), (.84, P)])
    # skok ze wszystkimi rękami naraz, żeby zamknąć nimi cudzą twarz
    coil = add(merge(P, both("wing", (.40, .34, 2.02), (.6, .4, .8), (.3, .4, 1), (0, -1, 0)), both("arm", (.44, .02, 1.36), (1, .5, -.5), (.4, -.5, .8), (-.3, -1, 0))), {"spine": (4, 0, 0), "chest": (-6, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (22, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (22, 0, 0)})
    snatch = add(merge(P, both("wing", (.10, -.66, 1.78), (.9, .1, .7), (-.35, -1, -.25), (-.6, .2, -.6)), both("arm", (.10, -.66, 1.56), (1, .1, -.6), (-.40, -1, .10), (-1, .1, 0))), {"spine": (12, 0, 0), "chest": (8, 0, 0), "head": (-10, 0, 0), "jaw": (26, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (12, 0, 0), "thigh.R": (22, 0, 0)})
    A.make("chop", [(0, P), (.26, coil), (.42, add(coil, {"chest": (-3, 0, 0)})), (.54, snatch), (.74, add(snatch, {"chest": (4, 0, 0)})), (1.12, P)])
    A.make("hit", [(0, P), (.07, add(P, {"spine": (-16, 0, 8), "chest": (-18, 0, 12), "head": (18, 0, -16), "jaw": (20, 0, 0), "arm.L": (-24, -14, 0), "arm.R": (-18, 20, 0), "wing.L": (30, 0, 10), "wing.R": (26, 0, -14)})), (.22, add(P, {"hips": (-4, 0, 4), "spine": (-10, 0, 4), "chest": (-8, 0, 4), "head": (-12, 0, 8), "thigh.R": (20, 0, 0), "shin.R": (8, 0, 0), "wing.L": (-12, 0, 0), "wing.R": (-16, 0, 0)})), (.55, P)])
    # na ziemi wszystkie ręce leżą rozrzucone
    spread = lambda y, up: merge(reach("wing.L", (.52, y, 2.10), (-.4, 0, 1), (.9, 0, .3), (0, up, 0)), reach("wing.R", (-.66, y, 1.86), (0, 0, 1), (-.8, 0, -.5), (0, up, 0)))
    back = merge(LIE_BACK, {"spine": (-4, 0, 0), "head": (-10, 0, 30), "jaw": (34, 0, 0), "mid": (30, 0, 30), "midhand": (34, 0, 0), "at": (0, .5)}, spread(.10, -1),
                 reach("arm.L", (.60, .09, 1.22), (.4, 0, -1), (.8, -.05, .3), (0, -1, 0)), reach("arm.R", (-.44, .09, .93), (-1, 0, -.2), (-.3, -.05, -1), (0, -1, 0)))
    front = merge(LIE_FRONT, {"head": (-16, 0, 44), "jaw": (20, 0, 0), "mid": (0, 0, 84), "midhand": (0, 0, 10)}, spread(-.04, -1),
                  reach("arm.L", (.50, -.03, 1.98), (1, 0, .2), (.2, 0, 1), (0, -1, 0)), reach("arm.R", (-.46, -.03, .95), (-1, 0, -.2), (-.3, 0, -1), (0, -1, 0)))
    reel = add(P, {"spine": (-24, 0, 0), "chest": (-20, 0, 0), "head": (-22, 0, 0), "jaw": (20, 0, 0), "arm.L": (-40, -20, 0), "arm.R": (-36, 20, 0)})
    A.make("fall_back", [(0, P), (.12, reel), (.38, merge(add(reel, {"hips": (-34, 0, 0), "thigh.L": (-20, 0, 0), "thigh.R": (-26, 0, 0)}), {"at": (0, .2)})), (.68, back), (.78, merge(add(back, {"spine": (5, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (12, 0, 0)}), {"air": .02})), (.92, back), (1.5, back)])
    knees = merge(P, {"hips": (6, 0, 0), "spine": (20, 0, 0), "chest": (18, 0, 0), "head": (12, 0, 0), "jaw": (30, 0, 0), "thigh.L": (-24, -5, 0), "shin.L": (110, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-14, 6, 0), "shin.R": (104, 0, 0), "foot.R": (40, 0, 0), "arm.L": (6, -8, 0), "arm.R": (8, 8, 0), "fore.L": (-16, 0, 0), "fore.R": (-16, 0, 0), "hand.L": (0, 0, 0), "hand.R": (0, 0, 0)})
    A.make("fall_front", [(0, P), (.14, add(P, {"spine": (16, 0, 8), "head": (14, 0, 0)})), (.42, knees), (.60, add(knees, {"spine": (8, 0, 0)})), (.92, merge(front, {"air": .02})), (1.02, front), (1.6, front)])
    sit = merge(back, {"hips": (-46, 0, 0), "spine": (28, 0, 0), "chest": (22, 0, 0), "head": (-18, 0, 0), "arm.L": (36, -20, 0), "arm.R": (36, 20, 0), "thigh.L": (-52, -8, 0), "shin.L": (74, 0, 0), "thigh.R": (-30, 10, 0), "shin.R": (40, 0, 0)})
    squat = add(P, {"hips": (18, 0, 0), "spine": (16, 0, 0), "head": (-8, 0, 0), "thigh.L": (-52, 0, 0), "shin.L": (60, 0, 0), "thigh.R": (-20, 0, 0), "shin.R": (68, 0, 0), "foot.R": (24, 0, 0)})
    A.make("rise_back", [(0, back), (.10, add(back, {"head": (12, 0, -26), "chest": (8, 0, 0)})), (.2, back), (.56, sit), (.92, squat), (1.3, P)])
    push = merge(front, {"hips": (72, 0, 0), "spine": (-14, 0, 0), "chest": (-14, 0, 0), "neck": (-14, 0, 0), "head": (-30, 0, 0), "arm.L": (-60, -16, 0), "arm.R": (-60, 16, 0), "hand.L": (40, 0, 0), "hand.R": (40, 0, 0), "thigh.L": (-14, -8, 0), "shin.L": (18, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-4, 8, 0), "shin.R": (8, 0, 0), "foot.R": (46, 0, 0)})
    A.make("rise_front", [(0, front), (.10, add(front, {"head": (-8, 0, -14)})), (.2, front), (.54, push), (.90, squat), (1.25, P)])


def swap(pose):
    """Odbicie bez ręki z piersi, która jest tylko jedna."""
    return {**mir(pose), **{b: pose[b] for b in ("mid", "midhand") if b in pose}}


def mute(export):
    SKELETON.clear()
    SKELETON.update({b: (p, Vector(a), Vector(e)) for b, (p, a, e) in ALL.items()})
    scan = Statue("niemy", 2.03)
    center = scan.v[scan.t].mean(1)
    # z piersi sterczy kopia przedramienia i dłoni z lewej ręki wyrosłej na karku
    way = np.array(frame((.05, -1, -.05), (0, 0, -1)) @ frame((.55, -.08, .82), (0, -1, 0)).transposed())
    scan.twin(np.nonzero((center[:, 0] > .30) & (center[:, 2] > 2.055))[0], lambda v: (v - KNOB) @ way.T * [.80, .80, .80] + [-.03, -.085, 1.42])
    m = Body(scan, shape(), list(ALL), (1150, 1500, 520, 1500, 1900))
    m.stick(throat(), "head", 2)
    n = len(throat()[0])
    m.w[-n // 3:], m.w[-n // 3:, m.bones.index("jaw")] = 0, 1
    for s in (1, -1):  # krótkie, starte zęby w żuchwie, górne są na teksturze
        for k in range(4):
            x, y = .006 * s + .0115 * s * k, -.112 + .0035 * k * k
            m.stick(spike([(x, y, MOUTH - .012), (x * 1.02, y - .003, MOUTH + .004 - .003 * (k % 2))], [.0050, .0034], 4), "jaw", 1)
    ob = m.build("body", lambda q, k: np.array([2.0, 1.15, 1.0, .95, .80])[region(q)] * np.where(k > 0, .5, 1), True)
    path = os.path.join(ch.OUT, "mute.png")
    m.paint(ob, scan, path)
    export("mute", ob, anims, ch.Animator, severed(ob, ALL, (("arm", "fore", .62), ("thigh", "shin", .85))))
