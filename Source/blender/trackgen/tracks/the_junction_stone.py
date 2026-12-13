# myoo-ignore: comments-in-file-header
"""Broken island geometry, vault stones and the paired astrolabes at each crossing."""
from math import atan2, cos, degrees, pi, sin, tau

import numpy as np

from ..meshdata import MeshData

X, UP, Z = np.eye(3)
O = np.zeros(3)
WHITE = (1, 1, 1)
GOLD = (1, .62, .26)
ICE = (.61, .77, 1)
ROSE = (1, .42, .22)
VIOLET = (.71, .47, 1)
MINT = (.62, .81, .81)
ACID = (.69, 1, .075)
COLORS = (GOLD, VIOLET, ACID, VIOLET, MINT, VIOLET, ROSE, VIOLET)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))


def mesh(name: str, *slots: str) -> MeshData:
    return MeshData(name, [f"JX_{s}" for s in slots])


def yaw(forward: np.ndarray) -> float:
    return degrees(atan2(forward[0], forward[2]))


def pool(ctx, pos, color, intensity: float = 4, reach: float = 16) -> None:
    """Static point source just outside the luminous stone or lamp housing."""
    ctx.layout.setdefault("bakedLights", []).append({"pos": pos.tolist(), "color": list(color),
                                                   "intensity": intensity, "range": reach})


def foot(ctx, pos, radius: float, height: float = 9) -> None:
    """Solid sides of a column or outcrop rising out of an open driving area."""
    wall = MeshData("Pedestal", ["COL"])
    rays = [X * cos(a) + Z * sin(a) for a in np.linspace(0, tau, 9)]
    for a, b in zip(rays, rays[1:]):
        p, q = (pos + v * radius for v in (a, b))
        wall.flat_quad(0, (p - UP * 3, p + UP * height, q + UP * height, q - UP * 3), UV)
    ctx.walls.append(wall)


def polygon(m: MeshData, slot: int, points, want, tile: float = 10, col=WHITE, uv=None) -> None:
    """Flat-shaded convex face. Project onto its strongest plane for the stonework."""
    pts = np.asarray(points)
    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    n /= np.linalg.norm(n)
    flip = np.dot(n, want) < 0
    if flip:
        n = -n
    if uv is None:
        uv = np.delete(pts, np.argmax(abs(n)), axis=1) / tile
    ids = [m.vertex(p, n, t, col=col) for p, t in zip(pts, uv)]
    if flip:
        ids.reverse()
    for i in range(2, len(ids)):
        m.tri(slot, ids[0], ids[i - 1], ids[i])


def turn(m: MeshData, slot: int, c, axis, profile, sides: int = 8, col=WHITE, tile: float = 8) -> None:
    """Turn an ordered (height, radius) profile about a unit axis, closing its ends."""
    u = np.cross(axis, X if abs(axis[0]) < .8 else UP)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    angles = np.arange(sides) * tau / sides
    rays = np.outer(np.cos(angles), u) + np.outer(np.sin(angles), v)
    prev = None
    for y, r in profile:
        ring = c + rays * r + axis * y
        if prev is None:
            polygon(m, slot, ring, -axis, tile, col)
        else:
            for i in range(sides):
                j = (i + 1) % sides
                norm = (rays[i] + rays[j]) * ((y - old_y) / 2) + axis * (old_r - r)
                polygon(m, slot, (prev[i], prev[j], ring[j], ring[i]), norm, tile, col)
        prev, old_y, old_r = ring, y, r
    polygon(m, slot, ring, axis, tile, col)


def arc(m: MeshData, slot: int, c, right, up, r: float, thickness: float, depth: float,
        start: float = 0, end: float = tau, steps: int = 16, col=WHITE) -> None:
    """A band of arch stones, with two radial end caps on a broken arch."""
    f = np.cross(right, up)
    rays = [cos(a) * right + sin(a) * up for a in np.linspace(start, end, steps + 1)]
    for i, (a, b) in enumerate(zip(rays, rays[1:])):
        ia, ib, oa, ob = [c + d * radius for radius in (r, r + thickness) for d in (a, b)]
        half = f * (depth / 2)
        for h in (half, -half):
            polygon(m, slot, [ia + h, oa + h, ob + h, ib + h], h, col=col)
        for p, q, n in ((ia, ib, -a), (oa, ob, a)):
            polygon(m, slot, [p - half, q - half, q + half, p + half], n, col=col)
        if end - start < tau:
            if i == 0:
                polygon(m, slot, [ia - half, oa - half, oa + half, ia + half], a - b, col=col)
            if i == steps - 1:
                polygon(m, slot, [ib - half, ob - half, ob + half, ib + half], b - a, col=col)


def isle(m: MeshData, rng: np.random.Generator, c, radius: float, depth: float, *,
         along: float = 1, slot: int = 0, cap: int = 0, tint=WHITE, sides: int = 8) -> None:
    """A broken piece of earth with a flat crown, ragged lip and sheared underside."""
    a = (np.arange(sides) + rng.random()) * tau / sides
    rr = rng.uniform(.86, 1.12, sides) * radius
    rim = c + np.outer(rr * np.cos(a), X) + np.outer(rr * np.sin(a) * along, Z)
    shoulder = c + (rim - c) * 1.09 - np.outer(rng.uniform(.09, .29, sides) * depth, UP)
    keel = c + (rim - c) * .63 - np.outer(rng.uniform(.49, .76, sides) * depth, UP) + X * (.14 * radius)
    tip = c - UP * depth + radius * (X * .27 - Z * .08)
    for i in range(sides):
        j = i - 1
        polygon(m, cap, [c, rim[i], rim[j]], UP, 15, tint)
        for top, bottom, shade in ((rim, shoulder, 1), (shoulder, keel, .79)):
            col = np.array(tint) * shade * rng.uniform(.82, 1)
            n = rim[i] + rim[j] - 2 * c
            polygon(m, slot, [top[i], top[j], bottom[j]], n, 18, col)
            polygon(m, slot, [bottom[j], bottom[i], top[i]], n, 18, col)
        polygon(m, slot, [keel[i], keel[j], tip], -UP, 18, np.array(tint) * .6)


def sky(radius: float) -> MeshData:
    """A full sphere. The racers can see the underside of the universe through the cracks."""
    m = mesh("Sky", "Sky")
    for k in range(64):
        last = None
        for i in range(25):
            a = pi * (i / 24 - .5)
            ids = []
            for j in (k, k + 1):
                b = j * tau / 64
                ray = cos(a) * (sin(b) * X + cos(b) * Z) + sin(a) * UP
                ids.append(m.vertex(ray * radius, -ray, (j / 64, i / 24)))
            if last:
                if i > 1:
                    m.tri(0, last[0], ids[1], last[1])
                if i < 24:
                    m.tri(0, last[0], ids[0], ids[1])
            last = ids
    return m


def _gate(ctx, name: str, centre, f, color) -> None:
    r = np.cross(UP, f)
    ring = mesh("Astrolabe" + name, "Brass", "Lamp", "Basalt")
    arc(ring, 0, centre, r, UP, 22.5, 6, 6, steps=32)
    arc(ring, 1, centre, r, UP, 22, 1.6, 6.5, steps=32, col=color)
    # The outer teeth are detached stone segments pinned to the brass wheel.
    for i in range(12):
        a = i * tau / 12
        out = r * cos(a) + UP * sin(a)
        arc(ring, 2, centre, r, UP, 28, 4 if i % 3 else 7, 7, a - .19, a + .19, 2)
        turn(ring, 1, centre + out * 26, f, ((-4.1, 1.15), (-3.1, 2.1), (3.1, 2.1), (4.1, 1.15)), 6, color)
    for side in (-1, 1):
        foot = centre + r * (side * 27) - UP * 11
        turn(ring, 2, foot, UP, ((-15, .7), (-5, 10), (2, 8), (9, 5)), 6)
        turn(ring, 1, foot, UP, ((-4, 10), (-2.5, 9.5)), 6, color)
        pool(ctx, centre + r * (side * 16) - f * 5 - UP * 3, color, 5, 17)
    window = mesh("PortalWindow" + name, "Window" + name)
    halo = mesh("PortalFilm" + name, "Prism")
    rays = [r * cos(a) + UP * sin(a) for a in np.linspace(0, tau, 49)]
    ring_uv = [(.5 + .5 * np.dot(ray, r), .5 + .5 * ray[1]) for ray in rays[:-1]]
    polygon(window, 0, [centre + ray * 24 for ray in rays[:-1]], -f, uv=ring_uv)
    for j, (a, b) in enumerate(zip(rays, rays[1:])):
        u, v = j / 12, (j + 1) / 12
        polygon(halo, 0, [centre - f * .09 + d * k for d, k in ((a, 18), (a, 23), (b, 23), (b, 18))],
                -f, uv=((u, 0), (u, 1), (v, 1), (v, 0)), col=color)
    ctx.details.extend([ring, window, halo])
    ctx.layout.setdefault("sounds", []).append({"clip": "jx_portal.ogg", "pos": centre.tolist(),
                                                "volume": .76, "full": 9, "fade": 67})


def portals(ctx, gates: tuple) -> None:
    """Opposite triggers at the two mouths. Only the spline and legacy deck cross the middle."""
    ctx.models["jx_sky"] = [sky(ctx.world.track.sky_radius)]
    ctx.layout["noShadow"] = ["PortalWindow", "PortalFilm", "Mist", "Current", "Scarp", "Outcrops"]
    zones = ctx.layout.setdefault("zones", [])
    for i, (entry, destination) in enumerate(gates):
        a, b = [np.array([x, y + 9., z]) for x, z, y in (entry, destination)]
        for n, (c, target) in enumerate(((a, b), (b, a))):
            name = chr(65 + i * 2 + n)
            f = (target - c) / np.linalg.norm(target - c)
            _gate(ctx, name, c, f, COLORS[i])
            zone = {"kind": "Portal", "centre": c.tolist(), "yaw": yaw(f), "size": [40, 42, 16],
                    "exit": target.tolist(), "exitYaw": yaw(f), "window": "JX_Window" + name}
            if not n:
                size = abs(b - a) * .8 + abs(f) * .8 + abs(np.cross(UP, f)) * 29.12 + UP
                zone["legacyDeck"] = {"centre": ((a + b) / 2 - UP * 9).tolist(), "size": size.tolist(),
                                      "material": "JX_Slab"}
            zones.append(zone)
