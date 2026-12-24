"""Buduje postacie (model, tekstura 512x512, szkielet, animacje) i zapisuje je jako GLB w assets/models.

    python characters.py [hero zombie ...]

Ciała, twarze i ubrania pochodzą z danych MakeHuman (CC0, patrz human.py), a figure.py upraszcza je do około 4000 trójkątów.
Postać patrzy w -Y. Obroty kości podaje się w stopniach, w osiach świata:
  X dodatni: tułów w przód, noga lub ręka w tył    Y: przechył na bok    Z: skręt
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import figure
from figure import cloud
from human import Human

OUT = os.path.normpath(os.path.join(HERE, "..", "..", "assets", "models"))
FPS = 30

SKELETON = {}  # nazwa: (rodzic, początek, koniec), wypełniane dla każdej postaci z jej własnych proporcji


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
                low = min(low, (h + R_ @ Vector((0, .06, -a.z))).z, (h + R_ @ Vector((0, -.19, -a.z))).z)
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
    A.make("aim_down", [(0, add(AIM, up)), (.8, add(add(AIM, up), {"chest": (1, 0, 0)})), (1.6, add(AIM, up))])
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
    # podnoszenie się po upadku: najpierw drgnięcie, potem jednym szarpnięciem do góry
    sit = merge(LIE_BACK, {"hips": (-52, 0, 0), "spine": (26, 6, 0), "chest": (22, 0, 0), "neck": (10, 0, 0), "head": (-20, 22, 16), "arm.L": (34, -22, 0), "fore.L": (-10, 0, 0), "arm.R": (40, 20, 0), "fore.R": (-8, 0, 0),
                           "thigh.L": (-44, -8, 0), "shin.L": (62, 0, 0), "foot.L": (4, 0, 8), "thigh.R": (-16, 10, 0), "shin.R": (20, 0, 0), "foot.R": (12, 0, -20)})
    crouch = add(U, {"head": (-10, 0, 0)})
    A.make("rise_back", [(0, LIE_BACK), (.10, add(LIE_BACK, {"chest": (10, 0, 6), "head": (14, 0, -20), "fore.L": (-20, 0, 0)})), (.24, LIE_BACK), (.75, sit), (1.0, add(sit, {"head": (-6, -10, -12)})), (1.6, crouch),
                         (2.1, add(Z, {"spine": (24, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (26, 0, 0), "head": (-14, 0, 0)})), (2.6, Z)])
    prop = {"hips": (76, 0, 0), "spine": (-14, 0, 0), "chest": (-14, 0, 6), "neck": (-10, 0, 0), "head": (-26, 14, 10), "arm.L": (-56, -14, 0), "fore.L": (-12, 0, 0), "arm.R": (-46, 14, 0), "fore.R": (-20, 0, 0),
            "hand.L": (40, 0, 0), "hand.R": (40, 0, 0), "thigh.L": (-14, -8, 0), "shin.L": (18, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-4, 8, 0), "shin.R": (8, 0, 0), "foot.R": (46, 0, 0)}
    A.make("rise_front", [(0, LIE_FRONT), (.10, add(LIE_FRONT, {"arm.L": (12, 0, 0), "head": (-10, 0, -14)})), (.22, LIE_FRONT), (.7, prop), (.95, add(prop, {"head": (-4, -12, -8)})), (1.5, crouch),
                          (2.0, add(Z, {"spine": (24, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (26, 0, 0), "head": (-14, 0, 0)})), (2.5, Z)])
    knees = {"hips": (4, 0, 0), "spine": (16, 0, 4), "chest": (10, 0, 6), "head": (28, 0, 0), "thigh.L": (-22, -4, 0), "shin.L": (108, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-10, 6, 0), "shin.R": (100, 0, 0), "foot.R": (40, 0, 0),
             "arm.L": (8, -10, 0), "fore.L": (-14, 0, 0), "arm.R": (14, 10, 0), "fore.R": (-10, 0, 0)}
    A.make("fall_front", [(0, Z), (.10, add(Z, {"spine": (18, 0, 8), "head": (16, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (30, 0, 0)})), (.42, knees), (.62, add(knees, {"spine": (6, 0, 0)})),
                          (.95, merge(LIE_FRONT, {"air": .02})), (1.05, LIE_FRONT), (2.0, LIE_FRONT)])
    twitch = {"arm.L": (8, 0, 0), "fore.R": (-16, 0, 0), "head": (4, 0, -9), "shin.L": (9, 0, 0)}
    A.make("twitch_back", [(0, LIE_BACK), (.07, add(LIE_BACK, twitch)), (.16, LIE_BACK), (.24, add(LIE_BACK, twitch)), (.4, LIE_BACK), (1.0, LIE_BACK)])
    A.make("twitch_front", [(0, LIE_FRONT), (.07, add(LIE_FRONT, twitch)), (.16, LIE_FRONT), (.24, add(LIE_FRONT, twitch)), (.4, LIE_FRONT), (1.0, LIE_FRONT)])
    grab = add(LIE_FRONT, {"spine": (-12, 0, 0), "chest": (-16, 0, -8), "head": (-34, 0, -44), "arm.R": (-130, 0, 0), "fore.R": (14, 0, 0)})
    A.make("snatch", [(0, LIE_FRONT), (.14, grab), (.42, add(grab, {"fore.R": (-26, 0, 0), "chest": (-4, 0, 6)})), (.8, LIE_FRONT)])
    # rzut na gracza: przysiad z wyciem, lot z wyciągniętymi rękami, a po chybieniu upadek na twarz
    coil = add(Z, {"spine": (22, 0, 0), "chest": (6, 0, 0), "head": (-30, -14, -6), "arm.L": (34, -18, 0), "arm.R": (30, 18, 0), "fore.L": (-46, 0, 0), "fore.R": (-50, 0, 0), "thigh.L": (-34, 0, 0), "shin.L": (48, 0, 0), "thigh.R": (-30, 0, 0), "shin.R": (56, 0, 0), "foot.L": (-12, 0, 0), "foot.R": (-8, 0, 0)})
    fly = {"hips": (46, 0, 0), "spine": (10, 0, 0), "chest": (4, 0, 0), "neck": (-10, 0, 0), "head": (-28, 0, 10), "arm.L": (-118, -6, 0), "fore.L": (-10, 0, 0), "arm.R": (-126, 6, 0), "fore.R": (-6, 0, 0), "hand.L": (24, 0, 0), "hand.R": (24, 0, 0),
           "thigh.L": (-52, 0, 0), "shin.L": (44, 0, 0), "foot.L": (10, 0, 0), "thigh.R": (4, 0, 0), "shin.R": (22, 0, 0), "foot.R": (40, 0, 0)}
    A.make("coil", [(0, Z), (.22, coil), (.34, add(coil, {"head": (-6, 8, 6)})), (.46, coil)])
    A.make("leap", [(0, coil), (.12, merge(fly, {"air": .10})), (.34, merge(fly, {"air": .12})), (.5, add(merge(fly, {"air": .02}), {"spine": (8, 0, 0)}))])
    A.make("leap_miss", [(0, fly), (.22, merge(add(LIE_FRONT, {"hips": (-16, 0, 0), "arm.L": (0, 0, 0)}), {"air": .03})), (.34, LIE_FRONT), (1.0, LIE_FRONT)])

    def rush(q, p):
        s, c = math.sin(p), math.cos(p)
        q = merge(q, {"arm.L": (-84 + 9 * s, -5, 0), "fore.L": (-10 + 8 * c, 0, 0), "hand.L": (24, 0, 0), "arm.R": (-70 - 9 * s, 5, 0), "fore.R": (-18, 0, 0), "hand.R": (26, 0, 0)})
        return add(q, {"spine": (10, 6 * s, 0), "chest": (6, 5 * s, 5 * c), "head": (-8, 16 - 6 * s, 7 * c), "foot.R": (0, 0, -20)})
    A.make("rush", gait(.82, 28, 46, 0, 0, 12, 7, 5, .01, rush))
    A.make("rise", [(0, T), (.6, F), (1.3, U), (2.1, add(Z, {"spine": (24, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (26, 0, 0), "head": (16, 0, 0)})), (2.8, Z)])


def corpse_anims(A):
    sit = {"hips": (-24, 0, 0), "spine": (6, 3, 0), "chest": (10, 5, 0), "neck": (14, 0, 0), "head": (24, 14, 10), "thigh.L": (-64, -10, 0), "shin.L": (8, 0, 0), "foot.L": (14, 0, 24), "thigh.R": (-84, 12, 0), "shin.R": (46, 0, 0), "foot.R": (8, 0, -14),
           "arm.L": (10, -16, 0), "fore.L": (-14, 0, 0), "arm.R": (-14, 8, 0), "fore.R": (-34, 0, 22)}
    A.make("sit", [(0, sit), (1, sit)])
    A.make("lie", [(0, LIE_BACK), (1, LIE_BACK)])


def mixed(*pairs):
    return {("macrodetails/" + k if k.startswith(("caucasian", "universal")) else k): v for k, v in pairs}


MAN = mixed(("caucasian-male-young", .62), ("caucasian-male-old", .38), ("universal-male-young-maxmuscle-averageweight", .62),
            ("universal-male-old-maxmuscle-averageweight", .38), ("head/head-square", .6), ("chin/chin-width-incr", .4), ("eyes/l-eye-scale-incr", .3), ("eyes/r-eye-scale-incr", .3))
OLD = mixed(("caucasian-male-old", 1), ("universal-male-old-averagemuscle-averageweight", 1), ("cheek/l-cheek-volume-decr", 1), ("cheek/r-cheek-volume-decr", 1))
THIN = mixed(("caucasian-male-young", .4), ("caucasian-male-old", .6), ("universal-male-young-minmuscle-minweight", .4), ("universal-male-old-minmuscle-minweight", .6), ("cheek/l-cheek-volume-decr", 1), ("cheek/r-cheek-volume-decr", 1))
FAT = mixed(("caucasian-male-old", 1), ("universal-male-old-averagemuscle-averageweight", .35), ("universal-male-old-averagemuscle-maxweight", .65))


def hue(color, amount=1.0, gain=1.0):
    """Przebarwia tkaninę, zostawiając jej fakturę."""
    k = np.array(color, np.float32) / 255

    def f(a):
        g = a.mean(-1, keepdims=True)
        return (a * (1 - amount) + g / max(float(np.median(g[g > .04])) if (g > .04).any() else 1, .08) * k * amount) * gain
    return f


def grime(c, pos, seed, hem=.5, dust=.35):
    """Brud od dołu i plamy."""
    n = cloud(pos, .16, seed)
    k = np.clip((n - .52) * 3.2, 0, 1) * dust + np.clip(1 - pos[..., 2] / hem, 0, 1) ** 1.5 * .45
    c[:] = c * (1 - k[..., None]) + np.array([.17, .15, .125], np.float32) * k[..., None]


def bleed(c, pos, seed, spots, amount=1.0):
    """spots: [(x, y, z, promień)] miejsca, skąd krew spływa w dół."""
    n, fine = cloud(pos, .09, seed), cloud(pos, .025, seed + 5)
    k = np.full(n.shape, -9, np.float32)
    for x, y, z, r in spots:
        d = pos - np.array([x, y, z], np.float32)
        d[..., 2] = np.where(d[..., 2] < 0, d[..., 2] * .42, d[..., 2] * 1.3)
        k = np.maximum(k, 1.25 - np.linalg.norm(d, axis=-1) / r)
    k = np.clip((k + (n - .5) * 1.5 + (fine - .5) * .8 - .28) * 3.0, 0, 1) * amount * (np.abs(pos).sum(-1) > 0)
    c[:] = c * (1 - k[..., None]) + np.array([.135, .018, .016], np.float32) * (.45 + .9 * fine[..., None]) * k[..., None]


def hero_look(c, pos, nor):
    # kilkudniowy zarost i zmęczone oczy
    d, fine = EYES - pos[..., 2], cloud(pos, .012, 4, 2)
    k = np.clip((d - .052) / .018, 0, 1) * np.clip((.150 - d) / .03, 0, 1) * np.clip((-.005 - pos[..., 1]) / .02, 0, 1) * (np.abs(pos[..., 0]) < .085)
    lips = np.exp(-((pos[..., 0] / .026) ** 4 + ((d - .072) / .010) ** 4))
    c *= (1 - k * (1 - lips) * np.clip(.30 + (fine - .5) * .5, 0, .5))[..., None]
    x = np.abs(pos[..., 0])
    brow = np.exp(-(((x - .036) / .017) ** 4 + ((-d - .021 - .10 * (x - .02) + 9 * (x - .036) ** 2) / .0052) ** 2)) * (pos[..., 1] < -.04)
    c *= (1 - .75 * brow * (.7 + .6 * fine))[..., None]
    grime(c, pos, 2, .35, .10)


def rot_skin(tone=(118, 126, 96), salt=.5, seed=3):
    """Skóra trupa: sina, żyłkowana, z białym nalotem soli."""
    t = np.array(tone, np.float32) / 255

    def f(a):
        g = a @ np.array([.35, .45, .20], np.float32)
        return np.clip(g[..., None] / .66, 0, 1.4) ** 1.5 * t * .8 + a * np.array([.24, .20, .17], np.float32) * .55
    return f


def zombie_look(seed, spots, salt=.45, pits=True):
    def f(c, pos, nor):
        n, fine = cloud(pos, .055, seed + 1), cloud(pos, .016, seed + 2)
        z, top = pos[..., 2], pos[..., 2].max()
        head = np.clip((z - (top - .30)) / .03, 0, 1)
        if pits:  # gnijące plamy na twarzy
            k = np.clip((n - .56) * 7, 0, 1) * head * .75
            c[:] = c * (1 - k[..., None]) + np.array([.16, .07, .05], np.float32) * (.6 + .8 * fine[..., None]) * k[..., None]
        eye = np.exp(-(((np.abs(pos[..., 0]) - .033) / .024) ** 2 + ((z - EYES) / .017) ** 2)) * (pos[..., 1] < -.03) * head
        c *= (1 - .62 * eye)[..., None]
        grime(c, pos, seed, .7, .55)
        k = np.clip((cloud(pos, .11, seed + 9) - .56) * 5 + (fine - .5) * 1.5, 0, 1) * salt * np.clip(.35 + nor[..., 2], 0, 1)
        c[:] = c * (1 - k[..., None]) + np.array([.62, .64, .60], np.float32) * k[..., None]
        bleed(c, pos, seed, spots)
    return f


MOUTH = (0, -.10, 1.60, .062)
CHARS = {
    "hero": dict(anims=hero_anims, shape=MAN, height=1.82, skin="middleage", eyes="brown", hair=("short02", (58, 40, 28)), outfit="male_casualsuit05",
                 cloth=lambda a: np.where((a[..., 2:] > a[..., :1] * 1.15), a * np.array([.62, .66, .72]), np.where(a.std(-1, keepdims=True) < .045, a * np.array([1.30, 1.06, .84]), a * .8)),
                 shoes="shoes02", gun=True, curl={".L": (1, .75, .85), ".R": (1.5, 1.0, 1.9)}, look=hero_look),
    "zombie": dict(anims=zombie_anims, shape=OLD, height=1.80, skin="old", eyes="ice", tone=(128, 134, 104), hair=None, outfit="male_worksuit01",
                   cloth=lambda a: np.where(a.std(-1, keepdims=True) < .06, a * np.array([.60, .56, .46]), hue((78, 84, 92), .8)(a)), shoes="shoes02", jaw=17, seed=8,
                   curl={".L": (.6, .5, 1.0), ".R": (.4, 1.1, .7)}, look=zombie_look(8, [MOUTH, (.06, -.12, 1.36, .15), (-.20, .0, 1.30, .09)])),
    "zombie2": dict(anims=zombie_anims, shape=THIN, height=1.78, skin="middleage", eyes="ice", tone=(140, 138, 116), hair=("short04", (60, 54, 46)), outfit="male_casualsuit03",
                    cloth=lambda a: a * np.where(a[..., 2:] > a[..., :1] * 1.1, np.array([.62, .60, .56]), np.array([.85, .95, .9])), shoes="shoes01", jaw=22, seed=21,
                    curl={".L": (.4, 1.0, .6), ".R": (.7, .6, 1.2)}, look=zombie_look(21, [MOUTH, (-.07, -.10, 1.45, .13), (.03, -.14, 1.12, .15)], .4)),
    "zombie3": dict(anims=zombie_anims, shape=FAT, height=1.76, skin="old", eyes="ice", tone=(120, 122, 112), hair=("short01", (84, 80, 74)), outfit="male_elegantsuit01",
                    cloth=lambda a: a * np.array([1.25, 1.12, .98]) + .015, shoes="shoes03", jaw=13, seed=33,
                    curl={".L": (.5, .7, .9), ".R": (.5, .9, .5)}, look=zombie_look(33, [MOUTH, (0, -.15, 1.38, .13), (.19, -.03, 1.08, .10)], .55)),
    "dockworker": dict(anims=corpse_anims, shape=FAT, height=1.80, skin="old", eyes="grey", tone=(178, 164, 146), hair=("short01", (70, 62, 54)), outfit="male_casualsuit05",
                       cloth=lambda a: np.where((a[..., 2:] > a[..., :1] * 1.15), a * .5, np.where(a.std(-1, keepdims=True) < .045, a * np.array([2.5, 2.0, .8]), a * np.array([.5, .7, .9]))),
                       shoes="shoes02", jaw=10, seed=5, curl={".L": (.6, .8, .8), ".R": (.5, .6, .7)}, look=zombie_look(5, [(.02, -.13, 1.34, .20), (0, -.06, 1.52, .09)], .15, False)),
    "townsman": dict(anims=corpse_anims, shape=THIN, height=1.77, skin="middleage", eyes="brownlight", tone=(182, 160, 140), hair=("short02", (96, 70, 44)), outfit="male_casualsuit01",
                     cloth=lambda a: a * np.array([1.0, .95, .72]), shoes=None, jaw=8, seed=6, curl={".L": (.6, .8, .8), ".R": (.5, .6, .7)},
                     look=zombie_look(6, [(-.03, -.12, 1.30, .20), (.05, -.05, 1.50, .10)], .12, False)),
}
EYES = 1.69


def skeleton(h, R, T, k, floor):
    """Kości gry w stawach ustawionego człowieka."""
    at = lambda b, e=0: Vector((R[b] @ h.joint[b][e] + T[b]) * k) - Vector((0, 0, floor))
    mid = lambda p: Vector((0, p.y, p.z))
    hip, sp, ch, ne, he = mid(at("upperleg01.L")), mid(at("spine04")), mid(at("spine02")), mid(at("neck01")), mid(at("head"))
    q = {"hips": (hip, sp), "spine": (sp, ch), "chest": (ch, ne), "neck": (ne, he), "head": (he, he + Vector((0, 0, .2)))}
    for s in (".L", ".R"):
        a, f, w, t, n, o = (at(b + s) for b in ("upperarm01", "lowerarm01", "wrist", "upperleg01", "lowerleg01", "foot"))
        q.update({"arm" + s: (a, f), "fore" + s: (f, w), "hand" + s: (w, at("finger3-1" + s)), "thigh" + s: (t, n), "shin" + s: (n, o), "foot" + s: (o, Vector((o.x, o.y - .17, .03)))})
    for n, (a, b) in q.items():
        p = figure.PARENT[n.split(".")[0]]
        SKELETON[n] = (p + n[-2:] if p in ("arm", "fore", "thigh", "shin") else p, a, b)


def dress(o):
    """Składa ciało, ubranie, włosy, oczy i zęby. Zwraca siatkę, rewolwer i atlas."""
    global EYES
    h = Human(o["shape"])
    R, T = figure.rest_pose(h, o["curl"], o.get("jaw", 0))
    tone = rot_skin(o["tone"]) if o.get("tone") else None
    atlas, hidden, parts = figure.Atlas(), [], []
    suit, gone = h.wear("outfit_" + o["outfit"])
    hidden.append(gone)
    parts.append((suit, 1750, 300, o["cloth"]))
    if o["shoes"]:
        shoes, gone = h.wear("shoes_" + o["shoes"])
        hidden.append(gone)
        parts.append((shoes, 420, 90, (lambda a: a * .6) if o["shoes"] == "shoes01" else None))
    if o["hair"]:
        hair, _ = h.wear("hair_" + o["hair"][0])
        parts.append((hair, 520, 110, hue(o["hair"][1])))
    eyes, _ = h.wear("eyes_low-poly")
    eyes.tex = "eyes_%s.png" % o["eyes"]
    parts.append((eyes, 0, 26, None if not o.get("tone") else (lambda a: a * .55 + np.array([.36, .36, .28], np.float32))))
    if o.get("jaw"):
        teeth, _ = h.wear("teeth_teeth_base")
        parts.append((teeth, 160, 34, lambda a: a * np.array([.62, .52, .34], np.float32)))
    skin = h.body(hidden)
    skin.tex = "skin_%s_caucasian_male.jpg" % o["skin"]
    head = 0.0

    def density(c, size):
        if abs(c[0]) < .03 and EYES - .065 < c[2] < EYES - .02 and size < .2:
            return 0  # wnętrze nosa, po uproszczeniu wychodziłoby na wierzch
        return 390 if c[2] > head - .02 else 200
    parts.append((skin, 1350, density, tone))
    for p, *_ in parts:
        figure.posed(p, h, R, T)
    tall = np.concatenate([p.v[np.unique(np.concatenate(p.faces)), 2] for p, *_ in parts])
    top, low = tall.max(), tall.min()
    k = o["height"] / (top - low)
    for p, _, density, tint in parts:
        p.v = p.v * k - [0, 0, low * k]
    head = (R["head"] @ h.joint["head"][0] + T["head"])[2] * k - low * k
    EYES = float(eyes.v[:, 2].mean())
    skeleton(h, R, T, k, low * k)
    for p, _, density, tint in parts:
        atlas.add(p, density, tint)
    gun = None
    if o.get("gun"):
        gun = figure.revolver(SKELETON["hand.R"][1], h.bones)
        atlas.add(gun, 30, None, True)
    atlas.pack()
    body = figure.joined([figure.mesh(p, h, n, "part%d" % i) for i, (p, n, _, _) in enumerate(parts)])
    return body, gun and figure.mesh(gun, h, 0, "gun"), atlas


def main(only):
    os.makedirs(OUT, exist_ok=True)
    for name, o in CHARS.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = FPS
        SKELETON.clear()
        body, gun, atlas = dress(o)
        path = os.path.join(OUT, name + ".png")
        figure.finish(atlas, body.data, o["look"], path)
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
        tx.image = bpy.data.images.load(path)
        nt.links.new(tx.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
        for ob in (body, gun):
            if ob:
                ob.data.materials.clear()
                ob.data.materials.append(mat)
                ob.parent = arm
                ob.modifiers.new("arm", "ARMATURE").object = arm
        o["anims"](Animator(arm))
        for t in arm.animation_data.nla_tracks:
            t.mute = False
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_animation_mode="NLA_TRACKS",
                                  export_image_format="NONE", export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
        print(name, "trójkąty:", len(body.data.polygons), "animacje:", len(arm.animation_data.nla_tracks), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
