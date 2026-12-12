# myoo-ignore: comments-in-file-header
"""Stadium's keeper drill, shared tram lane and supporters' sprint."""
import numpy as np

from ..meshdata import MeshData
from .stadium_bowl import UP, quad
from .stadium_movers import crossing_ball, yaw_quat
from .stadium_streets import spans

RED = (0.92, 0.045, 0.04)
BLUE = (0.035, 0.24, 1.0)
GOLD = (1.0, 0.7, 0.04)
WHITE = (1.0, 1.0, 1.0)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))


def _paint(mesh: MeshData, c, r, f, colour: tuple) -> None:
    quad(mesh, 0, (c - r - f, c - r + f, c + r + f, c + r - f), UV, UP, colour)


def _pad(ctx, mesh: MeshData, d: float, lat: float, colour: tuple) -> None:
    """A team-colour sprint pad with paired chevrons that read in either direction."""
    s = ctx.world.main.spline
    r, f = s.right(d), s.tangent(d)
    q = s.point(d) + r * lat
    ctx.layout.setdefault("zones", []).append({"kind": "Boost", "centre": q + UP * 1.5, "size": [6, 4, 8],
                                               "yaw": float(np.degrees(np.arctan2(f[0], f[2])))})
    c = q + UP * 0.064
    _paint(mesh, c, r * 3, f * 4, colour)
    for side in (-1, 1):
        _paint(mesh, c + r * side * 2.85 + UP * 0.025, r * 0.15, f * 4, GOLD)
        for end in (-1, 1):
            a = c + f * end * 1.15 + UP * 0.025
            b = a + r * side * 2.4 + f * end * 1.4
            quad(mesh, 0, (a, a + f * end, b + f * end, b), UV, UP, WHITE)


def _goal(ctx, mesh: MeshData, d: float, side: int, period: float) -> None:
    """Span the road with an open-backed goal, leaving its legs beyond the fences."""
    road = ctx.world.main
    s = road.spline
    c, r, f = s.point(d), s.right(d), s.tangent(d)
    reach = float(road.barrier_at(d)) + 1.2
    top = c + UP * 9
    for sign in (-1, 1):
        post = c + r * reach * sign
        mesh.box(1, post + UP * 4.25, r * 0.4, UP * 4.75, f * 0.4)
        a, b = post + UP * 9, post + UP * 9 - f * side * 5
        mesh.box(1, (a + b) / 2, r * 0.25, UP * 0.25, f * 2.5)
        quad(mesh, 2, (a, b, b - UP * 9, post), ((0, 0), (3, 0), (3, 5), (0, 5)), r * sign)
        _paint(mesh, c + UP * 0.04 + r * sign * 10, r * 0.2, f * 12, WHITE)
        _paint(mesh, c + UP * 0.04 + f * sign * 12, r * 10.2, f * 0.2, WHITE)
    mesh.box(1, top, r * (reach + 0.4), UP * 0.42, f * 0.42)
    colour = RED if side < 0 else BLUE
    for sign in (-1, 1):
        for i in range(-5, 6):
            q = top + r * i * 2.4 + f * sign * 0.44
            quad(mesh, 0, (q - r - UP * 0.42, q - r + UP * 0.42, q + r + UP * 0.42, q + r - UP * 0.42),
                 UV, f * sign, colour)
    back = top - f * side * 5
    mesh.box(1, back, r * reach, UP * 0.22, f * 0.22)
    quad(mesh, 2, (top - r * reach, back - r * reach, back + r * reach, top + r * reach),
         ((0, 0), (0, 3), (16, 3), (16, 0)), UP)
    _paint(mesh, c + UP * 0.04, r * 10, f * 0.3, WHITE)
    _pad(ctx, mesh, d, side * 5, colour)
    face = yaw_quat(np.arctan2(side * f[0], side * f[2]))
    # Guard the sprint pad, but leave the opposite wing open. Don't pin a kart against the side net.
    keys = [[t * period, *(c + r * x * side), *face] for t, x in ((0, -1), (0.45, 6), (0.5, 6), (0.95, -1))]
    ctx.layout["movers"].append({"name": "TrainingRed" if side < 0 else "TrainingBlue", "prefab": "sd_goalkeeper",
                                 "scale": 3.2, "period": period, "keys": keys, "hazard": "Solid",
                                 "aiAvoids": False, "collider": [3.4, 5.7, 2.0]})


def _shuttle(ctx, mesh: MeshData, a: float, b: float) -> None:
    """The double-ended streetcar reverses at each end of the fast lane, never turning across traffic."""
    s = ctx.world.main.spline
    lane = -5.5
    ds = np.linspace(a + 6, b - 6, 49)
    for lat, width, colour in ((lane - 0.8, 0.18, WHITE), (lane + 0.8, 0.18, WHITE), (lane + 2.6, 0.14, GOLD)):
        last = None
        for d in ds:
            q = s.point(d) + s.right(d) * lat + UP * 0.045
            edge = s.right(d) * width
            if last is not None:
                quad(mesh, 0, (*last, q + edge, q - edge), UV, UP, colour)
            last = (q - edge, q + edge)
    _pad(ctx, mesh, (a + b) / 2, lane, GOLD)
    keys = []
    time = 0.0
    for leg in (ds[4:-4], ds[-5:3:-1]):
        for i, d in enumerate(leg):
            q = s.point(d) + s.right(d) * lane + UP * 0.05
            f = s.tangent(d)
            if i:
                time += float(np.linalg.norm(q - previous)) / 19
            keys.append([time, *q, *yaw_quat(np.arctan2(f[0], f[2]))])
            previous = q
        time += 1.5
    ctx.layout["movers"].append({"name": "MatchShuttle", "model": "sd_movers", "object": "Tram", "period": time,
                                 "keys": keys, "hazard": "Touch", "aiAvoids": True, "collider": [3.2, 4.8, 30]})


def build(ctx) -> None:
    """Lay out the drills in race order."""
    road = ctx.world.main
    mesh = MeshData("MatchDay", [ctx.world.track.mat(n) for n in ("CarPaint", "GoalPost", "Net", "Arch", "Steel")])
    for a, _ in spans(road, "training"):
        _goal(ctx, mesh, a + 68, -1, 5.6)
        _goal(ctx, mesh, a + 286, 1, 4.8)
    for a, b in spans(road, "boulevard"):
        _shuttle(ctx, mesh, a, b)
    s = road.spline
    for a, b in spans(road, "oldtown"):
        d = (a + b) / 2
        c, r, f = s.point(d), s.right(d), s.tangent(d)
        # A smaller street ball can wait on the pavement, clear of the racing line.
        radius = 1.6
        centre = c + UP * radius
        travel = r * (float(road.barrier_at(d)) - radius)
        # The shot clears the middle of the road. Only the two landing zones are dangerous.
        crossing_ball(ctx, "StreetBall", radius, centre - travel, centre + travel, (3.4, 2.1, 3.4, 2.1), loft=10.5)
        for sign in (-1, 1):
            for i in range(-4, 5):
                q = c + UP * 0.05 + r * i * 2.3 + f * sign * 5
                _paint(mesh, q, r * 1.15, f * 0.55, GOLD if i % 2 else WHITE)
    for a, b in spans(road, "fanstreet"):
        for d, side in ((a + 147, -1), (b - 65, 1)):
            _pad(ctx, mesh, d, side * 6, RED if side < 0 else BLUE)
            r, f = s.right(d), s.tangent(d)
            post = s.point(d) + r * side * (float(road.barrier_at(d)) + 0.75)
            mesh.box(4, post + UP * 3, r * 0.32, UP * 3.5, f * 0.32)
            for i in range(8):
                q = post + UP * 6.4 - r * side * (i + 0.5) * 1.5
                mesh.box(1 if i % 2 else 3, q, r * 0.75, UP * 0.55, f * 0.5)
                for sign in (-1, 1):
                    face = q + f * sign * 0.52
                    quad(mesh, 0, (face - r * 0.75 - UP * 0.55, face - r * 0.75 + UP * 0.55,
                                   face + r * 0.75 + UP * 0.55, face + r * 0.75 - UP * 0.55),
                         UV, f * sign, WHITE if i % 2 else RED if side < 0 else BLUE)
    ctx.details.append(mesh)
