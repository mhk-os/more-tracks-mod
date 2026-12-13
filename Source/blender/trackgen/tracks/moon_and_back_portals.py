# myoo-ignore: comments-in-file-header
"""Two depth shells face a strip of empty space. Only racing-line coordinates cross the void."""
import numpy as np

from ..meshdata import MeshData

RING_RADIUS = 27.0   # radius of the ring's tube centre line
RING_TUBE = 5.0      # radius of its tube
RING_UP = 9.0        # height of the ring's centre above the road
FILM = 24.5


def build(ctx) -> None:
    t = ctx.world.track
    zones = ctx.layout.setdefault("zones", [])
    # Omit the same five columns from the ground mesh and collider as from both road decks.
    x = ctx.terrain.centres[:, 0].reshape(ctx.terrain.hole.shape)
    ctx.terrain.hole |= (x > 32) & (x < 72)
    volumes = {"centre": [625., 80., 16.], "size": [1150., 360., 1760.]}
    ctx.layout["skyRegion"] = {**volumes, "model": "mb_orbit", "hide": ["Towers", "Skyline", "HoloSigns", "Mountains"],
                               "exteriorUV": [-3, 90 / 66, 0.75, 4 / 66], "interiorUV": [1, 1, 0, 0], "sheltered": True}
    ctx.models["mb_sky"] = [_panorama(t, 28, False)]
    ctx.models["mb_orbit"] = [_panorama(t, 76, True)]
    zones.append({**volumes, "kind": "Effect", "effect": "moon_gravity"})
    ctx.layout.setdefault("effects", {})["moon_gravity"] = {"name": "Moon gravity", "duration": 0.18,
                                                            "gravityMultiplier": 0.45, "gripMultiplier": 1.5}
    for i, z in enumerate(t.CROSSINGS):
        for k, (x, to) in enumerate(((t.CITY_GATE, t.MOON_GATE), (t.MOON_GATE, t.CITY_GATE))):
            name = "ABCD"[i * 2 + k]
            frame = _Frame(x, z, 1 if k == 0 else -1)
            yaw = 90 if k == 0 else -90
            ctx.details.extend([_ring(t, "PortalRing" + name, frame), _film(t, "PortalFilm" + name, frame),
                                _window(t, name, frame)])
            zones.append({"kind": "Portal", "centre": frame.c.tolist(), "yaw": yaw, "size": [40, 42, 16],
                          "exit": [to, frame.c[1], z], "exitYaw": yaw, "window": t.mat("Window" + name)})
            if k == 0:
                zones[-1]["legacyDeck"] = {"centre": [52, 1, z], "size": [40, 1, 28.8], "material": t.mat("Boulevard")}
            ctx.layout.setdefault("sounds", []).append({"clip": "mb_portal.ogg", "pos": frame.c.tolist(),
                                                        "volume": 0.85, "full": 12.0, "fade": 80.0})
            ctx.layout.setdefault("fx", []).append({"prefab": "VFX_Sparkle", "pos": frame.at(0, 7).tolist(),
                                                   "scale": 1.6, "width": 40.0, "yaw": yaw})
    ctx.layout.setdefault("noShadow", []).extend(["PortalFilm", "PortalWindow"])


class _Frame:
    def __init__(self, x: float, z: float, direction: int):
        self.road_y = 1.0
        self.c = np.array([x, self.road_y + RING_UP, z])
        self.n = np.array([direction, 0., 0.])
        self.side = np.array([0., 0., -direction])

    def at(self, s: float, y: float, depth: float = 0.0) -> np.ndarray:
        return self.c + self.side * s + np.array([0.0, y, 0.0]) + self.n * depth


def _facing(mesh: MeshData, slot: int, ids: list, want: np.ndarray) -> None:
    """Triangles of the polygon ids (a fan) turned so their front faces towards want."""
    v = [np.array(mesh.v[i]) for i in ids]
    for k in range(1, len(ids) - 1):
        a, b, c = ids[0], ids[k], ids[k + 1]
        if np.dot(np.cross(v[k] - v[0], v[k + 1] - v[0]), want) < 0:
            b, c = c, b
        mesh.tri(slot, a, b, c)


def _panorama(t, divide: float, lunar: bool) -> MeshData:
    """Box-projected shells with mesh UVs for the baker and clients without ray-based panorama sampling."""
    mesh = MeshData("SpaceSky" if lunar else "Sky", [t.mat("Space" if lunar else "Sky")])
    # Each eye stays inside its half, even on the highest bridge and in the crater. The sky's parent
    # sits at the centre of the entire map, so both offsets below are relative to that parent.
    centre_x = 615.0 if lunar else -550.0
    origin = np.array([centre_x - t.centre[0], 0., 0.])
    grid = {}
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 65)):
        for j, e in enumerate(np.radians(np.linspace(-90, 90, 31))):
            d = np.array([np.cos(e) * np.cos(a), np.sin(e), np.cos(e) * np.sin(a)])
            radius = t.sky_radius / np.max(np.abs(d))
            if d[0] * (divide - centre_x) > 0:
                radius = min(radius, (divide - centre_x) / d[0])
            uv = ((i / 64, max(0., e * 2 / np.pi)) if lunar else
                  (3 * (0.25 - i / 64), np.clip((np.degrees(e) + 4) / 66, 0.02, 0.985)))
            grid[i, j] = mesh.vertex(origin + d * radius, -d, uv)
            if i and j:
                _facing(mesh, 0, [grid[i-1, j-1], grid[i, j-1], grid[i, j], grid[i-1, j]], -d)
    return mesh


def _window(t, name: str, frame: _Frame) -> MeshData:
    mesh = MeshData("PortalWindow" + name, [t.mat("Window" + name)])
    disc = []
    for a in np.linspace(0, 2 * np.pi, 64, endpoint=False):
        u, v = np.cos(a), np.sin(a)
        disc.append(mesh.vertex(frame.at(FILM * u, FILM * v), -frame.n, (0.5 + u * 0.5, 0.5 + v * 0.5)))
    _facing(mesh, 0, disc, -frame.n)
    return mesh


def _ring(t, name: str, f: _Frame) -> MeshData:
    """Neon on the inner rim, lamps on the metal shell. Skip faces below ground."""
    mesh = MeshData(name, [t.mat("PortalFrame"), t.mat("Neon_Cyan" if f.n[0] > 0 else "PortalAmber")])
    segs, tube = 48, 10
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
            _facing(mesh, slot, [q[0] for q in quad], want)
    for k in range(9):
        a = np.pi / 2 + (k - 4) * np.radians(26.0)
        radial = np.array([np.cos(a), np.sin(a)])
        for depth in (-1.0, 1.0):
            centre = f.at(*(radial * (RING_RADIUS + RING_TUBE * 0.75)), depth * RING_TUBE * 0.7)
            along = f.side * -radial[1] + np.array([0.0, radial[0], 0.0])
            out = f.side * radial[0] + np.array([0.0, radial[1], 0.0])
            mesh.box(1, centre, along * 1.6, out * 0.6, f.n * 1.2, uv_scale=2.0)
    return mesh


def _film(t, name: str, f: _Frame) -> MeshData:
    """Scroll U in polar coordinates to rotate the shimmer along the window rim."""
    mesh = MeshData(name, [t.mat("PortalFilm")])
    rings, segs = 2, 48
    ids = {}
    for j in range(rings + 1):
        r = FILM * (0.74 + 0.26 * j / rings)
        for i in range(segs + 1):
            a = 2 * np.pi * i / segs
            p = f.at(np.cos(a) * r, np.sin(a) * r, -0.08)
            ids[(i, j)] = (mesh.vertex(p, f.n, (i / segs * 3.0, j / rings)), p)
    floor = f.road_y - 0.6
    for i in range(segs):
        for j in range(rings):
            quad = [ids[(i, j)], ids[(i + 1, j)], ids[(i + 1, j + 1)], ids[(i, j + 1)]]
            if max(q[1][1] for q in quad) < floor:
                continue
            _facing(mesh, 0, [q[0] for q in quad], f.n)
    return mesh
