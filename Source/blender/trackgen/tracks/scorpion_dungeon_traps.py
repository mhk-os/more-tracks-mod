# myoo-ignore: comments-in-file-header
"""Clocked claw presses and swinging calendar stones. Keep the hangers separate so the collider
is centred on the moving stone, never halfway up its chain.
"""
from math import atan2, cos, degrees, sin, tau

import numpy as np

from ..meshdata import MeshData
from .scorpion_dungeon_carving import X, Y, Z, block, frame, panel, part, pool, sun, taper


_ARM = 15.8
_AXLE = 20.48


def _rot(yaw: float, swing: float = 0) -> tuple:
    a, b = yaw / 2, swing / 2
    return sin(a) * sin(b), sin(a) * cos(b), cos(a) * sin(b), cos(a) * cos(b)


def _castings(ctx) -> None:
    claw, piston, disk, arm = (MeshData(name, []) for name in ('Pincer', 'Ram', 'Sunstone', 'Necklace'))
    ctx.models['sp_movers'] = [claw, piston, disk, arm]
    taper(claw, 'Gold', Y * 5, Y * 8.6, 4.7, 2.8, 8, squash=0.82)
    taper(claw, 'Bronze', Y * 8.5, Y * 9.1, 3.1, 3.1)
    taper(claw, 'AmberLamp', Y * 8, Y * 8.6, 3.36, 3.33)
    for side in (-1, 1):
        a, b = X * side * 2.4 + Y * 6.5, X * side * 4.22 + Y * 2.83
        taper(claw, 'Gold', a, b, 2.45, 1.94, 7)
        taper(claw, 'Bronze', b, X * side * 1.1 + Y * 0.1, 2, 0.25, 7)
        taper(claw, 'AmberLamp', b + Y * 0.5, b, 2.05, 2.1, 7)
    panel(claw, 'Stela', Y * 5.85 - Z * 4.06, X * 1.86, Y * 2.13)
    taper(piston, 'Floor', Y * 8, Y * 22, 1.75, 1.75)
    for i in range(5):
        taper(piston, 'Gold', Y * (10 + 2.4 * i), Y * (10.7 + 2.4 * i), 1.9, 1.9)
    taper(disk, 'Relief', -Z * 1.41, Z * 1.41, 3.36, 3.36, 14)
    sun(disk, -Z * 1.27, X, Y, 3.1)
    for sign in (-1, 1):
        taper(disk, 'AmberLamp', Z * sign * 1.4, Z * sign * 1.53, 2.86, 2.86, 12)
        panel(disk, 'Stela', Z * sign * 1.56, X * 2.1, Y * 2.28)
    taper(arm, 'Bronze', Y * 2.9, Y * _ARM, 0.75, 0.75, 6)
    # The bearing travels in the overhead rail. Both caps turn with the hanger.
    for sign in (-1, 1):
        taper(arm, 'Gold', Y * _ARM + Z * sign * 3, Y * _ARM + Z * sign * 4, 2.75, 2.4)
    for i in range(5):
        h = 5.7 + i * 2.25
        taper(arm, 'Gold', Y * h, Y * (h + 1.4), 1.18, 1.18, 6)


def _motion(ctx, index: int, names: tuple, period: float, keys: list, kind: str, dims: list, sound: str) -> None:
    for i, name in enumerate(names):
        item = {'name': f'{name}{index}', 'model': 'sp_movers', 'object': name, 'period': period, 'keys': keys}
        if i == 0:
            item.update(hazard=kind, aiAvoids=True, collider=dims, sound=f'sp_{sound}.ogg',
                        soundAt=0.65 if kind == 'Stomp' else 0.38, soundVolume=0.8, soundRange=[6, 46])
        ctx.layout.setdefault('movers', []).append(item)


def _work_lamp(ctx, m, anchor, f) -> None:
    """A hooded lamp on the approach side, outside the stroke of the trap."""
    hood = anchor - f * 8
    block(m, 'Bronze', anchor - f * 4, np.cross(Y, f) * 0.65, Y * 0.65, f * 4)
    taper(m, 'Gold', hood - Y, hood + Y, 2.5, 0.78)
    taper(m, 'AmberLamp', hood - Y * 2.8, hood - Y, 1.2, 1.95)
    pool(ctx, hood - Y * 3.3, intensity=26, reach=16)


def _press(ctx, m, d: float, side: int, index: int) -> None:
    road = ctx.world.main
    c, r, f = frame(road, d)
    o = c + r * (side * 9.65)
    for sign in (-1, 1):
        p = c + r * sign * (road.barrier_at(d) + 4.2)
        block(m, 'Bronze', p + Y * 8, r * 2.6, Y * 12, f * 3.8)
    block(m, 'Floor', c + Y * 20, r * 23, Y * 2.8, f * 3.5)
    block(m, 'Gold', c + Y * 19, r * 23.5, Y * 0.67, f * 3.95)
    _work_lamp(ctx, m, o + Y * 19, f)
    # The moving shaft extends through the open bore into the sleeve on top of the beam.
    taper(m, 'Relief', o + Y * 16.65, o + Y * 32, 3.7, 3.4)
    taper(m, 'Gold', o + Y * 16.41, o + Y * 17.4, 4, 4)
    yaw = atan2(f[0], f[2])
    keys = [[time, *(o + Y * lift), *_rot(yaw)] for time, lift in
            ((0, 7), (0.85, 7), (1.09, 6.35), (1.27, 4.45), (1.45, -0.16),
             (1.5, 0.13), (1.57, -0.16), (2.12, -0.16), (2.49, 4.9), (2.85, 7))]
    _motion(ctx, index, ('Pincer', 'Ram'), 3.6, keys, 'Stomp', [10.45, 9.25, 6.3], 'claw')
    _paint(m, road, d, side * 9.65, 'Target', 5.9, 5)


def _pendulum(ctx, m, road, d: float, index: int) -> None:
    c, r, f = frame(road, d)
    yaw = atan2(f[0], f[2])
    # A fixed pivot would lift the sun over the outside lanes. Slide the axle across the
    # beam as the arm swings, keeping the teeth just above the paving throughout the stroke.
    edge = float(road.barrier_at(d))
    # Leave a kart-width opening in the middle even on the narrow sluice.
    stroke = max(edge - 3.5, 7.4)
    rail = c + Y * _AXLE
    w = max(17, edge + 5)
    for side in (-1, 1):
        p = c + r * w * side
        block(m, 'Relief', p + Y * 4.2, r * 2.4, Y * 17, f * 3.8)
        block(m, 'Gold', p + Y * 18, r * 3.1, Y * 1, f * 4.1)
    block(m, 'Red', rail, r * (w + 3), Y * 2, f * 3.2)
    _work_lamp(ctx, m, rail, f)
    keys = []
    # Hang at each wall so a driver can cross behind the blade before its return.
    period = 4.0
    for i in range(64):
        phase = (1 if index % 2 else -1) * cos(tau * i / 64)
        phase *= 1.45 - 0.45 * phase ** 2
        angle = 0.13 * phase
        centre = rail + r * (stroke * phase) - Y * (_ARM * cos(angle))
        keys.append([period * i / 64, *centre, *_rot(yaw, angle)])
    _motion(ctx, index, ('Sunstone', 'Necklace'), period, keys, 'Touch', [7.6, 8.5, 3.4], 'swing')
    _paint(m, road, d, 0, 'Target', edge - 0.5, 3.5)


def _paint(m, road, d: float, x: float, mat: str, half: float, length: float) -> None:
    slot = m.slot('SP_' + mat)
    for i in range(6):
        c, r, _ = frame(road, d - length + i * length * 0.4)
        here = [m.vertex(c + r * (x + side * half) + Y * 0.079, Y, (u, i / 5)) for side, u in ((-1, 0), (1, 1))]
        if i:
            m.quad(slot, prev[0], here[0], here[1], prev[1])
        prev = here


def _warning(ctx, m, d: float, name: str, side: int) -> None:
    road = ctx.world.main
    c, r, f = frame(road, d)
    p = c + r * side * (road.barrier_at(d) + 4.65)
    block(m, 'Gold', p + Y * 6, r * 4.1, Y * 3.8, f * 0.68)
    block(m, 'Floor', p - Y * 2.5, r * 1.3, Y * 5.5, f * 1.4)
    if road.zone(d).item() in ('aqueduct', 'pool'):
        block(m, 'Relief', p - r * side * 4 - Y * 2, r * 6, Y * 1.3, f * 2)
    panel(m, name, p + Y * 6 - f * 0.73, r * 3.8, Y * 3.5)


def build(ctx) -> None:
    _castings(ctx)
    road = ctx.world.main
    m = part(ctx, 'PressSupports')
    for i, (d, side) in enumerate(((847, -1), (989, 1), (1175, -1), (1354, 1))):
        _press(ctx, m, d, side, i)
        _warning(ctx, m, (802, 918, 1108, 1298)[i], 'ClawSign', side)
    m = part(ctx, 'SunSupports')
    for i, d in enumerate((2526, 2766, 3020)):
        _pendulum(ctx, m, road, d, i)
        _warning(ctx, m, (2459, 2725, 2953)[i], 'SwingSign', -1 if i == 1 else 1)
    _pendulum(ctx, part(ctx, 'SluiceTrap'), ctx.world.road('Sluice'), 170, 3)
    m = part(ctx, 'Waymarks')
    for side in (-1, 1):
        _warning(ctx, m, 498, 'JumpSign', side)
    for d, side in ((769, -1), (1032, -1), (1260, 1), (1602, 1), (2345, -1), (2611, 1),
                    (2801, 1), (3105, -1), (3864, 1), (3964, -1)):
        bend = road.spline.curvature(d + 48, 36)
        _warning(ctx, m, d, 'Left' if bend < 0 else 'Right', side)
    for d, side in ((235, 1), (1569, -1), (1998, 1), (3435, -1), (3730, 1)):
        c, r, f = frame(road, d)
        offset = float(road.half_at(d)) * 0.47 * side
        _paint(m, road, d, offset, 'Boost', 4.6, 7.5)
        ctx.layout.setdefault('zones', []).append({'kind': 'Boost', 'centre': (c + r * offset + Y * 2).tolist(),
                                                  'size': [9.2, 6, 14.5], 'yaw': degrees(atan2(f[0], f[2]))})
