"""Jaskinia pod basenem jako bryła do gry: chodzi się po niej z oczu Marka, więc nie wystarczą obrazki.

Ta sama jaskinia co w road.py, tylko uproszczona, z kolorem skały, jej nierównościami i światłem lamp zapieczonymi w teksturach.
Zapisuje assets/models/jaskinia.glb (siatki "skała" i "niebo") i trzy obrazki:
jaskinia_kolor.png (w przezroczystości połysk), jaskinia_normalne.png (w układzie Blendera) i jaskinia_swiatlo.png (pierwiastek z natężenia przez LIGHT_TOP).
Uruchomienie: python tools/blender/cave_mesh.py [--mark] gdzie --mark to szybka próba w małej rozdzielczości.
"""
import math
import os
import sys

import bpy
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crypt_room
import houses
import kit
import render
import road

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "models")
LIGHT_TOP = 12.0   # najjaśniejsze miejsce, jakie mieści się w obrazku światła
TRIS = 26000       # z tylu trójkątów składa się sama skała
GLOOM = .10        # zimne lampy, które rozjaśniały ujęcia z góry, tu zostają tylko cieniem siebie
NIGHT = .30        # a noc nad studnią przygasa, bo z bliska wypaliłaby cembrowinę
HAZE = (.050, .064, .082)  # i słaby blask znikąd, ciemniejszy w zagłębieniach


def only(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    kit._mats.clear(); kit.FONT.clear(); kit.LIGHTS.clear()
    houses.rooms.ROOM[0] = "jaskinia_basen"
    road.jaskinia_basen()
    dim = [tuple(round(v, 3) for v in q["pos"]) for q in kit.LIGHTS if q.get("ukryte")]
    rock, sky, props = crypt_room.cave_rock(), [], []
    for o in list(bpy.data.objects):
        if o.type == "LIGHT":
            if tuple(round(v, 3) for v in o.location) in dim:
                o.data.energy *= GLOOM
            elif o.data.energy > 100:
                o.data.energy *= NIGHT
            continue
        if o.type != "MESH":
            continue
        box = [o.matrix_world @ v.co for v in o.data.vertices]
        z = [p.z for p in box]
        glowing = o.data.materials and o.data.materials[0].name.startswith("glow")
        if o.name.startswith("woda") or min(z) < -1.5 or glowing and max(z) < 3:  # woda i płomienie są w grze żywe
            bpy.data.objects.remove(o)
        elif glowing:
            sky.append(o)
        elif o.name.startswith(("strop", "ściany")):
            o.data.materials[0] = rock
            o["skała"] = 1
        else:
            props.append(o)
    return [o for o in bpy.data.objects if "skała" in o], props, sky


def simplify(shell):
    only(shell)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=.002)
    bpy.ops.mesh.quads_convert_to_tris()
    bpy.ops.object.mode_set(mode="OBJECT")
    m = o.modifiers.new("mniej", "DECIMATE")
    m.ratio = min(1.0, TRIS / len(o.data.polygons))
    bpy.ops.object.modifier_apply(modifier=m.name)
    return o


def tidy(me, label):
    """Wygładza podział na płaty: ścianka idzie za większością sąsiadów, a skrawki łączą się z największym płatem obok. Wynik: numer spójnego płata każdej ścianki."""
    at, near = {}, [[] for _ in label]
    for p in me.polygons:
        for e in p.edge_keys:
            at.setdefault(e, []).append(p.index)
    for fs in at.values():
        for f in fs:
            near[f] += [q for q in fs if q != f]
    for _ in range(12):
        now = list(label)
        for f, qs in enumerate(near):
            votes = [label[q] for q in qs]
            for v in votes:
                if votes.count(v) >= 2:
                    now[f] = v
        label = now
    while True:
        part, size, count = [-1] * len(label), [], 0
        for f in range(len(label)):
            if part[f] >= 0:
                continue
            stack, part[f], got = [f], count, 0
            while stack:
                q = stack.pop(); got += 1
                for r in near[q]:
                    if part[r] < 0 and label[r] == label[f]:
                        part[r] = count; stack.append(r)
            size.append(got); count += 1
        moved, best = 0, {}
        for f, qs in enumerate(near):
            if size[part[f]] < 60:
                for q in qs:
                    if size[part[q]] > size[part[f]] and size[part[q]] > size[best.get(part[f], part[f])]:
                        best[part[f]] = part[q]
        if not best:
            return part
        label = [best.get(q, q) for q in part]


def peel(o, patch=2.2):
    """Rozkłada skałę na duże, płaskie płaty: każdy patrzy mniej więcej w jedną stronę i ma najwyżej patch metrów. smart_project robiłby z nierównej skały tysiące skrawków."""
    me = o.data
    n = len(me.polygons)
    mid = np.empty(n * 3, np.float32); me.polygons.foreach_get("center", mid); mid = mid.reshape(-1, 3)
    d = .10
    way = np.stack([road.air(mid + e, False) - road.air(mid - e, False) for e in np.eye(3, dtype=np.float32) * d], 1)
    own = np.empty(n * 3, np.float32); me.polygons.foreach_get("normal", own); own = own.reshape(-1, 3)
    way = -way / np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6) + .35 * own  # wygładzona normalna z kształtu bez szumu
    axis = np.abs(way).argmax(1)
    side = axis * 2 + (way[np.arange(n), axis] > 0)
    cell = np.floor((mid + 40) / patch).astype(int)
    cell[np.arange(n), axis] = 0
    names = {}
    label = [names.setdefault((side[i], *cell[i]), len(names)) for i in range(n)]
    label = tidy(me, label)
    me.uv_layers.new(name="UVMap")
    flat = np.empty((len(me.loops), 2), np.float32)
    for p in me.polygons:  # zapas: zwykły rzut z boku
        u, v = [q for q in range(3) if q != axis[p.index]]
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co
            flat[i] = c[u], c[v]
    first = {}
    for p in me.polygons:
        for e in p.edge_keys:
            if first.setdefault(e, label[p.index]) != label[p.index]:
                first[e] = -1
    for e in me.edges:
        e.use_seam = first.get(e.key) == -1
    only([o])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)  # sam rzut rozciągałby strome miejsca w smugi
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    loops, bad = {}, 0
    for p in me.polygons:
        loops.setdefault(label[p.index], []).append(p.index)
    area = lambda q: abs((q[1, 0] - q[0, 0]) * (q[2, 1] - q[0, 1]) - (q[1, 1] - q[0, 1]) * (q[2, 0] - q[0, 0])) / 2
    for k, (name, faces) in enumerate(loops.items()):
        ids = np.array([list(me.polygons[f].loop_indices) for f in faces])
        real = np.array([me.polygons[f].area for f in faces])
        mine = np.array([area(uv[q]) for q in ids])
        ratio = np.sqrt(mine / np.maximum(real, 1e-9)); ratio /= max(np.median(ratio), 1e-9)
        if not np.isfinite(ratio).all() or np.percentile(ratio, 97) > 4 or np.percentile(ratio, 3) < .1 or np.ptp(uv[ids.ravel()], 0).max() / max(math.sqrt(mine.sum() / real.sum()), 1e-9) > 9:
            uv[ids.ravel()] = flat[ids.ravel()]; bad += 1
        else:
            uv[ids.ravel()] *= math.sqrt(real.sum() / mine.sum())
        uv[ids.ravel()] += (k * 60 - uv[ids.ravel()].min(0)[0], 0)  # daleko od siebie, a wyspy i tak ułoży pack_islands
    me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    print("płaty", len(loops), "w tym zwykłym rzutem", bad, flush=True)


def unwrap(o, angle):
    only([o])
    if not o.data.uv_layers:
        o.data.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0)
    bpy.ops.object.mode_set(mode="OBJECT")


def spread(o, bigger):
    """Wszystko w tej samej skali, tylko drobiazgi dostają bigger razy gęstszy obrazek."""
    me = o.data
    uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get("uv", uv); uv = uv.reshape(-1, 2)
    co = np.array([me.vertices[l.vertex_index].co for l in me.loops], np.float32)
    flag = np.zeros(len(me.polygons), np.int32); me.attributes["drobiazg"].data.foreach_get("value", flag)
    for p in me.polygons:
        a, b, c = p.loop_indices[0], p.loop_indices[1], p.loop_indices[2]
    # ile metrów ma jednostka uv w każdej części: smart_project liczy każdy obiekt osobno
    start = np.array([p.loop_start for p in me.polygons])
    real = np.linalg.norm(np.cross(co[start + 1] - co[start], co[start + 2] - co[start]), axis=1)
    e, f = uv[start + 1] - uv[start], uv[start + 2] - uv[start]
    flat = np.abs(e[:, 0] * f[:, 1] - e[:, 1] * f[:, 0])
    part = np.zeros(len(me.polygons), np.int32); me.attributes["czesc"].data.foreach_get("value", part)
    poly = np.repeat(np.arange(len(me.polygons)), [p.loop_total for p in me.polygons])
    for k in np.unique(part):
        q = part == k
        s = math.sqrt(real[q].sum() / max(flat[q].sum(), 1e-9)) * (bigger if flag[q][0] else 1.0)
        uv[q[poly]] *= s
    me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    only([o])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=.0016, rotate=True, scale=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def bake(o, kind, size, samples, **k):
    im = bpy.data.images.new(kind, size, size, float_buffer=True)
    im.colorspace_settings.name = "Non-Color"
    for m in {s.material for s in o.material_slots}:
        n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im
        m.node_tree.nodes.active = n
    s = bpy.context.scene
    s.cycles.samples = samples
    only([o])
    bpy.ops.object.bake(type=kind, margin=size // 128, margin_type="EXTEND", use_clear=True, **k)
    out = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(out)
    return out.reshape(size, size, 4)[::-1, :, :3]


def save(name, a):
    from PIL import Image
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, name), optimize=True)


def main():
    quick = "--mark" in sys.argv
    big, small = (512, 256) if quick else (2048, 1024)
    shell, props, sky = scene()
    rock = simplify(shell)
    peel(rock)
    for o in props:
        unwrap(o, 50)
    for i, o in enumerate([rock] + props):
        for name, v in (("czesc", i), ("drobiazg", int(i > 0))):
            o.data.attributes.new(name, "INT", "FACE").data.foreach_set("value", np.full(len(o.data.polygons), v, np.int32))
    only([rock] + props)
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    spread(o, 1.7)
    o.name = "skała"
    print("trójkąty", sum(len(p.vertices) - 2 for p in o.data.polygons), flush=True)
    s = render.setup(16)
    s.cycles.max_bounces, s.cycles.diffuse_bounces = 6, 4
    s.cycles.use_denoising = False
    s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    colour = bake(o, "DIFFUSE", big, 2, pass_filter={"COLOR"})
    gloss = bake(o, "ROUGHNESS", small, 2)[..., 0]
    normal = bake(o, "NORMAL", big, 2, normal_space="OBJECT")
    light = bake(o, "DIFFUSE", small, 8 if quick else 160, pass_filter={"DIRECT", "INDIRECT"})
    s.world.light_settings.distance = 1.4
    light = light + bake(o, "AO", small, 8 if quick else 48) ** 1.6 * np.array(HAZE, np.float32)
    gloss = np.kron(gloss, np.ones((big // small, big // small), np.float32))
    save("jaskinia_kolor.png", np.dstack([np.clip(colour, 0, 1) ** (1 / 2.2), 1 - gloss]))
    save("jaskinia_normalne.png", normal)
    save("jaskinia_swiatlo.png", np.sqrt(np.clip(light / LIGHT_TOP, 0, 1)))
    print("światło: średnio", light.mean((0, 1)), "99%", np.percentile(light, 99), "najwięcej", light.max(), flush=True)
    for q in [o] + sky:
        q.data.materials.clear()
    if sky:
        sky[0].name = "niebo"
    only([o] + sky)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "jaskinia.glb"), use_selection=True, export_materials="NONE", export_normals=True, export_apply=True, export_attributes=False)


main()
