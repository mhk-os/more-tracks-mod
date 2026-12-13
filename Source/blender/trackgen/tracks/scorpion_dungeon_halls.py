# myoo-ignore: comments-in-file-header
"""Corbelled galleries open into two full rooms. The bridge and the sluice share one reservoir;
the ascent wraps around three faces of the same golden idol. All roofs have an opaque upper face.
"""
from math import atan2, cos, degrees, sin, tau

import numpy as np

from ..meshdata import MeshData
from .scorpion_dungeon_carving import X, Y, Z, block, frame, mask, panel, part, pool, scorpion, sun, taper, torch, waterfall

# Main line distances in design metres, measured from the grid. The ends run into the door jambs.
ENTRY, EXIT = 659, 3806
TANK_IN, TANK_OUT = 1748, 2252
TREASURE_IN = 3370


def _profile(d: float) -> tuple:
    # Each hall has its own bays and its own section. Pinch the sides back before a door or turn.
    width = np.interp(d, [635, 690, 845, 945, 1085, 1200, 1310, 1460, 1540, 1640, 1748,
                          2252, 2330, 2428, 2540, 2650, 2770, 2875, 3000, 3090, 3220, 3370],
                        [25, 30, 39, 36, 24, 35, 40, 23, 35, 27, 24,
                         24, 31, 22, 27, 23, 31, 23, 30, 24, 33, 25])
    height = np.interp(d, [635, 710, 903, 1070, 1220, 1370, 1480, 1560, 1748, 2252, 2340,
                           2428, 2500, 2610, 2725, 2890, 3010, 3113, 3240, 3370],
                         [31, 42, 51, 26, 45, 37, 28, 47, 28, 28, 39, 23, 32, 24, 34, 24, 32, 25, 53, 32])
    chamber = np.interp(d, [3113, 3137, 3316, 3352], [0, 1, 1, 0])
    return width + (48 - width) * chamber, height + (50 - height) * chamber


def _style(d: float) -> tuple:
    if d < 1470:
        return 'Floor', 'Gold', 'Relief', 'AmberLamp'
    if d < 2326:
        return 'Relief', 'Wall', 'JadeStone', 'BlueLamp'
    if d < 3113:
        return 'Red', 'Bronze', 'Fresco', 'AmberLamp'
    return 'Bronze', 'Gold', 'Relief', 'BlueLamp'


def _ring(road, d: float) -> tuple:
    c, r, _ = frame(road, d)
    width, h = _profile(d)
    side = [(width, -17), (width, 2.8), (width - 1, 3.2), (width - 1, 5), (width, 5.3),
            (width, h - 15), (width - 2, h - 15), (width - 2, h - 12), (width - 5, h - 12),
            (width - 5, h - 8), (width - 8, h - 8), (width - 8, h - 4), (width * 0.41, h)]
    left = [c - r * x + Y * y for x, y in side]
    right = [c + r * x + Y * y for x, y in reversed(side)]
    return left + right, c - r * width + Y * (h + 2), c + r * width + Y * (h + 2)


def _vault(ctx, start: float, end: float) -> None:
    road = ctx.world.main
    marks = np.linspace(start, end, int((end - start) / 7) + 2)
    prev, l, r = _ring(road, start)
    for i, d in enumerate(marks[1:]):
        if i % 23 == 0:
            wall = part(ctx, f'Vault_{int(d)}')
            roof = part(ctx, f'Roof_{int(d)}')
        stone, edge, engraving, _ = _style(d)
        slots = [wall.slot('SP_' + name) for name in (stone, edge, engraving)]
        ring, nl, nr = _ring(road, d)
        for k in range(len(ring) - 1):
            face = min(k, len(ring) - 2 - k)
            band = (0, 1, 2, 1, 2, 1, 0, 0, 2, 1, 0, 2, 0)[face]
            tile = 14 if face == 4 else 9
            u, v = marks[i] / tile, d / tile
            h = np.linalg.norm(ring[k] - ring[k + 1]) / tile
            wall.flat_quad(slots[band], (prev[k], prev[k + 1], ring[k + 1], ring[k]),
                           ((u, 0), (u, h), (v, h), (v, 0)))
        # Outer skin is continuous between samples and across chunk boundaries, including on turns.
        for a, b, x, y in ((l, r, nl, nr), (prev[0], l, ring[0], nl), (r, prev[-1], nr, ring[-1])):
            roof.flat_quad(roof.slot('SP_Rock'), (a, x, y, b), ((0, 0), (0, 1), (2, 1), (2, 0)))
        prev, l, r = ring, nl, nr


def _shrine(ctx, road, d: float, index: int) -> None:
    """Alternate freestanding stepped columns, carved relief panels and lamp niches."""
    c, r, f = frame(road, d)
    width, height = _profile(d)
    stone, trim, carving, lamp = _style(d)
    m = part(ctx, f'Shrine_{int(d)}')
    reach = float(road.barrier_at(d))
    for side in (-1, 1):
        p = c + r * side * (reach + 4.5)
        h = height - 7
        block(m, stone, p + Y * (h / 2 - 3), r * 2.4, Y * (h / 2 + 3), f * 2.65)
        block(m, carving, p + Y * (h / 2) - side * r * 2.4, r * 0.25, Y * (h / 2 - 3), f * 2.19, 5)
        for y, w, mat in ((0.35, 3.7, stone), (2.1, 3.2, trim), (h - 3.1, 3.22, trim), (h - 1.32, 3.7, stone)):
            block(m, mat, p + Y * y, r * w, Y * 1.0, f * w)
        if (index + side) % 4 == 0:
            mask(m, p - f * 2.55 + Y * 8.5, r, Y, 1.02, lamp)
        else:
            foot = p - f * 5.2 - Y * 1.2
            stem = 5.7 + index % 3
            torch(m, foot, stem, lamp)
            # Every bay has a lit side. An eye in a mask must not cast a second pool over it.
            if side == (1 if index % 4 in (0, 1) else -1):
                pool(ctx, foot + Y * (stem + 1.7) - side * r * 2.1, cold=lamp == 'BlueLamp', intensity=21, reach=16)
        if width > reach + 10 and index % 2 == 0:
            altar = c + r * side * (width - 1.5)
            block(m, stone, altar + Y * 1.2, r * 5.2, Y * 3.2, f * 13)
            mask(m, altar + Y * 11 - r * side * 0.34, -f * side, Y, 2.2, lamp)
        if index % 4 == 3 and side == -1:
            panel(m, 'Stela', p - f * 2.75 + Y * 7.8, r * 2.55, Y * 3.15)
    # The upper tiers of the corbel rest on the crossbeam.
    for y, w, depth, mat in ((height - 7, reach + 8, 3.4, stone), (height - 5.2, reach + 6, 3.8, trim),
                             (height - 3, reach + 3, 3.5, carving)):
        block(m, mat, c + Y * y, r * w, Y * 1.3, f * depth)


def _cloister(ctx) -> None:
    """An uninterrupted stone floor, with room to cut behind either of the two square piers."""
    m = part(ctx, 'ShrineCloister')
    walls = MeshData('CloisterPiers', ['COL'])
    for d, side in ((3190, 1), (3252, -1)):
        c, r, f = frame(ctx.world.main, d)
        p = c + r * side * 23
        p[1] = ctx.terrain.surface(p[[0, 2]])[0]
        block(m, 'Bronze', p + Y * 22, r * 3.5, Y * 26, f * 3.5)
        block(m, 'Gold', p - Y, r * 4.1, Y * 3.4, f * 4.1)
        walls.box(0, p - Y, r * 4.1, Y * 3.4, f * 4.1)
        walls.box(0, p + Y * 12.2, r * 3.5, Y * 9.8, f * 3.5)
        for y, w in ((37, 5), (40, 7), (43, 9)):
            block(m, 'Relief', p + Y * y, r * w, Y * 1.6, f * w)
        mask(m, p - f * 3.5 + Y * 11, r, Y, 1.45, 'AmberLamp')
        pool(ctx, p - f * 7.3 + Y * 11, intensity=24, reach=18)
        block(m, 'Gold', c + Y * 45, r * 46, Y * 2.3, f * 5)
    ctx.walls.append(walls)
    for d in (3154, 3220, 3298):
        c, r, _ = frame(ctx.world.main, d)
        for side in (-1, 1):
            p = c + side * r * 44
            torch(m, p - Y * 7, 13, 'BlueLamp')
            pool(ctx, p + Y * 7.7 - side * r * 2, cold=True, intensity=18, reach=16)


def _door(ctx, d: float, mat: str, *, exit_gate: bool = False) -> None:
    c, r, f = frame(ctx.world.main, d)
    m = part(ctx, f'Lintel_{int(d)}')
    half = float(ctx.world.main.barrier_at(d)) + 2.8
    for side in (-1, 1):
        p = c + r * (half + 6) * side
        block(m, mat, p + Y * 8, r * 6, Y * 21, f * 4)
        block(m, 'Gold', p - f * 4 + Y * 10, r * 5.8, Y * 10, f * 0.45)
        if exit_gate:
            mask(m, p + Y * 9 - f * 4.3, r, Y, 1.45, 'BlueLamp')
        else:
            panel(m, 'Stela', p + Y * 9 - f * 4.6, r * 5.25, Y * 6)
        for i in range(3):
            block(m, 'Relief', p - r * side * i * 1.2 + Y * (14 + i * 2), r * 6.7, Y, f * 4.7)
    block(m, mat, c + Y * 27, r * (half + 11), Y * 7.3, f * 4.5)
    if exit_gate:
        sun(m, c + Y * 2 - f * 6, r, Y, 23, broken=True)
        for side in (-1, 1):
            for i in range(7):
                foot = c + side * r * (half + 2.7 + i % 2 * 3.5) - f * (12 + 3 * i)
                a = 0.4 + i * 1.7
                block(m, 'Gold' if i % 3 == 0 else 'Wall', foot + Y * 0.3,
                      r * (1.5 + 0.08 * i), (Y * cos(a) + f * sin(a)) * 2, (Y * sin(a) - f * cos(a)) * 3)


def _tank(ctx) -> None:
    """One reservoir, with the dry channel running behind the inlet's carved spill pier."""
    m = part(ctx, 'Reservoir')
    roof = part(ctx, 'RoofReservoir')
    # Inlet and outlet jambs overlap the last gallery rings. Overhead beams sit on the piers.
    block(roof, 'Floor', np.array([115, 77, 407]), X * 222, Y * 3, Z * 111, 20)
    for z in (301, 513):
        block(m, 'Relief', np.array([115, 33, z]), X * 221, Y * 43, Z * 4, 17)
        for y, w, mat in ((8, 7, 'JadeStone'), (56, 9, 'Wall'), (63, 12.5, 'Gold'), (70, 18, 'JadeStone')):
            block(m, mat, np.array([115, y, z]), X * (216 + w * 0.15), Y * 3.8, Z * w)
    for x in (-100, 330):
        for lo, hi in ((298, 339), (380, 514)):
            block(m, 'JadeStone', np.array([x, 33, (lo + hi) / 2]), X * 4, Y * 44, Z * ((hi - lo) / 2))
        block(m, 'JadeStone', np.array([x, 53, 360]), X * 4.5, Y * 24.5, Z * 23)
    water = part(ctx, 'ReservoirWater')
    block(water, 'Water', np.array([115, 5, 406]), X * 215, Y * 0.1, Z * 107, 12)
    # Each pair of spouts drains into the same pool on opposite sides of the raised dry channel.
    falls = part(ctx, 'CisternSpouts')
    for i, x in enumerate(range(-73, 321, 46)):
        for z, side in ((315, -1), (495, 1)):
            p = np.array([x, 0, z - (6 if x == 203 and side == -1 else 0)])
            block(m, 'Wall', p + Y * 30, X * 5, Y * 45, Z * 5)
            block(m, 'Gold', p + Y * 53, X * 7, Y * 3, Z * 7)
            mask(m, p + Y * 36 - Z * side * 5, X * side, Y, 2.7, 'BlueLamp')
            spout = p - Z * side * 9.5
            block(m, 'Gold', spout + Y * 28, X * 4, Y * 1.6, Z * 4)
            waterfall(falls, spout - Z * side * 4.1 + Y * 15, X * side * 6.2, 13.6)
            if i % 2:
                block(m, 'BlueLamp', spout + Y * 28 - Z * side * 4.2, X * 3.4, Y * 0.78, Z * 0.35)
                pool(ctx, spout + Y * 27 - Z * side * 6, cold=True, intensity=26, reach=22)
            if i in (2, 6):
                ctx.layout['sounds'].append({'clip': 'sp_falls.ogg', 'pos': (spout + Y * 8).tolist(),
                                             'volume': 0.42, 'full': 10, 'fade': 55})
        block(m, 'Relief', np.array([x, 68, 405]), X * 5.4, Y * 7.4, Z * 95.5)
    # The same jade paving and ropes continue to both sides of this pier. The dry stair
    # and its first blue crystal only appear once the driver rounds the southern corner.
    pier = np.array([217., 0., 357.5])
    block(m, 'JadeStone', pier + Y * 31, X * 8, Y * 39, Z * 6)
    for y in (6, 22, 56, 64):
        block(m, 'Relief', pier + Y * y, X * 8.5, Y * 2.4, Z * 6.5)
    mask(m, pier + X * 8 + Y * 15, Z, Y, 1.48, 'BlueLamp')
    waterfall(falls, pier + X * 8.7 + Y * 7, Z * 2.1, 4.4)
    pool(ctx, pier + X * 12 + Y * 15, cold=True)
    # The middle island divides the routes. A pair of stone sentries watch the two ends of the sluice.
    for i, x in enumerate((65, 115, 162)):
        p = np.array([x, 0, 390])
        for y, w, mat in ((3, 22, 'Wall'), (9, 20, 'Relief'), (14, 18, 'Gold')):
            block(m, mat, p + Y * y, X * w, Y * (7 if y == 3 else 3), Z * w)
        if i == 1:
            for side in (-1, 1):
                block(m, 'JadeStone', p + X * side * 10 + Y * 45, X * 5, Y * 29, Z * 7)
                mask(m, p + Y * 36 + Z * side * 7, -X * side, Y, 4.3, 'AmberLamp')
        else:
            scorpion(part(ctx, f'IdolCistern{i}'), p + Y * 17, Z, -X, 2.73, stone=True)
            pool(ctx, p + X * 12 + Y * 25 + Z * 3, intensity=22, reach=17)
    # Step the cheek walls and leave a smooth incline for the wheels.
    road = ctx.world.road('Sluice')
    edge = part(ctx, 'ShrineSluice')
    for d in np.arange(93, road.spline.length - 85, 9):
        if abs(d - 170) < 12:
            continue
        c, r, f = frame(road, d)
        for side in (-1, 1):
            # Each horizontal cap follows its own step, not a rounded height shared with its neighbour.
            top = c + r * 11.6 * side + Y * 2.2
            half = (top[1] + 6) / 2
            block(edge, 'JadeStone', top - Y * half, r * 2.2, Y * half, f * 4.55)
            block(edge, 'Gold', top, r * 2.34, Y * 0.44, f * 4.52)
            if (d - 93) % 36 == 0:
                torch(edge, top, 2.3, 'BlueLamp')
                if side == (1 if (d - 93) % 72 == 0 else -1):
                    pool(ctx, top + Y * 4 - side * r * 2, cold=True, reach=14)
    for d in np.arange(1852, 2168, 27):
        c, r, f = frame(ctx.world.main, d)
        block(m, 'Relief', c - Y * 7, r * 11, Y * 6, f * 4)
        if d > 1900 and d < 2090:
            for side in (-1, 1):
                foot = c + r * side * (ctx.world.main.barrier_at(d) + 2) - Y * 12
                torch(edge, foot, 16, 'BlueLamp')
                if side == (1 if (d - 1852) % 54 else -1):
                    pool(ctx, foot + Y * 17.7 - side * r * 2, cold=True, intensity=19, reach=16)


def _treasury(ctx) -> None:
    """The ramp gains 28 game metres around the raised dais, from the idol's feet to its sting."""
    m = part(ctx, 'Treasury')
    roof = part(ctx, 'RoofTreasury')
    c = np.array([-540, 0, -160])
    block(roof, 'Floor', c + Y * 146, X * 127, Y * 4, Z * 129, 25)
    for side in (-1, 1):
        wall = c + Z * side * 122
        block(m, 'Bronze', wall + Y * 63, X * 122, Y * 80, Z * 5, 14)
        for i in range(4):
            block(m, 'Relief' if i % 2 == 0 else 'Gold', wall + Y * (114 + 8 * i), X * (121 - i), Y * 4.1, Z * (10 + 7 * i))
        for x in range(-638, -423, 35):
            p = np.array([x, 0, wall[2] - 9 * side])
            block(m, 'Relief', p + Y * 51, X * 6.2, Y * 67, Z * 5.7, 16)
            for h in (24, 49, 74, 99):
                block(m, 'Gold', p + Y * h, X * 7.7, Y * 2, Z * 6.9)
                if h in (49, 99):
                    mask(m, p + Y * (h - 12) - Z * side * 5.4, X * side, Y, 2.6, 'BlueLamp')
    block(m, 'Relief', c - X * 116 + Y * 63, X * 6.5, Y * 81, Z * 120, 21)
    for side in (-1, 1):
        for i in range(3):
            p = c - X * 107 + Z * side * (62 + i * 19)
            block(m, 'Bronze', p + Y * 65, X * 5, Y * 79, Z * 7.5)
            for y in (18, 46, 74, 102, 130):
                block(m, 'Gold', p + Y * y, X * 6, Y * 2.7, Z * 8.7)
                mask(m, p + Y * (y - 13) + X * 5, Z, Y, 2.01, 'AmberLamp')
    # Lower entrance, upper exit, with solid wall over both and below the high gate.
    for lo, hi, bottom, top in ((-286, -267, -16, 145), (-267, -220, -16, 75), (-267, -220, 102, 145),
                                (-220, -125, -16, 145), (-125, -82, 45, 145), (-82, -34, -16, 145)):
        block(m, 'Floor', np.array([-420, (top + bottom) / 2, (hi + lo) / 2]),
              X * 6, Y * ((top - bottom) / 2), Z * ((hi - lo) / 2), 17)
    # The sun gate is recessed from the treasury wall. Bridge the reveal to the actual opening.
    block(roof, 'Bronze', np.array([-430, 118, -244]), X * 13, Y * 8, Z * 31)
    jamb, right, forward = frame(ctx.world.main, 3823)
    block(roof, 'Gold', jamb + Y * 22, right * 22, Y * 2, forward * 7.5)
    for side in (-1, 1):
        block(m, 'Relief', jamb + right * side * 19, right * 2.7, Y * 21, forward * 4)
    dais = np.array([-514, 0, -161])
    for i in range(7):
        w = 51 - 2 * i
        block(m, ('Relief', 'Gold', 'Floor')[i % 3], dais + Y * (4 * i + 1), X * w, Y * 2.18, Z * (w - 5))
    scorpion(part(ctx, 'IdolTreasury'), dais + Y * 27, Z, -X, 6.75)
    sting = dais + Y * 27 + 6.75 * (3.85 * X + 5.32 * Y - 1.47 * Z)
    pool(ctx, sting - Y * 2, cold=True, intensity=30, reach=25)
    for side in (-1, 1):
        p = dais + X * 34 + Z * side * 11 + Y * 24
        torch(m, p, 6.5)
        pool(ctx, p + Y * 8 + X * 2, intensity=27, reach=21)
    pool(ctx, c - X * 85 + Y * 77, intensity=32, reach=30)
    ctx.layout['fx'] = [
        {'prefab': 'VFX_Sparkle', 'pos': sting.tolist(), 'scale': 2.4},
        {'prefab': 'VFX_Sparkle', 'pos': (jamb + Y * 10).tolist(), 'scale': 2.4,
         'width': 2 * (19 - 2.7), 'yaw': degrees(atan2(forward[0], forward[2]))},
    ]
    sun(m, c - X * 107 + Y * 75, Z, Y, 41)
    mask(m, c - X * 105 + Y * 75, Z, Y, 7.8, 'AmberLamp')
    # Slab ramp rests on tapering piers down to the treasure floor.
    shrine = part(ctx, 'ShrineAscent')
    for i, d in enumerate(np.linspace(TREASURE_IN + 4, EXIT - 2, 18)):
        centre, r, f = frame(ctx.world.main, d)
        h = centre[1]
        block(m, 'Floor', centre - Y * (h / 2 + 5), r * 10, Y * (h / 2 + 3), f * 4.5)
        block(m, 'Gold', centre - Y * 4, r * 18, Y * 3, f * 6)
        side = 1 if i % 2 else -1
        foot = centre + r * (ctx.world.main.barrier_at(d) + 2.4) * side - Y * 7
        torch(shrine, foot, 11)
        pool(ctx, foot + Y * 12.7 - side * r * 2.1, intensity=19, reach=15)
    # Coin piles, small stacks, and oversized cut emeralds visible from the high return leg.
    coins = part(ctx, 'Offerings')
    for i in range(80):
        a = i * tau / 80
        p = dais + X * (cos(a) * 55) + Z * (sin(a) * 49)
        h = ctx.rng.uniform(6, 21)
        taper(coins, 'Gold', p - Y * 5, p + Y * h, 11, 1.1, 7)
        for j in range(3):
            q = p + X * ctx.rng.uniform(-2, 2) + Z * ctx.rng.uniform(-2, 2) + Y * (h + 0.85 * (j + 1))
            taper(coins, 'Bronze', q - Y * 6, q, 2.2, 2.2, 7)
            taper(coins, 'Gold', q, q + Y * 0.6, 2.3, 2.3, 7)
        if i % 5 == 0:
            taper(coins, 'BlueLamp', p + Y * (h - 1), p + Y * (h + 5), 3.1, 1, 5)


def build(ctx) -> None:
    for start, end in ((ENTRY, TANK_IN), (TANK_OUT, TREASURE_IN)):
        _vault(ctx, start, end)
        for i, d in enumerate(np.arange(start + (12 if start == ENTRY else 36), end - 18, 38)):
            if 3137 < d < 3330:
                continue
            if min(abs(d - gate) for gate in (1354, 1470, 2326, 3113)) > 12:
                _shrine(ctx, ctx.world.main, d, i)
    _tank(ctx)
    _cloister(ctx)
    _treasury(ctx)
    for d, mat in ((1470, 'Relief'), (TANK_IN - 5, 'JadeStone'), (TANK_OUT + 6, 'JadeStone'),
                   (2326, 'Red'), (3113, 'Bronze'), (TREASURE_IN - 6, 'Relief')):
        _door(ctx, d, mat)
    _door(ctx, EXIT, 'Gold', exit_gate=True)
