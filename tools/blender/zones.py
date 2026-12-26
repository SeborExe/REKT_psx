"""Dzieli teren między kamery: każda dostaje miejsca, w których najlepiej widać bohatera."""
import math

import numpy as np
from mathutils import Vector

import kit
import world

STEP = 0.5


def spots():
    """Punkty, w których może stanąć gracz (z promieniem 0,3 m), na siatce co pół metra."""
    m, gx, gy, _, _ = world.walk_grid()
    free = m.copy()
    r = .3
    for c in world.COL:
        if c[0] == "r":
            free &= ~((gx > c[1] - r) & (gx < c[3] + r) & (gy > c[2] - r) & (gy < c[4] + r))
        else:
            free &= (gx - c[1]) ** 2 + (gy - c[2]) ** 2 > (c[3] + r) ** 2
    from scipy.ndimage import label
    lab, _ = label(free)
    keep = [lab[int((world.Y(py) - gy[0, 0]) / world.CELL + .5), int((world.X(px) - gx[0, 0]) / world.CELL + .5)] for px, py in world.STARTS]
    return np.isin(lab, [k for k in keep if k]), gx, gy


def trees():
    """Dwa drzewa przecięć: wszystko, co pełne, oraz liście. Trawa nie zasłania."""
    import bpy
    from mathutils.bvhtree import BVHTree
    parts = {0: ([], [], 0), 1: ([], [], 0)}
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.name.startswith(("grass", "wheat", "land")):
            continue
        me = ob.data
        if me.name in kit.ROUGH:
            v, faces, idx = kit.ROUGH[me.name]
            v = np.array([tuple(q) for q in v])
        else:
            v, faces, idx = np.empty(len(me.vertices) * 3, np.float32), [tuple(p.vertices) for p in me.polygons], None
            me.vertices.foreach_get("co", v)
        M = np.array(ob.matrix_world)
        v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        for kind in (0, 1):
            polys = [f for i, f in enumerate(faces) if (idx is not None and idx[i] == 1) == bool(kind)]
            if polys:
                vs, ps, n = parts[kind]
                vs.append(v)
                ps.extend(tuple(i + n for i in p) for p in polys)
                parts[kind] = (vs, ps, n + len(v))
    return [BVHTree.FromPolygons(np.concatenate(vs).tolist(), ps) for vs, ps, _ in parts.values()]


def sees(bvh, a, b):
    """Czy z a widać b; kilka liści po drodze nie przeszkadza."""
    d = b - a
    L = d.length
    d /= L
    if bvh[0].ray_cast(a, d, L)[0] is not None:
        return False
    t = 0.0
    for _ in range(4):
        hit = bvh[1].ray_cast(a + d * t, d, L - t)
        if hit[0] is None:
            return True
        t += hit[3] + .02
    return False


def assign():
    bvh = trees()
    free, gx, gy = spots()
    k = round(STEP / world.CELL)
    f = free[::k, ::k]
    xs, ys = gx[::k, ::k], gy[::k, ::k]
    names = [n for n in world.CAMERAS if n not in world.CUTS]
    score = np.zeros((len(names), *f.shape), np.float32)
    J, I = np.nonzero(f)
    P = np.stack([xs[J, I], ys[J, I]], 1)
    for n, name in enumerate(names):
        c = world.CAMERAS[name]
        p, t = Vector(c["pos"]), Vector(c["at"])
        q = (t - p).to_track_quat("-Z", "Y").to_matrix()
        R = np.array(q)
        foc = 1 / math.tan(math.radians(c["fov"]) / 2)

        def proj(z):
            v = (np.column_stack([P, np.full(len(P), z)]) - np.array(p)) @ R
            d = np.maximum(-v[:, 2], 1e-6)
            return v[:, 0] / d * foc / (4 / 3), v[:, 1] / d * foc, -v[:, 2]
        fx, fy, fd = proj(.05)
        hx, hy, hd = proj(1.75)
        ok = (fd > 1.5) & (hd > 1.5) & (np.abs(fx) < .97) & (np.abs(hx) < .97) & (fy > -1.08) & (hy < .97) & (hy > -.9)
        size = np.abs(hy - fy) * 120
        ok &= size > 20
        s = np.clip((size - 18) / 40, 0, 1) * np.clip((230 - size) / 90, .15, 1)
        s *= 1 - .45 * np.maximum(np.abs(fx), np.abs((fy + hy) / 2)) ** 2
        s *= np.where(fy < -.97, .6, 1)
        for i in np.nonzero(ok)[0]:
            a = sum(sees(bvh, p, Vector((*P[i], z))) for z in (1.6, 1.1))
            score[n, J[i], I[i]] = s[i] * (0, .4, 1)[a]
    for name, (x0, y0, x1, y1) in world.CLAIMS.items():
        score[names.index(name)][~((xs > world.X(x0)) & (xs < world.X(x1)) & (ys < world.Y(y0)) & (ys > world.Y(y1)))] = 0
    lab = np.where(score.max(0) > 0, score.argmax(0), -1)
    from scipy.ndimage import uniform_filter
    for _ in range(14):  # sąsiednie pola ciągną do tej samej kamery, żeby strefy były zwarte
        near = np.stack([uniform_filter((lab == n).astype(np.float32), 7) for n in range(len(names))])
        lab = np.where(score.max(0) > 0, (np.where(score > 0, score + near * 2.4, 0)).argmax(0), -1)
    from scipy.ndimage import binary_dilation, label
    for limit in (6, 12, 20):  # pojedyncze skrawki oddajemy sąsiadom
        for n in range(len(names)):
            comp, cnt = label(lab == n)
            for c in range(1, cnt + 1):
                m = comp == c
                if m.sum() < limit:
                    ring = binary_dilation(m) & ~m & (lab >= 0)
                    for o in sorted(set(lab[ring]), key=lambda o: -(lab[ring] == o).sum()):
                        if (score[o][m] > 0).mean() > .85:
                            lab[m & (score[o] > 0)] = o
                            break
    for name in world.CLAIMS:
        n = names.index(name)
        lab[score[n] > 0] = n
    return names, f, xs, ys, score, np.where(f, lab, -1)


def fill_cameras():
    """Wpisuje strefy do world.CAMERAS: "zone", gdzie kamera się włącza, i szersze "hold", gdzie zostaje."""
    from scipy.ndimage import binary_dilation, distance_transform_edt
    names, free, xs, ys, score, lab = assign()
    d, (j, i) = distance_transform_edt(lab < 0, return_indices=True)
    near = np.where(d <= 3, lab[j, i], -1)
    x0, y0 = xs[0, 0] - STEP / 2, ys[0, 0] - STEP / 2
    for n, name in enumerate(names):
        zone = near == n
        hold = binary_dilation(zone, iterations=2) & (near >= 0) & ~(free & (score[n] == 0) & ~zone)
        world.CAMERAS[name]["zone"] = world.runs(zone, x0, y0, STEP)
        world.CAMERAS[name]["hold"] = world.runs(hold, x0, y0, STEP)
    unused = [n for n in names if not world.CAMERAS[n]["zone"]]
    for n in unused:
        del world.CAMERAS[n]
    print("kamery: %d, bez stref (pominięte): %s, pola bez dobrego widoku: %d z %d" % (len(names) - len(unused), unused, (free & (lab < 0)).sum(), free.sum()), flush=True)
