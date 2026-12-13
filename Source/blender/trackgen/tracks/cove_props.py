# myoo-ignore: comments-in-file-header
"""Where the Coconut Cove props and foliage go: the lighthouse, the beach life, palms, the giant trees with their
roots across the jungle path, the treehouses by the treetop walkways, the village round its campfire, the rainforest,
the waterfall and the ground cover. Offsets beside the roads are times Track.size like the props."""
import numpy as np

from ..meshdata import MeshData
from ..props import along_x

JUNGLE_ASPECT = 3.28
SHADE = {"cc_lighthouse": 0.42, "cc_hut": 0.42, "cc_tikibar": 0.4, "cc_palm": 0.33, "tree_round": 0.33, "bush": 0.3,
         "cc_umbrella": 0.18, "cc_boat": 0.18, "tires": 0.18}


def place_all(ctx, lighthouse: tuple, falls: tuple, campfire: tuple) -> None:
    ctx.shade.update(SHADE)
    p = ctx.props
    p.blocked = lambda x, z, r: uneven(ctx.terrain, x, z, r) > 1.2 * ctx.world.track.size
    p.place("cc_lighthouse", "Lighthouse", lighthouse[0], lighthouse[1], p.face_road(*lighthouse), 1.3, 1.0)
    _fishery(ctx)
    _lagoon_landing(ctx)
    _fallen_log(ctx)
    waterfall(ctx, falls)
    _fishing_lamps(ctx)
    # The huts hide the timber from the approach but leave the grassy turn-in clear.
    for x, z in ((-407, 158), (-385, 152), (-399, 179), (256, 131), (269, 125), (268, 62), (285, 56)):
        p.place("cc_hut", "Canopy Ramp", x, z, p.face_road(x, z), 1.26)
    _rainforest(ctx, campfire)
    village(ctx, campfire)
    beach_buildings(ctx)
    beach_life(ctx)
    boats(ctx)
    corners(ctx)
    palms(ctx)
    jungle(ctx)
    beach_grass(ctx)
    ground_cover(ctx)
    jungle_walls(ctx)


def _fish_sign(mesh: MeshData, at: np.ndarray, axis: np.ndarray) -> None:
    """A flat painted snapper with a forked tail on a drying rack or jetty post."""
    up = np.array([0, np.linalg.norm(axis), 0])
    slot = mesh.slot("CC_FloatPaint")
    coral, cream, ink = (1, 0.045, 0.012), (1, 0.95, 0.58), (0.01, 0.03, 0.09)
    face = np.cross(axis, up)
    face /= np.linalg.norm(face)
    for outline, colour, layer in (
        (((-1, 0), (-0.2, 0.52), (0.7, 0), (-0.2, -0.52)), coral, 0),
        (((0.54, 0), (1.18, 0.48), (1, 0), (1.18, -0.48)), coral, 0),
        (((-0.8, -0.13), (0.46, -0.13), (0.13, -0.32), (-0.2, -0.52)), cream, 1),
        (((-0.69, 0.09), (-0.54, 0.24), (-0.39, 0.09), (-0.54, -0.06)), cream, 1),
        (((-0.63, 0.1), (-0.55, 0.18), (-0.47, 0.1), (-0.55, 0.02)), ink, 2),
    ):
        for sign in (-1, 1):
            points = [at + axis * x + up * y + face * sign * layer * 0.035 for x, y in outline]
            mesh.flat_quad(slot, points if sign < 0 else points[::-1], outline, colour)


def _lagoon_landing(ctx) -> None:
    """Stilt huts between the lagoon lanes, with a timber landing going down to the ford."""
    mesh = MeshData("FishLanding", ["CC_Wood", "CC_Planks"])
    walls = MeshData("COL_FishLanding", ["COL"])
    east, up, north = np.eye(3)
    # At both bends the first glimpse of the ford is between a pair of net sheds and a palm.
    for x, z, yaw in ((-374, -194, 150), (-385, -197, 200), (-398, -352, -40), (-386, -350, 15), (-381, -333, 35)):
        ctx.props.place("cc_hut", "Net Sheds", x, z, yaw, 1.22, force=True)
    for x, z in ((-365, -192), (-383, -208), (-391, -341), (-374, -345)):
        ctx.props.place("cc_palm", "Net Sheds", x, z, 135, 1.04, force=True)
    for z in (-250, -302):
        deck = np.array([-462, 2.4, z])
        mesh.box(1, deck - up * 0.35, east * 17, up * 0.35, north * 6, uv_scale=4)
        # Karts in the shallows can now reach the timber fenders.
        walls.box(0, deck - up * 2, east * 17, up * 2, north * 6)
        for side in (-1, 1):
            mesh.box(0, deck + north * side * 5.7 - up * 1.15, east * 17, up * 0.5, north * 0.3, uv_scale=3)
            mesh.box(0, deck + east * side * 16.7 - up * 1.15, east * 0.3, up * 0.5, north * 5.4, uv_scale=3)
        for x in range(-16, 17, 8):
            for side in (-1, 1):
                q = deck + east * x + north * side * 5.5
                q[1] = ctx.terrain.surface(q[[0, 2]][None])[0] - 0.35
                h = deck[1] + (6 if x == 16 else 1.5) - q[1]
                mesh.box(0, q + up * h * 0.5, east * 0.3, up * h * 0.5, north * 0.3, uv_scale=2)
                if x == 16 and side < 0:
                    _fish_sign(mesh, q + up * h, north * 2.6)
        ctx.props.place("cc_hut", "Fish Landing", -469, z, 90, 1.12, y=deck[1], force=True)
        ctx.props.occupied.extend((x, z, 7) for x in range(-478, -445, 8))
    ctx.details.append(mesh)
    ctx.walls.append(walls)
    # On the long way round the lagoon, vary the height of the palm fringe and leave views of the landing.
    road = ctx.world.main
    a, b = road.spline.nearest(np.array([[-400, -168], [-500, -350]]))[0]
    for i, d in enumerate(np.arange(a, b, 13)):
        for side in (-1, 1):
            if side < 0 and i % 6 not in (0, 1):
                continue
            x, z = beside(road, d, side, 7.5 + 2.5 * (i % 3))
            ctx.props.place("cc_palm", "Lagoon Rim", x, z, i * 137.5, 0.9 + 0.08 * (i % 4))


def _fishing_lamps(ctx) -> None:
    """Glass floats on ropes under the hollow trunk and the basalt overhang, oil lamps on the pier heads."""
    east, up, north = np.eye(3)
    mesh = MeshData("FishingLamps", ["CC_Wood", "CC_Rope", "CC_Lantern", "CC_GlassLamp"])
    lights = ctx.layout.setdefault("bakedLights", [])

    def lamp(q, cool, length):
        if length:
            mesh.box(1, q + up * (length / 2), east * 0.09, up * (length / 2), north * 0.09)
        mesh.box(3 if cool else 2, q, east * 0.65, up * 0.82, north * 0.65, uv_scale=1.5)
        for side in (-1, 1):
            mesh.box(0, q + up * side * 0.9, east * 0.78, up * 0.12, north * 0.78)
        light = q - up * 1.25 if length else q + east
        lights.append({"pos": light.tolist(), "color": [0.26, 0.88, 1.0] if cool else [1.0, 0.51, 0.18],
                       "intensity": 4.2 if cool else 3.4, "range": 11 if length else 9})

    road = ctx.world.main
    s = road.spline
    a, b, _ = next(zone for zone in road.zones if zone[2] == "log")
    for d, side in ((a + 14, 1), (a + 40, -1), (b - 39, 1), (b - 12, -1)):
        lamp(s.point(d) + s.right(d) * side * 5 + up * 9.2, False, 5)
    for x in (-14, 10, 34):
        d = s.nearest(np.array([x, 292]))[0][0]
        lamp(s.point(d) + north * 5 + up * 8.6, True, 6)
    for z in (-250, -302):
        lamp(np.array([-446, 9.4, z + 5.5]), False, 0)
    # Warm lamps at the village doors, blue glass on the bridge. Leave both forks unmarked.
    a, b, _ = next(zone for zone in road.zones if zone[2] == "village")
    walk = ctx.world.road("Treetops")
    for route, distances in ((road, np.arange(a + 166, b - 80, 46)), (walk, np.arange(157, walk.spline.length - 120, 55))):
        for i, d in enumerate(distances):
            if route.zone(d).item() == "bridge":
                continue
            outward = route.spline.right(d) * (-1 if i % 2 else 1)
            elevated = route is walk
            q = route.spline.point(d) + outward * (route.barrier_at(d) + (0.53 if elevated else 2.5))
            x, z = q[[0, 2]]
            if not elevated:
                if ctx.world.clearance(q[[0, 2]])[0] < 1 or not ctx.props.free(x, z, 1):
                    continue
                q[1] = ctx.terrain.surface(q[[0, 2]][None])[0]
                ctx.props.occupied.append((x, z, 1))
            top = q + up * 8.5
            mesh.box(0, q + up * 3.9, east * 0.29, up * 4.55, north * 0.29, uv_scale=3)
            mesh.beam(0, top + outward * 0.5, top - outward * 3.5, 0.52, -0.3, 0.6, 2)
            lamp(top - outward * 2.7 - up * 2.2, elevated, 2.2)
    ctx.details.append(mesh)
    ctx.layout["lighting"] = {
        "minimum": 0.12, "sunShadowStrength": 0.78, "indirectIntensity": 0.9,
        "emitters": [
            {"label": "Fishing lamps", "objectPattern": "FishingLamps*", "materialPattern": "CC_Lantern*",
             "glowColor": [1.0, 0.57, 0.25], "glowBake": 3, "lights": "None"},
            {"label": "Sea glass", "objectPattern": "FishingLamps*", "materialPattern": "CC_GlassLamp*",
             "glowColor": [0.28, 0.92, 1.0], "glowBake": 3, "lights": "None"},
        ],
    }


def _fishery(ctx) -> None:
    """Hauled-out dinghies with nets hung to dry. Leave a line down the middle and passing room outside."""
    road = ctx.world.main
    s, g, p = road.spline, ctx.world.track.size, ctx.props
    a, b, _ = next(zone for zone in road.zones if zone[2] == "fishery")
    mesh = MeshData("FishingNets", [ctx.world.track.mat(k) for k in ("Wood", "Rope", "FloatPaint")])
    up = np.array([0.0, 1.0, 0.0])
    coral, cream, gold = (1, 0.055, 0.025), (1, 1, 0.86), (1, 0.56, 0.02)

    def cork(q, size, colour):
        first = len(mesh.v)
        mesh.box(2, q, east * size, up * 0.14 * g, north * size)
        mesh.col[first:] = [(*colour, 1.0)] * (len(mesh.v) - first)

    east, north = np.eye(3)[[0, 2]]
    for fraction, side in ((0.29, 1), (0.50, -1), (0.71, 1)):
        d = a + (b - a) * fraction
        across, along = s.right(d) * side, s.tangent(d)
        skew = 0.35 * side
        r = across * np.cos(skew) + along * np.sin(skew)
        t = along * np.cos(skew) - across * np.sin(skew)
        centre = s.point(d) + across * 6.55 * g
        p.place("cc_boat", "Net Drying", centre[0], centre[2], along_x(r), 1.95, force=True, y=centre[1] - 0.18)
        # The stakes sit inside the hull's collision footprint, on the far gunwale.
        base = centre + r * 1.25 * g
        for sign in (-1, 1):
            foot = base + t * sign * 2.0 * g
            mesh.box(0, foot + up * 2.5 * g, r * 0.12 * g, up * 2.55 * g, t * 0.12 * g, uv_scale=2 * g)
            if sign < 0:
                _fish_sign(mesh, foot + up * 5.75 * g, r * 1.25 * g)
            for i, colour in enumerate((coral, cream, coral)):
                q = foot + up * (4.6 + i * 0.28) * g
                cork(q, 0.22 * g, colour)
        # A sagging diamond mesh with a line of painted corks across the top.
        cords = [base + g * (t * x + up * (3.85 + 0.13 * x * x)) for x in np.linspace(-2, 2, 9)]
        for i, q in enumerate(cords):
            cork(q, 0.15 * g, gold if i % 2 else coral)
            if not i:
                continue
            mesh.beam(1, cords[i - 1], q, 0.08 * g, -0.24 * g, 0.24 * g, g, ends=False)
            for sign in (-1, 1):
                for row in range(3):
                    h = up * (0.2 + row * 0.48) * g
                    mesh.beam(1, cords[i - 1] - h - up * (0.24 + 0.24 * sign) * g,
                              q - h - up * (0.24 - 0.24 * sign) * g, 0.045 * g, 0, 0.045 * g, g, ends=False)
    ctx.details.append(mesh)


def _fronds(mesh: MeshData, base: np.ndarray, size: float) -> None:
    """Folded leaves spreading from the forks of the log and the cracks in the basalt."""
    up = np.array([0, size, 0])
    for i in range(7):
        a = i * 2.4 + base[0]
        out = np.array([np.sin(a), 0, np.cos(a)]) * size
        edge = np.cross(up, out) * 0.23 / size
        mid = base + 0.55 * out + up * (0.38 + 0.08 * (i % 3))
        tip = base + out * (0.9 + 0.1 * (i % 3)) + up * (0.24 * (i % 4) - 0.32)
        points = (base, mid + edge, tip, mid - edge)
        tint = (0.09 + 0.055 * (i % 3), 0.46 + 0.08 * (i % 4), 0.038)
        for quad in (points, (base, mid - edge, tip, mid + edge)):
            mesh.flat_quad(mesh.slot("CC_FloatPaint"), quad, ((0, 0), (0.5, 0.2), (1, 0), (0.5, 0.4)), tint)


def _cut_end(mesh: MeshData, inner: list, outer: list, forward: bool) -> None:
    """Alternating dark and light growth rings show the hollow at a distance."""
    for j in range(len(inner) - 1):
        previous = inner[j:j + 2]
        for fraction, brightness in ((0.36, 1), (0.47, 0.42), (0.78, 0.95), (1, 0.32)):
            pair = [inner[k] * (1 - fraction) + outer[k] * fraction for k in (j, j + 1)]
            quad = (*previous, *pair[::-1])
            mesh.flat_quad(1, quad if forward else quad[::-1], ((0, 0), (0, 0.5), (1, 0.5), (1, 0)), (brightness,) * 3)
            previous = pair


def _fallen_log(ctx) -> None:
    """Split trunk with a bark shell, a pale cut rim and a hollow that opens to the sky above the river."""
    road = ctx.world.main
    s = road.spline
    a, b, _ = next(zone for zone in road.zones if zone[2] == "log")
    mesh = MeshData("SplitTrunk", [ctx.world.track.mat(k) for k in ("Bark", "Heartwood")])
    up = np.array([0.0, 1.0, 0.0])
    radius = float(road.barrier_at(a))
    ds = np.linspace(a, b, 61)
    ctx.props.occupied.extend((x, z, radius + 3.5) for x, _, z in s.point(ds))

    def strip(last, row, slot, reverse, v):
        v0 = v - (ds[1] - a) / 10
        tint = (0.9, 0.74, 0.56) if slot else (0.72, 0.65, 0.58)
        for j in range(len(row) - 1):
            quad = (last[j], row[j], row[j + 1], last[j + 1])
            u = j * 0.35
            uv = ((u, v0), (u, v), (u + 0.35, v), (u + 0.35, v0))
            if reverse:
                quad, uv = quad[::-1], uv[::-1]
            mesh.flat_quad(slot, quad, uv, tint)

    for side in (-1, 1):
        previous = None
        for i, d in enumerate(ds):
            c, right = s.point(d), s.right(d) * side
            # The opening runs down to a low rail over the river. Jagged edges taper back into solid wood.
            split = np.clip((101 - abs(d - (a + b) / 2)) / 42, 0, 1)
            angle = np.pi / 2 - split * (1.51 + 0.17 * np.sin(i * 2.6 + side))
            inner, outer = [], []
            for j, theta in enumerate(np.linspace(-0.25, angle, 10)):
                radial = right * np.cos(theta) + up * np.sin(theta)
                q = c + 4.5 * up + radius * radial
                thickness = 2.75 + 0.4 * np.sin(j * 2.2 + d * 0.1) + 0.3 * np.cos(d * 0.23)
                inner.append(q)
                outer.append(q + radial * thickness)
            # Continue the flanks to below the deck, flush with the solid side walls.
            inner.insert(0, c + right * radius - up)
            outer.insert(0, c + right * (radius + 2.3) - up * 2.5)
            if previous:
                strip(previous[0], inner, 1, side < 0, (d - a) / 10)
                strip(previous[1], outer, 0, side > 0, (d - a) / 10)
                if split or previous[2]:
                    quad = (previous[0][-1], inner[-1], outer[-1], previous[1][-1])
                    mesh.flat_quad(1, quad if side > 0 else quad[::-1], ((0, 0), (0, 1), (1, 1), (1, 0)))
            if i in (0, len(ds) - 1):
                _cut_end(mesh, inner, outer, (side > 0) == (i == 0))
                _fronds(mesh, outer[8] - up, 5)
            elif split > 0.35 and i % 4 == (side + 1):
                _fronds(mesh, (outer[-1] + inner[-1]) * 0.5, 3.2)
            previous = inner, outer, split
    ctx.details.append(mesh)


def _area(ctx, inset: float = 40.0) -> tuple[float, float, float, float]:
    """The terrain's extent less inset metres on every side, as (x0, z0, x1, z1)."""
    (x0, z0), (w, h) = ctx.world.track.terrain_min, ctx.world.track.terrain_size
    return x0 + inset, z0 + inset, x0 + w - inset, z0 + h - inset


def uneven(terrain, x: float, z: float, r: float) -> float:
    """Height range of the terrain over the circle (x, z, r)."""
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    pts = np.concatenate([[[x, z]], np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1)])
    hs = terrain.surface(pts)
    return float(hs.max() - hs.min())


def dry_land(ctx, q: np.ndarray, gap: float) -> np.ndarray:
    """Whether points lie on land above the beach, at least gap metres from every road and the water."""
    w = ctx.world
    return (ctx.terrain.surface(q) > 2.5) & (w.clearance(q) > gap) & (w.water_distance(q) > gap)


def beach_span(road) -> tuple[float, float]:
    a, b, _ = next(zn for zn in road.zones if zn[2] == "beach")
    return a, b


def beside(road, d: float, side: float, extra: float) -> tuple[float, float]:
    """Point extra metres beyond the barrier of road at d, on side (+1 right, -1 left)."""
    s = road.spline
    q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra)
    return float(q[0]), float(q[2])


def shore(ctx, road, d: float) -> float:
    """How far beyond the seaward (right) barrier the sand reaches the water line at d."""
    for extra in np.arange(1.0, 60.0, 0.5):
        x, z = beside(road, d, 1.0, extra)
        if ctx.terrain.surface(np.array([[x, z]]))[0] < 0.1:
            return float(extra)
    return 60.0


def _ground(ctx, xz: np.ndarray) -> np.ndarray:
    """Height of what the karts drive on at points: the nearest road where they lie on one, the terrain elsewhere."""
    world = ctx.world
    xz = np.atleast_2d(xz)
    out = ctx.terrain.surface(xz)
    for road in world.roads:
        if road.name == "Treetops":
            continue
        d, dist = road.spline.nearest(xz)
        on = dist < road.half_at(d) + road.runoff_at(d)
        out = np.where(on, road.spline.point(d)[:, 1], out)
    return out


def _root(ctx, mesh: MeshData, wall: MeshData, bumps: MeshData, base: np.ndarray, direction: np.ndarray,
          length: float, radius: float) -> None:
    """A buttress root from base along direction, a tapering tube lying half sunk in the ground, winding a little and
    arching over it near the trunk. Across the path it flattens to a low hump the karts drive over, and only beside the
    path it has a low wall of collision."""
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(up, direction)
    g = ctx.world.track.size
    rings, sides = 9, 7
    ts = np.linspace(0.0, 1.0, rings)
    bend = ctx.rng.uniform(-0.18, 0.18) * length
    xz = np.array([(base + direction * length * t + side * bend * np.sin(np.pi * t) * t)[[0, 2]] for t in ts])
    ground = _ground(ctx, xz)
    on_path = ctx.world.clearance(xz, rail=False) < 0.5 * g
    centres, radii = [], []
    for t, q, h, low in zip(ts, xz, ground, on_path):
        r = radius * (1.0 - 0.7 * t ** 1.5)
        lift = r * 0.15 + 0.5 * radius * np.sin(np.pi * t) * (1.0 - t)
        if low:
            # Thick but sunk half way, so it stands only some 25 cm proud of the path for the karts to drive over.
            r = min(r, 0.62 * g)
            lift = -0.5 * r
        centres.append(np.array([q[0], h + lift, q[1]]))
        radii.append(r)
    angles = np.linspace(0.0, np.pi, sides)
    for k in range(rings - 1):
        for j in range(sides - 1):
            quad = []
            for kk, jj in ((k, j), (k, j + 1), (k + 1, j + 1), (k + 1, j)):
                a = angles[jj]
                quad.append(centres[kk] + (side * np.cos(a) + up * np.sin(a)) * radii[kk])
            u = (ts[k] * length / 2, ts[k + 1] * length / 2)
            shade = 0.85 + 0.15 * np.sin(angles[j])
            mesh.flat_quad(0, quad, ((j / 2, u[0]), ((j + 1) / 2, u[0]), ((j + 1) / 2, u[1]), (j / 2, u[1])),
                           (shade, 0.92 * shade, 0.85 * shade))
    # Fit a rounded contact strip to the dirt, not to the steep sides of the visible bark.
    # Sink both edges and the two ends so there is no lip when crossing at an angle.
    if on_path.any():
        offsets = np.linspace(-1, 1, 7)
        strip = xz[:, None, :] + side[[0, 2]] * (offsets * 1.25 * g)[:, None]
        height = _ground(ctx, strip.reshape(-1, 2)).reshape(rings, -1)
        profile = (1 - offsets ** 2) ** 2
        for i, row in enumerate(strip):
            rise = .13 * g if on_path[i] and 0 < i < rings - 1 else 0
            ids = [bumps.vertex((x, h + rise * weight - .02 * g, z))
                   for (x, z), h, weight in zip(row, height[i], profile)]
            if i and (on_path[i - 1] or on_path[i]):
                for j in range(len(ids) - 1):
                    bumps.quad(0, previous[j], ids[j], ids[j + 1], previous[j + 1])
            previous = ids
    for k in range(rings - 1):
        if on_path[k] or on_path[k + 1]:
            continue
        a, b = centres[k], centres[k + 1]
        lo_a, lo_b = a - up * radii[k] * 1.5, b - up * radii[k + 1] * 1.5
        hi_a, hi_b = a + up * radii[k] * 0.9, b + up * radii[k + 1] * 0.9
        wall.flat_quad(0, (lo_a, hi_a, hi_b, lo_b), ((0, 0),) * 4)
        wall.flat_quad(0, (lo_b, hi_b, hi_a, lo_a), ((0, 0),) * 4)


def _crown(mesh: MeshData, centre: np.ndarray, radius: float, phase: float, tint: np.ndarray) -> None:
    """A low, scalloped crown. The shaded underside is the part seen from the road."""
    up = np.array([0., 1., 0.])
    angles = np.arange(9) * (2 * np.pi / 9) + phase
    dirs = np.stack((np.sin(angles), np.zeros_like(angles), np.cos(angles)), axis=1)
    rim = dirs * (radius * (1 + 0.14 * np.sin(angles * 4 + phase)))[:, None]

    def leaf(q, normal, light):
        return mesh.vertex(q, normal, (q[0] / 15, q[2] / 15), col=tint * light)

    bottom = leaf(centre - up * (0.36 * radius), -up, 0.53)
    top = leaf(centre + up * (0.55 * radius), up, 1.15)
    low, high = [], []
    for i, (direction, extent) in enumerate(zip(dirs, rim)):
        ripple = np.sin(i * 2.3 + phase) * radius * 0.08
        low.append(leaf(centre + extent + up * ripple, direction * 0.8 - up * 0.6, 0.72))
        high.append(leaf(centre + extent * 0.73 + up * (radius * 0.35 + ripple), direction * 0.6 + up * 0.8, 1))
    for k in range(len(rim)):
        mesh.tri(1, bottom, low[k], low[k - 1])
        mesh.quad(1, low[k - 1], low[k], high[k], high[k - 1])
        mesh.tri(1, top, high[k - 1], high[k])


def _kapok(ctx, tree: MeshData, walls: MeshData, pos: np.ndarray, height: float, radius: float) -> None:
    """Fluted bole and wide, tiered crowns. Above the forks all limbs clear even the higher of the two roads."""
    x, z = pos
    base = np.array([x, ctx.terrain.surface(pos[None])[0], z])
    up = np.array([0., 1., 0.])
    phase = ctx.rng.uniform(0, 2 * np.pi)
    angles = np.arange(10) * (np.pi / 5) + phase
    dirs = np.stack((np.sin(angles), np.zeros_like(angles), np.cos(angles)), axis=1)
    # A low fork beside the trunk exit is still well above the chase camera. High forks along
    # the walkway clear the treehouse roofs too, including where a tree grows from the valley floor.
    clearance = 54 if z > 100 else 20 if x < -140 and z < -12 else 39
    fork = max(0.52 * height, clearance - base[1])
    top = max(height, fork + 0.32 * height)
    previous = []
    for y, size, flare in ((-3, 1.15, 0.45), (radius * 1.4, 1, 0.1), (fork, 0.76, 0), (top * 0.9, 0.44, 0)):
        ring = []
        for i in range(11):
            n = dirs[i % 10]
            q = base + up * y + n * (radius * (size + flare * (i % 2)))
            ring.append(tree.vertex(q, n, (i * 0.4, y / 12), col=(0.89, 0.83, 0.75)))
            if i and previous:
                tree.quad(0, previous[i - 1], previous[i], ring[i], ring[i - 1])
        previous = ring
    if ctx.world.bound_clearance(pos)[0] < 1.6 * radius:
        ring = base + dirs * (1.15 * radius)
        for i, q in enumerate(ring):
            a, b = q - up * 3, ring[i - 1] - up * 3
            walls.flat_quad(0, (a, a + up * 14, b + up * 14, b), ((0, 0),) * 4)
    ctx.props.occupied.append((x, z, radius * 1.6))
    # Three broad limbs carry staggered fans of foliage below the high central crown.
    spread = 0.26 * height
    for i, n in enumerate(dirs[1::3]):
        start = base + up * (fork + i * height * 0.035)
        end = start + n * spread + up * (height * 0.14)
        axis = (end - start) / 2
        across = np.cross(n, up)
        width = 0.27 * radius
        tree.box(0, start + axis, axis, across * width, np.cross(axis, across) * (width / np.linalg.norm(axis)), uv_scale=7)
        _crown(tree, end, spread * 0.83, phase + i, np.array([0.38, 0.68 + 0.09 * i, 0.57]))
    _crown(tree, base + up * (top * 0.87), spread * 1.37, phase, np.array([0.81, 1, 0.65]))


def _rainforest(ctx, campfire: tuple) -> None:
    """Close the sky over the village and the ridge. Step down through smaller trees past the log."""
    world, p = ctx.world, ctx.props
    main = world.main
    s = main.spline
    trees = MeshData("Kapoks", ["CC_Bark", "CC_KapokLeaves"])
    walls = MeshData("COL_Kapoks", ["COL"])
    p.occupied.append((*campfire, 24))
    treehouses(ctx, trees, walls)
    giant_trees(ctx, trees, walls)
    _, end, _ = next(zone for zone in main.zones if zone[2] == "log")
    edge = s.nearest(np.array([-310, -90]))[0][0]
    a, _, _ = next(zone for zone in main.zones if zone[2] == "village")
    for road, distances in ((main, np.arange(a - 95, edge, 23)), (world.road("Treetops"), np.arange(90, 660, 28))):
        for side in (-1, 1):
            for d in distances:
                along = d + p.r(-7, 7)
                height = p.r(72, 101)
                if road is main and along > end:
                    height = 68 - 51 * (along - end) / (edge - end)
                radius = p.r(0.049, 0.093) * height
                reach = 1.6 * radius
                pos = np.array(beside(road, along, side, reach + p.r(2, 10)))
                if not p.free(*pos, reach) or world.clearance(pos)[0] < reach + 1 or world.water_distance(pos)[0] < reach:
                    continue
                # Keep the south side of the west loop open to the smaller trees on the return to the lagoon.
                if road is main and along < end and pos[0] < -170 and pos[1] < -12:
                    continue
                _kapok(ctx, trees, walls, pos, height, radius)
    ctx.details.append(trees)
    ctx.walls.append(walls)


def giant_trees(ctx, trees: MeshData, walls: MeshData) -> int:
    """Giant trees standing at the edge of the jungle path, every so often on alternate sides, whose buttress roots
    spread out round the trunk and reach across part of the path as low humps."""
    p, world, rng = ctx.props, ctx.world, ctx.rng
    g = world.track.size
    road = world.main
    s = road.spline
    mesh = MeshData("GiantTreeRoots", [world.track.mat("Bark")])
    wall = MeshData("COL_RootWalls", ["COL"])
    bumps = ctx.collision.setdefault("Dirt", MeshData("RootBumps", ["COL"]))
    placed = 0
    for a, b, zone in road.zones:
        if zone != "jungle":
            continue
        end = b if b > a else b + s.length
        side = 1.0 if placed % 2 else -1.0
        for d in np.arange(a + 30.0 * g, end - 30.0 * g, 34.0 * g):
            d = float(d + rng.uniform(-6.0, 6.0) * g)
            if road.zone(d).item() != "jungle" or abs(float(s.curvature(d))) > 1 / 40:
                continue
            side = -side
            half = float(road.half_at(d))
            trunk = s.point(d) + s.right(d) * side * (road.barrier_at(d) + 5.5)
            pos = trunk[[0, 2]]
            if not p.free(*pos, 5) or world.clearance(pos)[0] < 5 or world.water_distance(pos)[0] < 5:
                continue
            _kapok(ctx, trees, walls, pos, p.r(51, 72), 3)
            toward = -s.right(d) * side
            # 2 or 3 long roots fanning out across the path, and shorter ones round the rest of the trunk.
            spread = [rng.uniform(-0.55, -0.2), rng.uniform(-0.15, 0.15), rng.uniform(0.2, 0.55)][:int(rng.integers(2, 4))]
            turns = [(t, True) for t in spread] + [(rng.uniform(-0.4, 0.4) + k * 2 * np.pi / 5, False) for k in range(1, 5)]
            for turn, across in turns:
                direction = toward * np.cos(turn) + s.tangent(d) * np.sin(turn)
                direction /= np.linalg.norm(direction)
                if across:
                    length = (road.runoff_at(d) + 5.5 + 2 * half * rng.uniform(0.35, 0.7)) / max(np.cos(turn), 0.5)
                else:
                    length = rng.uniform(3.0, 5.0) * g
                _root(ctx, mesh, wall, bumps, trunk + direction * 0.6 * g, direction, length, rng.uniform(0.95, 1.25) * g)
            placed += 1
    ctx.details.append(mesh)
    ctx.walls.append(wall)
    return placed


def treehouses(ctx, trees: MeshData, walls: MeshData) -> None:
    """Planked balconies around living trunks, with the hut between the trunk and the rope rail."""
    p, world = ctx.props, ctx.world
    road = world.road("Treetops")
    s = road.spline
    mesh = MeshData("Treehouses", ["CC_Planks", "CC_Wood"])
    up = np.array([0., 1., 0.])
    for i, d in enumerate(np.arange(157, s.length - 120, 40)):
        c = s.point(d)
        r, t = s.right(d) * (-1 if i % 2 else 1), s.tangent(d)
        centre = c + r * (road.barrier_at(d) + 9) - up * 0.45
        pos = centre[[0, 2]]
        if not p.free(*pos, 12) or world.bound_clearance(pos)[0] < 13 or world.water_distance(pos)[0] < 11:
            continue
        if centre[1] - ctx.terrain.surface(pos[None])[0] < 4:
            continue
        trunk = centre + r * 4
        _kapok(ctx, trees, walls, trunk[[0, 2]], p.r(76, 95), 3)
        mesh.box(0, centre - up * 0.54, r * 8, up * 0.54, t * 7, uv_scale=4.8)
        for side in (-1, 1):
            for sign in (-1, 1):
                post = centre + r * side * 7.3 + t * sign * 6.3
                post[1] -= 0.6
                h = post[1] - ctx.terrain.surface(post[[0, 2]][None])[0] + 0.6
                mesh.box(1, post - up * h / 2, r * 0.35, up * h / 2, t * 0.35, uv_scale=2.4)
        hut = centre - r * 3.3
        p.place("cc_hut", "Treehouses", hut[0], hut[2], float(np.degrees(np.arctan2(-r[0], -r[2]))),
                0.82, force=True, y=centre[1])
        p.occupied.append((*pos, 12))
    ctx.details.append(mesh)


def village(ctx, campfire: tuple) -> int:
    """Huts in clusters along the village street on both sides, and round the plaza with the campfire, palms and
    bushes between them, all of them standing in the open ground the karts may drive across."""
    p, world, rng = ctx.props, ctx.world, ctx.rng
    g = world.track.size
    road = world.main
    s = road.spline
    cx, cz = campfire
    cy = float(ctx.terrain.surface(np.array([[cx, cz]]))[0])
    ring = 11.0 * g
    for k, a in enumerate(np.linspace(0, 2 * np.pi, 8, endpoint=False) + 0.3):
        x, z = cx + np.cos(a) * ring, cz + np.sin(a) * ring
        prop = "cc_tikibar" if k == 0 else "cc_hut"
        if world.clearance(np.array([[x, z]]))[0] > 2.0 * g:
            p.place(prop, "Village Plaza", x, z, float(np.degrees(np.arctan2(cx - x, cz - z))), p.r(0.95, 1.1), 0.0, force=True)
    mesh = MeshData("Campfire", [world.track.mat("Rock"), world.track.mat("Wood")])
    wall = MeshData("COL_CampfireWall", ["COL"])
    up = np.array([0.0, 1.0, 0.0])
    stones = [np.array([cx + np.cos(a) * 1.5 * g, cy, cz + np.sin(a) * 1.5 * g]) for a in np.linspace(0, 2 * np.pi, 10, endpoint=False)]
    for q in stones:
        mesh.box(0, q + up * 0.15 * g, np.array([0.32, 0, 0]) * g, up * 0.22 * g, np.array([0, 0, 0.28]) * g, uv_scale=g)
    for a in (0.2, 1.3, 2.4):
        d = np.array([np.cos(a), 0.0, np.sin(a)]) * 1.1 * g
        mesh.beam(1, np.array([cx, cy, cz]) - d, np.array([cx, cy, cz]) + d, 0.22 * g, 0.0, 0.22 * g, 1.2 * g)
    for a, b in zip(stones, stones[1:] + stones[:1]):
        wall.flat_quad(0, (a, a + up * 0.7 * g, b + up * 0.7 * g, b), ((0, 0),) * 4)
        wall.flat_quad(0, (b, b + up * 0.7 * g, a + up * 0.7 * g, a), ((0, 0),) * 4)
    ctx.details.append(mesh)
    ctx.walls.append(wall)
    ctx.layout.setdefault("campfires", []).append([cx, cy + 0.2 * g, cz])
    a, b, _ = next(zn for zn in road.zones if zn[2] == "village")
    huts = 0
    for d in np.arange(a + 10.0 * g, b - 10.0 * g, 9.0 * g):
        for side in (-1.0, 1.0):
            if rng.random() < 0.45:
                continue
            extra = rng.uniform(4.0, 24.0) * g
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra)
            prop = ("cc_hut", "cc_hut", "cc_palm", "bush", "cc_tikibar")[int(rng.integers(5))]
            if p.place(prop, "Village", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-25, 25), p.r(0.85, 1.15), 1.0):
                huts += prop == "cc_hut"
    valley = (-455, 30, 230, 218)

    def in_village(x: float, z: float) -> bool:
        return bool(dry_land(ctx, np.array([[x, z]]), 6 * g)[0])

    huts += p.scatter("cc_hut", "Village", 34, valley, (0.85, 1.15), 2.0 * g, in_village)
    p.scatter("cc_palm", "Village Palms", 30, valley, (0.85, 1.2), 1.0, in_village)
    p.scatter("cc_tikibar", "Village", 5, valley, (0.9, 1.05), 2.0 * g, in_village)
    return huts


def beach_buildings(ctx) -> None:
    """Tiki bars and beach huts on the sand by the start straight, and a row of huts on the meadow across it."""
    p, road, f = ctx.props, ctx.world.main, ctx.world.finish
    g = ctx.world.track.size
    for k, prop, extra in ((42, "cc_tikibar", 4.5), (168, "cc_tikibar", 4.5), (96, "cc_hut", 5.0), (124, "cc_hut", 5.5),
                           (205, "cc_hut", 5.0), (-30, "cc_hut", 6.0)):
        sc = p.r(1.0, 1.1)
        x, z = beside(road, f + k * g, 1.0, extra * g + p.footprint(prop, sc))
        p.place(prop, "Beach", x, z, p.face_road(x, z) + p.r(-15, 15), sc, 0.5)
    for k in (-62.0, 18.0, 70.0, 140.0, 190.0):
        sc = p.r(0.95, 1.1)
        x, z = beside(road, f + k * g, -1.0, 4.0 * g + p.footprint("cc_hut", sc))
        p.place("cc_hut", "Beach Huts", x, z, p.face_road(x, z) + p.r(-10, 10), sc, 0.5)
    x, z = beside(road, f - 8.0 * g, -1.0, 4.0 * g + p.footprint("cc_tikibar", 1.0))
    p.place("cc_tikibar", "Beach", x, z, p.face_road(x, z), 1.0, 0.5)


def beach_life(ctx) -> None:
    """Umbrellas in loose rows on the sand between the road and the water."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    a, b = beach_span(road)
    for d in np.arange(a + 8.0 * g, b - 6.0 * g, 8.5 * g):
        reach = shore(ctx, road, d)
        for extra in (p.r(2.5, 6.0) * g, p.r(9.0, 13.0) * g):
            if extra < reach - 3.0 and p.rng.random() < 0.75:
                x, z = beside(road, d + p.r(-2, 2), 1.0, extra)
                p.place("cc_umbrella", "Umbrellas", x, z, p.r(0, 360), p.r(0.9, 1.1), 0.4)


def boats(ctx) -> None:
    """Boats pulled up on the sand at the water line, bows to the sea."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    a, b = beach_span(road)
    s = road.spline
    for d in np.linspace(a + 20.0, b - 15.0, 8):
        d += p.r(-6, 6)
        x, z = beside(road, d, 1.0, shore(ctx, road, d) - p.r(1.0, 2.5) * g)
        sea = s.right(d)
        yaw = float(np.degrees(np.arctan2(sea[0], sea[2]))) + p.r(-35, 35)
        p.place("cc_boat", "Boats", x, z, yaw, p.r(1.0, 1.25), 0.3)


def corners(ctx) -> None:
    """Tyre stacks on the outside of the tightest asphalt corners."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    s = road.spline
    last, placed = -100.0, 0
    for d in np.arange(0.0, s.length, 2.0):
        k = float(s.curvature(d))
        if abs(k) < 1 / 32 or d - last < 60 or road.zone(d).item() != "country" or placed >= 4:
            continue
        if abs(float(s.curvature(d - 2))) > abs(k) or abs(float(s.curvature(d + 2))) > abs(k):
            continue
        last, placed = d, placed + 1
        side = -1.0 if k > 0 else 1.0
        for j in range(-4, 5):
            x, z = beside(road, d + j * 2.4 * g, side, 1.1 * g)
            p.place("tires", "Tyre Stacks", x, z, p.r(0, 360), p.r(0.95, 1.05), 0.2)


def palms(ctx) -> None:
    """Palms behind the beach, along the inlet and the jungle track, and scattered through the jungle."""
    p, world = ctx.props, ctx.world
    g = world.track.size
    road = world.main
    a, b = beach_span(road)
    for d in np.arange(a + 4.0, b, 12.0 * g):
        for side, lo, hi in ((-1.0, 2.0, 10.0), (-1.0, 12.0, 22.0), (1.0, 1.5, 3.0)):
            if p.rng.random() < (0.35 if side > 0 else 0.7):
                x, z = beside(road, d + p.r(-3, 3), side, p.r(lo, hi) * g)
                p.place("cc_palm", "Beach Palms", x, z, p.r(0, 360), p.r(0.85, 1.2), 0.3)
    water = world.waters[0]
    c, w = water.spline, water.spec
    for d in np.arange(4.0, c.length, 13.0):
        for side in (-1.0, 1.0):
            q = c.point(d) + c.right(d) * side * (w.half + w.bank + p.r(1.5, 4.0))
            p.place("cc_palm", "Inlet Palms", q[0], q[2], p.r(0, 360), p.r(0.85, 1.2), 0.5)
    sc = world.road("Shortcut")
    p.along_road(sc, "cc_palm", "Jungle Track", 14.0, 1.2, (0.85, 1.15), 0.3, face=False)

    def inland(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return bool(dry_land(ctx, q, 1.5)[0] and world.clearance(q)[0] < 30 and ctx.terrain.normal_at(q)[0, 1] > 0.9)

    p.scatter("cc_palm", "Jungle Palms", 132, _area(ctx), (0.8, 1.25), 1.0, inland)


def jungle(ctx) -> None:
    """Bushes and broad-leaved trees below the high canopy."""
    p, world, terrain = ctx.props, ctx.world, ctx.terrain

    def near(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return bool(dry_land(ctx, q, 0.5)[0] and world.clearance(q)[0] < 12 and terrain.normal_at(q)[0, 1] > 0.9)

    def deep(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return bool(dry_land(ctx, q, 6.0)[0] and terrain.normal_at(q)[0, 1] > 0.92)

    p.scatter("bush", "Jungle Bushes", 220, _area(ctx), (0.9, 1.6), 0.3, near)
    p.scatter("tree_round", "Jungle Trees", 128, _area(ctx), (0.9, 1.4), 3.0, deep)
    sc = world.road("Shortcut")
    p.along_road(sc, "bush", "Jungle Track", 9.0, 0.6, (0.9, 1.4), 0.2, start=5.0, end=sc.spline.length - 5.0, face=False)


def beach_grass(ctx) -> None:
    """Beach grass on the dry sand above the water line, clear of the drivable corridors and the inlet."""
    world, terrain, rng = ctx.world, ctx.terrain, ctx.rng
    x0, _, x1, _ = _area(ctx)
    sand = np.stack([rng.uniform(x0, x1, 9000), rng.uniform(-470, -330, 9000)], 1)
    i, j = terrain.cell_of(sand)
    keep = (terrain.material[i, j] == 0) & (terrain.surface(sand) > 0.35) & (world.clearance(sand) > -0.5)
    dunes = sand[keep & (world.water_distance(sand) > 2.0)]
    ctx.foliage.clumps("BeachGrass", "BeachGrass", dunes[:2600], (0.8, 1.5), (0.45, 0.9))


def ground_cover(ctx) -> None:
    """Tufts along the barriers and in the meadow, patches of clover and dry grass and reeds up the inlet."""
    world, terrain, rng, fol = ctx.world, ctx.terrain, ctx.rng, ctx.foliage
    edge = []
    for road in world.roads:
        s = road.spline
        for d in np.arange(0.0, s.length, 1.8):
            if road.zone(d).item() in ("bridge", "beach", "fishery", "ford", "ramp", "gap", "treetops", "log") or rng.random() > 0.55:
                continue
            side = 1.0 if rng.random() < 0.5 else -1.0
            edge.append(np.array(beside(road, d, side, rng.uniform(-0.5, 3.5))))
    x0, z0, x1, z1 = _area(ctx)
    pts = np.concatenate([np.array(edge), np.stack([rng.uniform(x0, x1, 12000), rng.uniform(z0, z1, 12000)], 1)])
    i, j = terrain.cell_of(pts)
    clear = world.clearance(pts)
    meadow = (terrain.material[i, j] == 1) & (clear > -0.7) & (world.water_distance(pts) > 1.5)
    tufts = pts[meadow]
    tints = np.clip(world.track.tint(tufts, terrain.surface(tufts)) * rng.uniform(0.9, 1.1, (len(tufts), 1)), 0, 1)
    fol.clumps("Tufts", "Tuft", tufts, (0.6, 1.1), (0.35, 0.7), tints)
    spots = np.stack([rng.uniform(x0, x1, 2500), rng.uniform(z0, z1, 2500)], 1)
    i, j = terrain.cell_of(spots)
    spots = spots[(terrain.material[i, j] == 1) & (world.clearance(spots) > 1.0) & (world.water_distance(spots) > 2.0)]
    tints = world.track.tint(spots, terrain.surface(spots)) * 0.95
    fol.patches("Patches", "Patch_Clover", spots[:400], (4.0, 9.0), tints[:400])
    fol.patches("Patches", "Patch_Dry", spots[400:540], (4.0, 8.0), tints[400:540] * np.array([1.0, 0.97, 0.9]))
    banks = _inlet_banks(world, rng)
    fol.clumps("Reeds", "Reeds", banks[terrain.surface(banks) > -0.3], (0.8, 1.4), (1.0, 1.6))


def _inlet_banks(world, rng) -> np.ndarray:
    """Points along the upper end of the inlet's banks, away from the sea and the bridges."""
    out = []
    water = world.waters[0]
    s, half = water.spline, water.spec.half
    for d in np.arange(40.0, s.length, 2.5):
        c, r = s.point(d), s.right(d)
        for side in (-1, 1):
            q = (c + r * side * (half + rng.uniform(-0.8, 0.8)))[[0, 2]]
            if world.clearance(q[None])[0] > 2:
                out.append(q)
    return np.array(out)


def jungle_walls(ctx) -> None:
    """Jungle band cards standing back from the road in the rainforest, two rows deep and facing the road, so the
    forest closes in on both sides, and fewer along the asphalt elsewhere inland."""
    road, rng, fol = ctx.world.main, ctx.rng, ctx.foliage
    s = road.spline
    for d in np.arange(0.0, s.length, 9.0):
        zone = road.zone(d).item()
        if zone not in ("jungle", "country", "village") or rng.random() < (0.6 if zone == "country" else 0.05):
            continue
        for side in (-1.0, 1.0):
            if zone == "village":
                rows = ((32, 45), (50, 64))
            elif zone == "jungle":
                rows = ((5, 9), (13, 22))
            else:
                rows = ((9, 16),)
            for back in rows:
                height = rng.uniform(10.0, 15.0)
                width = height * JUNGLE_ASPECT * rng.uniform(0.6, 0.9)
                x, z = beside(road, d + rng.uniform(-4, 4), side, rng.uniform(*back))
                t = s.tangent(d)
                yaw = float(np.arctan2(-t[2], t[0])) + rng.uniform(-0.25, 0.25)
                axis = np.array([np.cos(yaw), -np.sin(yaw)])
                across = np.array([x, z]) + axis * np.linspace(-0.5, 0.5, 11)[:, None] * width
                hs = ctx.terrain.surface(across)
                if (hs.max() - hs.min() > height * 0.45 or not dry_land(ctx, across, 3.0).all()
                        or np.any(ctx.world.bound_clearance(across) < 3)):
                    continue
                mesh = fol.mesh("JungleWall", x, z)
                u0 = int(rng.integers(0, 3)) / 3
                shade = rng.uniform(0.82, 1.0)
                mesh.card(mesh.slot(ctx.world.track.mat("Jungle")), np.array([x, hs.min() - 0.5, z]), width / 2, height, yaw,
                          (u0, u0 + 1 / 3), (shade * 0.95, shade, shade))


def waterfall(ctx, falls: tuple, width: float = 25.0) -> None:
    """Carry the stream over a basalt shelf and down across the open side of the road into the river."""
    world, terrain = ctx.world, ctx.terrain
    fx, fz = falls
    mesh = MeshData("Waterfall", [world.track.mat("Waterfall"), world.track.mat("Rock")])
    river = world.waters[0]
    pool = river.spline.point(0.0)
    pool[1] += river.spec.level
    road = world.main.spline
    ledge = road.point(road.nearest(np.array([fx, fz]))[0][0])
    lip = np.array([fx, ledge[1] + 20, ledge[2] - 14])
    up, east, north = np.eye(3)[[1, 0, 2]]
    # Columns backing the ledge overlap the cliff. The eaves project towards the river like broken teeth.
    for i in range(-8, 9):
        x = fx + 6 * i
        z = road.point(road.nearest(np.array([x, ledge[2]]))[0][0])[2]
        foot = np.array([x, ledge[1] - 5, z + 27 + 1.7 * np.cos(i)])
        height = 32 + 4 * np.sin(i * 2.3)
        lean = 0.19 * np.sin(i * 1.3)
        mesh.box(1, foot + up * height / 2, east * 4.3, (up + east * lean) * height / 2, north * 10, uv_scale=10)
        _fronds(mesh, foot + up * 4.9 - north * 11, 3.8 + np.cos(i))
        ctx.props.occupied.append((x, z + 19, 10))
        if abs(i) <= 6:
            reach = 35 - 0.57 * i ** 2 + np.sin(i * 1.7)
            ceiling = ledge[1] + 12.5 + 1.8 * np.sin(i * 3.5)
            top = lip[1] - 0.4 - abs(i) * 0.12
            middle = np.array([x, (top + ceiling) / 2, z + 21 - reach / 2])
            mesh.box(1, middle, east * 4.2 + north * lean * 7, up * (top - ceiling) / 2 - north * 2,
                     north * reach / 2, uv_scale=10)
            if abs(i) > 2:
                _fronds(mesh, middle - north * (reach / 2 + 0.5) + up * 2, 5.2)
    source = np.array([fx, terrain.surface(np.array([[fx, fz]]))[0] + 0.35, fz])
    # The first cascade lands on the rock roof, then the stream curls forward over the lip.
    path = (source, np.array([fx, source[1] + 0.3, fz - 9]), lip + north * 33,
            lip + north * 3, lip, lip - north * 2 - up, lip - north * 4 - 4 * up, pool - up)
    distance = 0.0
    for i, q in enumerate(path):
        if i:
            distance += np.linalg.norm(q - path[i - 1])
        half = width * (0.4 + 0.02 * i)
        pair = [mesh.vertex(q + east * half * sign, -north, (u, distance / 14)) for u, sign in enumerate((-1, 1))]
        if i:
            mesh.quad(0, prev[0], pair[0], pair[1], prev[1])
        prev = pair
    ctx.details.append(mesh)
