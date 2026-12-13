# myoo-ignore: comments-in-file-header
"""The village of the Sun, terraces, cataract and the high aqueduct."""
from math import atan2

import numpy as np

from .scorpion_dungeon_carving import X, Y, Z, block, frame, mask, panel, part, scorpion, taper, torch, waterfall
from .scorpion_dungeon_halls import ENTRY, EXIT


def _temple(ctx) -> None:
    c, r, f = frame(ctx.world.main, ENTRY)
    m = part(ctx, 'GuardianGate')
    # Great stair-shaped opening. The road goes between the idol's outstretched claws.
    for side in (-1, 1):
        for k in range(7):
            width = 70 - k * 7.5
            pos = c + r * side * (26 + k * 0.25 + width / 2) + f * (k * 4 + 8) + Y * (k * 7 - 17)
            if k == 0:
                block(m, 'Wall', pos - Y * 37, r * (width / 2 - 0.5), Y * 35, f * 43)
            block(m, 'Wall', pos, r * (width / 2), Y * 3.6, f * (44 - 3.8 * k))
            block(m, 'Relief', pos + Y * 3, r * (width / 2 + 0.6), Y * 0.8, f * (45 - k * 3.8))
        p = c + r * side * 24 - f * 3
        block(m, 'Relief', p - Y * 1.8, r * 7, Y * 21, f * 9)
        mask(m, p - f * 11 + Y * 7, r, Y, 1.8, 'AmberLamp')
        for k in range(3):
            block(m, 'Gold', p - r * side * k * 1.9 + Y * (15 + k * 2.4), r * 7.8, Y * 1.2, f * 9.5)
    block(m, 'Relief', c + Y * 25 + f * 24, r * 34, Y * 4, f * 24)
    block(m, 'Gold', c + Y * 30 + f * 25, r * 40, Y * 1.2, f * 25)
    block(m, 'Bronze', c + Y * 25 - f * 0.1, r * 30, Y * 4.12, f * 0.55)
    panel(m, 'Name', c + Y * 25 - f * 0.72, r * 29.8, Y * 3.76)
    scorpion(part(ctx, 'IdolGate'), c + Y * 31.2 + f * 24, r, f, 6.15)
    # Tall weathered pillars beyond the gap form the open jaws of a second, sunken guardian.
    c, r, f = frame(ctx.world.main, 583)
    for side in (-1, 1):
        p = c + r * side * 28
        block(m, 'Wall', p - Y * 21, r * 9, Y * 23.3, f * 12)
        a, b = p + Y * 2, p + Y * 10 + r * side * 4 + f * 2
        taper(m, 'Relief', a, b, 7, 9)
        for sign in (-1, 1):
            elbow = b + Y * 9 + r * sign * 6.8
            taper(m, 'Gold', b + r * sign * 3, elbow, 5, 3.9)
            taper(m, 'Bronze', elbow, elbow + Y * 5 - r * sign * 5.3, 4, 0.26)


def _falls(ctx) -> None:
    m = part(ctx, 'Cascade')
    for side in (-1, 1):
        block(m, 'Rock', np.array([295 + side * 38, 65, -336]), X * 27, Y * 55, Z * 35)
        for i in range(4):
            block(m, 'Wall', np.array([295 + side * (14 + i * 5), 66, -363 - i * 4]),
                  X * 3.8, Y * (49 - i * 7), Z * 9)
        for d in (530, 585):
            c, r, f = frame(ctx.world.main, d)
            block(m, 'Wall', c + r * side * 13 - Y * 22, r * 2.2, Y * 21, f * 3)
    block(m, 'Rock', np.array([295, 59, -325]), X * 13, Y * 58, Z * 43)
    block(m, 'Relief', np.array([295, 86, -371]), X * 12, Y * 5, Z * 6)
    for z, top, bottom, width in ((-369, 119, 90, 22), (-377.4, 92, 46, 26)):
        waterfall(m, np.array([295, (top + bottom) / 2, z]), X * width / 2, (top - bottom) / 2)
    ctx.layout['sounds'] = [{'clip': 'sp_falls.ogg', 'pos': [295, 92, -381], 'volume': 0.8, 'full': 17, 'fade': 85}]
    for side in (-1, 1):
        for i in range(6):
            c, r, f = frame(ctx.world.main, 302 + i * 36)
            for k in range(4):
                p = c + side * r * (30 + k * 12) + Y * ((k * 5 + 2) * (1 if side < 0 else -1))
                block(m, 'Wall', p - Y * 33, r * 7, Y * 33, f * (21 - k * 0.25))
                block(m, 'Moss', p, r * 7.1, Y * 0.8, f * (21.5 - k * 0.25))
                if side < 0:
                    m.card(m.slot('SP_Fern'), p + Y * 0.75, 4, 7, -0.5 * i + k)
            torch(m, c + r * side * (ctx.world.main.barrier_at(302 + i * 36) + 2) - Y * 5, 9)


def _house(m, floor, r, f, style: int) -> None:
    """Painted lintel house with a hipped palm roof and painted sun shades."""
    half = 8.2 + style
    block(m, 'Wall', floor - Y * 3, r * (half + 1.2), Y * 4.1, f * 9)
    block(m, ('Red', 'Wall', 'JadeStone')[style], floor + Y * 6, r * half, Y * 5, f * 7.5)
    block(m, 'Gold', floor + Y * 10, r * (half + 0.6), Y * 0.7, f * 8.3)
    p = floor - f * 7.6
    block(m, 'Floor', p + Y * 4.8, r * 2, Y * 3.7, f * 0.3)
    for side in (-1, 1):
        q = p + r * side * 5.6
        block(m, 'AmberLamp', q + Y * 5.7, r * 1.6, Y * 1.9, f * 0.32)
        block(m, 'Wood', q + Y * 5.7, r * 0.17, Y * 2, f * 0.44)
        block(m, 'Wood', q - f * 3.8 + Y * 3.9, r * 0.31, Y * 5, f * 0.31)
    block(m, 'Relief', p + Y * 8.5 - f * 2, r * 7, Y * 0.56, f * 3)
    for i in range(2):
        a, b = floor + Y * (10.6 + i * 4), floor + Y * (15.25 + i * 4)
        w, d = half + 3.5 - i * 3.8, 11 - i * 4.7
        for side in (-1, 1):
            for h, along, u, v in ((f * side, r * side, w, d), (-r * side, f * side, d, w)):
                corners = (a + h * v - along * u, a + h * v + along * u,
                           b + h * (v - 5) + along * (u - 5), b + h * (v - 5) - along * (u - 5))
                m.flat_quad(m.slot('SP_Thatch'), corners, ((0, 0), (3, 0), (3, 1), (0, 1)))
        block(m, 'Wood', a, r * w, Y * 0.44, f * d)
    block(m, 'Thatch', floor + Y * 19.3, r * (half - 4.8), Y * 0.6, f * 1.45)


def _town(ctx) -> None:
    road = ctx.world.main
    m = part(ctx, 'Houses')
    for side in (-1, 1):
        for i, d in enumerate(range(-48, 277, 33)):
            c, r, f = frame(road, d)
            plaza = 78 < d < 266
            p = c + side * r * (48 if plaza else 34)
            if i == 6 and side == -1:
                block(m, 'Relief', p - Y * 8, r * 15, Y * 11, f * 16)
                scorpion(part(ctx, 'IdolPlaza'), p + Y * 3, -f * side, r * side, 2.4, stone=True)
            else:
                _house(m, p - Y * 0.6, -f * side, r * side, (i + side) % 3)
            ctx.props.occupied.append((p[0], p[2], 17))
    for d in (28, 99, 242):
        c, r, f = frame(road, d)
        w = 34 if d == 242 else 21
        for side in (-1, 1):
            post = c + r * side * w
            block(m, 'Wood', post + Y * 6, r * 0.35, Y * 9.6, f * 0.35)
            ctx.props.occupied.append((post[0], post[2], 0.5))
        def line(t):
            return c + r * (w * t) + Y * (12 + 3 * t * t)
        for i in range(16):
            a, b = line(i / 8 - 1), line((i + 1) / 8 - 1)
            taper(m, 'Wood', a, b, 0.105, 0.105, 4, caps=False)
            pennant = (a + b) / 2
            block(m, ('Red', 'Gold', 'Relief')[i % 3], pennant - Y * 1.02, (b - a) * 0.36, Y * 1.12, f * 0.07)


def _aqueduct(ctx) -> None:
    m = part(ctx, 'SierraAqueduct')
    road = ctx.world.main
    # The lower row of dressed stone spans meets a shaft every 14 game metres. The upper
    # row sits on the haunches, corbelled out from the shafts to carry the parapet.
    for i, d in enumerate(np.linspace(EXIT + 4, road.spline.length - 89, 13)):
        c, r, f = frame(road, d)
        ground = ctx.terrain.surface(c[[0, 2]])[0] - 10
        h = max(10, c[1] - ground)
        block(m, 'Wall', c - Y * (h / 2 + 2), r * 9, Y * (h / 2), f * 4.7)
        for j in range(4):
            block(m, 'Wall' if j % 3 else 'Relief', c - Y * (18 - 4 * j),
                  r * (10 + 1.5 * j), Y * 2.35, f * (7 + 2.35 * j))
        for side in (-1, 1):
            p = c + r * side * (road.barrier_at(d) + 1.75)
            block(m, 'Relief', p - Y * 2.2, r * 1.6, Y * 4.35, f * 2.45)
            if i % 2:
                torch(m, p + Y * 1.9, 3.6, 'BlueLamp')
    # From the gorge the treasury is a stepped pyramid. Build the terraces back up to its roof.
    for j in range(7):
        near = np.array([-549, 10 + 19 * j, -327 + j * 7])
        w = 119 - j * 2
        block(m, 'Relief', near, X * w, Y * (24 if not j else 10), Z * 9)
        block(m, 'Moss', near + Y * 9.5, X * (w + 1), Y, Z * 10)
        block(m, 'Gold', near + Y * 6.8, X * (w + 0.5), Y * 0.9, Z * 9.5)
        for side in (-1, 1):
            mask(m, near + X * side * 61 - Z * 9, X, Y, 2.6, 'BlueLamp')
    for j in range(8):
        p = np.array([-394 - j * 3, 5 + 17 * j, -170])
        block(m, 'Wall', p, X * 8, Y * (22 if not j else 9), Z * (41 - j * 0.5))
        block(m, 'Relief', p + Y * 6, X * 9, Y * 2, Z * (42.2 - j * 0.5))
    for i, (x, z) in enumerate(((-541, -412), (-318, -315), (-485, -547), (-244, -550), (79, -548))):
        p = np.array([x, ctx.terrain.surface(np.array([x, z]))[0], z])
        for k in range(8):
            block(m, 'Wall' if k % 2 == 0 else 'Relief', p + Y * (8 * k - 4), X * (44 - k * 4),
                  Y * (18 if not k else 4.15), Z * (41 - k * 4), 12)
        mask(m, p + Y * 48 + Z * 17, -X, Y, 3, 'AmberLamp')
        ctx.props.occupied.append((x, z, 50))


def _forest(ctx) -> None:
    props, rng = ctx.props, ctx.rng
    points = rng.uniform((-680, -574), (650, -308), (3400, 2))
    clear = ctx.world.clearance(points)
    ds, dist = ctx.world.main.spline.nearest(points)
    edge = ctx.world.bound_clearance(points)
    allowed = (points[:, 0] < 337) & (dist > 29) & (edge > 11) & (clear > 15)
    allowed &= (ds < ENTRY - 120) | (ds > EXIT + 30)
    allowed &= ctx.world.water_distance(points) > 4
    # Grounded 3D palms at the village, small bromeliads by the parapet and full silhouettes on the slopes.
    for i, (x, z) in enumerate(points[allowed][:1150]):
        if 35 < x < 272 and -477 < z < -327:
            continue
        if i < 72:
            props.place('cc_palm', 'Cloud Forest', x, z, props.r(0, 360), props.r(0.7, 1.27), 3)
            continue
        # Reserve the whole silhouette, including against the next card in a neighbouring tile.
        h = rng.uniform(11, 26)
        if not props.free(x, z, h / 2):
            continue
        p = np.array([x, ctx.terrain.surface(np.array([x, z]))[0] - 0.18, z])
        tree = ctx.foliage.mesh('Jungle', x, z)
        tree.card(tree.slot('SP_Palm'), p, h / 2, h, rng.uniform(-1.3, 1.3))
        props.occupied.append((x, z, h / 2))
    road = ctx.world.main
    for d in np.arange(8, 287, 5):
        c, r, f = frame(road, d)
        edge = max(road.barrier_at(d), road.bound_at(d))
        for side in (-1, 1):
            p = c + r * side * (edge + rng.uniform(3, 4.5))
            xz = p[[0, 2]]
            if ctx.world.bound_clearance(xz)[0] < 2.5 or not props.free(*xz, 2):
                continue
            p[1] = ctx.terrain.surface(xz)[0] - 0.12
            m = ctx.foliage.mesh('Flowers', *xz)
            yaw = atan2(f[0], f[2]) + side * rng.uniform(0.3, 0.7)
            m.card(m.slot('SP_Fern'), p, 2, rng.uniform(2, 4), yaw)
            props.occupied.append((*xz, 2))


def build(ctx) -> None:
    _town(ctx)
    _falls(ctx)
    _temple(ctx)
    _aqueduct(ctx)
    _forest(ctx)
