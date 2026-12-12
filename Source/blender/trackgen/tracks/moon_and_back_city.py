# myoo-ignore: comments-in-file-header
"""The city of To Moon and Back: glass towers along Skyline Boulevard and round the skyway, the glass tube over the
skyway, the neon arcade, street lamps and hologram signs, the park's trees and footbridges, Portal Plaza, the
backdrop of towers and skyline cards round the city, and the hover cars and drones flying overhead. Offsets beside the
roads are times Track.size like the props, the buildings are in the layout's metres."""
import numpy as np

from ..meshdata import MeshData

SHADE = {"mb_kiosk": 0.3, "mb_tree": 0.3, "mb_robot": 0.12}
FACADE_TILE = 40.0        # metres of facade per texture tile (13 storeys)
TOWER_WALL = 30.0         # height of a tower's wall collision
HOLO_SIGNS = 4            # signs side by side in the hologram texture
UP = np.array([0.0, 1.0, 0.0])
# Tints of the towers' glass (the facade material takes vertex colour), from the texture's blue to teal, violet and
# silver.
GLASS_TINTS = ((1.0, 1.0, 1.0), (0.75, 1.05, 1.0), (1.05, 0.85, 1.1), (1.1, 1.1, 1.05), (0.85, 0.95, 1.1))


def build(ctx) -> None:
    ctx.shade.update(SHADE)
    t = ctx.world.track
    towers = MeshData("Towers", [t.mat("TowerWindows"), t.mat("Roof"), t.mat("Neon_Cyan"), t.mat("Neon_Pink"), t.mat("Steel")])
    holo = MeshData("HoloSigns", [t.mat("HoloNeon")])
    walls = MeshData("COL_TowerWalls", ["COL"])
    city = _City(ctx, towers, holo, walls)
    glass_tube(ctx)
    arcade(ctx, city)
    city.boulevard()
    city.skyway()
    city.plaza()
    city.blocks()
    city.backdrop()
    # The return plaza faces the edge of town in reverse. Leave room between the pylons for the hoop.
    for z in t.CROSSINGS:
        for side in (-1, 1):
            for offset, height in ((48, 62), (82, 91), (116, 72)):
                city.tower(0, z + side * offset, 24, 22, height, 0, 6)
    street_lamps(ctx)
    park(ctx)
    street_props(ctx)
    skyline_cards(ctx)
    hover_traffic(ctx)
    taxi_stops(ctx)
    ctx.details += [towers, holo]
    ctx.walls.append(walls)


def _yaw_of(direction: np.ndarray) -> float:
    return float(np.arctan2(direction[0], direction[2]))


def _frame(yaw: float) -> tuple[np.ndarray, np.ndarray]:
    """Unit vectors across (x) and along (z) a footprint turned by yaw (radians)."""
    along = np.array([np.sin(yaw), 0.0, np.cos(yaw)])
    across = np.array([along[2], 0.0, -along[0]])
    return across, along


class _City:
    """Places towers along the streets and behind the skyline, clear of the transfer lanes."""

    def __init__(self, ctx, mesh: MeshData, holo: MeshData, walls: MeshData):
        self.ctx = ctx
        self.world = ctx.world
        self.t = ctx.world.track
        self.mesh = mesh
        self.holo = holo
        self.walls = walls
        self.rng = np.random.default_rng(20261209)
        self.count = 0

    def free(self, x: float, z: float, radius: float, gap: float) -> bool:
        q = np.array([[x, z]])
        t = self.t
        if x + radius > 20:
            return False
        (x0, z0), (w, h) = t.terrain_min, t.terrain_size
        if not (x0 + radius < x < x0 + w - radius and z0 + radius < z < z0 + h - radius):
            return False
        return (self.world.clearance(q)[0] > radius + gap and self.world.water_distance(q)[0] > radius + 4.0
                and self.ctx.props.free(x, z, radius))

    def tower(self, x: float, z: float, width: float, depth: float, height: float, yaw: float, gap: float,
              sign_towards: np.ndarray | None = None) -> bool:
        radius = float(np.hypot(width, depth)) / 2
        if not self.free(x, z, radius, gap):
            return False
        rng = self.rng
        base = float(self.ctx.terrain.surface(np.array([[x, z]]))[0]) - 1.0
        across, along = _frame(yaw)
        kind = rng.choice(("box", "stepped", "round"), p=(0.45, 0.35, 0.2))
        c = np.array([x, base, z])
        top = base + height
        tint = GLASS_TINTS[int(rng.integers(len(GLASS_TINTS)))]
        if kind == "round":
            r = min(width, depth) / 2
            _prism(self.mesh, c, r, base, top, 12, yaw, tint)
            _neon_ring(self.mesh, c, r + 0.3, top - 4.0, 2 if rng.random() < 0.5 else 3, 12, yaw)
            radius = r
        else:
            tiers = 1 if kind == "box" else int(rng.integers(2, 4))
            tops = [base + height * f for f in ((1.0,), (0.6, 1.0), (0.45, 0.75, 1.0))[tiers - 1]]
            w, d, y = width, depth, base
            for k, tier_top in enumerate(tops):
                _block(self.mesh, c, across * w / 2, along * d / 2, y, tier_top, tint)
                _neon_band(self.mesh, c, across * (w / 2 + 0.3), along * (d / 2 + 0.3), tier_top - 3.0, 2 + k % 2)
                y, w, d = tier_top, w * 0.72, d * 0.72
        if rng.random() < 0.55:
            spire = height * rng.uniform(0.08, 0.18)
            self.mesh.box(4, np.array([x, top + spire / 2, z]), np.array([0.6, 0, 0]), np.array([0, spire / 2, 0]),
                          np.array([0, 0, 0.6]), uv_scale=4.0)
        if sign_towards is not None and rng.random() < 0.6:
            self.sign(c, across, along, width, depth, height, sign_towards)
        _footprint_wall(self.walls, c, across * width / 2, along * depth / 2)
        self.ctx.props.occupied.append((x, z, radius))
        self.count += 1
        return True

    def sign(self, c, across, along, width, depth, height, towards) -> None:
        """A hologram sign on the tower's face that looks most towards the road."""
        faces = ((across, depth, width), (-across, depth, width), (along, width, depth), (-along, width, depth))
        normal, face, extent = max(faces, key=lambda f: float(np.dot(f[0], towards)))
        side = np.cross(UP, normal)
        w = min(face * 0.7, 30.0)
        centre = c + normal * (extent / 2 + 1.2) + UP * self.rng.uniform(0.3, 0.6) * height
        _holo_quad(self.holo, centre, side * w / 2, w * 0.5, int(self.rng.integers(HOLO_SIGNS)))

    def along_road(self, zone: str, step: float, offset: tuple, size: tuple, height: tuple, sign: bool) -> None:
        """Towers beside the main road where it runs in zone, every step metres on both sides, offset metres beyond
        its barrier, facing it."""
        road = self.world.main
        s = road.spline
        g = self.t.size
        for d in np.arange(0.0, s.length, step):
            if road.zone(d).item() != zone:
                continue
            for side in (-1.0, 1.0):
                w, dd = self.rng.uniform(*size), self.rng.uniform(*size)
                gap = self.rng.uniform(*offset) * g
                out = s.right(d) * side
                q = s.point(d) + out * (float(road.barrier_at(d)) + gap + max(w, dd) * 0.72)
                self.tower(q[0], q[2], w, dd, self.rng.uniform(*height), _yaw_of(s.tangent(d)), gap * 0.8, -out if sign else None)

    def boulevard(self) -> None:
        self.along_road("boulevard", 30.0, (5.0, 10.0), (22.0, 40.0), (60.0, 170.0), True)
        self.along_road("city", 34.0, (5.0, 10.0), (22.0, 38.0), (50.0, 130.0), True)

    def skyway(self) -> None:
        """Towers crowding close to the skyway on alternate sides, so it weaves between them."""
        self.along_road("skyway", 36.0, (3.0, 6.0), (22.0, 34.0), (70.0, 190.0), True)

    def plaza(self) -> None:
        """A ring of low towers round Portal Plaza, clear of its open paving."""
        self.along_road("plaza", 30.0, (36.0, 44.0), (24.0, 34.0), (40.0, 90.0), True)

    def blocks(self, count: int = 160) -> None:
        """Towers filling the city blocks between the roads."""
        t, rng = self.t, self.rng
        (x0, z0), (w, h) = t.terrain_min, t.terrain_size
        for _ in range(count * 25):
            if self.count >= 260:
                break
            x, z = rng.uniform(x0 + 20, 0), rng.uniform(z0 + 20, z0 + h - 20)
            if z < -440.0:
                continue
            self.tower(x, z, rng.uniform(22, 44), rng.uniform(22, 44), rng.uniform(40, 150), rng.uniform(0, np.pi), 10.0)

    def backdrop(self) -> None:
        """Tall towers along the terrain's edge, the city's skyline from the track."""
        t, rng = self.t, self.rng
        (x0, z0), (w, h) = t.terrain_min, t.terrain_size
        per = 2 * (w + h)
        for s in np.arange(0.0, per, 46.0):
            s += rng.uniform(-8, 8)
            if s < w:
                x, z = x0 + s, z0 + 26.0
            elif s < w + h:
                x, z = x0 + w - 26.0, z0 + s - w
            elif s < 2 * w + h:
                x, z = x0 + w - (s - w - h), z0 + h - 26.0
            else:
                x, z = x0 + 26.0, z0 + h - (s - 2 * w - h)
            self.tower(x, z, rng.uniform(26, 44), rng.uniform(26, 44), rng.uniform(110, 260), rng.uniform(0, np.pi), 8.0)


def _block(mesh: MeshData, c, ax, az, bottom: float, top: float, tint) -> None:
    """Facade walls and a roof of a box tower, its windows tiled in storeys from the ground."""
    corners = [c + ax + az, c - ax + az, c - ax - az, c + ax - az]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        out = (a + b) / 2 - c
        out[1] = 0.0
        length = float(np.linalg.norm(b - a))
        u0 = float(np.dot(a - c, np.cross(UP, out / max(np.linalg.norm(out), 1e-9))))
        quad = [np.array([a[0], bottom, a[2]]), np.array([a[0], top, a[2]]), np.array([b[0], top, b[2]]), np.array([b[0], bottom, b[2]])]
        uvs = ((u0 / FACADE_TILE, bottom / FACADE_TILE), (u0 / FACADE_TILE, top / FACADE_TILE),
               ((u0 + length) / FACADE_TILE, top / FACADE_TILE), ((u0 + length) / FACADE_TILE, bottom / FACADE_TILE))
        _face(mesh, 0, quad, uvs, out, tint)
    roof = [np.array([q[0], top, q[2]]) for q in corners]
    _face(mesh, 1, roof, [(q[0] / 12.0, q[2] / 12.0) for q in roof], UP)


def _prism(mesh: MeshData, c, r: float, bottom: float, top: float, sides: int, yaw: float, tint) -> None:
    ring = [c + np.array([np.cos(a) * r, 0.0, np.sin(a) * r]) for a in yaw + np.linspace(0, 2 * np.pi, sides + 1)]
    u = 0.0
    for a, b in zip(ring[:-1], ring[1:]):
        length = float(np.linalg.norm(b - a))
        out = (a + b) / 2 - c
        quad = [np.array([a[0], bottom, a[2]]), np.array([a[0], top, a[2]]), np.array([b[0], top, b[2]]), np.array([b[0], bottom, b[2]])]
        uvs = ((u / FACADE_TILE, bottom / FACADE_TILE), (u / FACADE_TILE, top / FACADE_TILE),
               ((u + length) / FACADE_TILE, top / FACADE_TILE), ((u + length) / FACADE_TILE, bottom / FACADE_TILE))
        _face(mesh, 0, quad, uvs, out, tint)
        u += length
    centre = mesh.vertex((c[0], top, c[2]), UP, (c[0] / 12.0, c[2] / 12.0))
    for a, b in zip(ring[:-1], ring[1:]):
        ia = mesh.vertex((a[0], top, a[2]), UP, (a[0] / 12.0, a[2] / 12.0))
        ib = mesh.vertex((b[0], top, b[2]), UP, (b[0] / 12.0, b[2] / 12.0))
        _tri_facing(mesh, 1, centre, ia, ib, UP)


def _neon_band(mesh: MeshData, c, ax, az, y: float, slot: int) -> None:
    corners = [c + ax + az, c - ax + az, c - ax - az, c + ax - az]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        out = (a + b) / 2 - c
        out[1] = 0.0
        quad = [np.array([a[0], y, a[2]]), np.array([a[0], y + 0.9, a[2]]), np.array([b[0], y + 0.9, b[2]]), np.array([b[0], y, b[2]])]
        _face(mesh, slot, quad, ((0, 0), (0, 1), (1, 1), (1, 0)), out)


def _neon_ring(mesh: MeshData, c, r: float, y: float, slot: int, sides: int, yaw: float) -> None:
    ring = [c + np.array([np.cos(a) * r, 0.0, np.sin(a) * r]) for a in yaw + np.linspace(0, 2 * np.pi, sides + 1)]
    for a, b in zip(ring[:-1], ring[1:]):
        quad = [np.array([a[0], y, a[2]]), np.array([a[0], y + 0.9, a[2]]), np.array([b[0], y + 0.9, b[2]]), np.array([b[0], y, b[2]])]
        _face(mesh, slot, quad, ((0, 0), (0, 1), (1, 1), (1, 0)), (a + b) / 2 - c)


def _face(mesh: MeshData, slot: int, quad, uvs, want, col=(1.0, 1.0, 1.0)) -> None:
    """A flat quad turned so its front faces towards want."""
    a, b, c, d = (np.asarray(q, float) for q in quad)
    n = np.cross(b - a, c - a)
    if np.dot(n, want) < 0:
        a, b, c, d = d, c, b, a
        uvs = uvs[::-1]
    mesh.flat_quad(slot, (a, b, c, d), uvs, col)


def _tri_facing(mesh: MeshData, slot: int, a: int, b: int, c: int, want) -> None:
    pa, pb, pc = (np.array(mesh.v[i]) for i in (a, b, c))
    if np.dot(np.cross(pb - pa, pc - pa), want) < 0:
        b, c = c, b
    mesh.tri(slot, a, b, c)


def _footprint_wall(walls: MeshData, c, ax, az) -> None:
    corners = [c + ax + az, c - ax + az, c - ax - az, c + ax - az]
    lo, hi = UP * -1.0, UP * TOWER_WALL
    for a, b in zip(corners, corners[1:] + corners[:1]):
        walls.flat_quad(0, (a + lo, a + hi, b + hi, b + lo), ((0, 0),) * 4)
        walls.flat_quad(0, (b + lo, b + hi, a + hi, a + lo), ((0, 0),) * 4)


def _holo_quad(mesh: MeshData, centre, half_side, height: float, k: int) -> None:
    """A hologram sign, the k-th of the texture's signs, seen from both sides (the material draws both)."""
    u0, u1 = k / HOLO_SIGNS, (k + 1) / HOLO_SIGNS
    up = UP * height / 2
    n = np.cross(half_side, UP)
    n = n / max(np.linalg.norm(n), 1e-9)
    ids = [mesh.vertex(q, n, uv) for q, uv in ((centre - half_side - up, (u0, 0)), (centre - half_side + up, (u0, 1)),
                                               (centre + half_side + up, (u1, 1)), (centre + half_side - up, (u1, 0)))]
    mesh.quad(0, *ids)


def _main_span(road, zone: str) -> tuple[float, float]:
    a, b, _ = next(zn for zn in road.zones if zn[2] == zone)
    return a, b


def glass_tube(ctx) -> None:
    """A glass tube over the highest stretch of the skyway: an arch of glass panes from barrier to barrier between
    steel ribs."""
    world, t = ctx.world, ctx.world.track
    g = t.size
    road = world.main
    s = road.spline
    a, b = _main_span(road, "skyway")
    ds = np.arange(a, b, 2.0)
    high = ds[s.point(ds)[:, 1] > t.SKYWAY_Y - 0.5]
    start, end = float(high[0]) + 10.0 * g, float(high[-1]) - 6.0 * g
    mesh = MeshData("GlassTube", [t.mat("Glass"), t.mat("Steel")])
    frame = MeshData("TubeFrame", [t.mat("Steel"), t.mat("Neon_Cyan")])
    steps = 12
    rows = []
    for d in np.arange(start, end + 0.1, 3.0 * g):
        c, right = s.point(d), s.right(d)
        radius = float(road.barrier_at(d)) + 0.8 * g
        rows.append([c + right * np.cos(np.pi * k / steps) * radius + UP * (np.sin(np.pi * k / steps) * radius * 0.85 - 0.3)
                     for k in range(steps + 1)])
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for k in range(steps):
            quad = [r0[k], r0[k + 1], r1[k + 1], r1[k]]
            mid = np.mean(quad, axis=0)
            centre = (r0[0] + r0[-1]) / 2
            _face(mesh, 0, quad, ((0, 0), (1, 0), (1, 1), (0, 1)), centre - mid)
    for j, row in enumerate(rows):
        if j % 3:
            continue
        for k in range(steps):
            frame.beam(0, row[k], row[k + 1], 0.5 * g, -0.25 * g, 0.5 * g, 2.0 * g)
        frame.beam(1, row[steps // 2] + UP * 0.1, row[steps // 2 + 1] + UP * 0.1, 0.3 * g, 0.2 * g, 0.12 * g, 1.0)
    for k in (0, steps):
        for r0, r1 in zip(rows[:-1], rows[1:]):
            frame.beam(0, r0[k], r1[k], 0.4 * g, -0.2 * g, 0.4 * g, 2.0 * g)
    ctx.details += [mesh, frame]


def arcade(ctx, city: _City) -> None:
    """The neon arcade: shop fronts on both sides of the road, a roof over it on steel arches with neon strips under
    the beams and along the shop fronts, and an entrance gate with a hologram sign at each end."""
    world, t, p = ctx.world, ctx.world.track, ctx.props
    g = t.size
    road = world.main
    s = road.spline
    a, b = _main_span(road, "arcade")
    m = t.mat
    mesh = MeshData("Arcade", [m("ArcadeRoof"), m("Steel"), m("Neon_Pink"), m("Neon_Cyan"), m("ShopWindow"), m("Wall")])
    roof_y = 11.0 * g
    prev = None
    ds = np.arange(a, b + 0.1, 2.5 * g)
    for k, d in enumerate(ds):
        c, right = s.point(d), s.right(d)
        front = float(road.barrier_at(d)) + 2.2 * g
        y = c[1]
        left, rt = c - right * front, c + right * front
        row = (left, rt, y)
        if prev is not None:
            pl, pr, py = prev
            for side, (q0, q1) in ((-1.0, (pl, left)), (1.0, (pr, rt))):
                inward = -right * side
                quad = [q0 + UP * (py - q0[1] - 0.5), q0 + UP * (py - q0[1] + roof_y * 0.72), q1 + UP * (y - q1[1] + roof_y * 0.72),
                        q1 + UP * (y - q1[1] - 0.5)]
                length = float(np.linalg.norm(q1 - q0))
                u0 = (d - a) / (12.0 * g)
                _face(mesh, 4, quad, ((u0, 0), (u0, 1), (u0 + length / (12.0 * g), 1), (u0 + length / (12.0 * g), 0)), inward)
                back0, back1 = q0 - inward * 8.0 * g, q1 - inward * 8.0 * g
                mesh.beam(5, (q0 + back0) / 2 + UP * (py - q0[1] - 0.5), (q1 + back1) / 2 + UP * (y - q1[1] - 0.5), 8.0 * g - 0.2,
                          0.0, roof_y + 0.6 * g, 3.0 * g, ends=False)
                strip = [q0 + inward * 0.2 + UP * (py - q0[1] + roof_y * 0.72), q0 + inward * 0.2 + UP * (py - q0[1] + roof_y * 0.72 + 0.6 * g),
                         q1 + inward * 0.2 + UP * (y - q1[1] + roof_y * 0.72 + 0.6 * g), q1 + inward * 0.2 + UP * (y - q1[1] + roof_y * 0.72)]
                _face(mesh, 3, strip, ((0, 0), (0, 1), (1, 1), (1, 0)), inward)
            roof = [pl + UP * (py - pl[1] + roof_y), pr + UP * (py - pr[1] + roof_y), rt + UP * (y - rt[1] + roof_y), left + UP * (y - left[1] + roof_y)]
            uv = [(q[0] / (8.0 * g), q[2] / (8.0 * g)) for q in roof]
            _face(mesh, 0, roof, uv, -UP)
            _face(mesh, 0, [q + UP * 0.6 * g for q in roof], uv, UP)
        if k % 5 == 0:
            span = [left + UP * (y - left[1] + roof_y * 0.72), c + UP * (roof_y - 0.4 * g), rt + UP * (y - rt[1] + roof_y * 0.72)]
            mesh.beam(1, span[0], span[1], 0.6 * g, -0.6 * g, 0.6 * g, 2.0 * g)
            mesh.beam(1, span[1], span[2], 0.6 * g, -0.6 * g, 0.6 * g, 2.0 * g)
            mesh.beam(2, span[0] - UP * 0.75 * g, span[1] - UP * 0.75 * g, 0.25 * g, 0.0, 0.18 * g, 1.0)
            mesh.beam(2, span[1] - UP * 0.75 * g, span[2] - UP * 0.75 * g, 0.25 * g, 0.0, 0.18 * g, 1.0)
            for q in (left, rt):
                mesh.box(1, q + UP * (y - q[1] + roof_y * 0.36), right * 0.35 * g, UP * roof_y * 0.38, s.tangent(d) * 0.35 * g, uv_scale=2.0 * g)
        prev = row
        for side in (-1.0, 1.0):
            q = c + right * side * (float(road.barrier_at(d)) + 2.2 * g)
            p.occupied.append((float(q[0]), float(q[2]), 10.0 * g))
    for d in (a, b):
        c, right = s.point(d), s.right(d)
        _holo_quad(city.holo, c + UP * (roof_y + 7.0 * g), right * 16.0 * g, 9.0 * g, 2)
    ctx.details.append(mesh)
    movers = ctx.layout.setdefault("movers", [])
    for k in range(3):
        d0 = a + (b - a) * (0.2 + 0.3 * k)
        keys = []
        for j, f in enumerate(np.linspace(0.0, 1.0, 13)[:-1]):
            ang = 2 * np.pi * f
            dd = d0 + np.sin(ang) * 30.0 * g
            q = s.point(dd) + s.right(dd) * np.cos(ang) * 6.0 * g + UP * (6.5 * g + 0.8 * np.sin(3 * ang))
            keys.append([float(j * 1.5), *map(float, q)])
        movers.append({"name": f"ArcadeDrone{k}", "prefab": "mb_drone", "scale": g * 1.4, "period": 18.0, "keys": keys, "hazard": None})


def street_lamps(ctx) -> None:
    """Slim steel lamp posts with glowing heads along the boulevard, the portal approaches and the park."""
    world, t = ctx.world, ctx.world.track
    g = t.size
    road = world.main
    s = road.spline
    mesh = MeshData("StreetLamps", [t.mat("Steel"), t.mat("Lamp")])
    for d in np.arange(0.0, s.length, 28.0 * g):
        zone = road.zone(d).item()
        if zone not in ("boulevard", "city", "park"):
            continue
        for side in (-1.0, 1.0):
            out = s.right(d) * side
            foot = s.point(d) + out * (float(road.barrier_at(d)) + 1.2 * g)
            ground = float(ctx.terrain.surface(foot[[0, 2]][None])[0])
            foot[1] = ground
            if not ctx.props.free(foot[0], foot[2], 0.8 * g):
                continue
            height = 8.0 * g
            mesh.box(0, foot + UP * height / 2, out * 0.18 * g, UP * height / 2, s.tangent(d) * 0.18 * g, uv_scale=2.0 * g)
            arm = foot + UP * height - out * 2.0 * g
            mesh.beam(0, foot + UP * height, arm, 0.25 * g, -0.12 * g, 0.24 * g, 2.0 * g)
            mesh.box(1, arm - UP * 0.3 * g, out * 0.9 * g, UP * 0.18 * g, s.tangent(d) * 0.45 * g, uv_scale=g)
            ctx.props.occupied.append((float(foot[0]), float(foot[2]), 1.0 * g))
    ctx.details.append(mesh)


def park(ctx) -> None:
    """Futuristic trees along the park road and on its lawns, robots tending them, kiosks, and arched footbridges over
    the canal."""
    world, t, p = ctx.world, ctx.world.track, ctx.props
    g = t.size
    road = world.main
    s = road.spline
    a, b = _main_span(road, "park")
    for d in np.arange(a, b, 11.0 * g):
        for side in (-1.0, 1.0):
            q = s.point(d + p.r(-3, 3) * g) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(2.0, 5.0) * g)
            p.place("mb_tree", "Park Trees", q[0], q[2], p.r(0, 360), p.r(0.9, 1.25), 0.5)
    (x0, z0), (w, _) = t.terrain_min, t.terrain_size

    def lawn(x: float, z: float) -> bool:
        return z < -420.0 and world.water_distance(np.array([[x, z]]))[0] > 3.0

    area = (x0 + 30, z0 + 30, 0, -420.0)
    p.scatter("mb_tree", "Park Lawns", 120, area, (0.9, 1.4), 2.0 * g, lawn)
    p.scatter("mb_robot", "Park Robots", 10, area, (0.9, 1.1), 1.0, lawn)
    p.scatter("mb_kiosk", "Park Kiosks", 6, area, (0.9, 1.1), 2.0 * g, lawn)
    canal = world.waters[0]
    mesh = MeshData("Footbridges", [t.mat("Steel"), t.mat("Glass"), t.mat("Neon_Cyan")])
    cs = canal.spline
    for d in np.arange(120.0, cs.length - 100.0, 210.0):
        c = cs.point(d)
        across = np.array([-cs.tangent(d)[2], 0.0, cs.tangent(d)[0]])
        span = canal.spec.half + canal.spec.bank + 2.0
        along = cs.tangent(d)
        ground = float(ctx.terrain.surface(np.array([(c + across * span)[[0, 2]], (c - across * span)[[0, 2]]])).max())
        pts = [c + across * span * u + UP * (ground + 0.2 + 2.6 * (1 - u * u) - c[1]) for u in np.linspace(-1, 1, 9)]
        for q0, q1 in zip(pts[:-1], pts[1:]):
            for side in (-1.0, 1.0):
                mesh.beam(0, q0 + along * side * 2.2, q1 + along * side * 2.2, 0.3, -0.4, 0.4, 2.0)
                mesh.beam(1, q0 + along * side * 2.2, q1 + along * side * 2.2, 0.12, 0.0, 1.2, 2.0)
                mesh.beam(2, q0 + along * side * 2.2 + UP * 1.2, q1 + along * side * 2.2 + UP * 1.2, 0.16, 0.0, 0.12, 1.0)
            _face(mesh, 0, [q0 - along * 2.2, q0 + along * 2.2, q1 + along * 2.2, q1 - along * 2.2],
                  ((0, 0), (1, 0), (1, 1), (0, 1)), UP)
        p.occupied.append((float(c[0]), float(c[2]), span))
    ctx.details.append(mesh)


def street_props(ctx) -> None:
    """Kiosks, robots, planted trees and drones along the boulevard and round Portal Plaza."""
    world, p = ctx.world, ctx.props
    g = world.track.size
    road = world.main
    s = road.spline
    for a, b, zone in road.zones:
        if zone not in ("boulevard", "plaza", "city"):
            continue
        step, reach = {"boulevard": (24.0, 5.0), "plaza": (14.0, 34.0), "city": (40.0, 5.0)}[zone]
        end = b if b > a else b + s.length
        for d in np.arange(a + 6.0 * g, end, step * g):
            for side in (-1.0, 1.0):
                q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(1.5, reach) * g)
                if p.rng.random() < 0.35 or q[0] > world.track.CITY_GATE - 14:
                    continue
                prop = ("mb_kiosk", "mb_robot", "mb_tree", "mb_robot")[int(p.rng.integers(4))]
                p.place(prop, "City Street", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-25, 25), p.r(0.9, 1.15), 0.5)
    a, b = _main_span(road, "plaza")
    for d in np.linspace(a, b, 5):
        for side in (-1.0, 1.0):
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(8.0, 24.0) * g)
            ground = float(ctx.terrain.surface(q[[0, 2]][None])[0])
            p.place("mb_drone", "Plaza Drones", q[0], q[2], p.r(0, 360), 1.4, 0.5, y=ground + p.r(5.0, 9.0) * g)


def skyline_cards(ctx) -> None:
    """Cut-out cards of a futuristic skyline in a ring beyond the terrain's edge, their feet sunk in the foothills."""
    t, rng = ctx.world.track, ctx.rng
    cx, cz = t.centre
    (x0, z0), (w, h) = t.terrain_min, t.terrain_size
    slot_name = t.mat("Skyline")
    count = 64
    for k in range(count):
        a = 2 * np.pi * (k + rng.uniform(-0.2, 0.2)) / count
        d = np.array([np.sin(a), np.cos(a)])
        edge = min(abs((x0 + w - cx) / d[0]) if d[0] > 1e-6 else abs((x0 - cx) / d[0]) if d[0] < -1e-6 else np.inf,
                   abs((z0 + h - cz) / d[1]) if d[1] > 1e-6 else abs((z0 - cz) / d[1]) if d[1] < -1e-6 else np.inf)
        r = edge + rng.uniform(90.0, 150.0)
        q = np.array([cx, cz]) + d * r
        if q[0] > 45:
            continue
        height = rng.uniform(150.0, 230.0)
        width = height * 2.6
        mesh = ctx.foliage.mesh("Skyline", q[0], q[1])
        u0 = rng.uniform(0, 1)
        mesh.card(mesh.slot(slot_name), np.array([q[0], -10.0, q[1]]), width / 2, height, float(a), (u0, u0 + 1.0),
                  (0.9, 0.92, 1.0))


def taxi_stops(ctx) -> None:
    """Two taxis descend over marked bays on opposite sides of the boulevard, then lift clear of the race."""
    t, road = ctx.world.track, ctx.world.main
    s = road.spline
    bays = MeshData("TaxiStops", [t.mat(m) for m in ("Steel", "Neon_Pink", "Neon_Cyan", "PadStripe")])
    for i, side in enumerate((-1, 1)):
        d = ctx.world.finish + 168 + i * 143
        c, f, r = s.point(d), s.tangent(d), s.right(d) * side
        lane = c + r * 6.7
        for k in (-1, 1):
            curb = c + r * (road.barrier_at(d) + 1.5) + f * k * 16
            bays.box(0, curb + UP * 6, r * 0.75, UP * 7, f * 0.75, uv_scale=3)
            bays.box(1+i, curb + UP * 11 - r * 5, r * 5.6, UP * 0.65, f * 0.7, uv_scale=3)
            bays.box(3, lane + f * k * 13 + UP * 0.06, r * 4.3, UP * 0.04, f * 1.1, uv_scale=2)
            ctx.props.occupied.append((curb[0], curb[2], 1.7))
        yaw = _yaw_of(f) * 0.5
        keys = []
        cycle = ((-22, 23), (-14, 14), (-9, 6), (-6, 1), (-1, 0.5), (5, 0.5), (9, 5), (14, 16), (22, 24), (0, 27))
        for j in range(len(cycle)):
            along, rise = cycle[(j + 4*i) % len(cycle)]
            q = lane + f * along + UP * rise
            keys.append([j * 0.92, *map(float, q), 0, float(np.sin(yaw)), 0, float(np.cos(yaw))])
        ctx.layout["movers"].append({"name": f"AirTaxi{i}", "prefab": "mb_hovercar", "scale": t.size, "yaw": t.HOVERCAR_YAW,
            "keys": keys, "period": len(keys) * 0.92, "hazard": "Touch", "aiAvoids": True,
            "sound": "mb_drive.ogg", "soundRange": [4, 38], "soundVolume": 0.56})
    ctx.details.append(bays)


def hover_traffic(ctx) -> None:
    """Hover cars flying long loops over the boulevard, the skyway, Portal Plaza and the park, out along one side of
    the road and back along the other, high over it and within its barriers, so they never fly through a tower. They
    are no hazard to the karts below."""
    t = ctx.world.track
    road = ctx.world.main
    s = road.spline
    g = t.size
    movers = ctx.layout.setdefault("movers", [])
    rng = np.random.default_rng(91)
    k = 0
    for zone, count in (("boulevard", 3), ("skyway", 2), ("park", 3)):
        a, b = _main_span(road, zone)
        end = b if b > a else b + s.length
        for j in range(count):
            span = rng.uniform(0.45, 0.7) * (end - a)
            d0 = a + rng.uniform(0.0, end - a - span)
            ds = np.linspace(d0, d0 + span, max(int(span / 20.0), 4))
            height = rng.uniform(26.0, 44.0) + (8.0 if zone == "skyway" else 0.0)
            lane = rng.uniform(3.0, 6.0) * g
            out = [s.point(d) + s.right(d) * lane + UP * height for d in ds]
            back = [s.point(d) - s.right(d) * lane + UP * (height + 6.0) for d in ds[::-1]]
            pts = np.array(out + back)
            if j % 2:
                pts = pts[::-1]
            speed = rng.uniform(26.0, 34.0)
            seg = np.linalg.norm(np.diff(np.vstack([pts, pts[:1]]), axis=0), axis=1)
            times = np.concatenate([[0.0], np.cumsum(seg)]) / speed
            keys = [[float(tm), *map(float, q)] for tm, q in zip(times[:-1], pts)]
            movers.append({"name": f"HoverCar{k}", "prefab": "mb_hovercar", "scale": g * 1.3, "yaw": t.HOVERCAR_YAW,
                           "period": float(times[-1]), "keys": keys, "hazard": None})
            k += 1
