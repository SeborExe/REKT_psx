"""Nagrania ruchu z CMU Graphics Lab Motion Capture Database, przełożone na kości gry.

Bierze je z paczki npm ara3d (MIT), w której są już pocięte na pętle. Paczka pobiera się raz do tools/cache/.
Dane CMU wolno używać także komercyjnie, autorzy proszą tylko o podpis (jest w README).
"""
import base64
import io
import json
import os
import re
import tarfile

import numpy as np

import human

URL = "https://registry.npmjs.org/ara3d/-/ara3d-0.34.0.tgz"
SHA512 = "yIatgg9PXUxPFhTkxszIYEMRnjq+paj7ed5Ukk9CqDDIeD19h9bkhgWrfUbwZ/YhIQAa0eYFBDB6HKIIHBeVRw=="
CLIPS = ("walk", "walk_slouch", "run")
AXES = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)  # Y w górę, przodem do +Z -> Z w górę, przodem do -Y
BONES = {"hips": "Hips", "spine": "Spine1", "chest": "Spine2", "neck": "Neck", "head": "Head"}
for _s, _side in ((".L", "Left"), (".R", "Right")):
    BONES.update({"arm" + _s: _side + "Arm", "fore" + _s: _side + "ForeArm", "hand" + _s: _side + "Hand",
                  "thigh" + _s: _side + "UpLeg", "shin" + _s: _side + "Leg", "foot" + _s: _side + "Foot"})


def fetch():
    """Wycina z kodu paczki same dane trzech nagrań i zapisuje je jako JSON."""
    path = os.path.join(human.CACHE, "mocap.json")
    if os.path.exists(path):
        return json.load(open(path))
    with tarfile.open(fileobj=io.BytesIO(human.download(URL, SHA512))) as t:
        code = t.extractfile("package/dist/index.js").read().decode()
    out = {}
    for name in CLIPS:
        for m in re.finditer(r"\b%s:\{duration:" % name, code):
            depth, end, quoted = 0, m.end() - 10, False
            while True:  # obiekt kończy się na klamrze domykającej, licząc poza napisami
                ch = code[end]
                if ch == "`":
                    quoted = not quoted
                elif not quoted:
                    depth += (ch == "{") - (ch == "}")
                end += 1
                if depth == 0:
                    break
            text = code[code.index("{", m.start()):end]
            if "rot:`" not in text:
                continue
            bits = re.split(r"(`[^`]*`)", text)
            for i, b in enumerate(bits):
                if b.startswith("`"):
                    bits[i] = json.dumps(b[1:-1])
                else:
                    b = re.sub(r"([{,])(\w+):", r'\1"\2":', b).replace("!0", "true").replace("!1", "false")
                    bits[i] = re.sub(r"(?<![\d.])(-?)\.(\d)", r"\g<1>0.\2", b)
            out[name] = json.loads("".join(bits))
            break
    if len(out) < len(CLIPS):
        raise SystemExit("ara3d: nie znalazłem nagrań")
    os.makedirs(human.CACHE, exist_ok=True)
    json.dump(out, open(path, "w"))
    return out


def _matrix(q):
    x, y, z, w = (q[..., i] for i in range(4))
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w),
                     2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w),
                     2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(*q.shape[:-1], 3, 3)


def _swing(a, b):
    """Najkrótszy obrót kierunku a na b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a.dot(b)
    k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + k + k @ k / (1 + c)


def clip(name, skeleton):
    """Zwraca (obroty {kość: (n,3,3)} względem pozy spoczynkowej w osiach świata, położenie bioder (n,3) w metrach, długość cyklu, krok w metrach).

    skeleton: {kość: (rodzic, początek, koniec)}. Ostatnia klatka pętli równa się pierwszej.
    """
    d = fetch()[name]
    n, order = d["frames"], d["bones"]
    q = np.frombuffer(base64.b64decode(d["rot"]), "<i2").reshape(n, len(order), 4) / 32767
    G = _matrix(q / np.linalg.norm(q, axis=-1, keepdims=True))
    out = {}
    for bone, src in BONES.items():
        r = G[:, order.index(src)]
        if src in d["bias"]:
            r = r @ _matrix(np.array(d["bias"][src], float))
        r = AXES @ r @ AXES.T
        if src in d["dir"]:
            _, a, b = skeleton[bone]
            r = r @ _swing(np.array(b - a, float), AXES @ np.array(d["dir"][src], float))
        out[bone] = r
    leg = np.linalg.norm(np.array(skeleton["thigh.L"][2] - skeleton["thigh.L"][1])) + np.linalg.norm(np.array(skeleton["shin.L"][2] - skeleton["shin.L"][1]))
    hips = np.frombuffer(base64.b64decode(d["hips"]), "<i2").reshape(n, 3) / 1e4 @ AXES.T * leg
    return out, hips, d["duration"], d["travel"][2] * leg
