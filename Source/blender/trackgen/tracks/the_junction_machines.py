# myoo-ignore: comments-in-file-header
"""The salt pan, fossil gallery and the broken escapement on the far side."""
from math import atan2, cos, pi, sin, tau

import numpy as np

from .the_junction_stone import GOLD, ICE, MINT, O, ROSE, UP, UV, VIOLET, WHITE, X, Z, arc, foot, mesh, polygon, pool, turn
from .the_junction_worlds import add_sound, frame, mover


def sun_wings(ctx, marks) -> None:
    """Solar beetles bank out from the colonnade, low over alternate sides of the road."""
    beetle = mesh("SunBeetle", "Brass", "Enamel", "Lamp")
    turn(beetle, 1, O, Z, ((-5, .8), (-3.5, 3.2), (-1, 3.7), (3, 3.5), (5, .8)), 9, (.44, .48, .55))
    for z in (-2, 1, 3):
        turn(beetle, 0, Z * z, Z, ((-.5, 3.8), (.5, 3.8)), 9)
    for side in (-1, 1):
        turn(beetle, 2, X * side * 1.65 + UP, Z, ((-5, .65), (-4, 1.3)), 7, GOLD)
        for i in range(3):
            axis = X * side * cos(.43) + UP * sin(.43)
            turn(beetle, 0, Z * (i * 2 - 1), axis, ((2, 1), (6, 1.4), (10 - i, .25)), 5)
    ctx.models["jx_movers"].append(beetle)
    for i, index in enumerate((7, 24)):
        c, r, f = frame(ctx.world.main, marks[index])
        y = atan2(f[0], f[2]) / 2
        keys = []
        for j in range(40):
            a = tau * j / 40 + i * pi
            side = 2 * i - 1
            q = c + side * r * (13.5 + 4.5 * cos(a)) + UP * (9 + 5.7 * cos(a))
            bank = .17 * sin(a)
            keys.append([j / 8, *q, sin(y) * sin(bank), sin(y) * cos(bank), cos(y) * sin(bank), cos(y) * cos(bank)])
        mover(ctx, f"Scarab{i}", "SunBeetle", keys, 5, hazard="Touch", aiAvoids=True, collider=[8, 7, 9],
              sound="jx_chime.ogg", soundVolume=.72, soundRange=[6, 53])


def _manta(ctx, d: float, index: int) -> None:
    c, r, f = frame(ctx.world.main, d)
    if index == 0:
        ray = mesh("Manta", "Enamel", "Lamp")
        # Kite-shaped wings, countershaded belly, split cephalic fins and a trailing whip.
        for side in (-1, 1):
            rim = [Z * 10, X * side * 4 + Z * 7, X * side * 16 + UP * 4 - Z * 3,
                   X * side * 7 - Z * 4, -Z * 7]
            for i, (a, b) in enumerate(zip(rim, rim[1:])):
                polygon(ray, 0, (a, UP * 3, b), UP, col=(.41, .47, .58) if i % 2 else (.66, .71, .76))
                polygon(ray, 0, (a, -UP * 1.8, b), -UP, col=(.78, .76, .87))
            turn(ray, 0, X * 2.4 * side, Z, ((6, 1.4), (12, .45)), 6, ICE)
            eye = X * 2.1 * side + UP + Z * 5.7
            turn(ray, 1, eye, UP, ((0, 1.05), (1.2, .86)), 6, GOLD)
            turn(ray, 0, eye, UP, ((1.2, .48), (1.35, .39)), 6, (.08, .1, .2))
            for i in range(3):
                turn(ray, 1, side * X * (5 + i * 2) + UP * (.6 * i) + Z, UP,
                     ((-.42, .27), (.6, .35)), 5, WHITE)
        turn(ray, 0, O, Z, ((-21, .1), (-5, 1)), 5, (.29, .33, .45))
        ctx.models["jx_movers"].append(ray)
    keys = []
    for i in range(44):
        a = i * tau / 44 + 2.3 * index
        pos = c + r * cos(a) * 55 + f * sin(a) * 36 + UP * (28 + 9 * sin(2 * a))
        v = -r * sin(a) * 55 + f * cos(a) * 36
        y = atan2(v[0], v[2]) / 2
        roll = .22 * cos(a)
        keys.append([i / 4, *pos, sin(y) * sin(roll), sin(y) * cos(roll), cos(y) * sin(roll), cos(y) * cos(roll)])
    mover(ctx, f"Tidewing{index}", "Manta", keys, 11, sound="jx_tide.ogg", soundRange=[7, 68], soundVolume=.6)


def _salt_pan(ctx) -> None:
    """Level salt bridges both lines. Cut the rim back before the downhill."""
    t = ctx.terrain
    x, z = t.centres.T
    noise = np.sin(x / 17 + z / 32) + .5 * np.cos(x / 9 - z / 13)
    outside = ((x - 55) / 212) ** 2 + ((z - 1084) / 179) ** 2 > 1 + .09 * noise
    outside |= (z < 957 + noise * 6) | (x > 248 + 14 * noise)
    # Never leave deadly terrain on the level crown.
    outside |= ctx.world.bound_clearance(t.centres) > -3
    t.hole |= outside.reshape(t.hole.shape)
    skirt = mesh("ReefFault", "Lagoon")
    for i, j in zip(*np.where(~t.hole)):
        for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if 0 <= i + dx < t.nx and 0 <= j + dz < t.nz and not t.hole[i + dx, j + dz]:
                continue
            rim = []
            for s in (-1, 1):
                a = i + (1 + dx + dz * s) // 2
                b = j + (1 + dz - dx * s) // 2
                rim.append(np.array([t.min[0] + a * t.cell, t.h[a, b], t.min[1] + b * t.cell]))
            foot = [q * [1, 0, 1] - UP * 72 for q in rim]
            polygon(skirt, 0, (*rim, *reversed(foot)), X * dx + Z * dz)
    ctx.details.append(skirt)


def reef(ctx, marks) -> None:
    _salt_pan(ctx)
    rd, rng, t = ctx.world.main, ctx.rng, ctx.terrain
    cave = mesh("PearlVault", "Lagoon", "Enamel", "Lamp")
    # The cross section follows the grade. A continuous inner surface under
    # the basalt ribs keeps the rain out of the sheltered pass.
    last = None
    for i, d in enumerate(np.linspace(marks[16], marks[21], 38)):
        c, r, f = frame(rd, d)
        row = []
        for j, a in enumerate(np.linspace(-.6, pi + .6, 15)):
            radius = 23 + 1.6 * cos(4 * a + d / 16)
            q = c + UP * 5 + radius * (cos(a) * r + sin(a) * UP)
            row.append(q)
            if last is not None and j:
                polygon(cave, 0, [last[j - 1], last[j], q, row[j - 1]], c - q, 15)
        if i % 5 == 0 or i == 37:
            arc(cave, 1, c + UP * 5, r, UP, 20, 6, 5, -.57, pi + .57, 14, (.45, .49, .6))
            for side in (-1, 1):
                gem = c + side * r * 18
                color = ICE if i % 10 else VIOLET
                turn(cave, 2, gem, UP, ((4, .9), (7, 2), (10, .45)), 7, color)
                pool(ctx, gem - side * r * 3 + UP * 6, color, 5, 16)
        last = row
    ctx.details.append(cave)
    add_sound(ctx, "tide", rd.spline.point(marks[18]), .7, 108)
    # Bubble rings mark the right lane. Short push zones follow the curve.
    flow = mesh("CurrentLane", "Foam", "Lamp")
    last = None
    for j, d in enumerate(np.linspace(marks[19] - 25, marks[20] + 30, 25)):
        c, r, f = frame(rd, d)
        center = c + r * 6.3
        if j % 4 == 2:
            ctx.layout["zones"].append({"kind": "Push", "centre": (center + UP * 1.6).tolist(),
                                        "size": [8, 6, 23], "yaw": float(np.degrees(atan2(f[0], f[2]))), "value": 4.5})
        edges = [center + r * s * 4 + UP * .16 for s in (-1, 1)]
        if last:
            polygon(flow, 0, [last[0], edges[0], edges[1], last[1]], UP,
                    uv=((0, (j - 1) / 4), (0, j / 4), (1, j / 4), (1, (j - 1) / 4)))
        if not j % 3:
            for i in range(3):
                bead = center + r * rng.uniform(8.7, 10.3) + UP * rng.uniform(1, 12)
                arc(flow, 1, bead, r, UP, rng.uniform(.32, 1), .16, .15, steps=7, col=ICE)
        last = edges
    ctx.details.append(flow)
    # Wind-scoured remnants of coral on the salt pan. The low fan bases are
    # solid. The sparse cut-outs behind them are suspended, translucent ghosts.
    fans = mesh("CoralGardens", "Enamel", "Lamp")
    cards = mesh("ReefLife", "Coral", "Jelly")
    for i, (x, z) in enumerate(((201, 1050), (93, 1095), (41, 1128), (-110, 1081), (12, 978))):
        q = np.array([x, t.surface(np.array([x, z]))[0], z])
        foot(ctx, q, 4)
        turn(fans, 0, q, UP, ((-4, 5), (3, 4), (7, 2)), 7, (.58, .54, .61))
        for j in range(5):
            h = rng.uniform(12, 23)
            u = (j - 2) * .27
            v = UP * cos(u) + Z * sin(u)
            turn(fans, 0, q, v, ((2, 1), (h - 3, 2.4), (h, 2)), 6, (.68, .69, .76))
            turn(fans, 1, q, v, ((h, 1.6), (h + .1, 1.3)), 6, ICE)
        cards.card(0, q + UP * 5, 12, 23, pi / 2)
        cards.card(1, q + UP * rng.uniform(27, 38), 8, 16, pi / 2)
        if i % 2:
            pool(ctx, q + UP * 14 + X * 4, ICE, 4, 20)
    ctx.foliage.meshes["ReefLife"] = cards
    ctx.details.append(fans)
    for j, k in enumerate((4, 13, 23, 31)):
        _manta(ctx, marks[k], j)


def _gear(ctx) -> None:
    gear = mesh("Wheel", "Brass", "Lamp", "Enamel")
    arc(gear, 0, O, X, UP, 14, 4, 4, steps=24)
    arc(gear, 1, O, X, UP, 15, 1, 4.5, steps=24, col=MINT)
    for i in range(12):
        a = tau * i / 12
        out = cos(a) * X + sin(a) * UP
        right = np.cross(Z, out)
        gear.box(0, out * 19, right * 2, out * 2, Z * 1.9, uv_scale=6)
        if i % 2:
            gear.box(0, out * 8, right * 1.8, out * 7, Z * 1.4, uv_scale=8)
    turn(gear, 2, O, Z, ((-4, 3), (-2, 6), (2, 6), (4, 3)), 8, (.18, .46, .52))
    ctx.models["jx_movers"].append(gear)


def clock(ctx, marks) -> None:
    rd = ctx.world.main
    _gear(ctx)
    base = mesh("ClockTower", "Brass", "Basalt", "Clock", "Lamp")
    for k, side in ((3, -1), (6, 1), (12, 1), (22, -1), (25, 1)):
        q, r, f = frame(rd, marks[k])
        p = q + r * side * 96
        if ctx.world.clearance(p[[0, 2]])[0] < 66:
            continue
        turn(base, 0, p, UP, ((-84, 5), (-33, 25), (-14, 20), (35, 18), (40, 23), (46, 22), (54, 4)), 8, tile=14)
        turn(base, 1, p, UP, ((4, 21), (37, 21)), 8)
        for i in range(4):
            axis = r * cos(i * pi / 2) + f * sin(i * pi / 2)
            e = np.cross(UP, axis) * 7
            point = p + axis * 21.3
            polygon(base, 2, (point + e, point + e + UP * 36, point - e + UP * 36, point - e), axis, uv=UV)
        turn(base, 3, p, UP, ((52, 4), (56, 6), (63, .3)), 8, GOLD)
    ctx.details.append(base)
    case = mesh("Escapement", "Brass", "Enamel", "Lamp")
    for k, (p, angle) in enumerate(((3, 1), (6, -1), (17, -1), (18, -1), (21, 1), (25, -1), (27, 1))):
        c, r, f = frame(rd, marks[p])
        axis = r * angle
        q = c + axis * 68 + UP * (31 if k % 2 else 24)
        if ctx.world.clearance(q[[0, 2]])[0] < 46 or ctx.world.clearance((q + axis * 12)[[0, 2]])[0] < 58:
            continue
        turn(case, 0, q, axis, ((-4, 2), (18, 2)), 8)
        turn(case, 1, q + axis * 12, UP, ((-73, 2), (-41, 10), (6, 6)), 6, (.45, .48, .58))
        half_yaw = atan2(axis[0], axis[2]) / 2
        keys = []
        for j in range(24):
            a = pi * j / 24 * (-1 if k % 2 else 1)
            keys.append([j / 3, *q, sin(half_yaw) * sin(a), sin(half_yaw) * cos(a),
                         cos(half_yaw) * sin(a), cos(half_yaw) * cos(a)])
        mover(ctx, f"Escapement{k}", "Wheel", keys, 8, sound="jx_tick.ogg", soundVolume=.62, soundRange=[7, 53])
    # Independent bell and piston meshes keep the hazard box centred on the bell.
    bell = mesh("Bell", "Brass", "Lamp")
    turn(bell, 0, O, UP, ((-5, 6), (-3, 6), (-1, 4.8), (3, 4), (5, 2)), 10)
    turn(bell, 1, O, UP, ((-2.9, 5.92), (-2, 5.7)), 10, ROSE)
    piston = mesh("Piston", "Brass")
    turn(piston, 0, O, UP, ((4, 1.5), (31, 1.5)), 6)
    ctx.models["jx_movers"].extend([bell, piston])
    for i, (z, side) in enumerate(((579, -1), (462, 1))):
        q = np.array([-1480., 48., float(z)])
        axis = q + X * side * 10.5
        for sign in (-1, 1):
            foot(ctx, q + X * sign * 21, 3.7)
            turn(case, 0, q + X * sign * 21, UP, ((-32, 4), (0, 4), (4, 3), (29, 3)), 8)
            turn(case, 2, q + X * sign * 21, UP, ((8, 3.8), (10, 3.8)), 8, GOLD)
            pool(ctx, q + X * sign * 16 + UP * 9, GOLD, 5, 16)
        case.box(1, q + UP * 28, X * 26, UP * 2, Z * 6, uv_scale=8)
        turn(case, 0, axis, UP, ((24, 4), (30, 5), (50, 3), (54, 5)), 8)
        turn(case, 2, axis, UP, ((22, 4), (24, 4)), 8, ROSE)
        keys = [[time, *(axis + UP * h), 0, 0, 0, 1] for time, h in
                ((0, 18), (1, 18), (1.56, 15), (1.82, 5), (2.12, 5), (2.56, 12), (3, 18))]
        mover(ctx, f"Striker{i}", "Bell", keys, 3.6, hazard="Stomp", aiAvoids=True, collider=[11, 10, 10],
              sound="jx_bell.ogg", soundRange=[8, 71], soundVolume=.78)
        mover(ctx, f"Plunger{i}", "Piston", keys, 3.6)
    ctx.details.append(case)
