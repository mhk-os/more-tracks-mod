# myoo-ignore: comments-in-file-header
"""The cut edges of the cake roads, candle arch, slide, giant tier cakes and sweet orchards."""
from math import atan2, cos, degrees, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from ..roads import samples
from .cakelandia_sweets import (BERRY, COCOA, CREAM, GRAPE, HONEY, JAM, MINT, PALETTE, PINK, X, Y, Z,
                                bean, cake, candle, cupcake, ginger, pipe, pop, ring_bun, stick, strawberry, unit)


# Distance in game metres, then side of the turn (-1 left, +1 right).
BENDS = ((98, -1), (172, 1), (309, -1), (492, -1), (722, 1), (765, -1),
         (981, -1), (1054, 1), (1170, -1), (1423, -1), (1516, 1), (1590, -1), (1774, 1), (1872, -1))


def layers(ctx) -> None:
    """The skirt is a cutaway, not a retaining wall: cream and jam seams with piped drips over the top edge."""
    road = ctx.world.main
    ds = samples(road)
    zones = road.zone((ds[:-1] + ds[1:]) / 2)
    bars = road.barrier_at(ds)
    spline = road.spline
    chunks = {}
    for side in (-1, 1):
        edge = spline.point(ds) + spline.right(ds) * (side * (bars + 0.32))[:, None]
        for k, zone in enumerate(zones):
            if zone not in ctx.world.track.stilt_zones:
                continue
            chunk = int(ds[k] // 180)
            if chunk not in chunks:
                chunks[chunk] = MeshData(f"Torte{chunk}", ["CK_Crumb", "CK_Sugar"])
            m = chunks[chunk]
            # Keep two long curves of glaze along the rim, interrupted by longer drops of icing.
            rows = []
            for i in (k, k + 1):
                d = ds[i]
                drip = (0.5 + 0.5 * sin(d * 0.42)) ** 2 * (2.9 + 1.4 * cos(d / 9))
                outward = side * spline.right(d)
                rows.append([edge[i] + outward * offset - Y * depth for offset, depth in (
                    (-0.2, 0.05), (0.34, 0.52), (0.26, 2.7 + drip), (0, 3.2 + drip),
                    (0, 9.2), (0, 10.1), (0, 12.6), (0, 21), (0, 24), (0, 68))])
            colour = PINK if zone in ("glaze", "frost") else CREAM
            for j, tint in enumerate((colour, colour, colour, None, JAM, CREAM, None, PINK, None)):
                p, q = rows if side > 0 else rows[::-1]
                verts = (p[j], q[j], q[j + 1], p[j + 1])
                width = np.linalg.norm(q[j] - p[j]) / 7
                uv = ((0, 0), (width, 0), (width, (q[j][1] - q[j + 1][1]) / 7), (0, (p[j][1] - p[j + 1][1]) / 7))
                m.flat_quad(int(tint is not None), verts, uv, tint or (1, 1, 1))
            if zone != "steps":
                # A second curtain of icing drips down the kart-facing side of the cake rim.
                # Run it over the lip of the guardrail so it reads even from the far side of the bend.
                high = 1.74 if zone in ("tiers", "frost") else 1.61
                ends = []
                for i in (k, k + 1):
                    inward = -side * spline.right(ds[i])
                    rim = edge[i] + 1.14 * inward
                    dip = 0.57 + 0.4 * cos(0.65 * ds[i]) + 0.13 * cos(ds[i] / 3)
                    ends.append((rim + Y * dip, rim + Y * high, rim - inward * 1.31 + Y * high))
                a, b = ends if side > 0 else ends[::-1]
                for i in range(2):
                    m.flat_quad(1, (a[i], b[i], b[i + 1], a[i + 1]), ((0, 0),) * 4, colour)
    ctx.details.extend(chunks.values())


def birthday(ctx) -> None:
    """Finish between candles under a name plaque. The plate rolls away below the first bend."""
    m = MeshData("Birthday", [])
    road = ctx.world.main
    s = road.spline
    c, r, f = s.point(0), s.right(0), s.tangent(0)
    for side in (-1, 1):
        q = c + side * r * (road.barrier_at(0) + 2.4)
        stick(m, q - 66 * Y, q, 3.2, JAM, 10)
        candle(m, q, 21, 2.7)
        for k, d in enumerate((32, 57, 91)):
            p = s.point(d) + s.right(d) * side * (road.barrier_at(d) + 4.1)
            stick(m, p - Y * 66, p, 3.6, PINK, 9, top=4.2)
            if k == 1:
                ginger(m, p, unit(-side * r - f * 0.88), 15, MINT if side < 0 else GRAPE)
            else:
                candle(m, p, 11 + 3 * k, 1.7)
    # The arch sits on the checker bar but leaves the checker visible from the grid.
    pipe(m, [c + r * (17 * cos(a)) + Y * (10 + 9 * sin(a)) for a in np.linspace(0, pi, 21)], f, 1.42, CREAM)
    sign = c + Y * 14.76
    m.box(m.slot("CK_Biscuit"), sign, r * 16.7, Y * 4.36, f * 1.12, uv_scale=9)
    for side in (-1, 1):
        p = sign - side * f * 1.15
        w = r * 16.5 * side
        h = Y * 4.18
        m.flat_quad(m.slot("CK_Title"), (p - w - h, p - w + h, p + w + h, p + w - h), ((0, 0), (0, 1), (1, 1), (1, 0)))
    for k in range(-5, 6):
        bean(m, sign + r * k * 2.9 + Y * 4.4, (0.85, 0.86), PALETTE[k % 5], 7, "Lamp")
    ctx.details.append(m)
    # Plate and tower rise from the same cutaway as the circuit but stay below the driving surface.
    for name, x, z, radius, height, colours in (("BirthdayCake", 98, -294, 104, 82, (PINK, MINT, CREAM)),
                                               ("StrawberryStack", -325, -354, 58, 60, (MINT, PINK, CREAM)),
                                               ("Shortcake", -167, -298, 31, 78, (PINK, CREAM))):
        m = MeshData(name, [])
        base = np.array([x, 7., z])
        stick(m, base, base + Y * (height - 13), radius * 0.77, GRAPE, 32, top=radius * 1.08)
        stick(m, base + (height - 14) * Y, base + (height - 11) * Y, radius * 1.14, MINT, 44)
        p = np.array([x, height - 19., z])
        for i, colour in enumerate(colours):
            h = 16 if not i else radius * (0.39 if name == "BirthdayCake" else 0.65)
            cake(m, p, radius, h, colour)
            p += Y * h * 1.06
            radius *= 0.61
        if name == "BirthdayCake":
            for j in range(7):
                a = tau * j / 7
                candle(m, p + radius * (X * cos(a) + Z * sin(a)), 23 + 5 * (j % 2), 3.1)
        strawberry(m, p, radius * (0.71 if name == "BirthdayCake" else 1.52))
        ctx.details.append(m)
        ctx.props.occupied.append((x, z, {"BirthdayCake": 130, "StrawberryStack": 69, "Shortcake": 37}[name]))


def pad(ctx, m, d, offset, width=8) -> None:
    """Inlaid mint-green acceleration lane, with chevrons bent to the road slope."""
    s = ctx.world.main.spline
    centre = s.point(d) + offset * s.right(d)
    f = s.tangent(d)
    ctx.layout.setdefault("zones", []).append({"kind": "Boost", "centre": (centre + Y * 1.45).tolist(),
        "size": [width, 3.4, 10], "yaw": degrees(atan2(f[0], f[2]))})

    def point(u, v, h):
        return s.point(d + v) + (offset + u * width) * s.right(d + v) + Y * h

    lamp = m.slot("CK_Lamp")
    for v in range(-6, 6, 2):
        m.flat_quad(lamp, [point(x, v + z, 0.084) for x, z in ((-0.5, 0), (-0.5, 2), (0.5, 2), (0.5, 0))],
                    ((0, 0),) * 4, (0.017, 0.41, 0.36))
    for v in (-4.2, -0.75, 2.7):
        for side in (-1, 1):
            left, right = (-0.43, 0) if side < 0 else (0, 0.43)
            m.flat_quad(lamp, [point(x, v + z - 4.4 * abs(x), 0.125) for x, z in
                               ((left, 0.28), (left, 1.92), (right, 1.92), (right, 0.28))], ((0, 0),) * 4, CREAM)


def chute(ctx) -> None:
    road = ctx.world.main
    s = road.spline
    arch = MeshData("WaferLeap", [])
    d = ctx.world.jumps[0].centre
    # Build a candy cradle under each wafer, with no struts in the air or in the gap.
    for offset in (-33, 33):
        p = s.point(d + offset)
        for side in (-1, 1):
            q = p + side * s.right(d) * 13
            stick(arch, q - Y * 40, q - Y, 3.5, CREAM, 9, "Stripe")
            q = p + side * s.right(d) * (road.barrier_at(d + offset) + 3)
            stick(arch, q - Y * 40, q + Y * 12, 2.5, HONEY, 9)
            ring_bun(arch, q + Y * 16, 5.2, -s.tangent(d), PINK if offset < 0 else MINT)
    for offset in (-13, 13):
        for side in (-1, 1):
            q = s.point(d + offset) + s.right(d) * (side * (road.barrier_at(d + offset) + 1.6))
            stick(arch, q - 41 * Y, q, 1.8, BERRY, 7)
            stick(arch, q - Y, q + Y * 5, 0.74, CREAM)
            bean(arch, q + Y * 5, (1.42, 1.42), HONEY if offset < 0 else MINT, mat="Lamp")
    pad(ctx, arch, d - 99, -7, 10)
    ctx.details.append(arch)
    hooks = MeshData("CandyCaneSlide", [])
    for k, d in enumerate(np.linspace(2816, 2994, 14)):
        side = 1 if k % 2 else -1
        p = s.point(d)
        out = s.right(d) * side
        base = p + out * (road.barrier_at(d) + 3.5)
        curve = [base - Y * 9, base + Y * 16]
        curve.extend(base + out * 8 * (cos(a) - 1) + Y * (16 + 8 * sin(a)) for a in np.linspace(0, pi, 13)[1:])
        pipe(hooks, curve, s.tangent(d), 2.34, (1, 1, 1), "Stripe", 9)
        bean(hooks, curve[-1], (2.5, 2.6), PALETTE[k % 5], mat="Lamp")
    ctx.details.append(hooks)


def directions(ctx) -> None:
    """Jam-backed chevrons on the outside of fast turns, on candy sticks above the guardrail."""
    road = ctx.world.main
    s = road.spline
    m = MeshData("JellyArrows", [])
    for metres, turn in BENDS:
        for delta in (-10, 4):
            d = metres * 2 + delta
            reach = max(road.barrier_at(d), road.bound_at(d))
            p = s.point(d) - turn * s.right(d) * (reach + 2.8)
            f = unit(-s.tangent(d) + 0.66 * turn * s.right(d))
            right = np.cross(f, Y)
            stick(m, p - Y * 66, p + 6 * Y, 0.66, CREAM, 6)
            c = p + 6 * Y
            stick(m, c - f * 0.6, c + f * 0.6, 3.65, JAM, 10)
            pipe(m, [c + f * 0.73 + right * turn * x + Y * y for x, y in ((-1.09, 2.1), (1.38, 0), (-1.09, -2.1))],
                 f, 0.71, HONEY, "Lamp")
    for d, offset in ((410, -5.2), (935, 6), (2222, -5.4), (2910, 5.2), (3232, 5.5), (3688, -5)):
        pad(ctx, m, d, offset)
    ctx.details.append(m)


def candy_country(ctx) -> None:
    """Real lollipop palisades on the tiers. Further back, scatter individual soft-serve trees in groves."""
    road = ctx.world.main
    s = road.spline
    rng = ctx.rng
    for a, b in ((120, 400), (438, 607), (866, 1128), (2004, 2340), (2430, 2512),
                 (2678, 2788), (3010, 3182), (3230, 3410), (3440, 3740), (3770, 3830)):
        m = MeshData(f"Bonbons{a}", [])
        for k, d in enumerate(np.arange(a, b, 13)):
            for side in (-1, 1):
                if (side > 0 and k % 3 == 2) or (side < 0 and k % 3 == 0):
                    continue
                if any(abs(d - 2 * turn) < 14 for turn, _ in BENDS):
                    continue
                q = s.point(d) + s.right(d) * side * (road.barrier_at(d) + 1.78)
                if ctx.world.clearance(q[None, [0, 2]])[0] < 1:
                    continue
                face = unit(-s.right(d) * side - s.tangent(d) * 0.67)
                if road.zone(d).item() in ctx.world.track.stilt_zones:
                    stick(m, q - Y * 8 - 2.4 * s.right(d) * side, q, 1.68, CREAM, 5)
                else:
                    q[1] = ctx.terrain.surface(q[[0, 2]])[0]
                pop(m, q, face, rng.uniform(10, 17), PALETTE[(k + side) % 5])
        ctx.details.append(m)

    # Keep an apron around the occupied footprints, the gingerbread house and the bakery's roof.
    candidates = rng.uniform((-680, -553), (765, 619), (4400, 2))
    clear = ctx.world.clearance(candidates)
    wet = ctx.world.water_distance(candidates)
    ok = (clear > 21) & (wet > 18) & (ctx.world.bound_clearance(candidates) > 14)
    for x, z, radius in ctx.props.occupied:
        ok &= np.hypot(candidates[:, 0] - x, candidates[:, 1] - z) > radius + 12
    trees = candidates[ok & (clear > 52)]
    tree_heights = ctx.terrain.surface(trees)
    for (x, z), y in zip(trees, tree_heights):
        h = rng.uniform(17, 44)
        face = atan2(x - 40, z) + rng.uniform(-0.74, 0.74)
        m = ctx.foliage.mesh("Sundaes", x, z)
        m.card(m.slot("CK_Sweet"), (x, y - 0.6, z), 0.5 * h, h, face, col=(1, rng.uniform(0.75, 1), rng.uniform(0.7, 1)))
    groves = {}
    for x, z in candidates[ok & (clear < 52)][:190]:
        if any(np.hypot(x - u, z - v) < radius + 10 for u, v, radius in ctx.props.occupied):
            continue
        p = np.array([x, ctx.terrain.surface(np.array([x, z]))[0], z])
        area = (int(x // 240), int(z // 240))
        if area not in groves:
            groves[area] = MeshData(f"Patisserie{area[0]}_{area[1]}", [])
        m = groves[area]
        col = PALETTE[rng.integers(5)]
        if rng.random() < 0.5:
            cupcake(m, p - Y, rng.uniform(14, 23), col)
        else:
            pop(m, p, s.right(s.nearest(p[[0, 2]])[0][0]), rng.uniform(22, 39), col)
        ctx.props.occupied.append((x, z, 10))
    ctx.details.extend(groves.values())
