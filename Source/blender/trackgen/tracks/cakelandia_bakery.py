# myoo-ignore: comments-in-file-header
"""Gingerbread street, market, rolling pin and biscuit press line."""
from math import cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .cakelandia_sweets import (BERRY, COCOA, CREAM, GINGER, GRAPE, HONEY, JAM, MINT, PALETTE, PINK, X, Y, Z,
                                bean, candle, cupcake, ginger, pipe, ring_bun, stick, unit)


def cottage(m, c, face, width, depth, colour, through=False) -> None:
    """Pitched wafer roof with jam chimney, piped gables and a glazed roundel in each end wall."""
    right = np.cross(Y, face)
    x, y = width / 2, width * 0.53
    z = depth / 2
    trim = width * 0.039
    wall, roof = m.slot("CK_Biscuit"), m.slot("CK_Wafer")
    for side in (-1, 1):
        foot = c + right * side * (x - trim)
        m.box(wall, foot + Y * (y / 2 - 2), right * trim, Y * (y / 2 + 2), face * z, uv_scale=9)
        slope = (right * side - Y * 0.68) * (x * 0.58)
        ridge = c + Y * (y + 0.68 * x)
        normal = unit(Y + right * side * 0.68)
        m.box(roof, ridge + slope, slope, normal * trim, face * (z + trim), uv_scale=12)
        # The eave carries an icing rope with a row of gumdrops along it.
        edge = ridge + slope * 2
        stick(m, edge - face * z, edge + face * z, trim * 1.18, colour, 9)
        for k, v in enumerate(np.linspace(-z, z, int(depth / (trim * 3)))):
            bean(m, edge + face * v + Y * trim, (trim, trim), PALETTE[k % 5], 5)
        if through:
            inside = foot - right * side * (trim + 0.16)
            for i, t in enumerate(np.linspace(-z + 11, z - 11, 6)):
                spot = inside + face * t + Y * 8
                stick(m, spot, spot - right * side * 0.52, 4.7, CREAM, 12)
                stick(m, spot - right * side * 0.52, spot - right * side, 3.9, HONEY, 12, "Lamp")
                ring_bun(m, spot - right * side * 1.1, 4.4, -right * side, PALETTE[i % 5])
    chimney = c + right * x * 0.55 + Y * (y + x * 0.51)
    stick(m, chimney - Y * (0.32 * x), chimney + Y * (0.41 * x), 0.148 * x, BERRY, 7)
    stick(m, chimney + Y * (0.38 * x), chimney + Y * (0.5 * x), 0.19 * x, CREAM, 7)
    for end in (-1, 1):
        front = face * end
        e = c + front * z
        # Triangular gable, oriented toward the corresponding end of the street.
        lhs, rhs = e - right * x * end + Y * y, e + right * x * end + Y * y
        apex = e + Y * (y + x * 0.68)
        for direction in ((1, -1) if through else (1,)):
            points = (lhs, rhs, apex) if direction > 0 else (rhs, lhs, apex)
            m.tri(wall, *(m.vertex(p, front * direction, uv)
                          for p, uv in zip(points, ((0, 0), (3, 0), (1.5, 1)))))
        pipe(m, [p + front * trim for p in (lhs, apex, rhs)], front, trim * 1.32, CREAM)
        stick(m, lhs, rhs, trim, colour)
        centre = e + Y * (y + x * 0.27)
        stick(m, centre, centre + front * trim, x * 0.21, HONEY, 12, "Lamp")
        ring_bun(m, centre + front * trim, 0.235 * x, front, colour)
        if through:
            for side in (-1, 1):
                p = e + side * right * (x - trim)
                stick(m, p - Y, p + Y * y, trim * 1.56, (1, 1, 1), 9, "Stripe")
        else:
            m.box(wall, e - front * trim + Y * (y / 2 - 2), right * x, Y * (y / 2 + 2), face * trim, uv_scale=9)
            if end < 0:
                # The back wall faces the orchards, away from the street.
                continue
            door = e + Y * (y * 0.26)
            m.box(m.slot("CK_Chocolate"), door, right * (0.21 * x), Y * (y * 0.34), face * trim, uv_scale=7)
            bean(m, door + front * trim + right * (x * 0.12), (trim * 0.52, trim * 0.52), HONEY)
            for side in (-1, 1):
                p = e + right * (x * side * 0.63) + Y * y * 0.56
                stick(m, p, p + front * trim, x * 0.219, HONEY, 9, "Lamp")
                ring_bun(m, p + front * trim, 0.25 * x, front, CREAM)


def market(ctx) -> None:
    """Open stalls sit beyond the reset line. An apron of cream can be used to cut the corner."""
    m = MeshData("JellyBeanMarket", [])
    s = ctx.world.main.spline
    for side in (-1, 1):
        for k, d in enumerate((1244, 1273, 1302) if side > 0 else (1244, 1302)):
            r, f = s.right(d) * side, s.tangent(d)
            p = s.point(d) + r * 52
            p[1] = ctx.terrain.surface(p[[0, 2]])[0]
            ctx.props.occupied.append((p[0], p[2], 22))
            m.box(m.slot("CK_Wafer"), p, f * 9.5, Y * 3.2, r * 4, uv_scale=8)
            for j in (-1, 1):
                a = p + f * (9 * j)
                stick(m, a, a + Y * 12, 0.56, (1, 1, 1), 7, "Stripe")
            for i in range(-3, 4):
                q = p + f * i * 2.92
                stick(m, q + Y * 12 + r * 5, q + Y * 10 - r * 6, 1.54, CREAM if i % 2 else PALETTE[k])
                for j in (-1, 1):
                    bean(m, q + Y * 4.17 + r * 1.56 * j, (1.15, 1.96), PALETTE[(k + i + j) % 5], 6, axis=unit(r + Y * 0.49))
            ginger(m, p + r * 6, -r, 12, PALETTE[k + 2])
            if k == 1:
                # The middle awning carries a cut-out race car as its shop sign.
                m.card(m.slot("CK_Pop"), p + 12.7 * Y, 6, 12, np.arctan2(r[0], r[2]))
    ctx.details.append(m)


def rolling_pin(ctx) -> None:
    """The pin rolls across the first biscuit counter. Rotation is the signed travel divided by barrel radius."""
    m = MeshData("RollingPin", [])
    stick(m, -Z * 5.3, Z * 5.3, 3.35, (1, 1, 1), 16, "Flour")
    for side in (-1, 1):
        axis = Z * side
        stick(m, 4.55 * axis, 5.45 * axis, 3.4, BERRY, 16)
        stick(m, 5.4 * axis, 8.44 * axis, 0.88, HONEY, 9, top=1.28)
        bean(m, 8.42 * axis, (1.3, 1.3), GRAPE)
    for a in range(6):
        axis = X * cos(a * pi / 3) + Y * sin(a * pi / 3)
        stick(m, axis * 3.28 - Z * 4.57, axis * 3.28 + Z * 4.57, 0.18, CREAM, 5)
    ctx.models["ck_movers"] = [m]
    # The board runs diagonally so racers see the barrel and both handles, not just its end cap.
    yaw = 0.22
    cy, sy = cos(yaw / 2), sin(yaw / 2)
    keys = []
    for k in range(64):
        offset = 4.6 * cos(k * tau / 64)
        half_turn = -offset / 6.7
        keys.append([k / 16, 573.4 + offset * cos(yaw), 33.16, -88 - offset * sin(yaw),
                     sy * sin(half_turn), sy * cos(half_turn), cy * sin(half_turn), cy * cos(half_turn)])
    ctx.layout["movers"] = [{"name": "Rolling pin", "model": "ck_movers", "object": m.name, "period": 4,
                             "keys": keys, "hazard": "Touch", "aiAvoids": True, "collider": [5.4, 5.4, 14.8],
                             "sound": "ck_roll.ogg", "soundVolume": 0.72, "soundRange": [7, 64]}]


def village(ctx) -> None:
    s = ctx.world.main.spline
    m = MeshData("ThroughThePantry", [])
    cottage(m, np.array([560., 30., 130.]), -Z, 32, 113, MINT, True)
    ctx.props.occupied.append((560, 130, 73))
    # The low flour board carries two candle beacons and mint bulbs over the open door.
    for side in (-1, 1):
        ginger(m, np.array([560 + side * 21, 29.7, 65]), -Z, 14, GRAPE)
        candle(m, np.array([560 + side * 14, 28.5, 57]), 11, 1.6)
        ginger(m, np.array([560 + side * 24, 29.7, -88]), -Z, 18, PINK)
    for z in (73.5, 186.5):
        for k in range(-2, 3):
            bean(m, np.array([560 + k * 4, 45.55, z]), (1.1, 1.54), MINT, mat="Lamp")
    # The two rows of spectators stand outside the rails, clear of the roller and its handles.
    for side in (-1, 1):
        for i in range(3):
            d = 697 + i * 12
            p = s.point(d) + s.right(d) * (side * 23)
            p[1] = ctx.terrain.surface(p[[0, 2]])[0] - 0.12
            m.card(m.slot("CK_Ginger"), p, 5, 10, 0.94 * side)
    ctx.details.append(m)
    for side, distances in ((-1, (616, 694, 795, 984)), (1, (628, 681, 765, 820, 907, 990, 1045, 1128))):
        m = MeshData(f"CookieLane{side}", [])
        for k, d in enumerate(distances):
            face = -side * s.right(d)
            p = s.point(d) - face * 42
            if ctx.world.clearance(p[None, [0, 2]])[0] < 21:
                continue
            p[1] = ctx.terrain.surface(p[[0, 2]])[0]
            ctx.props.occupied.append((p[0], p[2], 24))
            cottage(m, p, face, 24 + k % 3 * 3, 22, PALETTE[k % 5])
            if k % 2:
                q = p + face * 18
                q[1] = ctx.terrain.surface(q[[0, 2]])[0]
                ginger(m, q, unit(face - s.tangent(d)), 11, PALETTE[(k + 2) % 5])
        ctx.details.append(m)
    market(ctx)
    rolling_pin(ctx)


def cutter(ctx, x, side) -> None:
    """The star rim and the plunger are separate children so the collider hugs only the stamping head."""
    y = 24
    z = 440 + 10.9 * side
    phase = 0 if side < 0 else 1.8
    keys = []
    for t, lift in ((0, 10), (0.78, 10), (1.01, 8), (1.28, 0), (1.72, 0), (2.43, 10), (3.57, 10)):
        keys.append([(t + phase) % 3.6, x, y + lift, z, 0, 0, 0, 1])
    keys.sort()
    if keys[0][0] > 0:
        t0, *value = keys[0]
        # The offset cutter is already on its upstroke at the loop boundary.
        t1 = keys[-1][0] - 3.6
        value[1] = keys[-1][2] + (value[1] - keys[-1][2]) * (-t1 / (t0 - t1))
        keys.insert(0, [0, *value])
    for part in ("StarCutter", "Piston"):
        mover = {"name": f"{part}_{x}", "model": "ck_movers", "object": part, "period": 3.6, "keys": keys}
        if part == "StarCutter":
            mover.update(hazard="Stomp", aiAvoids=True, collider=[11.5, 4.7, 11.5], soundRange=[6, 36],
                         soundVolume=0.76, sound="ck_stamp.ogg" if not phase else "ck_echo.ogg")
        ctx.layout["movers"].append(mover)


def tools(ctx) -> None:
    star, ram = MeshData("StarCutter", []), MeshData("Piston", [])
    stick(star, Y * 2.1, Y * 4.7, 6.47, JAM, 16)
    stick(star, Y * 2.18, Y * 2.86, 6.68, HONEY, 16, "Lamp")
    pts = [(X * cos(t * pi / 6) + Z * sin(t * pi / 6)) * (6.2 if t % 2 == 0 else 3.8) for t in range(12)]
    for i, p in enumerate(pts):
        a, b = pts[i - 1], p
        star.beam(star.slot("CK_Brass"), a, b, 0.9, 0.04, 2.22, 4)
        bean(star, p + 3.85 * Y, (0.57, 0.54), CREAM)
    stick(ram, Y * 4.3, Y * 20.1, 1.82, GINGER, 10)
    stick(ram, Y * 4.35, Y * 6, 3.45, HONEY, 10)
    ctx.models["ck_movers"].extend((star, ram))
    for x, side in ((124, -1), (12, 1), (-94, -1)):
        cutter(ctx, x, side)


def bakery(ctx) -> None:
    """Barrel-vaulted oven with skylight rings, heated walls, moving cutters and two long pastry counters."""
    tools(ctx)
    oven = MeshData("BiscuitOven", [])
    chocolate = oven.slot("CK_Chocolate")
    wafer = oven.slot("CK_Wafer")
    lamps = MeshData("OvenLamps", [])
    centre = np.array([23., 24., 440.])
    for side in (-1, 1):
        p = centre + side * Z * 32
        oven.box(chocolate, p + 7 * Y, X * 159, Y * 12, Z * 2.5, uv_scale=9)
        oven.box(wafer, p - side * Z * 8, X * 159, Y * 2.5, Z * 5.1, uv_scale=11)
        for i in range(24):
            spot = p - side * Z * 8 + X * (150 - i * 13)
            if i % 8 == 3:
                ginger(oven, spot + 2.5 * Y, unit(X - side * Z), 10, BERRY)
            elif i % 3:
                cupcake(oven, spot + 2.5 * Y, 7.6, PALETTE[i % 5])
            else:
                ring_bun(oven, spot + 6.25 * Y, 3.8, unit(X - side * Z), PALETTE[i % 5])
            stick(oven, spot + side * 5 * Z + Y * 15, spot + side * 5 * Z + Y * 16, 2.9, HONEY, 8, "Lamp")
    # Each slab has an inside as well as an outside face. Circular chocolate ribs cover the joins.
    arc = [centre + Y * (18 + 13 * sin(t)) + Z * (31 * cos(t)) for t in np.linspace(0, pi, 15)]
    for a, b in zip(arc[:-1], arc[1:]):
        oven.box(wafer, (a + b) / 2, 159 * X, (b - a) * 0.52, unit(np.cross(X, b - a)) * 1.5, uv_scale=11)
    for x in (182, 124, 69, 12, -42, -94, -136):
        dx = X * (x - centre[0])
        pipe(oven, [q + dx for q in arc], X, 2.46, COCOA, n=8)
        for side in (-1, 1):
            a = centre + dx + Z * side * 30
            stick(oven, a - Y * 4, a + Y * 19, 2.7, BERRY, 10, "Stripe")
        if x in (124, 12, -94):
            z = 450.9 if x == 12 else 429.1
            ceiling = np.array([x, 43., z])

            stick(oven, ceiling - Y, ceiling + 13 * Y, 4.5, COCOA, 10)
            stick(oven, ceiling - Y, ceiling + Y, 4.74, HONEY, 10)
            # A stamped star shows which lane the raised head will hit. Its longest points stay
            # within the road and do not reach the escape lane beyond the centre line.
            for radius, colour, lift in ((7.1, JAM, 0.07), (6.1, HONEY, 0.09)):
                mid = np.array([x, 24 + lift, z])
                slot = oven.slot("CK_Lamp")
                centre_id = oven.vertex(mid, col=colour)
                corners = [oven.vertex(mid + radius * (1 if i % 2 == 0 else 0.61)
                                       * (X * cos(i * pi / 6) - Z * sin(i * pi / 6)), col=colour) for i in range(12)]
                for i, point in enumerate(corners):
                    oven.tri(slot, centre_id, corners[i - 1], point)
        else:
            top = centre + dx + 28 * Y
            stick(oven, top, top - 8 * Y, 0.47, COCOA)
            bean(lamps, top - 8 * Y, (3.8, 2.4), CREAM, 12, "OvenLamp")
        if x in (182, -136):
            for side in (-1, 1):
                p = centre + dx + Z * side * 28 + Y * 16
                ring_bun(oven, p, 7, X if x > 0 else -X, PINK)
    for x in (181, 111, 41, -29, -99):
        ctx.props.occupied.append((x, 440, 55))
    # The river rises in two cascades of hot fudge on either side of the wafer bridge.
    for z in (401, 476):
        base = np.array([226., 6., z])
        stick(oven, base, base + 52 * Y, 3.7, CREAM, 10)
        for i, radius in enumerate((16, 11, 6)):
            rim = base + (17 + 14 * i) * Y
            stick(oven, rim - 8 * Y, rim, 3.7, HONEY, 14, top=radius)
            stick(oven, rim, rim + 1.5 * Y, radius, MINT, 14)
            stick(oven, rim + Y, rim + 2 * Y, radius + 0.45, CREAM, 14, "Pour")
            for j in range(6):
                a = j * pi / 3 + i
                p = rim + (radius + 0.2) * (cos(a) * X + sin(a) * Z)
                stick(oven, p - 13 * Y, p + 1.85 * Y, 1.28, CREAM, 6, "Pour", 2)
        bean(oven, base + 52 * Y, (5, 5), BERRY, 10)
    # The oven vents go through the roof, with bright hot rims visible from the chocolate crossing.
    for x in (155, 40, -76):
        p = np.array([x, 53., 440.])
        stick(oven, p, p + Y * 28, 9, BERRY, 10, top=6.9)
        stick(oven, p + Y * 26, p + Y * 29, 8.6, HONEY, 10, "Lamp")
    ctx.details.extend((oven, lamps))
    ctx.layout["lighting"] = {"minimum": 0.36, "sunShadowStrength": 0.61, "emitters": [
        {"label": "Oven", "objectPattern": "OvenLamps*", "materialPattern": "CK_OvenLamp*",
         "glowColor": [1, 0.78, 0.46], "glowBake": 4, "lights": "Point", "lightColor": [1, 0.78, 0.48],
         "lightIntensity": 5, "lightRange": 25, "offset": 0.5, "mergeDistance": 1}]}
    ctx.layout["sounds"] = [{"clip": "ck_simmer.ogg", "pos": [x, 13, z], "volume": 0.72, "full": 12, "fade": 58}
                            for x, z in ((226, 432), (-520, 58))]
