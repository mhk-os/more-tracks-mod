# myoo-ignore: comments-in-file-header
"""Living sequoia tunnels, buttress roots, mushroom colonies and layered woodland."""
from math import atan2, cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .forest_shapes import X, Y, Z, beam, frame, lamplight, lantern, log, reserve, site, sound, stone, turned


def crown(m: MeshData, foot, height: float, radius: float, phase: float, old=False) -> None:
    """Low scalloped skirts over deep shade, with a warm flush on the upper boughs."""
    if old:
        for k in range(8):
            angle = phase + 2.4 * k
            radial = X * cos(angle) + Z * sin(angle)
            bough = foot + Y * height * (0.47 + k * 0.051)
            tip = bough + radial * radius * (0.92 - 0.044 * k) + Y * height * 0.068
            log(m, bough, tip, radius * 0.083, cap='Bark')
            turned(m, 'Canopy', tip, Y, ((-height * 0.043, radius * 0.04), (0, radius * 0.56),
                                        (height * 0.054, radius * 0.44), (height * 0.12, radius * 0.025)),
                   8, flute=0.25, phase=angle, tile=23)
    for k in range(3):
        width = radius * (1 - 0.21 * k)
        origin = foot + Y * height * (0.53 + 0.137 * k)
        shade = 0.65 + 0.28 * sin(phase + 0.38 * k) + 0.11 * k
        top = ((height * 0.196, 0.14),)
        if sin(phase) > -0.3:
            origin = origin + width * (0.24 * X * cos(phase + k) + 0.23 * Z * sin(phase + k))
            top = ((height * 0.101, width * 0.87), (height * 0.196, 0.14))
        turned(m, 'Canopy', origin, Y, ((-0.057 * height, width * 0.11), (0, width), *top), 9 if old else 6,
               phase=phase + k, flute=0.29, tint=(shade, 0.8 + k * 0.1, 0.83), tile=16)


def hollow(ctx, point: tuple, radius: float, height: float) -> None:
    """Pierce a circular footprint with a vaulted through-bore. The underside and both mouths
    share the same arch samples with the outer bark, including the vertical jambs.
    """
    c, r, f = frame(ctx.world.main, point)
    m = MeshData(f'Patriarch{point[0]}', [])
    bark, heart = m.slot('FR_Bark'), m.slot('FR_Heartwood')
    half = 20.0
    angles = np.linspace(0, pi, 15)
    xs = np.r_[-half, -half * np.cos(angles), half]
    ys = np.r_[-12, 9.5 + 9 * np.sin(angles), -12]
    zs = np.sqrt(radius ** 2 - xs ** 2)
    mouths = []
    # The tunnel floor follows the grade of the road, not the roots on the surrounding hills.
    for sign in (-1, 1):
        edge = [c + r * x + Y * y + sign * f * z for x, y, z in zip(xs, ys, zs)]
        mouths.append(edge)
        for i in range(1, len(edge) - 2):
            a, b = edge[i:i + 2]
            qa, qb = a + Y * (31 - ys[i]), b + Y * (31 - ys[i + 1])
            corners = [a, qa, qb, b]
            uv = [(xs[j] / 11, h / 12) for j, h in ((i, ys[i]), (i, 31), (i + 1, 31), (i + 1, ys[i + 1]))]
            if sign > 0:
                corners.reverse()
                uv.reverse()
            m.flat_quad(bark, corners, uv)
        # A thick sawn bevel follows the rim of the arch.
        for i in range(len(edge) - 1):
            a, b = edge[i:i + 2]
            beam(m, a, b, 0.72, 'Heartwood')
    previous = 0.0
    for i in range(len(xs) - 1):
        a, b = mouths[0][i:i + 2]
        d, e = mouths[1][i:i + 2]
        along = previous + np.linalg.norm(b - a) / 9
        m.flat_quad(heart, (a, b, e, d), ((previous, 0), (along, 0), (along, zs[i + 1] / 5), (previous, zs[i] / 5)))
        previous = along
    for sign in (-1, 1):
        side = sign * r
        side_angle = np.arccos(half / radius)
        foot = [c + radius * (side * cos(a) + f * sin(a)) for a in np.linspace(-side_angle, side_angle, 13)]
        for i, (a, b) in enumerate(zip(foot[:-1], foot[1:])):
            if sign < 0:
                a, b = b, a
            u = i * 0.5
            m.flat_quad(bark, (a - 12 * Y, a + 31 * Y, b + 31 * Y, b - 12 * Y),
                        ((u, -1), (u, 2.6), (u + 0.5, 2.6), (u + 0.5, -1)))
        # Fungal shelves climb the outer bark above the mouth on the morning side.
        for k in range(7):
            x = sign * (15.5 + 2.5 * sin(k * 1.4))
            y = 19 + 3.2 * k
            z = (radius ** 2 - x ** 2) ** 0.5
            shelf = c + x * r - f * (z + 0.7 - 0.28 * max(y - 30, 0)) + y * Y
            span = 2.5 + cos(k * 2.8)
            turned(m, 'Rings', shelf, Y, ((-1.6, 0.8), (-0.55, span), (0, span * 0.93), (0.25, 1.2)),
                   9, cap='Rings', tint=(1, 0.73, 0.47), tile=5)
        for distance in (-19, 0, 19):
            arm = c + f * distance + side * 19 + Y * 7.8
            beam(m, arm - side * 2.2, arm + side * 2, 0.26)
            glass = arm - side * 2.1 - Y
            lantern(m, glass, 0.88)
            if sign == (1 if distance == 0 else -1):
                lamplight(ctx, glass - side * 1.25, 7.5, 15)
        for angle in (-0.84, -0.37, 0.2, 0.65):
            direction = side * cos(angle) + f * sin(angle)
            start = c + direction * radius * 0.85 + Y * 14
            toe = c + direction * radius * 1.65
            end = site(ctx, toe[0], toe[2]) - 3 * Y
            axis = end - start
            turned(m, 'Bark', start, axis / np.linalg.norm(axis), ((0, 8), (np.linalg.norm(axis), 2)),
                   8, tile=8, flute=0.12)
    # Flared collar overlaps every chord of the outer drum before the tall taper.
    turned(m, 'Bark', c, Y, ((28, radius * 1.018), (37, radius * 0.91), (height * 0.44, radius * 0.62),
                             (height * 0.8, radius * 0.34), (height * 0.94, 1)), 32, tile=18)
    crown(m, c, height, radius * 1.93, c[0], old=True)
    reserve(ctx, c, radius * 1.6)
    sound(ctx, c, 'woods', 0.56, 49)
    ctx.details.append(m)


def mushrooms(m: MeshData, p, h: float) -> None:
    """Scarlet fly agarics with cream gills and raised flecks."""
    for k in range(3):
        base = p + (X * cos(k * 2.3) + Z * sin(k * 2.3)) * h * 0.61
        size = h * (1 - 0.19 * k)
        turned(m, 'Enamel', base, Y, ((-size, size * 0.23), (size * 0.74, size * 0.14)), 6, tint=(1, 0.85, 0.63))
        turned(m, 'Enamel', base, Y, ((size * 0.63, size * 0.63), (size * 0.86, size * 0.51),
                                     (size, size * 0.24)), 7, cap='Enamel', tint=(1, 0.047, 0.025))
        top = base + Y * size
        for i in range(4):
            dot = top + size * (X * cos(i * 1.57) * 0.36 + Z * sin(i * 1.57) * 0.36 - Y * 0.093)
            turned(m, 'Enamel', dot, Y, ((-0.04 * size, size * 0.117), (size * 0.06, size * 0.04)), 4, cap='Enamel')


def slalom(ctx) -> None:
    """An oblique, rounded root on alternating sides, with the wall following the exposed toe.
    The innermost face is 4.5 game metres off centre; the AI line stays inside 2.6 m.
    """
    s = ctx.world.main.spline
    m = MeshData('GroveButtresses', [])
    wall = MeshData('RootWalls', ['COL'])
    for point, side in (((327, -261), -1), ((271, -172), 1), ((308, -92), -1), ((399, -114), 1), ((462, -74), -1)):
        d = s.nearest(np.array(point))[0][0]
        c, out = s.point(d), s.right(d) * side
        p = c + out * 29
        reserve(ctx, p, 16)
        turned(m, 'Bark', p, Y, ((-8, 10), (6, 9), (24, 6), (78, 4), (105, 2)), 12, flute=0.08, tile=10)
        crown(m, p, 122, 24, p[0], old=True)
        for lateral in (-1, 1):
            end = p + out * 10 + s.tangent(d) * lateral * 23
            log(m, p + Y * 13, site(ctx, end[0], end[2]) - Y * 3, 4, cap='Bark')
        previous = None
        for off, lat in ((-23, 21), (-14, 14), (-6, 10), (1, 9), (7, 10.5), (16, 16), (20, 21)):
            t = d + off
            q = s.point(t) + side * s.right(t) * lat
            vec = side * s.right(t)
            edges = [q + vec * x + Y * y for x, y in ((0, -2), (0.4, 2), (2, 3.8), (6, 4.7), (15, 2), (18, -5))]
            if previous is not None:
                a, old = previous
                for i in range(len(edges) - 1):
                    face = (old[i], edges[i], edges[i + 1], old[i + 1])
                    m.flat_quad(m.slot('FR_Bark'), face if side > 0 else face[::-1],
                                ((0, 0), (0, 1), (0.7, 1), (0.7, 0)))
                face = (a - Y * 2, a + Y * 4, q + Y * 4, q - Y * 2)
                for order in (face, face[::-1]):
                    wall.flat_quad(0, order, ((0, 0),) * 4)
            previous = q, edges
        mushrooms(m, c + out * 13 + Y * 4.3, 2.5)
    ctx.walls.append(wall)
    ctx.details.append(m)


def oak(ctx) -> None:
    """A low oak limb hangs over the ridge. Its last acorn swings into the right lane."""
    m = MeshData('CrownOak', [])
    c, right, fwd = frame(ctx.world.main, (88, 415))
    root = c + 26 * right
    root[1] = site(ctx, root[0], root[2])[1]
    reserve(ctx, root, 16)
    pivot = c + 10 * right + 19 * Y
    elbow = root + 15 * Y - 6 * right
    log(m, root - 9 * Y, elbow, 6, 12, cap='Bark')
    log(m, elbow, pivot, 2.5, 9, cap='Bark')
    for k in range(7):
        a = k * 2.4
        tip = elbow + 19 * (X * cos(a) + Z * sin(a)) + Y * (12 + k * 2.8)
        log(m, elbow, tip, 2.25, cap='Bark')
        turned(m, 'Canopy', tip, Y, ((-6, 5), (0, 16), (8, 14), (15, 5)), 10,
               cap='Canopy', flute=0.21, phase=a, tile=17)
    ctx.details.append(m)
    nut = MeshData('Acorn', [])
    turned(nut, 'Rings', np.zeros(3), Y, ((-3.1, 0.1), (-2.5, 1.15), (-1.6, 2.25),
                                         (0, 2.6), (1.7, 2.49)), 12, tile=12)
    turned(nut, 'Heartwood', np.zeros(3), Y, ((1.1, 2.79), (1.6, 3.04), (2.43, 2.58), (3.1, 0.35)),
           12, cap='Heartwood', tile=4)
    for k in range(12):
        direction = X * sin(k * pi / 6) + Z * cos(k * pi / 6)
        log(nut, 1.48 * Y + direction * 2.93, 2.36 * Y + direction * 2.45, 0.23, 5, 'Wood', 'Wood')
    stalk = MeshData('AcornStem', [])
    log(stalk, -13.1 * Y, 0.6 * Y, 0.35, 7, 'Bark', 'Bark')
    ctx.models['fr_movers'].extend((nut, stalk))
    yaw = atan2(fwd[0], fwd[2]) / 2
    for part in (nut, stalk):
        keys = []
        for k in range(64):
            roll = 0.225 * sin(tau * k / 64)
            centre = pivot if part is stalk else pivot + 15.8 * (right * sin(roll) - Y * cos(roll))

            u, v = cos(roll / 2), sin(roll / 2)
            keys.append([3.6 * k / 64, *centre, sin(yaw) * v, sin(yaw) * u, cos(yaw) * v, cos(yaw) * u])
        mover = {'name': part.name, 'model': 'fr_movers', 'object': part.name, 'period': 3.6, 'keys': keys}
        if part is nut:
            mover.update(hazard='Touch', aiAvoids=True, collider=[4.7, 5.1, 4.7],
                         sound='fr_creak.ogg', soundRange=[5, 41])
        ctx.layout['movers'].append(mover)


def fronds(m: MeshData, base, size: float) -> None:
    """Two ranks of folded leaves, lime tips above a darker fan."""
    green = m.slot('FR_Enamel')
    for i in range(10):
        direction = X * cos(i * 2.4 + base[0]) + Z * sin(i * 2.4 + base[0])
        across = np.cross(direction, Y)
        p = base - Y * 0.19
        centre = p + size * (direction * 0.52 + Y * (0.46 + i * 0.054))
        tip = centre + size * (direction * 0.45 + Y * (-0.25 + i * 0.041))
        for sign in (-1, 1):
            fold = centre - size * 0.092 * Y + sign * size * 0.15 * across
            face = (centre, p, fold, tip)
            colour = (0.14 + 0.032 * i, 0.47 + i * 0.054, 0.095)
            m.flat_quad(green, face if sign > 0 else face[::-1], ((0, 0),) * 4, colour)


def _meadow(ctx) -> None:
    """Pass the old-growth trunk on the road, or cross the moss behind it."""
    m = MeshData('MeadowTrees', [])
    wall = MeshData('MeadowTrunk', ['COL'])
    s = ctx.world.main.spline
    p = s.point(1550) - s.right(1550) * 25
    foot = site(ctx, p[0], p[2])
    reserve(ctx, foot, 13)
    # Use the same octagonal lower trunk for the barrier and the visible bark.
    turned(m, 'Bark', foot, Y, ((-4, 5), (10, 5), (48, 3.6), (83, 0.8)), 8, tile=10)
    rim = [foot + 5 * (X * cos(k * tau / 8) - Z * sin(k * tau / 8)) for k in range(8)]
    for k, q in enumerate(rim):
        prev = rim[k - 1]
        wall.flat_quad(0, (prev - 4 * Y, q - 4 * Y, q + 10 * Y, prev + 10 * Y), ((0, 0),) * 4)
    crown(m, foot, 94, 24, 1.7, old=True)
    ctx.walls.append(wall)
    for d, side in ((1465, -1), (1490, 1), (1550, 1), (1580, -1), (1625, 1)):
        p = s.point(d) + s.right(d) * side * 57
        root = site(ctx, p[0], p[2])
        reserve(ctx, root, 13)
        turned(m, 'Bark', root, Y, ((-8, 7), (7, 5), (69, 1.2)), 8, flute=0.15, tile=10)
        crown(m, root, 79, 26, d)
        patch = root - s.right(d) * side * 7
        mushrooms(m, site(ctx, patch[0], patch[2]), 3.4)
    ctx.details.append(m)


def _brook_cover(ctx) -> None:
    """A redwood and its mossy outcrop hide the water until the track bends behind them."""
    m = MeshData('SpringRedwood', [])
    foot = site(ctx, 151, 299)
    reserve(ctx, foot, 19)
    turned(m, 'Bark', foot, Y, ((-6, 8.5), (6, 8.5), (29, 6), (93, 1.7)), 11, tile=9)
    crown(m, foot, 107, 24, 0.6, old=True)
    for x, z, radius in ((161, 300, 4.8), (169, 310, 5.8), (154, 315, 7.8)):
        p = site(ctx, x, z)
        stone(m, p, radius, radius * 1.63)
        reserve(ctx, p, radius + 2)
    mushrooms(m, site(ctx, 165, 303), 2.1)
    sound(ctx, foot, 'brook', 0.42, 37)
    ctx.details.append(m)


def woodland(ctx) -> None:
    """Model the first ranks. Beyond them use single cards, never a cross of two treetops.
    Keep the widest silhouette clear of every lane, including the open reach of the ford.
    """
    world, rng = ctx.world, ctx.rng
    chunks = {}
    occupied = ctx.props.occupied
    for road in world.roads:
        s = road.spline
        ds = np.arange(0, s.length, 9.5)
        ds += rng.uniform(-3, 3, len(ds))
        sides = rng.choice((-1, 1), len(ds))
        offsets = road.barrier_at(ds) + rng.uniform(5, 33, len(ds))
        pts = s.point(ds) + s.right(ds) * (sides * offsets)[:, None]
        xz = pts[:, [0, 2]]
        clearance = np.minimum(world.bound_clearance(xz), world.water_distance(xz))
        pts[:, 1] = ctx.terrain.surface(xz)
        for i, (p, space) in enumerate(zip(pts, clearance)):
            x, _, z = p
            if space < 4.5 or any((x - a) ** 2 + (z - b) ** 2 < (r + 4.5) ** 2 for a, b, r in occupied):
                continue
            key = int((x + 620) // 165), int((z + 535) // 165)
            if key not in chunks:
                chunks[key] = MeshData(f'Redwoods{key[0]}_{key[1]}', [])
            m = chunks[key]
            if i % 4 == 1:
                radius = min(space * 0.8, rng.uniform(3, 9))
                stone(m, p, radius, radius * rng.uniform(0.61, 1.5))
                reserve(ctx, p, radius)
            else:
                height = rng.uniform(42, 87) if z < 320 else rng.uniform(34, 59)
                radius = min(height * rng.uniform(0.044, 0.083), space * 0.58)
                turned(m, 'Bark', p, Y, ((-radius * 1.7, radius * 1.45), (radius * 1.8, radius),
                                         (height * 0.66, radius * 0.56), (height * 0.88, 0.45)),
                       7, flute=0.12, phase=x, tile=12)
                crown(m, p, height, height * rng.uniform(0.14, 0.25), x)
                if i % 3:
                    start = p + Y * height * 0.36
                    tip = start + (X * cos(x) + Z * sin(x)) * height * 0.21 + Y * height * 0.06
                    log(m, start, tip, radius * 0.31, n=6, cap='Bark')
                    turned(m, 'Canopy', tip, Y, ((-1, 1), (2, height * 0.13), (height * 0.15, 0.08)),
                           6, flute=0.23, phase=x, tile=14)
                reserve(ctx, p, radius * 1.7)
    ctx.details.extend(chunks.values())
    # Low-growing 3D clusters in the narrow verge between the fence and the first trunks.
    verge = MeshData('Undergrowth', [])
    s = world.main.spline
    ds = np.arange(38, s.length, 14)
    pts = s.point(ds) + s.right(ds) * ((world.main.barrier_at(ds) + 4.6) * rng.choice((-1, 1), len(ds)))[:, None]
    xz = pts[:, [0, 2]]
    pts[:, 1] = ctx.terrain.surface(xz)
    for p, clear in zip(pts, np.minimum(world.bound_clearance(xz), world.water_distance(xz))):
        if clear > 3.8 and all((p[0] - x) ** 2 + (p[2] - z) ** 2 > (r + 2) ** 2 for x, z, r in occupied):
            if rng.random() < 0.18:
                mushrooms(verge, p, rng.uniform(1.7, 2.9))
            else:
                fronds(verge, p, rng.uniform(1.9, 3.6))
    ctx.details.append(verge)
    pts = rng.uniform((-597, -514), (570, 525), (11500, 2))
    material = rng.choice(('Sequoias', 'Snag', 'Fern'), len(pts), p=(0.67, 0.08, 0.25))
    tree = material == 'Sequoias'
    fern = material == 'Fern'
    heights = np.where(tree, rng.uniform(42, 86, len(pts)), np.where(fern, 4.2, 20.0))
    widths = heights * np.where(tree, 0.19, 0.63)
    d, near = world.main.spline.nearest(pts)
    bearing = pts - world.main.spline.point(d)[:, [0, 2]]
    yaw = np.arctan2(bearing[:, 0], bearing[:, 1]) + rng.uniform(-0.54, 0.54, len(pts))
    base = ctx.terrain.surface(pts) - heights * 0.023
    valid = (world.bound_clearance(pts) > widths + np.where(fern, 12, 30)) & (world.water_distance(pts) > widths + 2)
    valid &= (near < 85) | ~fern
    for a, b, radius in occupied:
        if radius >= 10:
            valid &= (pts[:, 0] - a) ** 2 + (pts[:, 1] - b) ** 2 > (radius + widths) ** 2
    for i in np.flatnonzero(valid):
        x, z = pts[i]
        mesh = ctx.foliage.mesh('Forest', x, z)
        j = i % 3
        uv = (j / 3, (j + 1) / 3) if tree[i] else (0, 1)
        tint = rng.uniform(0.68, 0.98)
        mesh.card(mesh.slot('FR_' + material[i]), (x, base[i], z), widths[i], heights[i], yaw[i], uv,
                  (tint * 0.91, tint, tint * 0.96))


def grove(ctx) -> None:
    hollow(ctx, (225, -380), 31, 159)
    hollow(ctx, (419, 35), 37, 196)
    slalom(ctx)
    oak(ctx)
    _meadow(ctx)
    _brook_cover(ctx)
    woodland(ctx)
