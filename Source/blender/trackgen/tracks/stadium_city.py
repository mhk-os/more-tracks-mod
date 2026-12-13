# myoo-ignore: comments-in-file-header
"""The city round the stadium of the Stadium track: the multi-storey car park under the top deck, the trophy plaza
outside the stadium, the training ground, the tram viaduct with its station over the road and its terminus, the steel
arches of the river bridge, the fan mile's tents, trucks, buses, flags and the mascot, the bus square, the park round
the harbour, and the streets of houses (stadium_streets). Sizes are in the layout's metres."""
import numpy as np

from ..meshdata import MeshData
from ..props import along_x
from . import stadium_plan as sd
from . import stadium_streets as st
from .stadium_bowl import UP, both, quad
from .stadium_movers import hen, yaw_quat


def build(ctx) -> None:
    ctx.shade.update({"sd_bus": 0.4, "sd_foodtruck": 0.35, "sd_tent": 0.35, "sd_mascot": 0.42, "tree_round": 0.33,
                      "sd_trophy": 0.3, "tree_poplar": 0.25, "canal_boat": 0.0})
    blocks = st.Blocks()
    ctx.props.blocked = lambda x, z, r: st.blocked(ctx, blocks, x, z, r)
    houses = st.Houses(ctx, blocks)
    car_park(ctx)
    tram(ctx)
    river_bridge(ctx)
    plaza(ctx)
    training_ground(ctx)
    st.tv_tower(ctx)
    st.quay(ctx)
    fan_mile(ctx)
    stadium_square(ctx)
    st.old_town(ctx, houses)
    st.fan_street(ctx, houses)
    st.boulevard(ctx, houses)
    other_streets(houses)
    st.fill(houses)
    ctx.details.append(houses.mesh)
    st.lamps(ctx)
    park(ctx)


def _car_rows(cars: MeshData, rng, x0: float, x1: float, za: float, zb: float, level: float) -> None:
    """Parked cars in a row along each long edge of a floor band, facing in, some bays empty."""
    rows = ((za + 4.4, 1.0), (zb - 4.4, -1.0)) if zb - za >= 12.0 else ((za + 4.4, 1.0),)
    for z_row, face in rows:
        for x in np.arange(x0 + 6.0, x1 - 6.0, 4.6):
            if rng.random() < 0.35:
                continue
            tint = st.CAR_TINTS[int(rng.integers(len(st.CAR_TINTS)))]
            st._car(cars, np.array([x, level, z_row]), np.array([0.0, 0.0, face]), tint)


ARCH = 26.0  # height of the river bridge's arches over the deck


def _arch(mesh: MeshData, road, a: float, span: float, side: float) -> None:
    """One steel arch over the bridge from a for span metres along the road, on one side, with hangers to the deck."""
    s = road.spline
    ts = np.linspace(0.0, 1.0, 17)
    pts = []
    for t in ts:
        d = a + span * t
        pts.append(s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 1.2) + UP * (ARCH * 4 * t * (1 - t) - 0.5))
    for k, (p0, p1) in enumerate(zip(pts[:-1], pts[1:])):
        along = p1 - p0
        length = np.linalg.norm(along)
        f = along / length
        r = s.right(a + span * (k + 0.5) / 16)
        mesh.box(0, (p0 + p1) / 2, f * length / 2 * 1.04, np.cross(f, r) * 0.7, r * 0.6, uv_scale=3.0)
        h = p0[1] - s.point(a + span * k / 16)[1]
        if 0 < k < 16 and k % 2 == 0 and h > 1.5:
            mesh.box(0, np.array([p0[0], p0[1] - h / 2, p0[2]]), r * 0.12, UP * h / 2, f * 0.12, uv_scale=2.0)


def car_park(ctx) -> None:
    """The multi-storey car park under the top deck the road crosses: open floors on columns with parapets round
    their edges and parked cars, the roof beside the road at the deck's height."""
    m = ctx.world.track.mat
    rng = ctx.rng
    mesh = MeshData("CarPark", [m("Concrete"), m("Wall"), m("ParkLines")])
    cars = MeshData("ParkedCars", [m("CarPaint"), m("CarGlass")])
    x0, z0, x1, z1 = sd.CAR_PARK
    zc = (z0 + z1) / 2
    deck = 13.8
    for level in (3.0, 6.0, 9.0, sd.DECK - 0.04):
        bands = ((z0, z1),) if level < sd.DECK - 1 else ((z0, zc - deck), (zc + deck, z1))
        for za, zb in bands:
            top = ((x0, level, za), (x0, level, zb), (x1, level, zb), (x1, level, za))
            quad(mesh, 2 if level > 1 else 0, top, ((x0 / 8, za / 8), (x0 / 8, zb / 8), (x1 / 8, zb / 8), (x1 / 8, za / 8)), UP)
            quad(mesh, 0, [(x, level - 0.45, z) for x, _, z in top], ((0, 0), (0, 4), (20, 4), (20, 0)), -UP)
            for z in (za, zb):
                if z not in (zc - deck, zc + deck):
                    both(mesh, 1, ((x0, level - 0.45, z), (x0, level + 1.1, z), (x1, level + 1.1, z), (x1, level - 0.45, z)),
                         ((0, 0), (0, 0.6), ((x1 - x0) / 4, 0.6), ((x1 - x0) / 4, 0)))
            for x in (x0, x1):
                both(mesh, 1, ((x, level - 0.45, za), (x, level + 1.1, za), (x, level + 1.1, zb), (x, level - 0.45, zb)),
                     ((0, 0), (0, 0.6), ((zb - za) / 4, 0.6), ((zb - za) / 4, 0)))
            _car_rows(cars, rng, x0, x1, za, zb, level)
    for x in np.arange(x0 + 2.0, x1, 16.0):
        for z in (z0 + 1.0, zc - 7.0, zc + 7.0, z1 - 1.0):
            top = 11.9 if abs(z - zc) > deck else 10.3
            mesh.box(0, (x, top / 2, z), (0.7, 0, 0), (0, top / 2 + 0.3, 0), (0, 0, 0.7), uv_scale=3.0)
    ctx.details += [mesh, cars]


def tram(ctx) -> None:
    """The tram viaduct north and south across the city on piers, with its rails, and the station over the road: a
    wide deck with platforms and shelters on walls beside the road, the underpass below it lit by lamps."""
    m = ctx.world.track.mat
    mesh = MeshData("TramViaduct", [m("Concrete"), m("Steel"), m("TunnelLamp"), m("Roof")])
    x = sd.TRAM_X
    top = sd.TRAM_DECK
    sx0, sz0, sx1, sz1 = st.STATION
    # The plain viaduct north and south of the station.
    for za, zb in ((sd.TRAM_SOUTH, sz0), (sz1, sd.TRAM_NORTH)):
        lo, hi = min(za, zb), max(za, zb)
        mesh.box(0, (x, top - 0.7, (lo + hi) / 2), (6.0, 0, 0), (0, 0.7, 0), (0, 0, (hi - lo) / 2), uv_scale=6.0)
        for side in (-1.0, 1.0):
            mesh.box(0, (x + side * 5.8, top + 0.5, (lo + hi) / 2), (0.2, 0, 0), (0, 0.5, 0), (0, 0, (hi - lo) / 2), uv_scale=4.0)
        for z in np.arange(lo + 10.0, hi - 4.0, 24.0):
            mesh.box(0, (x, (top - 1.4) / 2, z), (1.4, 0, 0), (0, (top - 1.4) / 2 + 0.4, 0), (0, 0, 1.4), uv_scale=4.0)
    mesh.box(0, (x, top + 1.0, sd.TRAM_NORTH + 1.0), (4.5, 0, 0), (0, 1.0, 0), (0, 0, 1.0), uv_scale=3.0)
    # The station's deck, the platforms with shelters and the walls carrying it beside the road.
    mesh.box(0, ((sx0 + sx1) / 2, top - 0.8, (sz0 + sz1) / 2), ((sx1 - sx0) / 2, 0, 0), (0, 0.8, 0), (0, 0, (sz1 - sz0) / 2),
             uv_scale=6.0)
    for side in (-1.0, 1.0):
        px = x + side * 9.0
        mesh.box(0, (px, top + 0.5, (sz0 + sz1) / 2), (5.0, 0, 0), (0, 0.5, 0), (0, 0, (sz1 - sz0) / 2 - 4.0), uv_scale=4.0)
        for z in np.arange(sz0 + 10.0, sz1 - 8.0, 9.0):
            mesh.box(1, (px + side * 3.0, top + 3.5, z), (0.15, 0, 0), (0, 2.5, 0), (0, 0, 0.15), uv_scale=2.0)
        quad(mesh, 3, ((px - 4.5, top + 6.0, sz0 + 8.0), (px - 4.5, top + 6.0, sz1 - 6.0), (px + 4.5, top + 6.4, sz1 - 6.0),
                       (px + 4.5, top + 6.4, sz0 + 8.0)), ((0, 0), (0, 6), (1, 6), (1, 0)), UP)
        quad(mesh, 3, ((px - 4.5, top + 5.9, sz0 + 8.0), (px - 4.5, top + 5.9, sz1 - 6.0), (px + 4.5, top + 6.3, sz1 - 6.0),
                       (px + 4.5, top + 6.3, sz0 + 8.0)), ((0, 0), (0, 6), (1, 6), (1, 0)), -UP)
    road = ctx.world.main
    d, _ = road.spline.nearest(np.array([[x, -399.0]]))
    c, r = road.spline.point(d[0]), road.spline.right(d[0])
    reach = float(road.barrier_at(d[0])) + 1.4
    under = top - 1.6
    for side in (-1.0, 1.0):
        wz = c[2] + r[2] * side * reach
        for face in (-1.0, 1.0):
            quad(mesh, 0, ((sx0, sd.GROUND - 0.5, wz), (sx0, under, wz), (sx1, under, wz), (sx1, sd.GROUND - 0.5, wz)),
                 ((0, 0), (0, 2), (8, 2), (8, 0)), np.array([0.0, 0.0, face]))
        for lamp_x in np.arange(sx0 + 4.0, sx1, 8.0):
            mesh.box(2, (lamp_x, under - 0.12, c[2] + r[2] * side * (reach - 4.0)), (1.4, 0, 0), (0, 0.12, 0), (0, 0, 0.4), uv_scale=1.0)
    for z in (sz0 + 3.0, sz1 - 3.0):
        for px in np.arange(sx0 + 3.0, sx1, 11.0):
            mesh.box(0, (px, under / 2, z), (1.0, 0, 0), (0, under / 2 + 0.4, 0), (0, 0, 1.0), uv_scale=3.0)
    for lat in (-2.4, 2.4):
        for rail in (-0.75, 0.75):
            mesh.box(1, (x + lat + rail, top + 0.12, (sd.TRAM_SOUTH + sd.TRAM_NORTH) / 2), (0.1, 0, 0), (0, 0.12, 0),
                     (0, 0, (sd.TRAM_NORTH - sd.TRAM_SOUTH) / 2), uv_scale=4.0)
    ctx.details.append(mesh)
    ctx.props.occupied.append((x, -399.0, 30.0))


def river_bridge(ctx) -> None:
    """Two red steel arches over the river bridge, one each side of the road, with hangers down to the deck."""
    road = ctx.world.main
    s = road.spline
    m = ctx.world.track.mat
    mesh = MeshData("BridgeArches", [m("Arch")])
    river = next(w for w in ctx.world.waters if w.spec.name == "River")
    for a, b, zone in road.zones:
        if zone != "bridge":
            continue
        mid = s.point((a + b) / 2)
        if river.distance(mid[[0, 2]][None])[0] > 30.0:
            continue
        a, b = a - 6.0, b + 6.0
        span = b - a
        for side in (-1.0, 1.0):
            _arch(mesh, road, a, span, side)
        # Cross bracing between the arches over their crowns, high above the karts.
        for t in (0.35, 0.5, 0.65):
            d = a + span * t
            c, r = s.point(d), s.right(d)
            lat = float(road.barrier_at(d)) + 1.2
            h = ARCH * 4 * t * (1 - t) - 0.5
            mesh.box(0, c + UP * h, r * lat, UP * 0.35, s.tangent(d) * 0.35, uv_scale=3.0)
    ctx.details.append(mesh)


def _line(mesh: MeshData, slot: int, a, b, y: float, width: float = 0.5) -> None:
    a, b = np.array([a[0], y, a[1]]), np.array([b[0], y, b[1]])
    f = b - a
    f /= max(np.linalg.norm(f), 1e-6)
    r = np.cross(UP, f) * width / 2
    quad(mesh, slot, (a - r, b - r, b + r, a + r), ((0, 0), (0, 1), (1, 1), (1, 0)), UP)


def training_ground(ctx) -> None:
    """The training ground the road runs through on its tartan path: 3 pitches on the lawn with their lines, goals,
    catch nets behind them, low fences, floodlight poles, cones and players training, a small stand by the east
    pitch, the clubhouse in the road's bend and the club museum with its colonnade."""
    m = ctx.world.track.mat
    mesh = MeshData("TrainingGround", [m("LineWhite"), m("GoalPost"), m("Net"), m("Steel"), m("FloodLamp"), m("Cone"), m("Seats"),
                                       m("Concrete"), m("Signs"), m("FacadeBrick"), m("FacadeOffice"), m("RoofTop"), m("Roof")])
    for k, (cx, cz) in enumerate(sd.TRAINING):
        _pitch(ctx, mesh, cx, cz, k)
    _stand(mesh, sd.TRAINING[0][0] + sd.TRAINING_SIZE[0] / 2 + 8.0, sd.TRAINING[0][1])
    _clubhouse(ctx, mesh)
    _museum(ctx, mesh)
    ctx.details.append(mesh)


def _pitch(ctx, mesh: MeshData, cx: float, cz: float, k: int) -> None:
    """One training pitch: its lines, goals with nets and catch nets behind them, a low fence round it, floodlights
    at its corners, a slalom of cones and players training."""
    p = ctx.props
    w, h = sd.TRAINING_SIZE
    y = sd.GROUND + 0.03
    hw, hh = w / 2, h / 2
    corners = [(cx - hw, cz - hh), (cx - hw, cz + hh), (cx + hw, cz + hh), (cx + hw, cz - hh)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        _line(mesh, 0, a, b, y)
    _line(mesh, 0, (cx - hw, cz), (cx + hw, cz), y)
    circle = [(cx + 9.0 * np.cos(t), cz + 9.0 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 21)]
    for a, b in zip(circle[:-1], circle[1:]):
        _line(mesh, 0, a, b, y)
    for s in (-1.0, 1.0):
        box = [(cx - 16.0, cz + s * hh), (cx - 16.0, cz + s * (hh - 14.0)), (cx + 16.0, cz + s * (hh - 14.0)), (cx + 16.0, cz + s * hh)]
        for a, b in zip(box[:-1], box[1:]):
            _line(mesh, 0, a, b, y)
        gz = cz + s * hh
        for gx in (cx - 4.0, cx + 4.0):
            mesh.box(1, (gx, sd.GROUND + 1.4, gz), (0.15, 0, 0), (0, 1.4, 0), (0, 0, 0.15), uv_scale=1.0)
        mesh.box(1, (cx, sd.GROUND + 2.8, gz), (4.15, 0, 0), (0, 0.15, 0), (0, 0, 0.15), uv_scale=1.0)
        mesh.flat_quad(2, ((cx - 4.0, sd.GROUND, gz + s * 2.2), (cx - 4.0, sd.GROUND + 2.8, gz), (cx + 4.0, sd.GROUND + 2.8, gz),
                       (cx + 4.0, sd.GROUND, gz + s * 2.2)), ((0, 0), (0, 1.5), (4, 1.5), (4, 0)))
        # The tall catch net behind the goal.
        nz = gz + s * 5.0
        mesh.flat_quad(2, ((cx - 14.0, sd.GROUND, nz), (cx - 14.0, sd.GROUND + 9.0, nz), (cx + 14.0, sd.GROUND + 9.0, nz),
                       (cx + 14.0, sd.GROUND, nz)), ((0, 0), (0, 4.5), (14, 4.5), (14, 0)))
        for nx in (cx - 14.0, cx, cx + 14.0):
            mesh.box(3, (nx, sd.GROUND + 4.6, nz), (0.12, 0, 0), (0, 4.6, 0), (0, 0, 0.12), uv_scale=1.0)
    # A low fence round the pitch.
    fw, fh = hw + 6.0, hh + 9.0
    fence = [(cx - fw, cz - fh), (cx - fw, cz + fh), (cx + fw, cz + fh), (cx + fw, cz - fh)]
    if k == 0:
        # The walk behind the trophy reaches the north fence of the practice pitch.
        wall = MeshData("COL_PracticeFence", ["COL"])
        wall.box(0, (cx, sd.GROUND + 0.6, cz + fh), (fw, 0, 0), UP * 0.9, (0, 0, 0.08))
        ctx.walls.append(wall)
    for a, b in zip(fence, fence[1:] + fence[:1]):
        length = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        mesh.flat_quad(2, ((a[0], sd.GROUND, a[1]), (a[0], sd.GROUND + 1.35, a[1]), (b[0], sd.GROUND + 1.35, b[1]), (b[0], sd.GROUND, b[1])),
             ((0, 0), (0, 0.7), (length / 2.0, 0.7), (length / 2.0, 0)))
        mesh.flat_quad(3, ((a[0], sd.GROUND + 1.35, a[1]), (a[0], sd.GROUND + 1.5, a[1]), (b[0], sd.GROUND + 1.5, b[1]), (b[0], sd.GROUND + 1.35, b[1])),
             ((0, 0), (0, 0.1), (1, 0.1), (1, 0)))
    for sx, sz in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        q = np.array([cx + sx * (fw + 1.0), 0.0, cz + sz * (fh - 18.0)])
        mesh.box(3, q + UP * 9.0, np.array([0.25, 0, 0]), UP * 9.0, np.array([0, 0, 0.25]), uv_scale=2.0)
        face = np.array([-sx, -1.2, 0.0])
        face /= np.linalg.norm(face)
        head = q + UP * 18.2 - np.array([sx, 0, 0]) * 0.6
        quad(mesh, 4, (head + np.array([0, -0.9, -2.0]), head + np.array([0, 0.9, -2.0]), head + np.array([0, 0.9, 2.0]),
                       head + np.array([0, -0.9, 2.0])), ((0, 0), (0, 1), (2, 1), (2, 0)), face)
        if sx == (1 if k == 2 else -1):
            ctx.layout.setdefault("bakedLights", []).append({
                "pos": (head + face).tolist(), "color": [0.68, 0.83, 1.0], "intensity": 5, "range": 23,
            })
    for j in range(8):
        _cone(mesh, np.array([cx + (j % 2 * 2 - 1) * 3.0, sd.GROUND, cz - hh + 22.0 + j * 5.0]))
    for j in range(6):
        # Warm up in pairs facing each other across the cone lane.
        side = 1 if j % 2 else -1
        x, z = cx + side * p.r(12, hw - 6), cz + (j // 2 - 1) * 22 + p.r(-5, 5)
        face = yaw_quat(-side * np.pi / 2 + p.r(-0.2, 0.2))
        hen(ctx, f"Practice{k}_{j}", ("Red", "Blue")[(j + k) % 2], "Practice",
            [[0, x, sd.GROUND, z, *face]], 0.66 + 0.03 * j)
        p.occupied.append((x, z, 2.6))
    x, z = cx + p.r(-0.6, 0.6), cz + hh - 3
    keys = [[t, x + dx, sd.GROUND, z, *yaw_quat(np.pi)] for t, dx in ((0, -2), (1.2, 2))]
    hen(ctx, f"PracticeKeeper{k}", ("Red", "Blue")[k % 2], "Practice", keys, 2.4, keeper=True)
    p.occupied.append((x, z, 4.6))


def _cone(mesh: MeshData, base: np.ndarray) -> None:
    """A training cone, an orange cone on a square foot."""
    ring = [base + np.array([np.cos(a) * 0.45, 0.06, np.sin(a) * 0.45]) for a in np.linspace(0, 2 * np.pi, 7)]
    tip = base + UP * 1.1
    for a, b in zip(ring[:-1], ring[1:]):
        st.tri(mesh, 5, (a, b, tip), ((0, 0), (1, 0), (0.5, 1)), (a + b) / 2 - base)
    mesh.box(5, base + UP * 0.03, np.array([0.6, 0, 0]), UP * 0.04, np.array([0, 0, 0.6]), uv_scale=1.0)


def _stand(mesh: MeshData, x: float, z: float) -> None:
    """A small stand of 5 rows facing west over the east pitch, under a sloping roof on posts."""
    half = 30.0
    for k in range(5):
        x0, x1 = x + k * 2.2, x + (k + 1) * 2.2
        h0, h1 = sd.GROUND + 0.8 + k * 1.1, sd.GROUND + 0.8 + (k + 1) * 1.1
        quad(mesh, 6, ((x0, h0, z - half), (x1, h0, z - half), (x1, h0, z + half), (x0, h0, z + half)),
             ((0, 0), (0, 0.5), (12, 0.5), (12, 0)), UP)
        quad(mesh, 6, ((x1, h0, z - half), (x1, h1, z - half), (x1, h1, z + half), (x1, h0, z + half)),
             ((0, 0.5), (0, 1), (12, 1), (12, 0.5)), np.array([-1.0, 0.0, 0.0]))
    x_back = x + 11.0
    quad(mesh, 7, ((x, sd.GROUND - 0.3, z - half), (x, sd.GROUND + 0.8, z - half), (x, sd.GROUND + 0.8, z + half), (x, sd.GROUND - 0.3, z + half)),
         ((0, 0), (0, 0.2), (10, 0.2), (10, 0)), np.array([-1.0, 0.0, 0.0]))
    for e in (-1.0, 1.0):
        quad(mesh, 7, ((x, sd.GROUND - 0.3, z + e * half), (x, sd.GROUND + 6.3, z + e * half), (x_back, sd.GROUND + 6.3, z + e * half),
                       (x_back, sd.GROUND - 0.3, z + e * half)), ((0, 0), (0, 1), (2, 1), (2, 0)), np.array([0.0, 0.0, e]))
    quad(mesh, 7, ((x_back, sd.GROUND - 0.3, z - half), (x_back, sd.GROUND + 11.0, z - half), (x_back, sd.GROUND + 11.0, z + half),
                   (x_back, sd.GROUND - 0.3, z + half)), ((0, 0), (0, 2), (10, 2), (10, 0)), np.array([1.0, 0.0, 0.0]))
    roof = ((x - 2.0, sd.GROUND + 10.0, z - half - 1.0), (x_back + 0.5, sd.GROUND + 11.5, z - half - 1.0),
            (x_back + 0.5, sd.GROUND + 11.5, z + half + 1.0), (x - 2.0, sd.GROUND + 10.0, z + half + 1.0))
    mesh.flat_quad(12, roof, ((0, 0), (1.5, 0), (1.5, 6), (0, 6)))
    for zz in np.linspace(z - half + 2.0, z + half - 2.0, 6):
        mesh.box(3, (x - 1.0, sd.GROUND + 5.0, zz), (0.15, 0, 0), (0, 5.0, 0), (0, 0, 0.15), uv_scale=1.0)


def _sign(mesh: MeshData, centre: np.ndarray, right: np.ndarray, half_w: float, half_h: float, row: int, facing) -> None:
    """A sign of the signs texture (row 0 at its top: the cup final billboard, the museum, the clubhouse, the training
    ground)."""
    v0, v1 = 1.0 - (row + 1) / 4, 1.0 - row / 4
    quad(mesh, 8, (centre - right * half_w - UP * half_h, centre - right * half_w + UP * half_h, centre + right * half_w + UP * half_h,
                   centre + right * half_w - UP * half_h), ((0, v0), (0, v1), (1, v1), (1, v0)), facing)


def _hall(mesh: MeshData, slot: int, c: np.ndarray, half_x: float, half_z: float, height: float, tile: float, storeys: float) -> None:
    """An axis-aligned box house round c with walls of the slot's facade and a flat roof."""
    f, r = np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])
    corners = [c - f * half_x - r * half_z, c - f * half_x + r * half_z, c + f * half_x + r * half_z, c + f * half_x - r * half_z]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        u = float(np.linalg.norm(b - a)) / tile
        quad(mesh, slot, (a + UP * (sd.GROUND - 0.4), a + UP * height, b + UP * height, b + UP * (sd.GROUND - 0.4)),
             ((0, 0), (0, storeys), (u, storeys), (u, 0)), (a + b) / 2 - c)
    top = [q + UP * height for q in corners]
    quad(mesh, 11, top, tuple((q[0] / 10.0, q[2] / 10.0) for q in top), UP)


def _clubhouse(ctx, mesh: MeshData) -> None:
    """The clubhouse in the bend of the road: a 2 storey brick house with a flat roof and its name over the door,
    facing the road to the north."""
    x, z = sd.CLUBHOUSE
    c = np.array([x, 0.0, z])
    _hall(mesh, 9, c, 16.0, 9.0, 9.6, 7.0, 2.0)
    _sign(mesh, c + np.array([0.0, 7.6, 9.3]), np.array([-1.0, 0.0, 0.0]), 8.0, 2.0, 2, np.array([0.0, 0.0, 1.0]))
    ctx.props.occupied.append((x, z, 18.0))


def _museum(ctx, mesh: MeshData) -> None:
    """The club museum: a glass hall behind a colonnade of 8 white columns under a pediment, its name over the
    columns and a trophy on a plinth in front, facing south over the boulevard."""
    x, z = sd.MUSEUM
    c = np.array([x, 0.0, z])
    half_x, half_z = 24.0, 14.0
    f, r = np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0])
    _hall(mesh, 10, c, half_x, half_z, 16.0, 6.0, 3.0)
    front = c - r * (half_z + 6.0)
    mesh.box(7, front + UP * 0.6, f * (half_x + 2.0), UP * 0.6, r * 6.5, uv_scale=4.0)
    for k in range(8):
        col = front + f * (-half_x + 2.0 + k * (2 * half_x - 4.0) / 7)
        mesh.box(1, col + UP * (1.2 + 6.0), f * 0.9, UP * 6.0, r * 0.9, uv_scale=2.0)
    beam = front + UP * 14.6
    mesh.box(7, beam, f * (half_x + 1.0), UP * 1.4, r * 6.2, uv_scale=4.0)
    apex = beam + UP * 7.0
    for e in (-1.0, 1.0):
        st.tri(mesh, 7, (beam - f * (half_x + 1.0) + UP * 1.4 + r * e * 6.2, apex + r * e * 6.2, beam + f * (half_x + 1.0) + UP * 1.4 + r * e * 6.2),
               ((0, 0), (2, 1), (4, 0)), r * e)
        quad(mesh, 11, (beam + UP * 1.4 + f * e * (half_x + 1.5) - r * 6.6, beam + UP * 1.4 + f * e * (half_x + 1.5) + r * 6.6,
                        apex + r * 6.6, apex - r * 6.6), ((0, 0), (2, 0), (2, 2), (0, 2)), f * e + UP)
    _sign(mesh, beam - r * 6.3, f, 14.0, 1.3, 1, -r)
    p = ctx.props
    statue = front - r * 18.0
    mesh.box(7, statue + UP * 1.5, f * 3.0, UP * 1.5, r * 3.0, uv_scale=2.0)
    p.place("sd_trophy", "Museum", float(statue[0]), float(statue[2]), 180.0, 1.0, 0.0, force=True, y=sd.GROUND + 3.0)
    ctx.props.occupied.append((x, z, 30.0))


def plaza(ctx) -> None:
    """The trophy plaza outside the stadium: the giant cup trophy on its plinth on a round island with a hedge round
    its flower bed, the cup final billboard on the car park's south face and trees along the road."""
    m = ctx.world.track.mat
    mesh = MeshData("TrophyPlaza", [m("QuayWall"), m("Hedge"), m("Meadow"), m("Concrete"), m("Signs")])
    walls = MeshData("COL_TrophyIsland", ["COL"])
    x, z, rad = sd.TROPHY_ISLAND
    c = np.array([x, sd.GROUND, z])
    ring = [c + np.array([np.cos(a), 0.0, np.sin(a)]) * rad for a in np.linspace(0, 2 * np.pi, 25)]
    inner = [c + (q - c) * 0.82 for q in ring]
    mesh.wall_run(3, ring, 0.6, -0.2, 0.6, 2.0)
    mesh.wall_run(1, inner, 1.4, 0.0, 1.8, 1.5)
    walls.wall_run(0, inner, 1.4, -0.4, 2.2, 1.5)
    for a, b, ia, ib in zip(ring[:-1], ring[1:], inner[:-1], inner[1:]):
        st.tri(mesh, 2, (c + UP * 0.15, ib + UP * 0.15, ia + UP * 0.15), ((0, 0), (1, 0), (0, 1)), UP)
        st.tri(mesh, 2, (ia + UP * 0.15, ib + UP * 0.15, b + UP * 0.15), ((0, 0), (1, 0), (0, 1)), UP)
        st.tri(mesh, 2, (ia + UP * 0.15, b + UP * 0.15, a + UP * 0.15), ((0, 0), (0, 1), (1, 1)), UP)
    mesh.box(0, c + UP * 3.5, np.array([5.0, 0, 0]), UP * 3.5, np.array([0, 0, 5.0]), uv_scale=3.0)
    mesh.box(0, c + UP * 7.3, np.array([5.6, 0, 0]), UP * 0.3, np.array([0, 0, 5.6]), uv_scale=3.0)
    ctx.walls.append(walls)
    for dx in (-1, 1):
        for dz in (-1, 1):
            q = c + np.array([dx * 7.5, 0.6, dz * 7.5])
            mesh.box(3, q, (0.85, 0, 0), UP * 0.4, (0, 0, 0.85))
            mesh.box(mesh.slot(m("StreetLamp")), q + UP * 0.48, (0.65, 0, 0), UP * 0.1, (0, 0, 0.65))
            ctx.layout.setdefault("bakedLights", []).append({
                "pos": (q + UP).tolist(), "color": [1.0, 0.64, 0.23], "intensity": 4, "range": 10,
            })
    ctx.props.place("sd_trophy", "Trophy Plaza", x, z, 180.0, 3.0, 0.0, force=True, y=sd.GROUND + 7.6)
    ctx.props.occupied.append((x, z, rad + 4.0))
    z0 = sd.CAR_PARK[1]
    _sign_board(mesh, np.array([-269.0, 6.5, z0 - 0.5]), np.array([1.0, 0.0, 0.0]), 21.0, 5.25, np.array([0.0, 0.0, -1.0]))
    ctx.details.append(mesh)
    road = ctx.world.main
    for a, b in st.spans(road, "plaza"):
        ctx.props.along_road(road, "tree_round", "Plaza Trees", 26.0, 5.0, (0.8, 1.0), 1.0, sides=(1.0,),
                             start=a + 10.0, end=b - 10.0, face=False)


def _sign_board(mesh: MeshData, centre: np.ndarray, right: np.ndarray, half_w: float, half_h: float, facing: np.ndarray) -> None:
    """The cup final billboard (the signs texture's top row) in a steel frame."""
    quad(mesh, 4, (centre - right * half_w - UP * half_h, centre - right * half_w + UP * half_h, centre + right * half_w + UP * half_h,
                   centre + right * half_w - UP * half_h), ((0, 0.75), (0, 1), (1, 1), (1, 0.75)), facing)
    mesh.box(3, centre - facing * 0.3, right * (half_w + 0.5), UP * (half_h + 0.5), facing * 0.25, uv_scale=4.0)


def _flag_pole(mesh: MeshData, wall: MeshData, q: np.ndarray, f: np.ndarray, height: float, colour: int) -> None:
    """A flag pole at q with its flag flying along f, red (colour 0) or blue (1), and a thin wall for the karts."""
    mesh.box(0, q + UP * height / 2, np.array([0.12, 0, 0]), UP * height / 2, np.array([0, 0, 0.12]), uv_scale=2.0)
    u = 0.5 * colour
    mesh.flat_quad(1, (q + UP * (height - 3.2), q + UP * height, q + f * 5.0 + UP * (height - 0.1), q + f * 5.0 + UP * (height - 3.1)),
         ((u, 0.5), (u, 1.0), (u + 0.5, 1.0), (u + 0.5, 0.5)))
    r = np.cross(UP, f)
    for side in (f, r):
        both(wall, 0, (q - side * 0.25 - UP * 0.5, q - side * 0.25 + UP * 3.0, q + side * 0.25 + UP * 3.0, q + side * 0.25 - UP * 0.5),
             ((0, 0),) * 4)


def fan_mile(ctx) -> None:
    """The fan mile's plaza on both sides of the boulevard: flags along its edges, 2 banner arches over it, the fan
    tents, food trucks and merchandise stands, the team buses further out, the trophy by the grid and the giant
    inflatable mascot."""
    world = ctx.world
    road = world.main
    s = road.spline
    m = world.track.mat
    p = ctx.props
    rng = ctx.rng
    mesh = MeshData("FanMile", [m("Steel"), m("Flag"), m("FanBanner")])
    wall = MeshData("COL_FanMile", ["COL"])
    a, b = next((za, zb) for za, zb, zone in road.zones if zone == "fanmile")
    edge = float(road.half_at(a)) + 2.4 * world.track.size
    for k, d in enumerate(np.arange(a + 8.0, b - 4.0, 16.0)):
        f = s.tangent(d)
        for side in (-1.0, 1.0):
            q = s.point(d) + s.right(d) * side * edge
            q[1] = sd.GROUND
            _flag_pole(mesh, wall, q, f, 11.0, (k + (side > 0)) % 2)
    for d in (a + 120.0, b - 40.0):
        c, r = s.point(d), s.right(d)
        f = s.tangent(d)
        span = edge + 1.0
        for side in (-1.0, 1.0):
            q = c + r * side * span
            q[1] = sd.GROUND
            mesh.box(0, q + UP * 6.0, r * 0.5, UP * 6.0, f * 0.5, uv_scale=2.0)
            both(wall, 0, (q - f * 0.6 - UP * 0.5, q - f * 0.6 + UP * 3.0, q + f * 0.6 + UP * 3.0, q + f * 0.6 - UP * 0.5), ((0, 0),) * 4)
            both(wall, 0, (q - r * 0.6 - UP * 0.5, q - r * 0.6 + UP * 3.0, q + r * 0.6 + UP * 3.0, q + r * 0.6 - UP * 0.5), ((0, 0),) * 4)
        top = c + UP * 11.0
        mesh.flat_quad(2, (top - r * span - UP * 1.6, top - r * span + UP * 1.6, top + r * span + UP * 1.6, top + r * span - UP * 1.6),
             ((0, 0), (0, 1), (1, 1), (1, 0)))
    finish = world.finish
    q = s.point(finish - 26.0) + s.right(finish - 26.0) * (edge + 11.0)
    item = p.place("sd_trophy", "Fan Mile", float(q[0]), float(q[2]), p.face_road(q[0], q[2]), 1.8, 0.5)
    if item:
        ctx.layout.setdefault("fx", []).append({"prefab": "VFX_Sparkle", "pos": [item["pos"][0], item["pos"][1] + 6.0, item["pos"][2]],
                                                "scale": 2.0})
    # Stands, tents and trucks in loose rows on each side, the buses at the back. Two food trucks in the front row grill
    # with smoke over them. Each smoke keeps some 90 particles alive, and the Low preset allows 500 in a frame.
    smokes = 0
    rows = ((edge + 8.0, ("sd_tent", "sd_foodtruck", "sd_scarfstand", "sd_kiosk", "sd_tent", "sd_foodtruck")),
            (edge + 20.0, ("sd_tent", "sd_kiosk", "sd_tent", "sd_scarfstand")),
            (edge + 32.0, ("sd_bus", "sd_tent", "sd_bus", "sd_foodtruck")))
    for lateral, kinds in rows:
        for side in (-1.0, 1.0):
            for k, d in enumerate(np.arange(a + rng.uniform(10, 30), b - 10.0, rng.uniform(26, 34))):
                prop = kinds[(k + int(side > 0)) % len(kinds)]
                q = s.point(d) + s.right(d) * side * (lateral + p.r(-2, 2))
                f = s.tangent(d)
                if prop in ("sd_bus", "sd_foodtruck"):
                    yaw = along_x(f) + p.r(-8, 8)
                else:
                    yaw = p.face_road(q[0], q[2]) + p.r(-20, 20)
                item = p.place(prop, "Fan Mile", float(q[0]), float(q[2]), yaw, p.r(0.95, 1.1), 1.0)
                if item and prop == "sd_foodtruck" and lateral == edge + 8.0 and smokes < 2:
                    smokes += 1
                    ctx.layout.setdefault("fx", []).append({"prefab": "VFX_Smoke", "pos": [item["pos"][0], item["pos"][1] + 6.5,
                                                                                         item["pos"][2]], "scale": 0.6})
    ctx.details.append(mesh)
    ctx.walls.append(wall)


def stadium_square(ctx) -> None:
    """The square south of the stadium where the team buses park, with fan tents and kiosks round it."""
    p = ctx.props
    for x in np.arange(-150.0, 160.0, 26.0):
        p.place("sd_bus", "Bus Park", float(x), -214.0 + p.r(-3, 3), 90.0 + p.r(-4, 4), 1.0, 1.0, force=True)
    for x in np.arange(-170.0, 200.0, 34.0):
        prop = ("sd_tent", "sd_kiosk", "sd_scarfstand")[int(abs(x)) % 3]
        p.place(prop, "Stadium Square", float(x) + p.r(-4, 4), -246.0 + p.r(-4, 4), p.r(-20, 20), p.r(0.95, 1.1), 1.0, force=True)


def other_streets(houses: st.Houses) -> None:
    """Houses behind the fan mile's plaza, beside the car park's ramp and round the stadium's concourse and the
    trophy plaza, mixed styles."""
    reach = houses.ctx.world.track.open_zones["fanmile"]
    st.street(houses, "fanmile", ("flats", "brick", "office"), (reach - 12.0, reach - 8.0), (9.0, 15.0), (8.0, 13.0), (4, 8),
              ("flat", "hip", "gable"), (2.0, 6.0))
    for zone in ("parkramp", "parkdeck", "concourse", "descent", "apron", "plaza"):
        st.street(houses, zone, ("flats", "brick", "office"), (8.0, 14.0), (9.0, 15.0), (8.0, 13.0), (4, 8), ("flat", "hip", "gable"),
                  (3.0, 8.0))


def park(ctx) -> None:
    """Trees, bushes and tufts of grass in the park round the harbour, and trees along the river north of the quay,
    with lawns on its banks."""
    world = ctx.world
    p = ctx.props

    def in_park(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return bool(sd.park(q)[0] > 6.0 and world.water_distance(q)[0] > 4.0)

    p.scatter("tree_round", "Park Trees", 50, (-860, -300, -440, 0), (0.9, 1.3), 3.0, in_park)
    p.scatter("bush", "Park Bushes", 50, (-860, -300, -440, 0), (0.9, 1.4), 1.0, in_park)
    river = next(w for w in world.waters if w.spec.name == "River")
    rs = river.spline
    for d in np.arange(8.0, rs.length, 18.0):
        if rs.point(d)[2] < -250.0:
            continue
        for side in (-1.0, 1.0):
            q = rs.point(d) + rs.right(d) * side * (river.spec.half + river.spec.bank + p.r(3.0, 6.0))
            p.place("tree_round", "River Trees", float(q[0]), float(q[2]), p.r(0, 360), p.r(0.9, 1.2), 1.0)
    rng = ctx.rng
    pts = np.stack([rng.uniform(-860, -440, 5000), rng.uniform(-300, 0, 5000)], 1)
    keep = (sd.park(pts) > 2.0) & (world.water_distance(pts) > 2.0) & (world.clearance(pts) > 1.0)
    ctx.foliage.clumps("Tufts", "Tuft", pts[keep][:1400], (0.6, 1.1), (0.35, 0.7))
