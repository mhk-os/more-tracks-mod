# myoo-ignore: comments-in-file-header
"""Mesh helpers of the North Pole: tubes along a path (candy canes and striped pillars), gears, hanging lamps, a sagging
string of lights and lumpy icebergs. Sizes are in the layout's metres as given, the callers scale them with
Track.size."""
import numpy as np

from ..meshdata import MeshData

UP = np.array([0.0, 1.0, 0.0])


def prop_lamp_pool(ctx, item: dict | None, intensity: float = 2.6, reach: float = 12.0) -> None:
    """Bake a warm pool at the head of an installed candy-cane lamp, never at a rejected placement."""
    if item is None:
        return
    q = np.array(item["pos"], float)
    q[1] += ctx.props.sizes[item["prefab"]][1] * item["scale"] * 0.82
    # The bulb sits in an open shade, offset slightly towards the lane to keep its metal stem out of the light.
    yaw = np.radians(item["yaw"])
    q += np.array([np.sin(yaw), 0., np.cos(yaw)]) * 0.45
    ctx.layout.setdefault("bakedLights", []).append(
        {"pos": q.tolist(), "color": [1., 0.66, 0.3], "intensity": intensity, "range": reach})


def horizontal(v: np.ndarray) -> np.ndarray:
    v = np.array([v[0], 0.0, v[2]], float)
    return v / max(np.linalg.norm(v), 1e-9)


def tube(mesh: MeshData, slot: int, path, radius: float, side: np.ndarray, sides: int = 8, twist: float = 1.0,
         cap: bool = True) -> None:
    """A tube along the points of path (a curve in one plane), its rings square to the path. side is the plane's normal.
    The texture wraps once round it (u) and runs along it a circumference a tile (v), so diagonal stripes in the
    texture wind round it like those of a candy cane, twist times as fast."""
    path = [np.asarray(q, float) for q in path]
    side = np.asarray(side, float) / np.linalg.norm(side)
    rings = []
    along = 0.0
    circumference = 2 * np.pi * radius
    for k, q in enumerate(path):
        t = path[min(k + 1, len(path) - 1)] - path[max(k - 1, 0)]
        t = t / max(np.linalg.norm(t), 1e-9)
        b = np.cross(t, side)
        b /= max(np.linalg.norm(b), 1e-9)
        if k:
            along += float(np.linalg.norm(q - path[k - 1]))
        ring = []
        for j in range(sides + 1):
            a = 2 * np.pi * j / sides
            n = side * np.cos(a) + b * np.sin(a)
            ring.append(mesh.vertex(q + n * radius, n, (j / sides, along / circumference * twist)))
        rings.append(ring)
    for lo, hi in zip(rings[:-1], rings[1:]):
        for j in range(sides):
            mesh.quad(slot, lo[j], lo[j + 1], hi[j + 1], hi[j])
    if cap:
        end = path[-1]
        t = path[-1] - path[-2]
        t = t / max(np.linalg.norm(t), 1e-9)
        centre = mesh.vertex(end, t, (0.5, along / circumference * twist))
        for j in range(sides):
            mesh.tri(slot, rings[-1][j], rings[-1][j + 1], centre)


def cane(mesh: MeshData, slot: int, foot: np.ndarray, facing: np.ndarray, height: float, radius: float, hook: float) -> None:
    """A candy cane standing on foot, its hook curling over towards facing (horizontal), sunk a little into the
    ground."""
    facing = horizontal(facing)
    side = np.cross(facing, UP)
    top = foot + UP * (height - hook)
    path = [foot - UP * 0.5 * radius, foot + UP * (height - hook) * 0.5, top]
    centre = top + facing * hook
    for a in np.linspace(0.0, np.pi * 1.15, 10)[1:]:
        path.append(centre - facing * hook * np.cos(a) + UP * hook * np.sin(a))
    tube(mesh, slot, path, radius, side, sides=10, twist=1.0)


def pillar(mesh: MeshData, slot: int, foot: np.ndarray, height: float, radius: float, sides: int = 10) -> None:
    """A straight striped pillar from foot up."""
    tube(mesh, slot, [foot, foot + UP * height * 0.5, foot + UP * height], radius, np.array([1.0, 0.0, 0.0]), sides,
         twist=1.0, cap=False)


def gear(mesh: MeshData, slot: int, rim_slot: int, radius: float, thickness: float, teeth: int, axis: np.ndarray) -> None:
    """A gear wheel round the origin in the plane square to axis (one of x or z), with square teeth, a hub and holes
    hinted by its rim's material."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    a1 = UP
    a2 = np.cross(a1, axis)
    half = axis * thickness / 2
    steps = teeth * 4
    outline = []
    for k in range(steps):
        a = 2 * np.pi * k / steps
        r = radius if (k % 4) in (1, 2) else radius * 0.86
        outline.append((a1 * np.cos(a) + a2 * np.sin(a)) * r)
    for face, sign in ((half, 1.0), (-half, -1.0)):
        n = axis * sign
        c = mesh.vertex(face, n, (0.5, 0.5))
        ids = [mesh.vertex(q + face, n, (0.5 + float(q @ a1) / (2 * radius), 0.5 + float(q @ a2) / (2 * radius))) for q in outline]
        for k in range(steps):
            a, b = ids[k], ids[(k + 1) % steps]
            if sign > 0:
                mesh.tri(slot, c, b, a)
            else:
                mesh.tri(slot, c, a, b)
    for k in range(steps):
        p, q = outline[k], outline[(k + 1) % steps]
        mesh.flat_quad(rim_slot, (p + half, q + half, q - half, p - half), ((0, 0), (0.2, 0), (0.2, 0.2), (0, 0.2)))
    hub = radius * 0.22
    mesh.box(rim_slot, np.zeros(3), a1 * hub, a2 * hub, axis * (thickness / 2 + 0.3), uv_scale=hub)
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        spoke = (a1 * np.cos(a) + a2 * np.sin(a)) * radius * 0.5
        mesh.box(rim_slot, spoke, (a1 * np.cos(a) + a2 * np.sin(a)) * radius * 0.28, (a2 * np.cos(a) - a1 * np.sin(a)) * radius * 0.05,
                 axis * (thickness / 2 + 0.1), uv_scale=hub)


def lamp(mesh: MeshData, cable: int, shade: int, bulb: int, top: np.ndarray, drop: float, size: float) -> None:
    """A lamp hanging on a cable drop metres below top: a wide flat shade over a glowing bulb."""
    low = top - UP * drop
    mesh.box(cable, (top + low) / 2, np.array([0.06, 0, 0]) * size, UP * drop / 2, np.array([0, 0, 0.06]) * size, uv_scale=size)
    ring_top = [low + np.array([np.cos(a), 0.0, np.sin(a)]) * 0.35 * size for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    ring_low = [low + np.array([np.cos(a), 0.0, np.sin(a)]) * 1.3 * size - UP * 0.8 * size for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    for k in range(8):
        a, b, c, d = ring_top[k], ring_top[(k + 1) % 8], ring_low[(k + 1) % 8], ring_low[k]
        uvs = ((0, 0), (0.25, 0), (0.25, 1), (0, 1))
        mesh.flat_quad(shade, (a, d, c, b), uvs)
        mesh.flat_quad(shade, (a, b, c, d), uvs)
    centre = low - UP * 0.75 * size
    mesh.box(bulb, centre, np.array([0.45, 0, 0]) * size, UP * 0.35 * size, np.array([0, 0, 0.45]) * size, uv_scale=size)


def string_lights(mesh: MeshData, wire: int, bulbs: int, a: np.ndarray, b: np.ndarray, sag: float, size: float) -> None:
    """A wire sagging between a and b with coloured bulbs hanging from it, the bulbs drawn as small crossed cards of a
    strip texture of 4 colours (u picks a colour)."""
    pts = [a + (b - a) * t - UP * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, 9)]
    for p, q in zip(pts[:-1], pts[1:]):
        mesh.beam(wire, p, q, 0.05 * size, -0.025 * size, 0.05 * size, size, ends=False)
    length = float(np.linalg.norm(b - a))
    count = max(2, int(length / (1.6 * size)))
    for k in range(1, count):
        t = k / count
        p = a + (b - a) * t - UP * sag * 4 * t * (1 - t)
        u0 = (k % 4) / 4
        for yaw in (0.0, np.pi / 2):
            s = np.array([np.cos(yaw), 0.0, -np.sin(yaw)]) * 0.22 * size
            lo, hi = p - UP * 0.5 * size, p - UP * 0.05 * size
            mesh.flat_quad(bulbs, (lo - s, hi - s, hi + s, lo + s), ((u0, 0), (u0, 1), (u0 + 0.25, 1), (u0 + 0.25, 0)))
            mesh.flat_quad(bulbs, (lo + s, hi + s, hi - s, lo - s), ((u0 + 0.25, 0), (u0 + 0.25, 1), (u0, 1), (u0, 0)))


def iceberg(mesh: MeshData, slot: int, base: np.ndarray, radius: float, height: float, rng) -> list:
    """A chunky iceberg standing on base: a jagged ring of near-vertical cliffs, a sloping shoulder and a flat top,
    faceted. Returns its outline at the waterline (for wall collision)."""
    sides = int(rng.integers(7, 11))
    # One corner per sector keeps the walls in order and the cap over its base even on the smallest floes.
    angles = (np.arange(sides) + rng.uniform(-0.2, 0.2, sides)) * (2 * np.pi / sides)
    jag = rng.uniform(0.7, 1.15, sides)
    turn = rng.uniform(0, 2 * np.pi)
    levels = ((-1.0, 1.05), (0.0, 1.0), (0.55, rng.uniform(0.85, 0.95)), (0.85, rng.uniform(0.55, 0.7)), (1.0, rng.uniform(0.3, 0.45)))
    rings = []
    for t, share in levels:
        tilt = rng.uniform(-0.05, 0.05, sides)
        rings.append([base + np.array([np.cos(a + turn) * radius * j * share, (t + tilt[k] * (t > 0)) * height,
                                       np.sin(a + turn) * radius * j * share]) for k, (a, j) in enumerate(zip(angles, jag))])
    size = max(radius, 4.0)
    for lo, hi in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            a, b, c, d = lo[k], hi[k], hi[(k + 1) % sides], lo[(k + 1) % sides]
            if np.dot(np.cross(b - a, c - a), horizontal(a + d - 2 * base)) < 0:
                a, b, c, d = d, c, b, a
            mesh.flat_quad(slot, (a, b, c, d), ((0, a[1] / size), (0, b[1] / size), (1, c[1] / size), (1, d[1] / size)))
    top = rings[-1]
    centre = sum(top) / sides + UP * height * 0.04
    for k in range(sides):
        b, c = top[k], top[(k + 1) % sides]
        if np.cross(b - centre, c - centre)[1] < 0:
            b, c = c, b
        ids = [mesh.vertex(q, UP, (q[0] / size, q[2] / size)) for q in (centre, b, c)]
        mesh.tri(slot, *ids)
    return rings[1]


def wall_ring(wall: MeshData, outline: list, bottom: float, top: float) -> None:
    """Wall collision round an outline, seen from both sides."""
    up = UP
    for a, b in zip(outline, outline[1:] + outline[:1]):
        lo_a, lo_b = np.array([a[0], bottom, a[2]]), np.array([b[0], bottom, b[2]])
        wall.flat_quad(0, (lo_a, lo_a + up * (top - bottom), lo_b + up * (top - bottom), lo_b), ((0, 0),) * 4)
        wall.flat_quad(0, (lo_b, lo_b + up * (top - bottom), lo_a + up * (top - bottom), lo_a), ((0, 0),) * 4)
