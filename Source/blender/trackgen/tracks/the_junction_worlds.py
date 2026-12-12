# myoo-ignore: comments-in-file-header
"""The floating districts of The Junction. Distances along the main road are in design metres."""
from math import atan2, cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .the_junction_stone import COLORS, GOLD, ICE, O, ROSE, UP, X, Z, arc, isle, mesh, polygon, portals, turn, yaw


def frame(road, d: float) -> tuple:
    s = road.spline
    return s.point(d), s.right(d), s.tangent(d)


def add_sound(ctx, clip: str, pos, volume: float = .65, reach: float = 68) -> None:
    ctx.layout.setdefault("sounds", []).append({"clip": f"jx_{clip}.ogg", "pos": pos.tolist(), "volume": volume,
                                                "full": 8, "fade": reach})


def mover(ctx, name: str, part: str, keys: list, period: float, **fields) -> None:
    ctx.layout.setdefault("movers", []).append({"name": name, "model": "jx_movers", "object": part,
                                                "keys": keys, "period": period, **fields})


def pad(ctx, road, d: float, side: int) -> None:
    """The moving inset and trigger both follow the boost lane, including on the climbing bypass."""
    c, r, f = frame(road, d)
    off = side * float(road.half_at(d)) * .48
    ctx.layout["zones"].append({"kind": "Boost", "centre": (c + r * off + UP * 1.6).tolist(),
                                "size": [8.6, 6, 12], "yaw": yaw(f)})
    m = mesh(f"Slipstream{int(d)}", "Speed", "Lamp")
    prev = None
    for i, t in enumerate(np.linspace(-7, 7, 8)):
        q, right, tangent = frame(road, d + t)
        q += right * off + UP * .16
        edges = [q + right * u for u in (-4.6, -4.25, 4.25, 4.6)]
        if prev:
            for k in range(3):
                polygon(m, int(k != 1), [prev[k], edges[k], edges[k + 1], prev[k + 1]], UP,
                        uv=((0, (i - 1) / 7), (0, i / 7), (1, i / 7), (1, (i - 1) / 7)))
        prev = edges
    for height in (10, 14):
        tip = c + r * off + UP * height
        for k in (-1, 1):
            v = r * 2.3 + UP * k * 1.7
            m.box(1, tip + r * (k * 2.3), v, np.cross(f, v) * .24, f * .5)
    ctx.details.append(m)


def _sign(m: MeshData, c, r, f, row: int, w: float, h: float) -> None:
    base, top = c - UP * h, c + UP * h
    a, b = 1 - (row + 1) / 8, 1 - row / 8
    polygon(m, m.slot("JX_Signs"), [base - r * w, top - r * w, top + r * w, base + r * w], -f,
            uv=((0, a), (0, b), (1, b), (1, a)))


def _station(ctx, marks) -> None:
    rd = ctx.world.main
    c, r, f = frame(rd, 0)
    m = mesh("Departure", "Brass", "Lamp", "Basalt", "Marble")
    # Platform canopies look like the open leaves of a shell. The clock face is
    # a real annulus with the line of the departure rail running through it.
    for side in (-1, 1):
        q = c + r * (side * 32)
        m.box(2, q - UP * 4, r * 16, UP * 3.8, f * 82, uv_scale=12)
        for k in range(-2, 3):
            base = q + f * (k * 34)
            turn(m, 0, base, UP, ((-1, 4), (3, 3), (6, 1.4), (20, 1.4), (23, 4)), 8)
            arc(m, 0, base + UP * 7, r, UP, 15, 2, 3, 0, pi, 10)
            turn(m, 1, base, UP, ((5, 1.98), (7, 1.98)), 8, ICE)
            turn(m, 1, base + UP * 16 - r * side * 11, UP, ((-3, .3), (0, 1.8), (2, .4)), 6, GOLD)
        for slope in (-1, 1):
            e = r + slope * UP * .29
            m.box(0, q + r * slope * 9 + UP * 23, e * 9, np.cross(f, e) * .8, f * 80, uv_scale=10)
            m.box(1, q + r * slope * 18 + UP * 25.6, r * .8, UP * .45, f * 80, uv_scale=6)
        for i in range(6):
            base = q + r * side * 10 + f * (i * 26 - 65)
            isle(m, ctx.rng, base - UP * .7, 22, ctx.rng.uniform(30, 75), slot=2)
    arch = c + f * 39 + UP * 7
    arc(m, 0, arch, r, UP, 18, 5, 7, -.85, pi + .85, 24)
    arc(m, 1, arch, r, UP, 18, 1, 7.6, -.85, pi + .85, 24, ICE)
    for a in np.linspace(0, pi, 13):
        ray = r * cos(a) + UP * sin(a)
        turn(m, 1, arch + ray * 21, f, ((-4.1, 1), (-3.3, 1.3)), 5, GOLD)
    board = arch + UP * 10
    m.box(2, board, r * 21, UP * 4.6, f * 1.7, uv_scale=9)
    _sign(m, board - f * 1.8, r, f, 0, 20.7, 4.35)
    ctx.details.append(m)
    add_sound(ctx, "surge", arch)
    # Cables lift fragmented rock past the launch straight, not across the landing.
    m = mesh("Updraft", "Brass", "Lamp", "Basalt")
    stone = mesh("Ballast", "Basalt", "Brass", "Lamp")
    isle(stone, ctx.rng, UP * 6, 7, 16, cap=1)
    for side in (-1, 1):
        turn(stone, 2, X * side * 5, UP, ((2, 2), (9, .8)), 5, ICE)
    ctx.models["jx_movers"].append(stone)
    for i, d in enumerate((marks[13], marks[14], marks[16])):
        q, r, f = frame(rd, d)
        for side in (-1, 1):
            p = q + r * side * 34
            turn(m, 0, p, UP, ((-53, 2), (-30, 7), (19, 5), (28, 8), (33, 5)), 6)
            for y in (-7, 0, 7, 14):
                turn(m, 1, p + UP * y, UP, ((0, 6.6), (1, 6.6)), 6, GOLD)
            keys = []
            for j in range(24):
                a = tau * j / 24
                pos = p + f * 16 + UP * (6 + sin(a + i + side) * 24)
                keys.append([j / 4, *pos, 0, sin(a / 2), 0, cos(a / 2)])
            mover(ctx, f"Lift{i}{side}", "Ballast", keys, 6)
        arc(m, 0, q + UP * 7, r, UP, 30, 5, 4, 0, pi, 16)
    start = ctx.world.jumps[0]
    for d, flip in ((start.a, -1), (start.b, 1)):
        q, r, f = frame(rd, d)
        m.box(1, q - .46 * UP + f * flip * .28, r * 16, UP * .5, f * .24, uv_scale=3)
        for side in (-1, 1):
            turn(m, 1, q + side * r * 17.6 + f * flip, UP, ((-1, .6), (8, .6), (10, .15)), 6, ROSE)
    ctx.details.append(m)
    add_sound(ctx, "surge", rd.spline.point(start.a), .77)


def _watchtower(m: MeshData, c, r, f, height: float, color, broken: bool = False) -> None:
    """A lantern on a fluted stepped tower. Empty sockets remain on ruined towers."""
    turn(m, 0, c, UP, ((-5, 15), (3, 15), (6, 12), (height - 6, 9), (height, 13)), 8, tile=16)
    turn(m, 1, c, UP, ((4, 14), (6, 14), (8, 12)), 8)
    crown = c + UP * height
    for i in range(8):
        ray = r * cos(i * pi / 4) + f * sin(i * pi / 4)
        top = (2 + 3 * (i % 4)) if broken else 16
        turn(m, 0, crown + ray * 10, UP, ((-1, 2), (top, 1.4)), 5)
    if not broken:
        turn(m, 2, crown, UP, ((0, 3), (7, 8), (16, 3)), 8, color)
        turn(m, 1, crown, UP, ((15, 14), (19, 14), (25, 6), (36, 1)), 8)
    turn(m, 2, c, UP, ((height - 3, 12.5), (height - 1, 13)), 8, color)


def _hazards(ctx, specs) -> None:
    """The storm lifts fault stones. Each slab blocks one side and leaves the other side clear."""
    slab = mesh("FaultStone", "Basalt", "Lamp")
    turn(slab, 0, O, UP, ((-5, 3), (-3, 5), (2, 5.2), (5, 2.3)), 6)
    turn(slab, 1, O, UP, ((-2, 5.1), (-1, 5.3)), 6, ROSE)
    ctx.models["jx_movers"].append(slab)
    m = mesh("FaultWarnings", "Lamp", "Basalt")
    for k, (d, side) in enumerate(specs):
        c, r, f = frame(ctx.world.main, d)
        keys = []
        for j in range(32):
            a = tau * j / 32
            pos = c + r * (side * 11.2) + UP * (12.8 + 8.6 * cos(a + k))
            keys.append([j / 8, *pos, 0, sin(a / 2), 0, cos(a / 2)])

        mover(ctx, f"Seismic{k}", "FaultStone", keys, 4, hazard="Touch", aiAvoids=True, collider=[8.6, 9.2, 8.6],
              sound="jx_surge.ogg", soundVolume=.68, soundRange=[6, 50])
        for before in (35, 18, 0):
            q, rr, ff = frame(ctx.world.main, d - before)
            post = q + side * rr * 16
            turn(m, 1, post, UP, ((-2, 1.9), (5, 1.1)), 5)
            turn(m, 0, post, UP, ((4, 1), (6, 2), (8, .6)), 5, ROSE)
    ctx.details.append(m)


def _sun(ctx, marks) -> None:
    """The acropolis hangs on a double row of arched supports beside a giant sundial."""
    rd = ctx.world.main
    court = mesh("SunCourt", "Marble", "Brass", "Lamp", "Enamel")
    for k in (3, 5, 8, 11, 14, 17, 19):
        c, r, f = frame(rd, marks[k])
        side = -1 if k in (3, 8, 14, 17) else 1
        q = c + r * side * 65
        isle(court, ctx.rng, q, 36, 110, tint=(1, .84, .64))
        _watchtower(court, q, r, f, 28 + k * 1.5, GOLD)
    for k, d in enumerate(np.linspace(marks[1], marks[6], 15)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            q = c + r * (side * 22)
            turn(court, 0, q, UP, ((-12, 4), (0, 5), (3, 3), (21, 2.3), (23, 4)), 8)
            turn(court, 1, q, UP, ((19, 3.2), (21, 3.2)), 8)
            if k and k % 3:
                arc(court, 0, q + r * side * 8 + UP * 4, r, UP, 4, 2.5, 3, 0, pi, 6)
        if k % 3 == 0:
            court.box(0, c + UP * 24, r * 27, UP * 2, f * 4, uv_scale=12)
            for side in (-1, 1):
                e = r + .39 * UP * side
                court.box(1, c - r * side * 13 + UP * 32, e * 14, np.cross(f, e) * 1.2, f * 5, uv_scale=8)
            turn(court, 2, c + UP * 30, f, ((-5, 3.5), (5, 3.5)), 10, GOLD)
            for x in (-20, 20):
                turn(court, 0, c + r * x, UP, ((25, 4), (32, .3)), 5)
    ctx.details.append(court)
    arch = mesh("Aqueduct", "Marble", "Brass", "Lamp")
    prev = None
    for d in np.linspace(marks[9], marks[15], 13):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            q = c + side * r * 12
            turn(arch, 0, q, UP, ((-71, 2), (-52, 5), (-9, 3.5), (-2, 6)), 6)
            if prev:
                p = prev[0] + side * prev[1] * 12
                e = q - p
                e[1] = 0
                radius = np.linalg.norm(e) / 2
                arc(arch, 0, (p + q) / 2 - UP * (radius + 7), e / (2 * radius), UP,
                    radius - 2, 5, 7, 0, pi, 7)
        prev = c, r
    # A giant sundial faces the approach to the ridge.
    c, r, f = frame(rd, marks[11])
    center = c - r * 84 + UP * 42
    turn(arch, 0, center, UP, ((-118, 4), (-78, 20), (-52, 15), (-46, 26)), 8)
    arc(arch, 1, center, r, UP, 45, 6, 6, steps=32)
    arc(arch, 2, center, r, UP, 44, 1, 7, steps=32, col=GOLD)
    turn(arch, 2, center, f, ((-15, 1), (-8, 14), (0, 19), (9, 14), (15, 1)), 12, GOLD)
    for i in range(12):
        a = i * tau / 12
        radial = r * cos(a) + UP * sin(a)
        turn(arch, 1, center, radial, ((14, 3), (23, 5), (39, .2)), 5)
    ctx.details.append(arch)
    add_sound(ctx, "chime", center, .64, 106)
    orchard = mesh("CypressWalk", "Marble", "Brass", "Enamel")
    for i, d in enumerate(np.linspace(marks[15], marks[-2], 25)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            base = c + side * r * (22 + ctx.rng.uniform(0, 12))
            h = ctx.rng.uniform(15, 35)
            turn(orchard, 0, base, UP, ((-12, 2), (-1, 6), (3, 5)), 6)
            turn(orchard, 1, base, UP, ((2, 2), (8, 1)), 6)
            turn(orchard, 2, base, UP, ((6, 2), (10, 5), (h, 3), (h + 9, .3)), 7,
                 (.13, .52 + .24 * (i % 2), .34))
    ctx.details.append(orchard)


def _bones(ctx, marks) -> None:
    rd = ctx.world.main
    m = mesh("FallenSignal", "Basalt", "Brass", "Lamp", "Marble")
    for i in (2, 3, 5, 17, 19, 21):
        c, r, f = frame(rd, marks[i])
        side = 1 if i % 2 else -1
        q = c + r * side * 41
        isle(m, ctx.rng, q - UP, 24, 72)
        _watchtower(m, q, r, f, 38 + i * 1.6, ROSE, True)
        if i in (3, 17):
            axis = -side * r * cos(.23) - UP * sin(.23)
            turn(m, 3, q + UP * 45, axis, ((-2, 8), (3, 9), (7, 6), (78, 5), (81, 8), (86, 8)), 8)
            turn(m, 1, q + UP * 45, axis, ((73, 6), (76, 6)), 8)
    # Stair treads fan out under the climbing main road. Only the smooth inset
    # between the rails carries a kart.
    for d in np.arange(marks[7] + 81, marks[15] - 81, 8):
        c, r, f = frame(rd, d)
        m.box(3, c - UP * 4, r * 22, UP * 2.6, f * 5, uv_scale=9)
    ctx.details.append(m)
    ribs = mesh("SkySerpent", "Bone", "Lamp", "Brass")
    route = ctx.world.shortcuts[0]
    prev = None
    for i, d in enumerate(np.linspace(91, route.spline.length - 91, 12)):
        c, r, f = frame(route, d)
        radius = 15 + 3 * sin(i * .37)
        shoulder = c + UP * 5
        for sign in (-1, 1):
            arc(ribs, 0, shoulder, sign * r, UP, radius, 2.4, 4, -.56, pi / 2, 7)
            turn(ribs, 0, shoulder + r * sign * (radius + 1), UP, ((-13, .2), (-3, 2.4), (3, 1.8)), 6)
        top = shoulder + UP * (radius + 1)
        if prev is not None:
            ribs.beam(0, prev, top, 5, -2, 4, 8)
        turn(ribs, 0, top, UP, ((-3, 3), (3, 4), (9 + i / 2, .3)), 6)
        prev = top
        if not i:
            # Eyes, snout and swept horns of the skull above the tunnel mouth.
            turn(ribs, 0, top, f, ((-20, 4), (-11, 6), (-4, 10), (6, 7)), 8)
            for side in (-1, 1):
                eye = top + r * side * 7 - f * 9
                turn(ribs, 2, eye, f, ((-2, 4), (3, 5)), 7)
                turn(ribs, 1, eye, f, ((-3, 2.5), (-1, 3)), 7, ROSE)
                turn(ribs, 0, top + r * side * 9, r * side * .6 + UP * .8, ((-3, 4), (15, .3)), 6)
    ctx.details.append(ribs)
    add_sound(ctx, "surge", route.spline.point(142), .76)


def _ring_hall(ctx, marks) -> None:
    rd = ctx.world.main
    m = mesh("HallOfWorlds", "Marble", "Lamp", "Basalt", "Brass")
    prev = None
    for k, d in enumerate(np.linspace(marks[2], marks[7], 17)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            p = c + r * side * 23
            turn(m, 0, p, UP, ((-19, 2), (-3, 6), (3, 4), (23, 3), (26, 5)), 6)
            if prev is not None:
                m.beam(3, prev[0] + prev[1] * side * 23, p, 5, 23, 4, 9)
            # Fractured loops turned sideways into the void are not race gates.
            if k % 2:
                arc(m, 1, p + 12 * UP + side * r * 6, f, UP, 10, 1.5, 2, -.8, 4.2, 11, COLORS[k % 5])
        if not k % 2:
            arc(m, 0, c + UP * 8, r, UP, 20, 5, 6, 0, pi, 13)
            for side in (-1, 1):
                turn(m, 1, c + UP * 8 + r * side * 21, UP, ((4, 2), (12, 1)), 5, COLORS[k % 5])
        prev = c, r
    ctx.details.append(m)
    c = np.array([-1108., 21., -606.])
    tower = mesh("WorldAxis", "Basalt", "Brass", "Lamp")
    isle(tower, ctx.rng, c, 65, 160)
    _watchtower(tower, c, X, Z, 135, ICE)
    for k in range(5):
        a = tau * k / 5
        u = cos(a) * X + sin(a) * Z
        ray = np.cross(UP, u)
        p = c + UP * (90 + k * 9) + u * 36
        arc(tower, 1, p, ray, UP, 23, 4, 4, steps=16)
        arc(tower, 2, p, ray, UP, 22, 1.5, 5, steps=16, col=COLORS[k])
        turn(tower, 2, p, UP, ((-13, .4), (0, 6), (13, .4)), 5, COLORS[k])
    ctx.details.append(tower)
    add_sound(ctx, "chime", c + UP * 50, .6, 136)


def _faults(ctx, marks) -> None:
    """Islands split into smaller fragments towards their ends. Mist streaks blow through the fissures."""
    rng, road = ctx.rng, ctx.world.main
    jump = ctx.world.jumps[0]
    for k, ds in enumerate(marks):
        if k == 3:
            continue
        high = k in (0, 2, 5)
        ground = mesh(f"Shattered{k}", "Basalt", "Brass" if k == 4 else "Marble", "Lamp")
        far = mesh(f"Outcrops{k}", "Basalt", "Lamp")
        mist = mesh(f"Mist{k}", "Mist")
        # Sample clearance to all three lanes before raising tall pinnacles.
        sites = []
        for i, d in enumerate(np.arange(ds[0] + 8, ds[-1] - 8, 35)):
            c, r, f = frame(road, d)
            if abs(d - jump.centre) < 52:
                continue
            if (i % 7 not in (0, 1) or i < 2) and road.zone(d).item() not in ("aqueduct", "hammer"):
                depth = rng.uniform(23, 80)
                isle(ground, rng, c - UP * 7, rng.uniform(21, 32), depth, cap=0 if high else 1)
            for side in (-1, 1):
                q = c + r * side * rng.uniform(26, 48)
                radius = rng.uniform(7, 17)
                sites.append((q, radius, side, i, r))
                if i % 2:
                    p = c + r * side * rng.uniform(88, 222)
                    sites.append((p, rng.uniform(18, 54), side, i, r))
        clearances = ctx.world.clearance(np.array([q[[0, 2]] for q, *_ in sites]))
        for clearance, (q, radius, side, i, r) in zip(clearances, sites):
            if clearance < radius * 1.33 + 3:
                continue
            p = q.copy()
            p[1] += rng.uniform(-.6, .35) * radius
            big = radius > 17
            m = far if big else ground
            isle(m, rng, p, radius, rng.uniform(1.6, 3.2) * radius, sides=6)
            if high and (big or i % 4):
                axis = UP * cos(.23) + r * (.228 * side)
                h = radius * rng.uniform(1.4, 3.6)
                turn(m, 0, p, axis, ((-2, radius * .7), (h * .72, radius * .37), (h, .4)), 5, tile=12)
                if i % 3 == 0:
                    turn(m, 1 if big else 2, p, axis, ((h * .63, radius * .43), (h * .67, radius * .42)), 5, COLORS[k % 5])
            if not big and high and i % 3:
                for j in range(3):
                    a = p + UP * rng.uniform(4, 28) + side * r * rng.uniform(8, 19)
                    isle(m, rng, a, rng.uniform(1.4, 4), rng.uniform(3, 10), sides=4)
            if big and high and not i % 5:
                lo = p - UP * 12
                mist.card(0, lo, 60, 16, atan2(r[0], r[2]))
        ctx.details.extend([ground, far, mist])
    # Each fork sits on its own row of crags.
    for road in ctx.world.shortcuts:
        m = mesh(f"Causeway{road.name}", "Basalt", "Brass")
        for d in np.arange(60, road.spline.length - 54, 29):
            isle(m, rng, road.spline.point(d) - UP * 5, 16, rng.uniform(22, 64), cap=int(road.name == "Gear"))
        ctx.details.append(m)


def _directions(ctx, marks) -> None:
    rd = ctx.world.main
    # Destination seals match the rim of the corresponding live gate.
    for k, ds in enumerate(marks[0:5]):
        q, r, f = frame(rd, ds[-1] - 57)
        m = mesh(f"Destination{k}", "Brass", "Lamp")
        for side in (-1, 1):
            base = q + side * r * 18
            turn(m, 0, base, UP, ((-7, 1), (0, 2), (16, 1)), 6)
            turn(m, 1, base, UP, ((5, 1.8), (9, 1.8)), 6, COLORS[k])
        m.box(0, q + UP * 16, r * 20, UP * 4, f * 1, uv_scale=10)
        _sign(m, q + UP * 16 - f * 1.1, r, f, k + 1, 18, 3.8)
        ctx.details.append(m)
    for k in (0, 1):
        m = mesh(f"RouteBoard{k}", "Brass", "Lamp")
        d = (marks[2][7] if k == 0 else marks[4][7]) - 36
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            turn(m, 0, c + side * r * 19, UP, ((-6, 2), (19, 1.3)), 6)
        m.box(0, c + UP * 16, r * 22, UP * 4.7, f, uv_scale=9)
        _sign(m, c + UP * 16 - f * 1.1, r, f, 6 + k, 21, 4.45)
        ctx.details.append(m)


def build(ctx, marks: list, gates: tuple) -> None:
    ctx.models["jx_movers"] = []
    portals(ctx, gates)
    _station(ctx, marks[0])
    _sun(ctx, marks[1])
    _bones(ctx, marks[2])
    _ring_hall(ctx, marks[5])
    _faults(ctx, marks)
    _directions(ctx, marks)
    _hazards(ctx, [(marks[k][index], side) for k, index, side in
                   ((0, 5, 1), (2, 4, 1), (2, 18, -1), (5, 6, -1), (5, 15, 1))])
    for k, index, side in ((0, 2, -1), (0, 9, 1), (1, 3, 1), (1, 10, -1), (1, 18, 1),
                           (2, 10, 1), (2, 21, -1), (3, 7, -1), (3, 16, -1),
                           (4, 4, -1), (4, 17, 1), (5, 3, 1), (5, 10, -1), (5, 19, 1), (5, 23, -1)):
        pad(ctx, ctx.world.main, marks[k][index], side)
    for d, side in ((112, -1), (270, 1)):
        pad(ctx, ctx.world.shortcuts[1], d, side)
    ctx.layout["itemRows"] = [float(marks[k][i]) for k, i in
                               ((0, 3), (0, 13), (1, 6), (1, 16), (2, 6),
                                (2, 20), (3, 9), (4, 2), (4, 14), (5, 7), (5, 18))]
    ctx.layout["lighting"] = {
        "minimum": .35, "sunShadowStrength": .74, "indirectIntensity": 1.16,
        "unbaked": "Shattered*|Outcrops*|Mist*|Current*|Portal*|ReefFault*|Causeway*|WorldAxis*|ClockTower*",
        "emitters": [
            {"label": "Gate", "objectPattern": "Astrolabe*", "materialPattern": "JX_Lamp",
             "glowColor": [.34, .82, 1], "glowBake": 3.2, "lights": "Point", "lightColor": [.31, .75, 1],
             "lightIntensity": 2.4, "lightRange": 14, "mergeDistance": 8},
            {"label": "Pearls", "objectPattern": "PearlVault*", "materialPattern": "JX_Lamp",
             "glowColor": [.3, .92, 1], "glowBake": 4.5, "lights": "Point", "lightColor": [.4, .94, 1],
             "lightIntensity": 2.1, "lightRange": 13, "mergeDistance": 9},
        ],
    }
