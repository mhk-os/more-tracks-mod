# myoo-ignore: comments-in-file-header
"""The broken station, Sun Court and serpent, with signposts for all eight transfers."""
from math import atan2, cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .the_junction_stone import (
    COLORS, GOLD, ICE, O, ROSE, UP, VIOLET, X, Z, arc, foot, isle, mesh, polygon, pool, portals, turn, yaw,
)


def frame(road, d: float) -> tuple:
    s = road.spline
    return s.point(d), s.right(d), s.tangent(d)


def add_sound(ctx, clip: str, pos, volume: float = .65, reach: float = 68) -> None:
    ctx.layout.setdefault("sounds", []).append({"clip": f"jx_{clip}.ogg", "pos": pos.tolist(), "volume": volume,
                                                "full": 8, "fade": reach})


def mover(ctx, name: str, part: str, keys: list, period: float, **fields) -> None:
    ctx.layout.setdefault("movers", []).append({"name": name, "model": "jx_movers", "object": part,
                                                "keys": keys, "period": period, **fields})


def pad(ctx, road, d: float, side: int, *, shelf: bool = False) -> None:
    """The moving inset and trigger follow the road even on the ragged outer stone."""
    c, r, f = frame(road, d)
    off = side * (26 if shelf else float(road.half_at(d)) * .48)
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
    if shelf:
        pool(ctx, c + r * off + UP * 2, GOLD, 3, 10)
    elif not road.shortcut:
        for height in (10, 14):
            tip = c + r * off + UP * height
            for k in (-1, 1):
                v = r * 2.3 + UP * k * 1.7
                m.box(1, tip + r * (k * 2.3), v, np.cross(f, v) * .24, f * .5)
    ctx.details.append(m)


def _sign(m: MeshData, c, r, f, row: int, w: float, h: float) -> None:
    base, top = c - UP * h, c + UP * h
    a, b = 1 - (row + 1) / 7, 1 - row / 7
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
            lens = base + UP * 16 - r * side * 11
            turn(m, 1, lens, UP, ((-3, .3), (0, 1.8), (2, .4)), 6, GOLD)
            if k % 2:
                pool(ctx, lens - UP * 4, GOLD, 5, 19)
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
    for i, d in enumerate((marks[24], marks[25], marks[27])):
        q, r, f = frame(rd, d)
        for side in (-1, 1):
            p = q + r * side * 40
            foot(ctx, p, 5.5)
            pool(ctx, p - r * side * 8 + UP * 7, GOLD, 6, 23)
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
            pool(ctx, q + r * side * 14 + UP * 5, ROSE, 4, 13)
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
    for k, (d, side) in enumerate(specs):
        m = mesh(f"FaultWarnings{k}", "Lamp", "Basalt")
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
            post = q + side * rr * float(ctx.world.main.barrier_at(d - before))
            foot(ctx, post, 1.6)
            if not before:
                pool(ctx, post - rr * side * 3 + UP * 5, ROSE)
            turn(m, 1, post, UP, ((-2, 1.9), (5, 1.1)), 5)
            turn(m, 0, post, UP, ((4, 1), (6, 2), (8, .6)), 5, ROSE)
        ctx.details.append(m)


def _sun(ctx, marks, ground) -> None:
    """A marble acropolis and a processional way around a field of waystones."""
    rd = ctx.world.main
    court = mesh("SunCourt", "Marble", "Brass", "Lamp", "Enamel")
    for k, side in ((5, -1), (10, -1), (17, 1), (22, -1), (27, -1)):
        c, r, f = frame(rd, marks[k])
        q = c + r * side * 100
        if ctx.world.clearance(q[[0, 2]])[0] < 68:
            continue
        q[1] = ground.surface(q[[0, 2]])[0]
        tower = mesh(f"SunLookout{k}", "Marble", "Brass", "Lamp")
        _watchtower(tower, q, r, f, 28 + k * 1.5, GOLD, broken=k % 2 == 0)
        ctx.details.append(tower)
    for k, d in enumerate(np.linspace(marks[4] + 30, marks[8], 7)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            q = c + r * (side * 25)
            foot(ctx, q, 4)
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
            turn(court, 2, c, UP, ((19, 3), (22, 5)), 8, GOLD)
            pool(ctx, c + UP * 16, GOLD, 6, 19)
            for x in (-20, 20):
                turn(court, 0, c + r * x, UP, ((25, 4), (32, .3)), 5)
    ctx.details.append(court)
    arch = mesh("Aqueduct", "Marble", "Brass", "Lamp")
    # Carry the water channel over the climb. Its pillars leave the road and the dune line clear.
    prev = None
    for d in np.linspace(marks[12], marks[22], 21):
        c, r, f = frame(rd, d)
        q = c + 29 * r
        q[1] = ground.surface(q[[0, 2]])[0]
        foot(ctx, q, 3.2, 20)
        turn(arch, 0, q, UP, ((-6, 4), (1, 4), (3, 3), (21, 3), (23, 4)), 7)
        if prev is not None:
            arch.beam(0, prev, q, 8, 21, 4, 8)
            arch.beam(1, prev, q, 8.5, 24, 1.5, 6)
        prev = q
    # A giant sundial faces the approach to the ridge.
    c, r, f = frame(rd, marks[20])
    center = c + r * 100 + UP * 42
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
    ruins = mesh("PetrifiedWalk", "Marble", "Lamp")
    for k, side in ((23, -1), (25, 1), (27, 1), (28, -1)):
        c, r, f = frame(rd, marks[k])
        base = c + r * (24 * side)
        foot(ctx, base, 4.5)
        turn(ruins, 0, base, UP, ((-15, 5), (3, 5), (4, 3), (14 + k % 5, 2)), 6)
        turn(ruins, 1, base, UP, ((4, 3.3), (6, 3.2)), 6, VIOLET)
        pool(ctx, base - side * r * 4 + UP * 5, VIOLET)
    ctx.details.append(ruins)
    _procession(ctx, marks, ground)


def _procession(ctx, marks, ground) -> None:
    rd = ctx.world.main
    square = mesh("CompassSquare", "Marble", "Brass", "Lamp")
    # The paired needles leave an open sandy chord behind them. The dark north faces point to the stair.
    for i, d in enumerate(np.linspace(marks[30], marks[36], 11)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            q = c + r * side * (28 if i % 2 else 35)
            q[1] = ground.surface(q[[0, 2]])[0]
            foot(ctx, q, 4.3, 18)
            h = 16 + (4 if side > 0 else 8) * (i % 3)
            turn(square, 0, q, UP, ((-4, 6), (2, 6), (4, 4), (h, 2.8)), 4)
            turn(square, 1, q, UP, ((h, 3.3), (h + 6, .18)), 4)
            turn(square, 2, q, UP, ((5, 4.1), (6, 4.1)), 4, GOLD)
    ctx.details.append(square)
    pad(ctx, rd, marks[33] + 30, -1, shelf=True)
    stair = mesh("StairTemple", "Marble", "Lamp", "Brass")
    for i, d in enumerate(np.linspace(marks[37], marks[42], 13)):
        c, r, f = frame(rd, d)
        for side in (-1, 1):
            q = c + r * side * 26
            q[1] = ground.surface(q[[0, 2]])[0]
            foot(ctx, q, 4, 22)
            turn(stair, 0, q, UP, ((-8, 5), (1, 5), (4, 3), (18, 3), (20, 5)), 6)
            if i % 3 == 0:
                turn(stair, 1, q, UP, ((11, 3.3), (13, 3.3)), 6, GOLD)
        if i % 3 == 0:
            stair.box(0, c + UP * 21, r * 32, UP * 2.3, f * 5, uv_scale=8)
            stair.box(2, c + UP * 24, r * 34, UP, f * 6, uv_scale=6)
            turn(stair, 1, c + UP * 24, f, ((-6, 4), (6, 4)), 8, GOLD)
            pool(ctx, c + UP * 16, GOLD, 5, 20)
    ctx.details.append(stair)


def _serpent(ctx) -> None:
    ribs = mesh("SkySerpent", "Bone", "Lamp", "Brass")
    route = ctx.world.shortcuts[0]
    prev = None
    for i, d in enumerate(np.linspace(91, route.spline.length - 91, 12)):
        c, r, f = frame(route, d)
        radius = 17 + 3 * sin(i * .37)
        shoulder = c + UP * 5
        for sign in (-1, 1):
            arc(ribs, 0, shoulder, sign * r, UP, radius, 2.4, 4, -.56, pi / 2, 7)
            turn(ribs, 0, shoulder + r * sign * (radius + 1), UP, ((-13, .2), (-3, 2.4), (3, 1.8)), 6)
            foot(ctx, c + r * sign * (radius + 1), 2)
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
                pool(ctx, eye - f * 4 - UP * 4, ROSE, 6, 19)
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
            foot(ctx, p, 4.8)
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
                if k % 4 == 2:
                    pool(ctx, c + r * side * 17 + UP * 11, COLORS[k % 5], 5, 16)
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
    """Inclined strata shed from the same shelf, hanging at different depths."""
    rng = ctx.rng
    for road in (ctx.world.main, ctx.world.road("Sluice")):
        beds = None
        for d in np.arange(36, road.spline.length - 32, 54):
            if road.zone(d).item() not in ("country", "ash", "lift", "hall", "spiral", "sluice", "platform"):
                continue
            if beds is None or d - start > 240:
                start = d
                beds = mesh(f"Shattered{road.name}{int(d)}", "Basalt")
                ctx.details.append(beds)
            c, r, f = frame(road, d)
            isle(beds, rng, c - UP * 10, 17 if road.shortcut else 23, rng.uniform(27, 86), sides=6)
    for k, ds in enumerate(marks):
        distant = None
        sites = []
        for i, d in enumerate(np.arange(ds[0] + 142, ds[-1] - 108, 86)):
            c, r, f = frame(ctx.world.main, d)
            side = -1 if i % 3 == 0 else 1
            q = c + r * side * rng.uniform(126, 201)
            sites.append((q, r * side, rng.uniform(19, 51)))
        space = ctx.world.clearance(np.array([q[[0, 2]] for q, _, _ in sites]))
        for i, (clear, (q, out, radius)) in enumerate(zip(space, sites)):
            if clear < radius * 1.4 + 75:
                continue
            if distant is None or i // 4 != group:
                group = i // 4
                distant = mesh(f"Outcrops{k}_{group}", "Basalt", "Lamp")
                mist = mesh(f"Mist{k}_{group}", "Mist")
                ctx.details.append(distant)
            q[1] += rng.uniform(-.7, .4) * radius
            isle(distant, rng, q, radius, radius * rng.uniform(1.7, 3.2), sides=7)
            # Tilt every group into the same wind. One vein in the cliff face
            # carries the gate colour over to the next district.
            slope = .2 + .08 * sin(k)
            axis = UP * cos(slope) + out * sin(slope)
            for j in range(3):
                p = q + np.cross(out, UP) * radius * (j - 1) * .44
                h = radius * rng.uniform(1.2, 4.7)
                w = radius * rng.uniform(.22, .39)
                turn(distant, 0, p, axis, ((-10, w), (h * .67, w * .74), (h, .9)), 5, tile=16)
                if j == 1 and i % 2:
                    turn(distant, 1, p, axis, ((.57 * h, w * .86), (.59 * h, w * .85)), 5, COLORS[k % 5])
            if i % 3 == 0:
                if not len(mist):
                    ctx.details.append(mist)
                mist.card(0, q - UP * 14, 62, 18, atan2(out[0], out[2]))


def _veils(ctx, origins) -> None:
    """Stone in the sightline to the middle of a bypass, clear of both approaches.

    The notch between the two spires shows a sliver of amber when seen edge-on.
    The second spire is offset along the wall, not in the driving lane.
    """
    for name, material, blocks in (
        ("Spine", "Bone", ((1250, 28, 459, 21, 43), (1210, 28, 555, 10, 24))),
        ("Gear", "Brass", ((-1524, 48, 683, 17, 35), (-1519, 48, 664, 10, 23))),
        ("Sluice", "Basalt", ((-892, 28, -1181, 16, 29), (-858, 28, -1177, 8, 15))),
        ("Eclipse", "Marble", ((212, 48, -958, 8, 26), (226, 48, -959, 6, 16))),
        ("Salt", "Lagoon", ((147, 56, 1011, 7, 22), (118, 56, 1031, 11, 34))),
    ):
        ridge = mesh("Reliquary" + name, material, "Lamp")
        for i, (x, y, z, radius, height) in enumerate(blocks):
            dx, dz = origins.get(name, (0, 0))
            p = np.array([x + dx, y, z + dz], float)
            foot(ctx, p, radius, height * .63)
            turn(ridge, 0, p, UP, ((-52, 1), (-14, radius), (6, radius)), 8)
            turn(ridge, 0, p, UP, ((5, radius), (.69 * height, radius * .84), (height, radius * .23)), 8)
            if i:
                turn(ridge, 1, p, UP, ((4, radius + .2), (4.45, radius + .2)), 8, GOLD)
            if name == "Gear":
                arc(ridge, 0, p + UP * height, X, UP, radius * .61, 2, 4, -.4, pi * 1.36, 11)
            elif name == "Salt":
                for tilt in (-.55, .42):
                    axis = UP * cos(tilt) + Z * sin(tilt)
                    turn(ridge, 0, p + UP * (height * .65), axis, ((0, 4), (height * .6, 1)), 5)
        ctx.details.append(ridge)


def _lost_passages(ctx) -> None:
    """The quarry's split cooling vents and the underside of a fallen arcade."""
    vents = mesh("Clinker", "Basalt", "Lamp")
    for d, side in ((182, 1), (255, -1), (337, 1), (403, -1)):
        c, r, f = frame(ctx.world.road("Sluice"), d)
        origin = c + r * side * 14
        foot(ctx, origin, 3.8)
        turn(vents, 0, origin, UP, ((-21, 2), (-2, 4), (6, 4), (8, 2)), 7)
        turn(vents, 1, origin, UP, ((3, 4.2), (4, 4.2)), 7, GOLD)
        pool(ctx, origin - side * r * 5 + UP * 4, GOLD, 4, 12)
        for tilt in (-.38, .23):
            axis = UP * cos(tilt) + f * sin(tilt)
            turn(vents, 0, origin + UP * 6, axis, ((0, 2), (7, 1.6), (16 + 6 * side, .4)), 5)
    ctx.details.append(vents)
    arcade = mesh("Eclipse", "Marble", "Lamp")
    for d in (123, 173, 223):
        c, r, f = frame(ctx.world.road("Eclipse"), d)
        for side in (-1, 1):
            p = c + r * side * 16
            foot(ctx, p, 3.6)
            turn(arcade, 0, p, UP, ((-21, 1), (-5, 4), (9, 3), (11, 5)), 6)
        arc(arcade, 0, c + UP * 10, r, UP, 14, 5, 10, 0, pi, 10)
        turn(arcade, 1, c + UP * 23, UP, ((-3, .5), (0, 3), (2, 3)), 6, VIOLET)
        pool(ctx, c + UP * 17, VIOLET, 6, 20)
    ctx.details.append(arcade)


def _directions(ctx, marks) -> None:
    rd = ctx.world.main
    # Destination seals match the rim of the corresponding live gate.
    for k, ds in enumerate(marks[:-1]):
        q, r, f = frame(rd, ds[-1] - 57)
        m = mesh(f"Destination{k}", "Brass", "Lamp")
        for side in (-1, 1):
            base = q + side * r * 18
            turn(m, 0, base, UP, ((-7, 1), (0, 2), (16, 1)), 6)
            turn(m, 1, base, UP, ((5, 1.8), (9, 1.8)), 6, COLORS[k])
        m.box(0, q + UP * 16, r * 20, UP * 4, f * 1, uv_scale=10)
        _sign(m, q + UP * 16 - f * 1.1, r, f, (1, 6, 2, 6, 3, 6, 4, 5)[k], 18, 3.8)
        ctx.details.append(m)


def build(ctx, marks: list, gates: tuple, sections, links, origins, sun_ground) -> None:
    ctx.models["jx_movers"] = []
    portals(ctx, gates)
    _station(ctx, marks[0])
    _sun(ctx, marks[1], sun_ground)
    _serpent(ctx)
    _ring_hall(ctx, marks[5])
    _faults(ctx, (marks[0], *links, sections[-1]))
    pad(ctx, ctx.world.main, sections[-1][4], -1)
    # Stagger the boosts on the level deck, before the crest bends over the void.
    pad(ctx, ctx.world.main, sections[-1][5], 1)
    _veils(ctx, origins)
    _lost_passages(ctx)
    _directions(ctx, sections)
    _hazards(ctx, [(marks[0][11], 1), (marks[5][6], -1), (marks[5][15], 1)])
    for i, link in enumerate(links):
        pad(ctx, ctx.world.main, link[5] - 33, -1 if i != 1 else 1)
    for k, index, side in ((0, 2, -1), (0, 20, -1), (1, 5, -1), (1, 16, -1),
                           (1, 22, 1), (1, 28, 1), (2, 17, 1), (2, 24, -1),
                           (3, 5, -1), (3, 14, 1), (4, 4, -1), (4, 13, 1),
                           (1, 38, 1), (1, 42, -1), (2, 32, 1), (2, 40, -1), (3, 35, -1),
                           (4, 25, 1), (4, 35, -1), (4, 46, 1), (4, 50, -1),
                           (5, 3, 1), (5, 8, -1), (5, 19, 1), (5, 23, -1)):
        pad(ctx, ctx.world.main, marks[k][index], side)
    # The level crossings in each world let drivers run wide to reach a pad.
    for k, index, offset, side in ((0, 7, 0, 1), (2, 9, -36, -1), (3, 28, 0, -1),
                                   (4, 8, 24, -1), (5, 13, 56, 1)):
        pad(ctx, ctx.world.main, marks[k][index] + offset, side, shelf=True)
    for d, side in ((149, -1), (279, 1)):
        pad(ctx, ctx.world.road("Gear"), d, side)
    # Project regularly spaced rows back from driven metres to the full spline, avoiding each gate.
    spans = [(ds[0], ds[-1]) for ds in sections]
    spans[-1] = (spans[-1][0], ctx.world.main.spline.length)
    ends = np.cumsum([b - a for a, b in spans])
    rows = []
    for distance in np.arange(310, ends[-1] - 120, 900):
        i = np.searchsorted(ends, distance)
        a, b = spans[i]
        rows.append(float(np.clip(b - (ends[i] - distance), a + 95, b - 105)))
    ctx.layout["itemRows"] = rows
    ctx.layout["lighting"] = {
        "minimum": .23, "sunShadowStrength": .91, "indirectIntensity": .89,
        "unbaked": "Shattered*|Outcrops*|Mist*|Current*|Portal*|*Terrain_*|Scarp*|WorldAxis*|ClockTower*|SunLookout*|Waymark*",
        "emitters": [
            {"label": "Gate corona", "objectPattern": "Astrolabe*", "materialPattern": "JX_Lamp",
             "glowColor": [.65, .49, .96], "glowBake": 2.4, "lights": "None"},
            {"label": "Vault pearls", "objectPattern": "PearlVault*", "materialPattern": "JX_Lamp",
             "glowColor": [.52, .66, 1], "glowBake": 3.4, "lights": "None"},
        ],
    }
