"""Buduje postacie (model, tekstura 512x512, szkielet, animacje) i zapisuje je jako GLB w assets/models.

    python characters.py [hero zombie ...]

Ciała, twarze i ubrania to modele z Meshy, które scan.py upraszcza do około 5000 trójkątów, a figure.py ustawia i maluje.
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
import mocap
from figure import cloud
from scan import Scan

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


def turned(deg):
    """Obrót kolejno wokół X, Y i Z jako macierz podwójnej precyzji: przy pojedynczej dobieranie rąk stoi w miejscu."""
    (cx, cy, cz), (sx, sy, sz) = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx], [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx], [-sy, cy * sx, cy * cx]])


def reach(pose, bone):
    """Obrót i położenie początku kości w podanej pozie."""
    p, a, _ = SKELETON[bone]
    r = turned(np.array(pose.get(bone, (0, 0, 0)), float))
    if p is None:
        return r, np.array(a, float)
    pr, ph = reach(pose, p)
    return pr @ r, ph + pr @ (np.array(a, float) - np.array(SKELETON[p][1], float))


def both_hands(pose):
    """Dobiera lewą rękę tak, żeby trzymała broń dokładnie jak w AIM, dokądkolwiek pójdzie prawa."""
    from scipy.optimize import least_squares
    left = ("arm.L", "fore.L", "hand.L")
    (r, p), (r2, p2) = reach(AIM, "hand.R"), reach(AIM, "hand.L")
    turn, off = r.T @ r2, r.T @ (p2 - p)
    r, p = reach(pose, "hand.R")
    start = np.concatenate([pose[b] for b in left])

    def miss(x):
        hr, hp = reach(merge(pose, {b: tuple(x[3 * i:3 * i + 3]) for i, b in enumerate(left)}), "hand.L")
        return np.concatenate([(hp - p - r @ off) * 40, (hr - r @ turn).ravel() * 1.5, (x - start) * .01, [max(0, x[3] + 5) * .3]])
    x = least_squares(miss, start).x
    return merge(pose, {b: tuple(float(v) for v in x[3 * i:3 * i + 3]) for i, b in enumerate(left)})


def bent(pose, side, wrist, turn, pole):
    """Ręka zgięta tak, jak zgina się prawdziwa: łokieć ucieka w stronę pole, a przedramię składa się tylko w stawie łokcia.

    pole: dokąd od barku ma iść łokieć, w osiach klatki piersiowej. Skręt nadgarstka bierze na siebie głównie przedramię.
    """
    unit = lambda v: v / np.linalg.norm(v)
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T
    joint = [np.array(SKELETON[b + side][1], float) for b in ("arm", "fore", "hand")]
    cr = reach(pose, "chest")[0]
    S = reach(pose, "arm" + side)[1]
    a, b, way = np.linalg.norm(joint[1] - joint[0]), np.linalg.norm(joint[2] - joint[1]), wrist - S
    d = min(np.linalg.norm(way), (a + b) * .998)
    way = unit(way)
    k = (a * a - b * b + d * d) / (2 * d)
    out = cr @ np.array(pole, float)
    E = S + way * k + unit(out - way * np.dot(out, way)) * math.sqrt(max(0, a * a - k * k))
    u0, f0, u, f = unit(joint[1] - joint[0]), unit(joint[2] - joint[1]), unit(E - S), unit(S + way * d - E)
    n0, n = unit(np.cross(u0, (0, -1, 0))), unit(np.cross(u, f))  # oś zawiasu w łokciu: w spoczynku i teraz
    upper = own(u, n) @ own(u0, n0).T
    fore = own(f, unit(np.cross(np.cross(f, n), f))) @ own(f0, unit(n0 - f0 * np.dot(n0, f0))).T
    q = Matrix((fore.T @ turn).tolist()).to_quaternion()
    twist = 2 * math.atan2(np.dot(q[1:], f0), q[0])
    twist = (twist + math.pi) % (2 * math.pi) - math.pi
    fore = fore @ np.array(Matrix.Rotation(twist * .7, 3, Vector(f0)))
    deg = lambda m: tuple(math.degrees(v) for v in Matrix(m.tolist()).to_euler("XYZ"))
    return {"arm" + side: deg(cr.T @ upper), "fore" + side: deg(upper.T @ fore), "hand" + side: deg(fore.T @ turn)}


def hold(pose, grip, ahead, over=(0, 0, 1), left=None, guess=None, frame=None, fist=False, tip=False, axes=(figure.AHEAD, figure.OVER), pole=None, under=None, slant=40, roll=0):
    """Układa ręce na broni: grip to środek prawej pięści, ahead kierunek lufy lub klingi, over jej góra.

    left: gdzie na broni leży lewa dłoń: (do przodu, w górę, w bok, o ile stopni złamana lufa) albo None.
    frame: gdy podane, cel jest liczony względem klatki piersiowej w tamtej pozie i porusza się razem z nią.
    fist: lewa dłoń zaciska się na broni tak samo jak prawa, zamiast podpierać ją od dołu.
    tip: left wskazuje, gdzie mają być czubki palców z nabojem, a nie środek dłoni.
    axes: jak broń leży w pięści w pozie spoczynkowej.
    pole: dokąd ma iść prawy łokieć (patrz bent); bez tego układa się sam.
    under: to samo dla lewego łokcia, domyślnie wisi pod lufą.
    slant, roll: o ile stopni lewa dłoń leży skośnie do łoża i o ile obejmuje je od strony tułowia zamiast od spodu.
    guess: poprzednie rozwiązanie, żeby kolejne klatki nie skakały.
    """
    from scipy.optimize import least_squares
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)
    F, P = unit(ahead), np.array(grip, float)
    U = unit(np.array(over, float) - F * np.dot(over, F))
    if frame:
        (a, p), (b, q) = reach(frame, "chest"), reach(pose, "chest")
        turn = b @ a.T
        F, U, P = turn @ F, turn @ U, turn @ (P - p) + q
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T
    G = own(F, U)

    def arm(side, wrist, turn, elbow, firm, aside=2.0):
        bones = ["arm" + side, "fore" + side, "hand" + side]
        x0 = np.concatenate([(guess or pose).get(b, (0, 0, 0)) for b in bones]).astype(float)
        soft = np.concatenate([pose.get(b, (0, 0, 0)) for b in bones]).astype(float)

        def miss(x):
            q = merge(pose, {b: tuple(x[3 * i:3 * i + 3]) for i, b in enumerate(bones)})
            hr, hp = reach(q, bones[2])
            return np.concatenate([(hp - wrist) * 60, (hr - turn).ravel() * firm, (reach(q, bones[1])[1] - elbow) * aside, (x - soft) * .002, [max(0, x[3] + 4) * .3], x[6:9] * .012])
        s = least_squares(miss, x0, max_nfev=60)
        return {b: tuple(float(v) for v in s.x[3 * i:3 * i + 3]) for i, b in enumerate(bones)}
    cr, cp = reach(pose, "chest")
    turn = G @ own(*axes).T
    wrist = P - turn @ figure.PALM
    out = merge(pose, bent(pose, ".R", wrist, turn, pole) if pole else arm(".R", wrist, turn, cp + cr @ np.array([-.30, .02, -.16]), 6))
    if left is None:
        return out
    f, u, s, open_ = left
    c, d = math.cos(math.radians(open_)), math.sin(math.radians(open_))
    f, u = figure.HINGE + (f - figure.HINGE) * c + u * d, -(f - figure.HINGE) * d + u * c
    F2, U2 = F * c - U * d, U * c + F * d
    # dłoń pod łożem: kciuk do przodu, wnętrze do góry, palce zachodzą na prawą stronę; z nabojem palce celują tam gdzie lufa
    if pole and not fist and not tip:  # dłoń leży pod łożem skośnie: nadgarstek z tyłu z lewej, palce zachodzą na prawą stronę
        c, d = math.cos(math.radians(roll)), math.sin(math.radians(roll))
        up = U2 * c - np.cross(F2, U2) * d  # dokąd patrzy wnętrze dłoni, gdy obejmuje łoże nie całkiem od spodu
        c, d = math.cos(math.radians(slant)), math.sin(math.radians(slant))
        thumb = F2 * c - np.cross(F2, up) * d
        turn = own(thumb, up) @ own(np.array([0, -1., 0]), unit([-1, 0, -.35])).T
        return merge(out, bent(out, ".L", P + F * f + (U + up - U2) * u + np.cross(U, F) * s - turn @ figure.PALM, turn, under or UNDER))
    turn = own(F2, U2) @ (own(*axes) if fist else own(*figure.LEVEL) if tip else own(np.array([0, -1., 0]), unit([-1, 0, -.35]))).T
    # lewy łokieć: przy ładowaniu strzelb i przy rurze odchodzi od tułowia, żeby ręka nie szła przez brzuch
    side = (np.array([.42, -.10, -.14]), .3, 20.0) if tip and pole else (np.array([.38, -.10, -.20]), 1.2, 10.0) if fist else (np.array([.27, -.12, -.24]), 1.2)
    elbow = (cp + cr @ side[0], *side[1:])
    return merge(out, arm(".L", P + F * f + U * u + np.cross(U, F) * s - turn @ (figure.PINCH if tip else figure.PALM), turn, *elbow))


def motion(name, dur, k=1.0, each=None, over=None, flight=False, back=False):
    """Chód z nagrania: cykl trwa dur sekund i zaczyna się, gdy lewa pięta dotyka ziemi.

    k: siła ruchu względem średniej pozy, each: to samo dla wybranych kości, over(poza, faza): poprawki do każdej klatki.
    """
    rot, hips, _, _ = mocap.clip(name, SKELETON)
    local = {}
    for b, (p, _, _) in SKELETON.items():
        r = rot[b] if p is None else np.transpose(rot[p], (0, 2, 1)) @ rot[b]
        e = np.unwrap(np.array([Matrix(m).to_euler("XYZ")[:] for m in r[:-1]]), axis=0)
        mean, f = e.mean(0), (each or {}).get(b, k)
        local[b] = np.degrees(mean + (e - mean) * f)
    first = int(np.argmin(local["thigh.L"][:, 0]))
    lift = (hips[:-1, 2] - hips[:-1, 2].mean()) * k
    low = np.array([Animator.solve(None, {b: v[i] for b, v in local.items()}) for i in range(len(lift))])
    air = np.maximum(0, lift + np.quantile(-low - lift, .85) + low) if flight else np.zeros(len(lift))
    side, n, keys = (hips[:-1, :2] - hips[:-1, :2].mean(0)) * k, round(dur * FPS), []
    for i in range(n + 1):
        t = (first + (n - i if back else i) / n * len(lift)) % len(lift)
        j, f = int(t), t % 1
        at = lambda q: q[j] * (1 - f) + q[(j + 1) % len(lift)] * f
        pose = {b: tuple(at(v)) for b, v in local.items()}
        pose.update({"at": tuple(at(side)), "air": float(at(air))})
        keys.append((i / FPS, over(pose, 2 * math.pi * i / n) if over else pose))
    return keys


def alive(pose, dur, sway, seed=0, base=None):
    """Postój, w którym nic nie zamiera: kości z sway kołyszą się powoli, każda w swoim rytmie."""
    rr, keys, n = np.random.default_rng(seed), [], round(dur * 6)
    w = {b: (rr.uniform(0, 6.28, 3), rr.uniform(0, 6.28, 3), rr.integers(1, 3, 3)) for b in sway}
    for i in range(n + 1):
        t = 2 * math.pi * i / n
        q = {b: tuple(a * (.7 * math.sin(t * m + u) + .3 * math.sin(3 * t + v)) for a, u, v, m in zip(amp, *w[b])) for b, amp in sway.items()}
        keys.append((dur * i / n, add(base(t) if base else pose, q)))
    return keys


STAND = {"arm.L": (2, -4, 0), "arm.R": (2, 4, 0), "fore.L": (-14, 0, 0), "fore.R": (-14, 0, 0), "thigh.L": (-3, -3, 0), "thigh.R": (2, 3, 0),
         "shin.L": (5, 0, 0), "shin.R": (4, 0, 0), "foot.L": (-2, 0, 8), "foot.R": (-6, 0, -10), "chest": (2, 0, 0), "head": (1, 0, 0)}
# lufa patrzy dokładnie przed siebie (-Y): nadgarstek prawej ręki prostuje to, o ile ramię schodzi się do środka
AIM = {"chest": (4, 0, 5), "spine": (3, 0, 3), "head": (1, 0, -8), "arm.R": (-71.1, -1.8, 13.5), "fore.R": (-41.5, 4.6, 7.2), "hand.R": (17.2, 20.5, 1.3),
       "arm.L": (-86.1, 5.4, -27.9), "fore.L": (-7.8, -0.5, -20.5), "hand.L": (-3.5, 3.3, 11.5), "thigh.L": (-16, -4, 0), "shin.L": (17, 0, 0), "foot.L": (-1, 0, 4),
       "thigh.R": (10, 6, -10), "shin.R": (9, 0, 0), "foot.R": (-19, 0, -14)}
LIE_BACK = {"hips": (-88, 0, 0), "spine": (-2, 0, 0), "chest": (2, 0, 4), "head": (-6, 0, 34), "arm.L": (-6, -58, 0), "arm.R": (-10, 34, 0), "fore.L": (-34, 0, 0), "fore.R": (-12, 0, 0),
            "thigh.L": (-14, -9, 0), "shin.L": (28, 0, 0), "thigh.R": (0, 12, 0), "shin.R": (6, 0, 0), "foot.L": (30, 0, 20), "foot.R": (30, 0, -24)}
LIE_FRONT = {"hips": (86, 0, 0), "spine": (2, 0, 0), "chest": (0, 0, 0), "head": (-4, 0, 48), "arm.L": (-166, -28, 0), "arm.R": (-5, 26, 0), "fore.L": (-10, -14, 0), "fore.R": (-8, 12, 0),
             "thigh.L": (2, -10, 0), "thigh.R": (0, 8, 0), "shin.L": (4, 0, 0), "shin.R": (8, 0, 0), "foot.L": (74, 0, 0), "foot.R": (70, 0, 0)}


def hero_anims(A):
    breath = lambda pose, dur, k=1.0: (lambda t: add(pose, {"chest": (1.6 * k * math.sin(3 * t), 0, 0), "spine": (.6 * k * math.sin(3 * t + .4), 0, 0), "head": (-1.4 * k * math.sin(3 * t - .3), 0, 0),
                                                           "arm.L": (.8 * k * math.sin(3 * t), -1.0 * k * math.sin(3 * t), 0), "arm.R": (.8 * k * math.sin(3 * t), 1.0 * k * math.sin(3 * t), 0)}))
    calm = {"hips": (0, 1.0, 1.2), "spine": (.6, 1.2, 1.2), "head": (1.5, 1.0, 5.0), "fore.L": (3, 0, 0), "fore.R": (3, 0, 0)}
    A.make("idle", alive(STAND, 7.8, calm, 3, breath(STAND, 7.8)))
    A.make("walk", motion("walk", 1.0, 1.04, over=lambda q, p: add(q, {"spine": (3, 0, 0), "head": (-3, 0, 0), "fore.L": (-7, 0, 0), "fore.R": (-9, 0, 0)})))
    A.make("run", motion("run", .77, .84, over=lambda q, p: add(q, {"spine": (3, 0, 0), "head": (-3, 0, 0)}), flight=True))
    A.make("back", motion("walk", 1.05, .72, back=True))
    A.make("turn", motion("walk", .9, .42, each={"thigh.L": .34, "thigh.R": .34, "shin.L": .7, "shin.R": .7}))
    limp = lambda q, p: clutched(add(q, {"spine": (17, 3 + 4 * math.sin(p), 4), "chest": (9, 0, 3), "head": (-9, 0, -4), "foot.L": (0, 0, 8)}), p)
    A.make("limp", motion("walk_slouch", 1.2, .8, each={"thigh.L": .5, "shin.L": .45, "arm.R": .6}, over=limp))
    hunched = add(STAND, {"spine": (18, 3, 4), "chest": (10, 0, 3), "head": (-7, 0, -4), "thigh.L": (-8, 0, 0), "shin.L": (12, 0, 0), "thigh.R": (-5, 0, 0), "shin.R": (9, 0, 0)})
    A.make("idle_hurt", [(t, clutched(q)) for t, q in alive(None, 4.8, {"hips": (0, 1.5, 1), "head": (3, 2, 4)}, 5, breath(hunched, 4.8, 2.2))])
    A.make("run_hurt", motion("run", .84, .62, each={"thigh.L": .5, "arm.R": .7}, over=lambda q, p: clutched(add(q, {"spine": (18, 4 * math.sin(p), 4), "chest": (8, 0, 3), "head": (-12, 0, -4)}), p), flight=True))
    A.make("back_hurt", motion("walk", 1.05, .60, back=True, over=limp))
    A.make("turn_hurt", motion("walk", .9, .42, each={"thigh.L": .34, "thigh.R": .34, "shin.L": .7, "shin.R": .7}, over=limp))
    spent = add(STAND, {"hips": (4, 0, 0), "spine": (9, 0, 0), "chest": (6, 0, 0), "head": (6, 0, 0), "thigh.L": (-6, 0, 0), "thigh.R": (-6, 0, 0), "shin.L": (8, 0, 0), "shin.R": (8, 0, 0), "arm.L": (-6, 0, 0), "arm.R": (-6, 0, 0), "fore.L": (-10, 0, 0), "fore.R": (-10, 0, 0)})
    A.make("idle_tired", alive(None, 2.4, {"hips": (0, 1.0, 1), "head": (2, 1.5, 3)}, 6, breath(spent, 2.4, 2.8)))
    low = add(AIM, {"arm.R": (46, 0, 8), "arm.L": (40, 0, 4), "fore.R": (-50, 0, 4), "fore.L": (-40, 0, -6), "chest": (3, 0, -5), "head": (4, 0, 4)})
    A.make("aim", [(0, STAND), (.10, low), (.20, both_hands(add(AIM, {"arm.R": (-4, 0, 0), "spine": (2, 0, 0)}))), (.30, AIM)])
    steady = {"chest": (.5, .4, .7), "arm.R": (.7, 0, .6), "arm.L": (.7, 0, .6), "head": (.6, .4, .6), "hips": (.3, .6, .5)}
    A.make("aim_idle", alive(AIM, 4.2, steady, 7, breath(AIM, 4.2, .45)))
    # odrzut: nadgarstki i łokcie podrywają lufę, bark cofa się, a ciało dogania ruch i wraca z lekkim wahnięciem
    kick = {"arm.R": (-7, 0, 2), "fore.R": (-9, 0, 0), "hand.R": (-11, 0, 0), "arm.L": (-10, 0, 2), "fore.L": (-13, 0, -5), "hand.L": (-9, 0, 0), "chest": (-4, 0, -5), "head": (2, 0, 3)}
    ride = {"arm.R": (-11, 0, 2), "fore.R": (-6, 0, 0), "hand.R": (-6, 0, 0), "arm.L": (-15, 0, 2), "fore.L": (-7, 0, -3), "chest": (-7, 0, -5), "spine": (-4, 0, -2), "head": (3, 0, 3), "thigh.R": (4, 0, 0), "shin.R": (5, 0, 0), "shin.L": (4, 0, 0)}
    dip = {"arm.R": (3, 0, 0), "arm.L": (3, 0, 0), "hand.R": (3, 0, 0), "chest": (1.5, 0, 1), "spine": (1, 0, 0), "head": (-1, 0, 0)}
    share = lambda q, k: {b: tuple(x * k for x in v) for b, v in q.items()}
    A.make("shoot", [(0, both_hands(add(AIM, share(kick, .6)))), (.034, both_hands(add(AIM, kick))), (.10, both_hands(add(AIM, ride))), (.24, both_hands(add(AIM, share(ride, .3)))), (.36, both_hands(add(AIM, dip))), (.52, AIM)])
    revolver_reload(A)
    A.make("hurt", [(0, STAND), (.08, add(STAND, {"spine": (18, 0, 14), "chest": (14, 0, 14), "head": (22, 0, -8), "arm.L": (-34, 0, 20), "fore.L": (-50, 0, 0), "arm.R": (20, 14, 0), "shin.L": (24, 0, 0), "thigh.L": (-20, 0, 0), "thigh.R": (10, 0, 0)})),
                    (.20, add(STAND, {"spine": (22, 0, 8), "chest": (12, 0, 8), "head": (8, 0, 0), "arm.L": (-40, 0, 24), "fore.L": (-62, 0, -10), "arm.R": (6, 8, 0), "shin.L": (16, 0, 0), "thigh.L": (-14, 0, 0)})), (.55, STAND)])
    g = add(STAND, {"spine": (-10, 0, 0), "chest": (-12, 0, 0), "head": (-14, 0, 22), "arm.L": (-78, 0, -14), "arm.R": (-78, 0, 14), "fore.L": (-46, 0, 0), "fore.R": (-46, 0, 0), "thigh.R": (18, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (12, 0, 0)})
    A.make("grabbed", [(0, g), (.2, add(g, {"chest": (3, 7, 9), "head": (4, -9, -10), "arm.L": (8, 0, 0)})), (.4, add(g, {"chest": (-3, -6, -8), "head": (-4, 9, 8), "arm.R": (9, 0, 0)})), (.6, g)])
    sh = add(AIM, {"spine": (14, 0, 0), "arm.R": (-4, 0, 0), "arm.L": (-8, 0, 22), "fore.R": (6, 0, 0), "fore.L": (18, 0, 30)})
    A.make("push", [(0, g), (.16, sh), (.4, sh), (.6, STAND)])
    rest = {"hips": (-90, 0, 0), "spine": (1, 0, 0), "chest": (2, 0, 0), "head": (12, 0, -20), "arm.L": (-8, -14, 0), "arm.R": (0, 13, 0), "fore.L": (-34, 0, -62), "fore.R": (-8, 0, 0),
            "thigh.L": (-1, -3, 0), "shin.L": (1, 0, 0), "thigh.R": (-1, 3, 0), "shin.R": (1, 0, 0), "foot.L": (16, 0, 12), "foot.R": (16, 0, -16)}
    A.make("sleep", [(0, rest), (1.9, add(rest, {"chest": (-2.2, 0, 0), "head": (2, 0, 0), "arm.L": (1.5, 0, 0), "arm.R": (1.5, 0, 0)})), (4.2, rest)])
    kn = {"hips": (6, 0, 0), "spine": (20, 0, 0), "chest": (14, 0, 6), "head": (24, 0, 0), "thigh.L": (-60, 0, 0), "shin.L": (120, 0, 0), "foot.L": (30, 0, 0), "thigh.R": (-30, 0, 0), "shin.R": (112, 0, 0), "foot.R": (40, 0, 0),
          "arm.L": (-30, 0, 24), "fore.L": (-80, 0, -30), "arm.R": (10, 8, 0), "fore.R": (-30, 0, 0)}
    A.make("death", [(0, STAND), (.5, kn), (1.1, add(kn, {"spine": (8, 0, 0), "head": (10, 0, 0)})), (1.55, add(LIE_FRONT, {"hips": (-18, 0, 0)})), (1.7, LIE_FRONT), (3.0, LIE_FRONT)])
    cr = {"hips": (12, 0, 0), "spine": (18, 0, 0), "chest": (10, 0, -8), "head": (10, 0, 0), "thigh.L": (-96, -4, 0), "shin.L": (108, 0, 0), "foot.L": (-24, 0, 0), "thigh.R": (-36, 6, 0), "shin.R": (124, 0, 0), "foot.R": (10, 0, 0),
          "arm.R": (-52, 0, 8), "fore.R": (-20, 0, 0), "arm.L": (-34, 0, 0), "fore.L": (-62, 0, -30)}
    A.make("pickup", [(0, STAND), (.35, cr), (.8, cr), (1.15, STAND)])
    shotgun_anims(A)
    drink_anims(A)
    scene_anims(A)
    throw_anims(A)
    knife_anims(A)
    pipe_anims(A)
    axe_anims(A)
    rifle_anims(A)


def look(up, side=0):
    """Kierunek lufy: o ile stopni w górę i w lewo od tego, dokąd patrzy postać."""
    u, s = math.radians(up), math.radians(side)
    return math.sin(s) * math.cos(u), -math.cos(s) * math.cos(u), math.sin(u)


def clutched(pose, p=0.0):
    """Lewa dłoń przyciśnięta do brzucha: idzie za tułowiem, jakkolwiek się pochyli, a łokieć odstaje na bok."""
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)
    r, at = reach(pose, "spine")
    palm = unit((.10, 1.0, .06))                                    # wnętrze dłoni do brzucha
    thumb = np.array([-.22, 0, 1.0]); thumb = unit(thumb - palm * np.dot(thumb, palm))
    turn = r @ own(thumb, palm) @ own(np.array([0, -1., 0]), unit([-1, 0, -.35])).T
    spot = at + r @ (np.array([-.005, -.178, 1.115 + .004 * math.sin(p)]) - np.array(SKELETON["spine"][1], float))
    return merge(pose, bent(pose, ".L", spot - turn @ figure.PALM, turn, (.62, .10, -.80)))


def revolver_reload(A):
    """Bęben odchyla się w lewo, łuski wypadają, a lewa ręka trzy razy wsuwa naboje prosto w komory i zatrzaskuje bęben.

    Kiedy widać naboje i spłonki, mówi Player.ROUNDS, a dźwięk "reload" jest zgrany z tymi samymi chwilami.
    """
    OPEN = 98
    (cf, cu, cs), (df, du, ds) = figure.CRANE, figure.DRUM
    c, d = math.cos(math.radians(OPEN)), math.sin(math.radians(OPEN))
    u, s = cu + (du - cu) * c - (ds - cs) * d, cs + (ds - cs) * c + (du - cu) * d  # oś odchylonego bębna
    body = add(AIM, {"head": (22, 0, 4), "neck": (6, 0, 0), "chest": (2, 0, 2)})
    body = merge(body, {"arm.R": (-30, -4, 10), "fore.R": (-80, 0, 26), "hand.R": (0, 0, 0), "arm.L": (-38, 4, -8), "fore.L": (-72, 0, -34), "hand.L": (0, 0, 0)})
    last = [body]

    def at(up, side, roll, left, tip=False, open_=0, spin=0, move=(0, 0, 0), pose=body):
        f = np.array(look(up, side))
        over = np.cross(np.cross(f, (0, 0, 1)), f)
        over = over * math.cos(math.radians(roll)) + np.cross(f, over) * math.sin(math.radians(roll))
        last[0] = hold(pose, np.array([-.10, -.37, 1.29]) + np.array(move), f, over, left=left and (*left, 0), guess=last[0], tip=tip, axes=figure.LEVEL)
        return merge(last[0], {"crane": (0, 0, open_), "drum": (0, 0, spin)})
    side = (.050, u - .020, s + .045)          # dłoń z boku bębna
    chamber = lambda back: (df - .026 - back, u + back * .3, s + .0128 + back * .3)
    pocket = {"arm.L": (20, -14, 0), "fore.L": (-44, 0, -4), "hand.L": (-8, 0, 0)}
    dig = lambda q, k=0: merge(q, add(pocket, {"fore.L": (-7 * k, 0, 0)}))
    keys = [(0, AIM), (.20, at(6, 8, 0, (.055, .030, .055))), (.32, at(16, 8, -14, side, open_=OPEN * .55)), (.40, at(34, 6, -10, side, open_=OPEN))]
    keys += [(.52, at(70, 4, 0, side, open_=OPEN, move=(.01, .04, .05))), (.60, at(64, 4, 0, side, open_=OPEN, move=(.01, .04, .01)))]
    keys += [(.80, dig(at(-20, -8, 14, None, open_=OPEN))), (.94, dig(at(-24, -10, 14, None, open_=OPEN), 1))]
    for i in range(3):
        t, turn = 1.20 + .30 * i, dict(tip=True, open_=OPEN)
        keys += [(t - .10, at(-24, -10, 14, chamber(.050), spin=120 * i, **turn)), (t, at(-24, -10, 14, chamber(0), spin=120 * i, **turn)), (t + .05, at(-25, -10, 14, chamber(0), spin=120 * i, **turn))]
        if i < 2:
            keys.append((t + .14, at(-24, -10, 14, chamber(.055), spin=120 * i + 60, **turn)))
    keys += [(2.02, at(-14, -4, 6, side, open_=OPEN, spin=240)), (2.14, at(-4, 0, 16, (.055, .050, .040), open_=0, spin=240)), (2.22, at(-6, 0, 10, (.055, .050, .042), open_=0, spin=240)), (2.46, merge(AIM, {"drum": (0, 0, 240)}))]
    A.make("reload", keys)


ELBOW = (-.62, .12, -.85)   # prawy łokieć przy długiej broni: w bok i w dół, nigdy w poprzek piersi
UNDER = (.30, .05, -1.0)    # lewy łokieć wisi pod lufą
ASIDE = (1.0, .40, -.50)    # albo odchodzi w bok od tułowia
FORE, NEAR, REST = (.230, -.014, .012, 0), (.270, -.014, .020, 0), (.215, -.014, .015, 0)  # lewa dłoń na łożu: przy strzale, w marszu i przy ładowaniu
# ułożenie lewej ręki dobrane tak, żeby nadgarstek był prosty, a przedramię nie dotykało tułowia
AIMED, LOWERED, RAISED, OPENED = (dict(under=u, slant=s, roll=r) for u, s, r in (((1, .1, -.3), 40, -28), (ASIDE, 15, -28), (ASIDE, 0, -15), (ASIDE, 30, -40)))
# postawa do strzału: lewym barkiem do przodu, kolba w dołku prawego barku, policzek przy kolbie
BRACED = {"spine": (5, 0, -13), "chest": (6, -3, -21), "neck": (6, 0, 9), "head": (6, -8, 25)}
GRIP = np.array([-.155, -.315, 1.365])


def broken(open_):
    """Lufy opadają na zawiasie, który leży w poprzek broni, a nie w poprzek dłoni."""
    f, u = figure.STOCK
    return tuple(math.degrees(v) for v in Matrix.Rotation(math.radians(open_), 3, Vector(np.cross(u, f))).to_euler("XYZ"))


def shotgun_anims(A):
    """Dwururka: noszenie w obu rękach, strzał z ramienia i ładowanie po złamaniu luf."""
    low, high = ((-.120, -.210, 1.20), look(-24, 58)), ((-.12, -.25, 1.12), look(32, 56))
    ready = {"arm.R": (4, 6, 0), "fore.R": (-60, 0, 20), "hand.R": (0, 0, 0), "arm.L": (-24, 4, 0), "fore.L": (-50, 0, -30), "hand.L": (0, 0, 0)}

    def carried(how, keep=None):
        last = [None]

        def over(q, p):
            q = hold(merge(keep(q, p) if keep else q, ready), *how, left=NEAR, guess=last[0], frame=STAND, axes=figure.STOCK, pole=(-.70, .60, -.55), **(RAISED if how is high else LOWERED))
            last[0] = q
            return q
        return over
    still = carried(low)(STAND, 0)
    breath = lambda pose, k: (lambda t: add(pose, {"chest": (1.6 * k * math.sin(3 * t), 0, 0), "spine": (.6 * k * math.sin(3 * t + .4), 0, 0), "head": (-1.4 * k * math.sin(3 * t - .3), 0, 0)}))
    A.still = still  # od niej zaczyna się picie
    A.make("long_idle", alive(still, 7.8, {"hips": (0, 1.0, 1.2), "spine": (.6, 1.2, 1.2), "head": (1.5, 1.0, 5.0)}, 3, breath(still, 1)))
    A.make("long_walk", motion("walk", 1.0, 1.04, over=carried(low, lambda q, p: add(q, {"spine": (3, 0, 0), "head": (-3, 0, 0)}))))
    A.make("long_run", motion("run", .77, .84, over=carried(high, lambda q, p: add(q, {"spine": (3, 0, 0), "head": (-3, 0, 0)})), flight=True))
    A.make("long_back", motion("walk", 1.05, .72, back=True, over=carried(low)))
    A.make("long_turn", motion("walk", .9, .42, each={"thigh.L": .34, "thigh.R": .34, "shin.L": .7, "shin.R": .7}, over=carried(low)))

    def hanging(lean):
        """Ranny niesie długą broń w samej prawej ręce, lufami w dół, bo lewą trzyma się za brzuch."""
        last = [None]

        def over(q, p):
            q = add(q, {b: v if b != "spine" else (v[0], v[1] + 4 * math.sin(p), v[2]) for b, v in lean.items()})
            q = hold(merge(q, {"arm.R": (4, 6, 0), "fore.R": (-30, 0, 0), "hand.R": (0, 0, 0)}), (-.285, -.105, .93), look(-60, -4), guess=last[0], frame=STAND, axes=figure.STOCK, pole=(-.75, .50, -.60))
            last[0] = q
            return clutched(q, p)
        return over
    stoop = {"spine": (17, 3, 4), "chest": (9, 0, 3), "head": (-9, 0, -4), "foot.L": (0, 0, 8)}
    A.make("long_limp", motion("walk_slouch", 1.2, .8, each={"thigh.L": .5, "shin.L": .45}, over=hanging(stoop)))
    A.make("long_run_hurt", motion("run", .84, .62, each={"thigh.L": .5}, over=hanging(merge(stoop, {"head": (-12, 0, -4)})), flight=True))
    A.make("long_back_hurt", motion("walk", 1.05, .60, back=True, over=hanging(stoop)))
    A.make("long_turn_hurt", motion("walk", .9, .42, each={"thigh.L": .34, "thigh.R": .34, "shin.L": .7, "shin.R": .7}, over=hanging(stoop)))
    puff = carried(low)(add(STAND, {"hips": (4, 0, 0), "spine": (9, 0, 0), "chest": (6, 0, 0), "head": (6, 0, 0), "thigh.L": (-6, 0, 0), "thigh.R": (-6, 0, 0), "shin.L": (8, 0, 0), "shin.R": (8, 0, 0)}), 0)
    A.make("long_idle_tired", alive(puff, 2.4, {"hips": (0, 1.0, 1), "head": (2, 1.5, 3)}, 6, breath(puff, 2.8)))
    hurt = hanging(stoop)(add(STAND, {"thigh.L": (-8, 0, 0), "shin.L": (12, 0, 0), "thigh.R": (-5, 0, 0), "shin.R": (9, 0, 0)}), 0)
    A.make("long_idle_hurt", [(t, clutched(q)) for t, q in alive(hurt, 4.8, {"hips": (0, 1.5, 1), "head": (3, 2, 4)}, 5, breath(hurt, 2.2))])

    body = merge(AIM, BRACED, {"arm.R": (-50, -10, 10), "fore.R": (-80, 0, 20), "hand.R": (0, 0, 0), "arm.L": (-72, 5, -10), "fore.L": (-24, 0, -20), "hand.L": (0, 0, 0)})
    at = lambda move, up=0, side=0, left=FORE, pose=body: hold(pose, GRIP + np.array(move), look(up, side), left=left, guess=body, axes=figure.STOCK, pole=ELBOW, **AIMED)
    aim = at((0, 0, 0))
    A.make("long_aim", [(0, still), (.14, at((-.03, .05, -.16), -10, 10)), (.26, at((0, -.01, .015), 3)), (.36, aim)])
    A.make("long_aim_idle", alive(aim, 4.2, {"chest": (.5, .4, .7), "spine": (.4, .3, .4), "head": (.6, .4, .6), "hips": (.3, .6, .5)}, 7, lambda t: add(aim, {"chest": (.7 * math.sin(3 * t), 0, 0)})))
    jolt = add(body, {"chest": (-9, 0, -7), "spine": (-5, 0, -4), "head": (3, 0, 5), "thigh.R": (4, 0, 0), "shin.R": (6, 0, 0)})
    ride = add(body, {"hips": (-3, 0, 0), "chest": (-12, 0, -8), "spine": (-8, 0, -5), "head": (5, 0, 6), "thigh.R": (8, 0, 0), "shin.R": (8, 0, 0), "thigh.L": (3, 0, 0), "shin.L": (4, 0, 0)})
    A.make("long_shoot", [(0, at((0, .045, .01), 9, 0, FORE, jolt)), (.05, at((.005, .085, .045), 25, -2, FORE, ride)), (.14, at((.005, .075, .050), 27, -3, FORE, ride)), (.34, at((0, .03, .012), 9, 0, FORE, add(body, {"chest": (-4, 0, -3), "spine": (-3, 0, -2)}))),
                          (.52, at((0, .0, -.012), -3)), (.72, aim)])
    # ładowanie: lufy opadają, puste łuski wypadają do tyłu, lewa ręka sięga do kieszeni i wkłada dwa naboje
    down = add(body, {"head": (20, 4, -4), "neck": (8, 0, 0), "chest": (2, 0, 8), "spine": (1, 0, 6)})
    here = lambda up, open_, left, move=(0, 0, 0): merge(hold(down, np.array([-.12, -.33, 1.19]) + np.array(move), look(up, 24), left=left, guess=down, axes=figure.STOCK, pole=ELBOW, **OPENED), {"barrel": broken(open_)})
    fore = lambda o: (*REST[:3], o)
    pocket = {"arm.L": (22, -12, 0), "fore.L": (-46, 0, -6), "hand.L": (-8, 0, 0)}
    load = lambda push: (.045 + push, .075 - push * .6, .012, 0)
    A.make("long_reload", [(0, aim), (.26, here(6, 0, fore(0))), (.40, here(14, 46, fore(46))), (.54, here(44, 50, fore(50), (0, .02, .03))), (.66, here(38, 48, fore(48))), (.86, merge(here(8, 46, fore(46)), pocket)), (1.0, merge(here(8, 46, fore(46)), add(pocket, {"fore.L": (-6, 0, 0)}))),
                           (1.22, here(2, 46, load(0))), (1.32, here(2, 46, load(.03))), (1.44, here(3, 46, load(-.004))), (1.54, here(2, 46, load(.03))), (1.74, here(4, 44, fore(44))), (1.86, here(16, 0, fore(0), (0, 0, .02))), (1.94, here(10, 0, fore(0))), (2.2, aim)])


def scene_anims(A):
    """Ruchy do scenek drugiego etapu: kucanie przed dziurą, skok, pusta butelka, zamknięte wyjście i przebudzenie.

    Postać gra je w miejscu, a przesuwa ją scenka w main.gd. Kiedy widać butelkę, mówi Player.SCENES.
    """
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T

    def hand(pose, at, neck, fingers, side=".L", pole=(.75, -.35, -.55)):
        """Dłoń w miejscu at, butelka szyjką w stronę neck, palce od nadgarstka w stronę fingers."""
        N = unit(neck)
        F = unit(np.array(fingers, float) - N * np.dot(fingers, N))
        turn = own(N, F) @ own(np.array([0, -1., 0]), np.array([0, 0, -1.])).T
        return merge(pose, bent(pose, side, np.array(at, float) - turn @ figure.PALM, turn, pole))
    breath = lambda pose, dur, k=1.0: (lambda t: add(pose, {"chest": (1.6 * k * math.sin(3 * t), 0, 0), "spine": (.6 * k * math.sin(3 * t + .4), 0, 0), "head": (-1.4 * k * math.sin(3 * t - .3), 0, 0)}))
    wary = {"hips": (.4, 1.0, 1.0), "spine": (.6, 1.0, 1.2), "head": (1.5, 1.4, 4.0), "fore.L": (3, 0, 0), "fore.R": (3, 0, 0)}

    # rozgląda się: najpierw oczy i głowa, za nimi barki
    left = add(STAND, {"hips": (0, 0, 5), "spine": (0, 0, 12), "chest": (2, 0, 16), "neck": (0, 0, 14), "head": (3, 0, 34)})
    right = add(mir(STAND), {"hips": (0, 0, -6), "spine": (2, 0, -12), "chest": (2, 0, -18), "neck": (0, 0, -14), "head": (-6, 0, -36)})
    A.make("look_around", [(0, STAND), (.45, add(STAND, {"neck": (0, 0, 10), "head": (4, 0, 24)})), (.95, left), (1.55, add(left, {"head": (-9, 0, 5)})), (2.0, add(left, {"head": (2, 0, -6)})),
                           (2.45, add(STAND, {"neck": (0, 0, -9), "head": (3, 0, -22), "chest": (2, 0, 2)})), (2.95, right), (3.6, add(right, {"head": (8, 0, -4)})), (4.3, STAND)])

    # kuca na jednym kolanie i zagląda w głąb; dłoń zbliża się do brzegu i cofa, gdy ten drgnie
    down = {"hips": (16, 0, 0), "spine": (16, 0, 0), "chest": (10, 0, -4), "neck": (-4, 0, 0), "head": (-14, 0, 2), "thigh.L": (-100, -6, 0), "shin.L": (92, 0, 0), "foot.L": (-8, 0, 4), "thigh.R": (-34, 8, 0), "shin.R": (112, 0, 0), "foot.R": (30, 0, 0),
            "arm.L": (-52, -6, 0), "fore.L": (-40, 0, -34), "arm.R": (-22, 8, 0), "fore.R": (-46, 0, 14)}
    peer = add(down, {"spine": (8, 0, 0), "chest": (6, 0, 0), "head": (-8, 0, -4)})
    toward = merge(add(peer, {"chest": (3, 0, 8)}), bent(add(peer, {"chest": (3, 0, 8)}), ".R", np.array([-.10, -.86, .62]), np.eye(3), (-.8, .0, -.6)))
    near = add(toward, {"spine": (3, 0, 0), "arm.R": (-4, 0, 0), "fore.R": (6, 0, 0)})
    jerk = add(peer, {"spine": (-18, 0, 0), "chest": (-10, 0, -10), "head": (8, 0, 8), "arm.R": (6, 6, 0), "fore.R": (-52, 0, 10)})
    A.make("crouch", [(0, STAND), (.35, add(STAND, {"spine": (12, 0, 0), "head": (8, 0, 0), "thigh.L": (-26, 0, 0), "shin.L": (34, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (30, 0, 0), "foot.R": (-4, 0, 0)})), (.95, down), (1.25, add(down, {"spine": (3, 0, 0)})), (1.5, down)])
    A.make("crouch_idle", alive(peer, 5.0, {"spine": (1.2, 1.0, 1.5), "chest": (1.0, .6, 1.2), "head": (2.5, 2.0, 5.0), "arm.R": (1.5, 1, 0)}, 21, breath(peer, 5.0, 1.3)))
    A.make("feel", [(0, peer), (.8, toward), (1.35, near), (1.75, near), (1.88, jerk), (2.05, add(jerk, {"spine": (4, 0, 0)})), (2.7, add(peer, {"spine": (-4, 0, 0)})), (3.2, peer)])
    A.make("crouch_up", [(0, peer), (.3, down), (.85, add(STAND, {"spine": (16, 0, 0), "head": (-6, 0, 0), "thigh.L": (-30, 0, 0), "shin.L": (38, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (26, 0, 0)})), (1.3, STAND)])

    # na czworakach do dziury: dłonie i kolana stoją tam, gdzie je postawił, a ciało przesuwa się nad nimi; potem na łokciach, głową naprzód
    flat_ = merge(LIE_FRONT, {"head": (-26, 0, 0), "arm.L": (-158, -10, 0), "arm.R": (-158, 10, 0), "fore.L": (-14, 0, 0), "fore.R": (-14, 0, 0), "thigh.L": (-4, -6, 0), "thigh.R": (-4, 6, 0)})
    deg = lambda m: tuple(math.degrees(v) for v in Matrix(m.tolist()).to_euler("XYZ"))
    ease = lambda k: k * k * (3 - 2 * k)

    def palm(side, fingers, face):
        """Obrót otwartej dłoni: palce w stronę fingers, wnętrze w stronę face."""
        F = unit(fingers)
        N = unit(np.array(face, float) - F * np.dot(face, F))
        return own(F, N) @ own(np.array([0, 0, -1.]), np.array([-1. if side == ".L" else 1., 0, 0])).T

    def aim(old, new):
        """Najkrótszy obrót z kierunku old na new."""
        return np.array(Vector(old).rotation_difference(Vector(new)).to_matrix(), float)

    def track(t, marks):
        """Gdzie dłoń albo kolano jest w chwili t. marks: (od, do, dokąd); między krokami stoi w miejscu, a w kroku unosi się i ląduje."""
        at = np.array(marks[0], float)
        for a, b, to in marks[1:]:
            k = min(1, max(0, (t - a) / (b - a)))
            at = at + (np.array(to, float) - at) * ease(k) + np.array([0, 0, .07 * math.sin(math.pi * k)])
        return at

    def smooth(t, marks):
        for (a, x), (b, y) in zip(marks, marks[1:]):
            if t < b:
                return x + (y - x) * ease(max(0, (t - a) / (b - a)))
        return marks[-1][1]
    HANDS = {".L": [(.17, -.58, .05), (1.10, 1.55, (.17, -.98, .05)), (2.05, 2.50, (.15, -1.46, .085)), (3.30, 3.80, (.13, -2.0, .08))],
             ".R": [(-.17, -.54, .05), (.62, 1.05, (-.17, -.80, .05)), (1.60, 2.02, (-.16, -1.30, .085)), (2.70, 3.15, (-.13, -1.78, .085))]}
    KNEES = {".L": [(.11, -.02, .06), (.66, 1.08, (.12, -.22, .06)), (2.10, 2.50, (.13, -.60, .06)), (3.30, 3.75, (.14, -1.06, .06))],
             ".R": [(-.11, .02, .06), (1.14, 1.58, (-.12, -.40, .06)), (2.70, 3.12, (-.14, -.86, .06))]}

    def creeping(t, stoop=None):
        """stoop: dłonie i prawe kolano są już na podłodze, a lewa noga jeszcze nie: kierunek uda, kierunek łydki i pochylenie bioder."""
        way = smooth(t, [(.5, .0), (1.1, .16), (1.6, .34), (2.1, .50), (2.6, .70), (3.2, .98), (3.9, 1.34)])
        high = smooth(t, [(.5, .50), (1.6, .48), (2.3, .42), (3.0, .34), (3.9, .26)])
        sink = smooth(t, [(.5, 0), (1.6, 0), (2.3, 1), (3.9, 1.25)])        # klatka schodzi w dół, żeby zmieścić się pod górnym brzegiem
        sway = math.sin((t - .6) * math.pi / .5) * smooth(t, [(.5, 0), (.8, 1), (4, 1)])
        q = {"hips": (76 + 12 * sink, 1.5 * sway, 4 * sway), "spine": (4 + 2 * sink, 0, -3 * sway), "chest": (4 + 3 * sink, 0, -6 * sway), "neck": (-14 - 4 * sink, 0, 2 * sway), "head": (-34 - 6 * sink, 0, 5 * sway)}
        if stoop:
            q.update({"hips": (stoop[2], 0, 0), "spine": (14, 0, 0), "chest": (12, 0, 0), "head": (-26, 0, 0)})
        off = np.array([.012 * sway, -way, high - SKELETON["hips"][1].z])
        for side, k in ((".L", 1), (".R", -1)):
            wrist = track(t, HANDS[side]) - off
            q.update(bent(q, side, wrist, palm(side, (-.18 * k, -1, .05), (0, 0, -1)), (.55 * k - .25 * k * min(1, sink), .55 - .5 * min(1, sink), .25 - 1.25 * min(1, sink))))
            hr, S = reach(q, "thigh" + side)
            hr = reach(q, "hips")[0]
            joint = [np.array(SKELETON[b + side][1], float) for b in ("thigh", "shin", "foot")]
            toe = np.array(SKELETON["foot" + side][2], float)
            thigh = aim(joint[1] - joint[0], track(t, KNEES[side]) - off - S)
            shin = aim(joint[2] - joint[1], (.06 * k, 1, .02))
            foot = aim(toe - joint[2], (.10 * k, .93, -.36))
            if stoop and k > 0:
                thigh, shin, foot = aim(joint[1] - joint[0], stoop[0]), aim(joint[2] - joint[1], stoop[1]), aim(toe - joint[2], (0, -1, -.35 + stoop[1][1] * -.8))
            q.update({"thigh" + side: deg(hr.T @ thigh), "shin" + side: deg(thigh.T @ shin), "foot" + side: deg(shin.T @ foot)})
        return merge(q, {"at": (float(off[0]), -way), "air": A.solve(q) + float(off[2])})
    A.make("crawl_in", [(0, peer), (.30, creeping(.5, ((.12, -1, .10), (0, .10, -1), 46))), (.43, creeping(.5, ((.14, -.75, -.45), (.02, 1, -.42), 60)))] + [(.55 + .1 * i, creeping(.55 + .1 * i)) for i in range(35)])

    # wypada z dziury w ścianie głową w dół, ląduje na dłoniach i barku i powoli wstaje
    slide = merge(flat_, {"hips": (92, 0, 0), "arm.L": (-150, -16, 0), "arm.R": (-140, 18, 0), "head": (-30, 0, 8)})
    prop = {"hips": (76, 0, 0), "spine": (-14, 0, 0), "chest": (-14, 0, 6), "neck": (-10, 0, 0), "head": (-26, 14, 10), "arm.L": (-56, -14, 0), "fore.L": (-12, 0, 0), "arm.R": (-46, 14, 0), "fore.R": (-20, 0, 0),
            "hand.L": (40, 0, 0), "hand.R": (40, 0, 0), "thigh.L": (-14, -8, 0), "shin.L": (18, 0, 0), "foot.L": (40, 0, 0), "thigh.R": (-4, 8, 0), "shin.R": (8, 0, 0), "foot.R": (46, 0, 0)}
    knee = add(down, {"spine": (10, 0, 0), "head": (6, 0, 0), "arm.R": (-30, 0, 0), "fore.R": (30, 0, 0)})
    A.make("tumble_in", [(0, merge(slide, {"air": 1.22})), (.22, merge(add(slide, {"hips": (12, 0, 0)}), {"air": 1.02})), (.44, merge(add(slide, {"hips": (26, 0, 6), "arm.L": (18, 0, 0), "arm.R": (18, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (40, 0, 0), "thigh.R": (-34, 0, 0), "shin.R": (56, 0, 0)}), {"air": .30})),
                         (.56, add(slide, {"hips": (14, 0, 14), "arm.L": (50, 0, 0), "fore.L": (-60, 0, 0), "arm.R": (54, 0, 0), "fore.R": (-64, 0, 0), "shin.L": (40, 0, 0), "shin.R": (54, 0, 0)})), (.74, merge(add(LIE_FRONT, {"chest": (-6, 0, 0)}), {"air": .03})), (.86, LIE_FRONT), (2.0, LIE_FRONT),
                         (2.3, add(LIE_FRONT, {"head": (-12, 0, -16), "arm.L": (14, 0, 0)})), (3.0, prop), (3.4, add(prop, {"head": (-4, -20, -16)})), (4.1, knee), (4.6, add(knee, {"head": (-14, 0, 16)})), (5.3, add(STAND, {"spine": (18, 0, 0), "head": (-8, 0, 0), "thigh.L": (-22, 0, 0), "shin.L": (28, 0, 0)})), (5.8, STAND)])

    # butelka: sięga po nią lewą ręką, ogląda pod światło latarki, odwraca dnem do góry i odrzuca za siebie
    low = merge(down, {"spine": (26, 0, 6), "chest": (18, 0, 10), "head": (2, 0, 6)})
    grab = hand(low, (.20, -.56, .12), (.9, -.3, .1), (-.1, -.3, -.9), pole=(.7, -.2, .3))
    carry = hand(add(STAND, {"spine": (6, 0, 0), "head": (12, 0, 6)}), (.17, -.32, 1.12), (.55, -.25, .8), (-.6, -.7, .2))
    gaze = hand(add(STAND, {"spine": (3, 0, 0), "chest": (3, 0, 3), "head": (14, 0, 8)}), (.09, -.36, 1.30), (.35, -.10, .95), (-.75, -.6, .15))
    tip = hand(add(STAND, {"spine": (3, 0, 0), "chest": (3, 0, 4), "head": (18, 0, 10)}), (.12, -.38, 1.26), (.55, -.30, -.80), (-.5, -.8, -.2))
    shake = lambda k: hand(add(STAND, {"spine": (3, 0, 0), "chest": (3, 0, 4), "head": (18, 0, 10)}), (.12, -.38, 1.26 + k), (.45, -.30, -.85), (-.5, -.8, -.2))
    A.make("take_bottle", [(0, STAND), (.40, add(STAND, {"spine": (18, 0, 0), "head": (10, 0, 4), "thigh.L": (-28, 0, 0), "shin.L": (36, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (32, 0, 0)})), (.95, grab), (1.15, grab),
                           (1.7, hand(add(STAND, {"spine": (18, 0, 0), "head": (8, 0, 4), "thigh.L": (-24, 0, 0), "shin.L": (30, 0, 0), "thigh.R": (-12, 0, 0), "shin.R": (26, 0, 0)}), (.24, -.42, .82), (.7, -.3, .5), (-.4, -.7, -.4))), (2.2, carry), (2.8, gaze),
                           (3.5, hand(add(STAND, {"spine": (3, 0, 0), "chest": (3, 0, 3), "head": (12, 0, 4)}), (.09, -.36, 1.32), (.15, .20, .95), (-.8, -.5, .1))), (4.0, gaze), (4.5, tip), (4.68, shake(.03)), (4.82, shake(-.02)), (4.96, shake(.03)), (5.1, tip), (5.9, tip)])
    A.make("bottle_idle", alive(tip, 3.6, {"spine": (.6, .8, .8), "head": (1.4, 1.0, 2.0)}, 8, breath(tip, 3.6)))
    fright = add(tip, {"spine": (-12, 0, -6), "chest": (-10, 0, -8), "head": (-22, 0, -30), "arm.L": (-8, -14, 0), "arm.R": (-40, 20, 0), "fore.R": (-40, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (22, 0, 0), "shin.R": (18, 0, 0)})
    wind = add(STAND, {"spine": (-4, 0, 14), "chest": (-6, 0, 22), "head": (-4, 0, -60), "arm.L": (-60, -50, 0), "fore.L": (-60, 0, 0), "thigh.L": (-12, 0, 0), "shin.L": (24, 0, 0), "shin.R": (20, 0, 0), "arm.R": (-20, 18, 0)})
    fling = add(STAND, {"spine": (8, 0, -14), "chest": (8, 0, -26), "head": (-6, 0, -10), "arm.L": (-76, -30, 0), "fore.L": (-6, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (26, 0, 0), "thigh.R": (12, 0, 0), "shin.R": (14, 0, 0), "arm.R": (24, 16, 0)})
    A.make("toss_bottle", [(0, tip), (.14, fright), (.40, add(fright, {"head": (0, 0, -14)})), (.62, wind), (.76, fling), (1.0, add(fling, {"arm.L": (30, 0, 0)})), (1.4, add(STAND, {"spine": (6, 0, 0), "thigh.L": (-10, 0, 0), "shin.L": (16, 0, 0), "shin.R": (10, 0, 0)}))])

    # wyjścia nie ma: wali pięściami w ścianę, odwraca się i zasłania twarz
    fists = add(STAND, {"spine": (6, 0, 0), "head": (-6, 0, 0), "thigh.L": (-16, 0, 0), "shin.L": (20, 0, 0), "thigh.R": (12, 0, 0), "shin.R": (6, 0, 0), "foot.R": (-16, 0, 0), "arm.L": (-122, -6, 0), "arm.R": (-122, 6, 0), "fore.L": (-46, 0, 0), "fore.R": (-46, 0, 0)})
    blow = {"arm.L": (40, 0, 0), "fore.L": (14, 0, 0), "chest": (4, 0, -8), "spine": (3, 0, -3)}
    A.make("pound", [(0, fists), (.16, add(fists, blow)), (.34, fists), (.50, add(fists, mir(blow))), (.68, fists)])
    guard = add(STAND, {"hips": (0, 0, 0), "spine": (-8, 0, 4), "chest": (-6, 0, 6), "neck": (6, 0, 0), "head": (16, 0, 10), "thigh.L": (-14, 0, 0), "shin.L": (30, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (32, 0, 0), "foot.L": (-12, 0, 0), "foot.R": (-16, 0, 0)})

    def own_face(q, k=0.0):
        """Każda dłoń zasłania swoją połowę twarzy i idzie za głową. Łokcie są w dole, więc ręce się nie krzyżują. k: ile dłoniom brakuje do twarzy."""
        r, p = reach(q, "head")
        for side, m, up in ((".L", 1, .012), (".R", -1, -.012)):
            wrist = p + r @ (np.array([m * (.062 + .5 * k), FACE - k, 1.545 + up]) - np.array(SKELETON["head"][1], float))
            q = merge(q, bent(q, side, wrist, r @ palm(side, (-.16 * m, .10, 1), (-.25 * m, 1, 0)), (.35 * m, -.55, -.75)))
        return q
    A.make("cower", [(0, fists), (.25, add(STAND, {"spine": (-10, 0, 0), "chest": (-6, 0, 0), "head": (-12, 0, 0), "arm.L": (-40, -30, 0), "arm.R": (-40, 30, 0), "fore.L": (-50, 0, 0), "fore.R": (-50, 0, 0), "shin.L": (14, 0, 0), "shin.R": (16, 0, 0)})), (.42, own_face(guard, .10)), (.55, own_face(guard)),
                     (1.0, own_face(add(guard, {"thigh.L": (-10, 0, 0), "shin.L": (16, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (18, 0, 0), "spine": (6, 0, 0)}))), (2.4, own_face(add(guard, {"thigh.L": (-14, 0, 0), "shin.L": (22, 0, 0), "thigh.R": (-14, 0, 0), "shin.R": (24, 0, 0), "spine": (10, 0, 0), "head": (6, 0, 0)})))])

    # budzi się na podłodze: palce, głowa, łokcie, klęk i dopiero nogi
    out = merge(LIE_FRONT, {"arm.L": (-150, -34, 0), "fore.L": (-10, -40, 0)})
    A.make("wake", [(0, out), (2.0, out), (2.2, add(out, {"fore.L": (-10, 0, 0), "arm.R": (0, 8, 0)})), (2.5, out), (3.1, add(out, {"head": (-12, 0, -18), "chest": (-6, 0, 0)})), (3.6, add(out, {"head": (0, 0, -6)})), (4.5, prop), (5.1, add(prop, {"head": (18, -10, -10), "spine": (6, 0, 0)})),
                    (5.7, add(prop, {"head": (-4, -14, -12)})), (6.7, knee), (7.6, add(knee, {"head": (14, 0, 6), "arm.R": (10, 0, 0)})), (8.2, add(knee, {"head": (-16, 0, 12)})), (9.1, add(STAND, {"spine": (24, 0, 0), "head": (-6, 0, 0), "thigh.L": (-30, 0, 0), "shin.L": (38, 0, 0), "shin.R": (14, 0, 0)})), (9.8, add(STAND, {"spine": (6, 0, 0)})), (10.2, STAND)])


def drink_anims(A):
    """Butelka z kieszeni, trzy łyki z odchyloną głową i skrzywienie. Prawa ręka trzyma to, co trzymała.

    Kiedy widać butelkę i kiedy działa, mówi Player.SIP, a dźwięk "drink" jest zgrany z tymi samymi chwilami.
    """
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T
    lips = np.array([.004, -.112, 1.598])

    def hand(pose, at, neck, fingers, pole=(.75, -.35, -.55)):
        """Lewa dłoń w miejscu at, butelka szyjką w stronę neck, palce od nadgarstka w stronę fingers."""
        N = unit(neck)
        F = unit(np.array(fingers, float) - N * np.dot(fingers, N))
        turn = own(N, F) @ own(np.array([0, -1., 0]), np.array([0, 0, -1.])).T
        return merge(pose, bent(pose, ".L", np.array(at, float) - turn @ figure.PALM, turn, pole))

    def sip(pose, tilt, off=0.0):
        """Butelka przy ustach, gdziekolwiek są po odchyleniu głowy. tilt: o ile stopni dno jest wyżej niż usta."""
        r, p = reach(pose, "head")
        mouth = p + r @ (lips - np.array(SKELETON["head"][1], float))
        t = math.radians(tilt)
        N = np.array([-.12, math.cos(t), -math.sin(t)])
        return hand(pose, mouth - unit(N) * (figure.BOTTLE + off) , N, (-.35, -.25, .90))
    pocket = {"arm.L": (20, -14, 0), "fore.L": (-44, 0, -4), "hand.L": (-8, 0, 0)}
    still = lambda pose, lean, head: add(pose, {"spine": (-lean * .4, 0, 0), "chest": (-lean * .6, 0, 2), "neck": (-head * .3, 0, 0), "head": (-head * .7, 0, 0)})
    for name, base in (("drink", STAND), ("long_drink", A.still)):
        up = lambda lean, head: still(base, lean, head)
        keys = [(0, base), (.26, merge(add(base, {"head": (10, 0, 12)}), pocket)), (.36, merge(add(base, {"head": (12, 0, 14)}), add(pocket, {"fore.L": (-6, 0, 0)}))),
                (.62, hand(add(base, {"head": (14, 0, 8)}), (.13, -.30, 1.24), (-.15, -.30, 1.0), (-.5, -.6, .2))), (.78, hand(add(base, {"head": (12, 0, 6)}), (.12, -.30, 1.27), (-.15, -.15, 1.0), (-.5, -.6, .2))),
                (.98, sip(up(2, 6), 8))]
        for i in range(3):
            t = 1.12 + .28 * i
            keys += [(t, sip(up(6 + 2 * i, 20 + 3 * i), 34 + 9 * i)), (t + .14, sip(up(5 + 2 * i, 16 + 3 * i), 30 + 9 * i))]
        keys += [(2.02, sip(up(2, 4), 4, .03)), (2.24, hand(add(base, {"spine": (4, 0, 0), "chest": (4, 0, 0), "head": (14, 0, -10)}), (.17, -.26, 1.20), (-.10, -.30, 1.0), (-.5, -.6, .1))),
                 (2.36, merge(add(base, {"spine": (4, 0, 0), "chest": (3, 0, 0), "head": (12, 0, 10)}), hand(base, (.20, -.20, 1.10), (-.05, -.40, 1.0), (-.4, -.7, 0)))), (2.56, merge(add(base, {"head": (6, 0, 4)}), pocket)), (2.90, base)]
        A.make(name, keys)


def throw_anims(A):
    """Koktajl Mołotowa: zamach zza głowy i rzut łukiem. Kiedy butelka wylatuje z ręki, mówi Player.THROWN."""
    unit = lambda v: np.array(v, float) / np.linalg.norm(v)
    own = lambda f, u: np.array([f, u, np.cross(f, u)]).T

    def hand(pose, at, neck, fingers, pole=(-.80, .25, -.35)):
        N = unit(neck)
        F = unit(np.array(fingers, float) - N * np.dot(fingers, N))
        turn = own(N, F) @ own(np.array([0, -1., 0]), np.array([0, 0, -1.])).T
        return merge(pose, bent(pose, ".R", np.array(at, float) - turn @ figure.PALM, turn, pole))
    legs = {b: AIM[b] for b in AIM if b.split(".")[0] in ("thigh", "shin", "foot")}
    stance = merge(STAND, legs, {"spine": (-2, 0, -8), "chest": (-3, 0, -14), "head": (2, 0, 20), "arm.L": (-66, -8, -4), "fore.L": (-22, 0, -8), "hand.L": (6, 0, 0)})
    up = hand(stance, (-.34, .02, 1.60), (-.10, .10, 1.0), (.25, .75, .35))
    back = hand(add(stance, {"spine": (-5, 0, -5), "chest": (-6, 0, -10), "head": (4, 0, 12), "arm.L": (-10, 0, 0), "thigh.R": (4, 0, 0), "shin.R": (8, 0, 0)}), (-.32, .24, 1.62), (-.10, .75, .70), (.20, .60, -.60))
    fling = hand(add(stance, {"spine": (9, 0, 10), "chest": (10, 0, 20), "head": (-6, 0, -20), "arm.L": (34, -10, 0), "fore.L": (-20, 0, 0), "thigh.L": (-8, 0, 0), "shin.L": (8, 0, 0)}), (-.20, -.50, 1.70), (-.05, -.55, .85), (.10, -.80, -.45), (-.8, .1, -.4))
    past = hand(add(stance, {"spine": (15, 0, 18), "chest": (14, 0, 32), "head": (-9, 0, -34), "arm.L": (56, -14, 0), "fore.L": (-26, 0, 0), "thigh.L": (-12, 0, 0), "shin.L": (12, 0, 0)}), (.08, -.44, 1.04), (.45, -.70, -.45), (.30, -.35, -.90), (-.8, -.1, .0))
    lift = hand(add(stance, {"chest": (3, 0, 6), "head": (4, 0, -6)}), (-.30, -.30, 1.24), (.0, -.35, 1.0), (.55, -.75, .10), (-.7, .3, -.6))
    A.make("throw_aim", [(0, STAND), (.16, lift), (.42, up)])
    A.make("throw_idle", alive(up, 3.6, {"hips": (.5, 1.0, .8), "spine": (.8, .6, .8), "chest": (1.0, .6, .8), "head": (.8, .6, .8), "arm.L": (2, 1.2, 0), "arm.R": (1.2, .8, 0)}, 17))
    A.make("throw", [(0, up), (.16, back), (.21, back), (.32, fling), (.44, past), (.56, past), (.95, STAND)])


def knife_anims(A):
    """Nóż: garda, cięcie z prawej w lewo i pchnięcie w dół, w leżącego."""
    guard = merge(AIM, {"spine": (8, 0, -6), "chest": (6, 0, -12), "head": (-4, 0, 15), "arm.L": (-44, -10, 0), "fore.L": (-74, 0, -34), "hand.L": (-6, 0, 0), "arm.R": (-30, 10, 0), "fore.R": (-70, 0, 20), "hand.R": (0, 0, 0),
                        "thigh.L": (-24, -4, 0), "shin.L": (28, 0, 0), "foot.L": (-4, 0, 4), "thigh.R": (8, 7, -10), "shin.R": (22, 0, 0), "foot.R": (-30, 0, -14)})
    G = hold(guard, (-.17, -.36, 1.24), (.30, -.72, .62), (0, .3, 1))
    A.make("knife_aim", [(0, STAND), (.12, hold(add(guard, {"chest": (-3, 0, -6)}), (-.24, -.24, 1.12), (.2, -.8, .3), (0, .3, 1))), (.24, G)])
    A.make("knife_idle", alive(G, 3.4, {"hips": (.6, 1.4, 1), "spine": (.8, .8, .8), "chest": (1.2, .6, 1), "head": (1, .8, 1), "arm.L": (3, 1.5, 0), "arm.R": (2, 1, 0), "fore.R": (3, 0, 2)}, 13))
    wind = add(guard, {"spine": (-4, 0, -10), "chest": (-4, 0, -18), "head": (2, 0, 22), "arm.L": (-10, 0, 0)})
    cut = add(guard, {"spine": (6, 0, 14), "chest": (6, 0, 22), "head": (-6, 0, -28), "arm.L": (26, -8, 0), "thigh.L": (-6, 0, 0), "shin.L": (8, 0, 0)})
    past = add(guard, {"spine": (8, 0, 20), "chest": (8, 0, 32), "head": (-6, 0, -40), "arm.L": (40, -12, 0), "thigh.L": (-6, 0, 0), "shin.L": (8, 0, 0)})
    A.make("knife_slash", [(0, G), (.11, hold(wind, (-.40, -.10, 1.52), (-.25, .35, .9), (-.3, 1, 0))), (.18, hold(add(guard, {"chest": (2, 0, 4)}), (-.24, -.52, 1.42), (-.35, -.85, .35), (.5, .1, 1))), (.23, hold(cut, (.06, -.62, 1.28), (.45, -.88, .02), (-.6, 0, 1))),
                           (.31, hold(past, (.30, -.38, 1.08), (.85, -.2, -.35), (0, -1, 1))), (.40, hold(past, (.29, -.34, 1.07), (.85, -.1, -.35), (0, -1, 1))), (.62, G)])
    squat = {"hips": (24, 0, 0), "spine": (28, 0, -4), "chest": (18, 0, 6), "neck": (0, 0, 0), "head": (-12, 0, 0), "thigh.L": (-104, -8, 0), "shin.L": (100, 0, 0), "foot.L": (-20, 0, 4), "thigh.R": (-46, 10, 0), "shin.R": (110, 0, 0), "foot.R": (12, 0, -10),
             "arm.L": (-30, -14, 0), "fore.L": (-56, 0, -20), "hand.L": (0, 0, 0), "arm.R": (-60, 0, 0), "fore.R": (-20, 0, 0), "hand.R": (0, 0, 0)}
    drop = Vector((0, 0, -A.solve(squat)))
    low = lambda x, y, z: tuple(Vector((x, y, z)) - drop)
    raised = hold(add(squat, {"spine": (-14, 0, -4), "chest": (-14, 0, -8), "head": (10, 0, 8)}), low(-.24, -.34, 1.18), (.05, -.45, -.88), (0, -1, 0))
    hit = hold(add(squat, {"spine": (12, 0, 4), "chest": (14, 0, 4)}), low(-.08, -.66, .30), (.03, -.30, -.95), (0, -1, 0))
    A.make("knife_stab", [(0, G), (.20, raised), (.27, raised), (.36, hit), (.44, add(hit, {"chest": (2, 0, 3)})), (.60, hold(add(squat, {"spine": (-6, 0, 0)}), low(-.16, -.50, .62), (.05, -.6, -.78), (0, -1, 0))), (.90, G)])


def pipe_anims(A):
    """Metalowa rura oburącz: szeroki zamach z prawej, powrotny z lewej, cios znad głowy i ten sam cios w leżącego."""
    guard = merge(AIM, {"spine": (6, 0, -5), "chest": (5, 0, -10), "head": (-2, 0, 13), "arm.L": (-46, -4, -14), "fore.L": (-64, 0, -30), "hand.L": (0, 0, 0), "arm.R": (-34, 6, 0), "fore.R": (-76, 0, 14), "hand.R": (0, 0, 0),
                        "thigh.L": (-22, -5, 0), "shin.L": (26, 0, 0), "foot.L": (-4, 0, 4), "thigh.R": (9, 8, -10), "shin.R": (18, 0, 0), "foot.R": (-27, 0, -14)})
    last = [guard]

    def grip(pose, at, ahead, over):
        last[0] = hold(pose, at, ahead, over, left=(-.088, 0, 0, 0), guess=last[0], fist=True)
        return last[0]
    G = grip(guard, (-.13, -.33, 1.14), (-.22, -.42, .88), (-.2, .85, .4))
    A.make("pipe_aim", [(0, STAND), (.14, grip(add(guard, {"chest": (4, 0, 2), "arm.R": (12, 0, 0), "arm.L": (10, 0, 0)}), (-.15, -.30, 1.00), (-.10, -.86, .34), (-.1, .3, .9))), (.30, G)])
    A.make("pipe_idle", alive(G, 3.6, {"hips": (.6, 1.4, 1), "spine": (.8, .8, .8), "chest": (1.3, .6, .8), "head": (1, .8, 1)}, 17))
    twist = lambda z, lean=0, knee=0: add(guard, {"hips": (0, 0, z * .22), "spine": (lean, 0, z * .30), "chest": (lean, 0, z * .48), "head": (-lean, 0, -z * .80), "thigh.L": (-knee, 0, 0), "shin.L": (knee * 1.4, 0, 0), "thigh.R": (knee * .3, 0, 0), "shin.R": (knee * .5, 0, 0)})
    # z prawej w lewo: biodra ruszają pierwsze, rura dogania i ciągnie ciało za sobą
    last[0] = G
    right = grip(twist(-52, -3), (-.33, -.02, 1.36), (-.45, .72, .52), (.3, .6, -.6))
    A.make("pipe_swing", [(0, G), (.15, right), (.20, grip(twist(-24, 1, 4), (-.34, -.26, 1.36), (-.93, .22, .28), (.1, .7, .7))), (.25, grip(twist(8, 5, 8), (-.14, -.50, 1.30), (-.62, -.78, .08), (-.55, .45, .7))),
                          (.29, grip(twist(34, 6, 9), (.06, -.52, 1.25), (.30, -.95, .00), (-.9, -.25, .35))), (.35, grip(twist(56, 5, 8), (.24, -.36, 1.20), (.95, -.25, .05), (0, -.8, .6))),
                          (.45, grip(twist(66, 3, 5), (.29, -.18, 1.21), (.78, .55, .30), (.3, -.7, .6))), (.56, grip(twist(62, 2, 3), (.28, -.18, 1.22), (.74, .52, .42), (.2, -.6, .75))), (.72, grip(twist(22, 2, 2), (.08, -.34, 1.17), (.20, -.30, .93), (-.1, .7, .6))), (.90, G)])
    # powrotny: zaczyna tam, gdzie skończył się pierwszy
    last[0] = G
    left = grip(twist(64, 0, 3), (.27, -.17, 1.27), (.70, .58, .42), (.2, -.5, .8))
    A.make("pipe_back", [(0, G), (.13, left), (.19, grip(twist(34, 3, 6), (.24, -.38, 1.28), (.92, -.28, .20), (-.1, .1, 1))), (.24, grip(twist(4, 5, 8), (.05, -.52, 1.27), (.38, -.92, .08), (.3, .1, 1))),
                         (.28, grip(twist(-22, 5, 8), (-.16, -.49, 1.26), (-.45, -.89, .04), (.2, 0, 1))), (.34, grip(twist(-44, 3, 6), (-.32, -.28, 1.24), (-.96, -.12, .10), (.1, .2, 1))),
                         (.44, grip(twist(-54, 1, 3), (-.35, -.10, 1.24), (-.78, .56, .28), (.2, .3, .9))), (.56, grip(twist(-48, 0, 2), (-.33, -.10, 1.26), (-.66, .50, .56), (.3, .5, .7))), (.90, G)])
    last[0] = G
    lift = add(guard, {"spine": (-12, 0, 2), "chest": (-14, 0, 6), "head": (6, 0, -6), "thigh.L": (6, 0, 0), "shin.L": (-8, 0, 0)})
    up = grip(lift, (-.07, -.16, 1.74), (-.10, .72, .62), (0, .6, -.75))
    drive = lambda lean, knee: add(guard, {"hips": (lean * .25, 0, 2), "spine": (lean * .8, 0, 4), "chest": (lean * .9, 0, 8), "head": (-lean * .9, 0, -9), "thigh.L": (-knee, 0, 0), "shin.L": (knee * 1.2, 0, 0), "shin.R": (knee * .5, 0, 0)})
    A.make("pipe_heavy", [(0, G), (.18, up), (.30, grip(lift, (-.06, -.12, 1.76), (-.08, .86, .42), (0, .4, -.9))), (.37, grip(drive(4, 6), (-.05, -.38, 1.66), (-.02, -.10, .99), (0, .99, .1))), (.42, grip(drive(16, 14), (-.03, -.57, 1.30), (.02, -.96, .20), (0, .2, .97))),
                          (.47, grip(drive(24, 18), (-.02, -.55, 1.02), (.05, -.80, -.58), (0, -.58, .8))), (.62, grip(drive(24, 18), (-.02, -.53, 1.00), (.05, -.78, -.60), (0, -.6, .78))), (.80, grip(drive(8, 6), (-.08, -.40, 1.08), (-.08, -.90, .30), (0, .3, .95))), (1.05, G)])
    last[0] = G
    squat = merge(guard, {"hips": (18, 0, 2), "spine": (22, 0, 4), "chest": (18, 0, 8), "neck": (0, 0, 0), "head": (-10, 0, -10), "thigh.L": (-72, -7, 0), "shin.L": (72, 0, 0), "foot.L": (-16, 0, 4), "thigh.R": (-22, 9, 0), "shin.R": (62, 0, 0), "foot.R": (-22, 0, -10)})
    drop = Vector((0, 0, -A.solve(squat)))
    low = lambda x, y, z: tuple(Vector((x, y, z)) - drop)
    A.make("pipe_smash", [(0, G), (.18, up), (.28, grip(lift, (-.06, -.12, 1.76), (-.08, .86, .42), (0, .4, -.9))), (.35, grip(drive(16, 14), (-.03, -.56, 1.42), (.0, -.70, .70), (0, .7, .7))),
                          (.42, grip(squat, low(-.02, -.62, .50), (.03, -.93, -.36), (0, -.36, .93))), (.54, grip(add(squat, {"chest": (2, 0, 1)}), low(-.02, -.61, .52), (.03, -.94, -.33), (0, -.33, .94))), (.72, grip(drive(18, 16), (-.06, -.46, .98), (-.04, -.88, .10), (0, .1, 1))), (1.0, G)])


def axe_anims(A):
    """Siekiera w jednej ręce: dwa szybkie rąbnięcia na skos, cios oburącz znad głowy i ten sam w leżącego."""
    guard = merge(AIM, {"spine": (6, 0, -6), "chest": (6, 0, -12), "head": (-3, 0, 15), "arm.L": (-40, -10, 0), "fore.L": (-72, 0, -34), "hand.L": (-6, 0, 0), "arm.R": (-30, 8, 0), "fore.R": (-84, 0, 14), "hand.R": (0, 0, 0),
                        "thigh.L": (-24, -4, 0), "shin.L": (28, 0, 0), "foot.L": (-4, 0, 4), "thigh.R": (8, 7, -10), "shin.R": (20, 0, 0), "foot.R": (-28, 0, -14)})
    last = [guard]

    def grip(pose, at, ahead, edge, both=False):
        last[0] = hold(pose, at, ahead, edge, left=(-.095, 0, 0, 0) if both else None, guess=last[0], fist=True, axes=figure.HEFT, pole=(-.62, .15, -.70))
        return last[0]
    G = grip(guard, (-.20, -.34, 1.22), (.02, -.42, .90), (0, -.9, -.42))
    A.make("axe_aim", [(0, STAND), (.11, grip(add(guard, {"chest": (-2, 0, 0)}), (-.24, -.28, 1.06), (.0, -.86, .40), (0, -.4, -.9))), (.22, G)])
    A.make("axe_idle", alive(G, 3.2, {"hips": (.6, 1.4, 1), "spine": (.8, .8, .8), "chest": (1.2, .6, 1), "head": (1, .8, 1), "arm.L": (3, 1.5, 0), "arm.R": (1.5, 1, 0)}, 19))
    twist = lambda z, lean=0, knee=0, arm=0: add(guard, {"hips": (0, 0, z * .22), "spine": (lean, 0, z * .30), "chest": (lean, 0, z * .48), "head": (-lean, 0, -z * .80), "arm.L": (arm, -arm * .3, 0), "thigh.L": (-knee, 0, 0), "shin.L": (knee * 1.4, 0, 0), "shin.R": (knee * .5, 0, 0)})
    # z prawego barku w lewe biodro
    last[0] = G
    right = grip(twist(-40, -5, 0, -12), (-.38, -.02, 1.60), (-.30, .50, .81), (.10, -.86, .50))
    A.make("axe_chop", [(0, G), (.10, right), (.14, grip(twist(-14, 2, 4), (-.27, -.38, 1.60), (-.22, -.36, .90), (.30, -.90, -.30))), (.18, grip(twist(14, 8, 9, 14), (-.08, -.56, 1.38), (.05, -.98, .18), (.45, .18, -.88))),
                        (.23, grip(twist(38, 10, 9, 26), (.12, -.50, 1.12), (.46, -.74, -.48), (.55, -.10, -.83))), (.31, grip(twist(50, 8, 7, 34), (.24, -.34, .98), (.78, -.22, -.58), (.45, .40, -.80))), (.42, grip(twist(42, 5, 4, 26), (.22, -.32, 1.02), (.72, -.34, -.40), (.4, .2, -.9))), (.64, G)])
    # powrotne: z lewego barku w dół na prawą stronę
    last[0] = G
    left = grip(twist(46, -3, 2, 20), (.20, -.26, 1.50), (.56, .30, .77), (.16, -.93, .33))
    A.make("axe_back", [(0, G), (.10, left), (.14, grip(twist(20, 3, 6, 8), (.14, -.46, 1.52), (.30, -.42, .86), (-.35, -.88, -.32))), (.18, grip(twist(-6, 7, 9, 0), (-.06, -.56, 1.34), (-.04, -.98, .16), (-.50, .16, -.85))),
                        (.23, grip(twist(-28, 7, 8, -8), (-.26, -.44, 1.10), (-.44, -.76, -.46), (-.60, -.14, -.79))), (.31, grip(twist(-38, 5, 5, -12), (-.38, -.24, 1.00), (-.76, -.28, -.58), (-.50, .30, -.81))), (.42, grip(twist(-30, 3, 3, -8), (-.36, -.24, 1.06), (-.60, -.50, -.30), (-.4, .1, -.9))), (.64, G)])
    last[0] = G
    lift = add(guard, {"spine": (-12, 0, 2), "chest": (-14, 0, 6), "head": (8, 0, -6), "thigh.L": (6, 0, 0), "shin.L": (-8, 0, 0)})
    up = grip(lift, (-.06, -.14, 1.78), (-.06, .70, .70), (0, -.70, .70), True)
    top = grip(lift, (-.05, -.10, 1.80), (-.04, .88, .46), (0, -.46, .88), True)
    drive = lambda lean, knee: add(guard, {"hips": (lean * .25, 0, 2), "spine": (lean * .8, 0, 4), "chest": (lean * .9, 0, 8), "head": (-lean * .9, 0, -9), "thigh.L": (-knee, 0, 0), "shin.L": (knee * 1.2, 0, 0), "shin.R": (knee * .5, 0, 0)})
    A.make("axe_heavy", [(0, G), (.16, up), (.26, top), (.31, grip(drive(4, 6), (-.04, -.40, 1.68), (-.02, -.20, .98), (0, -.98, -.20), True)), (.35, grip(drive(16, 14), (-.03, -.57, 1.34), (.02, -.98, .16), (0, -.16, -.98), True)),
                         (.40, grip(drive(24, 18), (-.02, -.53, 1.02), (.04, -.74, -.67), (0, .67, -.74), True)), (.54, grip(drive(24, 18), (-.02, -.51, 1.00), (.04, -.72, -.69), (0, .69, -.72), True)), (.70, grip(drive(8, 6), (-.12, -.40, 1.10), (-.04, -.90, .30), (0, -.30, -.95))), (.92, G)])
    last[0] = G
    squat = merge(guard, {"hips": (18, 0, 2), "spine": (24, 0, 4), "chest": (20, 0, 8), "neck": (0, 0, 0), "head": (-10, 0, -10), "thigh.L": (-78, -7, 0), "shin.L": (78, 0, 0), "foot.L": (-16, 0, 4), "thigh.R": (-26, 9, 0), "shin.R": (72, 0, 0), "foot.R": (-14, 0, -10)})
    drop = Vector((0, 0, -A.solve(squat)))
    low = lambda x, y, z: tuple(Vector((x, y, z)) - drop)
    A.make("axe_smash", [(0, G), (.16, up), (.25, top), (.31, grip(drive(16, 14), (-.03, -.56, 1.40), (.0, -.74, .67), (0, -.67, -.74), True)),
                         (.37, grip(squat, low(-.02, -.60, .44), (.02, -.92, -.40), (0, .40, -.92), True)), (.50, grip(add(squat, {"chest": (2, 0, 1)}), low(-.02, -.59, .45), (.02, -.93, -.37), (0, .37, -.93), True)), (.66, grip(drive(18, 16), (-.08, -.46, .98), (-.03, -.88, .12), (0, -.12, -.99))), (.90, G)])


def rifle_anims(A):
    """Strzelba myśliwska: noszenie i celowanie jak z dwururką, osobny strzał z odciągnięciem kurka i ładowanie po jednym naboju."""
    body = merge(AIM, BRACED, {"arm.R": (-50, -10, 10), "fore.R": (-80, 0, 20), "hand.R": (0, 0, 0), "arm.L": (-72, 5, -10), "fore.L": (-24, 0, -20), "hand.L": (0, 0, 0)})
    at = lambda move, up=0, side=0, pose=body, cant=0: hold(pose, GRIP + np.array(move), look(up, side), (cant, 0, 1), left=FORE, guess=body, axes=figure.STOCK, pole=ELBOW, **AIMED)
    aim = at((0, 0, 0))
    jolt = add(body, {"chest": (-7, 0, -6), "spine": (-4, 0, -3), "head": (3, 0, 5), "thigh.R": (4, 0, 0), "shin.R": (6, 0, 0)})
    ride = add(body, {"hips": (-2, 0, 0), "chest": (-9, 0, -7), "spine": (-6, 0, -4), "head": (4, 0, 6), "thigh.R": (6, 0, 0), "shin.R": (7, 0, 0), "thigh.L": (2, 0, 0), "shin.L": (3, 0, 0)})
    cock = add(body, {"head": (10, 6, -4), "neck": (4, 0, 0)})
    A.make("rifle_shoot", [(0, at((0, .040, .008), 5, 0, jolt)), (.05, at((.005, .080, .032), 15, -1, ride)), (.14, at((.004, .070, .034), 16, -2, ride)), (.32, at((0, .02, .006), 4, 0, add(body, {"chest": (-3, 0, -2), "spine": (-2, 0, -1)}))),
                           (.48, at((.01, .03, -.07), 8, 8, cock, .35)), (.60, at((.01, .03, -.075), 9, 9, cock, .45)), (.68, at((.01, .03, -.070), 7, 8, cock, .38)), (.92, aim)])
    down = add(body, {"head": (20, 4, -4), "neck": (8, 0, 0), "chest": (2, 0, 8), "spine": (1, 0, 6)})

    def here(up, left, tip=False, move=(0, 0, 0), cant=.25):
        return hold(down, np.array([-.12, -.34, 1.20]) + np.array(move), look(up, 26), (cant, 0, 1), left=left and (*left, 0), guess=down, tip=tip, axes=figure.STOCK, pole=ELBOW, **OPENED)
    fore, pocket = REST[:3], {"arm.L": (22, -12, 0), "fore.L": (-46, 0, -6), "hand.L": (-8, 0, 0)}
    breech = lambda back: (.052 - back, .056 + back * .5, .010)
    keys = [(0, aim), (.26, here(10, fore)), (.38, here(16, fore, cant=.45)), (.60, merge(here(12, None), pocket)), (.72, merge(here(12, None), add(pocket, {"fore.L": (-7, 0, 0)})))]
    for i in range(3):
        t = 1.0 + .34 * i
        keys += [(t - .10, here(8, breech(.055), True)), (t, here(6, breech(0), True)), (t + .06, here(5, breech(-.008), True))]
        if i < 2:
            keys.append((t + .16, here(8, breech(.065), True)))
    keys += [(1.98, here(10, fore, cant=.1)), (2.10, here(17, fore, move=(0, 0, .02), cant=0)), (2.18, here(12, fore, cant=0)), (2.44, aim)]
    A.make("rifle_reload", keys)


def zombie_anims(A, style="reach"):
    Z = {"hips": (2, 0, 0), "spine": (9, 5, 0), "chest": (8, 4, -6), "neck": (6, 0, 0), "head": (-2, 17, 8), "arm.L": (-14, -5, 0), "fore.L": (-26, 0, 0), "arm.R": (-4, 7, 0), "fore.R": (-12, 0, 0), "hand.L": (20, 0, 0), "hand.R": (12, 0, 0),
         "thigh.L": (-9, -4, 0), "shin.L": (14, 0, 0), "foot.L": (-5, 0, 6), "thigh.R": (4, 5, 0), "shin.R": (8, 0, 0), "foot.R": (-12, 0, -22)}
    A.make("idle", alive(Z, 5.0, {"hips": (0, 2, 2), "spine": (3, 4, 3), "chest": (2, 2, 4), "neck": (3, 3, 3), "head": (6, 7, 8), "arm.L": (5, 2, 3), "arm.R": (4, 2, 3), "fore.L": (6, 0, 4), "fore.R": (5, 0, 4)}, 11))

    def shamble(q, p):
        """Każdy z trzech zombie włóczy się inaczej, ale wszyscy ciągną prawą nogę."""
        s, c = math.sin(p), math.cos(p)
        q = add(q, {"foot.R": (4, 0, -24), "thigh.R": (0, 4, 0), "spine": (0, 4 * s, 0), "chest": (2, 3 * s, 3 * c)})
        if style == "reach":
            return add(merge(q, {"arm.L": (-60 + 6 * s, -3, 4 * c), "fore.L": (-14 + 7 * c, 0, 0), "hand.L": (26 + 6 * c, 0, 0), "arm.R": (-36 - 6 * s, 3, 0), "fore.R": (-24 - 5 * c, 0, 0), "hand.R": (28 - 6 * s, 0, 0)}),
                       {"spine": (8, 2, 0), "chest": (6, 0, 0), "head": (-4, 14 - 6 * s, 6 * c)})
        if style == "slump":
            return add(merge(q, {"arm.L": (-26 + 9 * c, -4, 0), "fore.L": (-10 + 5 * s, 0, 0), "hand.L": (16, 0, 0), "arm.R": (-20 - 9 * c, 5, 0), "fore.R": (-16 + 5 * c, 0, 0), "hand.R": (14, 0, 0)}),
                       {"spine": (15, -5, 0), "chest": (12, -4, 0), "neck": (4, 0, 0), "head": (-14, -20 + 7 * s, 8 * c)})
        return add(merge(q, {"arm.L": (-46 + 5 * s, -16, 0), "fore.L": (-38 + 6 * c, 0, 0), "hand.L": (30, 0, 0), "arm.R": (-54 - 5 * s, 14, 0), "fore.R": (-30 - 6 * c, 0, 0), "hand.R": (30, 0, 0)}),
                   {"hips": (0, 3 * s, 0), "spine": (2, 0, 0), "chest": (-3, 2 * s, 0), "neck": (4, 0, 0), "head": (4, 8 + 6 * s, 5 * c), "thigh.L": (0, -4, 0), "thigh.R": (0, 3, 0)})
    A.make("walk", motion("walk_slouch", 1.7, .85, each={"thigh.R": .55, "shin.R": .42, "foot.R": .4, "thigh.L": .8}, over=shamble))
    R_ = add(Z, {"arm.L": (-72, 0, -6), "arm.R": (-82, 0, 6), "fore.L": (4, 0, 0), "fore.R": (-6, 0, 0), "spine": (8, -4, 0), "head": (-10, -8, 0)})
    A.make("lunge", [(0, Z), (.32, R_), (.6, add(R_, {"spine": (12, 0, 0), "thigh.L": (-18, 0, 0), "shin.L": (12, 0, 0)}))])
    B = add(R_, {"spine": (12, 0, 0), "fore.L": (-34, 0, -22), "fore.R": (-34, 0, 22), "arm.L": (10, 0, -6), "arm.R": (14, 0, 6)})
    A.make("bite", [(0, B), (.18, add(B, {"head": (24, 9, 10), "chest": (6, 0, 0)})), (.34, add(B, {"head": (4, -9, -12)})), (.5, add(B, {"head": (22, -5, 7), "chest": (5, 0, 0)})), (.68, B)])
    # trafienia: bark albo głowa ucieka za kulą, reszta ciała dogania, a noga łapie równowagę
    left = [(.07, {"spine": (-8, 0, 14), "chest": (-10, 5, 30), "neck": (0, 0, -8), "head": (-8, 0, -22), "arm.L": (34, -26, 0), "fore.L": (-34, 0, 0), "arm.R": (-24, 8, 0), "thigh.L": (10, 0, 0)}),
            (.22, {"hips": (-3, 0, 8), "spine": (-6, -6, 12), "chest": (-6, 0, 20), "head": (6, 0, -26), "arm.L": (18, -34, 0), "fore.L": (-22, 0, 0), "arm.R": (-30, 14, 0), "thigh.L": (30, 0, 0), "shin.L": (14, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (14, 0, 0)}),
            (.45, {"spine": (8, 5, 2), "chest": (6, 0, 4), "head": (10, 0, -6), "arm.L": (-6, -10, 0), "arm.R": (-4, 2, 0), "thigh.L": (14, 0, 0), "shin.L": (16, 0, 0)})]
    clip = lambda keys, end: [(0, Z)] + [(t, add(Z, q)) for t, q in keys] + [(end, Z)]
    A.make("hit_left", clip(left, .72))
    A.make("hit_right", clip([(t, mir(q)) for t, q in left], .72))
    A.make("hit", clip([(.07, {"spine": (-18, 0, 5), "chest": (-20, 0, 6), "head": (18, 0, 0), "arm.L": (-34, -16, 0), "arm.R": (-40, 14, 0), "fore.L": (-16, 0, 0), "fore.R": (-20, 0, 0)}),
                        (.20, {"hips": (-6, 0, 0), "spine": (-20, 0, 4), "chest": (-12, 0, 4), "head": (-16, 0, 6), "arm.L": (-20, -26, 0), "arm.R": (-22, 24, 0), "thigh.R": (26, 0, 0), "shin.R": (12, 0, 0), "thigh.L": (-8, 0, 0), "shin.L": (12, 0, 0)}),
                        (.42, {"spine": (12, 4, 0), "chest": (8, 0, 0), "head": (12, 0, -4), "thigh.R": (12, 0, 0), "shin.R": (14, 0, 0)})], .70))
    A.make("hit_head", clip([(.06, {"neck": (-24, 0, 6), "head": (-38, 8, 16), "chest": (-10, 0, 4), "arm.L": (-10, -8, 0), "arm.R": (-12, 8, 0)}),
                             (.20, {"spine": (-14, 6, 0), "chest": (-14, 5, 6), "neck": (-14, 0, 0), "head": (-22, 12, 10), "arm.L": (-30, -24, 0), "arm.R": (-20, 26, 0), "thigh.R": (22, 0, 0), "shin.R": (14, 0, 0)}),
                             (.46, {"spine": (10, -5, 0), "neck": (8, 0, 0), "head": (20, -8, -6), "thigh.R": (10, 0, 0), "shin.R": (10, 0, 0)})], .78))
    A.make("hit_back", clip([(.07, {"spine": (14, 0, -6), "chest": (18, 0, -8), "head": (-24, 0, 0), "arm.L": (26, -18, 0), "arm.R": (22, 18, 0)}),
                             (.22, {"hips": (6, 0, 0), "spine": (18, 0, 0), "chest": (10, 0, 0), "head": (6, 0, 0), "arm.L": (-26, -14, 0), "arm.R": (-20, 14, 0), "thigh.L": (-34, 0, 0), "shin.L": (30, 0, 0), "thigh.R": (12, 0, 0), "shin.R": (12, 0, 0)}),
                             (.46, {"spine": (8, 0, 0), "thigh.L": (-14, 0, 0), "shin.L": (14, 0, 0)})], .74))
    buckle = [(.08, {"hips": (4, -5, 0), "spine": (10, 6, 6), "chest": (6, 0, 6), "thigh.L": (-10, 0, 0), "shin.L": (40, 0, 0), "foot.L": (10, 0, 0), "arm.L": (-14, -20, 0), "arm.R": (-20, 26, 0)}),
              (.26, {"hips": (8, -8, 0), "spine": (22, 8, 8), "chest": (10, 0, 6), "head": (14, 0, 0), "thigh.L": (-30, 0, 0), "shin.L": (70, 0, 0), "foot.L": (8, 0, 0), "thigh.R": (-26, 0, 0), "shin.R": (30, 0, 0), "arm.L": (-24, -26, 0), "arm.R": (-14, 34, 0)}),
              (.56, {"spine": (12, 2, 0), "thigh.L": (-14, 0, 0), "shin.L": (28, 0, 0), "thigh.R": (-10, 0, 0), "shin.R": (12, 0, 0)})]
    A.make("hit_leg_left", clip(buckle, .92))
    A.make("hit_leg_right", clip([(t, mir(q)) for t, q in buckle], .92))
    A.make("death", [(0, Z), (.12, add(Z, {"spine": (-22, 0, 0), "chest": (-18, 0, 0), "head": (-24, 0, 0), "arm.L": (-40, -20, 0), "arm.R": (-34, 20, 0)})),
                     (.5, merge(add(Z, {"hips": (-28, 0, 0), "spine": (-14, 0, 0), "arm.L": (-60, -24, 0), "arm.R": (-52, 26, 0)}), {"at": (0, .16)})),
                     (.86, merge(LIE_BACK, {"at": (0, .55)})), (.98, merge(add(LIE_BACK, {"spine": (7, 0, 0), "head": (10, 0, 0), "shin.L": (12, 0, 0)}), {"at": (0, .55), "air": .03})), (1.12, merge(LIE_BACK, {"at": (0, .55)})), (2.0, merge(LIE_BACK, {"at": (0, .55)}))])
    # śrut z bliska: tułów składa się na uderzeniu, nogi tracą ziemię, a całe ciało leci na plecy
    fold = add(Z, {"hips": (-8, 0, 0), "spine": (16, 0, 0), "chest": (22, 0, 0), "head": (28, 0, 0), "arm.L": (-62, -8, 0), "arm.R": (-66, 8, 0), "fore.L": (-10, 0, 0), "fore.R": (-14, 0, 0), "thigh.L": (-18, 0, 0), "thigh.R": (-26, 0, 0), "shin.L": (12, 0, 0), "shin.R": (16, 0, 0)})
    fly = add(Z, {"hips": (-46, 0, 6), "spine": (10, 0, 0), "chest": (10, 0, 0), "head": (22, 0, 0), "arm.L": (-84, -16, 0), "arm.R": (-90, 18, 0), "thigh.L": (-34, -6, 0), "thigh.R": (-46, 6, 0), "shin.L": (26, 0, 0), "shin.R": (34, 0, 0)})
    slam = merge(LIE_BACK, {"arm.L": (-130, -40, 0), "arm.R": (-120, 36, 0), "head": (-16, 0, 20), "thigh.L": (-42, -9, 0), "thigh.R": (-36, 12, 0), "shin.L": (40, 0, 0), "shin.R": (34, 0, 0), "at": (0, .55)})
    A.make("blast", [(0, Z), (.05, merge(fold, {"at": (0, .05), "air": .04})), (.17, merge(fly, {"at": (0, .22), "air": .26})), (.32, merge(add(fly, {"hips": (-26, 0, 0), "head": (-24, 0, 0), "spine": (-12, 0, 0)}), {"at": (0, .42), "air": .24})), (.46, slam),
                     (.54, merge(add(slam, {"head": (22, 0, 0), "spine": (8, 0, 0), "arm.L": (40, 0, 0), "arm.R": (50, 0, 0)}), {"at": (0, .55), "air": .05})), (.66, merge(add(LIE_BACK, {"thigh.L": (-12, 0, 0), "shin.L": (16, 0, 0)}), {"at": (0, .55)})), (.82, merge(LIE_BACK, {"at": (0, .55)})), (1.7, merge(LIE_BACK, {"at": (0, .55)}))])
    # żeruje na obu kolanach, z twarzą w zdobyczy: gryzie, szarpie łbem w tył, żuje i znowu się pochyla, a dłonie cały czas trzymają padlinę
    def kneel(hips, thigh, y, **bones):
        """hips: pochylenie bioder, thigh: o ile stopni uda wychodzą przed biodra, y: przesunięcie bioder w przód. Golenie leżą na ziemi."""
        q = {"hips": (hips, 0, 0), "at": (0, -y)}
        for side, k in ((".L", 1), (".R", -1)):
            q.update({"thigh" + side: (-thigh - hips, -11 * k, 0), "shin" + side: (thigh + 88, 0, 0), "foot" + side: (52, 0, 0)})
        return merge(q, bones)

    def holding(q, claw=0.0):
        """Dłonie zostają na zdobyczy, cokolwiek robi tułów. claw: o ile prawa podciąga do siebie ochłap; jej łokieć jest z tyłu, żeby nie zasłaniał twarzy."""
        lift = np.array([0, q["at"][1], -A.solve(q)])
        for side, k in ((".L", 1), (".R", -1)):
            back = claw if k < 0 else 0
            wrist = np.array([.19 * k, (-.60 if k > 0 else -.47) + back, .20 + .6 * back]) - lift
            q = merge(q, bent(q, side, wrist, turned(np.array([-52., 0, -14 * k])), (.75, .5, .1) if k > 0 else (-.6, .25, -.7)))
        return q
    low = kneel(62, 52, .10, spine=(24, 0, 0), chest=(16, 0, 0), neck=(6, 0, 0), head=(-24, 0, 0))
    gnaw = lambda **q: holding(add(low, q))
    torn = lambda side: add(low, {"hips": (-10, 0, 0), "thigh.L": (10, 0, 0), "thigh.R": (10, 0, 0), "spine": (-14, 0, 5 * side), "chest": (-12, 4 * side, 8 * side), "neck": (-8, 0, 0), "head": (-8, 12 * side, 10 * side)})
    F = holding(low)
    A.make("feed", [(0, F), (.16, gnaw(head=(8, 14, 10), chest=(3, 0, 3))), (.32, gnaw(head=(0, -15, -10), chest=(4, 0, -3))), (.48, gnaw(head=(10, 10, 6), chest=(5, 0, 0))),
                    (.60, gnaw(head=(2, 4, 0), chest=(4, 0, 0))), (.74, holding(torn(1))), (.86, holding(add(torn(1), {"head": (6, -16, -14)}), .05)), (1.04, holding(add(torn(1), {"head": (12, 0, 0), "chest": (3, 0, 0)}), .05)), (1.18, holding(add(torn(1), {"head": (4, -4, 0), "chest": (2, 0, 0)}), .03)),
                    (1.32, holding(add(torn(1), {"head": (12, 2, 0), "chest": (4, 0, 0)}))), (1.62, gnaw(head=(6, -8, -6))), (1.78, gnaw(head=(0, 14, 9), chest=(4, 0, 2))), (1.94, gnaw(head=(9, -12, -8), chest=(3, 0, -2))), (2.10, F)])
    T = kneel(24, 24, 0, spine=(8, 0, -16), chest=(6, 0, -22), neck=(-6, 0, -18), head=(-12, -4, -42))
    T.update({"arm.L": (-46, 8, 0), "fore.L": (-34, 0, 0), "arm.R": (-46, -8, 0), "fore.R": (-30, 0, 0)})
    A.make("turn_head", [(0, F), (.5, holding(add(low, {"spine": (-12, 0, 0), "chest": (-6, 0, 0), "head": (-10, 0, 0)}))), (1.5, T), (2.6, add(T, {"head": (-3, 7, 3)}))])
    # klęczy wyprostowany ze zwieszoną głową i kołysze się, jak wierni w kościele
    P = kneel(10, 8, 0, spine=(14, 0, 0), chest=(14, 0, 0), neck=(12, 0, 0), head=(22, 5, 0))
    P.update({"arm.L": (-26, -4, 0), "fore.L": (-22, 0, 0), "arm.R": (-20, 4, 0), "fore.R": (-26, 0, 0)})
    A.make("pray", alive(P, 5.0, {"spine": (3, 3, 2), "chest": (2, 2, 3), "neck": (3, 2, 2), "head": (4, 5, 4), "arm.L": (3, 2, 0), "arm.R": (3, 2, 0)}, 13))
    A.make("pray_turn", [(0, P), (.5, add(P, {"spine": (-6, 0, 0), "head": (-16, 0, 0)})), (1.5, add(P, {"spine": (-12, 0, -16), "chest": (-12, 0, -22), "neck": (-14, 0, -18), "head": (-26, -8, -40)})), (2.6, add(P, {"spine": (-12, 0, -16), "chest": (-12, 0, -22), "neck": (-14, 0, -18), "head": (-29, -1, -37)}))])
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
        q = merge(q, {"arm.L": (-84 + 10 * s, -5, 5 * c), "fore.L": (-10 + 9 * c, 0, 0), "hand.L": (24 + 8 * c, 0, 0), "arm.R": (-70 - 10 * s, 5, 5 * c), "fore.R": (-18 - 6 * s, 0, 0), "hand.R": (26 - 8 * s, 0, 0)})
        return add(q, {"spine": (13, 6 * s, 0), "chest": (8, 4 * s, 4 * c), "head": (-16, 14 - 7 * s, 7 * c), "foot.R": (0, 0, -18)})
    A.make("rush", motion("walk", .93, 1.12, each={"thigh.R": .95, "shin.R": .8}, over=rush))
    # bez nogi: upadek na bok od strony rany, potem czołganie na rękach
    lost = [(.10, {"hips": (4, -10, 0), "spine": (6, -6, 0), "head": (-14, 0, 0), "arm.L": (-50, -40, 0), "arm.R": (-40, 44, 0), "thigh.R": (-12, 0, 0), "shin.R": (20, 0, 0)}),
            (.34, {"hips": (22, -24, 0), "spine": (18, -8, 0), "chest": (8, 0, 0), "head": (-10, 0, 0), "arm.L": (-84, -26, 0), "arm.R": (-70, 34, 0), "fore.L": (-10, 0, 0), "thigh.L": (-30, 0, 0), "shin.L": (30, 0, 0), "thigh.R": (-60, 0, 0), "shin.R": (92, 0, 0), "foot.R": (30, 0, 0)})]
    prone = [(.66, merge(LIE_FRONT, {"air": .02, "arm.L": (-146, -34, 0), "arm.R": (-20, 44, 0)})), (.76, add(LIE_FRONT, {"chest": (-6, 0, 0), "head": (-10, 0, -20)})), (.92, LIE_FRONT), (1.4, LIE_FRONT)]
    A.make("fall_leg_left", [(0, Z)] + [(t, add(Z, q)) for t, q in lost] + prone)
    A.make("fall_leg_right", [(0, Z)] + [(t, add(Z, mir(q))) for t, q in lost] + prone)

    def rest_arms(q, *lifted):
        """Opuszcza ręce leżącego tak, żeby oparły się o ziemię, ale nie podnosiły tułowia. lifted: ile każda jest w powietrzu."""
        for b, up in zip(("arm.L", "arm.R"), lifted):
            _, y, z = q[b]
            free = A.solve(add(q, {"arm.L": (60, 0, 0), "arm.R": (60, 0, 0)}))
            x = next(x for x in range(-60, 61, 2) if A.solve(merge(q, {"arm.L": (60, 0, 0), "arm.R": (60, 0, 0), b: (x, y, z)})) >= free - .02 or x == 60)
            q = merge(q, {b: (x + 20 * up, y, z)})
        return q

    def creep(t):
        """Jedna ręka sięga, druga ciągnie. Biodra i nogi wloką się za tułowiem."""
        k, up = .5 + .5 * math.cos(t), math.sin(t)
        arm = lambda r, lift, m: {"arm" + m: (0, -74 - 78 * r, 0), "fore" + m: (0, -82 + 64 * r, 0), "hand" + m: (-14 * lift, 0, 0)}
        body = {"hips": (85, 3 * up, 5 * math.cos(t)), "spine": (-7, 5 * math.cos(t), 5 * math.cos(t)), "chest": (-11, 6 * math.cos(t), 10 * math.cos(t)), "neck": (-16, 0, 0), "head": (-30, 5 * up, -10 * math.cos(t)),
                "thigh.L": (-2 - 16 * (1 - k), -12 - 26 * (1 - k), 0), "shin.L": (6 + 56 * (1 - k), 0, 0), "foot.L": (74, 0, 0), "thigh.R": (-2 - 16 * k, 12 + 26 * k, 0), "shin.R": (6 + 56 * k, 0, 0), "foot.R": (74, 0, 0), "at": (0, .45)}
        return rest_arms(merge(body, arm(k, max(0, -up), ".L"), mir(arm(1 - k, max(0, up), ".L"))), max(0, -up), max(0, up))
    A.make("crawl", [(1.7 * i / 16, creep(2 * math.pi * i / 16)) for i in range(17)])
    A.make("crawl_idle", alive(creep(.6), 4.0, {"spine": (2, 3, 3), "chest": (3, 3, 4), "neck": (4, 3, 4), "head": (6, 6, 10), "arm.L": (0, 4, 0), "arm.R": (0, 4, 0)}, 9))
    lift = {"spine": (-8, 0, 0), "chest": (-10, 0, 0), "head": (-14, 0, 0)}
    claw = merge(add(creep(math.pi), lift), {"arm.R": (-16, 164, 0), "fore.R": (0, 6, 0)})
    A.make("crawl_bite", [(0, creep(.6)), (.20, add(creep(.6), {"chest": (-14, 0, 14), "head": (-14, 0, 0), "arm.R": (14, 20, 0)})), (.34, claw), (.5, add(claw, {"head": (26, 6, 0), "fore.R": (0, -30, 0)})), (.64, add(claw, {"head": (10, -8, 0), "fore.R": (0, -40, 0)})), (1.1, creep(.6))])
    low = merge(LIE_FRONT, {"at": (0, .45)})
    A.make("crawl_start", [(0, low), (.16, merge(add(low, {"head": (-16, 0, -20), "chest": (-6, 0, 0)}), {"arm.L": (-14, -95, 0), "fore.L": (0, -60, 0)})), (.6, creep(0))])
    A.make("crawl_death", [(0, creep(.6)), (.08, add(creep(.6), {"chest": (-10, 0, 8), "head": (-20, 0, 14)})), (.30, low), (.38, add(low, {"chest": (-4, 0, 0), "head": (-5, 0, 0)})), (.48, low), (1.2, low)])
    side = {"hips": (-88, 84, 0), "spine": (4, 0, 14), "chest": (6, 0, 16), "head": (-6, 0, 10), "arm.L": (-160, 8, 0), "fore.L": (-10, 0, 0), "arm.R": (-60, 0, 0), "fore.R": (-50, 0, 0), "thigh.L": (-40, 0, 0), "shin.L": (60, 0, 0), "thigh.R": (-16, 0, 0), "shin.R": (30, 0, 0), "foot.L": (30, 0, 0), "foot.R": (30, 0, 0), "at": (0, .55)}
    A.make("roll_over", [(0, merge(LIE_BACK, {"at": (0, .55)})), (.18, merge(add(LIE_BACK, {"chest": (6, 0, 20), "head": (10, 0, -20), "arm.R": (-60, 0, 0)}), {"at": (0, .55)})), (.55, side), (.95, merge(LIE_FRONT, {"hips": (-94, 180, 0), "at": (0, .55)})), (1.05, merge(LIE_FRONT, {"hips": (-94, 180, 0), "at": (0, .55)}))])
    A.make("rise", [(0, T), (.6, F), (1.3, U), (2.1, add(Z, {"spine": (24, 0, 0), "thigh.L": (-20, 0, 0), "shin.L": (26, 0, 0), "head": (16, 0, 0)})), (2.8, Z)])


def corpse_anims(A):
    sit = {"hips": (-24, 0, 0), "spine": (6, 3, 0), "chest": (10, 5, 0), "neck": (14, 0, 0), "head": (24, 14, 10), "thigh.L": (-64, -10, 0), "shin.L": (8, 0, 0), "foot.L": (14, 0, 24), "thigh.R": (-84, 12, 0), "shin.R": (46, 0, 0), "foot.R": (8, 0, -14),
           "arm.L": (10, -16, 0), "fore.L": (-14, 0, 0), "arm.R": (-14, 8, 0), "fore.R": (-34, 0, 22)}
    A.make("sit", [(0, sit), (1, sit)])
    A.make("lie", [(0, LIE_BACK), (1, LIE_BACK)])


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
    """Model z Meshy ma już pomalowaną twarz i ubranie, dochodzi tylko trochę kurzu od dołu."""
    dark = np.clip((.42 - c.max(-1)) / .12, 0, 1) * (pos[..., 2] > EYES - .12)  # włosy: brąz zamiast oliwki
    c *= 1 + dark[..., None] * np.array([.02, -.035, -.02], np.float32)
    c *= 1.16  # nocne oświetlenie w grze i tak je przyciemni
    grime(c, pos, 2, .35, .10)


def dead_look(seed, spots=()):
    def f(c, pos, nor):
        c *= 1.28
        grime(c, pos, seed, .5, .15)
        if spots:
            bleed(c, pos, seed, spots, .85)
    return f


def brother_anims(A):
    """Brat w wyrobisku: stoi zgarbiony przed ścianą mięsa, a zawołany odwraca samą głowę, dalej niż człowiek powinien."""
    B = {"hips": (1, 0, 0), "spine": (9, 3, 0), "chest": (10, 3, 0), "neck": (12, 0, 0), "head": (16, 6, 0), "arm.L": (3, -5, 0), "arm.R": (-2, 5, 0), "fore.L": (-10, 0, 0), "fore.R": (-16, 0, 0),
         "thigh.L": (-3, -4, 0), "thigh.R": (3, 4, 0), "shin.L": (6, 0, 0), "shin.R": (5, 0, 0), "foot.L": (-3, 0, 10), "foot.R": (-8, 0, -12)}
    sway = {"hips": (0, 1.2, 1), "spine": (1.5, 2, 1), "chest": (1.5, 1, 1.5), "neck": (1, 1, 1), "head": (2, 2, 2), "arm.L": (2, 1, 0), "arm.R": (2, 1, 0)}
    A.make("idle", alive(B, 6.0, sway, 17))
    T = add(B, {"spine": (-4, 0, 10), "chest": (-9, 0, 26), "neck": (-16, 0, 34), "head": (-20, -14, 62)})
    A.make("look_back", [(0, B), (.7, add(B, {"neck": (-6, 0, 0), "head": (-16, 0, 0)})), (.9, add(B, {"neck": (-6, 0, 2), "head": (-16, 0, 6)})), (2.6, T), (2.7, add(T, {"head": (0, 5, 4)})), (4.5, add(T, {"head": (3, 9, 3)}))])


CHARS = {
    "hero": dict(anims=hero_anims, height=1.82, armed=True, curl={".L": (1, .75, .85), ".R": (1.5, 1.0, 1.9)}, look=hero_look),
    "zombie": dict(anims=lambda A: zombie_anims(A, "reach"), limbs=True, height=1.80, curl={".L": (.6, .5, 1.0), ".R": (.4, 1.1, .7)},
                   look=dead_look(8, [(0, -.10, 1.60, .040), (.05, -.12, 1.32, .13), (-.24, .0, 1.12, .08)])),
    "zombie2": dict(anims=lambda A: zombie_anims(A, "slump"), limbs=True, height=1.78, curl={".L": (.4, 1.0, .6), ".R": (.7, .6, 1.2)}, look=dead_look(21, [(-.04, -.10, 1.36, .10)])),
    "zombie3": dict(anims=lambda A: zombie_anims(A, "waddle"), limbs=True, height=1.76, curl={".L": (.5, .7, .9), ".R": (.5, .9, .5)}, look=dead_look(33, [(.01, -.14, 1.40, .09)])),
    "zombie4": dict(scan="townsman", anims=lambda A: zombie_anims(A, "reach"), limbs=True, height=1.77, curl={".L": (.5, .9, .6), ".R": (.6, .7, 1.0)}, look=dead_look(6, [(.02, -.10, 1.44, .08)])),
    "zombie5": dict(scan="dockworker", anims=lambda A: zombie_anims(A, "waddle"), limbs=True, height=1.80, curl={".L": (.6, .6, .9), ".R": (.4, 1.0, .6)}, look=dead_look(5, [(.0, -.12, 1.46, .10)])),
    # doktor z jaskini pod basenem: utopiony, z podciętym gardłem
    "doctor": dict(anims=lambda A: zombie_anims(A, "reach"), limbs=True, height=1.80, curl={".L": (.4, .6, .5), ".R": (.7, .4, .8)}, look=dead_look(14, [(0, -.10, 1.50, .035)])),
    "brother": dict(anims=brother_anims, height=1.81, curl={".L": (.7, .9, .8), ".R": (.5, .8, .9)}, look=dead_look(12)),
    "dockworker": dict(anims=corpse_anims, height=1.80, curl={".L": (.6, .8, .8), ".R": (.5, .6, .7)}, look=dead_look(5)),
    "townsman": dict(anims=corpse_anims, height=1.77, curl={".L": (.6, .8, .8), ".R": (.5, .6, .7)}, look=dead_look(6)),
}
EYES = 1.69
FACE = -.155  # o tyle przed osią ciała są nadgarstki dłoni zasłaniających twarz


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


def dress(o, h):
    """Ustawia model w pozie spoczynkowej i pakuje jego teksturę razem z bronią i kikutami. Zwraca siatkę, broń, atlas i kikuty."""
    global EYES
    R, T = figure.rest_pose(h, o["curl"])
    skin = h.part()
    figure.posed(skin, h, R, T)
    low, top = skin.v[:, 2].min(), skin.v[:, 2].max()
    k = o["height"] / (top - low)
    skin.v = skin.v * k - [0, 0, low * k]
    skeleton(h, R, T, k, low * k)
    EYES = SKELETON["head"][1].z + .09
    atlas = figure.Atlas()
    atlas.add(skin, figure.ATLAS - 4)
    arms = {}
    if o.get("armed"):
        at, left = SKELETON["hand.R"][1], SKELETON["hand.L"][1]
        stock, tubes = figure.shotgun(at, h.bones)
        arms = {**figure.revolver(at, left, h.bones), "shotgun": stock, "shotgun_barrel": tubes, "pipe": figure.pipe(at, h.bones), "knife": figure.knife(at, h.bones), **figure.rifle(at, left, h.bones), "axe": figure.axe(at, h.bones), "bottle": figure.bottle(left, h.bones), "medicine": figure.medicine(left, h.bones), "antidote": figure.antidote(left, h.bones), "backpack": figure.backpack(skin, h.bones)[0], "torch": figure.torch(skin, h.bones), "molotov": figure.molotov(at, h.bones)}
        for n, part in arms.items():
            atlas.add(part, {"revolver": 40, "revolver_drum": 30, "revolver_brass": 20, "revolver_round": 24, "rifle_round": 24, "knife": 24, "pipe": 40, "axe": 44, "rifle": 62, "bottle": 34, "medicine": 38, "antidote": 30, "backpack": 112, "torch": 40, "molotov": 44}.get(n, 56))
    stumps = {}
    if o.get("limbs"):
        for s in (".L", ".R"):
            for n, a, t in (("arm", "fore", .52), ("thigh", "shin", .70)):
                p, q = SKELETON[n + s][1], SKELETON[a + s][1]
                at, d = p.lerp(q, t), (q - p).normalized()
                cap = figure.stump(at, d, body_radius(skin, at, d), h.bones.index(("upperarm01" if n == "arm" else "upperleg01") + s), len(h.bones))
                stumps[n + s] = (at, d, cap)
                atlas.add(cap, 44)
    atlas.pack()
    body = figure.finished(figure.mesh(skin, h, "body"))
    arms = {n: figure.mesh(p, h, n) for n, p in arms.items()}
    for n, bone in {"shotgun_barrel": "barrel", "revolver_drum": "drum", "revolver_brass": "drum", "revolver_round": "hand.L", "rifle_round": "hand.L", "bottle": "hand.L", "medicine": "hand.L", "antidote": "hand.L"}.items():
        if n in arms:
            arms[n].vertex_groups[0].name = bone
    return body, arms, atlas, {n: (at, d, figure.mesh(p, h, "stump_" + n.replace(".", "_"))) for n, (at, d, p) in stumps.items()}


def body_radius(skin, at, d):
    """Grubość ręki albo nogi razem z ubraniem w miejscu cięcia."""
    r = skin.v - np.array(at)
    flat = np.linalg.norm(r - np.outer(r @ np.array(d), np.array(d)), axis=1)
    near = flat[(np.abs(r @ np.array(d)) < .03) & (flat < .14)]
    return float(np.quantile(near, .5))


def lying(name, *parts, axes=(figure.AHEAD, figure.OVER), hand="hand.R", stands=None):
    """Zapisuje broń albo butelkę osobno, żeby mogła gdzieś leżeć, zanim bohater ją weźmie: pięść w środku układu, lufy w +Z gry, góra w +Y.

    stands: rzecz, która stoi tak, jak wisi na bohaterze, a jej środek dna był w tym miejscu."""
    at = Vector(np.array(SKELETON[hand][1]) + figure.PALM)
    turn = Matrix([-np.cross(*axes), -axes[0], axes[1]])
    if stands:
        at, turn = Vector(stands), Matrix.Rotation(math.pi, 3, "Z")
    bpy.ops.object.select_all(action="DESELECT")
    for ob in parts:
        ob.parent = None
        ob.modifiers.clear()
        ob.vertex_groups.clear()
        ob.matrix_world = Matrix.Identity(4)
        for v in ob.data.vertices:
            v.co = turn @ (v.co - at)
        ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", use_selection=True, export_image_format="NONE", export_yup=True, export_animations=False)


def main(only):
    os.makedirs(OUT, exist_ok=True)
    for name, o in CHARS.items():
        if only and name not in only:
            continue
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = FPS
        SKELETON.clear()
        body, arms, atlas, stumps = dress(o, Scan(o.get("scan", name)))
        path = os.path.join(OUT, name + ".png")
        figure.finish(atlas, body.data, o["look"], path)
        pieces = [body, *arms.values()]
        for n, (at, d, cap) in stumps.items():
            pieces += [figure.sever(body, at, d, n), cap]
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
        if arms:  # lufy dwururki łamią się na zawiasie, a bęben rewolweru odchyla się na bok i obraca
            fist = np.array(SKELETON["hand.R"][1]) + figure.PALM
            level = lambda f, u, s: fist + figure.LEVEL[0] * f + figure.LEVEL[1] * u + np.array([s, 0, 0])
            for n, p, at, d in (("barrel", "hand.R", fist + figure.STOCK[0] * figure.HINGE, figure.STOCK[0]), ("crane", "hand.R", level(*figure.CRANE), figure.LEVEL[0]), ("drum", "crane", level(*figure.DRUM), figure.LEVEL[0])):
                e = ad.edit_bones.new(n)
                e.head, e.tail = Vector(at), Vector(at + d * .2)
                e.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode="OBJECT")
        mat = bpy.data.materials.new(name)
        if mat.node_tree is None:
            mat.use_nodes = True
        nt = mat.node_tree
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(path)
        nt.links.new(tx.outputs[0], next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"])
        for ob in pieces:
            ob.data.materials.clear()
            ob.data.materials.append(mat)
            ob.parent = arm
            ob.modifiers.new("arm", "ARMATURE").object = arm
        o["anims"](Animator(arm))
        for t in arm.animation_data.nla_tracks:
            t.mute = False
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB", export_animation_mode="NLA_TRACKS",
                                  export_image_format="NONE", export_yup=True, export_force_sampling=True, export_optimize_animation_size=True)
        if arms:
            lying("shotgun", arms["shotgun"], arms["shotgun_barrel"], axes=figure.STOCK)
            for n in ("pipe", "rifle", "axe"):
                lying(n, arms[n], axes={"axe": figure.HEFT, "rifle": figure.STOCK}.get(n, (figure.AHEAD, figure.OVER)))
            lying("molotov", arms["molotov"], axes=(np.array([0, -1., 0]), np.array([0, 0, -1.])))
            lying("backpack", arms["backpack"], stands=(0, .246, 1.060))
            for n in ("bottle", "medicine", "antidote"):
                lying(n, arms[n], axes=(np.array([0, -1., 0]), np.array([0, 0, -1.])), hand="hand.L")
        print(name, "trójkąty:", len(body.data.polygons), "animacje:", len(arm.animation_data.nla_tracks), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
