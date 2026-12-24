"""Buduje postacie low-poly (model, tekstura 256x256, szkielet, animacje) i zapisuje je jako GLB.

Styl z 1998 roku: ciało złożone ze sztywnych segmentów, około 1400 trójkątów, malowane tekstury.
Postać patrzy w -Y. Obroty kości podaje się w stopniach, w osiach świata:
  X dodatni: tułów w przód, noga lub ręka w tył    Y: przechył na bok    Z: skręt
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "models"))
FPS = 30

# nazwa: (rodzic, początek, koniec); strona .L to +X, .R powstaje z odbicia
BONES = {
    "hips": (None, (0, 0, .96), (0, 0, 1.08)), "spine": ("hips", (0, 0, 1.08), (0, 0, 1.26)),
    "chest": ("spine", (0, 0, 1.26), (0, 0, 1.50)), "neck": ("chest", (0, .01, 1.50), (0, 0, 1.57)),
    "head": ("neck", (0, 0, 1.57), (0, 0, 1.84)),
    "arm.L": ("chest", (.185, .01, 1.45), (.245, .02, 1.17)), "fore.L": ("arm.L", (.245, .02, 1.17), (.275, 0, .92)),
    "hand.L": ("fore.L", (.275, 0, .92), (.28, -.02, .80)),
    "thigh.L": ("hips", (.095, 0, .95), (.11, -.01, .51)), "shin.L": ("thigh.L", (.11, -.01, .51), (.12, .03, .09)),
    "foot.L": ("shin.L", (.12, .03, .09), (.13, -.15, .03)),
}
RECT = {"head": (0, 0, 128, 96), "hair": (128, 0, 128, 64), "torso": (0, 96, 128, 96), "pelvis": (0, 192, 128, 64),
        "arm": (128, 64, 64, 96), "hand": (192, 64, 64, 32), "leg": (128, 160, 64, 96), "boot": (192, 96, 64, 64),
        "gun": (192, 160, 64, 48), "coat": (192, 208, 64, 48)}
SKELETON = {}
for k, (p, a, b) in BONES.items():
    SKELETON[k] = (p, Vector(a), Vector(b))
    if k.endswith(".L"):
        f = Vector((-1, 1, 1))
        SKELETON[k[:-1] + "R"] = (p[:-1] + "R" if p.endswith(".L") else p, Vector(a) * f, Vector(b) * f)


# ------------------------------------------------------------------ siatka ---
class Body:
    def __init__(self):
        self.v, self.f, self.uv, self.w = [], [], [], []

    def loft(self, bone, rings, rect, n=8, cap=(True, True), tweak=None, skip=None, mirror=False):
        """rings: (x, y, z, rx, ry_przód, ry_tył) od góry do dołu."""
        rx0, ry0, rw, rh = RECT[rect]
        base, m = len(self.v), len(rings)
        L = [0.0]
        for a, b in zip(rings, rings[1:]):
            L.append(L[-1] + (Vector(a[:3]) - Vector(b[:3])).length + abs(a[3] - b[3]) * .5)
        for j, (x, y, z, rx, rf, rb) in enumerate(rings):
            for i in range(n + 1):  # szew z tyłu
                a = -math.pi + 2 * math.pi * i / n
                p = Vector((x + rx * math.sin(a), y - (rf if math.cos(a) > 0 else rb) * math.cos(a), z))
                if tweak:
                    p = tweak(j, i, p)
                if mirror:
                    p.x = -p.x
                self.v.append(p); self.w.append(bone)
                self.uv.append(((rx0 + .75 + (rw - 1.5) * i / n) / 256, 1 - (ry0 + .75 + (rh - 1.5) * L[j] / L[-1]) / 256))
        for j in range(m - 1):
            for i in range(n):
                if skip and skip(j, i):
                    continue
                a = base + j * (n + 1) + i
                q = (a, a + n + 1, a + n + 2, a + 1)
                self.f.append(q[::-1] if mirror else q)
        for on, j in ((cap[0], 0), (cap[1], m - 1)):
            if on:
                a = base + j * (n + 1)
                q = tuple(range(a, a + n))
                self.f.append(q if (j == 0) != mirror else q[::-1])

    def slab(self, bone, c, s, rect, uv=(0, 0, 1, 1)):
        rx0, ry0, rw, rh = RECT[rect]
        x, y, z = (q / 2 for q in s)
        for fc in (((-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z)), ((x, y, -z), (-x, y, -z), (-x, y, z), (x, y, z)),
                   ((x, -y, -z), (x, y, -z), (x, y, z), (x, -y, z)), ((-x, y, -z), (-x, -y, -z), (-x, -y, z), (-x, y, z)),
                   ((-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)), ((-x, y, -z), (x, y, -z), (x, -y, -z), (-x, -y, -z))):
            b = len(self.v)
            for p, (u, v) in zip(fc, ((uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1]))):
                self.v.append(Vector(c) + Vector(p)); self.w.append(bone)
                self.uv.append(((rx0 + 1 + (rw - 2) * u) / 256, 1 - (ry0 + 1 + (rh - 2) * v) / 256))
            self.f.append((b, b + 1, b + 2, b + 3))

    def build(self, name, mat, arm):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        uv = me.uv_layers.new(name="UVMap")
        for l in me.loops:
            uv.data[l.index].uv = self.uv[l.vertex_index]
        me.materials.append(mat)
        me.shade_smooth()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for b in set(self.w):
            ob.vertex_groups.new(name=b).add([i for i, w in enumerate(self.w) if w == b], 1.0, "REPLACE")
        ob.parent = arm
        ob.modifiers.new("arm", "ARMATURE").object = arm
        return ob


def head_rings(k=1.10):
    q = [(1.838, .012, .010, .012), (1.822, .050, .046, .064), (1.785, .073, .082, .094), (1.742, .078, .094, .100),
         (1.706, .077, .085, .097), (1.668, .075, .093, .090), (1.632, .069, .091, .078), (1.598, .060, .089, .058), (1.572, .036, .080, .030)]
    return [(0, -.005, 1.57 + (z - 1.57) * k, a * k, b * k, c * k) for z, a, b, c in q]


def make_body(o):
    b = Body()
    fat, coat = o.get("fat", 1.0), o.get("coat", False)

    def nose(j, i, p):
        if i == 6:  # środek twarzy
            p.y -= {4: .012, 5: .030, 6: .004}.get(j, 0)
        if i in (5, 7) and j == 4:
            p.y += .008  # oczodoły
        return p
    b.loft("head", head_rings(), "head", 12, (True, True), nose)
    b.loft("neck", [(0, .005, 1.60, .052, .05, .055), (0, .012, 1.47, .062, .058, .064)], "head", 8, (False, False))
    # włosy albo czapka: skorupa odsłaniająca twarz
    hr = [(x, y, z + .012, a + .013, f + .013, c + .016) for x, y, z, a, f, c in head_rings()[:7]]
    vis = o["hair"]
    if vis:
        b.loft("head", hr, "hair", 12, (True, False), None, lambda j, i: j >= vis[min(i, 11 - i)])
    if o.get("hat"):
        t = 1.57 + .2 * 1.10
        b.loft("head", [(0, 0, t + .115, .04, .04, .05), (0, 0, t + .09, .09, .10, .11), (0, 0, t, .097, .112, .118), (0, 0, t - .012, .15, .17, .16), (0, 0, t - .022, .097, .11, .115)], "hair", 10)
    # tułów
    w = fat
    b.loft("chest", [(0, .012, 1.515, .072, .062, .066), (0, .012, 1.492, .145, .078, .086), (0, .010, 1.45, .188, .102, .108), (0, 0, 1.38, .190, .122, .118),
                     (0, 0, 1.30, .172 * w, .124 * w, .110), (0, 0, 1.225, .158 * w, .116 * w, .100)], "torso", 10, (True, True))
    b.loft("spine", [(0, 0, 1.30, .164 * w, .118 * w, .102), (0, 0, 1.18, .155 * w, .114 * w, .100), (0, 0, 1.06, .162 * w, .114 * w, .108)], "coat" if coat else "pelvis", 10, (False, True))
    b.loft("hips", [(0, 0, 1.10, .160 * w, .110 * w, .106), (0, 0, 1.0, .172 * w, .112 * w, .124), (0, .005, .90, .165, .098, .118), (0, .005, .85, .10, .07, .08)], "pelvis", 10, (True, True))
    if coat:
        d = o.get("long", 0.0)
        b.loft("hips", [(0, 0, 1.13, .170 * w, .124 * w, .114), (0, .003, 1.0, .186 * w, .128 * w, .138), (0, .006, .89 - d, .196 + d * .2, .132 + d * .25, .146 + d * .25)], "coat", 10, (False, False))
        b.loft("chest", [(0, .020, 1.565, .086, .070, .092), (0, .016, 1.52, .115, .092, .100), (0, .014, 1.485, .135, .095, .100)], "coat", 10, (False, False))
    for mir in (False, True):
        s = ".R" if mir else ".L"
        b.loft("arm" + s, [(.165, .012, 1.500, .040, .045, .045), (.190, .012, 1.478, .066, .066, .066), (.208, .014, 1.39, .062, .062, .064), (.228, .018, 1.27, .053, .054, .056), (.247, .02, 1.145, .047, .047, .05)], "arm", 7, mirror=mir)
        b.loft("fore" + s, [(.240, .02, 1.205, .044, .044, .046), (.250, .018, 1.13, .050, .049, .05), (.264, .008, 1.02, .043, .043, .043), (.275, 0, .915, .037, .039, .039)], "arm", 7, mirror=mir)
        b.loft("hand" + s, [(.275, 0, .935, .026, .028, .028), (.279, -.006, .885, .024, .046, .038), (.281, -.012, .830, .022, .048, .034), (.279, -.02, .775, .015, .034, .018)], "hand", 6, mirror=mir)
        b.loft("hand" + s, [(.272, -.036, .905, .012, .016, .014), (.268, -.060, .845, .010, .012, .012)], "hand", 5, mirror=mir)
        b.loft("thigh" + s, [(.088, 0, .985, .070, .07, .08), (.098, 0, .89, .094, .096, .106), (.106, -.004, .70, .078, .083, .085), (.110, -.01, .54, .060, .066, .062), (.110, -.01, .475, .052, .060, .052)], "leg", 8, mirror=mir)
        b.loft("shin" + s, [(.110, -.01, .56, .053, .061, .054), (.112, .002, .45, .058, .057, .066), (.117, .018, .28, .050, .047, .058), (.12, .028, .12, .052, .052, .055)], "leg", 8, mirror=mir)
        b.loft("shin" + s, [(.119, .026, .215, .057, .058, .062), (.12, .03, .10, .050, .056, .056)], "boot", 8, (True, False), mirror=mir)
        b.loft("foot" + s, [(.12, .025, .135, .048, .055, .055), (.122, .0, .085, .052, .105, .078), (.127, -.045, .045, .055, .142, .118), (.127, -.045, 0, .055, .145, .118)], "boot", 8, mirror=mir)
    return b


def make_gun():
    b = Body()
    # ręka zwisa w dół, więc lufa w pozie spoczynkowej też celuje w dół
    x, y, z = -.281, -.035, .80
    b.slab("hand.R", (x, y - .012, z - .15), (.018, .022, .17), "gun", (0, 0, 1, .4))
    b.slab("hand.R", (x, y - .004, z - .045), (.036, .044, .05), "gun", (0, .1, .5, .5))
    b.slab("hand.R", (x, y + .004, z - .01), (.022, .05, .10), "gun", (0, .1, .5, .5))
    b.slab("hand.R", (x, y + .045, z + .035), (.024, .085, .036), "gun", (0, .6, 1, 1))
    b.slab("hand.R", (x, y - .026, z - .228), (.006, .012, .012), "gun", (0, 0, .1, .1))
    return b


# ---------------------------------------------------------------- tekstury ---
S = 4


def noise(rng, h, w, cells, seed_oct=3):
    out = np.zeros((h, w), np.float32)
    for o in range(seed_oct):
        c = cells * 2 ** o
        g = (rng.random((c + 1, c + 1)) * 255).astype(np.uint8)
        out += np.asarray(Image.fromarray(g).resize((w, h), Image.BICUBIC), np.float32) / 255 / 2 ** o
    return out / 1.75


def paint(name, o):
    N = 256 * S
    im = Image.new("RGB", (N, N), (20, 20, 20))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(o.get("seed", 1))

    def R(r):
        x, y, w, h = RECT[r]
        P = lambda u, v: ((x + u * w) * S, (y + v * h) * S)

        def poly(c, *pts): d.polygon([P(*p) for p in pts], fill=c)
        def line(c, w_, *pts): d.line([P(*p) for p in pts], fill=c, width=int(w_ * S), joint="curve")
        def ell(c, u, v, a, b): d.ellipse([*P(u - a, v - b), *P(u + a, v + b)], fill=c)
        def fill(c): d.rectangle([*P(0, 0), *P(1, 1)], fill=c)
        return poly, line, ell, fill
    sh = lambda c, k: tuple(int(max(0, min(255, q * k))) for q in c)
    skin, zed = o["skin"], o.get("zombie", False)
    # głowa: przód na u = 0.5, oczy na wysokości około v = 0.5
    p, l, e, f = R("head")
    f(skin)
    e(sh(skin, .82), .5, .72, .12, .10); e(sh(skin, 1.10), .5, .30, .13, .10)
    for s in (-1, 1):
        e(sh(skin, .80), .5 + s * .155, .66, .035, .14)
        e(sh(skin, .55 if zed else .68), .5 + s * .072, .485, .044, .055)
        e((205, 200, 185) if not zed else (222, 216, 190), .5 + s * .072, .49, .027, .022)
        e((50, 42, 32) if not zed else (150, 150, 140), .5 + s * .070, .49, .011, .022)
        l(sh(o["hairc"], .8), 2.0, (.5 + s * .030, .435), (.5 + s * .075, .405), (.5 + s * .115, .43))
        l(sh(skin, .5), 1, (.5 + s * .045, .465), (.5 + s * .075, .455), (.5 + s * .1, .475))
        l(sh(skin, .7), 1.2, (.5 + s * .022, .50), (.5 + s * .030, .60))
        e(sh(skin, .45), .5 + s * .013, .635, .008, .010)
        e(sh(skin, .85), .5 + s * .25, .53, .025, .09)
    l(sh(skin, 1.18), 1.6, (.5, .47), (.5, .60))
    if zed:
        e((38, 8, 8), .5, .745, .055, .05); e((150, 140, 105), .5, .72, .036, .012)
        for i in range(16):
            u = .5 + rng.uniform(-.07, .07)
            l((92, 10, 10), rng.uniform(1, 2.6), (u, .74), (u + rng.uniform(-.01, .01), .74 + rng.uniform(.08, .26)))
        e((105, 24, 20), .63, .60, .03, .07); e((60, 10, 10), .63, .60, .015, .04)
    else:
        l(sh(skin, .42), 1.6, (.452, .735), (.5, .728), (.548, .735)); l(sh((150, 90, 80), .9), 2, (.47, .752), (.53, .752))
    p, l, e, f = R("hair")
    f(o["hatc"] if o.get("hat") else o["hairc"])
    for i in range(130):
        u, v = rng.random(2)
        l(sh(o["hatc"] if o.get("hat") else o["hairc"], rng.uniform(.6, 1.5)), 1, (u, v), (u + rng.uniform(-.02, .02), v + .25))
    # tułów
    p, l, e, f = R("torso")
    c, shirt = o["top"], o["shirt"]
    f(c)
    if o.get("coat"):
        p(shirt, (.43, 0), (.57, 0), (.545, 1), (.455, 1)); p(sh(shirt, .7), (.46, 0), (.54, 0), (.5, .22))
        for s in (-1, 1):
            p(sh(c, 1.25), (.5 + s * .055, 0), (.5 + s * .14, 0), (.5 + s * .13, .30), (.5 + s * .05, .52))
            l(sh(c, .45), 1.5, (.5 + s * .07, 0), (.5 + s * .045, 1)); l((150, 140, 110), .8, (.5 + s * .052, .5), (.5 + s * .040, 1))
            l(sh(c, .55), 1.2, (.5 + s * .10, .72), (.5 + s * .20, .66)); l(sh(c, .55), 1, (.5 + s * .25, .05), (.5 + s * .25, 1))
        l(sh(c, .55), 1.2, (0, .3), (.22, .3)); l(sh(c, .55), 1.2, (.78, .3), (1, .3))
    else:
        l(sh(c, .5), 1.4, (.5, 0), (.5, 1))
        for v in (.15, .35, .55, .75, .95):
            e(sh(c, 1.5), .505, v, .006, .012)
        p(sh(c, 1.2), (.5, .0), (.40, 0), (.44, .16)); p(sh(c, 1.2), (.5, 0), (.60, 0), (.56, .16))
        if o.get("braces"):
            for u in (.36, .64, .10, .90):
                l(o["braces"], 4, (u, 0), (u + (.02 if u < .5 else -.02), 1))
    p, l, e, f = R("coat")
    f(c); l(sh(c, .5), 1.6, (0, .95), (1, .95)); l(sh(c, .55), 1.4, (.5, 0), (.5, 1))
    if o.get("collar"):
        for i in range(500):
            u, v = rng.random(2)
            e(sh(o["collar"], rng.uniform(.8, 1.1)), u, v * .0 + .03 * v, .02, .02)
    for s in (-1, 1):
        l(sh(c, .5), 1.2, (.5 + s * .12, .35), (.5 + s * .26, .30)); p(sh(c, .88), (.5 + s * .12, .38), (.5 + s * .26, .33), (.5 + s * .26, .75), (.5 + s * .12, .8))
    p, l, e, f = R("pelvis")
    t = o["pants"]
    f(t); d.rectangle([RECT["pelvis"][0] * S, RECT["pelvis"][1] * S, 128 * S, (192 + 12) * S], fill=sh(o["belt"], 1))
    e((165, 150, 90), .5, .09, .028, .07); l(sh(t, .5), 1.3, (.5, .2), (.5, 1))
    for s in (-1, 1):
        l(sh(t, .6), 1.2, (.5 + s * .10, .25), (.5 + s * .2, .45))
    p, l, e, f = R("leg")
    f(t); l(sh(t, .6), 1.4, (.25, 0), (.25, 1)); l(sh(t, .6), 1.4, (.75, 0), (.75, 1))
    e(sh(t, 1.30), .5, .25, .16, .22); e(sh(t, 1.18), .5, .93, .15, .10)
    for i in range(9):
        v = rng.random(); l(sh(t, .72), 1.4, (rng.random(), v), (rng.random(), v + .05))
    p, l, e, f = R("arm")
    f(c); l(sh(c, .6), 1.4, (.05, 0), (.05, 1)); l(sh(c, .5), 2, (0, .95), (1, .95))
    for i in range(9):
        v = .3 + .6 * rng.random(); l(sh(c, .68), 1.6, (rng.random() * .5, v), (.5 + rng.random() * .5, v + .07))
    p, l, e, f = R("hand")
    f(skin)
    for u in (.2, .35, .5, .65, .8):
        l(sh(skin, .6), 1, (u, .55), (u, 1))
    p, l, e, f = R("boot")
    bt = o["boots"]
    f(bt); d.rectangle([192 * S, (96 + 56) * S, 256 * S, 160 * S], fill=sh(bt, .4))
    for v in (.12, .24, .36, .48):
        l(sh(bt, 2.0), 1, (.42, v), (.58, v + .05)); l(sh(bt, 2.0), 1, (.58, v), (.42, v + .05))
    p, l, e, f = R("gun")
    f((58, 60, 66)); l((110, 112, 120), 2, (0, .06), (1, .06)); l((25, 25, 28), 2, (0, .3), (1, .3)); p((78, 46, 26), (0, .6), (1, .6), (1, 1), (0, 1))
    # zabrudzenie, zagniecenia, krew i sól
    a = np.asarray(im.resize((512, 512), Image.BOX), np.float32)
    n1, n2, n3 = noise(rng, 512, 512, 24), noise(rng, 512, 512, 9), noise(rng, 512, 512, 70, 2)
    a = a * (.62 + .45 * n1 + .28 * n3)[..., None]
    if zed or o.get("dead"):
        k = np.clip((n2 - .57) * 5 + (n1 - .5) * 1.2, 0, 1)[..., None] * o.get("blood", .8)
        k[:192, :256] *= .35
        a = a * (1 - k) + np.array([50, 11, 9], np.float32) * (.6 + .6 * n1)[..., None] * k
    if zed:
        k = np.clip((noise(rng, 512, 512, 17) - .60) * 6 + (n3 - .5), 0, 1)[..., None] * .55  # skorupa soli na skórze i ubraniu
        k[:180, 90:166] *= .25
        a = a * (1 - k) + np.array([176, 180, 172], np.float32) * (.7 + .4 * n3)[..., None] * k
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((256, 256), Image.BOX)
    im = im.quantize(128, dither=Image.Dither.NONE).convert("RGB")
    path = os.path.join(OUT, name + ".png")
    im.save(path)
    return path


# --------------------------------------------------------------- animacje ---
RAD = {"foot": .03, "shin": .055, "thigh": .07, "hand": .03, "fore": .045, "arm": .06, "head": .09, "chest": .12, "hips": .11, "spine": .11, "neck": .07}


class Animator:
    def __init__(self, arm):
        self.arm = arm
        self.rest = {b.name: b.matrix_local.to_3x3() for b in arm.data.bones}
        for p in arm.pose.bones:
            p.rotation_mode = "QUATERNION"
        arm.animation_data_create()

    def solve(self, pose):
        """Kinematyka prosta w osiach świata, używana do oparcia postaci o ziemię."""
        M, low = {}, 9.0
        for n, (p, a, b) in SKELETON.items():
            r = Matrix.Identity(3)
            x, y, z = pose.get(n, (0, 0, 0))
            for ang, ax in ((x, "X"), (y, "Y"), (z, "Z")):
                r = Matrix.Rotation(math.radians(ang), 3, ax) @ r
            if p is None:
                M[n] = (r, a.copy())
            else:
                pr, ph = M[p]
                M[n] = (pr @ r, ph + pr @ (a - SKELETON[p][1]))
            R_, h = M[n]
            rad = RAD[n.split(".")[0]]
            low = min(low, (h + R_ @ (b - a)).z - rad)
            if n.startswith("foot"):
                low = min(low, (h + R_ @ Vector((0, .07, -.09))).z, (h + R_ @ Vector((0, -.19, -.09))).z)
        return low

    def make(self, name, keys, loop=False):
        """keys: [(sekunda, poza)], poza: {kość: (x, y, z)}; "at": przesunięcie bioder, "air": wysokość nad ziemią."""
        act = bpy.data.actions.new(name)
        ad = self.arm.animation_data
        ad.action = act
        last = {}
        for t, pose in keys:
            fr = 1 + t * FPS
            for pb in self.arm.pose.bones:
                r = Matrix.Identity(3)
                for ang, ax in zip(pose.get(pb.name, (0, 0, 0)), "XYZ"):
                    r = Matrix.Rotation(math.radians(ang), 3, ax) @ r
                B = self.rest[pb.name]
                q = (B.inverted() @ r @ B).to_quaternion()
                if pb.name in last and last[pb.name].dot(q) < 0:
                    q.negate()
                last[pb.name] = q.copy()
                pb.rotation_quaternion = q
                pb.keyframe_insert("rotation_quaternion", frame=fr)
            x, y = pose.get("at", (0, 0))
            off = Vector((x, y, -self.solve(pose) + pose.get("air", 0)))
            hb = self.arm.pose.bones["hips"]
            hb.location = self.rest["hips"].inverted() @ off
            hb.keyframe_insert("location", frame=fr)
        tr = ad.nla_tracks.new()
        tr.name = name
        st = tr.strips.new(name, 1, act)
        st.name = name
        ad.action = None
        tr.mute = True


def mir(pose):
    out = {}
    for k, v in pose.items():
        if k in ("at", "air"):
            out[k] = v; continue
        k2 = k[:-1] + {"L": "R", "R": "L"}[k[-1]] if k[-2:] in (".L", ".R") else k
        out[k2] = (v[0], -v[1], -v[2])
    return out


def merge(*ps):
    out = {}
    for p in ps:
        out.update(p)
    return out


def add(p, q):
    out = dict(p)
    for k, v in q.items():
        out[k] = tuple(a + b for a, b in zip(out.get(k, (0,) * len(v)), v)) if isinstance(v, tuple) else v
    return out


def leg(ph, swing, knee, off=0.0):
    ph %= 2 * math.pi
    c = math.cos(ph)
    k = 6 + knee * math.exp(-((ph - 1.42 * math.pi) / (.27 * math.pi)) ** 2) + 9 * math.exp(-((ph - .3 * math.pi) / .6) ** 2)
    th = -(swing * c + off)
    ft = -(th + k) * .75 + 16 * math.exp(-((ph - 1.05 * math.pi) / .5) ** 2) - 8 * math.exp(-(min(ph, 2 * math.pi - ph) / .5) ** 2)
    return th, k, ft


def gait(dur, swing, knee, arm, elbow, lean, twist, off=4, air=0.0, base=None, n=12):
    keys = []
    for i in range(n + 1):
        p = 2 * math.pi * i / n
        l, r = leg(p, swing, knee, off), leg(p + math.pi, swing, knee, off)
        c, s = math.cos(p), math.sin(p)
        q = {"thigh.L": (l[0], -1, 0), "shin.L": (l[1], 0, 0), "foot.L": (l[2], 0, 0), "thigh.R": (r[0], 1, 0), "shin.R": (r[1], 0, 0), "foot.R": (r[2], 0, 0),
             "hips": (lean * .3, 2.2 * s, -twist * c * .6), "spine": (lean * .4, -1.2 * s, twist * c * .6), "chest": (lean * .3, -1 * s, twist * c), "head": (-lean * .7, 0, -twist * c),
             "arm.L": (arm * c + 3, -5, 0), "arm.R": (-arm * c + 3, 5, 0), "fore.L": (-elbow - arm * .45 * max(0, -c), 0, 0), "fore.R": (-elbow - arm * .45 * max(0, c), 0, 0)}
        if air:
            q["air"] = air * max(0, math.sin(2 * p + .9)) ** 1.0
        if base:
            q = base(q, p)
        keys.append((dur * i / n, q))
    return keys


STAND = {"arm.L": (2, -4, 0), "arm.R": (2, 4, 0), "fore.L": (-14, 0, 0), "fore.R": (-14, 0, 0), "thigh.L": (-3, -3, 0), "thigh.R": (2, 3, 0),
         "shin.L": (5, 0, 0), "shin.R": (4, 0, 0), "foot.L": (-2, 0, 8), "foot.R": (-6, 0, -10), "chest": (2, 0, 0), "head": (1, 0, 0)}
AIM = {"chest": (4, 0, 9), "spine": (2, 0, 6), "head": (0, 0, -13), "arm.R": (-84, 0, 17), "fore.R": (-6, 0, 6), "hand.R": (0, 0, 0),
       "arm.L": (-76, 0, -30), "fore.L": (-22, 0, -38), "thigh.L": (-16, -4, 0), "shin.L": (17, 0, 0), "foot.L": (-1, 0, 4),
       "thigh.R": (10, 6, -10), "shin.R": (9, 0, 0), "foot.R": (-19, 0, -14)}
LIE_BACK = {"hips": (-88, 0, 0), "spine": (-2, 0, 0), "chest": (2, 0, 4), "head": (-6, 0, 34), "arm.L": (-6, -58, 0), "arm.R": (-10, 34, 0), "fore.L": (-34, 0, 0), "fore.R": (-12, 0, 0),
            "thigh.L": (-14, -9, 0), "shin.L": (28, 0, 0), "thigh.R": (0, 12, 0), "shin.R": (6, 0, 0), "foot.L": (30, 0, 20), "foot.R": (30, 0, -24)}
LIE_FRONT = {"hips": (86, 0, 0), "spine": (2, 0, 0), "chest": (0, 0, 0), "head": (-4, 0, 48), "arm.L": (-150, -28, 0), "arm.R": (-20, 24, 0), "fore.L": (-24, 0, 0), "fore.R": (-20, 0, 0),
             "thigh.L": (2, -10, 0), "thigh.R": (-4, 8, 0), "shin.L": (4, 0, 0), "shin.R": (12, 0, 0), "foot.L": (50, 0, 0), "foot.R": (50, 0, 0)}


def hero_anims(A):
    br = {"chest": (2.2, 0, 0), "arm.L": (1, -1.2, 0), "arm.R": (1, 1.2, 0), "head": (-1.4, 0, 0)}
    A.make("idle", [(0, STAND), (1.4, add(STAND, br)), (2.8, STAND)])
    A.make("walk", gait(1.0, 23, 48, 20, 14, 4, 5))
    A.make("run", gait(.66, 38, 88, 40, 72, 15, 9, 9, .05))
    A.make("back", [(1.1 - t * 1.1, p) for t, p in gait(1.0, 16, 34, 12, 16, -2, 3)][::-1])
    limp = lambda q, p: add(merge(q, {"arm.L": (-20, 6, 26), "fore.L": (-74, 0, -52)}), {"spine": (12, 4 + 4 * math.sin(p), 0), "head": (6, 0, 0)})
    A.make("limp", gait(1.25, 16, 30, 9, 16, 9, 4, 4, 0, limp))
    A.make("idle_hurt", [(0, limp(STAND, 0)), (1.0, add(limp(STAND, 0), {"chest": (4, 0, 0), "head": (3, 0, 0)})), (2.0, limp(STAND, 0))])
    A.make("aim", [(0, STAND), (.12, add(AIM, {"arm.R": (30, 0, 0), "arm.L": (26, 0, 0)})), (.26, AIM)])
    A.make("aim_idle", [(0, AIM), (.8, add(AIM, {"chest": (1, 0, 0), "arm.R": (-1, 0, 0)})), (1.6, AIM)])
    A.make("shoot", [(0, AIM), (.05, add(AIM, {"arm.R": (-19, 0, 0), "arm.L": (-15, 0, 0), "fore.R": (-9, 0, 0), "chest": (-5, 0, 0), "head": (-3, 0, 0)})), (.2, add(AIM, {"arm.R": (-7, 0, 0), "arm.L": (-5, 0, 0)})), (.42, AIM)])
    up, down = {"arm.R": (44, 0, 0), "arm.L": (36, 0, 0), "head": (22, 0, 0)}, {"arm.R": (-42, 0, 0), "arm.L": (-40, 0, 0), "head": (-18, 0, 0)}
    A.make("shoot_down", [(0, add(AIM, up)), (.05, add(AIM, add(up, {"arm.R": (-19, 0, 0), "arm.L": (-15, 0, 0)}))), (.42, add(AIM, up))])
    ld = add(AIM, {"arm.R": (34, 0, 6), "fore.R": (-44, 0, 20), "arm.L": (30, 0, 4), "fore.L": (-46, 0, -14), "head": (26, 0, 0)})
    A.make("reload", [(0, AIM), (.25, ld), (.55, add(ld, {"arm.L": (22, 0, 0)})), (.85, ld), (1.1, add(ld, {"arm.L": (18, 0, 0)})), (1.35, ld), (1.6, AIM)])
    A.make("hurt", [(0, STAND), (.10, add(STAND, {"spine": (20, 0, 12), "chest": (14, 0, 10), "head": (18, 0, 0), "arm.L": (-34, 0, 20), "fore.L": (-50, 0, 0), "arm.R": (20, 14, 0), "shin.L": (16, 0, 0), "thigh.L": (-14, 0, 0)})), (.5, STAND)])
    g = add(STAND, {"spine": (-10, 0, 0), "chest": (-12, 0, 0), "head": (-14, 0, 22), "arm.L": (-78, 0, -14), "arm.R": (-78, 0, 14), "fore.L": (-46, 0, 0), "fore.R": (-46, 0, 0), "thigh.R": (18, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (12, 0, 0)})
    A.make("grabbed", [(0, g), (.2, add(g, {"chest": (3, 7, 9), "head": (4, -9, -10), "arm.L": (8, 0, 0)})), (.4, add(g, {"chest": (-3, -6, -8), "head": (-4, 9, 8), "arm.R": (9, 0, 0)})), (.6, g)])
    sh = add(AIM, {"spine": (14, 0, 0), "arm.R": (-4, 0, 0), "arm.L": (-8, 0, 22), "fore.R": (6, 0, 0), "fore.L": (18, 0, 30)})
    A.make("push", [(0, g), (.16, sh), (.4, sh), (.6, STAND)])
    kn = {"hips": (6, 0, 0), "spine": (20, 0, 0), "chest": (14, 0, 6), "head": (24, 0, 0), "thigh.L": (-60, 0, 0), "shin.L": (120, 0, 0), "foot.L": (30, 0, 0), "thigh.R": (-30, 0, 0), "shin.R": (112, 0, 0), "foot.R": (40, 0, 0),
          "arm.L": (-30, 0, 24), "fore.L": (-80, 0, -30), "arm.R": (10, 8, 0), "fore.R": (-30, 0, 0)}
    A.make("death", [(0, STAND), (.5, kn), (1.1, add(kn, {"spine": (8, 0, 0), "head": (10, 0, 0)})), (1.55, add(LIE_FRONT, {"hips": (-18, 0, 0)})), (1.7, LIE_FRONT), (3.0, LIE_FRONT)])
    cr = {"hips": (12, 0, 0), "spine": (18, 0, 0), "chest": (10, 0, -8), "head": (10, 0, 0), "thigh.L": (-96, -4, 0), "shin.L": (108, 0, 0), "foot.L": (-24, 0, 0), "thigh.R": (-36, 6, 0), "shin.R": (124, 0, 0), "foot.R": (10, 0, 0),
          "arm.R": (-52, 0, 8), "fore.R": (-20, 0, 0), "arm.L": (-34, 0, 0), "fore.L": (-62, 0, -30)}
    A.make("pickup", [(0, STAND), (.35, cr), (.8, cr), (1.15, STAND)])


def zombie_anims(A):
    Z = {"hips": (2, 0, 0), "spine": (9, 5, 0), "chest": (8, 4, -6), "neck": (6, 0, 0), "head": (-2, 17, 8), "arm.L": (-14, -5, 0), "fore.L": (-26, 0, 0), "arm.R": (-4, 7, 0), "fore.R": (-12, 0, 0), "hand.L": (20, 0, 0), "hand.R": (12, 0, 0),
         "thigh.L": (-9, -4, 0), "shin.L": (14, 0, 0), "foot.L": (-5, 0, 6), "thigh.R": (4, 5, 0), "shin.R": (8, 0, 0), "foot.R": (-12, 0, -22)}
    A.make("idle", [(0, Z), (1.1, add(Z, {"spine": (3, -5, 3), "head": (6, -7, -4), "arm.L": (5, 0, 0)})), (2.1, add(Z, {"spine": (-1, 4, -2), "head": (2, 5, 7)})), (3.0, Z)])

    def walk(q, p):
        s, c = math.sin(p), math.cos(p)
        q = merge(q, {"arm.L": (-58 + 5 * s, -3, 0), "fore.L": (-16 + 6 * c, 0, 0), "hand.L": (24, 0, 0), "arm.R": (-34 - 5 * s, 3, 0), "fore.R": (-22, 0, 0), "hand.R": (26, 0, 0)})
        return add(q, {"spine": (6, 5 * s, 0), "chest": (6, 4 * s, 4 * c), "head": (6, 13 - 5 * s, 6 * c), "foot.R": (0, 0, -24), "thigh.R": (0, 4, 0)})
    A.make("walk", gait(1.7, 14, 20, 0, 0, 6, 5, 5, 0, walk))
    R_ = add(Z, {"arm.L": (-72, 0, -6), "arm.R": (-82, 0, 6), "fore.L": (4, 0, 0), "fore.R": (-6, 0, 0), "spine": (8, -4, 0), "head": (-10, -8, 0)})
    A.make("lunge", [(0, Z), (.32, R_), (.6, add(R_, {"spine": (12, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (12, 0, 0)}))])
    B = add(R_, {"spine": (12, 0, 0), "fore.L": (-34, 0, -22), "fore.R": (-34, 0, 22), "arm.L": (10, 0, -6), "arm.R": (14, 0, 6)})
    A.make("bite", [(0, B), (.18, add(B, {"head": (24, 9, 10), "chest": (6, 0, 0)})), (.34, add(B, {"head": (4, -9, -12)})), (.5, add(B, {"head": (22, -5, 7), "chest": (5, 0, 0)})), (.68, B)])
    A.make("hit", [(0, Z), (.09, add(Z, {"spine": (-20, 0, 12), "chest": (-20, 0, 14), "head": (-26, 0, 0), "arm.L": (-26, -22, 0), "arm.R": (-20, 20, 0), "thigh.R": (12, 0, 0)})), (.55, Z)])
    A.make("death", [(0, Z), (.12, add(Z, {"spine": (-22, 0, 0), "chest": (-18, 0, 0), "head": (-24, 0, 0), "arm.L": (-40, -20, 0), "arm.R": (-34, 20, 0)})),
                     (.5, merge(add(Z, {"hips": (-28, 0, 0), "spine": (-14, 0, 0), "arm.L": (-60, -24, 0), "arm.R": (-52, 26, 0)}), {"at": (0, .16)})),
                     (.86, merge(LIE_BACK, {"at": (0, .55)})), (.98, merge(add(LIE_BACK, {"spine": (7, 0, 0), "head": (10, 0, 0), "shin.L": (12, 0, 0)}), {"at": (0, .55), "air": .03})), (1.12, merge(LIE_BACK, {"at": (0, .55)})), (2.0, merge(LIE_BACK, {"at": (0, .55)}))])
    F = {"hips": (30, 0, 0), "spine": (26, 0, 0), "chest": (22, 0, 0), "neck": (8, 0, 0), "head": (14, 6, 0), "thigh.L": (-92, -12, 0), "shin.L": (126, 0, 0), "foot.L": (44, 0, 0), "thigh.R": (-84, 12, 0), "shin.R": (122, 0, 0), "foot.R": (44, 0, 0),
         "arm.L": (-62, 8, 0), "fore.L": (-34, 0, 0), "arm.R": (-66, -8, 0), "fore.R": (-30, 0, 0)}
    A.make("feed", [(0, F), (.3, add(F, {"head": (12, -9, 9), "arm.L": (-7, 0, 0), "chest": (4, 0, 0)})), (.55, add(F, {"head": (-7, 7, -7), "arm.R": (-12, 0, 0), "fore.R": (-22, 0, 0)})), (.85, add(F, {"head": (9, 9, 5), "chest": (3, 3, 0)})), (1.2, F)])
    T = add(F, {"spine": (-18, 0, -16), "chest": (-16, 0, -22), "neck": (-14, 0, -18), "head": (-26, -10, -42), "arm.L": (16, 0, 0), "arm.R": (20, 0, 0)})
    A.make("turn_head", [(0, F), (.5, add(F, {"spine": (-10, 0, 0), "head": (-14, 0, 0)})), (1.5, T), (2.6, add(T, {"head": (-3, 7, 3)}))])
    U = {"hips": (26, 0, 0), "spine": (26, 6, 0), "chest": (14, 0, 0), "head": (-12, 16, 0), "thigh.L": (-98, -6, 0), "shin.L": (96, 0, 0), "foot.L": (-20, 0, 0), "thigh.R": (-34, 6, 0), "shin.R": (104, 0, 0), "foot.R": (34, 0, 0), "arm.L": (-24, -8, 0), "fore.L": (-20, 0, 0), "arm.R": (-46, 8, 0), "fore.R": (-10, 0, 0)}
    A.make("rise", [(0, T), (.6, F), (1.3, U), (2.1, add(Z, {"spine": (24, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (26, 0, 0), "head": (16, 0, 0)})), (2.8, Z)])


def corpse_anims(A):
    sit = {"hips": (-24, 0, 0), "spine": (6, 3, 0), "chest": (10, 5, 0), "neck": (14, 0, 0), "head": (24, 14, 10), "thigh.L": (-64, -10, 0), "shin.L": (8, 0, 0), "foot.L": (14, 0, 24), "thigh.R": (-84, 12, 0), "shin.R": (46, 0, 0), "foot.R": (8, 0, -14),
           "arm.L": (10, -16, 0), "fore.L": (-14, 0, 0), "arm.R": (-14, 8, 0), "fore.R": (-34, 0, 22)}
    A.make("sit", [(0, sit), (1, sit)])
    A.make("lie", [(0, LIE_BACK), (1, LIE_BACK)])


CHARS = {
    "hero": dict(anims=hero_anims, gun=True, coat=True, seed=3, skin=(202, 154, 124), hairc=(48, 34, 26), hair=[7, 7, 6, 4, 2, 2],
                 top=(88, 56, 36), shirt=(112, 118, 124), pants=(52, 68, 96), belt=(40, 26, 18), boots=(46, 34, 28)),
    "zombie": dict(anims=zombie_anims, zombie=True, seed=8, skin=(134, 144, 122), hairc=(64, 58, 48), hair=[6, 5, 4, 3, 1, 1], fat=1.04,
                   top=(140, 132, 112), shirt=(120, 110, 90), braces=(58, 36, 26), pants=(74, 62, 48), belt=(74, 62, 48), boots=(38, 30, 26)),
    "dockworker": dict(anims=corpse_anims, dead=True, coat=True, long=.14, hat=True, hatc=(126, 100, 40), seed=5, blood=.95, skin=(160, 150, 138), hairc=(80, 70, 60), hair=None, fat=1.12,
                       top=(132, 106, 42), shirt=(60, 66, 74), pants=(48, 50, 54), belt=(30, 26, 22), boots=(30, 34, 32)),
    "townsman": dict(anims=corpse_anims, dead=True, seed=6, blood=1.0, skin=(158, 140, 126), hairc=(96, 72, 44), hair=[7, 7, 6, 4, 2, 2],
                     top=(74, 84, 74), shirt=(150, 146, 130), pants=(56, 50, 46), belt=(30, 24, 20), boots=(34, 26, 22)),
}


def main(only):
    os.makedirs(OUT, exist_ok=True)
    for name, o in CHARS.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = FPS
        ad = bpy.data.armatures.new("rig")
        arm = bpy.data.objects.new("rig", ad)
        bpy.context.scene.collection.objects.link(arm)
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        for n, (p, a, b) in SKELETON.items():
            e = ad.edit_bones.new(n)
            e.head, e.tail = a, b
            if p:
                e.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT")
        mat = bpy.data.materials.new(name)
        if mat.node_tree is None:
            mat.use_nodes = True
        nt = mat.node_tree
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(paint(name, o))
        nt.links.new(tx.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
        body = make_body(o).build("body", mat, arm)
        if o.get("gun"):
            make_gun().build("gun", mat, arm)
        o["anims"](Animator(arm))
        for t in arm.animation_data.nla_tracks:
            t.mute = False
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_animation_mode="NLA_TRACKS",
                                  export_image_format="NONE", export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
        body.data.calc_loop_triangles()
        print(name, "trójkąty:", len(body.data.loop_triangles), "animacje:", len(arm.animation_data.nla_tracks), flush=True)


main(sys.argv[1:])
