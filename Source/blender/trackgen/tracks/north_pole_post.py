# myoo-ignore: comments-in-file-header
"""The two marked passages through the floes and the post sleighs in the candy woods."""
import numpy as np

from ..meshdata import MeshData
from ..track import smooth
from .north_pole_factory import FLIGHT_PERIOD
from .north_pole_land import SEA_ICE
from .north_pole_shapes import UP, iceberg, pillar, string_lights, tube, wall_ring

EAST = np.array([1.0, 0.0, 0.0])
NORTH = np.array([0.0, 0.0, 1.0])


def _panel(mesh: MeshData, slot: int, centre: np.ndarray, right: np.ndarray, up: np.ndarray,
           uv: tuple[float, float] = (0, 1)) -> None:
    lo, hi = uv
    mesh.flat_quad(slot, (centre - right - up, centre - right + up, centre + right + up, centre + right - up),
                   ((lo, 0), (lo, 1), (hi, 1), (hi, 0)))


def _beacon(mesh: MeshData, base: np.ndarray, size: float, light: int) -> None:
    """Octagonal daymark with a flared gallery, lantern and pointed roof."""
    rim = [EAST * np.cos(a) + NORTH * np.sin(a) for a in np.arange(8) * (np.pi / 4)]
    foot = [base + v * 3.2 * size for v in rim]
    for slot, y, radius in ((0, 6, 2.8), (1, 10, 2.5), (0, 14, 2.2), (1, 18, 1.9), (2, 19, 3.3),
                            (2, 20, 3.3), (light, 20, 2), (light, 23, 2), (0, 23, 3), (0, 26, 0.05)):
        top = [base + (UP * y + v * radius) * size for v in rim]
        for k in range(8):
            mesh.flat_quad(slot, (foot[k - 1], top[k - 1], top[k], foot[k]), ((0, 0), (0, 1), (1, 1), (1, 0)))
        foot = top
    for v in rim[::2]:
        mesh.box(2, base + (v * 2 + UP * 21.5) * size, EAST * 0.14 * size, UP * 1.6 * size, NORTH * 0.14 * size)


def _ice_bridge(ctx, mesh: MeshData, wall: MeshData) -> None:
    """A broken ridge of blue ice, carved out above the outer channel. Only the two feet touch the racing surface."""
    m = ctx.world.track.mat
    ice, snow = mesh.slot(m("Glacier")), mesh.slot(m("Iceberg"))
    # Each cross-section runs from the underside of the arch to the crest.
    sections = ((334, -2, 8, 8), (334, 9, 8, 9), (339, 17, 7, 9), (347, 24, 6, 8),
                (357, 26, 6, 8), (368, 27, 8, 11), (379, 20, 7, 10), (384, 10, 8, 8), (384, -2, 8, 8))
    previous = None
    for i, (z, y, radius, depth) in enumerate(sections):
        before, after = sections[max(0, i - 1)], sections[min(i + 1, len(sections) - 1)]
        out = UP * (after[0] - before[0]) - NORTH * (after[1] - before[1])
        out *= radius / np.linalg.norm(out)
        c = np.array([161.0, y, z])
        ring = [c + out * v + EAST * depth * u for u, v in
                ((0.7, -1), (1, -0.3), (0.8, 0.75), (0.25, 1.2), (-0.8, 0.93), (-1, 0), (-0.65, -1))]
        if previous is not None:
            for j, point in enumerate(ring):
                face = (previous[j - 1], previous[j], point, ring[j - 1])
                mesh.flat_quad(snow if j in (3, 4) else ice, face, ((0, 0), (1, 0), (1, 1), (0, 1)))
        if i in (0, len(sections) - 1):
            wall_ring(wall, ring, SEA_ICE - 1, SEA_ICE + 9)
            ctx.props.occupied.append((c[0], z, 13))
        previous = ring
    for z, length in ((345, 4), (349, 7), (354, 5), (363, 6), (368, 7), (373, 4)):
        tip = np.array([166.0, 18 - length, z])
        top = tip + UP * (length + 4)
        for k in range(5):
            p, q = (top + 1.5 * (EAST * np.cos(a) + NORTH * np.sin(a)) for a in (k * 2 * np.pi / 5, (k + 1) * 2 * np.pi / 5))
            n = np.cross(p - tip, q - tip)
            n /= np.linalg.norm(n)
            mesh.tri(snow, mesh.vertex(tip, n, (0.5, 0)), mesh.vertex(p, n, (0, 1)), mesh.vertex(q, n, (1, 1)))
    for z in (337, 381):
        c = np.array([170.0, 9.0, z])
        mesh.box(2, c, EAST * 1.5, UP * 3.2, NORTH * 1.8)
        mesh.box(4, c + EAST, EAST * 0.8, UP * 2.7, NORTH * 1.3)


def lantern_channel(ctx, floes: MeshData, wall: MeshData) -> None:
    """The main line goes left of the lights. The wide right turn leads out past the igloos on blue arrows."""
    world = ctx.world
    m = world.track.mat
    mesh = MeshData("PolarBeacons", [m("SignalRed"), m("Trim"), m("Iron"), m("GoldLamp"), m("BlueLamp"), m("ChannelArrow")])
    # The lighthouse and paired low port lights stand on solid floes, never on a drivable strip of ice.
    _ice_bridge(ctx, mesh, wall)
    fork = (258, 306)
    for x, z, radius, height, size, light in ((*fork, 7, 4, 1.15, 3), (92, 323, 8, 9, 0, 0),
                                             (-29, 330, 8, 4, 0.7, 4), (19, 255, 9, 5, 0.55, 3),
                                             (190, 264, 8, 4, 0.55, 3), (90, 375, 7, 5, 0.55, 4),
                                             (-66, 280, 10, 7, 0, 0), (325, 357, 13, 14, 0, 0)):
        base = np.array([x, SEA_ICE - 0.2, z])
        outline = iceberg(floes, 0, base, radius, height, ctx.rng)
        wall_ring(wall, outline, SEA_ICE - 1, SEA_ICE + height)
        ctx.props.occupied.append((x, z, radius * 1.2))
        if size:
            _beacon(mesh, base + UP * height * 0.55, size, light)
        if (x, z) == fork:
            centre = base + UP * 12 + EAST * 3.5
            mesh.box(2, centre, EAST * 0.4, UP * 0.6, NORTH * 11)
            for side, uv in ((-1, (0, 0.5)), (1, (0.5, 1))):
                _panel(mesh, 5, centre + NORTH * side * 8 + EAST * 0.45, -UP * side * 5, NORTH * side * 6, uv)
    outer = world.road("Channel").spline
    main = world.main.spline
    start, end = main.nearest(outer.pts[[0, -1]][:, [0, 2]])[0]
    for spline, a, b, uv in ((main, start, end, (0, 0.5)), (outer, 0, outer.length, (0.5, 1))):
        for d in np.linspace(a + 35, b - 78, 10):
            pos = spline.point(d)
            pos[1] = float(ctx.terrain.surface(pos[[0, 2]])[0]) + 0.055
            _panel(mesh, 5, pos, spline.right(d) * 4.7, spline.tangent(d) * 5.2, uv)
    for d in (end + 4, end + 45, end + 75):
        c = main.point(d)
        c[1] = float(ctx.terrain.surface(c[[0, 2]])[0]) + 0.055
        _panel(mesh, 5, c, main.right(d) * 4.7, main.tangent(d) * 5.2, (0, 0.5))
    # Follow the jagged rim itself so there is no painted strip suspended over open water.
    for (x, z, radius), (_, rim, _) in zip(world.track.ground_holes, ctx.terrain.holes, strict=True):
        ctx.props.occupied.append((x, z, radius * 1.2 + 5))
        origin = np.array([x, SEA_ICE + 0.055, z])
        for i, a in enumerate(np.arange(24) * (np.pi / 12)):
            corners = []
            for angle in (a, a + np.pi / 12):
                ray = EAST * np.cos(angle) + NORTH * np.sin(angle)
                corners.extend(origin + ray * (rim(angle) + dr) for dr in (0.3, 1.9))
            p, q, r, s = corners
            mesh.flat_quad(i % 2, (p, r, s, q), ((0, 0), (0, 1), (1, 1), (1, 0)))
    ctx.details.append(mesh)


def _post_gate(ctx, mesh: MeshData, d: float) -> None:
    """Candy-striped gate with postal red, a snow cap and two stacks of parcels on the apron."""
    road = ctx.world.main
    line = road.spline
    c, r, t = line.point(d), line.right(d), line.tangent(d)
    out = float(road.barrier_at(d)) + 3.5
    for side in (-1, 1):
        foot = c + r * side * out
        foot[1] = float(ctx.terrain.surface(foot[[0, 2]])[0]) - 0.5
        pillar(mesh, 0, foot, c[1] + 19 - foot[1], 1.45)
        ctx.props.occupied.append((foot[0], foot[2], 2.0))
        for slot, y, width, height in ((1, 1.4, 2.3, 2), (2, 3.7, 2.5, 0.4), (2, 18.5, 2.1, 0.5), (3, 20.5, 1.4, 1.5)):
            mesh.box(slot, c + r * side * out + UP * y, r * width, UP * height, t * width, uv_scale=3)
        for along, prop, scale in ((-8, "np_mailbox", 3.2), (7, "np_gifts", 2.8), (13, "np_elf", 2.2)):
            q = c + r * side * (out + 4) + t * along
            ctx.props.place(prop, "Post Office", q[0], q[2], ctx.props.face_road(q[0], q[2], 18), scale, 0.5)
    centre = c + UP * 15
    mesh.box(1, centre, r * out, UP * 2, t * 1, uv_scale=4)
    mesh.box(2, centre, r * 14.5, UP * 4, t * 1.25, uv_scale=4)
    mesh.mound(4, centre - r * 15 + UP * 4, centre + r * 15 + UP * 4, 3.6, 1.4, 5)
    for side in (-1, 1):
        _panel(mesh, 5, centre - t * side * 1.3, r * side * 14, UP * 3.5)
    string_lights(mesh, 1, 6, c - r * out + UP * 12, c + r * out + UP * 12, 1.8, 1.8)


def _loading_bay(ctx, mesh: MeshData, d: float, side: int, toy: str) -> None:
    """A giant open parcel of toys beside each bend, the lid propped up on striped posts."""
    road = ctx.world.main
    r, t = road.spline.right(d) * side, road.spline.tangent(d)
    c = road.spline.point(d) + r * (float(road.barrier_at(d)) + 11)
    wrap = mesh.slot(ctx.world.track.mat("Wrap"))
    mesh.box(wrap, c + UP * 1.25, r * 7, UP * 2, t * 14, uv_scale=6)
    mesh.box(2, c + UP * 3.3, r * 7.6, UP * 0.35, t * 14.6)
    for sign in (-1, 1):
        for depth in (-5.8, 5.8):
            pillar(mesh, 0, c + t * 13 * sign + r * depth + UP * 3.4, 12, 0.75)
    lid = c + UP * 15.5
    mesh.box(wrap, lid, r * 8, UP * 1.2, t * 15, uv_scale=6)
    mesh.box(4, lid + UP * 1.3, r * 8.3, UP * 0.3, t * 15.3)
    mesh.box(2, lid, r * 8.2, UP * 1.7, t * 1.6)
    for sign in (-1, 1):
        bow = [lid + t * sign * u + UP * v for u, v in ((0, 2), (5, 2.5), (7, 4), (6, 6), (4, 6), (0, 2))]
        tube(mesh, 2, bow, 0.85, r, sides=6, cap=False)
    scale_to_fit = 9.5 / (ctx.props.sizes[toy][1] * ctx.world.track.size)
    for along, name, scale in ((-9, "np_gifts", 3.5), (0, toy, scale_to_fit), (9, "np_elf", 2.8)):
        p = c + t * along
        ctx.props.place(name, "Post Office", p[0], p[2], ctx.props.face_road(p[0], p[2], 12), scale, 0, y=c[1] + 3.65)
    ctx.props.occupied.append((c[0], c[2], 16))


def _flight(line, a: float, b: float, phase: float) -> np.ndarray:
    """Run low against traffic, changing lanes once, then bank over the trees to return above the run."""
    angle = 2 * np.pi * phase
    d = (a + b) / 2 + (b - a) / 2 * np.cos(angle)
    # The turns happen in the air. Cross the rail only once clear of the tallest canes.
    lift = float(smooth((0.54 - np.sin(angle)) / 0.64))
    lane = 7.5 * np.tanh(3 * np.cos(angle)) + 22 * np.sin(angle) * lift
    return line.point(d) + line.right(d) * lane + UP * (0.16 + 34 * lift)


def dispatch(ctx, start: float, end: float) -> None:
    """Race between the two sorting gates against loaded sleighs on the same clock as the presses."""
    road = ctx.world.main
    m = ctx.world.track.mat
    mesh = MeshData("PostOffice", [m("Candy"), m("Iron"), m("Brass"), m("GoldLamp"), m("RoofSnow"), m("PostSign"), m("StringLamp")])
    _post_gate(ctx, mesh, start + 10)
    _post_gate(ctx, mesh, end - 10)
    for offset, side, toy in ((77, -1, "np_teddy"), (165, 1, "np_horse"), (265, -1, "np_nutcracker"), (345, 1, "np_teddy")):
        _loading_bay(ctx, mesh, start + offset, side, toy)
    for d in np.arange(start + 42, end - 35, 25):
        for side in (-1, 1):
            q = road.spline.point(d) + road.spline.right(d) * side * (float(road.barrier_at(d)) + 2.3)
            ctx.props.place("np_lamp", "Dispatch Lights", q[0], q[2], ctx.props.face_road(q[0], q[2]), 1.55, 0.1)
    ctx.details.append(mesh)
    path = np.array([_flight(road.spline, start + 52, end - 52, k / 96) for k in range(96)])
    # Use the same centred tangent on both sides of the clip seam, even at the tight turns high above the road.
    tangent = np.roll(path, -1, axis=0) - np.roll(path, 1, axis=0)
    half_yaw = np.arctan2(tangent[:, 0], tangent[:, 2]) / 2
    poses = [[*p, 0, np.sin(a), 0, np.cos(a)] for p, a in zip(path, half_yaw)]
    scale = 1.5 * ctx.world.track.size
    width, height, length = np.array(ctx.props.sizes["np_sleigh"])[[2, 1, 0]] * scale
    for i, offset in enumerate((0, len(path) // 2)):
        keys = [[FLIGHT_PERIOD * k / len(poses), *poses[(k + offset) % len(poses)]] for k in range(len(poses) + 1)]
        # The sleigh's runners point along local -x rather than the usual +z.
        ctx.layout["movers"].append({"name": f"Dispatch{i}", "prefab": "np_sleigh", "scale": scale, "yaw": 90,
                                     "period": FLIGHT_PERIOD, "keys": keys, "hazard": "Touch", "aiAvoids": True,
                                     "collider": [width * 0.9, height * 0.94, length * 0.9], "sound": "np_bells.ogg",
                                     "soundVolume": 0.7, "soundRange": [5, 40]})
