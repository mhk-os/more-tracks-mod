# myoo-ignore: comments-in-file-header
"""Where the Dusty Gulch props stand: the western town on the start straight, the ranch by the creek, the hoodoos,
the railroad's signs and telegraph line, cacti, tyre stacks at the sharpest bends, and the scrub and dry patches on
the desert floor. Offsets beside the roads are times Track.size like the props."""
import numpy as np

from ..meshdata import MeshData
from ..track import rock_uv

# Buildings and yard props along each side of the main street, in driving order.
STREET = {
    -1.0: ("dg_watertower", "dg_saloon", "dg_barrels", "dg_saloon", "dg_wagon", "dg_saloon", "dg_saloon",
           "dg_watertower", "dg_saloon", "dg_barrels", "dg_saloon", "dg_saloon", "dg_wagon", "dg_saloon",
           "dg_watertower", "dg_saloon", "dg_barrels"),
    1.0: ("dg_saloon", "dg_saloon", "dg_watertower", "dg_saloon", "dg_barrels", "dg_saloon", "dg_wagon", "dg_saloon",
          "dg_saloon", "dg_watertower", "dg_barrels", "dg_saloon", "dg_saloon", "dg_wagon", "dg_saloon",
          "dg_watertower", "dg_saloon"),
}
SHADE = {"dg_saloon": 0.42, "dg_watertower": 0.38, "dg_windpump": 0.3, "dg_wagon": 0.26, "tree_round": 0.33,
         "bush": 0.3, "dg_cactus": 0.2, "dg_barrels": 0.18, "cow": 0.18, "haybale": 0.18, "tires": 0.18}
TOWN_BOX = (-440.0, -470.0, -320.0, -290.0)
RANCH = (262.0, -36.0)


def place_all(ctx, hoodoo_centre: tuple) -> None:
    town(ctx)
    start_area(ctx)
    ranch(ctx)
    trail_ends(ctx)
    hoodoos(ctx, hoodoo_centre)
    crossings(ctx)
    corners(ctx, 8)
    cacti(ctx)
    boulders(ctx)
    ctx.shade.update(SHADE)
    ground_cover(ctx)


def _area(ctx, inset: float = 40.0) -> tuple[float, float, float, float]:
    """The terrain's extent less inset metres on every side, as (x0, z0, x1, z1)."""
    (x0, z0), (w, h) = ctx.world.track.terrain_min, ctx.world.track.terrain_size
    return x0 + inset, z0 + inset, x0 + w - inset, z0 + h - inset


def hoodoos(ctx, centre: tuple, count: int = 34) -> int:
    """Rock towers of stacked, tapering drums with a wider cap rock, crowded round the hoodoo valley and a few
    elsewhere on the desert floor, all clear of the roads."""
    world, rng, p = ctx.world, ctx.rng, ctx.props
    mesh = MeshData("Hoodoos", [ctx.world.track.mat("Canyon")])
    placed = 0
    for _ in range(count * 60):
        if placed >= count:
            break
        near = placed < count * 0.7
        if near:
            x, z = centre[0] + rng.normal(0, 70), centre[1] + rng.normal(0, 120)
        else:
            x0, z0, x1, z1 = _area(ctx, 60.0)
            x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        radius = rng.uniform(2.2, 4.2)
        q = np.array([[x, z]])
        if world.clearance(q)[0] < radius + 4.0 or world.water_distance(q)[0] < radius + 3.0 or not p.free(x, z, radius + 1.0):
            continue
        ground = float(ctx.terrain.surface(q)[0])
        _hoodoo(mesh, np.array([x, ground - 1.0, z]), radius, rng.uniform(9.0, 22.0), rng)
        p.occupied.append((x, z, radius + 1.0))
        placed += 1
    ctx.details.append(mesh)
    return placed


def _hoodoo(mesh: MeshData, base: np.ndarray, radius: float, height: float, rng) -> None:
    sides = 9
    drums = int(rng.integers(3, 5))
    y, r = 0.0, radius
    rings = []
    for k in range(drums + 1):
        wobble = rng.uniform(0.85, 1.1, sides)
        twist = rng.uniform(0, 2 * np.pi)
        rings.append([base + np.array([np.cos(twist + a) * r * w, y, np.sin(twist + a) * r * w])
                      for a, w in zip(np.linspace(0, 2 * np.pi, sides, endpoint=False), wobble)])
        y += height / drums
        r *= rng.uniform(0.7, 0.92) if k < drums - 1 else 1.0
    cap = [q + (q - base) * np.array([0.35, 0, 0.35]) * 1.0 + np.array([0, 0.4, 0]) for q in rings[-1]]
    rings.append(cap)
    rings.append([base + np.array([0, y + 1.6, 0]) + (q - base) * np.array([1.1, 0, 1.1]) for q in rings[-2]])
    for lo, hi in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            a, b, c, d = lo[k], hi[k], hi[(k + 1) % sides], lo[(k + 1) % sides]
            n = np.cross(b - a, c - a)
            n = n / max(np.linalg.norm(n), 1e-9)
            mesh.flat_quad(0, (a, b, c, d), tuple(rock_uv(q, n, 6.0) for q in (a, b, c, d)))
    top = rings[-1]
    centre = base + np.array([0, y + 1.8, 0])
    for k in range(sides):
        ids = [mesh.vertex(q, (0, 1, 0), (q[0] / 6.0, q[2] / 6.0)) for q in (centre, top[(k + 1) % sides], top[k])]
        mesh.tri(0, *ids)


def crossings(ctx) -> int:
    """Striped crossing signs on both sides of the road where it runs onto a railroad or the railway crosses it, a
    water tower by the line, and the telegraph line along it."""
    world, p = ctx.world, ctx.props
    if world.rail is None:
        return 0
    g = world.track.size
    s = world.rail
    ds = np.arange(0.0, s.length, 2.0)
    on = world.off_road(s.point(ds)[:, [0, 2]]) < 0.5
    edges = np.flatnonzero(np.diff(on.astype(int)))
    mesh = MeshData("CrossingSigns", [world.track.mat("Wood"), world.track.mat("Kerb")])
    signs = 0
    for a, b in zip(edges[::2], edges[1::2]):
        for d, back in ((ds[a] - 6.0 * g, -1.0), (ds[b + 1] + 6.0 * g, 1.0)):
            c, r = s.point(d), s.right(d)
            q = c + r * 4.5 * g * (1.0 if back > 0 else -1.0)
            if world.clearance(np.array([q[[0, 2]]]), rail=False)[0] < 0.5:
                continue
            _crossbuck(mesh, q, s.tangent(d) * back, g)
            p.occupied.append((float(q[0]), float(q[2]), 1.5 * g))
            signs += 1
    for d in np.arange(200.0, s.length, 700.0):
        q = s.point(d) + s.right(d) * 9.0 * g
        if world.clearance(np.array([q[[0, 2]]]), rail=False)[0] > 8.0:
            p.place("dg_watertower", "Railway", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 1.0)
    _telegraph(mesh, world, ctx.terrain, g)
    ctx.details.append(mesh)
    return signs


def _crossbuck(mesh: MeshData, foot: np.ndarray, facing: np.ndarray, g: float) -> None:
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(up, facing)
    side /= max(np.linalg.norm(side), 1e-9)
    mesh.box(0, foot + up * 1.9 * g, side * 0.09 * g, up * 2.0 * g, facing * 0.09 * g, uv_scale=1.2 * g)
    centre = foot + (up * 3.3 + facing * 0.12) * g
    for tilt in (1.0, -1.0):
        along = (side + up * tilt) / np.sqrt(2.0)
        across = np.cross(facing, along)
        mesh.box(1, centre, along * 0.85 * g, across * 0.12 * g, facing * 0.03 * g, uv_scale=0.6 * g)


def _telegraph(mesh: MeshData, world, terrain, g: float, spacing: float = 36.0, offset: float = 6.0) -> None:
    """Telegraph poles beside the railway with two wires from pole to pole, left out where a pole would stand on a road
    or in water."""
    s = world.rail
    up = np.array([0.0, 1.0, 0.0])
    tops = []
    for d in np.arange(0.0, s.length, spacing * g):
        c, r, t = s.point(d), s.right(d), s.tangent(d)
        foot = c + r * offset * g
        xz = np.array([foot[[0, 2]]])
        if world.clearance(xz, rail=False)[0] < 2.0 or world.water_distance(xz)[0] < 2.0:
            tops.append(None)
            continue
        foot[1] = float(terrain.surface(xz)[0]) - 0.3
        mesh.box(0, foot + up * 3.8 * g, t * 0.12 * g, up * 4.1 * g, r * 0.12 * g, uv_scale=g)
        arm = foot + up * 7.4 * g
        mesh.box(0, arm, r * 0.9 * g, up * 0.08 * g, t * 0.07 * g, uv_scale=g)
        tops.append((arm + (r * 0.7 + up * 0.12) * g, arm - (r * 0.7 - up * 0.12) * g))
    for k, pair in enumerate(tops):
        nxt = tops[(k + 1) % len(tops)]
        if pair is None or nxt is None:
            continue
        for a, b in zip(pair, nxt):
            mesh.beam(0, a, b, 0.03 * g, -0.015 * g, 0.015 * g, 4.0 * g, ends=False)


def boulders(ctx, count: int = 420) -> int:
    """Fallen rocks, lone or in small heaps, near the roads and at the feet of the mesas and the rim."""
    world, rng, terrain, p = ctx.world, ctx.rng, ctx.terrain, ctx.props
    mesh = MeshData("Boulders", [world.track.mat("Canyon")])
    x0, z0, x1, z1 = _area(ctx, 30.0)
    pts = np.stack([rng.uniform(x0, x1, count * 12), rng.uniform(z0, z1, count * 12)], 1)
    clear = world.clearance(pts)
    ny = terrain.normal_at(pts)[:, 1]
    # Rocks gather where the ground starts to rise (the foot of a slope) and along the roads, where drivers see them.
    keep = (clear > 2.5) & (world.water_distance(pts) > 3.0) & (((ny < 0.97) & (ny > 0.75)) | (clear < 30.0))
    placed = 0
    for x, z in pts[keep]:
        if placed >= count:
            break
        size = float(rng.choice((0.6, 1.0, 1.6, 2.6), p=(0.35, 0.35, 0.2, 0.1))) * rng.uniform(0.8, 1.2) * world.track.size
        if not p.free(x, z, size):
            continue
        heap = int(rng.integers(1, 4)) if size < 1.2 * world.track.size else 1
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
    rows, cols = 4, 7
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


def _town_span(road) -> tuple[float, float]:
    """Start and end of the town zone along the road, the end past the start where the zone wraps over the loop's
    start."""
    a, b = next((a, b) for a, b, zone in road.zones if zone == "town")
    return a, a + (b - a) % road.spline.length


def town(ctx) -> None:
    """Saloons, water towers, wagons and barrels shoulder to shoulder behind the fences on both sides of main street."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    s = road.spline
    a, b = _town_span(road)
    for side, row in STREET.items():
        d = a + 2.0 * g
        for prop in row:
            scale = p.r(0.95, 1.05) if prop == "dg_saloon" else p.r(0.9, 1.1)
            rad = p.footprint(prop, scale)
            d += rad
            if d + rad > b + 4.0 * g:
                break
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 0.9 * g + rad)
            yaw = p.face_road(q[0], q[2]) + (p.r(-25, 25) if prop in ("dg_wagon", "dg_barrels") else 0.0)
            p.place(prop, "Town", q[0], q[2], yaw, scale, 0.5)
            d += rad + p.r(0.6, 1.8) * g
    for d in np.arange(a + 8.0 * g, b - 4.0 * g, 18.0 * g):
        side = 1.0 if int(d / (18.0 * g)) % 2 else -1.0
        q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 0.6 * g)
        p.place("street_lamp", "Town", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.1)
    for d in np.arange(a + 14.0 * g, b - 6.0 * g, 23.0 * g):
        side = -1.0 if int(d / (23.0 * g)) % 2 else 1.0
        q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 0.8 * g)
        prop = ("dg_barrels", "haybale")[int(p.rng.integers(2))]
        p.place(prop, "Town Street", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-30, 30), p.r(0.9, 1.1), 0.1)
    _backyards(ctx)


def _backyards(ctx) -> None:
    """A second row of water towers and wagons behind the houses on both sides of the street, and barrels and hay in
    the yards."""
    p = ctx.props
    x0, z0, x1, z1 = TOWN_BOX
    for z in np.arange(z0 + 30.0, z1 - 10.0, 29.0):
        for x in (x0 + 14.0, x1 + 8.0):
            prop = ("dg_watertower", "dg_wagon")[int(p.rng.integers(2))]
            p.place(prop, "Town Backyards", x + p.r(-4, 4), z + p.r(-6, 6), p.r(0, 360), p.r(0.9, 1.1), 1.0)
    p.scatter("dg_barrels", "Town Backyards", 10, (x0, z0 + 20, x0 + 30, z1 - 10), (0.9, 1.1), 0.5)
    p.scatter("dg_barrels", "Town Backyards", 10, (x1 - 6, z0 + 20, x1 + 22, z1 - 10), (0.9, 1.1), 0.5)
    p.scatter("haybale", "Town Backyards", 12, (x0, z0 + 20, x1 + 22, z1 - 10), (0.9, 1.15), 0.5)


def start_area(ctx) -> None:
    """Tyre walls and barrels just past the finish line, where the town gives way to the highway."""
    p, road, f = ctx.props, ctx.world.main, ctx.world.finish
    g = ctx.world.track.size
    s = road.spline
    for k in np.arange(6.0, 40.0, 2.4) * g:
        for side in (-1.0, 1.0):
            q = s.point(f + k) + s.right(f + k) * side * (float(road.barrier_at(f + k)) + 0.9 * g)
            p.place("tires", "Start", q[0], q[2], p.r(0, 360), p.r(0.95, 1.05), 0.1)
    for k, side in ((46.0, -1.0), (52.0, 1.0), (60.0, -1.0)):
        q = s.point(f + k * g) + s.right(f + k * g) * side * (float(road.barrier_at(f + k * g)) + 2.0 * g)
        p.place("dg_barrels", "Start", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.2)


def ranch(ctx) -> None:
    """The ranch yard above the creek with its wind pump, and cows grazing along the water."""
    p, world = ctx.props, ctx.world
    g = world.track.size
    water = next(w for w in world.waters if w.spec.name == "Creek")
    reach = water.spec.half + water.spec.bank

    def ring(lo: float, hi: float):
        return lambda x, z: lo < float(water.distance(np.array([[x, z]]))[0]) < hi

    cx, cz = RANCH
    for prop, dx, dz, yaw, scale in (("dg_windpump", -4.0, 23.0, None, 1.1), ("dg_watertower", 16.0, 22.0, p.r(0, 360), 1.0),
                                     ("dg_wagon", 30.0, 6.0, p.r(0, 360), 1.0), ("dg_barrels", 25.0, 15.0, p.r(0, 360), 1.0)):
        x, z = cx + dx * g, cz + dz * g
        p.place(prop, "Ranch", x, z, p.face_road(x, z) if yaw is None else yaw, scale, 1.0)
    for _ in range(16):
        a = p.r(0, 2 * np.pi)
        x, z = cx + (6.0 + np.cos(a) * p.r(3, 9)) * g, cz + (32.0 + np.sin(a) * p.r(2, 6)) * g
        p.place("haybale", "Ranch", x, z, p.r(0, 360), p.r(0.9, 1.15), 0.2)
    p.scatter("cow", "Ranch", 9, (cx - 70, cz - 60, cx + 70, cz + 50), (0.95, 1.1), 1.0, ring(reach + 1.0, reach + 24.0))
    p.scatter("tree_round", "Ranch", 4, (cx - 60, cz - 50, cx + 60, cz + 50), (0.8, 1.1), 1.5, ring(reach + 5.0, reach + 16.0))
    p.scatter("bush", "Ranch", 10, (cx - 60, cz - 50, cx + 60, cz + 50), (0.9, 1.4), 0.5, ring(reach + 0.5, reach + 12.0))


def trail_ends(ctx) -> None:
    """A broken-down wagon and barrels near each end of the trails beside the railroad, off the road."""
    p = ctx.props
    g = ctx.world.track.size
    for sc in ctx.world.shortcuts:
        s = sc.spline
        for d, side in ((26.0 * g, 1.0), (s.length - 26.0 * g, -1.0)):
            q = s.point(d) + s.right(d) * side * (float(sc.barrier_at(d)) + 3.0 * g)
            p.place("dg_wagon", "Trails", q[0], q[2], p.face_road(q[0], q[2]) + 70.0, 1.0, 0.5)
            q = s.point(d + 7.0 * g) + s.right(d + 7.0 * g) * side * (float(sc.barrier_at(d + 7.0 * g)) + 1.2 * g)
            p.place("dg_barrels", "Trails", q[0], q[2], p.r(0, 360), 1.0, 0.2)


def corners(ctx, count: int = 4) -> None:
    """Tyre stacks on the outside of the sharpest highway bends."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    s = road.spline
    ds = np.arange(0.0, s.length, 2.0)
    k = np.abs(s.curvature(ds))
    peaks = []
    for i in np.argsort(-k):
        d = float(ds[i])
        if road.zone(d).item() == "trail" and all(min(abs(d - e), s.length - abs(d - e)) > 60 for e in peaks):
            peaks.append(d)
        if len(peaks) == count:
            break
    for d in peaks:
        side = -1.0 if float(s.curvature(d)) > 0 else 1.0
        for j in range(-4, 5):
            dd = d + j * 2.4 * g
            q = s.point(dd) + s.right(dd) * side * (float(road.barrier_at(dd)) + 1.0 * g)
            p.place("tires", "Tire Stacks", q[0], q[2], p.r(0, 360), p.r(0.95, 1.05), 0.1)


def cacti(ctx) -> None:
    """Saguaros near the roads, where drivers see them, and scattered across the rest of the desert floor."""
    p, world, terrain = ctx.props, ctx.world, ctx.terrain
    x0, z0, x1, z1 = TOWN_BOX

    def floor(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        if x0 < x < x1 and z0 < z < z1:
            return False
        if np.hypot(x - RANCH[0], z - RANCH[1]) < 45:
            return False
        return terrain.normal_at(q)[0][1] > 0.95 and world.natural(q)[0] < 22.0

    def near(x: float, z: float) -> bool:
        return floor(x, z) and world.clearance(np.array([[x, z]]))[0] < 28.0

    p.scatter("dg_cactus", "Cacti", 260, _area(ctx), (0.8, 1.3), 2.0, near)
    p.scatter("dg_cactus", "Cacti", 140, _area(ctx), (0.8, 1.35), 3.0, floor)


def ground_cover(ctx) -> None:
    """Scrub clumps on the sand and reeds round the waterhole, with a few dry and muddy patches on the ground."""
    world, terrain, rng, fol = ctx.world, ctx.terrain, ctx.rng, ctx.foliage
    x0, z0, x1, z1 = _area(ctx)
    pts = np.stack([rng.uniform(x0, x1, 16000), rng.uniform(z0, z1, 16000)], 1)
    i, j = terrain.cell_of(pts)
    keep = (world.clearance(pts) > 0.6) & (world.water_distance(pts) > 2.5) & (terrain.material[i, j] == 0)
    scrub = pts[keep & _clear_of_props(ctx, pts, 0.6)][:5200]
    tints = np.clip(rng.uniform(0.82, 1.05, (len(scrub), 1)) * np.array([1.0, 0.97, 0.9]), 0, 1)
    fol.clumps("Scrub", "Scrub", scrub, (0.8, 1.6), (0.5, 1.1), tints)
    fol.clumps("Reeds", "Reeds", _bank_points(world, rng), (0.8, 1.3), (1.0, 1.6))
    spots = np.stack([rng.uniform(x0, x1, 2000), rng.uniform(z0, z1, 2000)], 1)
    i, j = terrain.cell_of(spots)
    ok = (world.clearance(spots) > 1.0) & (world.water_distance(spots) > 3.0) & (terrain.material[i, j] == 0)
    spots = spots[ok & _clear_of_props(ctx, spots, 1.0)]
    tints = world.track.tint(spots, terrain.surface(spots))
    fol.patches("Patches", "Patch_Dry", spots[:180], (4.0, 10.0), tints[:180])
    cx, cz = RANCH
    mud = np.stack([cx + rng.uniform(-40, 40, 200), cz + rng.uniform(-30, 30, 200)], 1)
    dist = world.water_distance(mud)
    mud = mud[(dist > 1.0) & (dist < 12.0) & (world.clearance(mud) > 1.0) & _clear_of_props(ctx, mud, 1.0)][:16]
    fol.patches("Patches", "Patch_Mud", mud, (2.5, 5.5), world.track.tint(mud, terrain.surface(mud)))


def _clear_of_props(ctx, pts: np.ndarray, margin: float) -> np.ndarray:
    ok = np.ones(len(pts), bool)
    for x, z, r in ctx.props.occupied:
        ok &= (pts[:, 0] - x) ** 2 + (pts[:, 1] - z) ** 2 > (r + margin) ** 2
    return ok


def _bank_points(world, rng) -> np.ndarray:
    """Points along the banks of the wet waters, leaving out those under a bridge or on a road."""
    out = []
    for water in (w for w in world.waters if w.spec.material):
        s, half = water.spline, water.spec.half
        for d in np.arange(0.0, s.length, 1.8):
            c, r = s.point(d), s.right(d)
            for side in (-1, 1):
                out.append((c + r * side * (half + rng.uniform(-0.8, 0.8)))[[0, 2]])
        for d, back in ((0.0, -1.0), (s.length, 1.0)):
            c, r, t = s.point(d), s.right(d), s.tangent(d) * back
            for a in np.linspace(0.2, np.pi - 0.2, 8):
                out.append((c + (r * np.cos(a) + t * np.sin(a)) * (half + rng.uniform(-0.8, 0.8)))[[0, 2]])
    pts = np.array(out)
    return pts[world.clearance(pts) > 0.5]
