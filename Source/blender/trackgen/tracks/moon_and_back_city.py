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
UP = np.array([0.0, 1.0, 0.0])
GLASS_TINTS = ((0.95, 0.97, 1), (0.54, 1, 0.83), (1, 0.58, 0.9), (0.68, 0.81, 1), (0.62, 0.59, 0.84))
# V bounds of two message ribbons, the light chase and the scan beam in mb_ticker.
EXPRESS, CLUB, CHASE, SCAN = (0.70, 0.99), (0.39, 0.68), (0.20, 0.36), (0.01, 0.17)


def build(ctx) -> None:
    ctx.shade.update(SHADE)
    city = _City(ctx)
    glass_tube(ctx)
    arcade(ctx, city)
    ctx.models["mb_movers"] = [_thrusters(city.t)]
    taxi_stops(ctx)
    _interchange(ctx)
    # Reserve the paired terminal sites and the airspace between them before filling the blocks.
    city.terminal("boulevard", 0.46, 0)
    city.terminal("interchange", 0.16, 1)
    city.terminal("interchange", 0.52, 2)
    city.terminal("interchange", 0.84, 3)
    city.terminal("skyway", 0.21, 4)
    city.terminal("spiral", 0.10, 5)
    city.terminal("spiral", 0.49, 6)
    city.terminal("spiral", 0.74, 7)
    city.terminal("express", 0.13, 8)
    city.terminal("express", 0.65, 9)
    city.terminal("express", 0.85, 10)
    _flyovers(ctx)
    for z in city.t.CROSSINGS:
        for side in (-1, 1):
            for offset, height in ((48, 86), (83, 163), (121, 104)):
                city.tower(-4, z + side * offset, 24, 22, height, 0, 6)
    city.streets()
    city.blocks()
    street_lamps(ctx)
    park(ctx)
    street_props(ctx)
    skyline_cards(ctx)
    hover_traffic(ctx)
    ctx.details.extend(city.chunks.values())
    ctx.walls.append(city.walls)
    ctx.layout.setdefault("noShadow", []).extend(["Skyline", "HoloSigns", "GlassTube", "IonThrusters"])


def _yaw_of(direction: np.ndarray) -> float:
    return float(np.arctan2(direction[0], direction[2]))


def _frame(yaw: float) -> tuple[np.ndarray, np.ndarray]:
    """Unit vectors across (x) and along (z) a footprint turned by yaw (radians)."""
    along = np.array([np.sin(yaw), 0.0, np.cos(yaw)])
    across = np.array([along[2], 0.0, -along[0]])
    return across, along


class _City:
    """Places towers along the streets and behind the skyline, clear of the transfer lanes."""

    def __init__(self, ctx):
        self.ctx = ctx
        self.world = ctx.world
        self.t = ctx.world.track
        self.chunks = {}
        self.walls = MeshData("COL_TowerWalls", ["COL"])
        self.rng = np.random.default_rng(20261209)
        road = self.world.main
        a, b = _main_span(road, "plaza")
        self.plaza = road.spline.point(np.linspace(a, b, 25))[:, [0, 2]]
        self.ads = 0

    def chunk(self, c, signs=False) -> MeshData:
        prefix = "HoloSigns" if signs else "Towers"
        key = f"{prefix}_{int(c[0] // 240)}_{int(c[2] // 240)}"
        if key not in self.chunks:
            slots = ("HoloNeon", "TickerNeon") if signs else (
                "TowerWindows", "Roof", "Neon_Cyan", "Neon_Pink", "Steel", "ShopWindow")
            self.chunks[key] = MeshData(key, [self.t.mat(m) for m in slots])
        return self.chunks[key]

    def free(self, x: float, z: float, radius: float, gap: float) -> bool:
        q = np.array([[x, z]])
        (x0, z0), (_, h) = self.t.terrain_min, self.t.terrain_size
        if not (x0 + radius < x < 14 - radius and z0 + radius < z < z0 + h - radius):
            return False
        # The nearest lane can be the transfer strip or skyway even inside the open end of the plaza.
        return (self.ctx.props.free(x, z, radius)
                and np.min(np.sum((self.plaza - q) ** 2, axis=1)) > (self.t.open_zones["plaza"] + radius + 1) ** 2
                and self.world.clearance(q)[0] > radius + gap
                and self.world.bound_clearance(q)[0] > radius + gap
                and self.world.water_distance(q)[0] > radius + 5)

    def tower(self, x, z, width, depth, height, yaw, gap, street=None, terminal=False) -> None:
        radius = float(np.hypot(width, depth)) / 2
        if not self.free(x, z, radius, gap):
            return
        rng = self.rng
        base = float(self.ctx.terrain.surface(np.array([[x, z]]))[0]) - 1.5
        c = np.array([x, base, z])
        mesh = self.chunk(c)
        across, along = _frame(yaw)
        ax, az = across * (width / 2), along * (depth / 2)
        top = base + height
        tint = GLASS_TINTS[int(rng.integers(len(GLASS_TINTS)))]
        neon = int(rng.integers(2, 4))
        kind = "twin" if terminal else rng.choice(("slab", "step", "twin", "spire"), p=(0.44, 0.28, 0.13, 0.15))
        if street is None and kind == "spire":
            _spire(mesh, c, min(width, depth) / 2, top, tint, neon)
        else:
            shoulder = top if kind == "slab" else base + height * (0.76 if terminal else 0.64)
            _block(mesh, c, ax, az, base, shoulder, tint)
            _neon_band(mesh, c, ax * 1.015, az * 1.015, shoulder - 2.8, neon)
            if kind == "step":
                _block(mesh, c + ax * 0.23, ax * 0.68, az * 0.75, shoulder, top, tint)
                _block(mesh, c + ax * 0.48, ax * 0.33, az * 0.54, top, top + height * 0.09, tint)
            elif kind == "twin":
                # A slot through the crown, with the lift lobbies joined at the penultimate floor.
                for side in (-1, 1):
                    q = c + az * side * 0.62
                    cap = top + (0.08 * height if side == 1 else 0)
                    _block(mesh, q, ax * 0.8, az * 0.28, shoulder, cap, tint)
                    _neon_band(mesh, q, ax * 0.82, az * 0.29, cap - 2, neon)
                mesh.box(1, c + UP * height * 0.94, ax * 0.57, UP * 2.4, az * 0.4, uv_scale=6)
            elif kind == "spire":
                _spire(mesh, c + UP * (shoulder - base), min(width, depth) * 0.43, top, tint, neon)
            if street is not None:
                normal, road_y = street
                front = c + normal * (width / 2)
                _podium(mesh, front, normal, depth, neon)
                if self.rng.random() < 0.72:
                    # Keep an ad down at driver height, including on the upper deck, on the full-width shaft.
                    size = min(depth * 0.74, shoulder - base - 16)
                    y = min(shoulder - size / 2 - 4, max(base + 12, road_y + 4) + size / 2)
                    panel = front + UP * (y - base) + normal * 0.9
                    self.poster(panel, normal, size, self.ads % 4, neon)
                    self.ads += 1
        _footprint_wall(self.walls, c, ax, az)
        self.ctx.props.occupied.append((x, z, radius))

    def poster(self, c, normal, size, art, neon) -> None:
        """A light box with separate image and animated sweep, readable from the street."""
        mesh, film = self.chunk(c), self.chunk(c, True)
        side = np.cross(normal, UP)
        half = size / 2
        mesh.box(1, c - normal * 0.5, side * (half + 0.65), UP * (half + 0.65), normal * 0.6, uv_scale=6)
        for k in (-1, 1):
            mesh.box(neon, c + side * k * (half + 0.35), side * 0.23, UP * (half + 0.3), normal * 0.27, uv_scale=size)
        _panel(film, 0, c + normal * 0.16, side * half, size, (0, 1), art / 4, 0.25)
        # Black between the moving sweeps leaves the stationary artwork visible.
        _panel(film, 1, c + normal * 0.23, side * half, size, SCAN, art * 0.37, 0.7, skew=0.18)
        if self.ads % 3 == 0:
            # Put the pool at the lower face of a real light box, close enough to illuminate its doorstep.
            source = c - UP * (size * 0.33) + normal * 0.6
            self.ctx.layout.setdefault("bakedLights", []).append(
                {"pos": source.tolist(), "color": [0.25, 0.8, 1.] if neon == 2 else [1., 0.28, 0.62],
                 "intensity": 3.0, "range": 13.0})

    def terminal(self, zone, fraction, index) -> None:
        """Site two load-bearing towers together. Shift the whole span along the road if a bend crowds a footing."""
        road = self.world.main
        s = road.spline
        a, b = _main_span(road, zone)
        radius = np.hypot(30, 34) / 2
        for shift in (0, 16, -16, 32, -32, 48, -48, 64, -64):
            d = a + (b - a) * fraction + shift
            if not a + 28 < d < b - 28 or road.zone(d).item() != zone:
                continue
            c, r, f = s.point(d), s.right(d), s.tangent(d)
            span = max(float(road.barrier_at(d)), self.t.open_zones.get(zone, 0.)) + radius + 10
            ends = (c - r * span, c + r * span)
            if all(self.free(q[0], q[2], radius, 4) for q in ends) and self.ctx.props.free(c[0], c[2], 23):
                break
        else:
            return
        # Account for higher decks crossing the footprint. The shuttle turns between the shafts.
        nearby = np.sum((s.pts[:, [0, 2]] - c[[0, 2]]) ** 2, axis=1) < (span + 20) ** 2
        level = float(s.pts[nearby, 1].max())
        # A platform on a lower level must not project its display through another deck.
        if level > c[1] + 20:
            return
        y = level + (32 if index % 2 else 25)
        for k, q in enumerate(ends):
            self.tower(q[0], q[2], 30, 34, y + 110 + 35 * k, _yaw_of(f), 4, terminal=True)
        mid = c + UP * (y - c[1])
        mesh, film = self.chunk(mid), self.chunk(mid, True)
        half = span - 14.5
        _viaduct(mesh, film, mid, r, f, half, index)
        # Each station projects its own orbital symbol just above the passing driver's eye line.
        outward = r * (-1 if index % 2 else 1)
        projector = c + outward * (half - 5) + UP * 10
        _orrery(mesh, film, projector, outward, f, index)
        self.ctx.props.occupied.append((c[0], c[2], 23))
        # A local pod under the span, another above the station roof. The air taxis keep their own lower bays.
        for k, rise in enumerate((16, 46)):
            if zone == "boulevard" and k:
                continue
            angles = np.arange(20) * (np.pi / 10) * (-1 if k else 1)
            path = [c + r * (18 * np.sin(angle)) + f * (9 * np.cos(angle))
                    + UP * (level - c[1] + rise + np.sin(2 * angle)) for angle in angles]
            _flight(self.ctx, f"CrossTown{index}_{k}", path, 6 + k, 1.1)

    def streets(self) -> None:
        road = self.world.main
        s, rng = road.spline, self.rng
        ds = np.arange(0, s.length, 32)
        for d, zone in zip(ds, road.zone(ds)):
            if zone not in ("city", "boulevard", "interchange", "skyway", "plaza", "spiral", "express", "glass", "cityRamp"):
                continue
            c = s.point(d)
            for side in (-1, 1):
                out = s.right(d) * side
                width, depth = rng.uniform(21, 35, 2)
                setback = rng.uniform(6, 12) if zone != "plaza" else 45
                edge = max(float(road.barrier_at(d)), self.t.open_zones.get(zone, 0.))
                reach = edge + setback + np.hypot(width, depth) / 2
                q = c + out * reach
                if zone in ("interchange", "spiral", "express", "glass", "cityRamp"):
                    # Rooftops below the high bends leave views through the canyon to the next tier.
                    if c[1] > 45 and side * s.curvature(d) > 0:
                        self.tower(q[0], q[2], width, depth, c[1] * 0.45, _yaw_of(s.tangent(d)), 4)
                        continue
                    height = rng.uniform(150, 305)
                elif zone == "plaza":
                    height = rng.uniform(80, 120)
                else:
                    height = rng.uniform(98, 212)
                self.tower(q[0], q[2], width, depth, height, _yaw_of(s.tangent(d)), 4, (-out, c[1]))

    def blocks(self) -> None:
        """Infill the blocks in staggered rows. Taller buildings at the rim rise over the intervening roofs."""
        (x0, z0), (_, h) = self.t.terrain_min, self.t.terrain_size
        rng = self.rng
        for i, x in enumerate(np.arange(x0 + 34, 0, 59)):
            for z in np.arange(z0 + 36 + i % 2 * 29, z0 + h - 24, 59):
                if -650 < z < -438 and x > -560:
                    continue
                edge = min(x - x0, z - z0, z0 + h - z) < 126
                height = rng.uniform(154, 368) if edge else rng.uniform(39, 169)
                dx, dz = rng.uniform(-9, 9, 2)
                self.tower(x + dx, z + dz, rng.uniform(22, 43), rng.uniform(23, 42), height, rng.uniform(-0.2, 0.2), 8)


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


def _spire(mesh, c, radius, top, tint, neon) -> None:
    """A narrow fluted shaft, flared saucer restaurant and a needle above the lit observation deck."""
    height = top - c[1]
    angles = np.arange(9) * (np.pi / 4)
    radial = np.stack((np.cos(angles), np.zeros_like(angles), np.sin(angles)), axis=1) * radius
    rings = ((0, 0.76), (0.68, 0.44), (0.76, 1), (0.80, 0.98), (0.81, 0.96), (0.87, 0.24), (1, 0.05))
    prev = c + radial * rings[0][1]
    for (low, r0), (high, r1), slot in zip(rings, rings[1:], (0, 1, 0, neon, 4, 1)):
        row = c + UP * (height * high) + radial * r1
        repeat = max(1, round(2 * np.pi * radius * (r0 + r1) / (2 * FACADE_TILE)))
        v = (high - low) * height / FACADE_TILE if slot == 0 else 1
        for i in range(8):
            u0, u1 = i * repeat / 8, (i + 1) * repeat / 8
            _face(mesh, slot, (prev[i], row[i], row[i + 1], prev[i + 1]),
                  ((u0, 0), (u0, v), (u1, v), (u1, 0)), radial[i], tint if slot == 0 else (1, 1, 1))
        prev = row
    mesh.box(neon, c + UP * height, radial[0] * 0.05, UP * 0.9, radial[2] * 0.05, uv_scale=1.8)


def _neon_band(mesh: MeshData, c, ax, az, y: float, slot: int) -> None:
    corners = [c + ax + az, c - ax + az, c - ax - az, c + ax - az]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        out = (a + b) / 2 - c
        out[1] = 0.0
        quad = [np.array([a[0], y, a[2]]), np.array([a[0], y + 0.9, a[2]]), np.array([b[0], y + 0.9, b[2]]), np.array([b[0], y, b[2]])]
        _face(mesh, slot, quad, ((0, 0), (0, 1), (1, 1), (1, 0)), out)


def _face(mesh: MeshData, slot: int, quad, uvs, want, col=(1.0, 1.0, 1.0)) -> None:
    """A flat quad turned so its front faces towards want."""
    a, b, c, d = (np.asarray(q, float) for q in quad)
    n = np.cross(b - a, c - a)
    if np.dot(n, want) < 0:
        a, b, c, d = d, c, b, a
        uvs = uvs[::-1]
    mesh.flat_quad(slot, (a, b, c, d), uvs, col)


def _footprint_wall(walls: MeshData, c, ax, az) -> None:
    corners = [c + ax + az, c - ax + az, c - ax - az, c + ax - az]
    lo, hi = UP * -1.0, UP * TOWER_WALL
    for a, b in zip(corners, corners[1:] + corners[:1]):
        walls.flat_quad(0, (a + lo, a + hi, b + hi, b + lo), ((0, 0),) * 4)
        walls.flat_quad(0, (b + lo, b + hi, a + hi, a + lo), ((0, 0),) * 4)


def _panel(mesh, slot, c, right, height, band, start=0, repeat=1, skew=0) -> None:
    """`right` is half a panel, pointing to the viewer's right."""
    up = UP * (height / 2)
    v0, v1 = band
    end = start + repeat
    mesh.flat_quad(slot, (c - right - up, c - right + up, c + right + up, c + right - up),
                   ((start, v0), (start + skew, v1), (end + skew, v1), (end, v0)))


def _podium(mesh, front, normal, depth, neon) -> None:
    """Recessed doors, a cantilevered light canopy and silver piers at the street."""
    side = np.cross(normal, UP)
    _panel(mesh, 5, front + UP * 5 + normal * 0.15, side * depth * 0.46, 10, (0, 1), repeat=0.75)
    for sign in (-1, 1):
        mesh.box(4, front + side * sign * depth * 0.47 + UP * 5, side * 0.76, UP * 5, normal * 1.1, uv_scale=4)
    lip = front + UP * 10 + normal * 1.45
    mesh.box(1, lip, side * depth * 0.5, UP * 0.66, normal * 1.55, uv_scale=5)
    _panel(mesh, neon, lip + normal * 1.62, side * depth * 0.49, 0.82, (0, 1))


def _viaduct(mesh, film, mid, across, forward, half, index) -> None:
    """Enclosed people mover with lit upper and lower rails, diagonal mullions and twin destination boards."""
    neon = 2 + index % 2
    mesh.box(1, mid, across * half, UP * 1.7, forward * 5, uv_scale=7)
    mesh.box(1, mid + UP * 8, across * half, UP * 0.7, forward * 5, uv_scale=8)
    for sign in (-1, 1):
        normal = forward * sign
        side = np.cross(normal, UP)
        face = mid + normal * 4.7
        _panel(mesh, 0, face + UP * 4.5, side * half, 5.7, (0, 0.15), repeat=half / 20)
        for i, u in enumerate(np.linspace(-half + 3, half - 3, 9)):
            slope = side * (1.7 if (i + index) % 2 else -1.7)
            mesh.beam(4, face + side * u - slope, face + side * u + slope + UP * 5.9, 0.66, 1.42, 0.65, 3)
        _panel(mesh, neon, face + normal * 0.4 + UP * 8, side * half, 1.05, (0, 1))
        _panel(film, 1, face + normal * 0.45, side * half, 3.2, EXPRESS, index / 5, half / 22)
        _panel(film, 1, face + normal * 0.3 + UP * 5, side * half, 1.8, CHASE, sign * 0.3)


def _orrery(mesh, film, centre, side, forward, index) -> None:
    """A floating planet with light chasing in opposite directions around two tilted orbits."""
    neon = 2 + index % 2
    shelf = centre - UP * 5.2
    mesh.box(1, shelf + side * 2.8, side * 3.8, UP * 0.55, forward * 2.45, uv_scale=4)
    mesh.box(neon, shelf + UP * 0.62, side * 1.3, UP * 0.17, forward * 1.3, uv_scale=0.34)
    # The three belts of a small faceted sphere pick up different parts of the neon gradient.
    for i in range(8):
        a, b = np.array([i, i + 1]) * np.pi / 4
        p = side * np.cos(a) + forward * np.sin(a)
        q = side * np.cos(b) + forward * np.sin(b)
        for h, lo, hi in ((-1.6, 0.1, 1.58), (-0.55, 1.58, 1.58), (0.5, 1.58, 0.1)):
            base = centre + UP * h
            top = base + UP * 1.05
            _face(mesh, neon, (base + p * lo, top + p * hi, top + q * hi, base + q * lo),
                  ((0, 0), (0, 1), (1, 1), (1, 0)), p)
    angles = np.linspace(0, 2 * np.pi, 25)[:, None]
    for sign in (-1, 1):
        horizontal = 0.9 * side + sign * 0.43 * UP
        vertical = forward * 0.82 + sign * (0.53 * UP - 0.25 * sign * side)
        radial = horizontal * np.cos(angles) + vertical * np.sin(angles)
        for i, (p, q) in enumerate(zip(radial, radial[1:])):
            u = sign * i / 24 + index * 0.2
            v = u + sign / 24
            film.flat_quad(1, (centre + p * 3.4, centre + p * 4.5, centre + q * 4.5, centre + q * 3.4),
                           ((u, CHASE[0]), (u, CHASE[1]), (v, CHASE[1]), (v, CHASE[0])))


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
        frame.wall_run(0, [row[k] for row in rows], 0.4 * g, -0.2 * g, 0.4 * g, 2.0 * g)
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
    mesh = MeshData("Arcade", [m("Roof"), m("Steel"), m("Neon_Pink"), m("Neon_Cyan"), m("ShopWindow"), m("Wall")])
    roof_y = 11.0 * g
    prev = None
    ds = np.linspace(a, b, int(np.ceil((b - a) / (2.5 * g))) + 1)
    shop_u = {-1: 0.0, 1: 0.5}
    walls = {-1: [], 1: []}
    for k, d in enumerate(ds):
        c, right = s.point(d), s.right(d)
        front = float(road.barrier_at(d)) + 2.2 * g
        y = c[1]
        left, rt = c - right * front, c + right * front
        row = (left, rt, y)
        for sign in (-1, 1):
            walls[sign].append(c + right * sign * (front + 4 * g + 0.25))
        if prev is not None:
            pl, pr, py = prev
            for side, (q0, q1) in ((-1.0, (pl, left)), (1.0, (pr, rt))):
                inward = -right * side
                quad = [q0 + UP * (py - q0[1] - 0.5), q0 + UP * (py - q0[1] + roof_y * 0.72), q1 + UP * (y - q1[1] + roof_y * 0.72),
                        q1 + UP * (y - q1[1] - 0.5)]
                length = float(np.linalg.norm(q1 - q0))
                u0 = shop_u[side]
                u1 = u0 - side * length / (30 * g)
                shop_u[side] = u1
                _face(mesh, 4, quad, ((u0, 0), (u0, 1), (u1, 1), (u1, 0)), inward)
                strip = [q0 + inward * 0.2 + UP * (py - q0[1] + roof_y * 0.72), q0 + inward * 0.2 + UP * (py - q0[1] + roof_y * 0.72 + 0.6 * g),
                         q1 + inward * 0.2 + UP * (y - q1[1] + roof_y * 0.72 + 0.6 * g), q1 + inward * 0.2 + UP * (y - q1[1] + roof_y * 0.72)]
                _face(mesh, 3, strip, ((0, 0), (0, 1), (1, 1), (1, 0)), inward)
                # Above the shops the two ribbons run in opposite directions, continuous around the bends.
                ribbon = [q0 + inward * 0.36 + UP * h for h in (13.7, 16.8)]
                ribbon += [q1 + inward * 0.36 + UP * h for h in (16.8, 13.7)]
                lo, hi = CLUB
                _face(city.chunk(c, True), 1, ribbon, ((u0, lo), (u0, hi), (u1, hi), (u1, lo)), inward)
            roof = [pl + UP * (py - pl[1] + roof_y), pr + UP * (py - pr[1] + roof_y), rt + UP * (y - rt[1] + roof_y), left + UP * (y - left[1] + roof_y)]
            uv = [(q[0] / (8.0 * g), q[2] / (8.0 * g)) for q in roof]
            _face(mesh, 0, roof, uv, -UP)
            _face(mesh, 0, [q + UP * 0.6 * g for q in roof], uv, UP)
        if k % 5 == 0:
            span = [left + UP * (y - left[1] + roof_y * 0.72), c + UP * (roof_y - 0.4 * g), rt + UP * (y - rt[1] + roof_y * 0.72)]
            mesh.beam(1, span[0], span[1], 0.6 * g, -0.6 * g, 0.6 * g, 2.0 * g)
            mesh.beam(1, span[1], span[2], 0.6 * g, -0.6 * g, 0.6 * g, 2.0 * g)
            strip = np.asarray(span) - UP * 0.75 * g
            strip[0] += right * 0.25
            strip[2] -= right * 0.25
            mesh.wall_run(2, strip, 0.25 * g, 0.0, 0.18 * g, 1.0)
            if k % 15 == 5:
                source = span[1] - UP * 1.0 * g
                ctx.layout.setdefault("bakedLights", []).append(
                    {"pos": source.tolist(), "color": [1., 0.27, 0.6], "intensity": 3.2, "range": 14.0})
            for q in (left, rt):
                mesh.box(1, q + UP * (y - q[1] + roof_y * 0.36), right * 0.35 * g, UP * roof_y * 0.38, s.tangent(d) * 0.35 * g, uv_scale=2.0 * g)
        prev = row
        for side in (-1.0, 1.0):
            q = c + right * side * (float(road.barrier_at(d)) + 2.2 * g)
            p.occupied.append((float(q[0]), float(q[2]), 10.0 * g))
    for points in walls.values():
        mesh.wall_run(5, points, 8.0 * g, -0.5, roof_y + 0.6 * g, 3.0 * g)
    for d, sense in ((a, 1), (b, -1)):
        c, right, f = s.point(d), s.right(d) * sense, s.tangent(d) * sense
        front = float(road.barrier_at(d)) + 2.2 * g
        lintel = c + UP * (roof_y - 1.95)
        mesh.box(0, lintel, right * front, UP * 2.05, f * 0.72, uv_scale=4)
        _panel(city.chunk(c, True), 1, lintel - f * 0.82, right * (front - 0.35), 3.9, CLUB, sense * 0.25, 0.68)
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
    for k, d in enumerate(np.arange(0.0, s.length, 28.0 * g)):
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
            if k % 2 == (side > 0):
                source = arm - UP * 0.55 * g
                ctx.layout.setdefault("bakedLights", []).append(
                    {"pos": source.tolist(), "color": [1., 0.8, 0.5], "intensity": 2.8, "range": 13.0})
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
    for d in np.arange(a, b, 20.0 * g):
        for side in (-1.0, 1.0):
            q = s.point(d + p.r(-3, 3) * g) + s.right(d) * side * (t.open_zones["park"] * 0.78)
            p.place("mb_tree", "Park Trees", q[0], q[2], p.r(0, 360), p.r(0.9, 1.25), 0.5)
    z0 = t.terrain_min[1]
    park_x = s.point(np.linspace(a, b, 16))[:, 0]

    def lawn(x: float, z: float) -> bool:
        return z < -420.0 and world.water_distance(np.array([[x, z]]))[0] > 3.0

    area = (park_x.min() - 115, max(z0 + 30, -650), 0, -420.0)
    p.scatter("mb_tree", "Park Lawns", 120, area, (0.9, 1.4), 2.0 * g, lawn)
    p.scatter("mb_robot", "Park Robots", 10, area, (0.9, 1.1), 1.0, lawn)
    p.scatter("mb_kiosk", "Park Kiosks", 6, area, (0.9, 1.1), 2.0 * g, lawn)
    canal = world.waters[0]
    mesh = MeshData("Footbridges", [t.mat("Steel"), t.mat("Glass"), t.mat("Neon_Cyan")])
    cs = canal.spline
    # Plant both banks away from bridge abutments. The coarse ground mesh, not the ideal canal curve,
    # determines where the bank actually breaks the surface.
    reeds = []
    for d in np.arange(75., cs.length - 24., 6.):
        if abs((d - 120 + 105) % 210 - 105) < 8:
            continue
        for side in (-1, 1):
            points = cs.point(d) + cs.right(d) * side * np.arange(7., 15., 0.5)[:, None]
            heights = ctx.terrain.surface(points[:, [0, 2]])
            reeds.append(points[np.argmin(abs(heights - canal.spec.level)), [0, 2]])
    ctx.foliage.clumps("CanalReeds", "Reeds", reeds, (1.4, 2.4), (0.9, 1.7))
    for d in np.arange(120.0, cs.length - 100.0, 210.0):
        c = cs.point(d)
        across = np.array([-cs.tangent(d)[2], 0.0, cs.tangent(d)[0]])
        span = canal.spec.half + canal.spec.bank + 2.0
        along = cs.tangent(d)
        ground = float(ctx.terrain.surface(np.array([(c + across * span)[[0, 2]], (c - across * span)[[0, 2]]])).max())
        pts = [c + across * span * u + UP * (ground + 0.2 + 2.6 * (1 - u * u) - c[1]) for u in np.linspace(-1, 1, 9)]
        for side in (-1.0, 1.0):
            edge = np.asarray(pts) + along * side * 2.2
            mesh.wall_run(0, edge, 0.3, -0.4, 0.48, 2.0)
            mesh.wall_run(1, edge, 0.12, 0.08, 1.12, 2.0)
            mesh.wall_run(2, edge, 0.16, 1.2, 0.12, 1.0)
        for q0, q1 in zip(pts[:-1], pts[1:]):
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
    """Two staggered continuous skirts. The eastern one closes the horizon behind both portal rings."""
    t = ctx.world.track
    (x0, z0), (_, h) = t.terrain_min, t.terrain_size
    for k, (margin, height, tint) in enumerate(((45, 217, (0.8, 0.91, 1)), (206, 403, (0.75, 0.81, 0.95)))):
        west, east, south, north = x0 - margin, 22, z0 - margin, z0 + h + margin
        corners = np.array([[west, -19, south], [west, -19, north], [east, -19, north], [east, -19, south]])
        for i, (a, b) in enumerate(zip(corners, np.roll(corners, -1, axis=0))):
            if k and i == 2:
                continue
            mesh = MeshData(f"Skyline{k}_{i}", [t.mat("Skyline")])
            u = (i * 0.29 + k * 0.63) % 1
            # A single, shorter row fits behind the gates, just in front of the city's sky shell.
            rise = 127 if i == 2 else height
            # The light probe baker cooks a temporary mesh collider, even on a distant skyline. Keep its
            # diagonals under 500 game metres and the same UV phase across slices.
            span = np.linalg.norm(b - a)
            steps = int(np.ceil(span / 780))
            size = span / (rise * 3.6 * steps)
            for j in range(steps):
                p, q = a + (b - a) * (j / steps), a + (b - a) * ((j + 1) / steps)
                mesh.flat_quad(0, (p, p + UP * rise, q + UP * rise, q),
                               ((u, 0), (u, 1), (u + size, 1), (u + size, 0)), tint)
                u += size
            ctx.details.append(mesh)


def _flyovers(ctx) -> None:
    """Hold the deck up on forks, leaving a clear span wherever another lane passes below it."""
    world, t = ctx.world, ctx.world.track
    props = ctx.props
    supports = MeshData("FlyoverPiers", [t.mat("Roof"), t.mat("Steel"), t.mat("Neon_Cyan")])
    # Nearest-in-plan alone can return the upper arm of the same road. Keep every lower sample,
    # including the open shoulders of the boulevard and the tunnel under the arcade roof.
    corridors = []
    for road in world.roads:
        ds = np.arange(0, road.spline.length, 5)
        pts = road.spline.point(ds)
        widths = np.maximum(road.barrier_at(ds) + 10, road.bound_at(ds) + 4)
        widths[road.zone(ds) == "arcade"] += 17
        city = pts[:, 0] < t.CITY_GATE
        corridors.append(np.column_stack((pts[city], widths[city] ** 2)))
    x, y, z, reach = np.vstack(corridors).T
    for road in world.roads:
        s = road.spline
        for a, b, zone in road.zones:
            if zone != "glass":
                continue
            # Open grating under the glass, carried on crossbars. The end rims cap the opaque decks.
            for d in np.linspace(a, b, int(np.ceil((b - a) / 13)) + 1):
                c, r, f = s.point(d), s.right(d), s.tangent(d)
                w = road.barrier_at(d)
                supports.box(1, c - UP * 0.79, r * w, UP * 0.63, f * 0.58, uv_scale=4)
                supports.box(2, c - UP * 1.44, r * (w - 0.5), UP * 0.1, f * 0.4)
        ds = np.arange(22, s.length - 10, 47)
        for d in ds[np.isin(road.zone(ds), t.stilt_zones)]:
            c, r, f = s.point(d), s.right(d), s.tangent(d)
            top = c - UP * 1.65
            ground = float(ctx.terrain.surface(c[[0, 2]][None])[0]) - 1
            if top[1] - ground < 6 or not props.free(c[0], c[2], 7):
                continue
            lower = y < c[1] - 5
            if np.any(lower & ((x - c[0]) ** 2 + (z - c[2]) ** 2 < reach)):
                continue
            height = top[1] - ground
            supports.box(0, top - UP * height / 2, r * 2.3, UP * height / 2, f * 2.7, uv_scale=6)
            supports.box(1, top - UP * 0.45, r * (road.barrier_at(d) - 0.5), UP * 0.85, f * 1.3, uv_scale=5)
            supports.box(2, top - UP * 3, r * 2.45, UP * 0.45, f * 2.85, uv_scale=1)
            props.occupied.append((c[0], c[2], 5))
    ctx.details.append(supports)


def _thrusters(t) -> MeshData:
    """Four flared ion jets under the hover car. Scrolling the neon core down each bell pulses the exhaust."""
    mesh = MeshData("IonThrusters", [t.mat("Steel"), t.mat("IonJet")])
    angles = np.arange(9) * (np.pi / 4)
    rim = np.column_stack((np.cos(angles), np.zeros_like(angles), np.sin(angles)))
    for x in (-1.35, 1.35):
        for z in (-1.65, 1.65):
            c = np.array([x, 0., z])
            for p, q in zip(rim, rim[1:]):
                _face(mesh, 0, (c + p * .44 + UP * .78, c + p * .64, c + q * .64, c + q * .44 + UP * .78),
                      ((0, 1), (0, 0), (1, 0), (1, 1)), p)
                for radius, h, tint in ((.57, 1.75, (.08, .68, 1)), (.34, 1.25, (.72, .9, 1))):
                    base = c - UP * h
                    _face(mesh, 1, (c + p * radius, base + p * .09, base + q * .09, c + q * radius),
                          ((0, .28), (0, 0), (1, 0), (1, .28)), p, tint)
    return mesh


def _shuttle(ctx, name: str, keys: list, period: float) -> None:
    """Use the same clock, positions and rotations for the car and its non-colliding exhaust."""
    t = ctx.world.track
    ctx.layout["movers"].extend([
        {"name": name, "prefab": "mb_hovercar", "scale": t.size, "yaw": t.HOVERCAR_YAW,
         "keys": keys, "period": period, "hazard": "Touch", "aiAvoids": True,
         "sound": "mb_drive.ogg", "soundRange": [4, 38], "soundVolume": 0.56},
        {"name": f"{name}Jets", "model": "mb_movers", "object": "IonThrusters", "keys": keys, "period": period},
    ])


def taxi_stops(ctx) -> None:
    """Two taxis descend over marked bays on opposite sides of the boulevard, then lift clear of the race."""
    t, road = ctx.world.track, ctx.world.main
    s = road.spline
    bays = MeshData("TaxiStops", [t.mat(m) for m in ("Steel", "Neon_Pink", "Neon_Cyan", "PadStripe")])
    for i, side in enumerate((-1, 1)):
        d = ctx.world.finish + 160 + i * 96
        c, f, r = s.point(d), s.tangent(d), s.right(d) * side
        lane = c + r * 6.7
        for k in (-1, 1):
            curb = c + r * (road.barrier_at(d) + 1.5) + f * k * 16
            bays.box(0, curb + UP * 6, r * 0.75, UP * 7, f * 0.75, uv_scale=3)
            bays.box(1+i, curb + UP * 11 - r * 2, r * 2.6, UP * 0.65, f * 0.7, uv_scale=3)
            bays.box(3, lane + f * k * 13 + UP * 0.06, r * 4.3, UP * 0.04, f * 1.1, uv_scale=2)
            ctx.props.occupied.append((curb[0], curb[2], 1.7))
        yaw = _yaw_of(f) * 0.5
        keys = []
        cycle = ((-22, 23), (-14, 14), (-9, 6), (-6, 1), (-1, 0.8), (5, 0.8), (9, 5), (14, 16), (22, 24), (0, 27))
        for j in range(len(cycle)):
            along, rise = cycle[(j + 4*i) % len(cycle)]
            q = lane + f * along + UP * rise
            keys.append([j * 0.92, *map(float, q), 0, float(np.sin(yaw)), 0, float(np.cos(yaw))])
        _shuttle(ctx, f"AirTaxi{i}", keys, len(keys) * 0.92)
    ctx.details.append(bays)


def _interchange(ctx) -> None:
    """Neon diamonds mark the boost lane in either direction. Amber beacons mark the shuttle stops."""
    t = ctx.world.track
    mesh = MeshData("TowersExpress", [t.mat(m) for m in ("Steel", "Neon_Cyan", "Neon_Pink", "PadStripe", "PortalAmber")])

    def paint(slot, d, lat, half, length, lift=0.075):
        last = None
        for u in np.linspace(-length / 2, length / 2, int(length / 2) + 1):
            p, r = s.point(d + u) + UP * lift, s.right(d + u)
            pair = p + r * (lat - half), p + r * (lat + half)
            if last is not None:
                _face(mesh, slot, (last[0], pair[0], pair[1], last[1]), ((0, 0), (0, 1), (1, 1), (1, 0)), UP)
            last = pair

    # Anchor each signal to its own route, away from sharp bends, forks and shuttle bays.
    pads = ((-576, 100, 1), (-841, 34, -1), (-556, 383, 1), (-805, 480, -1), (-1030, 480, 1),
            (-1303, 554, -1), (-1090, 580, 1), (-770, 195, -1), (-323, 289, 1),
            (-304, -16, -1), (-539, 10, 1), (-1000, -251, 1), (-1212, -251, -1),
            (-1170, -400, 1), (-948, -410, -1), (-400, -359, 1))
    stops = ((-769, -114, 1, "CrestShuttle"), (-1016, 268, -1, "SpiralShuttle"),
             (-863, -80, 1, "RoofShuttle"), (-673, -313, -1, "CanalShuttle"))
    signals = [(ctx.world.main, x, z, side, None) for x, z, side in pads]
    signals.extend((ctx.world.main, *stop) for stop in stops)
    signals.append((ctx.world.road("Canal"), -739, -511, -1, None))
    for road, x, z, side, stop in signals:
        s = road.spline
        d = float(s.nearest(np.array([x, z]))[0][0])
        c, r, f = s.point(d), s.right(d), s.tangent(d)
        lat = side * float(road.half_at(d)) * 0.46
        colour = 4 if stop else (1 if side > 0 else 2)
        for end in (-1, 1):
            at = d + end * 14
            out, along = s.right(at) * side, s.tangent(at)
            post = s.point(at) + out * (road.barrier_at(at) + 0.25)
            mesh.box(0, post + UP * 3.7, out * 0.35, UP * 4.1, along * 0.44, uv_scale=3)
            for y in (4.6, 6.2, 7.8):
                mesh.box(colour, post + UP * y, out * 0.48, UP * 0.54, along * 0.58, uv_scale=1.1)
        if not stop:
            ctx.layout["zones"].append({"kind": "Boost", "centre": (c + r * lat + UP * 1.25).tolist(),
                                        "size": [7, 5, 10], "yaw": float(np.degrees(_yaw_of(f)))})
            paint(0, d, lat, 3.5, 10)
            for sign in (-1, 1):
                paint(colour, d, lat + sign * 3.18, 0.3, 10, 0.11)
                # A hollow diamond reads the same way coming back down the ramp.
                for k in (-1, 1):
                    q = s.point(d + 4 * k) + s.right(d + 4 * k) * lat
                    mid = c + r * (lat + 2.6 * sign)
                    inside = s.point(d + 2 * k) + s.right(d + 2 * k) * lat
                    diamond = np.array([q, mid, c + r * (lat + 1.3 * sign), inside]) + UP * 0.13
                    _face(mesh, colour, diamond, ((0, 0), (1, 0), (1, 1), (0, 1)), UP)
            continue
        bay = side * 6.5
        for sign in (-1, 1):
            paint(3, d, bay + sign * 3.6, 0.6, 26)
            paint(3, d + sign * 12, bay, 3.0, 2)
        keys = []
        for j in range(24):
            phase = np.pi * j / 12
            at = d + 8 * np.cos(phase)
            yaw = _yaw_of(s.tangent(at)) / 2
            rise = 0.7 + 8 * max(0, np.cos(phase)) ** 2
            q = s.point(at) + s.right(at) * (bay + 1.25 * np.sin(phase)) + UP * rise
            keys.append([j / 3, *map(float, q), 0, float(np.sin(yaw)), 0, float(np.cos(yaw))])
        _shuttle(ctx, stop, keys, 8)
    for jump in ctx.world.jumps:
        if jump.spec.ramp_zone != "cityRamp":
            continue
        s, road = jump.road.spline, jump.road
        for lip, sign in ((jump.a, -1), (jump.b, 1)):
            for offset, height in ((3, 6), (11, 5), (24, 4), (42, 3)):
                at = lip + sign * offset
                for edge in (-1, 1):
                    out = s.right(at) * edge
                    post = s.point(at) + out * road.barrier_at(at)
                    mesh.box(0, post + UP * height / 2, out * .45, UP * height / 2, s.tangent(at) * .5)
                    mesh.box(4, post + UP * height, out * .66, UP * .6, s.tangent(at) * .7)
    ctx.details.append(mesh)


def _flight(ctx, name, path, period, scale) -> None:
    """Time the turns by arc length. Automatic heading follows the motion round each end."""
    points = np.asarray(path)
    lengths = np.linalg.norm(points - np.roll(points, 1, axis=0), axis=1)
    times = np.cumsum(lengths) - lengths[0]
    keys = [[float(tm), *map(float, q)] for tm, q in zip(times * (period / lengths.sum()), points)]
    t = ctx.world.track
    ctx.layout["movers"].append({"name": name, "prefab": "mb_hovercar", "scale": t.size * scale,
                                 "yaw": t.HOVERCAR_YAW, "period": period, "keys": keys, "hazard": None})


def hover_traffic(ctx) -> None:
    """Longitudinal express lanes above the cross-town shuttles, with separate low local service over the park."""
    road = ctx.world.main
    s = road.spline
    for zone, altitude, count, period in (("boulevard", 44, 3, 24), ("interchange", 72, 4, 36),
                                          ("spiral", 62, 6, 84), ("express", 82, 6, 96),
                                          ("skyway", 62, 2, 18), ("park", 21, 2, 18), ("park", 41, 2, 24)):
        a, b = _main_span(road, zone)
        ds = np.linspace(a + 22, b - 22, int((b - a) / 12))
        path = s.point(ds)
        # Keep a level flight path above both branches of a crossing and all the station roofs.
        path[:, 1] = path[:, 1].max() + altitude
        right = s.right(ds) * 6
        angle = np.linspace(0, np.pi, 7)[1:-1, None]
        turns = []
        for i, sign in ((-1, 1), (0, -1)):
            turns.append(path[i] + sign * (right[i] * np.cos(angle) + s.tangent(ds[i]) * (6 * np.sin(angle))))
        loop = np.vstack((path + right, turns[0], path[::-1] - right[::-1], turns[1]))
        for k in range(count):
            start = k * len(loop) // count
            _flight(ctx, f"HoverCar_{zone}_{altitude}_{k}", np.roll(loop, -start, axis=0), period, 1.24)
