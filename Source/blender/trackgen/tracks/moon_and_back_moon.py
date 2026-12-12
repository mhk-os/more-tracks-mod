# myoo-ignore: comments-in-file-header
"""Tranquillity Plain: the moon base on its landing pad, the rockets on their launch pads,
landers, rovers, astronauts, solar farms and radar dishes, rovers driving round the crater floor and boulders
everywhere. Offsets beside the roads are times Track.size like the props."""
import numpy as np

from ..meshdata import MeshData
from ..track import rock_uv

SHADE = {"mb_module": 0.4, "mb_rocket": 0.42, "mb_lander": 0.36, "mb_dish": 0.3, "mb_rover": 0.22, "mb_solar": 0.2,
         "mb_astronaut": 0.12}
PLAIN = (165, -460, 986, 423)


def build(ctx) -> None:
    ctx.shade.update(SHADE)
    launch_pads(ctx)
    runway(ctx)
    relay(ctx)
    base(ctx)
    rovers(ctx)
    crater_scenery(ctx)
    scatter(ctx)
    boulders(ctx)


def _local(t, x: float, z: float) -> tuple[float, float]:
    return t.ORIGIN[0] + x, t.ORIGIN[1] + z


def launch_pads(ctx) -> None:
    """A round concrete pad with a hazard-striped rim and blast deflector under each rocket."""
    t, p = ctx.world.track, ctx.props
    g = t.size
    mesh = MeshData("LaunchPads", [t.mat("LaunchPad"), t.mat("PadStripe")])
    up = np.array([0.0, 1.0, 0.0])
    for k, (lx, lz, radius) in enumerate(t.LAUNCH_PADS):
        x, z = _local(t, lx, lz)
        y = float(ctx.terrain.surface(np.array([[x, z]]))[0])
        top = y + 0.5
        segs = 24
        rim = [np.array([x + np.cos(a) * radius, 0.0, z + np.sin(a) * radius]) for a in np.linspace(0, 2 * np.pi, segs + 1)]
        centre = mesh.vertex((x, top, z), up, (0.0, 0.0))
        for a, b in zip(rim[:-1], rim[1:]):
            ia = mesh.vertex((a[0], top, a[2]), up, ((a[0] - x) / 12.0, (a[2] - z) / 12.0))
            ib = mesh.vertex((b[0], top, b[2]), up, ((b[0] - x) / 12.0, (b[2] - z) / 12.0))
            mesh.tri(0, centre, ib, ia)
            mesh.beam(1, np.array([a[0], y - 1.0, a[2]]), np.array([b[0], y - 1.0, b[2]]), 1.2, 0.0, 1.62, 4.0, ends=False)
        p.place("mb_rocket", "Rockets", x, z, p.r(0, 360), 1.35 if k == 0 else 1.15, 0.0, force=True, y=top)
        p.occupied.append((x, z, radius + 4.0))
        for a in np.linspace(0, 2 * np.pi, 4, endpoint=False) + p.r(0, 1):
            q = (x + np.cos(a) * (radius + 9.0 * g), z + np.sin(a) * (radius + 9.0 * g))
            p.place("mb_dish" if a < 2 else "mb_solar", "Launch Site", q[0], q[1], p.face_road(*q), p.r(0.9, 1.1), 0.5)
    ctx.details.append(mesh)


def _road_span(road, zone: str) -> tuple[float, float]:
    a, b, _ = next(zn for zn in road.zones if zn[2] == zone)
    return a, b


def base(ctx) -> None:
    """Habitat modules in clusters along both sides of the road through the base, with their rovers, astronauts,
    landers on the pad, a solar farm and radar dishes behind."""
    world, p = ctx.world, ctx.props
    g = world.track.size
    road = world.main
    s = road.spline
    a, b = _road_span(road, "base")
    side = 1.0
    for d in np.arange(a + 14.0 * g, b - 8.0 * g, 22.0 * g):
        side = -side
        edge = float(road.barrier_at(d))
        for extra, prop, scale in ((6.0, "mb_module", (1.0, 1.2)), (16.0, "mb_module", (0.9, 1.1)), (3.0, "mb_rover", (1.0, 1.1)),
                                   (9.0, "mb_astronaut", (0.9, 1.1)), (24.0, "mb_lander", (1.0, 1.25))):
            q = s.point(d + p.r(-4, 4) * g) + s.right(d) * side * (edge + extra * g)
            if prop == "mb_module" and extra > 10.0:
                q = q + s.tangent(d) * 9.0 * g
            p.place(prop, "Moon Base", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-20, 20), p.r(*scale), 1.0)
    for d in np.arange(a + 6.0 * g, b, 13.0 * g):
        for side in (-1.0, 1.0):
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(26.0, 34.0) * g)
            prop = ("mb_solar", "mb_solar", "mb_dish", "mb_astronaut")[int(p.rng.integers(4))]
            p.place(prop, "Base Outskirts", q[0], q[2], p.face_road(q[0], q[2]), p.r(0.9, 1.15), 1.0)


def runway(ctx) -> None:
    """Paired lights count down to the pit from either end of the straight."""
    t, road = ctx.world.track, ctx.world.main
    mesh = MeshData("Runway", [t.mat(m) for m in ("Steel", "PadStripe", "Neon_Cyan")])
    up = np.array([0., 1., 0.])
    s = road.spline
    jump, = ctx.world.jumps
    for lip, direction in ((jump.a, -1), (jump.b, 1)):
        for distance in (6, 28, 62, 108, 166):
            d = lip + direction * distance
            right, along = s.right(d), s.tangent(d)
            for sign in (-1, 1):
                q = s.point(d) + sign * right * (road.barrier_at(d) + 2.5)
                y = float(ctx.terrain.surface(q[[0, 2]][None])[0]) - 1
                top = q[1] + 5.0
                q[1] = (y + top) / 2
                mesh.box(0, q, right * 0.38, up * (top - y) / 2, along * 0.38)
                q[1] = top
                mesh.box(1, q - up, right * 0.65, up, along * 0.65, uv_scale=2)
                mesh.box(2, q + up * 0.5, right * 0.75, up * 0.5, along * 0.75)
                ctx.props.occupied.append((q[0], q[2], 2.0))
    ctx.details.append(mesh)


def relay(ctx) -> None:
    """Race under the solar collectors, then slipstream a pair of rolling supply rovers."""
    road, t = ctx.world.main, ctx.world.track
    s = road.spline
    mesh = MeshData("SunTrackers", [t.mat(m) for m in ("Steel", "PadStripe", "Neon_Cyan", "SkyRoad")])
    up = np.array([0., 1., 0.])
    a, b = _road_span(road, "solar")
    for i, d in enumerate(np.arange(a + 30, b - 12, 40)):
        c, side, along = s.point(d), s.right(d) * (-1 if i % 2 else 1), s.tangent(d)
        foot = c + side * (road.barrier_at(d) + 4)
        y = float(ctx.terrain.surface(foot[[0, 2]][None])[0]) - 1
        top = max(y + 8, c[1] + 20)
        foot[1] = (y + top) / 2
        mesh.box(0, foot, side * 0.95, up * (top - y) / 2, along * 1.4, uv_scale=4)
        ctx.props.occupied.append((foot[0], foot[2], 3.2))
        pivot = foot + up * ((top - y) / 2)
        span = side * 11 + up * 4
        for j in range(3):
            at = pivot - span * 0.58 + along * (j - 1) * 5
            mesh.box(3, at, span, up * 0.55, along * 2.4, uv_scale=7)
            mesh.box(2, at - span, side * 0.3, up * 0.65, along * 2.4, uv_scale=4)
        mesh.box(1, pivot - up * 3, side * 1.1, up * 1.3, along * 1.6, uv_scale=4)
    a, b = _road_span(road, "relay")
    # Each rover shuttles on its own half, leaving the inside of the bend open to pass.
    for i, sign in enumerate((1, -1)):
        start = a + i * (b - a) * 0.48 + 28
        ds = np.linspace(start, start + (b - a) * 0.33, 14)
        keys = []
        for k, d in enumerate(np.r_[ds, ds[-2:0:-1]]):
            p = s.point(d) + sign * s.right(d) * 6.5
            v = s.tangent(d)
            yaw = np.arctan2(v[0], v[2]) / 2
            keys.append([k * 0.76, *map(float, p), 0., float(np.sin(yaw)), 0., float(np.cos(yaw))])
        ctx.layout.setdefault("movers", []).append({"name": f"RelayRover{i}", "prefab": "mb_rover", "scale": t.size,
            "period": len(keys) * 0.76, "keys": keys, "hazard": "Touch", "aiAvoids": True,
            "sound": "mb_drive.ogg", "soundRange": [3, 32]})
        for d in ds[::4]:
            spot = s.point(d) - sign * s.right(d) * (road.barrier_at(d) + 10)
            ctx.props.place("mb_dish", "Orbital Relay", spot[0], spot[2], ctx.props.face_road(spot[0], spot[2]), 1.45, 1.5)
    ctx.details.append(mesh)


def crater_scenery(ctx) -> None:
    """A lander and a few astronauts on the big crater's floor, rovers and dishes along the rim road."""
    t, p = ctx.world.track, ctx.props
    cx, cz, cr = t.CRATER
    x, z = _local(t, cx, cz)
    p.place("mb_lander", "Crater Floor", x + 26.0, z + 49.0, p.r(0, 360), 1.3, 1.0)
    for k in range(6):
        a = p.r(0, 2 * np.pi)
        r = p.r(30.0, cr * 0.65)
        q = (x + np.cos(a) * r, z + np.sin(a) * r)
        p.place(("mb_astronaut", "mb_rover", "mb_solar")[k % 3], "Crater Floor", q[0], q[1], p.r(0, 360), p.r(0.9, 1.1), 1.0)
    road = ctx.world.main
    s = road.spline
    for d in np.arange(0.0, s.length, 30.0 * t.size):
        if road.zone(d).item() != "moon":
            continue
        for side in (-1.0, 1.0):
            if p.rng.random() < 0.55:
                continue
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(3.0, 10.0) * t.size)
            if q[0] < PLAIN[0]:
                continue
            prop = ("mb_rover", "mb_astronaut", "mb_dish", "mb_solar", "mb_module")[int(p.rng.integers(5))]
            p.place(prop, "Rim Road", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-30, 30), p.r(0.9, 1.15), 1.0)


def scatter(ctx) -> None:
    """Landers, dishes and solar panels on the open plain away from the roads."""
    p = ctx.props
    area = PLAIN
    flat = ctx.terrain

    def ok(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return flat.normal_at(q)[0, 1] > 0.94

    p.scatter("mb_lander", "Moon Plain", 5, area, (1.0, 1.3), 6.0, ok)
    p.scatter("mb_dish", "Moon Plain", 8, area, (0.9, 1.2), 4.0, ok)
    p.scatter("mb_solar", "Moon Plain", 14, area, (0.9, 1.1), 2.0, ok)
    p.scatter("mb_module", "Moon Plain", 6, area, (0.9, 1.1), 4.0, ok)


def boulders(ctx, count: int = 200) -> int:
    """Moon rocks, lone or in small heaps, on the plain, the crater rims and at the foot of the hills."""
    world, rng, terrain, p = ctx.world, ctx.rng, ctx.terrain, ctx.props
    t = world.track
    mesh = MeshData("MoonBoulders", [t.mat("Boulder")])
    pts = rng.uniform(PLAIN[:2], PLAIN[2:], (count * 12, 2))
    keep = (world.clearance(pts) > 2.5) & (world.water_distance(pts) > 3.0)
    placed = 0
    for x, z in pts[keep]:
        if placed >= count:
            break
        size = float(rng.choice((0.5, 0.9, 1.5, 2.6), p=(0.35, 0.35, 0.2, 0.1))) * rng.uniform(0.8, 1.2) * t.size
        if not p.free(x, z, size):
            continue
        heap = int(rng.integers(1, 4)) if size < 1.2 * t.size else 1
        for _ in range(heap):
            bx, bz = x + rng.normal(0, size), z + rng.normal(0, size)
            r = size * rng.uniform(0.6, 1.0)
            y = float(terrain.surface(np.array([[bx, bz]]))[0]) - r * 0.35
            _boulder(mesh, np.array([bx, y, bz]), r, rng)
        p.occupied.append((float(x), float(z), size * 1.4))
        placed += 1
    ctx.details.append(mesh)
    return placed


def _boulder(mesh: MeshData, centre: np.ndarray, radius: float, rng) -> None:
    """A lumpy, flat-shaded rock, squashed a little so it sits rather than balances."""
    rows, cols = 3, 6
    squash = np.array([rng.uniform(0.9, 1.3), rng.uniform(0.55, 0.8), rng.uniform(0.9, 1.3)])
    turn = rng.uniform(0, 2 * np.pi)
    grid = []
    for i in range(rows + 1):
        lat = -np.pi / 2 + np.pi * i / rows
        ring = []
        for j in range(cols):
            lon = turn + 2 * np.pi * j / cols
            bump = rng.uniform(0.8, 1.15) if 0 < i < rows else 1.0
            v = np.array([np.cos(lat) * np.cos(lon), np.sin(lat), np.cos(lat) * np.sin(lon)]) * squash * bump
            ring.append(centre + v * radius)
        grid.append(ring)
    for i in range(rows):
        for j in range(cols):
            a, b, c, d = grid[i][j], grid[i + 1][j], grid[i + 1][(j + 1) % cols], grid[i][(j + 1) % cols]
            n = np.cross(b - a, c - a)
            if np.linalg.norm(n) < 1e-6:
                n = np.cross(c - a, d - a)
            n = n / max(np.linalg.norm(n), 1e-9)
            mesh.flat_quad(0, (a, b, c, d), tuple(rock_uv(q, n, 4.0) for q in (a, b, c, d)))


def rovers(ctx) -> None:
    """Rovers trundling round the big crater's floor, cosmetic movers the karts pass through. Each key sits on the
    ground."""
    t, terrain = ctx.world.track, ctx.terrain
    cx, cz, _ = t.CRATER
    loops = (((46.0, 34.0), 1.0, 0.0), ((46.0, 34.0), 1.0, 0.5), ((66.0, 52.0), -1.0, 0.2))
    x0, z0 = _local(t, cx, cz - 20.0)
    movers = ctx.layout.setdefault("movers", [])
    speed = 8.0  # layout metres a second
    for k, ((rx, rz), turn, phase) in enumerate(loops):
        a = turn * 2 * np.pi * (np.linspace(0.0, 1.0, 33) + phase)
        pts = np.stack([x0 + np.cos(a) * rx, z0 + np.sin(a) * rz], 1)
        if phase != 0.5:  # The second rover shares the inner orbit.
            ctx.props.occupied.extend((x, z, 9.0) for x, z in pts[:-1])
        ys = terrain.surface(pts)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        times = np.concatenate([[0.0], np.cumsum(seg)]) / speed
        keys = [[float(tm), float(q[0]), float(y), float(q[1])] for tm, q, y in zip(times[:-1], pts[:-1], ys[:-1])]
        movers.append({"name": f"Rover{k}", "prefab": "mb_rover", "scale": t.size, "period": float(times[-1]), "keys": keys,
                       "hazard": None})
