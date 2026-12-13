# myoo-ignore: comments-in-file-header
"""The streets of the Stadium track's city, each its own place: the boulevard with the tram rails in its tree-lined
median, the quay along the river, the old town behind its gate with narrow coloured houses and bollards, and the fan
street under bunting between fan fences and crowds. The houses come in 4 styles (rendered flats, brick, glass offices
and narrow old town houses) with flat, gabled and hipped roofs, no two neighbours alike, and the TV tower stands over
the river. Sizes are in the layout's metres."""
import numpy as np

from ..meshdata import MeshData
from ..props import along_x
from . import stadium_plan as sd
from .stadium_bowl import UP, quad

STOREY = 4.8
# Facade material, metres of frontage per texture tile (None for one tile over the frontage), shops on the ground floor
# and the tints to pick from.
STYLES = {
    "flats": ("Facade", 7.0, True, ((1.0, 0.93, 0.82), (0.96, 0.84, 0.74), (0.86, 0.9, 0.96), (1.0, 0.98, 0.92),
                                     (0.94, 0.8, 0.8), (0.86, 0.94, 0.86), (0.98, 0.9, 0.7))),
    "brick": ("FacadeBrick", 7.0, True, ((1.0, 1.0, 1.0), (0.92, 0.84, 0.8), (1.0, 0.9, 0.82), (0.86, 0.82, 0.86))),
    "office": ("FacadeOffice", 6.0, False, ((1.0, 1.0, 1.0), (0.8, 0.94, 1.0), (0.86, 1.0, 0.92), (1.0, 0.94, 0.84))),
    "old": ("FacadeOld", None, True, ((1.0, 0.86, 0.4), (1.0, 0.66, 0.66), (0.62, 0.82, 1.0), (0.66, 0.92, 0.66),
                                       (1.0, 0.76, 0.5), (0.9, 0.74, 1.0), (1.0, 1.0, 0.9), (0.6, 0.9, 0.86))),
}
CAR_TINTS = ((0.85, 0.15, 0.12), (0.15, 0.3, 0.8), (0.95, 0.95, 0.95), (0.2, 0.2, 0.22), (0.95, 0.75, 0.1), (0.3, 0.6, 0.3),
             (0.6, 0.62, 0.66))
STATION = (sd.TRAM_X - 25.0, -436.0, sd.TRAM_X + 25.0, -362.0)   # the tram station's deck over the road
RIVER_OPEN = 64.0   # no houses this close to the river, so it and its bridge are seen from the quay


class Blocks:
    """Footprints taken by the houses, as rectangles (centre, along, across, half sizes)."""

    def __init__(self):
        self.rects: list = []

    def inside(self, pts: np.ndarray, grow: float = 0.0) -> np.ndarray:
        out = np.zeros(len(pts), bool)
        for c, f, r, hf, hr in self.rects:
            d = pts - c
            out |= (np.abs(d @ f) < hf + grow) & (np.abs(d @ r) < hr + grow)
        return out


def blocked(ctx, blocks: Blocks, x: float, z: float, rad: float) -> bool:
    """Ground kept free of props and houses: the stadium and its concourse, the car park, the training pitches, the
    bus square, the tram's viaduct and station, the water and the houses."""
    q = np.array([[x, z]])
    if sd.in_box(q, sd.CAR_PARK, 8.0 + rad)[0] or sd.offset(q)[0] < 112.0 + rad or sd.in_training(q, 12.0 + rad)[0]:
        return True
    if sd.in_box(q, (-200.0, -280.0, 240.0, -180.0), rad)[0] or sd.in_box(q, STATION, 6.0 + rad)[0]:
        return True
    if abs(x - sd.TRAM_X) < 12.0 + rad and sd.TRAM_SOUTH - 10 < z < sd.TRAM_NORTH + 24:
        return True
    if ctx.world.water_distance(q)[0] < 6.0 + rad:
        return True
    ring = q + np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]) * rad
    return bool(blocks.inside(np.vstack([q, ring])).any())


def open_ground(ctx, pts: np.ndarray) -> np.ndarray:
    """Ground kept free of houses so the places round it are seen: the training ground, the river's banks, the
    landmarks' squares."""
    river = next(w for w in ctx.world.waters if w.spec.name == "River")
    out = sd.in_club(pts) | (river.distance(pts) < RIVER_OPEN)
    for x, z, r in ((*sd.TV_TOWER, 30.0), (*sd.MUSEUM, 40.0), (sd.TROPHY_ISLAND[0], sd.TROPHY_ISLAND[1], 30.0)):
        out |= np.hypot(pts[:, 0] - x, pts[:, 1] - z) < r
    return out


def spans(road, zone: str) -> list:
    """The stretches (from, to) of a road in a zone, unwrapped so from < to."""
    out = []
    for a, b, z in road.zones:
        if z == zone:
            out.append((a, b if b > a else b + road.spline.length))
    return out


class Houses:
    """The houses of the city in one mesh, each a different style, tint or height from the one before it."""

    def __init__(self, ctx, blocks: Blocks):
        self.ctx = ctx
        self.blocks = blocks
        m = ctx.world.track.mat
        self.mesh = MeshData("Buildings", [m("Facade"), m("ShopWindow"), m("RoofTop"), m("FacadeBrick"), m("FacadeOffice"),
                                           m("FacadeOld"), m("RoofTiles")])
        self.last = (None, None, None)
        self.rng = ctx.rng

    def pick(self, styles: tuple, storeys: tuple) -> tuple:
        """A style, tint and number of storeys unlike the previous house's."""
        rng = self.rng
        style, tint, height = self.last
        for _ in range(12):
            s = styles[int(rng.integers(len(styles)))]
            t = STYLES[s][3][int(rng.integers(len(STYLES[s][3])))]
            h = int(rng.integers(storeys[0], storeys[1] + 1))
            if (s, t) != (style, tint) and h != height:
                break
        self.last = (s, t, h)
        return s, t, h

    def fits(self, c: np.ndarray, f: np.ndarray, half_f: float, half_r: float, clear: float) -> bool:
        r = np.cross(UP, f)
        grid = np.array([c + f * u * half_f + r * v * half_r for u in np.linspace(-1, 1, 5) for v in np.linspace(-1, 1, 4)])[:, [0, 2]]
        world = self.ctx.world
        (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
        if (grid[:, 0] < x0 + 8).any() or (grid[:, 0] > x0 + w - 8).any() or (grid[:, 1] < z0 + 8).any() or (grid[:, 1] > z0 + h - 8).any():
            return False
        if (world.clearance(grid) < clear).any() or open_ground(self.ctx, grid).any():
            return False
        if (world.bound_clearance(grid) < clear).any():
            return False
        return not any(blocked(self.ctx, self.blocks, float(q[0]), float(q[1]), 1.0) for q in grid[::2])

    def add(self, c: np.ndarray, f: np.ndarray, half_f: float, half_r: float, style: str, tint, storeys: int, roof: str) -> None:
        """A house round c, half_f along f and half_r across, storeys high (the ground floor shops where the style has
        them) with a roof of the kind ("flat", "hip", "gable" along f or "gable_r" across f)."""
        mesh, m = self.mesh, self.ctx.world.track.mat
        material, tile, shops, _ = STYLES[style]
        wall, shop = mesh.slot(m(material)), mesh.slot(m("ShopWindow"))
        r = np.cross(UP, f)
        g = sd.GROUND - 0.4
        height = storeys * STOREY
        bottom = STOREY if shops else g
        top_v = storeys - 1 if shops else storeys
        corners = [c - f * half_f - r * half_r, c - f * half_f + r * half_r, c + f * half_f + r * half_r, c + f * half_f - r * half_r]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            out = (a + b) / 2 - c
            length = float(np.linalg.norm(b - a))
            u = length / tile if tile else length / (2 * half_f)
            if shops:
                quad(mesh, shop, (a + UP * g, a + UP * STOREY, b + UP * STOREY, b + UP * g), ((0, 0), (0, 1), (u, 1), (u, 0)), out, tint)
            quad(mesh, wall, (a + UP * bottom, a + UP * height, b + UP * height, b + UP * bottom),
                 ((0, 0), (0, top_v), (u, top_v), (u, 0)), out, tint)
        top = c + UP * height
        if roof == "flat":
            self._flat(top, f, r, half_f, half_r)
        elif roof == "hip":
            self._hip(top, f, r, half_f, half_r)
        else:
            self._gable(top, f, r, half_f, half_r, roof == "gable", wall, tint, top_v, tile)
        self.blocks.rects.append((c[[0, 2]], f[[0, 2]], r[[0, 2]], half_f, half_r))
        self.ctx.props.occupied.append((float(c[0]), float(c[2]), min(half_f, half_r)))

    def _flat(self, top, f, r, half_f, half_r) -> None:
        """A flat roof inside a low parapet, mostly with a stair house on it."""
        mesh = self.mesh
        flat = mesh.slot(self.ctx.world.track.mat("RoofTop"))
        pts = [top - f * half_f - r * half_r, top - f * half_f + r * half_r, top + f * half_f + r * half_r, top + f * half_f - r * half_r]
        quad(mesh, flat, pts, tuple((q[0] / 10.0, q[2] / 10.0) for q in pts), UP)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            quad(mesh, flat, (a, a + UP * 1.0, b + UP * 1.0, b), ((0, 0), (0, 0.1), (1, 0.1), (1, 0)), (a + b) / 2 - top)
        if self.rng.random() < 0.7:
            hc = top + f * self.rng.uniform(-0.4, 0.4) * half_f + r * self.rng.uniform(-0.4, 0.4) * half_r + UP * 1.6
            mesh.box(flat, hc, f * 2.6, UP * 1.6, r * 2.2, uv_scale=6.0)

    def _hip(self, top, f, r, half_f, half_r) -> None:
        """A hipped roof of tiles rising from the eaves on all 4 sides to a point."""
        mesh = self.mesh
        tiles = mesh.slot(self.ctx.world.track.mat("RoofTiles"))
        over = 0.6
        peak = top + UP * min(half_f, half_r) * 0.8
        pts = [top + f * a * (half_f + over) + r * b * (half_r + over) - UP * 0.3 for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            length = float(np.linalg.norm(b - a))
            tri(mesh, tiles, (a, b, peak), ((0, 0), (length / 6.0, 0), (length / 12.0, 1.5)), (a + b) / 2 - top + UP)

    def _gable(self, top, f, r, half_f, half_r, along_f: bool, wall: int, tint, top_v: float, tile) -> None:
        """A gable roof of tiles, its ridge along f or across it (the gable facing the street), the gable walls in
        the facade."""
        mesh = self.mesh
        tiles = mesh.slot(self.ctx.world.track.mat("RoofTiles"))
        over = 0.6
        along, across, ha, hc = (f, r, half_f, half_r) if along_f else (r, f, half_r, half_f)
        rise = hc * 0.9
        ridge = [top - along * (ha + over) + UP * rise, top + along * (ha + over) + UP * rise]
        slope = float(np.hypot(hc + over, rise + 0.4)) / 4.0
        span = 2 * (ha + over) / 4.0
        for s in (-1.0, 1.0):
            eave = [top - along * (ha + over) + across * s * (hc + over) - UP * 0.4, top + along * (ha + over) + across * s * (hc + over) - UP * 0.4]
            quad(mesh, tiles, (eave[0], ridge[0], ridge[1], eave[1]), ((0, 0), (0, slope), (span, slope), (span, 0)), across * s + UP * 0.8)
            end = top + along * s * ha
            u = 2 * hc / tile if tile else 1.0
            tri(mesh, wall, (end - across * hc, end + UP * rise, end + across * hc),
                ((0, top_v), (u / 2, top_v + rise / STOREY), (u, top_v)), along * s, tint)


def tri(mesh: MeshData, slot: int, pts, uvs, facing, col=(1.0, 1.0, 1.0)) -> None:
    """A triangle turned to face along facing."""
    a, b, c = (np.asarray(q, float) for q in pts)
    n = np.cross(b - a, c - a)
    if np.dot(n, facing) < 0:
        (a, b, c), uvs, n = (a, c, b), (uvs[0], uvs[2], uvs[1]), -n
    n = n / max(np.linalg.norm(n), 1e-9)
    mesh.tri(slot, *(mesh.vertex(q, n, uv, (0, 0), col) for q, uv in zip((a, b, c), uvs)))


def street(houses: Houses, zone: str, styles: tuple, setback: tuple, frontage: tuple, depth: tuple, storeys: tuple,
           roofs: tuple, gap: tuple, sides=(-1.0, 1.0)) -> list:
    """Houses along a zone of the main road on its sides, setback metres beyond its barrier, each frontage (half
    length) along it and depth (half) back from it. Returns them as (centre, along, across to the road, half
    frontage, half depth, height)."""
    ctx = houses.ctx
    road = ctx.world.main
    s = road.spline
    rng = ctx.rng
    placed = []
    for a, b in spans(road, zone):
        for side in sides:
            d = a + rng.uniform(0.0, 6.0)
            while d < b:
                half_f, half_r = rng.uniform(*frontage), rng.uniform(*depth)
                f = s.tangent(d)
                c = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + rng.uniform(*setback) + half_r)
                c[1] = 0.0
                if houses.fits(c, f, half_f, half_r, 2.0):
                    style, tint, n = houses.pick(styles, storeys)
                    houses.add(c, f, half_f, half_r, style, tint, n, roofs[int(rng.integers(len(roofs)))])
                    placed.append((c, f, -s.right(d) * side, half_f, half_r, n * STOREY))
                d += 2 * half_f + rng.uniform(*gap)
    return placed


def fill(houses: Houses) -> None:
    """Houses filling the city behind the streets on a loose grid turned with the nearest road, lower round the
    stadium, so no view out of the track ends in empty paving."""
    ctx = houses.ctx
    world = ctx.world
    rng = ctx.rng
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    for x in np.arange(x0 + 30.0, x0 + w - 30.0, 36.0):
        for z in np.arange(z0 + 30.0, z0 + h - 30.0, 36.0):
            c = np.array([x + rng.uniform(-6, 6), 0.0, z + rng.uniform(-6, 6)])
            d, _ = world.main.spline.nearest(c[[0, 2]][None])
            f = world.main.spline.tangent(d[0])
            half_f, half_r = rng.uniform(9.0, 15.0), rng.uniform(8.0, 13.0)
            if not houses.fits(c, f, half_f, half_r, 12.0):
                continue
            q = np.array([[c[0], c[2]]])
            if (world.bound_clearance(q) < 12.0).any() or sd.park(q)[0] > -8.0:
                continue
            away = float(np.clip((np.hypot(c[0], c[2]) - 260.0) / 300.0, 0.0, 1.0))
            style, tint, n = houses.pick(("flats", "brick", "office", "flats"), (4, 6))
            n += int(away * rng.integers(1, 8))
            houses.add(c, f, half_f, half_r, style, tint, n, ("flat", "flat", "hip", "gable")[int(rng.integers(4))])


def _car(mesh: MeshData, c: np.ndarray, f: np.ndarray, tint) -> None:
    """A parked car at c (on the floor) facing f, a body and a glass cabin."""
    r = np.cross(UP, f)
    mesh.box(0, c + UP * 1.05, f * 3.6, UP * 0.7, r * 1.45, uv_scale=4.0)
    mesh.box(1, c + UP * 2.25, f * 1.9, UP * 0.5, r * 1.3, uv_scale=4.0)
    for k in range(len(mesh.col) - 48, len(mesh.col) - 24):
        mesh.col[k] = (*tint, 1.0)


def _strip(mesh: MeshData, slot: int, road, d0: float, d1: float, lat0: float, lat1: float, y: float, across: bool, tile: float) -> None:
    """A flat band beside the road from d0 to d1 between the lateral offsets lat0 and lat1 at height y, its texture
    spanning the band (across) or tiled on the ground."""
    s = road.spline
    ds = np.arange(d0, d1, 4.0)
    for da, db in zip(ds[:-1], ds[1:]):
        pts = []
        for d, lat in ((da, lat0), (db, lat0), (db, lat1), (da, lat1)):
            q = s.point(d) + s.right(d) * lat
            q[1] = y
            pts.append(q)
        if across:
            uvs = ((0, da / tile), (0, db / tile), (1, db / tile), (1, da / tile))
        else:
            uvs = tuple((q[0] / tile, q[2] / tile) for q in pts)
        quad(mesh, slot, pts, uvs, UP)


def barrier_line(road, d: float, side: float, extra: float = 0.0) -> np.ndarray:
    s = road.spline
    q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra)
    return q


def boulevard(ctx, houses: Houses) -> None:
    """The boulevard: on its left a median of lawn with the tram's rails, a row of poplars on each edge and the
    overhead line's masts, then the other carriageway with parked cars, and houses on both sides."""
    road = ctx.world.main
    s = road.spline
    m = ctx.world.track.mat
    p = ctx.props
    mesh = MeshData("Boulevard", [m("Meadow"), m("Steel"), m("Asphalt"), m("Hedge")])
    cars = MeshData("BoulevardCars", [m("CarPaint"), m("CarGlass")])
    y = sd.GROUND + 0.03
    for a, b in spans(road, "boulevard"):
        b0 = float(road.barrier_at((a + b) / 2))
        _strip(mesh, 0, road, a, b, -(b0 + 0.6), -(b0 + 16.0), y, False, 10.0)
        _strip(mesh, 2, road, a, b, -(b0 + 16.0), -(b0 + 30.0), y, True, 14.0)
        for lat in (-(b0 + 6.0), -(b0 + 11.0)):
            for rail in (-0.8, 0.8):
                for d0 in np.arange(a, b - 4.0, 4.0):
                    q0, q1 = s.point(d0) + s.right(d0) * (lat + rail), s.point(d0 + 4.0) + s.right(d0 + 4.0) * (lat + rail)
                    q0[1] = q1[1] = y + 0.1
                    mesh.beam(1, q0, q1, 0.16, 0.0, 0.14, 2.0, ends=False)
        for k, d in enumerate(np.arange(a + 6.0, b - 6.0, 24.0)):
            mast = barrier_line(road, d, -1.0, 8.5)
            mast[1] = sd.GROUND
            mesh.box(1, mast + UP * 5.5, s.right(d) * 0.2, UP * 5.5, s.tangent(d) * 0.2, uv_scale=2.0)
            mesh.box(1, mast + UP * 10.6, s.right(d) * 4.6, UP * 0.12, s.tangent(d) * 0.12, uv_scale=2.0)
            for edge in (0.6 + 1.6, 16.0 - 1.6):
                q = barrier_line(road, d + 12.0, -1.0, edge)
                p.place("tree_poplar", "Boulevard Poplars", float(q[0]), float(q[2]), p.r(0, 360), p.r(0.85, 1.05), 0.2)
            if k % 2 == 0:
                hedge0, hedge1 = barrier_line(road, d - 6.0, -1.0, 3.6), barrier_line(road, d + 6.0, -1.0, 3.6)
                hedge0[1] = hedge1[1] = sd.GROUND
                mesh.beam(3, hedge0, hedge1, 1.6, 0.0, 1.2, 1.5)
        for lat in (-(b0 + 6.0), -(b0 + 11.0)):
            for d0 in np.arange(a, b - 24.0, 24.0):
                q0, q1 = s.point(d0 + 6.0) + s.right(d0 + 6.0) * lat, s.point(d0 + 30.0) + s.right(d0 + 30.0) * lat
                q0[1] = q1[1] = 10.6
                mesh.beam(1, q0, q1, 0.06, -0.03, 0.06, 2.0, ends=False)
        for d in np.arange(a + 4.0, b - 4.0, 9.0):
            if ctx.rng.random() < 0.3:
                continue
            q = barrier_line(road, d, -1.0, 27.0)
            q[1] = sd.GROUND
            _car(cars, q, -s.tangent(d), CAR_TINTS[int(ctx.rng.integers(len(CAR_TINTS)))])
    street(houses, "boulevard", ("flats", "brick", "office"), (5.0, 8.0), (9.0, 14.0), (8.0, 12.0), (4, 7),
           ("flat", "hip", "gable"), (3.0, 7.0), sides=(1.0,))
    street(houses, "boulevard", ("flats", "brick"), (33.0, 36.0), (9.0, 14.0), (8.0, 12.0), (4, 7), ("flat", "gable"), (3.0, 7.0),
           sides=(-1.0,))
    ctx.details += [mesh, cars]


def quay(ctx) -> None:
    """The quay along both banks of the river by the bridge: stone walls down to the water, a paved promenade on top
    with an iron railing at its edge and lanterns, barges and boats moored along the walls, trees behind."""
    world = ctx.world
    m = world.track.mat
    p = ctx.props
    river = next(w for w in world.waters if w.spec.name == "River")
    rs, spec = river.spline, river.spec
    mesh = MeshData("Quay", [m("QuayWall"), m("Promenade"), m("Iron"), m("Lantern")])
    road = world.main
    top = sd.GROUND + 0.25
    wide = spec.bank + 9.0
    ds = np.arange(30.0, rs.length - 30.0, 4.0)
    for side in (-1.0, 1.0):
        for k, (d0, d1) in enumerate(zip(ds[:-1], ds[1:])):
            mid = rs.point((d0 + d1) / 2)
            if world.clearance(mid[[0, 2]][None] + rs.right((d0 + d1) / 2)[[0, 2]][None] * side * (spec.half + 4.0), rail=False)[0] < 3.0:
                continue
            if mid[2] > -250.0 or mid[2] < -540.0:
                continue
            a0 = rs.point(d0) + rs.right(d0) * side * (spec.half + 0.3)
            a1 = rs.point(d1) + rs.right(d1) * side * (spec.half + 0.3)
            o0 = rs.point(d0) + rs.right(d0) * side * (spec.half + wide)
            o1 = rs.point(d1) + rs.right(d1) * side * (spec.half + wide)
            for q in (a0, a1, o0, o1):
                q[1] = 0.0
            toward = -rs.right(d0) * side
            u0, u1 = d0 / 4.0, d1 / 4.0
            quad(mesh, 0, (a0 + UP * (sd.WATER_LEVEL - 2.0), a0 + UP * top, a1 + UP * top, a1 + UP * (sd.WATER_LEVEL - 2.0)),
                 ((u0, 0), (u0, 0.9), (u1, 0.9), (u1, 0)), toward)
            pts = (a0 + UP * top, o0 + UP * top, o1 + UP * top, a1 + UP * top)
            quad(mesh, 1, pts, tuple((q[0] / 6.0, q[2] / 6.0) for q in pts), UP)
            quad(mesh, 0, (o0 + UP * (sd.GROUND - 0.4), o0 + UP * top, o1 + UP * top, o1 + UP * (sd.GROUND - 0.4)),
                 ((u0, 0), (u0, 0.1), (u1, 0.1), (u1, 0)), -toward)
            for h in (0.6, 1.15):
                mesh.flat_quad(2, (a0 + UP * (top + h) - toward * 0.4, a0 + UP * (top + h + 0.08) - toward * 0.4,
                               a1 + UP * (top + h + 0.08) - toward * 0.4, a1 + UP * (top + h) - toward * 0.4), ((0, 0), (0, 0.1), (1, 0.1), (1, 0)))
            mesh.box(2, a0 + UP * (top + 0.6) - toward * 0.4, toward * 0.05, UP * 0.6, rs.tangent(d0) * 0.05, uv_scale=1.0)
            if k % 6 == 0:
                lamp = a0 - toward * 1.4 + UP * top
                mesh.box(2, lamp + UP * 2.6, toward * 0.1, UP * 2.6, rs.tangent(d0) * 0.1, uv_scale=1.0)
                mesh.box(3, lamp + UP * 5.6, toward * 0.35, UP * 0.45, rs.tangent(d0) * 0.35, uv_scale=1.0)
                mesh.box(2, lamp + UP * 6.15, toward * 0.45, UP * 0.1, rs.tangent(d0) * 0.45, uv_scale=1.0)
            if k % 9 == 4:
                boat = rs.point(d0) + rs.right(d0) * side * (spec.half - 4.0)
                yaw = along_x(rs.tangent(d0))
                scale = 1.3 if k % 18 == 4 else 0.9
                p.place("canal_boat", "Moored Boats", float(boat[0]), float(boat[2]), yaw, scale, 0.0, force=True,
                        water_ok=True, y=sd.WATER_LEVEL - 0.2)
            if k % 4 == 2:
                tree = rs.point(d0) + rs.right(d0) * side * (spec.half + wide + 4.0)
                p.place("tree_round", "Quay Trees", float(tree[0]), float(tree[2]), p.r(0, 360), p.r(0.8, 1.0), 0.5)
    ctx.details.append(mesh)
    # Pass on either side of the souvenir stands before lining up for the bridge.
    for x, z, yaw in ((-550, -351, 175), (-572, -402, -8)):
        p.place("sd_kiosk", "Quay Kiosks", x, z, yaw, 1.25, force=True)
    # Only the bridge approaches have the iron railing.
    rail = MeshData("QuayRailing", [m("Iron")])
    for a, b in spans(road, "quay"):
        ds = np.arange(a, b, 3.0)
        for d0, d1 in zip(ds[:-1], ds[1:]):
            if road.zone((d0 + d1) / 2).item() == "quay":
                for side in (-1.0, 1.0):
                    _railing(rail, road, d0, d1, side)
    ctx.details.append(rail)


def _railing(mesh: MeshData, road, d0: float, d1: float, side: float) -> None:
    """An iron railing on the barrier's line from d0 to d1: 2 rails on a post."""
    s = road.spline
    q0, q1 = barrier_line(road, d0, side), barrier_line(road, d1, side)
    for h in (0.55, 1.1):
        mesh.flat_quad(0, (q0 + UP * h, q0 + UP * (h + 0.1), q1 + UP * (h + 0.1), q1 + UP * h), ((0, 0), (0, 0.1), (1, 0.1), (1, 0)))
    mesh.box(0, q0 + UP * 0.6, s.right(d0) * 0.07, UP * 0.65, s.tangent(d0) * 0.07, uv_scale=1.0)


def tv_tower(ctx) -> None:
    """The TV tower over the river: a tapering shaft, a pod with a lit window band and an observation deck, and a red
    and white mast on top."""
    m = ctx.world.track.mat
    mesh = MeshData("TVTower", [m("Concrete"), m("TowerWindow"), m("Flag")])
    x, z = sd.TV_TOWER
    sides = 14
    rings = ((sd.GROUND - 0.5, 9.0), (8.0, 6.0), (60.0, 4.6), (104.0, 3.6))

    def ring_pts(y, rad):
        return [np.array([x + np.cos(a) * rad, y, z + np.sin(a) * rad]) for a in np.linspace(0, 2 * np.pi, sides + 1)]

    def band(slot, y0, r0, y1, r1, v=(0, 1), u_scale=1.0):
        lo, hi = ring_pts(y0, r0), ring_pts(y1, r1)
        for k in range(sides):
            out = (lo[k] + lo[k + 1]) / 2 - np.array([x, (y0 + y1) / 2, z])
            out[1] = 0.0
            u0, u1 = k / sides * u_scale, (k + 1) / sides * u_scale
            quad(mesh, slot, (lo[k], hi[k], hi[k + 1], lo[k + 1]), ((u0, v[0]), (u0, v[1]), (u1, v[1]), (u1, v[0])), out)

    for (y0, r0), (y1, r1) in zip(rings[:-1], rings[1:]):
        band(0, y0, r0, y1, r1, (0, (y1 - y0) / 8.0), 4.0)
    band(0, 104.0, 3.6, 108.0, 13.0, (0, 1), 6.0)
    band(1, 108.0, 13.0, 113.0, 13.5, (0, 1), 6.0)
    band(0, 113.0, 13.5, 116.0, 11.0, (0, 0.5), 6.0)
    band(1, 116.0, 11.0, 119.0, 10.5, (0, 1), 6.0)
    band(0, 119.0, 10.5, 121.0, 3.0, (0, 0.5), 6.0)
    for k, (y0, y1) in enumerate(zip(np.arange(121.0, 157.0, 4.0), np.arange(125.0, 161.0, 4.0))):
        rad = 1.6 - 0.035 * (y0 - 121.0)
        u = 0.0 if k % 2 else 0.5
        lo, hi = ring_pts(y0, rad), ring_pts(y1, rad * 0.95)
        for j in range(0, sides, 2):
            out = (lo[j] + lo[j + 2]) / 2 - np.array([x, 0, z])
            out[1] = 0.0
            quad(mesh, 2, (lo[j], hi[j], hi[j + 2], lo[j + 2]), ((u + 0.25, 0.0), (u + 0.25, 0.1), (u + 0.35, 0.1), (u + 0.35, 0.0)), out)
    top = ring_pts(121.0, 3.0)
    for k in range(sides):
        quad(mesh, 0, (np.array([x, 121.0, z]), top[k + 1], top[k], np.array([x, 121.0, z])), ((0, 0), (1, 0), (1, 1), (0, 1)), UP)
    ctx.details.append(mesh)
    ctx.props.occupied.append((x, z, 14.0))


def old_town(ctx, houses: Houses) -> None:
    """The old town: a gate tower over the road where it begins, narrow houses with their gables to the street in
    strong colours either side, and black bollards along the kerbs instead of barriers."""
    road = ctx.world.main
    s = road.spline
    m = ctx.world.track.mat
    mesh = MeshData("OldTown", [m("Iron"), m("FacadeOld"), m("RoofTiles"), m("Lantern"), m("QuayWall")])
    for a, b in spans(road, "oldtown"):
        for side in (-1.0, 1.0):
            for k, d in enumerate(np.arange(a, b, 2.6)):
                q = barrier_line(road, d, side)
                q[1] = sd.GROUND
                mesh.box(0, q + UP * 0.6, s.right(d) * 0.16, UP * 0.6, s.tangent(d) * 0.16, uv_scale=1.0)
                mesh.box(0, q + UP * 1.28, s.right(d) * 0.22, UP * 0.08, s.tangent(d) * 0.22, uv_scale=1.0)
                if k % 9 == 4:
                    lamp = barrier_line(road, d, side, 1.6)
                    lamp[1] = sd.GROUND
                    mesh.box(0, lamp + UP * 2.4, s.right(d) * 0.12, UP * 2.4, s.tangent(d) * 0.12, uv_scale=1.0)
                    mesh.box(3, lamp + UP * 5.2, s.right(d) * 0.4, UP * 0.5, s.tangent(d) * 0.4, uv_scale=1.0)
                    mesh.box(0, lamp + UP * 5.85, s.right(d) * 0.5, UP * 0.12, s.tangent(d) * 0.5, uv_scale=1.0)
        _gate(mesh, road, a + 12.0)
    street(houses, "oldtown", ("old",), (3.0, 4.0), (4.0, 5.6), (7.0, 10.0), (3, 5), ("gable_r",), (0.0, 0.3))
    ctx.details.append(mesh)


def _gate(mesh: MeshData, road, d: float) -> None:
    """The old town's gate: a stone tower with a pointed roof each side of the road and a painted house across the
    road between them, its underside 11 m over the road, with a tiled gable roof."""
    s = road.spline
    c, r, f = s.point(d), s.right(d), s.tangent(d)
    c[1] = sd.GROUND
    w = float(road.barrier_at(d)) + 1.5
    for side in (-1.0, 1.0):
        t = c + r * side * (w + 4.0)
        mesh.box(4, t + UP * 13.0, r * 4.0, UP * 13.5, f * 4.5, uv_scale=4.0)
        peak = t + UP * 35.0
        base = [t + UP * 26.5 + r * a * 4.6 + f * b * 5.1 for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        for k in range(4):
            p0, p1 = base[k], base[(k + 1) % 4]
            tri(mesh, 2, (p0, p1, peak), ((0, 0), (2, 0), (1, 2)), (p0 + p1) / 2 - t - UP * 20.0)
    span = w
    mesh.box(1, c + UP * 15.5, r * span, UP * 3.5, f * 4.5, uv_scale=4.8)
    ridge = (c - r * span + UP * 23.0, c + r * span + UP * 23.0)
    for e in (-1.0, 1.0):
        eave = (c - r * span + UP * 18.7 + f * e * 5.1, c + r * span + UP * 18.7 + f * e * 5.1)
        quad(mesh, 2, (eave[0], ridge[0], ridge[1], eave[1]), ((0, 0), (0, 1.4), (2 * span / 4.0, 1.4), (2 * span / 4.0, 0)), f * e + UP)
    for e in (-1.0, 1.0):
        end = c + r * e * span + UP * 19.0
        tri(mesh, 1, (end - f * 4.5, end + UP * 4.0, end + f * 4.5), ((0, 0), (0.5, 0.8), (1, 0)), r * e)


def fan_street(ctx, houses: Houses) -> None:
    """The fan street into the fan mile: fan fences along its kerbs with crowds of fans behind them, stalls and food
    trucks in the gaps, bunting strung across from house to house and giant banners hanging down the facades."""
    road = ctx.world.main
    s = road.spline
    m = ctx.world.track.mat
    p = ctx.props
    rng = ctx.rng
    mesh = MeshData("FanStreet", [m("FanFence"), m("Steel"), m("Bunting"), m("Banners")])
    crowd = MeshData("CrowdStreet", [m("CrowdRed"), m("CrowdBlue")])
    fronts = street(houses, "fanstreet", ("flats", "brick", "flats", "office"), (6.0, 7.5), (9.0, 14.0), (8.0, 12.0), (4, 6),
                    ("flat", "gable", "hip"), (1.0, 4.0))
    for a, b in spans(road, "fanstreet"):
        for side in (-1.0, 1.0):
            ds = np.arange(a, b, 2.4)
            gaps = set(int(k) for k in rng.choice(len(ds) - 1, size=max(1, len(ds) // 14), replace=False))
            for k, (d0, d1) in enumerate(zip(ds[:-1], ds[1:])):
                q0, q1 = barrier_line(road, d0, side, 0.2), barrier_line(road, d1, side, 0.2)
                q0[1] = q1[1] = sd.GROUND
                mesh.flat_quad(0, (q0, q0 + UP * 1.3, q1 + UP * 1.3, q1), ((0, 0), (0, 1), (1, 1), (1, 0)))
                mesh.box(1, q0 + UP * 0.05 + s.right(d0) * side * 0.2, s.right(d0) * 0.5, UP * 0.05, s.tangent(d0) * 0.08, uv_scale=1.0)
                if k in gaps:
                    stall = barrier_line(road, d0, side, 4.5)
                    prop = ("sd_scarfstand", "sd_foodtruck", "sd_kiosk")[k % 3]
                    yaw = p.face_road(stall[0], stall[2]) if prop != "sd_foodtruck" else float(np.degrees(np.arctan2(-s.tangent(d0)[2], s.tangent(d0)[0])))
                    p.place(prop, "Fan Street", float(stall[0]), float(stall[2]), yaw, 1.0, 0.0, force=True)
                    continue
                if (k // 6) % 4 == 3:
                    continue
                c0, c1 = barrier_line(road, d0, side, 1.6), barrier_line(road, d1, side, 1.6)
                c0[1] = c1[1] = sd.GROUND
                u0, u1 = d0 / 5.6, d1 / 5.6
                slot = 0 if side > 0 else 1
                shade = 0.88 + 0.12 * np.sin(k * 1.3)
                crowd.flat_quad(slot, (c0, c0 + UP * 3.2, c1 + UP * 3.2, c1), ((u0, 0), (u0, 1), (u1, 1), (u1, 0)), (shade, shade, shade))
        for d in np.arange(a + 8.0, b - 4.0, 16.0):
            _bunting(mesh, road, d, 7.0)
    for c, f, toward, half_f, half_r, height in fronts:
        face = c + toward * (half_r + 0.3)
        for k in range(1 if half_f < 11.0 else 2):
            along = f * (half_f * (0.45 if k else -0.45) if half_f >= 11.0 else 0.0)
            lo, hi = face + along + UP * 6.0, face + along + UP * (height - 1.0)
            r = np.cross(toward, UP) * 2.2
            u = 0.25 * int(rng.integers(4))
            quad(mesh, 3, (lo - r, hi - r, hi + r, lo + r), ((u, 0), (u, 1), (u + 0.25, 1), (u + 0.25, 0)), toward)
    ctx.details += [mesh, crowd]


def _bunting(mesh: MeshData, road, d: float, setback: float) -> None:
    """A string of pennants across the road from house to house, sagging in the middle."""
    a = barrier_line(road, d, -1.0, setback - 0.5)
    b = barrier_line(road, d, 1.0, setback - 0.5)
    a[1] = b[1] = 11.0
    n = 12
    pts = [a + (b - a) * t - UP * 2.6 * np.sin(np.pi * t) for t in np.linspace(0, 1, n + 1)]
    length = 0.0
    for p0, p1 in zip(pts[:-1], pts[1:]):
        seg = float(np.linalg.norm(p1 - p0))
        mesh.flat_quad(2, (p0 - UP * 1.3, p0, p1, p1 - UP * 1.3), ((length / 3.0, 0), (length / 3.0, 1), ((length + seg) / 3.0, 1),
                                                           ((length + seg) / 3.0, 0)))
        length += seg


def lamps(ctx) -> None:
    """Street lamps on arms along the plaza, the boulevard and the fan street, with a flag on each in the fan street,
    every 32 m on alternating sides."""
    world = ctx.world
    road = world.main
    s = road.spline
    m = world.track.mat
    mesh = MeshData("StreetLamps", [m("Steel"), m("StreetLamp"), m("Flag")])
    poles = MeshData("COL_StreetLamps", ["COL"])
    side = 1.0
    for d in np.arange(10.0, s.length, 32.0):
        zone = road.zone(d).item()
        if zone not in ("plaza", "island", "esplanade", "boulevard", "fanstreet", "bridge", "parkramp", "underpass"):
            continue
        side = -side
        if zone == "boulevard":
            side = 1.0
        c, r, f = s.point(d), s.right(d), s.tangent(d)
        if zone in ("island", "plaza", "esplanade"):
            reach = 39 if zone == "esplanade" else 34
            side = 1.0
            q = c + r * reach
            q[1] = sd.GROUND
            if not ctx.props.free(q[0], q[2], 0.5):
                continue
            poles.box(0, q + UP * 5, f * 0.18, UP * 5, r * 0.18)
        else:
            q = c + r * side * (float(road.barrier_at(d)) + (4.5 if zone == "fanstreet" else 1.4))
        q[1] = c[1] if zone in ("bridge", "parkramp") else sd.GROUND
        mesh.box(0, q + UP * 5.0, f * 0.18, UP * 5.0, r * 0.18, uv_scale=2.0)
        arm = q + UP * 10.0 - r * side * 1.6
        mesh.box(0, arm, r * 1.8, UP * 0.12, f * 0.12, uv_scale=2.0)
        mesh.box(1, arm - r * side * 1.4 - UP * 0.25, r * 0.6, UP * 0.15, f * 0.35, uv_scale=1.0)
        if zone == "fanstreet":
            u = 0.0 if int(d / 32.0) % 2 else 0.5
            mesh.flat_quad(2, (q + UP * 5.5 + f * 0.2, q + UP * 8.5 + f * 0.2, q + UP * 8.4 - r * side * 1.8, q + UP * 5.6 - r * side * 1.8),
                 ((u, 0.5), (u, 1.0), (u + 0.5, 1.0), (u + 0.5, 0.5)))
    ctx.details.append(mesh)
    ctx.walls.append(poles)
