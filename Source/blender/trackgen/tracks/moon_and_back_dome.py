# myoo-ignore: comments-in-file-header
"""The Lunar Gateway of To Moon and Back: the dome over the Moon, the portal rings in its wall and the low gravity
inside it.

The dome is a closed hemisphere of 2 shells. The inner one faces inwards and shows the starry sky of space, the outer
one faces the city as a dark metal arcology with rows of lit windows. Where the road passes the wall, a ring stands
in it with a glowing film across its opening, and both shells have a round hole there, its edge hidden inside the
ring's tube. Nothing else opens the dome, so from inside the city shows through the rings only.

Sizes here are in the layout's metres (the dome is a building, not a prop, so they are not times Track.size).
"""
import numpy as np

from ..meshdata import MeshData

RING_RADIUS = 27.0   # radius of the ring's tube centre line
RING_TUBE = 5.0      # radius of its tube
RING_UP = 9.0        # height of the ring's centre above the road
HOLE = 24.0          # radius of the holes in the shells, inside the tube
FILM = 24.5          # radius of the glowing film, its edge inside the tube
WALL_TOP = 30.0      # top of the wall collision round the dome's foot
BELOW = -1.2         # lowest elevation of the shells (degrees), under the ground at the wall's foot
GRAVITY_STRIPS = 12  # boxes through the dome's centre at even turns, together covering the whole floor
STRIP_WIDTH = 110.0


def build(ctx) -> None:
    t = ctx.world.track
    rings = [_ring_frame(ctx, angle) for angle in (t.RING_A, t.RING_B)]
    ctx.details.append(_shell(t, "MoonDomeInner", t.DOME_R, inward=True, rings=rings))
    ctx.details.append(_shell(t, "MoonDomeOuter", t.DOME_R + t.DOME_SHELL, inward=False, rings=rings))
    for name, frame in zip("AB", rings):
        ctx.details.append(_ring(t, f"PortalRing{name}", frame))
        ctx.details.append(_film(t, f"PortalFilm{name}", frame))
    ctx.walls.append(_wall(t, rings))
    _layout(ctx, rings)


class _Frame:
    """A ring standing in the dome's wall: its centre, the direction into the dome (n), along the wall (side) and the
    angle of its direction from the dome's centre."""

    def __init__(self, centre: np.ndarray, n: np.ndarray, angle: float, road_y: float):
        self.c = centre
        self.n = n
        self.side = np.array([-n[2], 0.0, n[0]])
        self.angle = angle
        self.road_y = road_y

    def at(self, s: float, y: float, depth: float = 0.0) -> np.ndarray:
        """Point s along the wall, y above the ring's centre and depth into the dome."""
        return self.c + self.side * s + np.array([0.0, y, 0.0]) + self.n * depth


def _ring_frame(ctx, angle: float) -> _Frame:
    t = ctx.world.track
    a = np.radians(angle)
    out = np.array([np.cos(a), 0.0, np.sin(a)])
    mid = t.DOME_R + t.DOME_SHELL / 2
    foot = np.array([t.DOME[0], 0.0, t.DOME[1]]) + out * mid
    s = ctx.world.main.spline
    d, _ = s.nearest(foot[[0, 2]][None])
    road_y = float(s.point(d[0])[1])
    return _Frame(np.array([foot[0], road_y + RING_UP, foot[2]]), -out, angle, road_y)


def _facing(mesh: MeshData, slot: int, ids: list, want: np.ndarray) -> None:
    """Triangles of the polygon ids (a fan) turned so their front faces towards want."""
    v = [np.array(mesh.v[i]) for i in ids]
    for k in range(1, len(ids) - 1):
        a, b, c = ids[0], ids[k], ids[k + 1]
        if np.dot(np.cross(v[k] - v[0], v[k + 1] - v[0]), want) < 0:
            b, c = c, b
        mesh.tri(slot, a, b, c)


def _angles(t, rings: list) -> np.ndarray:
    """Azimuths of the shells' meridians (radians), every 2.5 degrees and every half degree round the rings."""
    coarse = np.radians(np.arange(0.0, 360.0, 2.5))
    span = np.degrees(HOLE / t.DOME_R) * 2.2
    dense = [np.radians(f.angle + np.arange(-span, span + 0.01, 0.5)) for f in rings]
    out = np.unique(np.round(np.mod(np.concatenate([coarse, *dense]), 2 * np.pi), 5))
    keep = np.concatenate([[True], np.diff(out) > np.radians(0.3)])
    return out[keep]


def _snap(t, p: np.ndarray, radius: float, rings: list) -> tuple[np.ndarray, bool]:
    """p moved out onto the edge of a ring's hole when it lies inside one, keeping it on the shell, and whether it
    did."""
    centre = np.array([t.DOME[0], 0.0, t.DOME[1]])
    for f in rings:
        if abs(float(np.dot(p - f.c, f.n))) > HOLE:
            continue
        s = float(np.dot(p - f.c, f.side))
        y = float(p[1] - f.c[1])
        dist = np.hypot(s, y)
        if dist >= HOLE:
            continue
        if dist < 1e-6:
            s, y = 0.0, -HOLE
        else:
            s, y = s * HOLE / dist, y * HOLE / dist
        height = f.c[1] + y
        flat = np.sqrt(max(radius ** 2 - height ** 2 - s ** 2, 0.0))
        q = centre - f.n * flat + f.side * s
        return np.array([q[0], height, q[2]]), True
    return p, False


def _shell(t, name: str, radius: float, inward: bool, rings: list) -> MeshData:
    """A hemisphere of meridians and parallels, closed at the top by a fan, with the holes of the rings."""
    material = t.mat("Space") if inward else t.mat("DomeWindows")
    mesh = MeshData(name, [material])
    centre = np.array([t.DOME[0], 0.0, t.DOME[1]])
    az = _angles(t, rings)
    elev = np.radians(np.concatenate([np.arange(BELOW, 8.0, 0.5), np.arange(8.0, 87.0, 4.0), [87.0]]))
    # The first meridian comes again at the end with its texture coordinate a full turn on, so no column of faces
    # squeezes the whole texture between the last meridian and the first.
    az = np.append(az, az[0] + 2 * np.pi)
    ids = np.zeros((len(az), len(elev)), int)
    inside = np.zeros(ids.shape, bool)
    around = 2 * np.pi * radius
    for i, a in enumerate(az):
        for j, e in enumerate(elev):
            d = np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)])
            p, inside[i, j] = _snap(t, centre + d * radius, radius, rings)
            d = (p - centre) / radius
            if inward:
                uv = (a / (2 * np.pi), max(np.degrees(e), 0.0) / 90.0)
            else:
                uv = (a / (2 * np.pi) * round(around / 40.0), radius * e / 40.0)
            ids[i, j] = mesh.vertex(p, -d if inward else d, uv)
    n = len(az) - 1
    for i in range(n):
        k = i + 1
        for j in range(len(elev) - 1):
            quad = [ids[i, j], ids[k, j], ids[k, j + 1], ids[i, j + 1]]
            if all(inside[ii, jj] for ii, jj in ((i, j), (k, j), (k, j + 1), (i, j + 1))):
                continue
            mid = np.mean([mesh.v[q] for q in quad], axis=0) - centre
            want = -mid if inward else mid
            _facing(mesh, 0, quad[:3], want)
            _facing(mesh, 0, [quad[0], quad[2], quad[3]], want)
    top = mesh.vertex(centre + np.array([0.0, radius, 0.0]), (0.0, -1.0 if inward else 1.0, 0.0),
                      (0.5, 1.0) if inward else (0.0, radius * np.pi / 2 / 40.0))
    up = np.array([0.0, -1.0 if inward else 1.0, 0.0])
    for i in range(n):
        _facing(mesh, 0, [ids[i, -1], ids[i + 1, -1], top], up)
    return mesh


def _ring(t, name: str, f: _Frame) -> MeshData:
    """The ring's tube, its inner half glowing and its outer half dark metal, with lamps round its outer face. The part
    under the ground is left out."""
    mesh = MeshData(name, [t.mat("PortalFrame"), t.mat("PortalNeon"), t.mat("PortalLamp")])
    segs, tube = 72, 14
    ground = f.road_y - 1.5
    grid = {}
    for i in range(segs + 1):
        a = 2 * np.pi * i / segs
        radial = np.array([np.cos(a), np.sin(a)])
        for j in range(tube + 1):
            b = 2 * np.pi * j / tube
            r = RING_RADIUS + RING_TUBE * np.cos(b)
            s, y = radial * r
            depth = RING_TUBE * np.sin(b)
            p = f.at(s, y, depth)
            n = f.side * radial[0] * np.cos(b) + np.array([0.0, radial[1] * np.cos(b), 0.0]) + f.n * np.sin(b)
            grid[(i, j)] = (mesh.vertex(p, n, (i / segs * 18.0, j / tube)), p, n)
    for i in range(segs):
        for j in range(tube):
            quad = [grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]]
            if max(q[1][1] for q in quad) < ground:
                continue
            b = 2 * np.pi * (j + 0.5) / tube
            slot = 1 if np.cos(b) < -0.35 else 0
            want = np.mean([q[2] for q in quad], axis=0)
            _facing(mesh, slot, [q[0] for q in quad[:3]], want)
            _facing(mesh, slot, [quad[0][0], quad[2][0], quad[3][0]], want)
    for k in range(9):
        a = np.pi / 2 + (k - 4) * np.radians(26.0)
        radial = np.array([np.cos(a), np.sin(a)])
        for depth in (-1.0, 1.0):
            centre = f.at(*(radial * (RING_RADIUS + RING_TUBE * 0.75)), depth * RING_TUBE * 0.7)
            along = f.side * -radial[1] + np.array([0.0, radial[0], 0.0])
            out = f.side * radial[0] + np.array([0.0, radial[1], 0.0])
            mesh.box(2, centre, along * 1.6, out * 0.6, f.n * 1.2, uv_scale=2.0)
    return mesh


def _film(t, name: str, f: _Frame) -> MeshData:
    """The shimmering film across the ring's opening, a disc with polar UVs, so the material's scroll along u swirls
    it round."""
    mesh = MeshData(name, [t.mat("PortalFilm")])
    rings, segs = 6, 48
    ids = {}
    for j in range(rings + 1):
        r = FILM * j / rings
        for i in range(segs + 1):
            a = 2 * np.pi * i / segs
            p = f.at(np.cos(a) * r, np.sin(a) * r)
            ids[(i, j)] = (mesh.vertex(p, f.n, (i / segs * 3.0, j / rings)), p)
    floor = f.road_y - 0.6
    for i in range(segs):
        for j in range(rings):
            quad = [ids[(i, j)], ids[(i + 1, j)], ids[(i + 1, j + 1)], ids[(i, j + 1)]]
            if max(q[1][1] for q in quad) < floor:
                continue
            _facing(mesh, 0, [q[0] for q in quad[:3]], f.n)
            _facing(mesh, 0, [quad[0][0], quad[2][0], quad[3][0]], f.n)
    return mesh


def _wall(t, rings: list) -> MeshData:
    """Wall collision round the dome's foot on both sides of the shell, open where the roads pass the rings."""
    mesh = MeshData("COL_DomeWall", ["COL"])
    centre = np.array([t.DOME[0], 0.0, t.DOME[1]])
    gaps = [(np.radians(f.angle), (HOLE - 6.0) / t.DOME_R) for f in rings]
    steps = np.radians(np.arange(0.0, 360.0, 1.0))
    for radius in (t.DOME_R - 0.5, t.DOME_R + t.DOME_SHELL + 0.5):
        for a, b in zip(steps, np.append(steps[1:], 2 * np.pi)):
            mid = (a + b) / 2
            if any(abs((mid - g + np.pi) % (2 * np.pi) - np.pi) < w for g, w in gaps):
                continue
            pa = centre + np.array([np.cos(a), 0.0, np.sin(a)]) * radius
            pb = centre + np.array([np.cos(b), 0.0, np.sin(b)]) * radius
            lo, hi = np.array([0.0, -2.0, 0.0]), np.array([0.0, WALL_TOP, 0.0])
            mesh.flat_quad(0, (pa + lo, pa + hi, pb + hi, pb + lo), ((0, 0),) * 4)
            mesh.flat_quad(0, (pb + lo, pb + hi, pa + hi, pa + lo), ((0, 0),) * 4)
    return mesh


def _layout(ctx, rings: list) -> None:
    """The low gravity over the whole floor up to the roof, the portals' hum and sparkle, and the dome kept out of the
    shadows and the bake."""
    t = ctx.world.track
    height = t.DOME_R + 30.0
    length = 2 * t.DOME_R + 4.0
    zones = ctx.layout.setdefault("zones", [])
    for k in range(GRAVITY_STRIPS):
        zones.append({"kind": "Effect", "centre": [t.DOME[0], height / 2 - 20.0, t.DOME[1]], "size": [STRIP_WIDTH, height, length],
                      "yaw": 180.0 * k / GRAVITY_STRIPS, "effect": "moon_gravity"})
    ctx.layout.setdefault("effects", {})["moon_gravity"] = {"name": "Moon gravity", "duration": 0.35, "gravityMultiplier": 0.45,
                                                            "gripMultiplier": 1.5}
    for f in rings:
        ctx.layout.setdefault("sounds", []).append({"clip": "mb_portal.ogg", "pos": f.c.tolist(), "volume": 0.85, "full": 12.0,
                                                    "fade": 80.0})
        for s, y in ((0.0, 14.0), (-12.0, 4.0), (12.0, 4.0)):
            ctx.layout.setdefault("fx", []).append({"prefab": "VFX_Sparkle", "pos": f.at(s, y).tolist(), "scale": 3.0})
    ctx.layout.setdefault("noShadow", []).extend(["MoonDome", "PortalFilm"])
