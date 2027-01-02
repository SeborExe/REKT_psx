"""Cztery znaki z drogi do medalionu z kościoła: na grobach (world.py) i na pokrętłach kasetki (boards.py).

Znak rysuje się na ścianie f (kit.Face) wokół punktu (u, z), size to jego wysokość.
"""
import math

from kit import mesh

## Kolejność na pokrętle, taka sama jak Story.EMBLEMS.
KINDS = ("ryba", "klos", "kielich", "gwiazda")


def ring(cx, cz, rx, rz, turn=0.0, n=14):
    c, s = math.cos(turn), math.sin(turn)
    return [(cx + rx * math.cos(a) * c - rz * math.sin(a) * s, cz + rx * math.cos(a) * s + rz * math.sin(a) * c) for a in (2 * math.pi * k / n for k in range(n))]


def outline(kind):
    """Wielokąty wypukłe albo prawie wypukłe, każdy jako lista punktów w kwadracie od -0.5 do 0.5. Drugi zestaw to dziury, malowane kolorem tła."""
    if kind == "ryba":
        body = [(-.46 + .70 * k / 12, .21 * math.sin(math.pi * k / 12) ** .8) for k in range(13)] + [(.24 - .70 * k / 12, -.21 * math.sin(math.pi * k / 12) ** .8) for k in range(1, 12)]
        return [body, [(.17, 0), (.46, .22), (.38, 0), (.46, -.22)], [(-.12, .17), (.10, .30), (.08, .12)]], [ring(-.31, .055, .030, .030), [(-.20, .15), (-.17, .15), (-.15, 0), (-.17, -.15), (-.20, -.15), (-.18, 0)]]
    if kind == "klos":
        out = [[(-.016, -.50), (.016, -.50), (.012, .30), (-.012, .30)], ring(0, .33, .050, .095)]
        for k in range(5):
            z = -.08 + .092 * k
            for s in (-1, 1):
                out.append(ring(s * .085, z, .044, .088, -s * .55))
        for s in (-1, 1):
            out.append([(s * .012, -.42), (s * .20, -.22), (s * .26, -.12), (s * .10, -.24)])
        for x in (-.12, -.05, .05, .12):
            out.append([(x * .55 - .007, .36), (x * .55 + .007, .36), (x * 1.25 + .004, .50), (x * 1.25 - .004, .50)])
        return out, []
    if kind == "kielich":
        cup = [(-.25, .44), (.25, .44)] + [(.25 * math.cos(a), .20 + .24 * math.sin(a) * 1.0) for a in (-math.pi * k / 10 for k in range(11))]
        return [cup, [(-.035, 0), (.035, 0), (.045, -.32), (-.045, -.32)], ring(0, -.13, .085, .050), [(-.21, -.46), (.21, -.46), (.19, -.40), (.05, -.30), (-.05, -.30), (-.19, -.40)]], [[(-.20, .385), (.20, .385), (.20, .365), (-.20, .365)]]
    star = [((.48 if k % 2 == 0 else .19) * math.sin(math.pi * k / 5), (.48 if k % 2 == 0 else .19) * math.cos(math.pi * k / 5)) for k in range(10)]
    return [star], []


def emblem(f, u, z, size, kind, ink, back=None, o=.004):
    """flip: ściany N i W patrzą na widza z drugiej strony, więc u rośnie w lewo."""
    flip = -1 if f.side in "NW" else 1
    shapes, holes = outline(kind)
    for k, (group, mat) in enumerate(((shapes, ink), (holes, back))):
        for pts in group if mat else ():
            p = [f.p(u + flip * a * size, o + .0015 * k, z + b * size) for a, b in pts]
            n = len(p)
            c = f.p(u + flip * size * sum(q[0] for q in pts) / n, o + .0015 * k, z + size * sum(q[1] for q in pts) / n)
            mesh(p + [c], [(i, (i + 1) % n, n) for i in range(n)], mat, "znak")
