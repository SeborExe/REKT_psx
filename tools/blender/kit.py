"""Zestaw klocków do budowy Salt Town: materiały proceduralne, bryły, domy i rekwizyty.

Układ współrzędnych Blendera: X = wschód, Y = północ, Z = góra, jednostka = 1 metr.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

import flora

R = random.Random(1998)
_mats = {}


# --------------------------------------------------------------- materiały ---
class Graph:
    def __init__(self, mat):
        self.t = mat.node_tree
        self.t.nodes.clear()

    def n(self, kind, ins=None, **props):
        node = self.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items():
            setattr(node, k, v)
        for k, v in (ins or {}).items():
            self.put(node.inputs[k], v)
        return node

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, sock)
        else:
            if hasattr(sock.default_value, "__len__") and len(sock.default_value) == 4 and len(v) == 3:
                v = (*v, 1.0)
            sock.default_value = v

    def math(self, op, a, b=0.0):
        return self.n("Math", {0: a, 1: b}, operation=op).outputs[0]

    def mix(self, f, a, b, blend="MIX"):
        return self.n("Mix", {0: f, 6: a, 7: b}, data_type="RGBA", blend_type=blend).outputs[2]

    def noise(self, vec, scale, detail=4.0, rough=0.6):
        return self.n("TexNoise", {"Vector": vec, "Scale": scale, "Detail": detail,
                                   "Roughness": rough}).outputs[0]

    def step(self, v, lo, hi, a=0.0, b=1.0):
        return self.n("MapRange", {0: v, 1: lo, 2: hi, 3: a, 4: b}).outputs[0]

    def pos(self):
        return self.n("NewGeometry").outputs["Position"]

    def wall_uv(self, sx=1.0, sz=1.0):
        s = self.n("SeparateXYZ", {0: self.pos()})
        h = self.math("ADD", s.outputs[0], s.outputs[1])
        return self.n("CombineXYZ", {0: self.math("MULTIPLY", h, sx),
                                     1: self.math("MULTIPLY", s.outputs[2], sz)}).outputs[0]

    def height(self):
        return self.n("SeparateXYZ", {0: self.pos()}).outputs[2]

    def scaled(self, vec, s):
        return self.n("VectorMath", {0: vec, 1: s}, operation="MULTIPLY").outputs[0]

    def bump(self, h, strength=0.5, dist=0.03):
        return self.n("Bump", {"Height": h, "Strength": strength, "Distance": dist}).outputs[0]

    def out(self, color, rough=0.8, normal=None, metal=0.0, emit=None, estr=0.0):
        ins = {"Base Color": color, "Roughness": rough, "Metallic": metal}
        if normal is not None:
            ins["Normal"] = normal
        if emit is not None:
            ins["Emission Color"] = emit
            ins["Emission Strength"] = estr
        b = self.n("BsdfPrincipled", ins)
        o = self.n("OutputMaterial")
        self.t.links.new(b.outputs[0], o.inputs[0])


def material(fn):
    """Każdy wariant materiału powstaje raz i jest współdzielony."""
    def wrap(*a, **k):
        key = fn.__name__ + repr(a) + repr(sorted(k.items()))
        if key not in _mats:
            m = bpy.data.materials.new(fn.__name__)
            if m.node_tree is None:
                m.use_nodes = True
            fn(Graph(m), *a, **k)
            _mats[key] = m
        return _mats[key]
    return wrap


def _salted(g, col, top=0.7):
    """Biały nalot soli i ciemny zaciek przy ziemi, znak rozpoznawczy miasteczka."""
    h, nz = g.height(), g.noise(g.pos(), 2.3, 6.0, 0.7)
    dirt = g.step(g.math("SUBTRACT", h, g.math("MULTIPLY", nz, 2.2)), -0.6, 1.4, 0.45, 1.0)
    col = g.mix(1.0, col, g.n("CombineColor", {0: dirt, 1: dirt, 2: dirt}).outputs[0], "MULTIPLY")
    salt = g.step(g.math("SUBTRACT", h, g.math("MULTIPLY", nz, top)), -0.12, -0.26)
    return g.mix(salt, col, (0.62, 0.64, 0.64))


@material
def brick(g, a, b, mortar=(0.16, 0.15, 0.14), size=1.0):
    uv = g.wall_uv()
    t = g.n("TexBrick", {"Vector": uv, "Color1": a, "Color2": b, "Mortar": mortar, "Scale": 4.0 / size,
                         "Mortar Size": 0.022, "Mortar Smooth": 0.3, "Bias": 0.0,
                         "Brick Width": 0.95, "Row Height": 0.32})
    nz = g.noise(g.pos(), 1.1, 6.0, 0.7)
    dark = g.step(nz, 0.3, 0.7, 0.45, 1.15)
    col = g.mix(1.0, t.outputs[0], g.n("CombineColor", {0: dark, 1: dark, 2: dark}).outputs[0], "MULTIPLY")
    h = g.math("ADD", g.math("MULTIPLY", t.outputs[1], -1.0), g.math("MULTIPLY", g.noise(g.pos(), 25.0), 0.5))
    g.out(_salted(g, col), 0.85, g.bump(h, 0.7, 0.02))


@material
def plaster(g, c, under=(0.22, 0.10, 0.07), wear=0.60):
    pos = g.pos()
    big = g.noise(pos, 0.8, 8.0, 0.68)
    streak = g.noise(g.scaled(pos, (3.0, 3.0, 0.25)), 1.6, 5.0, 0.6)
    k = g.step(g.math("ADD", g.math("MULTIPLY", big, 0.5), g.math("MULTIPLY", streak, 0.7)), 0.4, 0.85, 0.35, 1.2)
    col = g.mix(1.0, c, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    br = g.n("TexBrick", {"Vector": g.wall_uv(), "Color1": under, "Color2": tuple(x * 0.6 for x in under),
                          "Mortar": (0.14, 0.13, 0.12), "Scale": 4.0, "Mortar Size": 0.022,
                          "Brick Width": 0.95, "Row Height": 0.32})
    chip = g.step(big, wear, wear + 0.02)
    col = g.mix(chip, col, br.outputs[0])
    h = g.math("SUBTRACT", g.math("MULTIPLY", g.noise(pos, 14.0), 0.25), chip)
    g.out(_salted(g, col), 0.9, g.bump(h, 0.6, 0.03))


@material
def planks(g, c, width=0.18, axis="z", gloss=0.75, wear=0.5):
    """Deski biegnące wzdłuż osi axis."""
    s = g.n("SeparateXYZ", {0: g.pos()})
    x, y, z = s.outputs
    along, across = {"z": (z, g.math("ADD", x, y)), "x": (x, g.math("ADD", y, z)),
                     "y": (y, g.math("ADD", x, z))}[axis]
    vec = g.n("CombineXYZ", {0: along, 1: across}).outputs[0]
    t = g.n("TexBrick", {"Vector": vec, "Color1": c, "Color2": tuple(v * 0.45 for v in c),
                         "Mortar": (0.008, 0.007, 0.006), "Scale": 1.0, "Mortar Size": 0.012,
                         "Mortar Smooth": 0.2, "Brick Width": 2.3, "Row Height": width})
    gv = g.n("CombineXYZ", {0: g.math("MULTIPLY", along, 1.2), 1: g.math("MULTIPLY", across, 22.0)}).outputs[0]
    grain = g.noise(gv, 1.6, 6.0, 0.7)
    k = g.step(grain, 0.3, 0.72, wear, 1.3)
    col = g.mix(1.0, t.outputs[0], g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    h = g.math("SUBTRACT", g.math("MULTIPLY", grain, 0.5), g.math("MULTIPLY", t.outputs[1], 2.0))
    g.out(col, gloss, g.bump(h, 0.7, 0.015))


@material
def old_deck(g, c=(0.150, 0.122, 0.092)):
    """Deski pomostu po latach nad wodą: poszarzałe, każda inna, z ciemnymi zaciekami, glonami i wyschniętą solą."""
    one, pos = g.n("NewGeometry").outputs["Random Per Island"], g.pos()
    grain = g.noise(g.scaled(pos, (26.0, 1.3, 26.0)), 1.6, 7.0, .74)
    k = g.math("ADD", g.math("MULTIPLY", one, .62), g.math("MULTIPLY", grain, .62))
    col = g.mix(g.step(k, .22, 1.05), tuple(v * .26 for v in c), tuple(v * 1.30 for v in c))
    crack = g.step(g.noise(g.scaled(pos, (34.0, .7, 34.0)), 1.0, 3.0, .6), .60, .66)  # pęknięcia wzdłuż słojów
    col = g.mix(g.math("MULTIPLY", crack, .85), col, (0.010, 0.008, 0.007))
    big, small = g.noise(pos, .75, 8.0, .74), g.noise(pos, 5.5, 7.0, .76)
    dirt = g.step(g.math("ADD", g.math("MULTIPLY", big, .75), g.math("MULTIPLY", small, .40)), .46, .63)
    col = g.mix(g.math("MULTIPLY", dirt, .88), col, (0.022, 0.018, 0.013))
    weed = g.step(g.math("ADD", g.noise(g.scaled(pos, (1.0, 1.0, .6)), .9, 7.0, .72), g.math("MULTIPLY", small, .22)), .66, .78)
    col = g.mix(g.math("MULTIPLY", weed, .72), col, (0.030, 0.042, 0.018))
    pale = g.step(g.noise(pos, 1.7, 9.0, .80), .62, .76, 0.0, .40)
    col = g.mix(pale, col, (0.250, 0.240, 0.215))
    h = g.math("SUBTRACT", grain, g.math("MULTIPLY", crack, .9))
    g.out(col, g.step(dirt, 0.0, 1.0, .92, .50), g.bump(h, .95, .02))


@material
def cobble(g, c=(0.13, 0.13, 0.14), scale=5.5, wet=0.55):
    pos = g.pos()
    wob = g.mix(0.06, pos, g.n("TexNoise", {"Vector": pos, "Scale": 3.0}).outputs[1])
    flat = g.scaled(wob, (1.0, 1.0, 0.0))
    edge = g.n("TexVoronoi", {"Vector": flat, "Scale": scale}, feature="DISTANCE_TO_EDGE").outputs[0]
    cell = g.n("TexVoronoi", {"Vector": flat, "Scale": scale}).outputs[1]
    gray = g.n("SeparateColor", {0: cell}).outputs[0]
    k = g.step(gray, 0.0, 1.0, 0.45, 1.5)
    col = g.mix(1.0, c, g.n("CombineColor", {0: k, 1: k, 2: g.math("MULTIPLY", k, 1.05)}).outputs[0], "MULTIPLY")
    gap = g.step(edge, 0.02, 0.09)
    col = g.mix(gap, (0.012, 0.012, 0.011), col)
    big = g.noise(pos, 0.45, 5.0, 0.6)
    pud = g.step(big, wet, wet + 0.08)
    salt = g.step(g.noise(pos, 0.7, 8.0, 0.75), 0.60, 0.72, 0.0, 0.55)
    col = g.mix(salt, col, (0.45, 0.47, 0.47))
    h = g.math("MULTIPLY", g.step(edge, 0.0, 0.16), g.math("SUBTRACT", 1.0, g.math("MULTIPLY", pud, 0.8)))
    g.out(col, g.step(pud, 0.0, 1.0, 0.55, 0.08), g.bump(h, 0.9, 0.05))


@material
def slabs(g, c=(0.17, 0.17, 0.17), w=1.4, r=0.7):
    pos = g.pos()
    t = g.n("TexBrick", {"Vector": pos, "Color1": c, "Color2": tuple(v * 0.6 for v in c), "Mortar": (0.02, 0.02, 0.02),
                         "Scale": 1.0, "Mortar Size": 0.018, "Mortar Smooth": 0.3, "Brick Width": w, "Row Height": r})
    nz = g.noise(pos, 2.2, 8.0, 0.7)
    k = g.step(nz, 0.3, 0.7, 0.5, 1.3)
    col = g.mix(1.0, t.outputs[0], g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    salt = g.step(g.noise(pos, 0.6, 8.0, 0.75), 0.58, 0.70, 0.0, 0.6)
    col = g.mix(salt, col, (0.5, 0.52, 0.52))
    pud = g.step(g.noise(pos, 0.4, 4.0), 0.53, 0.6)
    h = g.math("SUBTRACT", g.math("MULTIPLY", nz, 0.6), g.math("MULTIPLY", t.outputs[1], 1.5))
    g.out(col, g.step(pud, 0.0, 1.0, 0.6, 0.1), g.bump(h, g.step(pud, 0.0, 1.0, 0.7, 0.05), 0.02))


@material
def stone(g, c=(0.2, 0.19, 0.18), size=1.0, salted=True):
    t = g.n("TexBrick", {"Vector": g.wall_uv(), "Color1": c, "Color2": tuple(v * 0.62 for v in c),
                         "Mortar": (0.04, 0.04, 0.04), "Scale": 1.0 / size, "Mortar Size": 0.015,
                         "Mortar Smooth": 0.4, "Brick Width": 0.7, "Row Height": 0.35})
    nz = g.noise(g.pos(), 2.0, 8.0, 0.7)
    k = g.step(nz, 0.3, 0.72, 0.45, 1.3)
    col = g.mix(1.0, t.outputs[0], g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    h = g.math("SUBTRACT", g.math("MULTIPLY", nz, 0.7), t.outputs[1])
    g.out(_salted(g, col) if salted else col, 0.85, g.bump(h, 0.8, 0.03))


@material
def tiles(g, c=(0.13, 0.07, 0.055), axis="x"):
    s = g.n("SeparateXYZ", {0: g.pos()})
    u = s.outputs[0] if axis == "x" else s.outputs[1]
    vec = g.n("CombineXYZ", {0: u, 1: g.math("MULTIPLY", s.outputs[2], 1.3)}).outputs[0]
    t = g.n("TexBrick", {"Vector": vec, "Color1": c, "Color2": tuple(v * 0.45 for v in c), "Mortar": (0.01, 0.01, 0.01),
                         "Scale": 1.0, "Mortar Size": 0.02, "Mortar Smooth": 0.6, "Brick Width": 0.26, "Row Height": 0.22})
    nz = g.noise(g.pos(), 1.2, 6.0, 0.7)
    col = g.mix(g.step(nz, 0.52, 0.66, 0.0, 0.7), t.outputs[0], (0.05, 0.065, 0.04))
    g.out(col, 0.6, g.bump(g.math("MULTIPLY", t.outputs[1], -1.0), 1.0, 0.04))


@material
def timber(g, c, axis="z"):
    """Jeden kawał drewna: słoje wzdłuż osi, bez podziału na deski."""
    k = {"x": (1.2, 16, 16), "y": (16, 1.2, 16), "z": (16, 16, 1.2)}[axis]
    grain, big = g.noise(g.scaled(g.pos(), k), 2.0, 6.0, .7), g.noise(g.pos(), 1.3, 5.0, .7)
    col = g.mix(g.step(grain, .3, .7), tuple(v * .5 for v in c), tuple(v * 1.35 for v in c))
    v = g.step(big, .3, .7, .65, 1.15)
    g.out(g.mix(1.0, col, g.n("CombineColor", {0: v, 1: v, 2: v}).outputs[0], "MULTIPLY"), .6, g.bump(grain, .4, .01))


@material
def shingle(g, c=(0.125, 0.075, 0.048)):
    """Gont: każda deseczka ma inny odcień, w szparach i przy okapie siedzi mech."""
    one, nz = g.n("NewGeometry").outputs["Random Per Island"], g.noise(g.pos(), 1.6, 6.0, .7)
    grain = g.noise(g.scaled(g.pos(), (14.0, 14.0, 5.0)), 3.0, 4.0, .7)
    k = g.math("ADD", g.math("MULTIPLY", one, .75), g.math("MULTIPLY", grain, .7))
    col = g.mix(g.step(k, .25, 1.2), tuple(v * .45 for v in c), tuple(v * 1.6 for v in c))
    col = g.mix(g.step(g.math("ADD", nz, g.math("MULTIPLY", one, .16)), .62, .74), col, (0.05, 0.062, 0.028))
    g.out(col, .72, g.bump(grain, .5, .01))


@material
def metal(g, c=(0.09, 0.09, 0.1), rust=0.52, rough=0.45):
    nz = g.noise(g.pos(), 5.0, 8.0, 0.75)
    r = g.step(nz, rust, rust + 0.12)
    col = g.mix(r, c, g.mix(g.noise(g.pos(), 30.0), (0.16, 0.055, 0.02), (0.05, 0.02, 0.012)))
    g.out(col, g.step(r, 0.0, 1.0, rough, 0.9), g.bump(nz, 0.4, 0.01), g.step(r, 0.0, 1.0, 0.8, 0.0))


@material
def salt(g):
    nz = g.noise(g.pos(), 9.0, 8.0, 0.75)
    g.out(g.mix(nz, (0.42, 0.44, 0.45), (0.85, 0.86, 0.86)), 0.6, g.bump(nz, 0.9, 0.06))


@material
def water(g):
    pos = g.scaled(g.pos(), (1.0, 0.55, 1.0))
    h = g.math("ADD", g.noise(pos, 1.6, 6.0, 0.6), g.math("MULTIPLY", g.noise(pos, 0.5, 2.0), 1.5))
    g.out((0.010, 0.020, 0.024), 0.09, g.bump(h, 0.6, 0.25))


@material
def flat(g, c, rough=0.8, bumpy=0.3, var=0.5):
    nz = g.noise(g.pos(), 7.0, 6.0, 0.7)
    k = g.step(nz, 0.3, 0.7, 1.0 - var, 1.0 + var * 0.5)
    g.out(g.mix(1.0, c, g.n("CombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY"), rough,
          g.bump(nz, bumpy, 0.02))


@material
def glow(g, c, strength):
    nz = g.step(g.noise(g.pos(), 2.0, 3.0), 0.3, 0.7, 0.35, 1.2)
    g.out((0, 0, 0), 0.3, emit=c, estr=g.math("MULTIPLY", nz, strength))


@material
def glass(g):
    nz = g.noise(g.pos(), 4.0, 6.0, 0.7)
    g.out(g.mix(nz, (0.006, 0.009, 0.012), (0.04, 0.045, 0.045)), g.step(nz, 0.4, 0.6, 0.06, 0.5))


@material
def ground(g):
    nz = g.noise(g.pos(), 1.0, 10.0, 0.75)
    g.out(g.mix(nz, (0.018, 0.024, 0.014), (0.07, 0.065, 0.045)), 0.95, g.bump(nz, 1.0, 0.3))


def anchor(objects):
    """Przykleja materiał do rzeczy, które się ruszają. Wzór liczy się z miejsca na świecie, więc bez tego deski i słoje płyną po obracanym przedmiocie.

    Zapamiętuje w wierzchołkach, gdzie rzecz stoi teraz, i daje jej własne kopie materiałów, które biorą wzór stamtąd."""
    bpy.context.view_layer.update()
    for ob in objects:
        if ob.type != "MESH":
            continue
        if ob.data.users > 1:
            ob.data = ob.data.copy()
        me, m = ob.data, ob.matrix_world
        rest = me.attributes.get("rest") or me.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        rest.data.foreach_set("vector", [c for v in me.vertices for c in m @ v.co])
        for i, mat in enumerate(me.materials):
            if mat is None or mat.get("anchored"):
                continue
            own = mat.get("copy")
            if own is None:
                own = mat.copy()
                own["anchored"], mat["copy"] = 1, own
                t = own.node_tree
                for link in [l for l in t.links if l.from_node.type == "NEW_GEOMETRY" and l.from_socket.name == "Position"]:
                    node = t.nodes.get("rest") or t.nodes.new("ShaderNodeAttribute")
                    node.name, node.attribute_name = "rest", "rest"
                    t.links.new(node.outputs["Vector"], link.to_socket)
            me.materials[i] = own


# ------------------------------------------------------------------ bryły ---
def mesh(verts, faces, mat, name="m", smooth=False, matrix=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(mat)
    if smooth:
        me.shade_smooth()
    me.update()
    ob = bpy.data.objects.new(name, me)
    if matrix is not None:
        ob.matrix_world = matrix
    bpy.context.scene.collection.objects.link(ob)
    return ob


BOX_F = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]


def bx(x0, y0, z0, x1, y1, z1, mat):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    v = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    return mesh(v, BOX_F, mat, "box")


def box(c, s, mat, rot=0.0, tilt=0.0, roll=0.0):
    """Prostopadłościan: środek podstawy, wymiary, obrót w stopniach. Krawędzie lekko sfazowane."""
    x, y, z = (v / 2 for v in s)
    v = [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x, -y, 2 * z), (x, -y, 2 * z), (x, y, 2 * z), (-x, y, 2 * z)]
    m = Matrix.Translation(c) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ \
        Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Rotation(math.radians(roll), 4, "Y")
    ob = mesh(v, BOX_F, mat, "box", matrix=m)
    if min(s) > 0.08:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width = min(0.02, min(s) * 0.1)
        b.segments = 1
    return ob


def beam(a, b, w, mat, w2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    h, k = w / 2, (w2 or w) / 2
    v = [(-h, -k, 0), (h, -k, 0), (h, k, 0), (-h, k, 0), (-h, -k, d.length), (h, -k, d.length), (h, k, d.length), (-h, k, d.length)]
    ob = mesh(v, BOX_F, mat, "beam", matrix=Matrix.Translation(a) @ q)
    if min(w, w2 or w) > .05:
        soften(ob, min(.014, min(w, w2 or w) * .12))
    return ob


def soften(ob, width, segments=1):
    """Lekko ścięte krawędzie łapią światło, bez nich drewno wygląda jak z papieru."""
    b = ob.modifiers.new("bevel", "BEVEL")
    b.width, b.segments = width, segments


def sweep(pts, w, h, mat, up=(0, 0, 1), closed=False, cut=.25):
    """Listwa o ściętych krawędziach poprowadzona po krzywej. up wskazuje jej wysokość h."""
    pts, up = [Vector(p) for p in pts], Vector(up)
    n, c = len(pts), min(w, h) * cut
    ring = [(-w / 2 + c, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2 - c), (w / 2 - c, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c), (-w / 2, -h / 2 + c)]
    v, f = [], []
    for i, p in enumerate(pts):
        d = pts[(i + 1) % n if closed else min(i + 1, n - 1)] - pts[i - 1 if closed or i else 0]
        side = d.cross(up).normalized()
        top = side.cross(d).normalized()
        v.extend(p + side * a + top * b for a, b in ring)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f.extend((i * 8 + k, i * 8 + (k + 1) % 8, j * 8 + (k + 1) % 8, j * 8 + k) for k in range(8))
    if not closed:
        f += [tuple(range(7, -1, -1)), tuple(range(n * 8 - 8, n * 8))]
    ob = mesh(v, f, mat, "sweep", True)
    ob.modifiers.new("split", "EDGE_SPLIT").split_angle = math.radians(35)
    return ob


def lathe(c, prof, mat, seg=16, axis=None, smooth=True):
    """Bryła obrotowa z profilu [(promień, wysokość), ...]."""
    v, f = [], []
    for r, h in prof:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append((r * math.cos(a), r * math.sin(a), h))
    for j in range(len(prof) - 1):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    f.append(tuple(range(seg - 1, -1, -1)))
    f.append(tuple(range((len(prof) - 1) * seg, len(prof) * seg)))
    m = Matrix.Translation(c)
    if axis is not None:
        m = m @ Vector(axis).to_track_quat("Z", "Y").to_matrix().to_4x4()
    ob = mesh(v, f, mat, "lathe", smooth, m)
    if smooth:
        e = ob.modifiers.new("split", "EDGE_SPLIT")
        e.split_angle = math.radians(40)
    return ob


def rod(a, b, r, mat, seg=8):
    a, b = Vector(a), Vector(b)
    return lathe(a, [(r, 0), (r, (b - a).length)], mat, seg, b - a)


def cog(c, r, teeth, w, mat, axis=(0, 1, 0), spokes=5, turn=0.0, hub=True):
    """Koło zębate o promieniu r i grubości w, ze szprychami i piastą. turn w stopniach."""
    before = set(bpy.data.objects)
    rim, hole = r * .86, r * .70 if spokes else r * .16
    out = []
    for i in range(teeth):
        for t, q in ((-.30, rim), (-.17, r), (.17, r), (.30, rim)):
            out.append((2 * math.pi * (i + t) / teeth, q))
    n, v, f = len(out), [], []
    for z in (-w / 2, w / 2):
        v += [(q * math.cos(a), q * math.sin(a), z) for a, q in out] + [(hole * math.cos(a), hole * math.sin(a), z) for a, _ in out]
    for i in range(n):
        k = (i + 1) % n
        f += [(i, n + i, n + k, k), (2 * n + i, 2 * n + k, 3 * n + k, 3 * n + i), (i, k, 2 * n + k, 2 * n + i), (n + i, 3 * n + i, 3 * n + k, n + k)]
    mesh(v, f, mat, "zebatka")
    for i in range(spokes):
        a = 2 * math.pi * i / spokes
        d = Vector((math.cos(a), math.sin(a), 0))
        beam(d * r * .08, d * r * .75, r * .11, mat, w * .7)
    if hub:
        lathe((0, 0, -w * .9), [(r * .17, 0), (r * .20, w * .15), (r * .20, w * 1.65), (r * .17, w * 1.8)], mat, 18)
    M = Matrix.Translation(c) @ Vector(axis).to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(math.radians(turn), 4, "Z")
    bpy.context.view_layer.update()
    for o in set(bpy.data.objects) - before:
        o.matrix_world = M @ o.matrix_world


def quill(at, to, up, size, bend=.10):
    """Gęsie pióro do pisania: stalówka w at, chorągiewka w stronę to, wierzch zwrócony ku up. Zwraca bryły."""
    x = Vector(to).normalized(); y = Vector(up).cross(x).normalized(); z = x.cross(y)
    p = lambda a, b, c: Vector(at) + (x * a + y * b + z * c) * size
    lift = lambda a: bend * a * (1 - a) * 2.2
    white, stem, ink = flat((0.60, 0.56, 0.46), .9, .2, .35), flat((0.42, 0.33, 0.19), .5, .2, .3), flat((0.012, 0.012, 0.022), .35, .1, .2)
    out = [sweep([p(a, 0, lift(a)) for a in (.05, .2, .4, .6, .8, .97)], .020 * size, .020 * size, stem, z), sweep([p(a, 0, lift(a)) for a in (-.005, .03, .075)], .012 * size, .012 * size, ink, z)]
    n = 26
    for s, wide in ((1, .105), (-1, .070)):
        v = []
        for i in range(n + 1):
            t = i / n
            a = .24 + .76 * t
            w = wide * min(1, t * 5) ** .7 * (1 - max(0, t - .55) / .45 * .85) ** .8
            notch = .55 if i in (7, 8, 16, 21) and s > 0 or i in (11, 18) and s < 0 else 1.0
            v += [p(a, 0, lift(a) + .004), p(min(a + .10 * w / wide, 1.03), s * w * notch, lift(a) + .018 * notch)]
        out.append(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], white, "choragiewka"))
    return out


def rope(a, b, r, mat, sag=0.4, n=10):
    a, b = Vector(a), Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        rod(p, q, r, mat, 5)


def heap(c, r, h, mat, seed=0, squash=1.0):
    rr = random.Random(seed)
    v, f, seg, rings = [], [], 22, 7
    for j in range(rings):
        t = j / (rings - 1)
        for i in range(seg):
            a = 2 * math.pi * i / seg
            q = r * (1 - t) * (1 + 0.16 * math.sin(3 * a + seed) + rr.uniform(-0.07, 0.07))
            v.append((q * math.cos(a), q * math.sin(a) * squash, h * (1 - (1 - t) ** 1.5) + rr.uniform(-0.03, 0.03) * h))
    for j in range(rings - 1):
        for i in range(seg):
            k = (i + 1) % seg
            f.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    return mesh(v, f, mat, "heap", True, Matrix.Translation(c))


FONT = {}


def text(s, loc, size, mat, face="S", serif=True, depth=0.01):
    p = "/usr/share/fonts/truetype/dejavu/DejaVu%s-Bold.ttf" % ("Serif" if serif else "Sans")
    cu = bpy.data.curves.new("txt", "FONT")
    try:
        FONT[p] = FONT.get(p) or bpy.data.fonts.load(p)
        cu.font = FONT[p]
    except RuntimeError:
        pass  # bez czcionki DejaVu zostaje wbudowana czcionka Blendera
    cu.body, cu.size, cu.extrude = s, size, depth
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(mat)
    ob = bpy.data.objects.new("txt", cu)
    ob.location = loc
    ob.rotation_euler = (math.pi / 2, 0, {"S": 0, "E": math.pi / 2, "N": math.pi, "W": -math.pi / 2}[face])
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------- światła ---
LIGHTS = []  # eksportowane do gry, żeby oświetlały postacie tak samo jak tła


def lamp(p, color, power, radius=0.12, flicker=False, export=True):
    li = bpy.data.lights.new("lamp", "POINT")
    li.color, li.energy, li.shadow_soft_size = color, power, radius
    ob = bpy.data.objects.new("lamp", li)
    ob.location = p
    if flicker:
        ob.lightgroup = "flicker"
    bpy.context.scene.collection.objects.link(ob)
    if export:
        LIGHTS.append({"pos": list(p), "color": list(color), "power": power, "flicker": flicker})
    return ob


WARM = (1.0, 0.56, 0.22)
SODIUM = (1.0, 0.45, 0.12)
COLD = (0.55, 0.75, 1.0)
IRON = lambda: metal((0.03, 0.03, 0.035), 0.62)


def lamp_head(p, lit, color, power, flicker=False):
    x, y, z = p
    lathe((x, y, z - 0.02), [(0.06, 0), (0.13, 0.04), (0.13, 0.06)], IRON(), 6, smooth=False)
    b = lathe((x, y, z + 0.04), [(0.09, 0), (0.14, 0.3)], glow(color, 14.0) if lit else glass(), 6, smooth=False)
    if lit and flicker:
        b.lightgroup = "flicker"
    b.visible_shadow = False
    lathe((x, y, z + 0.34), [(0.2, 0), (0.05, 0.16), (0.02, 0.26)], IRON(), 6, smooth=False)
    if lit:
        lamp((x, y, z + 0.18), color, power, 0.1, flicker)


def lamp_post(x, y, lit=True, color=WARM, power=260, flicker=False, h=3.3):
    lathe((x, y, 0), [(0.16, 0), (0.16, 0.25), (0.09, 0.4), (0.055, 0.6), (0.045, h - 0.1), (0.08, h)], IRON(), 10)
    beam((x - 0.3, y, h - 0.35), (x + 0.3, y, h - 0.35), 0.03, IRON())
    lamp_head((x, y, h), lit, color, power, flicker)


# ----------------------------------------------------------------- fasady ---
class Face:
    """Lokalny układ ściany: u wzdłuż ściany, o na zewnątrz, z w górę."""

    def __init__(self, side, c):
        self.side, self.c = side, c

    def p(self, u, o, z):
        return {"S": (u, self.c - o, z), "N": (u, self.c + o, z),
                "W": (self.c - o, u, z), "E": (self.c + o, u, z)}[self.side]

    def box(self, u0, u1, o0, o1, z0, z1, mat):
        return bx(*self.p(u0, o0, z0), *self.p(u1, o1, z1), mat)

    def beam(self, u0, z0, u1, z1, w, mat, o=0.02):
        return beam(self.p(u0, o, z0), self.p(u1, o, z1), w, mat)

    def text(self, s, u, z, size, mat, o=0.1):
        text(s, self.p(u, o, z), size, mat, self.side)

    def lantern(self, u, z, lit=True, color=WARM, power=140, flicker=False):
        rod(self.p(u, 0, z + 0.5), self.p(u, 0.45, z + 0.5), 0.02, IRON())
        rod(self.p(u, 0, z + 0.2), self.p(u, 0.4, z + 0.5), 0.015, IRON())
        lamp_head(self.p(u, 0.45, z - 0.1), lit, color, power, flicker)

    def window(self, u, z, w=0.85, h=1.25, lit=False, shutters=None, boarded=False, frame=None, arch=False):
        if DAY and z < 2 and not lit and not boarded:
            nailed(self, u, z, w, h, .7)
        elif z < 2 and not lit and not boarded:
            torn(self, u, z, w, h, .7)
        fr = frame or flat((0.16, 0.15, 0.13), 0.7)
        a, b, t = u - w / 2, u + w / 2, 0.07
        self.box(a, b, -0.05, 0.015, z, z + h, glow(lit if isinstance(lit, tuple) else (1.0, 0.5, 0.16), 1.6) if lit else glass())
        for q in ((a - t, a, z - t, z + h + t), (b, b + t, z - t, z + h + t), (a, b, z - t, z), (a, b, z + h, z + h + t)):
            self.box(q[0], q[1], -0.02, 0.07, q[2], q[3], fr)
        self.box(u - 0.02, u + 0.02, 0, 0.045, z, z + h, fr)
        for k in (0.36, 0.7):
            self.box(a, b, 0, 0.04, z + h * k - 0.015, z + h * k + 0.015, fr)
        self.box(a - 0.14, b + 0.14, 0, 0.17, z - 0.15, z - 0.06, stone((0.25, 0.24, 0.22), salted=False))
        self.box(a - 0.12, b + 0.12, 0, 0.1, z + h + t, z + h + 0.2, stone((0.25, 0.24, 0.22), salted=False))
        if shutters:
            sw = w / 2 + 0.02
            for s0 in (a - t - sw, b + t):
                self.box(s0, s0 + sw, 0.01, 0.05, z - 0.04, z + h + 0.04, shutters)
                for k in (0.12, 0.82):
                    self.box(s0, s0 + sw, 0.05, 0.075, z + h * k, z + h * k + 0.08, shutters)
        if boarded:
            wd = planks((0.17, 0.12, 0.075), 0.2, "x")
            for k in (0.12, 0.45, 0.78):
                self.beam(a - 0.12, z + h * k + R.uniform(-.1, .1), b + 0.12, z + h * k + R.uniform(-.1, .1), 0.16, wd, 0.09)

    def door(self, u, w=0.95, h=2.1, mat=None, arch=False, light=False):
        mat = mat or planks((0.10, 0.055, 0.03), 0.16, "z")
        fr = stone((0.24, 0.23, 0.21), salted=False)
        self.box(u - w / 2, u + w / 2, -0.05, 0.02, 0, h, mat)
        for s in (-1, 1):
            self.box(u + s * w / 2, u + s * (w / 2 + 0.16), 0, 0.12, 0, h + 0.16, fr)
        self.box(u - w / 2 - 0.2, u + w / 2 + 0.2, 0, 0.17, h, h + 0.2, fr)
        self.box(u - w / 2 - 0.12, u + w / 2 + 0.12, 0, 0.32, 0, 0.12, fr)
        for z in (0.35, h - 0.35):
            self.box(u - w / 2, u + w * 0.3, 0.02, 0.035, z, z + 0.06, IRON())
        lathe(self.p(u + w * 0.36, 0.05, 1.0), [(0.035, -0.035), (0.035, 0.035)], metal((0.3, 0.22, 0.08), 0.7), 8)

    def cornice(self, u0, u1, z, d=0.18, mat=None):
        m = mat or stone((0.24, 0.23, 0.21), salted=False)
        self.box(u0, u1, 0, d * 0.5, z, z + 0.12, m)
        self.box(u0, u1, 0, d, z + 0.12, z + 0.22, m)

    def pipe(self, u, h):
        rod(self.p(u, 0.09, 0.1), self.p(u, 0.09, h), 0.05, metal((0.08, 0.08, 0.085), 0.5), 8)
        for z in (0.8, 2.4, h - 0.5):
            self.box(u - 0.08, u + 0.08, 0, 0.13, z, z + 0.05, IRON())


def house(x0, y0, x1, y1, h, wall, ridge="x", rh=2.2, over=0.35, roof=None, chimney=True, gable=None):
    bx(x0, y0, -0.3, x1, y1, h, wall)
    roof = roof or tiles(axis=ridge)
    a, b, c, d = (x0, x1, y0, y1) if ridge == "x" else (y0, y1, x0, x1)
    m, t = (c + d) / 2, 0.14
    P = (lambda u, v, z: (u, v, z)) if ridge == "x" else (lambda u, v, z: (v, u, z))
    k = rh / (m - c)
    for s, e in ((-1, c), (1, d)):  # dwie połacie dachu z okapem
        q = [(e + s * over, h - over * k), (m, h + rh)]
        v = [P(u, *w) for u in (a - over, b + over) for w in (q[0], q[1], (q[1][0], q[1][1] + t), (q[0][0], q[0][1] + t))]
        mesh(v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], roof, "roof")
    for u in (a, b):
        mesh([P(u, c, h), P(u, d, h), P(u, m, h + rh)], [(0, 1, 2)], gable or wall, "gable")
    if chimney:
        cx, cy, cz = P(a + (b - a) * 0.28, m + (d - m) * 0.35, h + rh * 0.4)
        ch = brick((0.18, 0.075, 0.05), (0.10, 0.045, 0.035))
        bx(cx - 0.32, cy - 0.32, cz, cx + 0.32, cy + 0.32, h + rh + 0.8, ch)
        bx(cx - 0.4, cy - 0.4, h + rh + 0.8, cx + 0.4, cy + 0.4, h + rh + 0.95, ch)


# -------------------------------------------------------------- rekwizyty ---
def crate(x, y, z=0.0, s=0.9, rot=0.0, c=(0.20, 0.13, 0.07), label=None):
    wd, dk = planks(c, 0.16, "x"), planks(tuple(v * 0.6 for v in c), 0.16, "z")
    box((x, y, z), (s * .94, s * .94, s * .96), wd, rot)
    a = math.radians(rot)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ox, oy = sx * s * .46, sy * s * .46
            box((x + ox * math.cos(a) - oy * math.sin(a), y + ox * math.sin(a) + oy * math.cos(a), z), (s * .12, s * .12, s), dk, rot)
    for zz in (0.0, s * .88):
        for q in (0, 90):
            for d in (-1, 1):
                b = math.radians(rot + q)
                box((x - math.sin(b) * d * s * .47, y + math.cos(b) * d * s * .47, z + zz), (s, s * .08, s * .12), dk, rot + q)


def barrel(x, y, z=0.0, r=0.32, h=0.95, lying=None):
    wd, ir = planks((0.15, 0.085, 0.045), 0.1, "z"), IRON()
    prof = [(r * .82, 0), (r * .95, h * .2), (r, h * .5), (r * .95, h * .8), (r * .82, h)]
    if lying is None:
        lathe((x, y, z), prof, wd, 14)
        for k, q in ((.14, .945), (.42, 1.01), (.58, 1.01), (.86, .945)):
            lathe((x, y, z + h * k - .025), [(r * q, 0), (r * q, .05)], ir, 14)
    else:
        a = math.radians(lying)
        d = Vector((math.cos(a), math.sin(a), 0))
        lathe(Vector((x, y, z + r)) - d * h / 2, prof, wd, 14, d)
        for k in (.18, .82):
            lathe(Vector((x, y, z + r)) + d * h * (k - .5), [(r * .96, 0), (r * .96, .05)], ir, 14, d)


def sack(x, y, z=0.0, rot=0.0, s=1.0):
    ob = lathe((x, y, z), [(.18 * s, 0), (.30 * s, .08 * s), (.31 * s, .16 * s), (.2 * s, .26 * s), (.05, .28 * s)],
               flat((0.30, 0.25, 0.17), 0.95, 0.8), 12)
    ob.scale = (1.35, 0.9, 1.0)
    ob.rotation_euler = (0, 0, math.radians(rot))


def bollard(x, y):
    lathe((x, y, 0), [(.2, 0), (.2, .06), (.13, .12), (.12, .45), (.2, .5), (.2, .6), (.1, .66)], metal((0.05, 0.05, 0.055), 0.5), 14)


def coil(x, y, z=0.0, r=0.32, n=4):
    m = flat((0.24, 0.19, 0.12), 0.95, 0.8)
    for i in range(n):
        q = r - 0.03 * (i % 2)
        lathe((x, y, z + i * .07), [(q - .06, 0), (q, 0), (q + .04, .035), (q, .07), (q - .06, .07)], m, 18)


def plank_pile(x, y, rot, n=4):
    for i in range(n):
        box((x + R.uniform(-.1, .1), y + R.uniform(-.1, .1), i * .06), (2.2, .2, .05), planks((0.18, 0.13, 0.08), .2, "x"), rot + R.uniform(-9, 9))


def cart(x, y, rot):
    a = math.radians(rot)
    P = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    wd = planks((0.17, 0.105, 0.06), .18, "x")
    box(P(0, 0, .62), (1.9, 1.0, .07), wd, rot)
    for v in (-.5, .5):
        box(P(0, v, .69), (1.9, .05, .32), wd, rot)
        beam(P(.9, v * .8, .66), P(2.3, v * .8, .18), .07, wd)
        c = Vector(P(-.1, v * 1.25, .5))
        n = Vector((-math.sin(a), math.cos(a), 0))
        lathe(c - n * .035, [(.44, 0), (.5, 0), (.5, .07), (.44, .07), (.44, 0)], planks((0.12, 0.07, 0.04), .3, "z"), 20, n)
        for i in range(8):
            t = i * math.pi / 4
            d = Vector((math.cos(a), math.sin(a), 0)) * math.cos(t) + Vector((0, 0, 1)) * math.sin(t)
            beam(c, c + d * .46, .045, wd)
    beam(P(-.1, -.6, .5), P(-.1, .6, .5), .07, IRON())


def dead_tree(x, y, h=5.0, seed=0):
    m = flat((0.045, 0.038, 0.032), 0.95, 0.9)
    put(shared("bare%d" % seed, lambda: (*flora.bare(seed), (m,))), x, y, 0, seed, h / 5.0)


def fence(a, b, h=1.6, step=.16):
    a, b = Vector(a), Vector(b)
    n, m = max(2, int((b - a).length / step)), IRON()
    for z in (.25, h - .2):
        beam(a + Vector((0, 0, z)), b + Vector((0, 0, z)), .035, m)
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        rod(p, p + Vector((0, 0, h)), .012, m, 5)
        lathe(p + Vector((0, 0, h)), [(.026, 0), (.001, .1)], m, 5)


def boat(x, y, z, rot, L=4.6, c=(0.10, 0.16, 0.17)):
    v, f, n = [], [], 12
    for i in range(n + 1):
        t = i / n
        w = .85 * (math.sin(math.pi * min(1, t * .62 + .38)) ** .6) if t < 1 else .02
        for u, k in ((-1, 1), (-.75, .35), (0, 0), (.75, .35), (1, 1)):
            v.append((u * w, (t - .5) * L, k * .75 + .28 * t ** 3 * k))
    for i in range(n):
        for j in range(4):
            q = i * 5 + j
            f.append((q, q + 1, q + 6, q + 5))
    f.append((0, 1, 2, 3, 4))
    m = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    ob = mesh(v, f, planks(c, .16, "y"), "boat", matrix=m)
    s = ob.modifiers.new("s", "SOLIDIFY")
    s.thickness = .05
    for t in (-.28, .05, .3):
        p = m @ Vector((0, t * L, .5))
        box(p, (1.5, .28, .05), planks((0.2, 0.14, 0.08), .2, "x"), rot)
    p = m @ Vector((.25, -.1 * L, .55))
    beam(p, m @ Vector((-.5, .35 * L, .72)), .05, planks((0.25, 0.18, 0.1), .2, "y"))


# ------------------------------------------------------- teren i roślinność ---
@material
def terrain(g):
    """Trawa, a przy wodzie piasek. Przejście zależy od wysokości i szumu."""
    pos = g.pos()
    nz, fine = g.noise(pos, .7, 8.0, .72), g.noise(pos, 9.0, 6.0, .75)
    grass = g.mix(nz, (0.022, 0.035, 0.014), (0.085, 0.085, 0.036))
    grass = g.mix(g.step(fine, .35, .7), g.mix(.5, grass, (0.012, 0.018, 0.008)), grass)
    sand = g.mix(fine, (0.22, 0.20, 0.165), (0.40, 0.38, 0.33))
    k = g.step(g.math("ADD", g.height(), g.math("MULTIPLY", nz, .5)), .02, .16)
    g.out(g.mix(k, sand, grass), g.step(g.height(), -1.4, -.9, .25, .95), g.bump(g.math("ADD", nz, g.math("MULTIPLY", fine, .4)), .9, .12))


@material
def leaves(g, a=(0.038, 0.062, 0.020), b=(0.115, 0.104, 0.034), dry=None):
    """Każdy liść ma własny odcień, a dry to barwa nielicznych uschniętych."""
    tree, leaf = g.n("ObjectInfo").outputs["Random"], g.n("NewGeometry").outputs["Random Per Island"]
    nz = g.noise(g.pos(), 2.5, 3.0)
    k = g.math("ADD", g.math("MULTIPLY", g.math("ADD", nz, tree), .38), g.math("MULTIPLY", leaf, .32))
    col = g.mix(k, a, b)
    if dry:
        col = g.mix(g.step(g.math("ADD", leaf, g.math("MULTIPLY", tree, .10)), .97, 1.0), col, dry)
    g.out(col, .62)


@material
def bark(g):
    s = g.scaled(g.pos(), (9.0, 9.0, 1.3))
    nz = g.noise(s, 1.6, 6.0, .7)
    g.out(g.mix(nz, (0.02, 0.016, 0.012), (0.12, 0.095, 0.07)), .95, g.bump(nz, .9, .05))


@material
def flesh(g):
    """Surowe mięso: włókna wzdłuż bryły, pasma tłuszczu i ciemne żyły."""
    pos = g.pos()
    fib = g.noise(g.scaled(pos, (9, 9, 1.4)), 1.0, 5.0, .65)
    lump, fat = g.noise(pos, 1.5, 6.0, .65), g.noise(g.scaled(pos, (2.4, 2.4, 1.1)), 1.0, 9.0, .75)
    col = g.mix(g.step(fib, .34, .66), (0.085, 0.008, 0.008), (0.27, 0.036, 0.030))
    col = g.mix(g.step(lump, .56, .74), col, (0.20, 0.022, 0.030))
    col = g.mix(g.step(g.math("ABSOLUTE", g.math("SUBTRACT", fat, .5)), .030, .012), col, (0.36, 0.22, 0.16))
    col = g.mix(g.step(g.math("ABSOLUTE", g.math("SUBTRACT", lump, .44)), .018, .006), col, (0.05, 0.006, 0.014))
    g.out(col, .24, g.bump(g.math("ADD", fib, lump), .9, .09))
    g.n("OutputAOV", {"Value": 1.0}, aov_name="zywe")  # w grze to się rusza, patrz render.save_skin()


_shared = {}


ROUGH = {}  # uproszczone bryły drzew, na których zones.py liczy, co zasłania widok


def shared(key, make, rough=None):
    """Jedna siatka, wiele kopii: las ma setki drzew, ale tylko kilka modeli."""
    if key not in _shared:
        v, f, idx, mats = make()
        me = bpy.data.meshes.new(key)
        me.from_pydata([tuple(q) for q in v], [], f)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", idx)
        me.polygons.foreach_set("use_smooth", [i == 0 and len(mats) > 1 or key.startswith("bare") for i in idx])
        me.update()
        if rough:
            ROUGH[key] = rough()
        _shared[key] = me
    return _shared[key]


def put(me, x, y, z=0.0, rot=0.0, s=1.0, sz=None):
    ob = bpy.data.objects.new(me.name, me)
    ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Diagonal((s, s, sz or s, 1))
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _tube(v, f, idx, p, q, r0, r1, n=6):
    d = (q - p).to_track_quat("Z", "Y")
    b = len(v)
    for c, r in ((p, r0), (q, r1)):
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append(c + d @ Vector((r * math.cos(a), r * math.sin(a), 0)))
    for i in range(n):
        k = (i + 1) % n
        f.append((b + i, b + k, b + n + k, b + n + i)); idx.append(0)


def _rough_oak(seed):
    """Pień i co szósty liść prawdziwego drzewa, powiększony tak, żeby zasłaniał tyle samo."""
    v, f, idx = flora.broadleaf(seed)
    leaf = [q for q, i in zip(f, idx) if i == 1][::12]
    w, faces, kind = [], [], []
    _tube(w, faces, kind, Vector((0, 0, -.2)), Vector((0, 0, 4)), .2, .08)
    for q in leaf:
        c = sum((Vector(v[i]) for i in q), Vector()) / 3
        faces.append(tuple(range(len(w), len(w) + 3))); kind.append(1)
        w.extend(c + (Vector(v[i]) - c) * 3.4 for i in q)
    return w, faces, kind


def _rough_pine(seed):
    rr, v, f, idx = random.Random(seed), [], [], []
    _tube(v, f, idx, Vector((0, 0, -.5)), Vector((0, 0, 10)), .2, .03)
    z0 = 1.1
    while z0 < 10.2:
        t = (z0 - 1.1) / 9.1
        for i in range(11):
            a, l = 2 * math.pi * (i + rr.random()) / 11, (2.3 * (1 - t) ** .85 + .16) * rr.uniform(.75, 1.15)
            w = .22 * l + .07
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            b, c = len(v), Vector((0, 0, z0 + rr.uniform(-.1, .1)))
            v.extend((c + Vector((0, 0, .12)), c + d * l * .55 + s * w - Vector((0, 0, l * .14)), c + d * l - Vector((0, 0, l * .36)), c + d * l * .55 - s * w - Vector((0, 0, l * .14))))
            f.append((b, b + 1, b + 2, b + 3)); idx.append(1)
        z0 += .34 + .1 * (1 - t)
    return v, f, idx


def _rough_bush():
    n, m = 8, 5
    v = [(.42 * math.sin(math.pi * j / m) * math.cos(6.2832 * i / n), .42 * math.sin(math.pi * j / m) * math.sin(6.2832 * i / n), .45 - .45 * math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    return v, f, [0] * len(f)


def oak(x, y, h=6.0, seed=0, rot=0.0, z=0.0):
    k = seed % 4
    make = lambda: (*flora.broadleaf(40 + k), (bark(), leaves(dry=(0.16, 0.088, 0.03))))
    put(shared("oak%d" % k, make, lambda: _rough_oak(40 + k)), x, y, z, rot, h / 6.0)


def pine(x, y, z=0.0, h=11.0, seed=0, rot=0.0):
    k = seed % 3
    make = lambda: (*flora.conifer(70 + k), (bark(), leaves((0.018, 0.038, 0.021), (0.052, 0.080, 0.042))))
    put(shared("pine%d" % k, make, lambda: _rough_pine(70 + k)), x, y, z, rot, h / 10.0)


def tuft(x, y, z=0.0, s=1.0, kind="grass", seed=0):
    """Kępa trawy, zboża albo krzak żywopłotu."""
    k = seed % 3

    def make():
        if kind == "bush":
            return (*flora.bush(90 + k), (bark(), leaves((0.040, 0.072, 0.028), (0.115, 0.145, 0.055), (0.20, 0.12, 0.05))))
        if kind == "grass":
            return (*flora.grass(90 + k), (leaves((0.03, 0.045, 0.015), (0.10, 0.095, 0.04)),))
        gold = leaves((0.12, 0.10, 0.035), (0.30, 0.23, 0.09))
        return (*flora.wheat(90 + k), (gold, gold))
    put(shared(kind + str(k), make, _rough_bush if kind == "bush" else None), x, y, z, seed * 1.7, s)


def hedge(a, b, h=1.0, skip=None):
    """skip(x, y): miejsca, w których krzak ma nie wyrosnąć. Losowanie i tak przechodzi przez wszystkie, więc reszta wygląda tak samo."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    n = max(1, round((b - a).length / .5))
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        at = (p.x + R.uniform(-.05, .05), p.y + R.uniform(-.05, .05), -.05, h * R.uniform(.92, 1.12), "bush", R.randrange(99))
        if not (skip and skip(p.x, p.y)):
            tuft(*at)


def low_wall(a, b, h=.62):
    a, b = Vector((*a, 0)), Vector((*b, 0))
    d, n = (b - a).normalized(), max(1, round((b - a).length / .42))
    m, l = flat((0.17, 0.165, 0.155), .9, .8, .7), (b - a).length / n
    for i in range(n):
        for z in (0, h / 2):
            p = a + d * l * (i + .5 + (.2 if z else 0))
            box((p.x, p.y, z - .03), (l * .97, .30 + R.uniform(-.05, .06), h / 2 + .03 + R.uniform(-.03, .04)), m, math.degrees(math.atan2(d.y, d.x)) + R.uniform(-4, 4), 0, R.uniform(-2, 2))


def rail_fence(a, b, h=1.05):
    a, b = Vector((*a, 0)), Vector((*b, 0))
    wd = planks((0.13, 0.095, 0.06), .2, "z")
    n = max(1, round((b - a).length / 1.6))
    up = Vector((0, 0, 1))
    for i in range(n + 1):
        p = a.lerp(b, i / n)
        beam(p - up * .1, p + up * h + Vector((R.uniform(-.04, .04), R.uniform(-.04, .04), 0)), .10, wd)
    for z in (.38, .82):
        for i in range(n):
            beam(a.lerp(b, i / n) + up * (z + R.uniform(-.04, .04)), a.lerp(b, (i + 1) / n) + up * (z + R.uniform(-.04, .04)), .07, wd, .035)


def lantern_post(x, y, lit=True, color=WARM, power=130, flicker=False, rot=0.0):
    wd = planks((0.10, 0.07, 0.045), .2, "z")
    c, s = math.cos(rot), math.sin(rot)
    beam((x, y, -.1), (x, y, 2.5), .13, wd)
    beam((x - .1 * c, y - .1 * s, 2.32), (x + .62 * c, y + .62 * s, 2.32), .07, wd); beam((x, y, 1.9), (x + .42 * c, y + .42 * s, 2.3), .05, wd)
    rod((x + .52 * c, y + .52 * s, 2.3), (x + .52 * c, y + .52 * s, 2.16), .008, IRON())
    lamp_head((x + .52 * c, y + .52 * s, 1.72), lit, color, power, flicker)


def dress(f, a, b, floors=2, doors=(), step=2.5, lit=(), boarded=(), sh=None, z0=1.0, fh=2.75, w=.85, h=1.25, skip=()):
    """Okna w równych odstępach, z pominięciem drzwi. lit i boarded to numery okien."""
    n = max(1, int((b - a - .8) / step))
    k = 0
    for fl in range(floors):
        for i in range(n):
            u = a + (b - a) * (i + .5) / n
            if fl == 0 and any(abs(u - d) < 1.35 for d in doors) or k in skip:
                k += 1; continue
            f.window(u, z0 + fl * fh, w, h, lit=k in lit, shutters=sh, boarded=k in boarded)
            k += 1


DAY = False    # przed zmrokiem: ciemne okna i część drzwi są zabite deskami (world.by_day)


def nailed(f, u, z, w, h, chance=1.0, heavy=False):
    """Deski przybite w poprzek okna albo drzwi. Losuje po swojemu, bo reszta miasteczka ma wyjść taka sama jak w nocy."""
    rr = random.Random(round(u * 100) * 7 + round(f.c * 100) * 13 + round(z * 100))
    if rr.random() > chance:
        return
    wood = [planks(c, .2, "x") for c in ((0.19, 0.135, 0.085), (0.145, 0.105, 0.070), (0.215, 0.165, 0.115))]
    n, side = max(3, round(h / .36)), .20 if heavy else .13
    for i in range(n):
        if i and rr.random() < .10:
            continue
        k = z + (i + .5) * h / n + rr.uniform(-.05, .05)
        tilt, ends, wide = rr.uniform(-.10, .10) * w, [rr.uniform(.6, 1.5) * side for _ in "ab"], rr.uniform(.15, .21)
        off = (.20 if heavy else .10) + .012 * (i % 2)
        a, b = (u - w / 2 - ends[0], k - tilt), (u + w / 2 + ends[1], k + tilt)
        beam(f.p(a[0], off, a[1]), f.p(b[0], off, b[1]), .035, rr.choice(wood), wide)
        for q, s in ((a, 1), (b, -1)):
            for d in (-.04, .04):
                box(f.p(q[0] + s * .07, off + .025, q[1] + d), (.022, .022, .022), IRON())
    if heavy:  # jedna na skos, przybita w pośpiechu
        s = rr.choice((-1, 1))
        beam(f.p(u - s * w * .55, .245, z + h * .16), f.p(u + s * w * .55, .245, z + h * .84), .035, wood[2], .17)


def torn(f, u, z, w, h, chance=1.0, heavy=False):
    """To samo okno albo drzwi po zmroku: deski zerwano. Przy framudze wiszą ułamki, a reszta leży na ziemi."""
    rr = random.Random(round(u * 100) * 7 + round(f.c * 100) * 13 + round(z * 100))
    if rr.random() > chance:
        return
    wood = [planks(c, .2, "x") for c in ((0.19, 0.135, 0.085), (0.145, 0.105, 0.070), (0.215, 0.165, 0.115))]
    raw, side = timber((0.36, 0.26, 0.16), "x"), .20 if heavy else .13
    n = max(3, round(h / .36))
    for i in range(n):
        if rr.random() < (.35 if heavy else .55):
            continue
        s, k, wide = rr.choice((-1, 1)), z + (i + .5) * h / n + rr.uniform(-.05, .05), rr.uniform(.15, .20)
        off, drop, long_ = .20 if heavy else .10, rr.uniform(-.05, .30), rr.uniform(.16, .30 if heavy else .24) * w
        a, b = (u + s * (w / 2 + side), k), (u + s * (w / 2 - long_), k - drop * w)
        beam(f.p(a[0], off, a[1]), f.p(b[0], off + rr.uniform(.0, .12), b[1]), .035, rr.choice(wood), wide)
        for d in (-.05, .0, .045):  # postrzępiony koniec
            e = rr.uniform(.05, .14)
            beam(f.p(b[0] + s * .02, off + .03, b[1] + d), f.p(b[0] - s * e, off + .05, b[1] + d - e * .3), .022, raw, .035)
        for d in (-.04, .04):
            box(f.p(a[0] - s * .07, off + .025, a[1] + d), (.022, .022, .022), IRON())
    for i in range(rr.randint(4, 6) if heavy else rr.randint(0, 2)):  # na ziemi
        l, far, turn = rr.uniform(.5, 1.0) * (w + .3), rr.uniform(.45, 1.9 if heavy else .75), rr.uniform(0, 180)
        c = f.p(u + rr.uniform(-.75, .75) * (w if heavy else .6), far, .012 + .03 * i)
        box(c, (l, rr.uniform(.15, .20), .032), rr.choice(wood), turn, rr.uniform(-2, 2), rr.uniform(-1, 3))
        if rr.random() < .6:
            a = math.radians(turn)
            box((c[0] + l * .42 * math.cos(a), c[1] + l * .42 * math.sin(a), c[2] + .034), (.014, .014, .05), IRON())


def ajar(f, u, w, h, mat, turn=38):
    """Drzwi, które już nikogo nie zatrzymają: jedno skrzydło uchylone, a za nim ciemność."""
    f.box(u, u + w / 2 - .01, .022, .030, .12, h - .02, flat((0.0015, 0.0015, 0.002), .95, .0, .0))
    c, s = math.cos(math.radians(turn)) * (w / 2 - .02), math.sin(math.radians(turn)) * (w / 2 - .02)
    a, b, t = (u + w / 2 - .01, .05), (u + w / 2 - .01 - c, .05 + s), .045
    v = [f.p(q[0] + e * s / w * 2 * t, q[1] + e * c / w * 2 * t, z) for z in (.13, h - .03) for q, e in ((a, 0), (b, 0), (b, 1), (a, 1))]
    mesh(v, BOX_F, mat, "door")
    f.box(u - .035, u + .012, .02, .05, .12, h - .02, mat)


def beamwork(f, a, b, z0, z1):
    m = planks((0.065, 0.042, 0.028), .3, "z")
    f.box(a, b, 0, .06, z0, z0 + .16, m); f.box(a, b, 0, .06, z1 - .16, z1, m)
    n = max(2, round((b - a) / 1.7))
    for i in range(n + 1):
        u = a + (b - a) * i / n
        f.box(max(a, u - .07), min(b, u + .07), 0, .055, z0, z1, m)
    for u, s in ((a, 1), (b, -1)):
        f.beam(u, z0 + .1, u + s * (b - a) / n * .9, z1 - .1, .13, m, .01)


def bench(x, y, rot):
    """Ławka: wygięte żeliwne boki z podłokietnikami i zaokrąglone listwy."""
    wd, ir, a = planks((0.12, 0.08, 0.045), .14, "x"), IRON(), math.radians(rot)
    P = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    ax = (math.cos(a), math.sin(a), 0)
    for i in range(5):
        v = -.19 + i * .1
        z = .435 - .018 * math.sin(math.pi * i / 4)
        sweep([P(-.8, v, z), P(.8, v, z)], .085, .032, wd)
    for z in (.56, .68, .80):
        v = -.235 - (z - .45) * .22
        sweep([P(-.8, v, z), P(.8, v, z)], .03, .095, wd)
    for u in (-.66, .66):
        curve = lambda *q: sweep([P(u, v, z) for v, z in q], .035, .03, ir, ax)
        curve((.25, 0), (.225, .08), (.19, .2), (.2, .32), (.235, .41))
        curve((-.27, 0), (-.235, .1), (-.2, .24), (-.205, .41), (-.25, .6), (-.31, .86), (-.345, .9))
        curve((.235, .41), (.1, .40), (-.05, .395), (-.205, .41))
        curve((.2, .41), (.245, .5), (.235, .6), (.17, .645), (.0, .65), (-.15, .655), (-.265, .67))
        curve((.19, .2), (.08, .27), (-.06, .28), (-.2, .24))


def stall(x, y, rot, col):
    a = math.radians(rot)
    P = lambda u, v, z: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a), z)
    wd = planks((0.15, 0.10, 0.06), .18, "x")
    box(P(0, 0, .75), (2.3, 1.1, .07), wd, rot); box(P(0, -.5, 0), (2.3, .05, .8), wd, rot)
    for u in (-1.1, 1.1):
        for v, h in ((-.6, 2.0), (.6, 2.5)):
            beam(P(u, v, 0), P(u, v, h), .07, wd)
    cl, wh = flat(col, .95, .6), flat((0.36, 0.33, 0.27), .95, .6)
    for i in range(8):  # pasiasta plandeka
        u0, u1 = -1.35 + i * .3375, -1.35 + (i + 1) * .3375
        sag = lambda u: -.07 * math.sin((u + 1.35) / 2.7 * math.pi * 3) ** 2
        mesh([P(u0, -.95, 1.86 + sag(u0)), P(u1, -.95, 1.86 + sag(u1)), P(u1, .75, 2.56 + sag(u1)), P(u0, .75, 2.56 + sag(u0)),
              P(u0, -.97, 1.62), P(u1, -.97, 1.62 + .05 * (i % 2))], [(0, 1, 2, 3), (4, 5, 1, 0)], cl if i % 2 else wh)
    for u in (-.8, -.35, .3, .8):
        heap(P(u, 0, .82), .2, .14, salt() if u < 0 else flat((0.2, 0.1, 0.05)), int(u * 10))


def arch(f, u, w, z, o, mat):
    n, pts = 8, []
    for s in (-1, 1):
        f.box(u + s * w, u + s * (w - .2), 0, o, 0, z, mat)
        prev = None
        for i in range(n + 1):
            t = i / n * math.radians(62)
            r = w * 1.9
            p = (u + s * (w - r + r * math.cos(t)), z + r * math.sin(t))
            if s * (p[0] - u) < 0:
                p = (u, p[1])
            if prev:
                a, b = f.p(prev[0], o / 2, prev[1]), f.p(p[0], o / 2, p[1])
                beam(a, b, .2, mat, o) if f.side in "EW" else beam(a, b, .2, mat, o)
            prev = p


def hook_iron(at, k=1.0, turn=0.0, M=None, st=None):
    """Hak do bel: zagięty kolec na trzonku z poprzecznym uchwytem. at to środek uchwytu. M: całe położenie zamiast at i turn."""
    st = st or metal((0.17, 0.165, 0.16), .72, .34)
    M = M or Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Scale(k, 4)
    g = lambda *p: tuple(M @ Vector(p))
    line = [(0, 0, 0), (.30, 0, 0), (.62, 0, .01), (.92, 0, 0), (1.18, 0, -.10), (1.34, 0, -.30), (1.34, 0, -.54), (1.18, 0, -.73), (.95, 0, -.80), (.76, 0, -.74)]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        rod(g(*a), g(*b), (.052 if i < 7 else .040 if i == 7 else .024) * k, st, 12)
        lathe(g(*b), [(0, -.048 * k), (.050 * k, 0), (0, .048 * k)] if i < 6 else [(0, -.03 * k), (.036 * k, 0), (0, .03 * k)] if i < 8 else [(0, -.01), (.01, 0), (0, .01)], st, 10)
    lathe(g(0, 0, -.36), [(.055 * k, 0), (.085 * k, .05 * k), (.075 * k, .24 * k), (.092 * k, .36 * k), (.075 * k, .48 * k), (.085 * k, .67 * k), (.055 * k, .72 * k)], timber((0.24, 0.135, 0.065), "z"), 16, Vector(g(0, 0, 1)) - Vector(g(0, 0, 0)))
