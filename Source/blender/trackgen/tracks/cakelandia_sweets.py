# myoo-ignore: comments-in-file-header
"""Sugar work, in layout metres. Small sweets share a vanilla grain and their colour comes from the mould."""
from math import cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
CREAM = (1, 0.9, 0.67)
BERRY = (0.96, 0.036, 0.105)
JAM = (0.49, 0.018, 0.072)
PINK = (1, 0.27, 0.48)
MINT = (0.08, 0.88, 0.72)
GRAPE = (0.54, 0.14, 0.78)
HONEY = (1, 0.57, 0.053)
COCOA = (0.16, 0.044, 0.033)
GINGER = (0.77, 0.28, 0.063)
PALETTE = (BERRY, MINT, HONEY, GRAPE, PINK)


def unit(v):
    return v / np.linalg.norm(v)


def wheel(axis, n: int, spoke=None) -> np.ndarray:
    if spoke is None:
        spoke = unit(np.cross(axis, Y if abs(axis[1]) < 0.9 else Z))
    a = (np.arange(n + 1) * (tau / n))[:, None]
    return np.cos(a) * spoke + np.sin(a) * np.cross(axis, spoke)


def strip(m, slot, lo, hi) -> None:
    for i in range(len(lo) - 1):
        m.quad(slot, lo[i], lo[i + 1], hi[i + 1], hi[i])


def disk(m, slot, c, normal, ring, col, reverse=False) -> None:
    mid = m.vertex(c, normal, (0.5, 0.5), col=col)
    rim = [m.vertex(c + q, normal, (0.5 + 0.5 * cos(i * tau / len(ring)), 0.5 + 0.5 * sin(i * tau / len(ring))), col=col)
           for i, q in enumerate(ring)]
    for i, p in enumerate(rim):
        m.tri(slot, mid, *([p, rim[i - 1]] if reverse else [rim[i - 1], p]))


def stick(m, a, b, radius, col=CREAM, n=8, mat="Sugar", top=None) -> None:
    """A tapered wafer, candle or icing rod, capped at both ends."""
    length = np.linalg.norm(b - a)
    axis = (b - a) / length
    top = radius if top is None else top
    ring = wheel(axis, n)
    slot = m.slot("CK_" + mat)
    normals = ring + axis * ((radius - top) / length)
    ends = []
    for p, r, v in ((a, radius, 0), (b, top, length / (tau * radius))):
        ends.append([m.vertex(p + ray * r, normal, (i / n, v), col=col)
                     for i, (ray, normal) in enumerate(zip(ring, normals))])
    strip(m, slot, *ends)
    disk(m, slot, a, -axis, ring[:-1] * radius, col, True)
    disk(m, slot, b, axis, ring[:-1] * top, col)


def pipe(m, path, normal, radius, col, mat="Sugar", n=6) -> None:
    """Continuous piped icing. The cross-section follows the tangent in the drawing plane."""
    slot = m.slot("CK_" + mat)
    distance = 0
    for k, p in enumerate(path):
        axis = unit(path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)])
        ring = wheel(axis, n, normal)
        if k:
            distance += np.linalg.norm(p - path[k - 1])
        row = [m.vertex(p + r * radius, r, (i / n, distance / (tau * radius)), col=col) for i, r in enumerate(ring)]
        if k:
            strip(m, slot, prev, row)
        if k == 0 or k == len(path) - 1:
            disk(m, slot, p, -axis if not k else axis, ring[:-1] * radius, col, not k)
        prev = row


def bean(m, c, size, col, n=7, mat="Sugar", axis=Y) -> None:
    """Three rings and two poles, optionally stretched along any axis."""
    slot = m.slot("CK_" + mat)
    radius, height = size
    ring = wheel(axis, n)[:-1]
    lo = m.vertex(c - axis * height, -axis, col=col)
    hi = m.vertex(c + axis * height, axis, col=col)
    for k, angle in enumerate((-0.81, 0, 0.81)):
        row = [m.vertex(c + height * sin(angle) * axis + radius * cos(angle) * v,
                        unit(v * (height * cos(angle)) + axis * (radius * sin(angle))), col=col) for v in ring]
        if k:
            strip(m, slot, prev + prev[:1], row + row[:1])
        if k != 1:
            for i, p in enumerate(row):
                if k:
                    m.tri(slot, hi, row[i - 1], p)
                else:
                    m.tri(slot, lo, p, row[i - 1])
        prev = row


def pop(m, foot, front, h, col) -> None:
    """A boiled sweet twisted into a pinwheel on both faces, with a round candy edge."""
    r = h * 0.215
    centre = foot + Y * (h - r)
    stick(m, foot - Y, centre, 0.049 * h, CREAM, 5, top=0.032 * h)
    # A thin, rounded candy coin. Planar UVs keep the swirl continuous across all the fan triangles.
    rays = wheel(front, 12, Y)[:-1]
    slot = m.slot("CK_Sugar")
    rows = []
    for side in (-1, 1):
        p = centre + front * side * r * 0.19
        rows.append([m.vertex(p + ray * r, ray, col=col) for ray in rays])
        disk(m, m.slot("CK_Swirl"), p, front * side, rays * r, np.array(col) * 0.67 + 0.33, side < 0)
    strip(m, slot, rows[0] + rows[0][:1], rows[1] + rows[1][:1])


def candle(m, foot, h, r) -> None:
    stick(m, foot, foot + Y * h, r, (1, 1, 1), 12, "Stripe")
    stick(m, foot + Y * (h - 0.5 * r), foot + Y * (h + 0.06 * r), 1.04 * r)
    stick(m, foot + Y * h, foot + Y * (h + r), r * 0.16, COCOA, 5)
    bean(m, foot + Y * (h + r * 1.82), (0.82 * r, 1.6 * r), HONEY, 9, "Lamp")
    stick(m, foot + Y * (h + 2.14 * r), foot + Y * (h + 4 * r) + 0.52 * r * X, 0.75 * r, HONEY, 8, "Lamp", 0.04 * r)


def ginger(m, foot, face, height, bow) -> None:
    """A smiling biscuit baker waving both arms, with piped cuffs and a bow tie."""
    right = np.cross(Y, face)
    s = height / 10

    def pos(x, y, z=0):
        return foot + s * (x * right + y * Y + z * face)

    bean(m, pos(0, 4), (1.66 * s, 2.5 * s), GINGER, 10)
    bean(m, pos(0, 7.72), (2.31 * s, 1.3 * s), GINGER, 14, axis=face)
    for side in (-1, 1):
        for a, b in ((pos(side * 0.83, 4.65), pos(side * 3.63, 6.14)),
                     (pos(side * 0.64, 2.8), pos(side * 1.87, 0.75))):
            stick(m, a, b, 0.94 * s, GINGER, 7)
            bean(m, b, (0.94 * s, 0.94 * s), GINGER)
            stick(m, a * 0.27 + b * 0.73, a * 0.2 + b * 0.8, 1.01 * s, CREAM, 7)
        bean(m, pos(side * 0.7, 8.19, 1.18), (0.265 * s, 0.4 * s), COCOA)
        bean(m, pos(side * 1.45, 7.43, 0.95), (0.34 * s, 0.18 * s), PINK, axis=face)
        stick(m, pos(0, 5.79, 1.37), pos(1.11 * side, 5.79, 1.37), 0.18 * s, bow, 7, top=0.61 * s)
    for y, col in ((5.79, HONEY), (4.38, BERRY), (3.17, MINT)):
        bean(m, pos(0, y, 1.56), (0.38 * s, 0.38 * s), col)
    pipe(m, [pos(t, 6.89 + 0.42 * t * t, 1.22 - 0.113 * t * t) for t in np.linspace(-1.1, 1.1, 8)], face, 0.14 * s, COCOA)
    pipe(m, [pos(1.6 * cos(t), 7.72 + 1.6 * sin(t), 0.92) for t in np.linspace(0.06, pi - 0.06, 12)], face, 0.13 * s, CREAM)


def strawberry(m, p, r) -> None:
    """Point end down, with raised seeds and a crown of seven curled leaves."""
    c = p + Y * (1.09 * r)
    bean(m, c, (r, 1.26 * r), BERRY, 18)
    for j in range(7):
        a = j * tau / 7
        leaf = X * cos(a) + Z * sin(a)
        bean(m, c + (Y * 1.12 + leaf * 0.34) * r, (r * 0.19, r * 0.53), (0.21, 0.64, 0.055), 6, axis=unit(leaf - Y * 0.43))
    for i, y in enumerate((-0.64, -0.25, 0.12, 0.49)):
        for v in wheel(Y, 10, X if i % 2 else Z)[:-1]:
            q = c + r * (Y * (1.26 * y) + v * (1 - 0.435 * abs(y)))
            bean(m, q, (r * 0.056, r * 0.092), HONEY, 4)


def cake(m, foot, r, h, glaze) -> None:
    """Torte section with raspberry filling and a fluted glaze hanging in uneven scallops."""
    n = 48
    stick(m, foot, foot + h * Y, r, (1, 1, 1), 24, "Crumb")
    for pos, depth, colour in ((0.34, 0.15, CREAM), (0.5, 0.07, JAM), (0.73, 0.05, CREAM)):
        stick(m, foot + Y * (h * pos), foot + Y * (h * (pos + depth)), r * 1.014, colour, 24)
    c = foot + h * Y
    rays = wheel(Y, n)
    slot = m.slot("CK_Sugar")
    for k, (rho, y, tilt) in enumerate(((0.975, -0.12, -0.5), (1.026, -0.1, 0), (1.026, 0, 0.35), (0.966, 0.064, 3))):
        row = []
        for i, ray in enumerate(rays):
            drip = (0.08 + 0.064 * cos(3 * tau * i / n)) * (1 + sin(12 * tau * i / n)) if k < 2 else 0
            q = c + ray * (r * rho) + Y * h * (y - drip)
            row.append(m.vertex(q, unit(ray + Y * tilt), col=glaze))
        if k:
            strip(m, slot, prev, row)
        prev = row
    disk(m, slot, c + Y * 0.064 * h, Y, rays[:-1] * (0.966 * r), glaze)
    for i, ray in enumerate(rays[:-1:4]):
        bean(m, c + Y * 0.072 * h + ray * (0.82 * r), (0.103 * r, 0.13 * r), CREAM if i % 3 else BERRY)


def cupcake(m, foot, h, colour) -> None:
    stick(m, foot - Y, foot + 0.43 * h * Y, h * 0.28, colour, 10, top=h * 0.4)
    for j, (y, r) in enumerate(((0.45, 0.42), (0.6, 0.33), (0.74, 0.25))):
        bean(m, foot + Y * h * y, (h * r, 0.176 * h), CREAM if j != 1 else PINK, 10)
    bean(m, foot + Y * (0.94 * h), (0.116 * h, 0.116 * h), BERRY)
    stick(m, foot + Y * h, foot + h * (1.18 * Y + 0.075 * Z), 0.019 * h, COCOA, 5)


def ring_bun(m: MeshData, c, r, face, icing) -> None:
    """Ring doughnut, chocolate below and fondant above the seam."""
    slot = m.slot("CK_Sugar")
    rays = wheel(face, 14)
    for k in range(9):
        a = tau * k / 8
        row = []
        for ray in rays:
            n = ray * cos(a) + face * sin(a)
            q = c + r * (0.68 * ray + 0.32 * n)
            row.append(m.vertex(q, n, col=icing if k <= 4 else GINGER))
        if k:
            strip(m, slot, prev, row)
        prev = row
