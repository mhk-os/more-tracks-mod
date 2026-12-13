# myoo-ignore: comments-in-file-header
"""The depot, signals, stock pens and mine tramway of Dusty Gulch, in road-local coordinates."""
import numpy as np

from ..meshdata import MeshData
from ..railway import _disc

WOOD, IRON, PLANKS, PAINT, SIGN, LAMP = range(6)
MATERIALS = ("Wood", "TrainIron", "Planks", "Siding", "Signboard", "SignalLamp")
RED = (0.95, 0.075, 0.035)
CREAM = (1.0, 0.86, 0.54)
TEAL = (0.035, 0.34, 0.32)
GOLD = (1.0, 0.54, 0.045)
UP = np.array([0.0, 1.0, 0.0])


class _Frame:
    """Timberwork in model metres, with +z along the road and +x to the driver's right."""

    def __init__(self, ctx, name: str, at: tuple | None = None, road_name: str = "Main"):
        t = ctx.world.track
        self.ctx = ctx
        self.g = t.size
        self.mesh = MeshData(name, [t.mat(m) for m in MATERIALS])
        if at is None:
            self.c = np.zeros(3)
            self.axes = np.eye(3) * self.g
            ctx.models.setdefault("dg_movers", []).append(self.mesh)
        else:
            road = ctx.world.road(road_name)
            s = road.spline
            d = s.nearest(np.array(at))[0][0]
            self.c = s.point(d)
            self.axes = np.stack((s.right(d), UP, s.tangent(d))) * self.g
            self.width = float(road.barrier_at(d)) / self.g
            ctx.details.append(self.mesh)

    def point(self, x: float, y: float, z: float) -> np.ndarray:
        return self.c + (x, y, z) @ self.axes

    def turn_right(self) -> None:
        """Align the frame with a siding crossing the road, or the street face of a building."""
        self.axes = np.stack((-self.axes[2], self.axes[1], self.axes[0]))

    def reserve(self, x: float, z: float, radius: float) -> None:
        p = self.point(x, 0, z)
        self.ctx.props.occupied.append((p[0], p[2], radius * self.g))

    def block(self, slot: int, centre: tuple, half: tuple, colour: tuple | None = None, tilt: float = 0) -> None:
        x, y, z = self.axes
        if tilt:
            a = np.radians(tilt)
            x, y = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a)
        start = len(self.mesh.col)
        self.mesh.box(slot, self.point(*centre), x * half[0], y * half[1], z * half[2], uv_scale=2.5 * self.g)
        if colour:
            self.mesh.col[start:] = [(*colour, 1.0)] * (len(self.mesh.col) - start)

    def board(self, centre: tuple, half: tuple, row: int, u: tuple = (0, 1), depth: float = 0.18) -> None:
        """Both sides of the board read left to right. Atlas rows count from the top."""
        x, y, z = centre
        w, h = half
        self.block(WOOD, centre, (w + 0.09, h + 0.09, depth))
        lo, hi = 0.75 - row / 4 + 0.004, 1 - row / 4 - 0.004
        a, b = u[0] + 0.002, u[1] - 0.002
        for side in (-1, 1):
            points = [self.point(x - side * dx, y + dy, z + side * (depth + 0.02))
                      for dx, dy in ((-w, -h), (-w, h), (w, h), (w, -h))]
            self.mesh.flat_quad(SIGN, points, ((a, lo), (a, hi), (b, hi), (b, lo)))

    def light(self, x: float, y: float, z: float, intensity: float, reach: float) -> None:
        self.ctx.layout["bakedLights"].append({
            "pos": self.point(x, y, z).tolist(), "color": [1, .51, .16], "intensity": intensity, "range": reach})

    def gate(self, row: int, height: float) -> None:
        w = self.width + 0.6
        for side in (-1, 1):
            x = side * w
            self.reserve(x, 0, 0.85)
            self.block(WOOD, (x, height / 2 - 0.4, 0), (0.32, height / 2 + 0.9, 0.32))
            self.block(WOOD, (x - side, height - 1.1, 0), (1.5, 0.18, 0.2), tilt=-side * 42)
            self.block(IRON, (x, height + 0.4, 0), (0.4, 0.15, 0.4))
            self.block(LAMP, (x, height + 0.95, 0), (0.29, 0.4, 0.29), GOLD)
            self.block(IRON, (x, height + 1.4, 0), (0.41, 0.1, 0.41))
        self.block(WOOD, (0, height, 0), (w + 1, 0.29, 0.28))
        self.board((0, height + 0.56, 0), (w * 0.81, w * 0.12), row, depth=0.36)


def _depot(ctx) -> None:
    f = _Frame(ctx, "DustyGulchDepot", (-380, -365))
    f.gate(0, 7.7)
    # The long platform roof extends to the street. A higher clock tower breaks the line of false fronts.
    for z in range(-10, 11, 5):
        f.reserve(-16, z, 5.7)
        f.block(PAINT, (-11.4, 2.45, z), (0.14, 2.35, 0.14), CREAM)
        f.block(PAINT, (-13.14, 2.55, z), (0.12, 1.38, 1.2), CREAM)
        f.block(LAMP, (-12.99, 2.55, z), (0.05, 1.19, 1.01), GOLD)
        if z in (-5, 5):
            f.light(-11.8, 2.55, z, 5, 11)
        f.block(WOOD, (-12.92, 2.55, z), (0.06, 1.22, 0.07))
        f.block(WOOD, (-12.92, 2.75, z), (0.06, 0.06, 1.1))
    f.block(PLANKS, (-16, -0.2, 0), (5.5, 0.9, 11.6))
    f.block(PAINT, (-17, 3.14, 0), (3.8, 2.45, 11.2), TEAL)
    for side in (-1, 1):
        f.block(PAINT, (-16 + side * 3.1, 5.96, 0), (3.34, 0.21, 12.0), RED, -side * 19)
    f.block(PAINT, (-16, 8.45, 0), (2.65, 2.8, 2.65), TEAL)
    f.block(PAINT, (-16, 11.24, 0), (3.1, 0.21, 3.1), CREAM)
    for side in (-1, 1):
        f.block(PAINT, (-16 + side * 1.52, 12.5, 0), (1.85, 0.19, 3.1), RED, -side * 32)
        f.board((-16, 9.23, side * 2.72), (1.64, 1.64), 3, (0.5, 0.625))
        corners = [f.point(-16 + dx * side, h, side * 3) for dx, h in ((-3, 11.42), (3, 11.42), (0, 13.31))]
        ids = [f.mesh.vertex(q, f.axes[2] * side / f.g, uv, col=RED)
               for q, uv in zip(corners, ((0, 0), (2, 0), (1, 0.7)))]
        f.mesh.tri(PAINT, *ids)
    f.block(IRON, (-16, 13.94, 0), (0.1, 0.75, 0.1))
    f.block(LAMP, (-16, 14.7, 0), (0.22, 0.22, 0.22), GOLD)
    f.board((-16, 3.3, -11.32), (3.06, 0.9), 3, (0, 0.5))
    f.board((-16, 3.3, 11.32), (3.06, 0.9), 3, (0, 0.5))
    f.turn_right()
    f.board((0, 9.23, -13.27), (1.64, 1.64), 3, (0.5, 0.625))
    # False-front stores across the street, with the hotel balcony projecting over the boardwalk.
    for hotel, x in ((True, 9), (False, -6.5)):
        width, height = (6.6, 9.2) if hotel else (5.8, 6.7)
        trim = RED if hotel else TEAL
        f.reserve(x, 17.6, width + 0.7)
        f.block(PLANKS, (x, -0.13, 17.4), (width + 0.45, 0.67, 6.3))
        f.block(PAINT, (x, height / 2, 18.5), (width, height / 2, 5), (0.9, 0.48, 0.18) if hotel else CREAM)
        f.block(IRON, (x, height, 18.5), (width + 0.18, 0.15, 5.22))
        f.block(PAINT, (x, height + 0.52, 13.41), (width, 0.93, 0.16), trim)
        f.block(PAINT, (x, height + 1.5, 13.41), (width + 0.3, 0.15, 0.24), CREAM)
        f.block(PAINT, (x, height + 1.33, 13.18), (4.38, 1.11, 0.21), trim)
        v = 0.125 if hotel else 0
        face = [f.point(x + dx, height + 1.33 + dy, 12.94) for dx, dy in ((-4, -0.94), (-4, 0.94), (4, 0.94), (4, -0.94))]
        f.mesh.flat_quad(SIGN, face, ((0.752, v + 0.004), (0.752, v + 0.121), (0.998, v + 0.121), (0.998, v + 0.004)))
        f.block(WOOD, (x, 2.25, 13.41), (1.1, 1.75, 0.18))
        f.block(PAINT, (x, 4.65, 12.23), (width + 0.4, 0.21, 1.42), trim)
        for side in (-1, 1):
            f.block(WOOD, (x + side * (width - 0.35), 2.45, 11.46), (0.15, 2.33, 0.15))
            for y in ((2.67, 6.82) if hotel else (2.67,)):
                xw = x + side * width * 0.59
                f.block(WOOD, (xw, y, 13.43), (1.36, 1.4, 0.15))
                f.block(LAMP, (xw, y, 13.24), (1.12, 1.15, 0.08), GOLD)
                if y < 4:
                    f.light(xw, y, 12.35, 4, 10)
                f.block(WOOD, (xw, y, 13.1), (0.08, 1.21, 0.07))
                f.block(WOOD, (xw, y, 13.1), (1.17, 0.08, 0.07))
        if hotel:
            for post in np.linspace(-width, width, 11):
                f.block(WOOD, (x + post, 5.5, 11.2), (0.065, 0.65, 0.065))
            f.block(PAINT, (x, 6.15, 11.2), (width + 0.2, 0.1, 0.1), CREAM)


def _signals(ctx) -> None:
    """Semaphore blades drop before the leading buffer and lift after the flat car. Both trains share one interval."""
    blade = _Frame(ctx, "Semaphore")
    blade.block(PAINT, (-2, 0, 0), (2.3, 0.36, 0.13), RED)
    blade.block(PAINT, (-3.4, 0, 0), (0.26, 0.37, 0.14), CREAM)
    blade.block(IRON, (0, 0, 0), (0.56, 0.53, 0.21))
    blade.block(LAMP, (0, 0, 0), (0.34, 0.34, 0.24), RED)
    train, rail = ctx.layout["train"], ctx.world.rail
    interval = train["length"] / train["trains"] * ctx.world.track.scale / train["speed"]
    for road, at in (("Main", (-380, -393)), ("RailWest", (-492, -40)), ("Main", (320, 268)), ("Main", (220, -442))):
        f = _Frame(ctx, f"Signal_{road}_{at[0]}", at, road)
        x = f.width + 0.7
        f.reserve(x, 0, 1.2)
        f.block(WOOD, (x, 2.45, 0), (0.2, 3.8, 0.2))
        f.block(PAINT, (x, 5.78, 0), (0.29, 0.75, 0.29), CREAM)
        f.block(IRON, (x, 6.57, 0), (0.41, 0.12, 0.41))
        d = float(rail.nearest(f.c[[0, 2]])[0][0])
        arrival = ((train["start"] - d) * ctx.world.track.scale / train["speed"]) % interval
        train["whistles"].append(d + 26 * f.g)
        yaw = np.arctan2(f.axes[2, 0], f.axes[2, 2]) / 2
        cy, sy = np.cos(yaw), np.sin(yaw)
        keys = []
        for time, angle in ((0, -55), (arrival - 3.8, -55), (arrival - 2.9, 0), (arrival + 2.2, 0), (arrival + 3.2, -55)):
            c, s = np.cos(np.radians(angle / 2)), np.sin(np.radians(angle / 2))
            keys.append([time, *f.point(x, 5.68, -0.51), sy * s, sy * c, cy * s, cy * c])
        ctx.layout["movers"].append({"name": f.mesh.name, "model": "dg_movers", "object": blade.mesh.name,
                                     "period": interval, "keys": keys})


def _trestle(ctx) -> None:
    """A timber through-truss over the arroyo. The deck narrows between the two sand shoulders."""
    f = _Frame(ctx, "ArroyoTruss", (212, 274))
    width = f.width + 0.36
    for z in (-6, 0, 6):
        for side in (-1, 1):
            x = width * side
            f.block(WOOD, (x, 3, z), (0.26, 3.66, 0.26))
            f.block(IRON, (x, 5.66, z), (0.32, 0.45, 0.31))
            f.block(WOOD, (x - side * 0.86, 5.66, z), (1.32, 0.19, 0.18), tilt=-side * 45)
        f.block(WOOD, (0, 6.53, z), (width + 0.54, 0.29, 0.32))
    for side in (-1, 1):
        x = width * side
        f.block(WOOD, (x, 6.2, 0), (0.28, 0.28, 7.2))
        for dz in (-6, 6):
            a, b = f.point(x, 0, 0), f.point(x, 6, dz)
            f.mesh.box(WOOD, (a + b) / 2, f.axes[0] * 0.18, (b - a) / 2,
                       (f.axes[1] - f.axes[2] * np.sign(dz)) * 0.14, uv_scale=2 * f.g)
            f.block(LAMP, (x, 4.1, dz), (0.25, 0.38, 0.35), GOLD)
            f.light(x - side * .75, 4.1, dz, 4.5, 11)


def _coaling_stage(ctx) -> None:
    """Coal drops through a short chute above the west line. The sand lanes run clear under the staging."""
    f = _Frame(ctx, "CoalingStage", (-481, 143), "RailWest")
    for side in (-1, 1):
        x = side * (f.width + 0.85)
        for z in (-3.4, 3.4):
            f.reserve(x, z, 1.1)
            f.block(WOOD, (x, 4.62, z), (0.43, 5.85, 0.43))
            f.block(WOOD, (x - side * 2.2, 7.24, z), (3.22, 0.26, 0.24), tilt=-side * 45)
            f.block(IRON, (x, 5.25, z), (0.47, 0.45, 0.47))
            f.block(LAMP, (x - side * 2.8, 8.44, z), (0.32, 0.46, 0.38), GOLD)
            f.light(x - side * 2.8, 7.5, z, 7, 14)
        f.block(PLANKS, (side * 3.65, 12.8, 0), (0.38, 3.65, 3.9), tilt=-side * 29)
        f.block(PAINT, (side * 3.12, 17.45, 0), (3.48, 0.28, 4.25), RED, -side * 21)
        f.block(PAINT, (0, 13.41, side * 3.48), (4.8, 3.28, 0.21), TEAL)
        corners = [f.point(dx * side, h, side * 3.6) for dx, h in ((-5.3, 16.65), (5.3, 16.65), (0, 18.59))]
        ids = [f.mesh.vertex(q, f.axes[2] * side / f.g, uv, col=TEAL)
               for q, uv in zip(corners, ((0, 0), (3, 0), (1.5, 0.6)))]
        f.mesh.tri(PAINT, *ids)
        f.block(WOOD, (0, 9.94, side * 3.44), (12.52, 0.47, 0.49))
        for dx in (-3, 0, 3):
            f.block(WOOD, (dx, 13.14, side * 3.75), (0.17, 3.1, 0.13))
        for h in (11, 15.58):
            f.block(IRON, (0, h, side * 3.84), (5.18, 0.18, 0.15))
    f.block(PLANKS, (0, 9.51, 0), (11.8, 0.2, 3.48))
    f.block(IRON, (0, 8.6, 0), (1.88, 1, 1.6))
    f.block(IRON, (0, 7.53, 0), (1.23, 0.4, 1.16))
    for z in (-19, 19):
        q = f.point(14.8, 0, z)
        ctx.props.place("dg_watertower", "Water stop", q[0], q[2], ctx.props.face_road(q[0], q[2]), 1.4)


def _mine(ctx) -> None:
    """Frame the mine's north portal and hang lanterns low against the tunnel walls."""
    _Frame(ctx, "MinePortal", (425, -278)).gate(2, 6.4)
    road = ctx.world.main
    a, b = next((a, b) for a, b, zone in road.zones if zone == "mine")
    f = _Frame(ctx, "PitLamps", road.spline.point(a + 3)[[0, 2]])
    f.mesh.materials[LAMP] = ctx.world.track.mat("PitLantern")
    for i, d in enumerate(np.linspace(a + 3, b - 3, 6)):
        f.c = road.spline.point(d)
        f.axes = np.stack((road.spline.right(d), UP, road.spline.tangent(d))) * f.g
        f.width = float(road.barrier_at(d)) / f.g
        for side in (-1, 1):
            x = side * (f.width - 0.17)
            f.block(IRON, (x, 3.55, 0), (0.49, 0.12, 0.26))
            f.block(LAMP, (x, 3.12, 0), (0.25, 0.36, 0.19), GOLD)
            f.block(IRON, (x, 2.72, 0), (0.31, 0.06, 0.24))
            # Stagger the strongest pools down the gallery rather than flooding it end to end.
            f.light(x - side * .85, 3.12, 0, 4.5 if side == (-1) ** i else 1.6, 8)


def _tunnel_lamps(ctx) -> None:
    """Short lamp stands on the outside of the railings. Keep the centre dark enough to see the engine."""
    tunnel = next(cover for cover in ctx.world.track.covers if cover.style == "tunnel")
    road = ctx.world.road(tunnel.road)
    s = road.spline
    a, b = s.nearest(np.array([tunnel.start, tunnel.end]))[0]
    f = _Frame(ctx, "TunnelLamps", tunnel.start, tunnel.road)
    f.mesh.materials[LAMP] = ctx.world.track.mat("PitLantern")
    for i, d in enumerate(np.linspace(a + 16, b - 16, 8)):
        f.c = s.point(d)
        f.axes = np.stack((s.right(d), UP, s.tangent(d))) * f.g
        side = 1 if i % 2 else -1
        x = side * (f.width + .25)
        f.block(WOOD, (x, .72, 0), (.19, 1.1, .19))
        f.block(IRON, (x, 1.86, 0), (.66, .12, .33))
        f.block(LAMP, (x - side * .36, 2.32, 0), (.24, .38, .24), CREAM)
        f.block(IRON, (x - side * .36, 2.73, 0), (.36, .09, .36))
        f.light(x - side * 1.2, 2.32, 0, 5, 13)


def _stockyard(ctx) -> None:
    f = _Frame(ctx, "LonghornRanch", (362, -101))
    f.gate(1, 6.4)
    # Opposite pens use the inside of the bends. The road's own fence closes the side facing the karts.
    for at, side in (((326, -90), -1), ((253, -124), 1)):
        f = _Frame(ctx, f"Pen_{at[0]}", at)
        for z in (-6, 0, 6):
            for i, x in enumerate((8.6, 12.2)):
                q = f.point(side * x, 0, z + i)
                ctx.props.place("cow", "Stockyard", q[0], q[2], side * 90 + ctx.props.r(-35, 35), 1.18, 0.25)
        for z in (-8, 8):
            # The road curves around the pen. Trace each end to the existing roadside fence.
            lo, hi = 0.0, 15.0
            for _ in range(9):
                x = (lo + hi) / 2
                if ctx.world.clearance(f.point(side * x, 0, z)[[0, 2]][None])[0] > 0:
                    hi = x
                else:
                    lo = x
            for y in (0.55, 1.15):
                f.block(WOOD, (side * (15 + hi) / 2, y, z), ((15 - hi) / 2, 0.08, 0.08))
            f.block(WOOD, (side * (hi + 0.14), 0.32, z), (0.12, 1.2, 0.12))
        for z in (-8, -4, 0, 4, 8):
            f.block(WOOD, (side * 15, 0.32, z), (0.12, 1.2, 0.12))
            f.reserve(side * 15, z, 1.2)
        for y in (0.55, 1.15):
            f.block(WOOD, (side * 15, y, 0), (0.08, 0.08, 8))


def _tramway(ctx) -> None:
    """A loaded skip shuttles between the ore bins. Its rails are visual only, flush with the plank crossing."""
    f = _Frame(ctx, "BonanzaSiding", (270, -214))
    for side in (-1, 1):
        # Crossbucks and a lantern on the right of each approach, before the planking begins.
        x, z = -side * (f.width + 0.55), side * 4.4
        f.block(WOOD, (x, 2, z), (0.17, 2.55, 0.17))
        for tilt in (-34, 34):
            f.block(PAINT, (x, 3.83, z + tilt * 0.004), (1.86, 0.23, 0.1), CREAM, tilt)
        f.block(IRON, (x, 2.04, z), (0.68, 0.49, 0.26))
        f.block(LAMP, (x, 2.04, z), (0.41, 0.37, 0.31), RED)
        f.reserve(x, z, 1.6)
    f.turn_right()
    for side in (-1, 1):
        f.block(IRON, (side * 0.95, -0.035, 0), (0.085, 0.08, 15.5))
        f.reserve(0, side * 14, 5.2)
        f.block(PLANKS, (0, -0.47, side * 12.5), (2.2, 0.47, 3))
        f.block(IRON, (0, 0.47, side * 15.36), (1.68, 0.52, 0.17))
        for x in (-2.65, 2.65):
            f.block(WOOD, (x, 2.13, side * 13.1), (0.26, 3.3, 0.26))
            f.block(WOOD, (x, 2.13, side * 10.6), (0.26, 3.3, 0.26))
            f.block(PAINT, (x, 6.17, side * 12), (0.2, 1.65, 2.15), TEAL, -np.sign(x) * 18)
        f.block(PLANKS, (0, 6.12, side * 12), (2.59, 1.45, 2.04))
        f.block(IRON, (0, 4.73, side * 12), (2.95, 0.24, 2.29))
    skip = _Frame(ctx, "OreSkip")
    skip.block(IRON, (0, 0.96, 0), (1.26, 0.21, 1.87))
    skip.block(PAINT, (0, 1.78, 0), (1.35, 0.7, 1.89), RED)
    skip.block(IRON, (0, 2.51, 0), (1.48, 0.15, 2.03))
    for x, z, tilt in ((-0.58, -1.02, -24), (0.43, -0.88, 42), (-0.19, 0, 28), (0.25, 0.96, -21)):
        skip.block(PAINT, (x, 2.72, z), (0.58, 0.47, 0.67), GOLD, tilt)
    for side in (-1, 1):
        for z in (-1.24, 1.24):
            hub = skip.point(side * 0.95, 0.49, z)
            _disc(skip.mesh, IRON, hub, 0.45 * skip.g, 0.17 * skip.g, sides=8)
            skip.block(PAINT, (side * 1.15, 0.49, z), (0.08, 0.16, 0.16), GOLD)
        skip.block(PAINT, (side * 1.36, 1.78, 0), (0.04, 0.25, 1.84), CREAM)
        corners = [skip.point(side * 1.42, 1.78 + dy, side * dz) for dz, dy in ((-1.8, -0.27), (-1.8, 0.27), (1.8, 0.27), (1.8, -0.27))]
        skip.mesh.flat_quad(SIGN, corners, ((0.627, 0.006), (0.627, 0.244), (0.748, 0.244), (0.748, 0.006)))
    yaw = np.arctan2(f.axes[2, 0], f.axes[2, 2]) / 2
    # Unload at each bin long enough for a flattened racer to recover and clear the siding.
    keys = [[t, *f.point(0, 0.02, z), 0, np.sin(yaw), 0, np.cos(yaw)]
            for t, z in ((0, -12), (2.5, 12), (6, 12), (8.5, -12))]
    ctx.layout["movers"].append({"name": "OreSkip", "model": "dg_movers", "object": skip.mesh.name,
                                 "period": 12, "keys": keys, "hazard": "Touch", "aiAvoids": True,
                                 "collider": [2.65 * f.g, 3.0 * f.g, 3.75 * f.g],
                                 "sound": "dg_skip.ogg", "soundVolume": 0.78, "soundRange": [6, 55]})


def build(ctx) -> None:
    """Reserve trackside structures before the town and desert props are placed."""
    ctx.layout["movers"] = []
    ctx.layout["bakedLights"] = []
    ctx.layout["lighting"] = {
        "minimum": .13, "sunShadowStrength": .78, "indirectIntensity": .85,
        "emitters": [{"label": "Pit lanterns", "objectPattern": "PitLamps*|TunnelLamps*",
                      "materialPattern": "DG_PitLantern*", "glowColor": [1, .54, .17],
                      "glowBake": 2.5, "lights": "None"}],
    }
    _depot(ctx)
    _signals(ctx)
    _trestle(ctx)
    _coaling_stage(ctx)
    _stockyard(ctx)
    _tramway(ctx)
    _mine(ctx)
    _tunnel_lamps(ctx)
