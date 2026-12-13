# myoo-ignore: comments-in-file-header
"""Sawmill, cabins, hillside log slide and trail furniture, all in design metres."""
from math import atan2, cos, degrees, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .forest_shapes import X, Y, Z, badge, beam, frame, lamplight, lantern, log, marker, reserve, site, turned
from .forest_stream import waterways


def roof(m: MeshData, eaves, along, side, span: float, length: float, rise: float) -> None:
    """Two pitched roofs with exposed bargeboards and a continuous ridge cap."""
    ridge = eaves + Y * rise
    log(m, ridge - along * length, ridge + along * length, 0.62, mat='Wood')
    for sign in (-1, 1):
        slope = (side * span * sign - rise * Y) / 2
        up = np.cross(slope, along)
        m.box(m.slot('FR_Shakes'), ridge + slope, along * length, slope, up * (0.32 / np.linalg.norm(up)), uv_scale=7)
        lip = ridge + 2 * slope
        beam(m, lip - along * length, lip + along * length, 0.46)
        for end in (-1, 1):
            beam(m, ridge + end * along * length, lip + end * along * length, 0.55)


def cabin(ctx, x: float, z: float, angle: float, size: float) -> None:
    """Interlocked log walls, fieldstone footing, lit windows, porch, steps, gable and chimney."""
    c = site(ctx, x, z)
    front = Z * cos(angle) + X * sin(angle)
    side = X * cos(angle) - Z * sin(angle)
    m = MeshData(f'Cabin{x}', [])
    reserve(ctx, c, size * 24)
    u, v, w = side * size, Y * size, front * size
    deck = c + 1.65 * v
    m.box(m.slot('FR_Cliff'), deck - 6 * v, u * 11.6, v * 6, w * 9.3, uv_scale=8)
    m.box(m.slot('FR_Planks'), deck + w * 3, u * 12.6, v * 0.48, w * 12.6, uv_scale=7)
    for k in range(10):
        y = deck + v * (0.9 + 1.18 * k)
        for sign in (-1, 1):
            q = y + w * sign * 9.5
            log(m, q - u * 13.1, q + u * 13.1, 0.69 * size, mat='Wood')
            q = y + u * sign * 11.5
            log(m, q - w * 11.1, q + w * 11.1, 0.69 * size, mat='Wood')
    for k in range(7):
        for sign in (-1, 1):
            q = deck + v * (12.7 + k) + sign * w * 9.5
            log(m, q - (12 - 1.64 * k) * u, q + (12 - 1.64 * k) * u, 0.64 * size, mat='Wood')
    roof(m, deck + v * 10.6, front, side, 15.6 * size, 13 * size, 9.4 * size)
    m.box(m.slot('FR_Cliff'), deck - 7 * u - 3 * w + 17 * v, u * 1.65, v * 7.3, w * 1.65, uv_scale=4)
    m.box(m.slot('FR_Iron'), deck - 7 * u - 3 * w + 24.5 * v, u * 2, v * 0.42, w * 2)
    for sign in (-1, 1):
        for face, across, dist, offset in ((w, u, 10.3, 6), (sign * u, w, 12.3, 0)):
            q = deck + face * dist + across * offset * sign + v * 6
            m.box(m.slot('FR_Window'), q, across * 2.45, v * 2.4, face * 0.21, uv_scale=5)
            for k in (-1, 0, 1):
                m.box(m.slot('FR_Wood'), q + face * 0.22 + k * across * 2.4, across * 0.18, v * 2.72, face * 0.21)
                m.box(m.slot('FR_Wood'), q + face * 0.22 + k * v * 2.4, across * 2.72, v * 0.17, face * 0.22)
        pillar = deck + sign * u * 10.9 + w * 14
        log(m, pillar - 8 * v, pillar + 8.2 * v, 0.6 * size)
        beam(m, pillar + 5.2 * v, pillar + 8.2 * v - sign * 3 * u, 0.29 * size)
        beam(m, pillar + 3 * v, pillar + 3 * v - sign * 7.4 * u, 0.22 * size)
        glass = pillar - 0.96 * u * sign + v * 6.6
        lantern(m, glass, 0.69 * size)
        lamplight(ctx, glass + w - sign * u * 0.6, 4.5, 12 * size)
    m.beam(m.slot('FR_Shakes'), deck + w * 10 + v * 10, deck + w * 16 + v * 8, 25 * size, 0, 0.7 * size, 5)
    m.box(m.slot('FR_Heartwood'), deck + 10.4 * w + 4 * v, 2 * u, 4 * v, 0.42 * w, uv_scale=5)
    for k in range(10):
        step = deck + w * (16 + k * 0.78) - (0.27 + 0.55 * k) * v
        m.box(m.slot('FR_Wood'), step, 3.2 * u, 0.31 * v, w * 0.43, uv_scale=5)
        if step[1] < site(ctx, step[0], step[2])[1]:
            break
    ctx.details.append(m)


def wheel(ctx, mill: MeshData) -> None:
    """Sixteen paddles and a pair of open rims turn on the axle spanning the millrace."""
    centre = np.array([4.0, 18.0, -286.0])
    reserve(ctx, centre, 19)
    mover = MeshData('BucketWheel', [])
    for sign in (-1, 1):
        post = centre + sign * Z * 6
        for side in (-1, 1):
            beam(mill, post - 21 * Y + side * 6 * X, post, 0.91)
        log(mill, post - Z * 0.9, post + Z * 0.9, 2.4, mat='Iron', cap='Iron')
        z = Z * sign * 3.2
        for k in range(16):
            a, b = k * pi / 8, (k + 1) * pi / 8
            radial, following = X * cos(a) + Y * sin(a), X * cos(b) + Y * sin(b)
            beam(mover, z + radial * 14.5, z + following * 14.5, 0.76, 'Heartwood')
            if k % 2 == 0:
                beam(mover, z, z + radial * 14.5, 0.53)
            if sign > 0:
                tangent = X * -sin(a) + Y * cos(a)
                mover.box(mover.slot('FR_Planks'), radial * 15, Z * 4.2, radial * 1.53, tangent * 0.27, uv_scale=5)
    log(mover, -Z * 7.4, Z * 7.4, 1.53, 12, 'Wood')
    turned(mover, 'Iron', np.zeros(3), Z, ((-4.1, 3.6), (4.1, 3.6)), 12, cap='Iron')
    ctx.models['fr_movers'].append(mover)
    keys = [[9 * i / 48, *centre, 0, 0, -sin(pi * i / 48), cos(pi * i / 48)] for i in range(48)]
    ctx.layout['movers'].append({'name': 'MillWheel', 'model': 'fr_movers', 'object': mover.name, 'period': 9,
                                 'keys': keys, 'sound': 'fr_wheel.ogg', 'soundVolume': 0.82, 'soundRange': [8, 67]})


def sawmill(ctx) -> None:
    m = MeshData('SawShed', [])
    c = np.array([6.0, 9.0, -318.0])
    roof(m, c + Y * 15, X, Z, 23, 53, 12)
    badge(m, c - X * 53.8 + Y * 17.4, -Z, X, 0, 19)
    for x in (-42, -9, 19, 50):
        q = c + X * (x - 6)
        reserve(ctx, q, 30)
        beam(m, q - 20 * Z + 14 * Y, q + 20 * Z + 14 * Y, 0.76)
        for sign in (-1, 1):
            p = q + 19.8 * sign * Z
            log(m, p - 9 * Y, p + 17 * Y, 1.04, mat='Wood')
            beam(m, p + 9 * Y, p + 14 * Y - 5 * sign * Z, 0.62)
            beam(m, p + 16 * Y, q + 26 * Y, 0.75)
            anchor = p - 10 * sign * Z + 14 * Y
            beam(m, anchor, anchor - 2.4 * Y, 0.13, 'Iron')
            lantern(m, anchor - 3.2 * Y, 0.96)
            lamplight(ctx, anchor - 4.75 * Y, 5.5, 12)
    # Timber carriages enter from opposite sides on the sawing stroke. Their retracted
    # ends rest on the loading tables between the bents, clear of the wheel and pillars.
    carriage = MeshData('FeedRoll', [])
    log(carriage, -Z * 6.5, Z * 6.5, 2.42, 12)
    for sign in (-1, 1):
        p = sign * Z * 4.8
        log(carriage, p - 0.26 * Z, p + 0.26 * Z, 2.51, 12, 'Iron', 'Iron')
    ctx.models['fr_movers'].append(carriage)
    for i, (x, sign) in enumerate(((-25, 1), (35, -1))):
        q = c + (x - 6) * X
        m.box(m.slot('FR_Planks'), q + sign * 22 * Z - Y * 0.84, X * 9, Y * 0.8, Z * 7.8, uv_scale=5)
        for sx in (-1, 1):
            beam(m, q + X * sx * 7 + Z * sign * 24 - Y * 10, q + X * sx * 7 + Z * sign * 24, 0.72)
        keys = []
        for k in range(48):
            travel = 15.65 + 4.95 * cos(tau * k / 48 + pi * i)
            angle = sign * travel / 4.84

            p = q + Z * sign * travel + Y * 2.48
            keys.append([4.5 * k / 48, *p, sin(pi / 4) * sin(angle), sin(pi / 4) * cos(angle),
                         cos(pi / 4) * sin(angle), cos(pi / 4) * cos(angle)])
        ctx.layout['movers'].append({'name': f'SawFeed{i}', 'model': 'fr_movers', 'object': carriage.name,
                                     'period': 4.5, 'keys': keys, 'hazard': 'Touch', 'aiAvoids': True,
                                     'collider': [4.1, 4.1, 12.8], 'sound': 'fr_carriage.ogg', 'soundRange': [5, 43]})
    wheel(ctx, m)
    ctx.details.append(m)


def log_slide(ctx) -> None:
    """Two logs roll down opposite ends of the curved skidway in turn."""
    road = ctx.world.main
    c, right, forward = frame(road, (-337, 287))
    station = road.spline.nearest(c[[0, 2]])[0][0]
    grade = (road.spline.point(station + 4)[1] - c[1]) / 4
    m = MeshData('Skidway', [])
    for sign in (-1, 1):
        q = c + right * 26 * sign
        reserve(ctx, q, 18)
        for end in (-1, 1):
            rail = c + end * 4.1 * (forward + Y * grade)
            pts = [rail + right * sign * x + Y * (0.05 * (x - 15) ** 2 - 0.3) for x in (15, 18, 21, 24, 27, 30)]
            for a, b in zip(pts[:-1], pts[1:]):
                beam(m, a, b, 0.32)
            for p in pts[2::2]:
                beam(m, site(ctx, p[0], p[2]) - Y * 2, p, 0.54)
    ctx.details.append(m)
    bole = MeshData('SlideLog', [])
    log(bole, -Z * 6, Z * 6, 2.75, 12)
    for sign in (-1, 1):
        p = Z * sign * 4.1
        log(bole, p - Z * 0.32, p + Z * 0.32, 2.87, 12, 'Iron', 'Iron')
    ctx.models['fr_movers'].append(bole)
    yaw, pitch = atan2(forward[0], forward[2]) / 2, -atan2(grade, 1) / 2
    a, b, c0, d = cos(yaw) * sin(pitch), sin(yaw) * cos(pitch), -sin(yaw) * sin(pitch), cos(yaw) * cos(pitch)
    # Opposite phases keep a clear centre lane even when a kart has to start again here.
    for side in (-1, 1):
        keys = []
        for i in range(96):
            x = side * 17.65 + 8.15 * cos(tau * i / 96)
            position = c + x * right + Y * (2.9 + 0.05 * max(abs(x) - 15, 0) ** 2)
            u, v = cos(-x / 5.5), sin(-x / 5.5)
            keys.append([4.4 * i / 96, *position, a * u + b * v, b * u - a * v, c0 * u + d * v, d * u - c0 * v])
        ctx.layout['movers'].append({'name': f'RollingBole{side}', 'model': 'fr_movers', 'object': bole.name,
                                     'period': 4.4, 'keys': keys, 'hazard': 'Touch', 'aiAvoids': True,
                                     'collider': [4.7, 4.7, 11.8], 'sound': 'fr_roll.ogg',
                                     'soundVolume': 0.6, 'soundRange': [8, 61]})



def tailwind(ctx, mesh: MeshData, point: tuple, offset: float) -> None:
    """Three gold chevrons in a green racing strip on the faster side of a rise."""
    s = ctx.world.main.spline
    d = s.nearest(np.array(point))[0][0]
    f = s.tangent(d)
    p = s.point(d) + s.right(d) * offset
    ctx.layout.setdefault('zones', []).append({'kind': 'Boost', 'centre': (p + Y).tolist(),
                                                'size': [7.6, 4.5, 12], 'yaw': degrees(atan2(f[0], f[2]))})
    enamel = mesh.slot('FR_Enamel')
    for k in range(3):
        q = d - 6 + k * 4
        for sign in (-1, 1):
            def corner(u, v):
                t = q + v
                return s.point(t) + s.right(t) * (offset + sign * u) + Y * 0.12

            for a, b, colour in ((0, 4, (0.03, 0.33, 0.22)), (0.35, 2.5, (1, 0.81, 0.08))):
                face = (corner(0, a + 1.4), corner(0, b + 1.4), corner(3.8, b), corner(3.8, a))
                if a:
                    face = tuple(q + 0.034 * Y for q in face)
                mesh.flat_quad(enamel, face if sign > 0 else face[::-1], ((0, 0),) * 4, colour)


def trail(ctx) -> None:
    m = MeshData('TrailMarkers', [])
    c, right, forward = frame(ctx.world.main, (-350, -404))
    for sign in (-1, 1):
        p = c + 15.68 * sign * right
        beam(m, p + Y * 9, p + Y * 17, 0.68)
        lantern(m, p + Y * 17.7)
        reserve(ctx, p, 4)
    beam(m, c - right * 16 + Y * 13, c + right * 16 + Y * 13, 0.66)
    badge(m, c - forward + 15 * Y, right, forward, 0, 17)
    for point, offset in (((-266, -404), -6), ((352, 169), 5), ((-237, 337), -6), ((-357, 173), 5)):
        tailwind(ctx, m, point, offset)
    for point, side in (((-82, -347), 1), ((139, -368), -1), ((319, -339), 1), ((263, -137), -1),
                        ((456, -99), 1), ((333, 121), -1), ((352, 271), 1), ((135, 393), 1),
                        ((-391, 404), 1), ((-257, 226), -1), ((-437, 210), 1), ((-477, -141), 1),
                        ((-261, -137), -1), ((-252, -218), -1), ((-439, -287), 1)):
        marker(ctx, m, point, side)
    for point in ((-89, -358), (-405, 331)):
        marker(ctx, m, point, -1, 3, 10)
    for sign in (-1, 1):
        marker(ctx, m, (-488, 133), sign, 4, 10)
        for z in (89, 73, 57, 35, 18, 2):
            c, right, _ = frame(ctx.world.main, (-488, z))
            p = c + right * sign * 15.6
            beam(m, p - Y * 2.1, p + Y * 4, 0.56)
            lantern(m, p + Y * 4.5, 0.88)
            reserve(ctx, p, 3)
    # Sorting yard. Chocked pyramids of cut logs with their ends facing the approach.
    for point, sign in (((-308, -404), -1), ((-240, -404), -1), ((-218, -404), 1), ((-421, -371), 1),
                        ((109, -347), 1), ((-197, 308), -1), ((-423, 209), -1)):
        c, r, f = frame(ctx.world.main, point)
        q = c + r * sign * 25
        reserve(ctx, q, 16)
        for layer in range(3):
            for j in range(3 - layer):
                p = q + r * (j - 1 + layer / 2) * 3.5 + Y * (1.3 + layer * 3)
                log(m, p - f * (10 + j), p + f * 11, 1.76, 9)
        for side in (-1, 1):
            p = q + r * side * 5.5
            beam(m, p - Y * 4, p + Y * 4, 0.39)
    ctx.details.append(m)


def timberworks(ctx) -> None:
    ctx.models['fr_movers'] = []
    ctx.layout['movers'] = []
    sawmill(ctx)
    log_slide(ctx)
    trail(ctx)
    cabin(ctx, -277, -449, 0.14, 1.34)
    cabin(ctx, 32, 351, pi - 0.16, 1.55)
    cabin(ctx, 56, 464, pi, 1.08)
    cabin(ctx, -317, 454, 2.7, 0.95)
    waterways(ctx)
