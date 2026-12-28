"""Film na początek gry: przewoźnik wiezie Marka do Salt Town.

    python arrival.py --preview             po trzy klatki z każdego ujęcia, do obejrzenia
    python arrival.py [--shots morze,lodz]  wszystkie klatki (około godziny), wznawia przerwaną pracę
    python arrival.py --part 0/4 --threads 1  co czwarta klatka, cztery takie procesy naraz są najszybsze
    python arrival.py --join                skleja klatki w assets/video/przybycie.ogv

Obraz ma 320x180, czyli tyle, ile zostaje między czarnymi pasami scenki, i 15 klatek na sekundę.
Miasteczko, wyspa i molo to ta sama scena, z której są tła w grze (world.py). Napisy i czas ujęć są w scripts/story.gd (CROSSING).
"""
import argparse
import math
import os
import pickle
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

import kit
import render
import title
import world
from kit import beam, box, flat, material, mesh, planks, rod

W, H, SS, FPS = 320, 180, 2, 15
SEA = -1.35
TAU = 2 * math.pi
FRAMES = os.path.join(render.ROOT, "tools", "cache", "arrival")
SHOTS = [("morze", 10.0), ("lodz", 9.5), ("list", 8.0), ("przewoznik", 5.5), ("wyspa", 9.5), ("miasto", 9.0), ("molo", 8.0), ("odplywa", 12.0)]  # nazwa i sekundy
DUSK = "colorbalance=bs=-.05:bm=-.04:rs=.02,eq=saturation=.62:gamma=1.2:contrast=.98:brightness=.004"  # klatki liczą się po ciemku, a gra zaczyna się późnym popołudniem, więc sklejanie robi z nich szarówkę
AT_SEA = ("morze", "lodz", "list", "przewoznik")  # tu miasteczka jeszcze nie widać, więc nie trzeba go budować


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


@material
def swell(g):
    """Ta sama woda co w grze, tylko drobne fale płyną: ich przesunięcie podaje węzeł o nazwie clock."""
    clock = g.n("CombineXYZ", {0: 0.0, 1: 0.0, 2: 0.0})
    clock.name = "clock"
    pos = g.n("VectorMath", {0: g.scaled(g.pos(), (1.0, .55, 1.0)), 1: clock.outputs[0]}, operation="ADD").outputs[0]
    h = g.math("ADD", g.noise(pos, 1.6, 6.0, .6), g.math("MULTIPLY", g.noise(pos, .5, 2.0), 1.5))
    g.out((.010, .020, .024), .09, g.bump(h, .6, .25))


class Sea:
    """Spokojne morze: wachlarz siatki przed kamerą, gęsty z bliska. Fale zależą od miejsca na świecie, więc nie jadą razem z kamerą."""
    def __init__(self):
        d = np.concatenate([[0.0], np.geomspace(.5, 60, 210), np.geomspace(64, 900, 30)])
        a = np.linspace(-1.05, 1.05, 260)
        self.d, self.a = np.meshgrid(d, a, indexing="ij")
        ny, nx = self.d.shape
        q = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel()
        f = np.stack([q, q + nx, q + nx + 1, q + 1], 1)
        self.ob = mesh(np.zeros((ny * nx, 3)).tolist(), f.tolist(), swell(), "swell", True)
        rng = np.random.default_rng(4)
        self.waves = []
        for _ in range(30):
            l = math.exp(rng.uniform(math.log(.7), math.log(9)))
            k, way = TAU / l, rng.normal(.5, .6)
            self.waves.append((k * math.cos(way), k * math.sin(way), math.sqrt(9.8 * k) * .8, rng.uniform(0, TAU), .0052 * l ** .85, l))

    def height(self, x, y, t, cell=0.0):
        z = np.zeros_like(x, dtype=float) + 0.0
        for kx, ky, w, ph, amp, l in self.waves:
            z = z + amp * np.clip(l / (cell * 5 + 1e-6) - .6, 0, 1) * np.cos(kx * x + ky * y - w * t + ph)
        return z

    def pose(self, eye, look, t):
        yaw = math.atan2(look.y - eye.y, look.x - eye.x)
        back = 1.5  # odrobinę za kamerę, żeby nie było widać krawędzi
        x = eye.x - back * math.cos(yaw) + self.d * np.cos(yaw + self.a)
        y = eye.y - back * math.sin(yaw) + self.d * np.sin(yaw + self.a)
        z = SEA + self.height(x, y, t, self.d * .02)
        self.ob.data.vertices.foreach_set("co", np.stack([x, y, z], -1).astype(np.float32).ravel())
        self.ob.data.update()
        for m in self.ob.data.materials:
            c = m.node_tree.nodes["clock"]
            c.inputs[0].default_value, c.inputs[1].default_value, c.inputs[2].default_value = t * -.22, t * .10, t * .16


class Body(title.Figure):
    """Postać, którą ustawia się kość po kości."""
    def __init__(self, model, tint):
        super().__init__(model)
        self.rig.animation_data.action = None
        self.bones = self.rig.pose.bones

    def rest(self):
        for b in self.bones:
            b.matrix_basis = Matrix.Identity(4)
        bpy.context.view_layer.update()

    def frame(self):
        """Układ postaci: przód, lewo, góra w układzie szkieletu."""
        return self.rig.matrix_world

    def turn(self, bone, axis, degrees):
        """Obraca kość wokół osi świata postaci (x: jej lewo, y: przód, z: góra)."""
        b = self.bones[bone]
        a = self.local(axis)
        p = b.matrix.translation.copy()
        b.matrix = Matrix.Translation(p) @ Matrix.Rotation(math.radians(degrees), 4, a) @ Matrix.Translation(-p) @ b.matrix
        bpy.context.view_layer.update()

    def local(self, v):
        """Kierunek w układzie postaci (lewo, przód, góra) na układ szkieletu."""
        m = (self.rig.matrix_world.to_3x3().normalized()).inverted() @ self.root.matrix_world.to_3x3().normalized()
        return (m @ Vector((v[0], -v[1], v[2]))).normalized()

    def aim(self, bone, way):
        """Kość pokazuje w kierunku way (lewo, przód, góra)."""
        b = self.bones[bone]
        d = self.local(way)
        q = (b.tail - b.head).normalized().rotation_difference(d)
        p = b.matrix.translation.copy()
        b.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ b.matrix
        bpy.context.view_layer.update()

    def reach(self, side, goal, elbow):
        """Dłoń sięga do punktu na świecie, a łokieć odstaje w stronę elbow (lewo, przód, góra)."""
        arm, fore, hand = (self.bones[n + "." + side] for n in ("arm", "fore", "hand"))
        inv = self.rig.matrix_world.inverted()
        g, s = inv @ Vector(goal), arm.head.copy()
        a, b = (fore.head - arm.head).length, (hand.head - fore.head).length
        v = g - s
        d = min(v.length, (a + b) * .995)
        v = v.normalized()
        k = (a * a + d * d - b * b) / (2 * a * d)
        e = self.local(elbow)
        e = (e - v * e.dot(v)).normalized()
        mid = s + v * a * k + e * a * math.sqrt(max(0, 1 - k * k))
        for bone, to in ((arm, mid), (fore, s + v * d)):
            q = (bone.tail - bone.head).normalized().rotation_difference((to - bone.head).normalized())
            p = bone.matrix.translation.copy()
            bone.matrix = Matrix.Translation(p) @ q.to_matrix().to_4x4() @ Matrix.Translation(-p) @ bone.matrix
            bpy.context.view_layer.update()


class Boat:
    """Łódź z latarnią na dziobie. Dziób jest w stronę +Y."""
    L = 4.6

    def __init__(self):
        old = set(bpy.data.objects)
        self.hull = bpy.data.objects.new("hull", None)
        bpy.context.scene.collection.objects.link(self.hull)
        kit.boat(0, 0, 0, 0, self.L, (.085, .060, .040))
        for o in [o for o in bpy.data.objects if o not in old and o is not self.hull and o.name.split(".")[0] != "boat"]:
            bpy.data.objects.remove(o)  # ławki z gry wystają przez burty, a z bliska to widać
        wood = planks((.13, .095, .060), .18, "y")
        for t in (.22, .55, .80):
            wide = 1.7 * .85 * math.sin(math.pi * min(1, t * .62 + .38)) ** .6
            box((0, (t - .5) * self.L, .5), (wide, .28, .05), planks((.12, .085, .050), .2, "x"))
        box((0, -.75, .15), (.80, 2.6, .04), wood)  # podłoga, pod nią zostaje woda
        rod((0, 1.98, .7), (0, 2.02, 1.62), .022, kit.IRON())
        rod((0, 2.02, 1.62), (0, 1.80, 1.66), .014, kit.IRON())
        lamp = set(bpy.data.objects)
        kit.lamp_head((0, 0, 0), True, kit.WARM, 46)
        small = Matrix.Translation((0, 1.80, 1.36)) @ Matrix.Scale(.62, 4)
        for o in [o for o in bpy.data.objects if o not in lamp]:
            o.matrix_basis = small @ o.matrix_basis
        self.parts = [o for o in bpy.data.objects if o not in old and o is not self.hull]
        kit.anchor(self.parts)
        for o in self.parts:
            m = o.matrix_basis.copy()
            o.parent = self.hull
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_basis = m
        self.flame = next(o for o in self.parts if o.type == "LIGHT")
        self.flame.visible_glossy = False
        pane = next(o for o in self.parts if o.type == "MESH" and any(m.name.startswith("glow") for m in o.data.materials))
        own = pane.data.materials[0].copy()  # osobny materiał, bo ten jest wspólny z latarniami miasteczka, a one nie gasną
        pane.data.materials[0] = own
        self.glow = next(l.from_node for l in own.node_tree.links if l.to_socket.name == "Emission Strength").inputs[1]
        self.oar = bpy.data.objects.new("oar", None)
        bpy.context.scene.collection.objects.link(self.oar)
        old = set(bpy.data.objects)
        rod((0, 0, 0), (0, 0, -2.5), .024, wood)
        box((0, 0, -2.75), (.16, .03, .75), wood)
        kit.anchor([o for o in bpy.data.objects if o not in old])
        for o in [o for o in bpy.data.objects if o not in old]:
            m = o.matrix_basis.copy()
            o.parent = self.oar
            o.matrix_parent_inverse = Matrix.Identity(4)
            o.matrix_basis = m

    def pose(self, sea, x, y, heading, t, lit=1.0):
        """heading: 0 to wschód, 90 północ."""
        a = math.radians(heading)
        f, s = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
        h = lambda p, q: float(sea.height(np.array(x + f.x * p + s.x * q), np.array(y + f.y * p + s.y * q), t))
        bow, stern, port, star = h(1.8, 0), h(-1.8, 0), h(0, .7), h(0, -.7)
        pitch, roll = math.atan2(bow - stern, 3.6) * .8, math.atan2(port - star, 1.4) * .55 + .018 * math.sin(t * 2.4)
        self.hull.matrix_world = Matrix.Translation((x, y, SEA - .05 + (bow + stern) / 2)) @ Matrix.Rotation(a - math.pi / 2, 4, "Z") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(-roll, 4, "Y")
        k = lit * (1 + .10 * math.sin(t * 9.1) * math.sin(t * 3.7 + 1))
        self.flame.data.energy = 46 * k
        self.glow.default_value = 3.2 * lit
        bpy.context.view_layer.update()

    def at(self, x, y, z):
        return self.hull.matrix_world @ Vector((x, y, z))


class Stage:
    def __init__(self, town):
        self.town = []
        if town:
            world.build()
            for o in list(bpy.data.objects):
                if o.type == "MESH" and o.dimensions.x > 300 and o.dimensions.z < .5:  # nieruchome morze z gry
                    bpy.data.objects.remove(o)
            bpy.context.view_layer.update()
            for o in list(bpy.data.objects):  # wschodnia część miasteczka ginie we mgle, a bez niej klatka liczy się dużo szybciej
                if o.type in ("MESH", "LIGHT", "FONT", "CURVE") and o.name.split(".")[0] not in ("land", "moon"):
                    x = min((o.matrix_world @ Vector(c)).x for c in o.bound_box) if o.type != "LIGHT" else o.matrix_world.translation.x
                    y = o.matrix_world.translation.y if o.matrix_world.translation.length > .1 else sum((o.matrix_world @ Vector(c)).y for c in o.bound_box) / 8
                    if x > 45 or abs(y + 5) > 75:
                        bpy.data.objects.remove(o)
            print("obiektów:", len(bpy.data.objects), flush=True)
        else:
            sun = bpy.data.lights.new("moon", "SUN")
            sun.color, sun.energy, sun.angle = world.MOON["color"], world.MOON["energy"], math.radians(3)
            ob = bpy.data.objects.new("moon", sun)
            ob.rotation_euler = (math.radians(48), 0, math.radians(-38))
            bpy.context.scene.collection.objects.link(ob)
        self.sea, self.boat = Sea(), Boat()
        self.mark, self.man = Body("hero", 1), Body("dockworker", 1)
        paper = flat((.62, .57, .44), .85, .1, .3)
        self.letter = mesh([(-.075, 0, -.10), (.075, 0, -.10), (.075, .012, 0), (-.075, .012, 0), (-.075, 0, .10), (.075, 0, .10)], [(0, 1, 2, 3), (3, 2, 5, 4)], paper, "letter")
        self.rim = kit.lamp((0, 0, -50), (.55, .72, 1.0), 0, .6, export=False)  # zimne światło zza pleców, żeby sylwetka odcinała się od mgły
        self.rim.visible_glossy = False

    def sit(self, look=0.0, nod=0.0, letter=False, t=0.0):
        """Mark siedzi na środkowej ławce i patrzy na dziób. look: o ile stopni obraca głowę w lewo."""
        m, b = self.mark, self.boat
        m.root.rotation_mode = "QUATERNION"
        seat = b.at(0, .23, .53)
        m.root.matrix_world = b.hull.matrix_world @ Matrix.Rotation(math.pi, 4, "Z")
        bpy.context.view_layer.update()
        m.rest()
        hips = m.rig.matrix_world @ m.bones["hips"].head
        m.root.matrix_world = Matrix.Translation(seat + b.hull.matrix_world.to_3x3() @ Vector((0, 0, .12)) - hips) @ m.root.matrix_world
        bpy.context.view_layer.update()
        breath = math.sin(t * 1.7) * .8
        m.turn("spine", (1, 0, 0), 10 + breath)
        m.turn("chest", (1, 0, 0), 9 + breath)
        for s, k in (("L", 1), ("R", -1)):
            m.aim("thigh." + s, (.20 * k, 1, -.06))
            m.aim("shin." + s, (.03 * k, .12, -1))
            m.aim("foot." + s, (.12 * k, 1, -.25))
        for s, k in (("L", 1), ("R", -1)):  # w układzie łodzi lewo postaci to -x
            goal = b.at(-.085 * k, .23 + .40, .53 + .46) if letter else b.at(-.17 * k, .23 + .47, .53 + .20)
            m.reach(s, goal, (k, -.25, -.7))
            m.aim("hand." + s, (-.30 * k, .7, .35) if letter else (-.1 * k, 1, -.35))
        m.turn("neck", (1, 0, 0), nod * .4)
        m.turn("head", (1, 0, 0), nod * .6)
        m.turn("neck", (0, 0, 1), look * .4)
        m.turn("head", (0, 0, 1), look * .6)
        self.letter.hide_render = not letter
        if letter:
            self.letter.matrix_world = b.hull.matrix_world @ Matrix.Translation((0, .23 + .50, .53 + .53)) @ Matrix.Rotation(math.radians(-38 + math.sin(t * 5) * 1.5), 4, "X")

    def scull(self, t, look=0.0, rest=False):
        """Przewoźnik stoi na rufie jak gondolier i pcha łódź jednym długim wiosłem. look: o ile stopni obraca głowę w lewo."""
        m, b = self.man, self.boat
        p = .5 if rest else t * TAU / 3.0
        push, lift = 0.0 if rest else math.sin(p), 0.0 if rest else max(0.0, math.cos(p))
        m.root.rotation_mode = "QUATERNION"
        m.root.matrix_world = b.hull.matrix_world @ Matrix.Translation((-.02, -1.52, .17)) @ Matrix.Rotation(math.pi - .42, 4, "Z")
        bpy.context.view_layer.update()
        m.rest()
        pivot, grip = Vector((.74, -1.72, .86)), Vector((.20, -1.10 + .17 * push, 1.30 - .11 * lift))
        way = (pivot - grip).normalized()
        b.oar.matrix_world = b.hull.matrix_world @ (Matrix.Translation(grip - way * .10) @ way.to_track_quat("-Z", "Y").to_matrix().to_4x4())
        m.turn("spine", (1, 0, 0), 9 + 6 * push)
        m.turn("chest", (0, 0, 1), -5 * push)
        for s, k in (("L", 1), ("R", -1)):
            m.aim("thigh." + s, (.15 * k, .22 * k + .05 * push, -1))
            m.aim("shin." + s, (.08 * k, -.10 + .05 * push, -1))
            m.aim("foot." + s, (.15 * k, 1, -.25))
        for s, k, along in (("L", 1, 0.0), ("R", -1, .30)):
            m.reach(s, b.hull.matrix_world @ (grip + way * along + Vector((0, -.05, .03))), (k, -.3, -.7))
        m.turn("head", (1, 0, 0), 6 - 4 * push)
        m.turn("neck", (0, 0, 1), (look - 24) * .4)
        m.turn("head", (0, 0, 1), (look - 24) * .6)

    def stand(self, x, y, yaw, t):
        """Mark na molo. yaw 0 patrzy na wschód, 90 na północ."""
        m = self.mark
        self.letter.hide_render = True
        m.root.rotation_mode = "XYZ"
        m.root.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(yaw + 90), 4, "Z")
        bpy.context.view_layer.update()
        m.play("idle", t / 7.8)

    # ------------------------------------------------------------- ujęcia ---
    def shoot(self, name, t, length):
        """Ustawia wszystko na chwilę t. Zwraca kamerę: skąd, dokąd, kąt, i gęstość mgły."""
        b, k = self.boat, t / length
        self.rim.data.energy = 0
        self.rim.location = (0, 0, -50)
        clock = t + 40 * [n for n, _ in SHOTS].index(name)
        self.mark.rig.animation_data.action = None
        self.man.root.scale = (1, 1, 1)
        if name == "morze":  # z mgły wyłania się światło, potem łódź
            b.pose(self.sea, -230 + t * 1.55, 60 - t * .25, -9, clock)
            self.sit(t=clock)
            self.scull(clock)
            eye = Vector((-206.5 + t * .10, 52.6, SEA + .62))
            return eye, Vector((-230 + t * 1.45, 60 - t * .25, SEA + 1.35)), 30, .055
        if name == "lodz":  # kamera płynie przed dziobem, widać obu
            b.pose(self.sea, -200 + t * 1.3, 50, 0, clock)
            self.sit(8 * math.sin(t * .5), 4, t=clock)
            self.scull(clock)
            self.back(-3.6, 2.4, 90)
            eye = b.hull.matrix_world.translation + Vector((mix(5.0, 4.3, k), mix(-3.1, -2.5, k), 1.75))
            return eye, b.hull.matrix_world.translation + Vector((-.45, .05, 1.20)), 33, .040
        if name == "list":  # list w dłoniach
            b.pose(self.sea, -180 + t * 1.3, 50, 0, clock)
            self.sit(0, mix(27, 22, ease((k - .6) * 3)), True, clock)
            self.scull(clock)
            self.back(-1.8, 2.0, 40)
            eye = b.at(mix(1.05, .92, k), mix(1.55, 1.45, k), mix(1.60, 1.54, k))
            return eye, b.at(-.02, .45, 1.10), 34, .045
        if name == "przewoznik":  # twarz tego, kto wiosłuje
            b.pose(self.sea, -165 + t * 1.3, 50, 0, clock)
            self.sit(t=clock)
            self.scull(clock, mix(-4, 40, ease((k - .22) * 2.6)))
            self.back(-3.4, 1.9, 90)
            self.rim.location = b.at(1.6, -3.0, 2.6)
            self.boat.flame.data.energy *= 1.8
            eye = b.at(mix(-.72, -.62, k), mix(.25, .05, k), mix(1.30, 1.34, k))
            return eye, b.at(.06, -1.50, 1.66), 30, .045
        if name == "wyspa":  # obok przesuwa się wyspa z krzyżem, Mark odwraca głowę
            b.pose(self.sea, -63.5 + t * 1.25, 3.0, 0, clock)
            self.sit(mix(-8, -58, ease((k - .12) * 2.4)), -4, t=clock)
            self.scull(clock)
            eye = b.at(-1.75, -.55, 2.0)
            return eye, Vector((mix(-54, -51.5, k), -17.6, .9)), 46, mix(.050, .024, ease(k * 1.7))
        if name == "miasto":  # nad dziobem zapalają się światła
            b.pose(self.sea, -57 + t * 1.35, 1.6, 0, clock)
            self.sit(0, -5, t=clock)
            self.scull(clock)
            eye = b.at(.50, -2.5, 2.15)
            return eye, Vector((b.hull.matrix_world.translation.x + 25, 1.0, -.9)), 46, mix(.075, .019, ease(k * 1.25))
        if name == "molo":  # łódź przybija
            q = 1 - (1 - min(1, k * 1.12)) ** 2
            b.pose(self.sea, mix(-39, -28.6, q), mix(5.0, 1.0, q), mix(-24, -52, ease(k * 1.15)), clock)
            self.sit(mix(0, 20, k), -6, t=clock)
            self.scull(clock, rest=k > .8)
            return Vector((mix(-19.9, -21.4, ease(k)), mix(-1.2, -.9, k), 1.6)), Vector((mix(-34, -28.3, ease(k)), mix(2.6, 1.1, ease(k)), mix(.1, -.15, k))), 40, .024
        # łódź odpływa, światło maleje i nagle gaśnie
        b.pose(self.sea, -30.5 - (.40 * t + .17 * t * t), 2.3 + t * .52, 170, clock, 1.0 if t < 8.6 else .35 if t < 8.75 else .9 if t < 8.95 else 0.0)
        self.stand(-24.96, -.32, 180, clock)
        for o in self.man.meshes:
            o.hide_render = False
        self.scull(clock)
        return Vector((mix(-19.6, -20.4, k), mix(-1.35, -1.15, k), mix(1.75, 1.68, k))), Vector((-32, 1.0, .75)), 38, mix(.030, .090, ease((t - 7.0) / 4.0))

    def record(self, name, i, length):
        """Ustawienie jednej klatki jako same liczby. Liczy je lekka scena bez miasteczka, bo tam każda poprawka kości trwa chwilę, a nie ćwierć sekundy."""
        view = self.shoot(name, i / FPS, length)
        bpy.context.view_layer.update()
        q = lambda m: [tuple(v) for v in m]
        b = self.boat
        return dict(view=(tuple(view[0]), tuple(view[1]), *view[2:]), rim=(tuple(self.rim.location), self.rim.data.energy), flame=(b.flame.data.energy, b.glow.default_value),
                    hidden=self.letter.hide_render, things=[q(o.matrix_world) for o in self.things()], bones=[[q(p.matrix_basis) for p in f.bones] for f in (self.mark, self.man)])

    def things(self):
        return self.boat.hull, self.boat.oar, self.letter, self.mark.root, self.man.root

    def replay(self, d):
        for o, m in zip(self.things(), d["things"]):
            o.matrix_world = Matrix(m)
        for f, bones in zip((self.mark, self.man), d["bones"]):
            f.rig.animation_data.action = None
            for p, m in zip(f.bones, bones):
                p.matrix_basis = Matrix(m)
        self.letter.hide_render = d["hidden"]
        self.rim.location, self.rim.data.energy = d["rim"]
        self.boat.flame.data.energy, self.boat.glow.default_value = d["flame"]
        eye, look, fov, density = d["view"]
        return Vector(eye), Vector(look), fov, density

    def back(self, along, up, power):
        self.rim.location = self.boat.at(-1.2, along, up)
        self.rim.data.energy = power


# ------------------------------------------------------------- wywoływanie ---
NIGHT = .62  # na morzu jest ciemniej niż w miasteczku
CLOUDS = [np.asarray(Image.fromarray((np.random.default_rng(7 + i).random(s) * 255).astype(np.uint8)).resize((1024, 256), Image.BICUBIC), np.float32) / 255 for i, s in enumerate(((9, 13), (24, 34)))]


def develop(rgb, z, eye, look, fov, density):
    """Mgła jak w tłach gry (render.develop), ale chmury trzymają się nieba, a nie kadru."""
    m = render.cam_matrix(dict(pos=eye, at=look))
    hh, ww = z.shape
    k = .5 * hh / math.tan(math.radians(fov) / 2)
    xx, yy = np.meshgrid((np.arange(ww) + .5 - ww / 2) / k, (hh / 2 - np.arange(hh) - .5) / k)
    r = np.stack([xx, yy, -np.ones_like(xx)], -1) @ np.array(m.to_3x3()).T
    az, el = np.arctan2(r[..., 1], r[..., 0]), np.arctan2(r[..., 2], np.hypot(r[..., 0], r[..., 1]))
    u = (np.abs(((az - 1.0) / TAU) % 1 * 2 - 1) * 1023).astype(int)  # w lustrzanym odbiciu, więc bez szwu
    v = np.clip((1 - el) * 255, 0, 255).astype(int)
    col = np.array(world.FOG["color"], np.float32) * NIGHT
    sk = 1 + (np.clip(el / .22, 0, 1) * (.60 * CLOUDS[0][v, u] + .22 * CLOUDS[1][v, u] - .45))
    f = np.where(z > 700, 1.0, 1 - np.exp(-np.maximum(z - 7, 0) * density))[..., None]
    out = rgb * (1 - f) + (col * sk[..., None]) * f
    minv = m.inverted()
    for p, color, power, haze in GLOWS:  # poświata lamp we mgle
        q = minv @ p
        if q.z > -.6:
            continue
        d = -q.z
        x, y = ww / 2 + q.x / d * k, hh / 2 - q.y / d * k
        xi, yi = int(np.clip(x, 0, ww - 1)), int(np.clip(y, 0, hh - 1))
        near = z[max(0, yi - 2):yi + 3, max(0, xi - 2):xi + 3]
        out_by = max(-x, x - ww, -y, y - hh, 0)  # lampa poza kadrem przygasa stopniowo, inaczej jej poświata znikałaby w jednej klatce
        if out_by >= 200 or out_by == 0 and near.max() < d - .6:
            continue
        X, Y = np.meshgrid(np.arange(ww) - x, np.arange(hh) - y)
        r2 = X * X + Y * Y
        s1, s2 = max(4, .42 * k / d), max(13, 1.7 * k / d)
        a = haze * math.exp(-d * density * .55) * power * ease(1 - out_by / 200)
        out = out + (a * np.exp(-r2 / (2 * s1 * s1)) + a * .30 * np.exp(-np.sqrt(r2) / s2))[..., None].astype(np.float32) * np.array(color, np.float32)
    x = render.tonemap(out)
    blur = np.asarray(Image.fromarray((x * 255).astype(np.uint8)).resize((ww // 2, hh // 2), Image.BOX).resize((ww, hh), Image.BILINEAR), np.float32) / 255
    x = np.clip(x + .35 * (x - blur), 0, 1)
    return Image.fromarray((x * 255 + .5).astype(np.uint8))


GLOWS = []


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--shots", default=",".join(n for n, _ in SHOTS))
    a.add_argument("--preview", action="store_true")
    a.add_argument("--at", default="", help="chwile w sekundach zamiast wszystkich klatek")
    a.add_argument("--samples", type=int, default=9)
    a.add_argument("--threads", type=int, default=0)
    a.add_argument("--part", default="0/1", help="na przykład 0/4: co czwarta klatka, więc cztery procesy mogą liczyć obok siebie")
    a.add_argument("--record", action="store_true", help="tylko ruch postaci i łodzi, wywołuje się samo przed renderem")
    a.add_argument("--join", action="store_true")
    a.add_argument("--out", default=FRAMES)
    a = a.parse_args()
    if a.join:
        return join(a.out)
    os.makedirs(a.out, exist_ok=True)
    names = a.shots.split(",")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    t0 = time.time()
    poses = os.path.join(a.out, "ruch_%s.pickle" % a.part.replace("/", "_"))
    if a.record:
        stage = Stage(False)
        with open(poses, "wb") as f:
            pickle.dump({(n, i): stage.record(n, i, dict(SHOTS)[n]) for n in names for i in range(round(dict(SHOTS)[n] * FPS))}, f)
        return
    subprocess.run([sys.executable, os.path.abspath(__file__), "--record", "--shots", a.shots, "--part", a.part, "--out", a.out], check=True, stdout=subprocess.DEVNULL)
    with open(poses, "rb") as f:
        moves = pickle.load(f)
    os.remove(poses)
    stage = Stage(any(n not in AT_SEA for n in names))
    s = render.setup(a.samples)
    s.render.resolution_x, s.render.resolution_y = W * SS, H * SS
    v = s.view_layers[0]
    v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_glossy_color = False
    if a.threads:
        s.render.threads_mode, s.render.threads = "FIXED", a.threads
    s.cycles.use_animated_seed = False
    print("scena %.0fs" % (time.time() - t0), flush=True)
    for name in names:
        length = dict(SHOTS)[name]
        n = round(length * FPS)
        frames = [round(float(q) * FPS) for q in a.at.split(",")] if a.at else [int(n * q) for q in (.05, .5, .95)] if a.preview else range(n)
        part, of = map(int, a.part.split("/"))
        for i in frames[part::of]:
            path = os.path.join(a.out, "%s_%03d.png" % (name, i))
            if os.path.exists(path) and not (a.preview or a.at):
                continue
            t = time.time()
            eye, look, fov, density = stage.replay(moves[name, i])
            stage.sea.pose(eye, look, i / FPS + 40 * [q for q, _ in SHOTS].index(name))
            cam = render.aim(s, dict(pos=eye, at=look, fov=fov, near=.05))
            cam.data.clip_end = 1000
            bpy.context.view_layer.update()
            GLOWS[:] = [(Vector(l["pos"]), l["color"], (l["power"] / 260) ** .5, .075) for l in kit.LIGHTS if stage.town is not None and not l["flicker"]]
            GLOWS[:] = [g for g in GLOWS if g[0].length > 12 or g[0].z > 1.9]
            if stage.boat.flame.data.energy > 1:
                GLOWS.append((stage.boat.flame.matrix_world.translation.copy(), kit.WARM, .75 * stage.boat.flame.data.energy / 46, .075))
            rgb, z, _ = render.shoot(s, "/tmp/arrival_%s_%03d_%d.exr" % (name, i, os.getpid()))
            rgb = np.minimum(rgb, 2.0).reshape(H, SS, W, SS, 3).mean((1, 3))
            z = z.reshape(H, SS, W, SS).min((1, 3))
            develop(rgb, z, eye, look, fov, density).save(path)
            print("%s %d %.1fs" % (name, i, time.time() - t), flush=True)


def join(folder):
    """Wszystkie ujęcia po kolei w jednym filmie. Theora, bo tylko ją Godot odtwarza bez dodatków."""
    out = os.path.join(render.ROOT, "assets", "video", "przybycie.ogv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-", "-vf", DUSK,
                          "-c:v", "libtheora", "-q:v", "9", "-g", "30", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    n = 0
    for name, length in SHOTS:
        for i in range(round(length * FPS)):
            p.stdin.write(np.asarray(Image.open(os.path.join(folder, "%s_%03d.png" % (name, i))).convert("RGB")).tobytes())
            n += 1
    p.stdin.close()
    p.wait()
    print("%s: %d klatek, %.1f s, %d kB" % (out, n, n / FPS, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
