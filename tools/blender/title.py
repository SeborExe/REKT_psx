"""Ruchomy obraz do ekranu tytułowego: sztorm, brudny pomost i solny krzyż na skalistej wyspie.

    python title.py [--part 0/1] [--frames 0,24] [--fast] [--out KATALOG]
    python title.py --bolts            same pioruny (PNG, bez Blendera)

Zapisuje assets/menu/noc_00..71.webp, zapętlone fale, latarnię, łódź, trawę i szmaty na wietrze
(15 klatek na sekundę), oraz blysk_A_00..10.webp: te same chwile w świetle pioruna, z tymi, którzy
wtedy wychodzą z ciemności. Przezroczystość to niebo, które rysuje shaders/harbour.gdshader.
--part 1/2 liczy co drugą klatkę, więc dwa procesy mogą pracować obok siebie. lampa.json mówi shaderowi,
gdzie w każdej klatce jest latarnia.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from PIL import Image, ImageDraw, ImageFilter

import kit
import render
import world
from kit import beam, material, mesh, rod

MODELS = os.path.join(render.ROOT, "assets", "models")
W, H, FOV = 640, 480, 41
FRAMES, FPS = 72, 15          # jedna pętla to 4,8 sekundy
STRIKES = {"a": 2, "b": 26, "c": 50}  # od której klatki pętli zaczyna się dany błysk (tak samo w scripts/harbour.gd)
LONG = 11                     # ile klatek trwa błysk
EYE = Vector((-.75, -2.5, 1.80))
PITCH = 5.0
SEA = -.95
HERO = (1.28, 5.0)
POST = (.62, 5.45)
CROSS = (1.9, 30.0)
TAU = 2 * math.pi


# --------------------------------------------------------------- materiały ---
def rough(g, col, h, strength, dist, spec=.10):
    """Matowa, brudna powierzchnia: prawie bez połysku."""
    g.out(col, .96, g.bump(h, strength, dist))
    for n in g.t.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Specular IOR Level"].default_value = spec


def gray(g, k):
    return g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0]


@material
def rot(g, axis="x", c=(.115, .092, .068), blood=0.0):
    """Zbutwiałe drewno: głębokie słoje, zacieki, mech i błoto, a na pomoście stara krew."""
    pos = g.pos()
    rnd = g.n("ObjectInfo").outputs["Random"]
    s = {"x": (1.1, 26, 26), "y": (26, 1.1, 26), "z": (26, 26, 1.1)}[axis]
    vec = g.n("VectorMath", {0: g.scaled(pos, s), 1: g.n("CombineXYZ", {0: g.math("MULTIPLY", rnd, 37), 1: g.math("MULTIPLY", rnd, 91)}).outputs[0]}, operation="ADD").outputs[0]
    grain, fine, big = g.noise(vec, 1.0, 8, .72), g.noise(pos, 60, 4, .7), g.noise(pos, 1.7, 8, .7)
    col = g.mix(1.0, c, gray(g, g.math("MULTIPLY", g.step(grain, .32, .72, .12, 1.25), g.step(rnd, 0, 1, .45, 1.2))), "MULTIPLY")
    col = g.mix(g.step(big, .50, .66, 0, .85), col, (.014, .011, .008))
    col = g.mix(g.step(g.noise(pos, 3.4, 9, .78), .57, .68, 0, .7), col, (.022, .030, .012))
    if blood:
        near = g.n("VectorMath", {0: g.scaled(pos, (1.4, .55, 0)), 1: (HERO[0] * 1.4 - .1, 4.3 * .55, 0)}, operation="DISTANCE").outputs[1]
        k = g.math("MULTIPLY", g.step(near, .45, 1.1, 1, 0), g.step(g.noise(g.scaled(pos, (4, 1.3, 1)), 1.4, 9, .74), .44, .54))
        col = g.mix(k, col, (.075, .0015, .001))
    rough(g, col, g.math("ADD", grain, g.math("MULTIPLY", fine, .35)), 1.0, .035)


@material
def rock(g):
    """Skała i błoto: pęknięcia, brudna sól w szczelinach, ciemny mech."""
    pos = g.pos()
    a, b, c = g.noise(pos, .9, 10, .72), g.noise(pos, 5.5, 9, .75), g.noise(pos, 24, 5, .7)
    crack = g.n("TexVoronoi", {"Vector": g.mix(.22, pos, g.n("TexNoise", {"Vector": pos, "Scale": 1.6, "Detail": 6.0}).outputs[1]), "Scale": 1.5}, feature="DISTANCE_TO_EDGE").outputs[0]
    col = g.mix(1.0, (.082, .074, .064), gray(g, g.step(b, .30, .72, .18, 1.35)), "MULTIPLY")
    col = g.mix(g.step(a, .46, .60, 0, .9), col, (.020, .015, .010))
    col = g.mix(g.step(crack, .0, .05, .9, 0), col, (.006, .005, .005))
    col = g.mix(g.step(g.noise(pos, 2.3, 10, .8), .60, .70, 0, .55), col, (.20, .185, .155))
    h = g.math("ADD", g.math("ADD", g.math("MULTIPLY", b, 1.2), g.math("MULTIPLY", c, .35)), g.step(crack, 0, .09, 0, .5))
    rough(g, col, h, 1.0, .16)


@material
def storm_sea(g):
    """Czarna, zmącona woda. Piana leży tam, gdzie fala się łamie (atrybut foam z siatki)."""
    foam = g.n("Attribute", attribute_name="foam").outputs["Fac"]
    pos = g.pos()
    lace = g.noise(pos, 5.5, 10, .82)
    k = g.math("MULTIPLY", foam, g.step(lace, .52, .62))
    h = g.math("ADD", g.noise(g.scaled(pos, (1.6, 1.0, 1.0)), 4.5, 6, .66), g.math("MULTIPLY", g.noise(pos, 26, 5, .7), .30))
    g.out(g.mix(k, (.006, .010, .010), (.034, .040, .038)), g.step(k, 0, .5, .36, .95), g.bump(h, .9, .06))


@material
def rag(g, c=(.060, .047, .036)):
    pos = g.pos()
    rough(g, g.mix(g.step(g.noise(pos, 5, 8, .75), .46, .62), c, (.040, .004, .003)), g.noise(pos, 70, 3, .6), .8, .01)


@material
def straw(g):
    rough(g, g.mix(g.n("ObjectInfo").outputs["Random"], (.050, .043, .022), (.085, .064, .032)), g.noise(g.pos(), 50, 2), .2, .01)


def age(m, tint, roughness=.9, spec=.12):
    """Gotowy materiał z kit.py bez połysku i przyciemniony."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    s = b.inputs["Base Color"]
    if s.links:
        mul = nt.nodes.new("ShaderNodeMix")
        mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
        mul.inputs[0].default_value = 1
        nt.links.new(s.links[0].from_socket, mul.inputs[6])
        mul.inputs[7].default_value = (*tint, 1)
        nt.links.new(mul.outputs[2], s)
    b.inputs["Roughness"].default_value = roughness
    for l in list(b.inputs["Roughness"].links):
        nt.links.remove(l)
    b.inputs["Specular IOR Level"].default_value = spec


# ------------------------------------------------------------------ bryły ---
def plank(c, size, rng, mat, yaw=0.0, tilt=0.0, broken=False):
    """Deska z siatki: powyginana, z wyżłobionymi słojami i postrzępionymi końcami."""
    lx, ly, lz = size
    nx, ny = max(8, int(lx / .045)), 7
    u, v = np.meshgrid(np.linspace(-.5, .5, nx), np.linspace(-.5, .5, ny))
    x, y = u * lx, v * ly
    seed = rng.uniform(0, 99)
    jag = np.array([noise.noise((seed, k * 1.9, 0)) for k in range(ny)]) * (.34 if broken else .035)
    x = np.where(u > .5 - 6 / nx if broken else u > .49, x - np.abs(jag)[:, None] * (1.6 if broken else 1), x)
    y = y * (1 + .10 * np.array([noise.noise((seed + 7, q * 2.2, 1)) for q in x[0]])[None])
    top = np.array([[noise.noise((seed + p * 1.3, q * 46, 2)) * .009 + noise.noise((seed + p * 5, q * 9, 5)) * .010 for p, q in zip(r, s)] for r, s in zip(x, y)])
    top += .014 * np.sin(u * 3 + seed) * v * 2 - .010 * np.abs(v * 2) ** 6
    n = nx * ny
    verts = [(a, b, d) for a, b, d in zip(x.ravel(), y.ravel(), top.ravel())] + [(a, b, -lz) for a, b in zip(x.ravel(), y.ravel())]
    f = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            q = j * nx + i
            f += [(q, q + 1, q + nx + 1, q + nx), (n + q, n + q + nx, n + q + nx + 1, n + q + 1)]
    for i in range(nx - 1):
        q = (ny - 1) * nx + i
        f += [(i, n + i, n + i + 1, i + 1), (q, q + 1, n + q + 1, n + q)]
    for j in range(ny - 1):
        q = j * nx
        r = q + nx - 1
        f += [(q, q + nx, n + q + nx, n + q), (r, n + r, n + r + nx, r + nx)]
    m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(tilt), 4, "Y")
    return mesh(verts, f, mat, "plank", matrix=m)


def log(a, b, r, mat, seed=0):
    """Pal: nierówny, z rozszczepionym czubem."""
    a, b = Vector(a), Vector(b)
    n, seg = max(5, int((b - a).length / .10)), 16
    q = (b - a).to_track_quat("Z", "Y")
    v, f = [], []
    for j in range(n + 1):
        t = j / n
        for i in range(seg):
            w = TAU * i / seg
            d = Vector((math.cos(w), math.sin(w), 0))
            k = r * (1 + .22 * noise.noise((d.x * 2.4 + seed, d.y * 2.4, t * 1.2)) + .16 * noise.noise((d.x * 9 + seed, d.y * 9, t * .7)))
            up = (b - a).length * t + (.10 * noise.noise((d.x * 5, d.y * 5, seed)) if j == n else 0)
            v.append(a + q @ Vector((d.x * k, d.y * k, up)))
    for j in range(n):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    f.append(tuple(range(n * seg, n * seg + seg)))
    return mesh(v, f, mat, "log")


def ridged(x, y, s, seed):
    return noise.ridged_multi_fractal((x * s + seed, y * s, seed * .7), 1.0, 2.1, 6, 1.0, 2.0) / 2.6


def land(x, y):
    """Wysokość wyspy: skalny garb z urwistym brzegiem."""
    dx, dy = (x - CROSS[0] + .8) / 14.5, (y - CROSS[1] - 1) / 8.0
    r = math.hypot(dx, dy) + .20 * noise.noise((x * .23, y * .23, 3)) + .08 * noise.noise((x * .8, y * .8, 9))
    base = 1.75 * (1 - min(1, max(0, (r - .42) / .58)) ** 1.6) - 1.5 * max(0, r - .92) * 4
    return SEA + base + (ridged(x, y, .32, 4) - .5) * .95 * min(1, max(.12, r * 1.4)) + (ridged(x, y, 1.1, 8) - .5) * .26


def island():
    x0, x1, y0, y1 = CROSS[0] - 18, CROSS[0] + 18, CROSS[1] - 10, CROSS[1] + 9
    nx, ny = 300, 170
    xs, ys = np.linspace(x0, x1, nx), y0 + (y1 - y0) * np.linspace(0, 1, ny) ** 1.25
    v = [(x, y, land(x, y)) for y in ys for x in xs]
    f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    mesh(v, f, rock(), "island", True)
    rng = np.random.default_rng(5)
    for _ in range(95):  # głazy, głównie przy brzegu
        a, d = rng.uniform(0, TAU), rng.uniform(.55, 1.02)
        x, y = CROSS[0] - .8 + 14 * d * math.cos(a), CROSS[1] + 1 - 7.8 * d * abs(math.sin(a))
        boulder((x, y, land(x, y) + .02), rng.uniform(.12, .62) * (1.4 if d > .9 else 1), rng.uniform(0, 99))


def boulder(p, s, seed):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1, location=p)
    o = bpy.context.object
    co = np.empty(len(o.data.vertices) * 3, np.float32)
    o.data.vertices.foreach_get("co", co)
    out = []
    for c in co.reshape(-1, 3):
        c = Vector(c)
        k = 1 + .55 * noise.noise(c * 1.1 + Vector((seed, 0, 0))) + .22 * abs(noise.noise(c * 3.1 + Vector((0, seed, 0)))) + .06 * noise.noise(c * 9)
        out.append((c.x * k * 1.25, c.y * k, c.z * k * .72))
    o.data.vertices.foreach_set("co", np.array(out, np.float32).ravel())
    o.scale = (s, s, s)
    o.data.materials.append(rock())
    o.data.shade_smooth()
    return o


# ------------------------------------------------------------------- ruch ---
class Mover:
    """Siatka, której wierzchołki co klatkę liczy funkcja bend(punkty, faza pętli)."""
    def __init__(self, ob, bend):
        self.ob, self.bend = ob, bend
        ob.data = ob.data.copy()
        kit.anchor([ob])
        self.rest = np.empty(len(ob.data.vertices) * 3, np.float32)
        ob.data.vertices.foreach_get("co", self.rest)
        self.rest = self.rest.reshape(-1, 3)

    def pose(self, t):
        self.ob.data.vertices.foreach_set("co", self.bend(self.rest, t).astype(np.float32).ravel())
        self.ob.data.update()


def gust(t, shift=0.0):
    """Siła wiatru od 0,45 do 1,2, z pełną liczbą okresów w pętli."""
    p = TAU * (t + shift)
    return .82 + .22 * math.sin(p) + .13 * math.sin(3 * p + 1.1) + .05 * math.sin(7 * p + .4)


def sway(height, amount, seed, flutter=.25):
    """Drzewo albo trawa: czub wychyla się z wiatrem (w lewo), gałązki drżą."""
    def bend(v, t):
        k = np.clip(v[:, 2] / height, 0, 1.4) ** 2 * amount
        p = TAU * t
        shake = np.sin(p * 9 + v[:, 0] * 5 + v[:, 1] * 4 + v[:, 2] * 3 + seed) * flutter + np.sin(p * 14 + v[:, 2] * 7 + v[:, 0] * 9 + seed * 2) * flutter * .5
        g = gust(t, seed * .13) * 1.25 - .35
        out = v.copy()
        out[:, 0] -= k * (g + shake * .55)
        out[:, 1] += k * shake * .4
        out[:, 2] -= k * np.abs(g) * .22
        return out
    return bend


def cloth(at, width, length, seed, movers, strength=1.0, cols=9, rows=22):
    """Podarta szmata przywiązana u góry, łopocze na wietrze."""
    rng = np.random.default_rng(seed)
    cut = 1 - np.abs(np.array([noise.noise((seed + i * .9, 0, 0)) for i in range(cols)])) * .9
    v = [((i / (cols - 1) - .5) * width, 0, -(j / (rows - 1)) * length * cut[i]) for j in range(rows) for i in range(cols)]
    hole = {(int(rng.integers(5, rows - 2)), int(rng.integers(1, cols - 2))) for _ in range(9)}
    f = [(j * cols + i, j * cols + i + 1, (j + 1) * cols + i + 1, (j + 1) * cols + i) for j in range(rows - 1) for i in range(cols - 1) if (j, i) not in hole]
    ob = mesh(v, f, rag(), "rag", True, Matrix.Translation(at))

    def bend(r, t):
        s = -r[:, 2]
        a = np.clip(s / length, 0, 1)
        lift = (gust(t, seed * .21) * 1.15 - .12) * strength  # jak bardzo wiatr podnosi szmatę
        p = TAU * t
        wave = np.sin(p * 6 - s * 6.5 / length + seed + r[:, 0] * 3) * a * .20 + np.sin(p * 11 - s * 11 / length + seed * 3) * a ** 1.5 * .08
        ang = lift * (.35 + .65 * a) + wave * .8
        out = np.empty_like(r)
        out[:, 0] = r[:, 0] * (1 - .35 * a) - np.sin(ang) * s
        out[:, 1] = wave * length * .55 + r[:, 0] * .3 * a
        out[:, 2] = -np.cos(ang) * s
        return out
    movers.append(Mover(ob, bend))


class Sea:
    """Fale jako suma kilkudziesięciu sinusów. Każdy ma pełną liczbę okresów w pętli, więc obraz się zapętla."""
    def __init__(self):
        rng = np.random.default_rng(8)
        # siatka gęsta przy pomoście, rzadka przy horyzoncie
        d = np.concatenate([np.geomspace(1.6, 60, 420), np.geomspace(62, 900, 50)])
        a = np.linspace(-.62, .62, 380)
        dd, aa = np.meshgrid(d, a, indexing="ij")
        self.x, self.y, self.d = dd * np.tan(aa), dd, dd
        ny, nx = dd.shape
        v = np.stack([self.x, self.y, np.full_like(dd, SEA)], -1).reshape(-1, 3)
        q = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
        f = np.stack([q, q + 1, q + nx + 1, q + nx], 1)
        self.ob = mesh(v.tolist(), f.tolist(), storm_sea(), "sea", True)
        self.foam = self.ob.data.attributes.new("foam", "FLOAT", "POINT")
        self.waves = []
        for _ in range(64):
            l = math.exp(rng.uniform(math.log(.30), math.log(9.5)))
            k = TAU / l
            turns = max(1, round(math.sqrt(9.8 * k) * FRAMES / FPS / TAU))
            way = math.pi + rng.normal(-.35, .55)  # wiatr wieje w lewo i trochę do nas
            self.waves.append((k * math.cos(way), k * math.sin(way), turns, rng.uniform(0, TAU), .0125 * l ** .86 * rng.uniform(.6, 1.3), l))

    def pose(self, t):
        z, sx = np.zeros_like(self.x), np.zeros_like(self.x)
        ox, oy = np.zeros_like(z), np.zeros_like(z)
        cell = self.d * .0035
        for kx, ky, turns, ph, amp, l in self.waves:
            fade = np.clip(l / (cell * 5) - .6, 0, 1)  # drobne fale znikają, zanim zgubi je siatka
            p = kx * self.x + ky * self.y - TAU * turns * t + ph
            s, c = np.sin(p), np.cos(p)
            z += amp * fade * c
            q = amp * fade * s / math.hypot(kx, ky)
            ox -= q * kx * .9
            oy -= q * ky * .9
            sx += amp * fade * math.hypot(kx, ky) * c
        far = np.clip(1.4 - self.d / 90, .25, 1)
        co = np.stack([self.x + ox, self.y + oy, SEA + z * far], -1)
        self.ob.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
        foam = np.clip((sx - .95) * 1.8, 0, 1) + np.clip((z - .34) * 3, 0, 1) * .4
        # przybój: piana przy skałach i palach
        self.foam.data.foreach_set("value", np.clip(foam + self.shore * (.65 + .35 * np.sin(TAU * t * 2 + self.x * .9)), 0, 1).astype(np.float32).ravel())
        self.ob.data.update()

    def prepare(self):
        """Gdzie jest brzeg wyspy: tam zawsze jest trochę piany."""
        self.shore = np.zeros_like(self.x)
        near = (np.abs(self.x - CROSS[0]) < 19) & (np.abs(self.y - CROSS[1]) < 12)
        h = np.array([land(a, b) for a, b in zip(self.x[near], self.y[near])]) - SEA
        self.shore[near] = np.clip(1 - np.abs(h + .10) / .42, 0, 1)
        for px, py in ((.30, 2.6), (.30, 4.4), (.30, 6.1), (2.3, 6.1), (2.3, 4.4)):
            self.shore = np.maximum(self.shore, np.clip(1 - (np.hypot(self.x - px, self.y - py) - .12) / .30, 0, 1) * .8)


# ---------------------------------------------------------------- postacie ---
HELD = ("revolver", "knife", "pipe", "axe", "shotgun", "rifle", "antidote", "backpack", "bottle", "medicine", "molotov", "torch")  # to, co bohater w grze nosi albo bierze do ręki


class Figure:
    """Postać z gry. Ruch bierze z jej własnych animacji."""
    def __init__(self, model, weapon=""):
        old = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=os.path.join(MODELS, model + ".glb"))
        new = [o for o in bpy.data.objects if o not in old]
        self.rig = next(o for o in new if o.type == "ARMATURE")
        self.actions = {tr.name.split(".")[0]: tr.strips[0].action for tr in self.rig.animation_data.nla_tracks}
        for tr in self.rig.animation_data.nla_tracks:
            tr.mute = True
        m = bpy.data.materials.new(model)
        m.use_nodes = True
        nt = m.node_tree
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(os.path.join(MODELS, model + ".png"))
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        nt.links.new(t.outputs[0], b.inputs["Base Color"])
        age(m, (.50, .46, .44) if model == "hero" else (.72, .68, .66))
        self.meshes = []
        for o in new:
            if o.type != "MESH":
                continue
            o.data.materials.clear()
            o.data.materials.append(m)
            first = o.name.split(".")[0].split("_")[0]
            o.hide_render = o.name.startswith(("stump", "Ico")) or first in HELD and first != weapon
            if not o.hide_render:
                self.meshes.append(o)
        self.root = self.rig
        while self.root.parent:
            self.root = self.root.parent
        self.root.rotation_mode = "XYZ"

    def show(self, on):
        for o in self.meshes:
            o.hide_render = not on

    def stand(self, x, y, z, yaw):
        """yaw 0 patrzy w stronę kamery (na -Y)."""
        self.root.location, self.root.rotation_euler = (x, y, z), (0, 0, math.radians(yaw))

    def play(self, name, t):
        """t od 0 do 1 to cała animacja."""
        a = self.actions[name]
        self.rig.animation_data.action = a
        if a.slots:
            self.rig.animation_data.action_slot = a.slots[0]
        lo, hi = a.frame_range
        f = lo + (hi - lo) * (t % 1.0)
        bpy.context.scene.frame_set(int(f), subframe=f % 1.0)


# ------------------------------------------------------------------- scena ---
class Scene:
    def __init__(self, dead):
        rng = np.random.default_rng(12)
        self.movers = movers = []
        self.pier(rng)
        island()
        self.sea = Sea()
        self.sea.prepare()
        world.meat_cross(*CROSS)
        cross = bpy.context.scene.collection.objects[-1]
        cross.location.z = land(*CROSS) - .25
        cross.rotation_mode, cross.rotation_euler = "XYZ", (0, 0, math.radians(82))
        age(kit.flesh(), (.42, .36, .34), .82, .22)
        self.dress_island(rng)
        self.lantern()
        self.boat()
        cx, cy, top = *CROSS, cross.location.z
        for i, (dx, z, w, l) in enumerate(((-2.3, 6.1, .9, 2.6), (-1.2, 5.7, .6, 1.9), (1.7, 5.9, .8, 2.9), (2.5, 6.2, .5, 1.8), (.1, 4.4, .9, 2.3))):
            cloth((cx + dx, cy - .55, top + z), w, l, i + 1, movers, .85)
        cloth((POST[0], POST[1] - .10, 2.05), .16, .85, 9, movers, 1.1, 6, 18)
        self.hero = Figure("hero", "revolver")
        self.hero.stand(*HERO, .02, 180 + math.degrees(math.atan2(-(CROSS[0] - HERO[0]), CROSS[1] - HERO[1])))
        self.dead = {}
        if dead:
            for m in ("zombie", "zombie2", "zombie3", "zombie4", "zombie5", "butcher"):
                self.dead[m] = Figure(m)

    def pier(self, rng):
        deck = rot("x", blood=1.0)
        y = -1.2
        i = 0
        while y < 6.3:
            w = rng.uniform(.15, .235)
            missing = i in (17, 27)
            broken = i in (11, 21, 24, 30)
            if not missing:
                ln = rng.uniform(2.02, 2.28)
                plank((1.30 + rng.uniform(-.05, .05) - (.25 if broken else 0), y + w / 2, rng.uniform(-.012, .016)), (ln * (.72 if broken else 1), w - rng.uniform(.012, .035), .045), rng, deck, rng.uniform(-1.6, 1.6), rng.uniform(-.9, .9) + (2.2 if broken else 0), broken)
            y += w
            i += 1
        for x in (.45, 2.15):
            beam((x, -1.5, -.14), (x, 6.25, -.14), .13, rot("y", (.07, .055, .04)), .18)
        pile = rot("z", (.085, .068, .050))
        for k, (x, yy, h) in enumerate(((.30, 2.6, .30), (.30, 4.4, .62), (2.34, 4.35, .55), (2.34, 6.15, .85), (.27, 6.2, .42), (2.34, 2.5, .3))):
            log((x, yy, -3), (x + rng.uniform(-.05, .05), yy + rng.uniform(-.05, .05), h), .105, pile, k * 3.1)
        self.rope((.30, 4.4, .5), (.27, 6.2, .34), .22)
        self.rope((2.34, 4.35, .45), (2.34, 6.15, .72), .30)

    def rope(self, a, b, sag):
        a, b = Vector(a), Vector(b)
        n = 18
        pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
        ob = kit.sweep(pts, .03, .03, rag((.085, .068, .045)))
        mid, half = (a.y + b.y) / 2, abs(b.y - a.y) / 2

        def bend(v, t):
            k = np.clip(1 - ((v[:, 1] - mid) / half) ** 2, 0, 1)
            out = v.copy()
            s = math.sin(TAU * (3 * t) + a.x) * .6 + .5 * gust(t)
            out[:, 0] -= k * sag * .75 * s
            out[:, 2] += k * sag * .25 * abs(s)
            return out
        self.movers.append(Mover(ob, bend))

    def lantern(self):
        """Krzywy słup, a na haku latarnia, którą szarpie wiatr. Razem z nią chodzą cienie."""
        x, y = POST
        wd = rot("z", (.075, .058, .042))
        log((x, y, -.4), (x - .10, y + .02, 2.62), .070, wd, 40)
        beam((x - .22, y, 2.42), (x + .74, y - .04, 2.50), .075, rot("x", (.075, .058, .042)))
        beam((x - .06, y, 1.95), (x + .42, y - .02, 2.44), .05, wd)
        self.hook = bpy.data.objects.new("hook", None)
        self.hook.location = (x + .60, y - .04, 2.46)
        bpy.context.scene.collection.objects.link(self.hook)
        old = set(bpy.data.objects)
        rod((0, 0, 0), (0, 0, -.20), .008, kit.IRON())
        kit.lamp_head((0, 0, -.78), True, (1.0, .52, .17), 135)
        kit.anchor([o for o in bpy.data.objects if o not in old])
        for o in list(bpy.data.objects):
            if o not in old:
                o.parent = self.hook
        for m in {s for o in self.hook.children if o.type == "MESH" for s in o.data.materials}:
            if m.name.startswith("glow"):
                for n in m.node_tree.nodes:
                    if "Emission Strength" in n.inputs:
                        n.inputs["Emission Strength"].default_value = 1.7
        self.flame = next(o for o in self.hook.children if o.type == "LIGHT")
        self.flame.visible_glossy = False  # w wodzie odbija się tylko samo szkło

    def boat(self):
        old = set(bpy.data.objects)
        kit.boat(0, 0, 0, 0, 4.4, (.105, .040, .032))
        kit.anchor([o for o in bpy.data.objects if o not in old])
        self.hull = bpy.data.objects.new("hull", None)
        bpy.context.scene.collection.objects.link(self.hull)
        for o in list(bpy.data.objects):
            if o not in old and o is not self.hull:
                o.matrix_parent_inverse = Matrix.Identity(4)
                m = o.matrix_world.copy()
                o.parent = self.hull
                o.matrix_local = m
                for s in o.data.materials:
                    if not s.get("aged"):
                        age(s, (.55, .5, .45), .95)
                        s["aged"] = 1

    def dress_island(self, rng):
        wd = rot("z", (.060, .048, .036))
        for i, (dx, dy, h, lean) in enumerate(((-7.6, -1.5, 5.2, 1), (7.4, .5, 6.4, 4), (-10.6, 1.5, 4.0, 2), (4.6, 4.0, 5.4, 6))):  # martwe drzewa
            x, y = CROSS[0] + dx, CROSS[1] + dy
            kit.dead_tree(x, y, h, lean)
            t = bpy.context.scene.collection.objects[-1]
            t.location.z = land(x, y) - .1
            for m in t.data.materials:
                age(m, (.6, .55, .5), .97, .05) if not m.get("aged") else None
                m["aged"] = 1
            self.movers.append(Mover(t, sway(5.0, .42, i * 1.7)))
        for dx, dy, tx, ty, s in ((-3.6, -3.6, 9, -6, 1.0), (-5.4, -2.6, -14, 8, .85), (-1.7, -4.6, 5, 12, .8), (3.9, -3.7, -10, -5, 1.05), (5.7, -2.4, 17, 4, .9), (-8.9, -3.0, -8, 14, .8)):  # groby
            x, y = CROSS[0] + dx, CROSS[1] + dy
            m = Matrix.Translation((x, y, land(x, y) - .15)) @ Matrix.Rotation(math.radians(tx), 4, "Y") @ Matrix.Rotation(math.radians(ty), 4, "X")
            p = lambda a, b: m @ Vector((a * s, 0, b * s))
            beam(p(0, 0), p(0, 1.45), .13, wd, .07)
            beam(p(-.45, 1.0), p(.45, 1.04), .11, wd, .06)
        grass = [kit.flora.grass(k, 26, .55, .020, .20) for k in range(5)]
        for i in range(230):  # suche kępy: na wyspie i między deskami pomostu
            if i < 200:
                x, y = CROSS[0] + rng.uniform(-13, 12), CROSS[1] + rng.uniform(-7.5, 3)
                z, s = land(x, y), rng.uniform(.7, 1.7)
                if z < SEA + .45:
                    continue
            else:
                x, y, z, s = rng.choice([.30, .36, 2.22, 2.3]) + rng.uniform(-.05, .05), rng.uniform(1.4, 6.2), -.03, rng.uniform(.25, .60)
            v, f, _ = grass[i % 5][:3]
            ob = mesh([tuple(q) for q in v], [tuple(q) for q in f], straw(), "tuft", False, Matrix.Translation((x, y, z)) @ Matrix.Rotation(rng.uniform(0, 6), 4, "Z") @ Matrix.Scale(s, 4))
            turn = ob.matrix_world.to_euler().z

            def lean(r, t, turn=turn, seed=float(rng.uniform(0, 7))):
                k = np.clip(r[:, 2] / .55, 0, 1.3) ** 1.6 * .42
                g = gust(t, seed * .05) * 1.3 - .25 + .28 * np.sin(TAU * t * 8 + seed + r[:, 0] * 9)
                out = r.copy()
                out[:, 0] -= k * g * math.cos(turn)
                out[:, 1] += k * g * math.sin(turn)
                out[:, 2] -= k * np.abs(g) * .45
                return out
            self.movers.append(Mover(ob, lean))
        self.fires = []
        for dx, dy in ((-2.6, -2.6), (2.6, -2.4)):  # dwa ogniska na słupkach, które ulewa prawie gasi
            x, y = CROSS[0] + dx, CROSS[1] + dy
            z = land(x, y)
            log((x, y, z - .3), (x, y, z + .95), .15, wd, dx)
            fl = kit.lathe((x, y, z + .9), [(.16, 0), (.17, .10), (.08, .38), (.01, .62)], kit.glow((1.0, .30, .06), 5), 9)
            fl.visible_shadow = False
            self.fires.append((fl, kit.lamp((x, y, z + 1.45), (1.0, .34, .08), 210, .25, export=False)))
            self.fires[-1][1].visible_glossy = False

    def pose(self, frame):
        t = frame / FRAMES
        p = TAU * t
        for m in self.movers:
            m.pose(t)
        self.sea.pose(t)
        self.hook.rotation_euler = (.10 * math.sin(p * 5 + 1), .30 + .17 * math.sin(p * 3) + .09 * math.sin(p * 5 + .7), .25 * math.sin(p * 2))
        self.flame.data.energy = 135 * (1 + .14 * math.sin(p * 11) * math.sin(p * 4 + 1))
        self.hull.location = (-.62, 4.7, SEA - .10 + .10 * math.sin(p * 2 + .6) + .04 * math.sin(p * 5))
        self.hull.rotation_euler = (.075 * math.sin(p * 2 + 1.9), .13 * math.sin(p * 3 + .4), math.radians(-16) + .05 * math.sin(p))
        for i, (o, l) in enumerate(self.fires):
            k = 1 + .30 * math.sin(p * 7 + i * 2) + .22 * math.sin(p * 12 + i)
            o.scale = (1, 1, .75 * k)
            o.rotation_euler = (0, -.55 * gust(t, i * .1), 0)
            l.data.energy = 210 * k
        self.hero.play("idle", t)

    def haunt(self, strike, k):
        """Kto jest widoczny w danym błysku. k to klatka błysku."""
        c = CROSS
        plan = {
            "a": [("zombie", c[0] - 4.6, c[1] - 1.6, None, 12, "idle"), ("zombie2", c[0] + 3.0, c[1] - 1.2, None, -14, "idle"), ("zombie3", c[0] - 6.2, c[1] - 1.0, None, 25, "idle"),
                  ("zombie4", c[0] + 5.4, c[1] - .8, None, -20, "idle"), ("butcher", c[0] - 1.9, c[1] - 1.6, None, 0, "idle"), ("zombie5", c[0] - 3.4, c[1] - .6, None, 4, "idle")],
            "b": [("zombie", -1.0, 12.5, SEA - .95, 6, "walk"), ("zombie2", 2.9, 11.0, SEA - 1.05, -12, "walk"), ("zombie3", -3.4, 15.5, SEA - .85, 14, "walk"),
                  ("zombie4", .8, 16.5, SEA - .8, 2, "walk"), ("zombie5", 4.6, 15.0, SEA - .9, -16, "walk"), ("butcher", c[0] - .4, c[1] - 5.0, None, 0, "idle")],
            "c": [("zombie", -.55, 7.6, SEA - .85, 28, "walk"), ("zombie2", 2.95, 7.7, SEA - .75, -30, "walk"), ("zombie3", .35, 9.4, SEA - .95, 6, "walk"),
                  ("zombie4", -2.2, 9.6, SEA - .9, 20, "walk"), ("zombie5", 3.9, 10.5, SEA - 1.0, -20, "walk"), ("butcher", 1.5, 11.5, SEA - .9, -2, "walk")],
        }
        for m, f in self.dead.items():
            f.show(strike != "")
        for i, (m, x, y, z, yaw, anim) in enumerate(plan.get(strike, [])):
            f = self.dead[m]
            f.stand(x, y, land(x, y) - .05 if z is None else z, yaw)
            f.play(anim, .17 * i + k / FPS / (4.0 if anim == "idle" else 2.4))
        if strike:
            self.hero.play("idle", (STRIKES[strike] + k) / FRAMES)


# ------------------------------------------------------------- wywoływanie ---
def develop(rgb, alpha, z, flash):
    """Mgła, wywołanie, brudne i zimne kolory. Przezroczystość to niebo."""
    solid = np.maximum(alpha, 1e-3)[..., None]
    rgb = rgb / solid
    z = np.where(alpha > .02, np.minimum(z, 900), 900)
    f = (1 - np.exp(-np.maximum(z - 5, 0) * (.0125 if flash else .0165)))[..., None]
    mist = np.array([.060, .074, .088] if flash else [.0130, .0170, .0190], np.float32)
    rgb = rgb * (1.0 if flash else 1.75)
    x = render.tonemap(rgb * (1 - f) + mist * f)
    y = (x @ np.array([.3, .59, .11]))[..., None]
    x = y + (x - y) * (.62 if flash else .80)
    x = np.clip(x, 0, 1) ** 1.10
    blur = np.asarray(Image.fromarray((x * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255
    x = np.clip(x + .55 * (x - blur), 0, 1)  # ostre, chropowate krawędzie
    return Image.fromarray((np.dstack([x, np.clip(alpha, 0, 1)]) * 255 + .5).astype(np.uint8))


def bolts(out):
    """Trzy pioruny do shadera: biały rdzeń w kanale R, poświata w G."""
    for n, (seed, x0, x1, end) in enumerate(((3, .84, .70, .62), (21, .46, .33, .60), (9, .94, .985, .55))):
        rng, im = np.random.default_rng(seed), Image.new("L", (W * 2, H * 2))
        d = ImageDraw.Draw(im)

        def strike(a, b, width, depth):
            pts = [np.array(a, float), np.array(b, float)]
            for _ in range(7):
                pts = [q for p, e in zip(pts, pts[1:]) for q in (p, (p + e) / 2 + rng.normal(0, .115, 2) * np.linalg.norm(e - p))] + [pts[-1]]
            for i, (p, e) in enumerate(zip(pts, pts[1:])):
                d.line([tuple(p), tuple(e)], fill=255 if depth == 2 else 200 - 45 * (1 - depth), width=max(1, round(width * (1 - .45 * i / len(pts)))))
            if depth:
                for i in rng.integers(12, 110, 5 if depth == 2 else 2):
                    strike(pts[i], pts[i] + np.array([rng.uniform(-.17, .17) * W * 2, rng.uniform(.06, .22) * H * 2]), max(1, width // 2), depth - 1)
        strike((x0 * W * 2, -20), (x1 * W * 2, end * H * 2), 6, 2)
        core = np.asarray(im.resize((W, H), Image.BOX))
        glow = np.asarray(im.filter(ImageFilter.GaussianBlur(9)).resize((W, H)), np.float32) * 1.6 + np.asarray(im.filter(ImageFilter.GaussianBlur(60)).resize((W, H)), np.float32) * 3.5
        Image.fromarray(np.dstack([core, np.clip(glow, 0, 255).astype(np.uint8), core * 0])).save(os.path.join(out, "piorun_%d.png" % n))


def arg(name, default=""):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    out = arg("--out", os.path.join(render.ROOT, "assets", "menu"))
    os.makedirs(out, exist_ok=True)
    if "--bolts" in sys.argv:
        return bolts(out)
    if "--join" in sys.argv:
        return join(out)
    jobs = [("noc_%02d" % i, "", i) for i in range(FRAMES)] + [("blysk_%s_%02d" % (s, k), s, k) for s in STRIKES for k in range(LONG)]
    if arg("--frames"):
        want = arg("--frames").split(",")
        jobs = [j for j in jobs if j[0] in want]
    elif arg("--part"):
        a, b = map(int, arg("--part").split("/"))
        jobs = [j for i, j in enumerate(jobs) if i % b == a]
    if "--resume" in sys.argv:
        jobs = [j for j in jobs if not os.path.exists(os.path.join(out, j[0] + ".webp"))]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = render.setup(24 if "--fast" in sys.argv else 60)
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.film_transparent = True
    s.cycles.sample_clamp_indirect = 2
    s.cycles.use_animated_seed = False
    if arg("--threads"):
        s.render.threads_mode, s.render.threads = "FIXED", int(arg("--threads"))
    t0 = time.time()
    scene = Scene(any(j[1] for j in jobs))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera = cam
    cam.location = EYE
    cam.rotation_euler = (math.radians(90 + PITCH), math.radians(-1.6), 0)  # lekko przekrzywiony kadr
    cam.data.sensor_fit, cam.data.angle_y, cam.data.clip_end = "VERTICAL", math.radians(FOV), 1000
    moon = bpy.data.lights.new("moon", "SUN")
    moon.angle = math.radians(14)
    sun = bpy.data.objects.new("moon", moon)
    s.collection.objects.link(sun)
    sun.visible_glossy = False
    spark = bpy.data.lights.new("spark", "SUN")  # osobno odbicia na wodzie, żeby nie świeciła się cała zatoka
    glint = bpy.data.objects.new("spark", spark)
    s.collection.objects.link(glint)
    glint.visible_diffuse = False
    bg = next(n for n in s.world.node_tree.nodes if n.type == "BACKGROUND")
    fill = kit.lamp((-3, -2, 6), (.55, .68, 1.0), 0, 1.5, export=False)
    lamps = {}
    print("scena %.0fs" % (time.time() - t0), flush=True)
    for name, strike, k in jobs:
        t = time.time()
        scene.pose(STRIKES[strike] + k if strike else k)
        scene.haunt(strike, k)
        if strike:  # światło pioruna: ostre zza wyspy, słabsze odbite od chmur
            side = {"a": .30, "b": -.35, "c": .55}[strike]
            sun.rotation_euler = Vector((side, .75, .55)).to_track_quat("Z", "Y").to_euler()
            moon.color, moon.energy, moon.angle = (.72, .82, 1.0), 2.6, math.radians(3)
            bg.inputs[0].default_value, bg.inputs[1].default_value = (.42, .52, .70, 1), .115
            fill.data.energy = 1100
        else:
            sun.rotation_euler = Vector((.10, .90, .34)).to_track_quat("Z", "Y").to_euler()
            moon.color, moon.energy, moon.angle = (.50, .66, .85), .11, math.radians(14)
            bg.inputs[0].default_value, bg.inputs[1].default_value = (.38, .50, .60, 1), .020
            fill.data.energy = 85
        glint.rotation_euler = sun.rotation_euler
        spark.color, spark.energy, spark.angle = moon.color, (.16 if strike else .020), math.radians(5)
        bpy.context.view_layer.update()
        rgb, alpha, z = shoot(s, "/tmp/title_%d_%s.exr" % (os.getpid(), name))
        develop(rgb, alpha, z, bool(strike)).save(os.path.join(out, name + ".webp"), quality=90, alpha_quality=90, method=4)
        if not strike:
            q = cam.matrix_world.inverted() @ (scene.hook.matrix_world @ Vector((0, 0, -.56)))
            f = 1 / math.tan(math.radians(FOV) / 2)
            lamps[k] = (.5 + q.x / -q.z * f * H / W / 2, .5 - q.y / -q.z * f / 2)
        print("%s %.1fs" % (name, time.time() - t), flush=True)
    with open(os.path.join(out, "lampa_%s.json" % arg("--part", "x").replace("/", "_")), "w") as f:
        json.dump({k: [round(v, 4) for v in p] for k, p in lamps.items()}, f)
    join(out)


def join(out):
    """Położenia latarni ze wszystkich części w jednym pliku lampa.json. Kawałki znikają, gdy jest komplet."""
    parts = [os.path.join(out, n) for n in os.listdir(out) if n.startswith("lampa_")]
    lamps = {}
    for p in parts:
        with open(p) as f:
            lamps.update(json.load(f))
    if len(lamps) == FRAMES:
        with open(os.path.join(out, "lampa.json"), "w") as f:
            json.dump({str(k): lamps[str(k)] for k in range(FRAMES)}, f)
        for p in parts:
            os.remove(p)


def shoot(s, path):
    import OpenEXR
    s.render.filepath = path
    bpy.ops.render.render(write_still=True)
    path = path if os.path.exists(path) else path + ".exr"
    with OpenEXR.File(path, separate_channels=True) as f:
        ch = {k: v.pixels for p in f.parts for k, v in p.channels.items()}
        pick = lambda *ends: next(np.array(v, np.float32) for e in ends for k, v in ch.items() if k.endswith(e))
        rgb, alpha, z = np.stack([pick("Combined." + c) for c in "RGB"], -1), pick("Combined.A"), pick("Depth.Z", "Z.V", ".Z")
    os.remove(path)
    return rgb, alpha, z


if __name__ == "__main__":
    main()
