# myoo-ignore: comments-in-file-header
"""What moves on the Stadium track: the players and the referee running their loops on the pitch, the goalkeepers in
their goal mouths, the giant ball rolling across the pitch now and then, the trams and the swaying
inflatable mascot on the fan mile. Positions are in the layout's metres, times in seconds on the race clock."""
import numpy as np

from ..meshdata import MeshData
from . import stadium_hens
from . import stadium_plan as sd

SCALES = {"Match": 1.84, "Drill": 3.2, "Practice": 2.88}
PLAYER_COLLIDER = [1.4, 3.5, 1.4]
RUN = 7.0          # running speed of the players
TURN = 0.4         # time a player takes to turn at a corner of its loop
BALL_RADIUS = 3.2
# Each player's loop on the pitch as its corners. Those in the south-west quarter cross the pitch route one at a time,
# each a narrow post in its 22 m wide lane, the others play in the rest of the pitch.
PLAYERS = (
    ("Red", ((-56, -46), (-26, -46), (-26, -16), (-56, -16))),
    ("Blue", ((-82, -50), (-70, -6))),
    ("Red", ((-8, -52), (8, -30), (-22, -32))),
    ("Blue", ((-98, -42), (-104, -6), (-92, -24))),
    ("Red", ((20, 20), (52, 36), (32, 4))),
    ("Blue", ((62, -10), (40, -32), (72, -38))),
    ("Red", ((-32, 30), (0, 46), (-10, 10))),
    ("Blue", ((12, -4), (-14, 12))),
    ("Ref", ((-24, 2), (8, -18), (30, 12), (0, 24))),
)
BALL_PATH = ((-18.0, 48.0), (-72.0, -50.0))
BALL_TIMES = (4.0, 5.0, 4.0, 5.0)   # waits at the north end, rolls south, waits, rolls back


def yaw_quat(yaw: float) -> list:
    """Rotation about the vertical by yaw radians (a model's +z turned to (sin yaw, cos yaw))."""
    return [0.0, float(np.sin(yaw / 2)), 0.0, float(np.cos(yaw / 2))]


def axis_quat(axis: np.ndarray, angle: float) -> np.ndarray:
    return np.array([*(axis * np.sin(angle / 2)), np.cos(angle / 2)])


def quat_mul(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
                     aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def loop_keys(corners, y: float, speed: float) -> tuple[list, float]:
    """Keys round a closed loop of corners (a line back and forth for 2), each corner held for TURN seconds while the
    runner turns to the next leg. Returns the keys and the period."""
    pts = [np.array([x, y, z], float) for x, z in corners]
    keys, t = [], 0.0
    n = len(pts)
    for k in range(n):
        a, b = pts[k], pts[(k + 1) % n]
        prev = pts[k - 1]
        into, out = a - prev, b - a
        keys.append([t, *a, *yaw_quat(np.arctan2(into[0], into[2]))])
        t += TURN
        keys.append([t, *a, *yaw_quat(np.arctan2(out[0], out[2]))])
        t += float(np.linalg.norm(out)) / speed
    return keys, t


def build(ctx) -> None:
    movers = ctx.layout.setdefault("movers", [])
    for size, scale in SCALES.items():
        stadium_hens.models(ctx, size, scale)
    players(ctx)
    ball(ctx)
    tram(ctx, movers)
    mascot(ctx, movers)


def hen(ctx, name: str, kit: str, size: str, keys: list, period: float, *, keeper: bool = False) -> None:
    """Bake the joint tracks in world space with the same linear keys and race clock as the dress."""
    scale = SCALES[size]
    movers = ctx.layout["movers"]
    dress = {"name": name, "model": "sd_movers", "object": size + kit, "period": period, "keys": keys, "hazard": None}
    if size != "Practice":
        dress.update(hazard="Solid", aiAvoids=False, collider=[3.4, 5.7, 2.0] if size == "Drill" else PLAYER_COLLIDER)
    movers.append(dress)
    parts = {}
    for label in ("Head", "WingL", "WingR", "BootL", "BootR"):
        parts[label] = []
        movers.append({"name": name + label, "model": "sd_movers", "object": size + label.rstrip("LR"),
                       "period": period, "keys": parts[label], "hazard": None})

    cycle = round(period / (0.8 if keeper else 0.66))
    path = np.array([*keys, [period, *keys[0][1:]]])
    x_axis, z_axis = np.array([1., 0., 0.]), np.array([0., 0., 1.])
    for a, b in zip(path, path[1:]):
        duration = b[0] - a[0]
        samples = int(np.ceil(duration * cycle * 8 / period))
        for i in range(samples):
            u = i / samples
            t, x, y, z = a[:4] + (b[:4] - a[:4]) * u
            # Unity interpolates the nearest quaternion, including the 180 degree turns.
            facing = a[4:] * (1 - u) + b[4:] * (u if a[4:] @ b[4:] >= 0 else -u)
            facing /= np.linalg.norm(facing)
            yaw = 2 * np.arctan2(facing[1], facing[3])
            right = np.array([np.cos(yaw), 0, -np.sin(yaw)])
            phase = t / period * 2 * np.pi
            step = np.sin(cycle * phase)
            save = np.cos(phase) ** 6 if keeper else 0
            nod = 0.046 * step ** 2 + 0.055 * save
            head = quat_mul(facing, axis_quat(x_axis, 0.15 - nod * 2.6))
            parts["Head"].append([t, x, y + scale * (1.39 + nod), z, *head])
            for side, suffix in ((-1, "L"), (1, "R")):
                swing = side * step
                wing = axis_quat(z_axis, side * (0.97 + 1.43 * save if keeper else 0.52))
                flap = quat_mul(axis_quat(x_axis, 0.26 if keeper else 1.03 * swing), wing)
                kick = axis_quat(z_axis, 0.48 * step + side * 0.15) if keeper else axis_quat(x_axis, -0.91 * swing)
                for label, offset, height, rotation in (("Wing", 0.29, 1.052, flap), ("Boot", 0.158, 0.56, kick)):
                    pivot = np.array([x, y + scale * height, z]) + right * (side * scale * offset)
                    parts[label + suffix].append([t, *pivot, *quat_mul(facing, rotation)])
    for frames in parts.values():
        frames[:] = np.round(frames, 5).tolist()


def players(ctx) -> None:
    y = sd.GROUND
    for k, (kit, corners) in enumerate(PLAYERS):
        keys, period = loop_keys(corners, y, RUN * (0.85 + 0.05 * (k % 4)))
        hen(ctx, f"Player{k + 1}", kit, "Match", keys, round(period, 3))
    for k, sign in enumerate((-1.0, 1.0)):
        x = sign * 85.5
        face = yaw_quat(np.arctan2(-sign, 0.0))
        keys = [[0.0, x, y, -4.5, *face], [1.6, x, y, 4.5, *face]]
        hen(ctx, f"Goalkeeper{k + 1}", ("Red", "Blue")[k], "Match", keys, 3.2, keeper=True)


def _sphere(name: str, material: str, radius: float, segs: int = 16, rings: int = 10) -> MeshData:
    """A UV sphere round the origin with an equirectangular mapping."""
    mesh = MeshData(name, [material])
    idx = {}
    for j in range(rings + 1):
        v = j / rings
        lat = np.pi * (v - 0.5)
        for i in range(segs + 1):
            u = i / segs
            lon = 2 * np.pi * u
            n = np.array([np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon)])
            idx[(i, j)] = mesh.vertex(n * radius, n, (u, v))
    for i in range(segs):
        for j in range(rings):
            mesh.quad(0, idx[(i, j)], idx[(i, j + 1)], idx[(i + 1, j + 1)], idx[(i + 1, j)])
    return mesh


def ball(ctx) -> None:
    """The giant ball, rolling across the pitch route from the north touchline to the south-west and back, waiting at
    each end. It flattens a kart it touches, and the computer drivers steer round it."""
    a, b = (np.array([x, sd.GROUND + BALL_RADIUS, z]) for x, z in BALL_PATH)
    crossing_ball(ctx, "Ball", BALL_RADIUS, a, b, BALL_TIMES)


def crossing_ball(ctx, name: str, radius: float, a: np.ndarray, b: np.ndarray, times: tuple, loft: float = 0.0) -> None:
    """Roll on the pitch or lob over the street. Pause at each end."""
    ctx.models.setdefault("sd_movers", []).append(_sphere(name, ctx.world.track.mat("Ball"), radius))
    movers = ctx.layout["movers"]
    wait0, roll0, wait1, roll1 = times
    keys = []
    spin = np.array([0.0, 0.0, 0.0, 1.0])
    t = 0.0
    keys.append([t, *a, *spin])
    t += wait0
    for start, end, roll in ((a, b, roll0), (b, a, roll1)):
        keys.append([t, *start, *spin])
        f = end - start
        length = float(np.linalg.norm(f))
        axis = np.cross([0.0, 1.0, 0.0], f / length)
        axis /= np.linalg.norm(axis)
        steps = int(np.ceil(roll / 0.1))
        base = spin
        for k in range(1, steps + 1):
            s = k / steps
            e = s if loft else s * s * (3 - 2 * s)
            centre = start + f * e
            centre[1] += 4 * loft * s * (1 - s)
            q = quat_mul(axis_quat(axis, length * e / radius), base)
            keys.append([t + roll * s, *centre, *q])
        spin = keys[-1][4:]
        t += roll
        if start is a:
            t += wait1
    keys = [[round(float(v), 4) for v in k] for k in keys]
    movers.append({"name": name, "model": "sd_movers", "object": name, "period": t, "keys": keys, "hazard": "Touch",
                   "aiAvoids": True, "collider": [2 * radius] * 3})


def _tram_mesh(material: str, roof: str, lamp: str) -> MeshData:
    """A tram of 2 cars along z, standing on the origin, its sides and ends painted from the livery texture."""
    mesh = MeshData("Tram", [material, roof, lamp])
    half_w, height, length = 1.6, 3.9, 30.0
    up = np.array([0.0, 1.0, 0.0])
    for z0, z1 in ((-length / 2, -0.4), (0.4, length / 2)):
        c = np.array([0.0, 0.35 + height / 2, (z0 + z1) / 2])
        hz = (z1 - z0) / 2
        mesh.box(1, (0, 0.18, c[2]), (1.2, 0, 0), up * 0.18, (0, 0, hz - 0.6), uv_scale=2.0)
        for side in (-1.0, 1.0):
            base = c + np.array([side * half_w, 0.0, 0.0])
            corners = (base + np.array([0, -height / 2, -hz]), base + np.array([0, height / 2, -hz]),
                       base + np.array([0, height / 2, hz]), base + np.array([0, -height / 2, hz]))
            uvs = ((0, 0), (0, 0.75), (1, 0.75), (1, 0)) if side > 0 else ((1, 0), (1, 0.75), (0, 0.75), (0, 0))
            a, b, cc, d = corners
            if np.dot(np.cross(b - a, cc - a), [side, 0, 0]) < 0:
                corners, uvs = (a, d, cc, b), (uvs[0], uvs[3], uvs[2], uvs[1])
            mesh.flat_quad(0, corners, uvs)
        for end in (-1.0, 1.0):
            z = c[2] + end * hz
            if abs(z) == length / 2:
                for side in (-1, 1):
                    mesh.box(2, (side * 1.03, 1.26, z), (0.32, 0, 0), up * 0.21, (0, 0, 0.08))
            corners = (np.array([-half_w, c[1] - height / 2, z]), np.array([-half_w, c[1] + height / 2, z]),
                       np.array([half_w, c[1] + height / 2, z]), np.array([half_w, c[1] - height / 2, z]))
            uvs = ((0, 0.75), (0, 1), (0.25, 1), (0.25, 0.75))
            a, b, cc, d = corners
            if np.dot(np.cross(b - a, cc - a), [0, 0, end]) < 0:
                corners, uvs = (a, d, cc, b), (uvs[0], uvs[3], uvs[2], uvs[1])
            mesh.flat_quad(0, corners, uvs)
        top = c[1] + height / 2
        mesh.flat_quad(1, (np.array([-half_w, top, c[2] - hz]), np.array([-half_w, top, c[2] + hz]),
                           np.array([half_w, top, c[2] + hz]), np.array([half_w, top, c[2] - hz])), ((0, 0), (0, 4), (1, 4), (1, 0)))
        mesh.box(1, c + up * (height / 2 + 0.3), np.array([0.6, 0, 0]), up * 0.3, np.array([0, 0, 2.0]), uv_scale=2.0)
    return mesh


def tram(ctx, movers: list) -> None:
    """The tram shuttling on the viaduct from the terminus in the north over the station to the south end and back,
    stopping at each, just for the look."""
    m = ctx.world.track.mat
    ctx.models.setdefault("sd_movers", []).append(_tram_mesh(m("Tram"), m("Steel"), m("StreetLamp")))
    x = sd.TRAM_X + 2.4
    y = sd.TRAM_DECK + 0.25
    stops = (sd.TRAM_NORTH - 18.0, -399.0, sd.TRAM_SOUTH + 30.0)
    still = yaw_quat(0.0)
    keys, t = [], 0.0
    route = list(stops) + list(stops[-2::-1])
    for k, z in enumerate(route):
        keys.append([t, x, y, z, *still])
        t += 6.0
        if k + 1 < len(route):
            keys.append([t, x, y, z, *still])
            t += abs(route[k + 1] - z) / 12.0
    movers.append({"name": "Tram", "model": "sd_movers", "object": "Tram", "period": t, "keys": keys, "hazard": None,
                   "aiAvoids": False})


def mascot(ctx, movers: list) -> None:
    """The giant inflatable lion on the fan mile's plaza, rocking gently on its base. It is a solid obstacle."""
    road = ctx.world.main
    s = road.spline
    d = ctx.world.finish + 120.0
    q = s.point(d) - s.right(d) * (float(road.half_at(d)) + 24.0)
    y = float(ctx.terrain.surface(q[[0, 2]][None])[0]) - 0.1
    face = float(np.arctan2(*(s.point(d) - q)[[0, 2]]))
    base = yaw_quat(face)
    keys = []
    for t, tilt in ((0.0, 0.0), (1.5, 0.05), (3.0, 0.0), (4.5, -0.05)):
        lean = axis_quat(np.array([np.cos(face), 0.0, -np.sin(face)]), tilt)
        keys.append([t, float(q[0]), y, float(q[2]), *quat_mul(lean, np.array(base)).tolist()])
    movers.append({"name": "Mascot", "prefab": "sd_mascot", "scale": 2.3, "period": 6.0, "keys": keys, "hazard": "Solid",
                   "aiAvoids": False, "collider": [8.0, 20.0, 8.0]})
    ctx.props.occupied.append((float(q[0]), float(q[2]), 9.0))
