# myoo-ignore: comments-in-file-header
"""Where the North Pole's props and scenery go: Santa's village, the reindeer stables and paddock, the sleigh runway with
its lamps and gate, the icebergs, igloos and polar bears on the frozen sea, the candy-cane forest with its strings of
lights, and the pines all round. Offsets beside the roads are times Track.size like the props."""
import numpy as np

from ..meshdata import MeshData
from .north_pole_land import SEA_ICE, in_hall, shore
from .north_pole_post import dispatch, lantern_channel
from .north_pole_shapes import UP, cane, iceberg, pillar, prop_lamp_pool, string_lights, wall_ring

SHADE = {"np_cottage": 0.42, "np_gingerbread": 0.42, "np_tree": 0.33, "al_pine": 0.3, "np_igloo": 0.3, "np_sleigh": 0.22,
         "np_reindeer": 0.18, "np_polarbear": 0.18, "np_gifts": 0.15, "np_lamp": 0.12, "np_mailbox": 0.15}
PINE_ASPECT = 0.93
LIT_PINES_ASPECT = 1.58  # one clump of np_cut_litpines, width over height (process_textures.py prints it)


def place_all(ctx) -> None:
    ctx.shade.update(SHADE)
    # Reserve the landmarks first so the two rows of houses cannot overlap them.
    start_area(ctx)
    village(ctx)
    stables(ctx)
    runway(ctx)
    sea(ctx)
    dispatch(ctx, *span(ctx.world.main, "dispatch"))
    candy_forest(ctx)
    cave_lights(ctx)
    forest(ctx)
    ctx.layout["lighting"]["emitters"].extend([
        {"label": "Polar amber glass", "objectPattern": "PolarBeacons*", "materialPattern": "NP_GoldLamp*",
         "glowColor": [1., 0.55, 0.12], "glowBake": 2.2, "lights": "None"},
        {"label": "Polar blue glass", "objectPattern": "PolarBeacons*", "materialPattern": "NP_BlueLamp*",
         "glowColor": [0.12, 0.55, 1.], "glowBake": 2.2, "lights": "None"},
        {"label": "Cave survey lamps", "objectPattern": "CaveSurveyLamps*", "materialPattern": "NP_CaveLamp*",
         "glowColor": [0.15, 0.7, 1.], "glowBake": 2.5, "lights": "None"},
        {"label": "Christmas bulbs", "objectPattern": "StringLights*|EaveLights*", "materialPattern": "NP_StringLamp*",
         "glowColor": [1., 0.5, 0.25], "glowBake": 1.5, "lights": "None"},
    ])


def span(road, zone: str) -> tuple[float, float]:
    """Start and end of a zone along a road, the end past the start where the zone wraps over the loop's start."""
    a, b = next((a, b) for a, b, z in road.zones if z == zone)
    return a, a + (b - a) % road.spline.length


def beside(road, d: float, side: float, extra: float) -> np.ndarray:
    """Point extra metres beyond the barrier of road at d, on side (+1 right, -1 left)."""
    s = road.spline
    return s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra)


def village(ctx) -> None:
    """Houses frame a broad snow common with lamps by the street and scattered presents to steer around."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    a, b = span(road, "village")
    houses = ("np_gingerbread", "np_cottage", "np_gingerbread", "np_gingerbread", "np_cottage")
    for side in (-1.0, 1.0):
        d = a + 6.0 * g
        k = 0 if side < 0 else 2
        while d < b - 8.0 * g:
            prop = houses[k % len(houses)]
            k += 1
            sc = p.r(0.95, 1.1)
            rad = p.footprint(prop, sc)
            d += rad
            q = road.spline.point(d) + road.spline.right(d) * side * (ctx.world.track.open_zones["village"] + rad + 3.0)
            p.place(prop, "Village", q[0], q[2], p.face_road(q[0], q[2]), sc, 0.3)
            d += rad + p.r(1.5, 4.0) * g
    for k, d in enumerate(np.arange(a + 4.0 * g, b, 16.0 * g)):
        for side in (-1.0, 1.0):
            q = beside(road, d + (8.0 * g if side > 0 else 0.0), side, 7.0 * g)
            item = p.place("np_lamp", "Village Lamps", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.1)
            if (k + (side > 0)) % 2 == 0:
                prop_lamp_pool(ctx, item, reach=14.0)
    for d in np.arange(a + 10.0 * g, b - 6.0 * g, 21.0 * g):
        side = -1.0 if int(d / (21.0 * g)) % 2 else 1.0
        q = beside(road, d, side, 1.4 * g)
        prop = ("np_gifts", "al_snowman", "np_elf", "np_gifts")[int(p.rng.integers(4))]
        p.place(prop, "Village Street", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-30, 30), p.r(0.9, 1.2), 0.1)
    for d in np.arange(a + 20.0 * g, b - 20.0 * g, 14.0 * g):
        for side in (-1.0, 1.0):
            q = beside(road, d + p.r(-4, 4) * g, side, p.r(47.0, 57.0) * g)
            prop = ("np_gingerbread", "np_cottage", "np_tree", "np_gingerbread")[int(p.rng.integers(4))]
            p.place(prop, "Village Back", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-20, 20), p.r(0.9, 1.1), 1.0)
    for d in np.arange(a + 12.0 * g, b - 12.0 * g, 9.0 * g):
        for side in (-1.0, 1.0):
            if p.rng.random() < 0.5:
                continue
            q = beside(road, d, side, p.r(14.0, 22.0) * g)
            prop = ("al_snowman", "np_gifts", "np_elf", "np_tree")[int(p.rng.integers(4))]
            p.place(prop, "Village Gardens", q[0], q[2], p.r(0, 360), p.r(0.85, 1.15), 0.3)


def start_area(ctx) -> None:
    """Santa's cottage and the big Christmas tree by the finish line, the letters-to-Santa post box, and nutcrackers
    standing guard on both sides of the grid."""
    p, road, f = ctx.props, ctx.world.main, ctx.world.finish
    g = ctx.world.track.size
    q = beside(road, f + 30.0 * g, -1.0, 4.0 * g + p.footprint("np_cottage", 1.45))
    p.place("np_cottage", "Santa's Cottage", q[0], q[2], p.face_road(q[0], q[2]), 1.45, 0.2, force=True)
    q = beside(road, f - 6.0 * g, 1.0, 3.0 * g + p.footprint("np_tree", 2.4))
    p.place("np_tree", "Big Christmas Tree", q[0], q[2], p.r(0, 360), 2.4, 0.2, force=True)
    for k, ang in enumerate(np.linspace(0, 2 * np.pi, 9)[:-1]):
        r = p.footprint("np_tree", 2.4) + 1.6 * g
        p.place(("np_gifts", "np_teddy", "np_horse")[k % 3], "Big Christmas Tree", q[0] + np.cos(ang) * r, q[2] + np.sin(ang) * r,
                p.r(0, 360), p.r(1.0, 1.4), 0.0)
    q = beside(road, f + 14.0 * g, -1.0, 1.6 * g)
    p.place("np_mailbox", "Post Box", q[0], q[2], p.face_road(q[0], q[2]), 1.2, 0.1)
    for k in (-24, -12, 10, 22, 46):
        for side in (-1.0, 1.0):
            q = beside(road, f + k * g, side, 1.2 * g)
            p.place("np_nutcracker", "Start", q[0], q[2], p.face_road(q[0], q[2]), 1.3, 0.1)


def stables(ctx) -> None:
    """The reindeer stable, a long timber building with stall doors and a snowy roof, the paddock fenced in front of it
    with the reindeer and hay, and Santa's sleigh by the stable door."""
    world, p = ctx.world, ctx.props
    g = world.track.size
    road = world.main
    s = road.spline
    a, b = span(road, "stables")
    d = (a + b) / 2
    c, r, t = s.point(d), -s.right(d), s.tangent(d)
    near = float(road.barrier_at(d)) + 9.0 * g
    depth, length = 24.0 * g, 40.0 * g
    m = world.track.mat
    mesh = MeshData("Stables", [m("Planks"), m("RoofSnow"), m("Wood"), m("WoodRail"), m("Ceiling")])
    corners = [c + r * near + t * (-length / 2), c + r * near + t * (length / 2),
               c + r * (near + depth) + t * (length / 2), c + r * (near + depth) + t * (-length / 2)]
    ground = [float(ctx.terrain.surface(q[[0, 2]][None])[0]) for q in corners]
    gate = (-0.12, 0.12)
    for k in range(4):
        q0, q1 = corners[k], corners[(k + 1) % 4]
        posts = max(2, int(np.linalg.norm(q1 - q0) / (3.0 * g)) + 1)
        for j in range(posts - 1):
            u0, u1 = j / (posts - 1), (j + 1) / (posts - 1)
            pa, pb = q0 + (q1 - q0) * u0, q0 + (q1 - q0) * u1
            pa[1] = float(ctx.terrain.surface(pa[[0, 2]][None])[0])
            pb[1] = float(ctx.terrain.surface(pb[[0, 2]][None])[0])
            mesh.box(2, pa + UP * 0.6 * g, np.array([0.12, 0, 0]) * g, UP * 0.8 * g, np.array([0, 0, 0.12]) * g, uv_scale=g)
            if k == 0 and gate[0] < (u0 + u1) / 2 - 0.5 < gate[1]:
                continue
            inset = (pb - pa) * (0.07 * g / np.linalg.norm(pb - pa))
            for h in (0.55, 1.15):
                mesh.beam(3, pa + inset + UP * h * g, pb - inset + UP * h * g, 0.1 * g, 0.0, 0.16 * g, 1.5 * g, ends=False)
    for _ in range(9):
        u, v = p.r(0.15, 0.85), p.r(0.15, 0.7)
        q = corners[0] + (corners[1] - corners[0]) * u + (corners[3] - corners[0]) * v
        p.place("np_reindeer", "Paddock", q[0], q[2], p.r(0, 360), p.r(0.9, 1.1), 0.6)
    for u, v in ((0.1, 0.85), (0.2, 0.82), (0.88, 0.8)):
        q = corners[0] + (corners[1] - corners[0]) * u + (corners[3] - corners[0]) * v
        p.place("haybale", "Paddock", q[0], q[2], p.r(0, 360), p.r(0.9, 1.1), 0.2)
    middle = (corners[0] + corners[2]) / 2
    p.occupied.append((float(middle[0]), float(middle[2]), float(np.hypot(depth, length) / 2)))
    # The stable stands behind the paddock, its doors towards it.
    front = c + r * (near + depth + 4.0 * g)
    y = min(ground) - 0.3
    _stable(mesh, front, r, t, y, length * 0.9, 12.0 * g, 5.5 * g, g)
    p.occupied.append((float(front[0] + r[0] * 6 * g), float(front[2] + r[2] * 6 * g), length * 0.5))
    sleigh = front - r * 2.5 * g + t * (length * 0.45 + 4.0 * g)
    p.place("np_sleigh", "Stables", sleigh[0], sleigh[2], float(np.degrees(np.arctan2(t[0], t[2]))) + 90.0, 1.2, 0.0, force=True)
    ctx.details.append(mesh)


def _stable(mesh: MeshData, front: np.ndarray, out: np.ndarray, along: np.ndarray, y: float, length: float, depth: float,
            height: float, g: float) -> None:
    """A long stable: plank walls, a gable roof with snow on top, and stall doors along its front."""
    centre = front + out * depth / 2
    centre[1] = y + height / 2
    mesh.box(0, centre, along * length / 2, UP * height / 2, out * depth / 2, uv_scale=3.0 * g)
    eave = y + height
    rise = 4.0 * g
    for sign in (-1.0, 1.0):
        e0 = front + out * (depth / 2 + sign * (depth / 2 + 1.0 * g)) - along * (length / 2 + 1.0 * g)
        e1 = e0 + along * (length + 2.0 * g)
        r0 = front + out * depth / 2 - along * (length / 2 + 1.0 * g)
        r1 = r0 + along * (length + 2.0 * g)
        for q in (e0, e1):
            q[1] = eave - 0.5 * g
        for q in (r0, r1):
            q[1] = eave + rise
        for lift, slot, up in ((0.35 * g, 1, True), (0.0, 4, False)):
            quad = [e0 + UP * lift, r0 + UP * lift, r1 + UP * lift, e1 + UP * lift]
            uvs = [(0, 0), (0, 1.5), (length / (4.0 * g), 1.5), (length / (4.0 * g), 0)]
            if (np.cross(quad[1] - quad[0], quad[2] - quad[0])[1] > 0) != up:
                quad, uvs = quad[::-1], uvs[::-1]
            mesh.flat_quad(slot, quad, uvs)
            if not up:
                # The underside is seen from both sides, so it closes the roof from inside whichever way a renderer culls.
                mesh.flat_quad(slot, quad[::-1], uvs[::-1])
    for end in (-1.0, 1.0):
        base = front + along * end * length / 2
        tri = [base + UP * 0, base + out * depth, base + out * depth / 2]
        tri[0][1], tri[1][1], tri[2][1] = eave, eave, eave + rise
        for flip in (False, True):
            pts = tri[::-1] if flip else tri
            n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
            ids = [mesh.vertex(q, n / np.linalg.norm(n), (float(q @ out) / (3.0 * g), q[1] / (3.0 * g))) for q in pts]
            mesh.tri(0, *ids)
    count = int(length / (6.0 * g))
    for k in range(count):
        q = front + along * (-length / 2 + (k + 0.5) * length / count) - out * 0.15 * g
        q[1] = y + 1.6 * g
        mesh.box(2, q, along * 1.6 * g, UP * 1.8 * g, out * 0.2 * g, uv_scale=1.2 * g)


def runway(ctx) -> None:
    """Lamps along both edges of the sleigh runway up to the lip of the jump, a candy-striped gate over its start with a
    string of lights, and Santa's sleigh with its reindeer team waiting beside it."""
    world, p = ctx.world, ctx.props
    g = world.track.size
    road = world.main
    s = road.spline
    a, b = span(road, "runway")
    jump = world.jumps[0]
    m = world.track.mat
    mesh = MeshData("RunwayLamps", [m("Iron"), m("RunwayLamp"), m("Candy"), m("StringWire"), m("StringLamp")])
    for k, d in enumerate(np.arange(a + 4.0 * g, jump.a, 9.0 * g)):
        for side in (-1.0, 1.0):
            q = beside(road, d, side, 0.8 * g)
            if world.clearance(q[[0, 2]][None])[0] < 0.3 * g:
                continue
            q[1] = float(ctx.terrain.surface(q[[0, 2]][None])[0])
            q[1] = max(q[1], float(s.point(d)[1]) - 0.4)
            mesh.box(0, q + UP * 0.5 * g, np.array([0.12, 0, 0]) * g, UP * 0.7 * g, np.array([0, 0, 0.12]) * g, uv_scale=g)
            mesh.box(1, q + UP * 1.35 * g, np.array([0.3, 0, 0]) * g, UP * 0.2 * g, np.array([0, 0, 0.3]) * g, uv_scale=g)
            if k % 4 == (side > 0):
                light = q + UP * 1.35 * g - s.right(d) * side * 0.45 * g
                ctx.layout.setdefault("bakedLights", []).append(
                    {"pos": light.tolist(), "color": [1., 0.5, 0.25], "intensity": 2.0, "range": 11.0})
    d = a + 70.0 * g
    tops = []
    for side in (-1.0, 1.0):
        q = beside(road, d, side, 1.5 * g)
        q[1] = float(ctx.terrain.surface(q[[0, 2]][None])[0]) - 0.5
        pillar(mesh, 2, q, 13.0 * g, 0.9 * g)
        tops.append(q + UP * 12.0 * g)
        p.occupied.append((float(q[0]), float(q[2]), 1.5 * g))
    string_lights(mesh, 3, 4, tops[0], tops[1], 1.2 * g, g)
    ctx.details.append(mesh)
    d = a + 80.0 * g
    q = beside(road, d, 1.0, 6.0 * g)
    heading = float(np.degrees(np.arctan2(*s.tangent(d)[[0, 2]])))
    p.place("np_sleigh", "Santa's Sleigh", q[0], q[2], heading + 90.0, 1.6, 0.0, force=True)
    for k in range(4):
        for lane in (-1.0, 1.0):
            r = beside(road, d + (6.0 + 3.6 * k) * g, 1.0, (6.0 + lane * 1.3) * g)
            p.place("np_reindeer", "Santa's Sleigh", r[0], r[2], heading, 1.1, 0.0, force=True)
    for d in np.arange(a + 40.0 * g, jump.a - 10.0 * g, 30.0 * g):
        q = beside(road, d, 1.0, p.r(8.0, 16.0) * g)
        p.place(("np_gifts", "al_snowman", "np_elf")[int(p.rng.integers(3))], "Runway", q[0], q[2], p.r(0, 360), p.r(0.9, 1.3), 0.5)


def sea(ctx) -> None:
    """Solid floes across the open sheet, igloos in a little camp and polar bears between them."""
    world, p, rng = ctx.world, ctx.props, ctx.rng
    g = world.track.size
    m = world.track.mat
    mesh = MeshData("Icebergs", [m("Iceberg")])
    wall = MeshData("COL_Icebergs", ["COL"])
    lantern_channel(ctx, mesh, wall)
    camp = (249.0, 383.0)
    for k in range(6):
        ang = k * np.pi / 3 + 0.3
        x, z = camp[0] + np.cos(ang) * 17.0 * g, camp[1] + np.sin(ang) * 12.0 * g
        p.place("np_igloo", "Igloo Camp", x, z, float(np.degrees(np.arctan2(camp[0] - x, camp[1] - z))), p.r(1.0, 1.3), 1.0)
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    placed = 0
    for _ in range(3000):
        if placed >= 37:
            break
        x, z = rng.uniform(x0 + 30, x0 + w - 20), rng.uniform(245.0, z0 + h - 12.0)
        q = np.array([[x, z]])
        radius = rng.uniform(3.0, 6.0) * g
        if shore(q)[0] < radius * 1.2 + 2.0 * g:
            continue
        if world.off_road(q)[0] < radius + 10.0 * g or not p.free(x, z, radius + 3.0 * g):
            continue
        height = radius * rng.uniform(0.9, 1.6)
        base = np.array([x, SEA_ICE - 0.2, z])
        outline = iceberg(mesh, 0, base, radius, height, rng)
        wall_ring(wall, outline, SEA_ICE - 1.0, SEA_ICE + height)
        p.occupied.append((x, z, radius * 1.15))
        placed += 1
    ctx.details.append(mesh)
    ctx.walls.append(wall)
    for x, z in ((-40.0, 385.0), (-220.0, 350.0), (60.0, 248.0), (380.0, 340.0)):
        p.place("np_igloo", "Igloos", x, z, p.face_road(x, z), p.r(1.0, 1.2), 1.0)
    bears = 0
    for _ in range(400):
        if bears >= 12:
            break
        x, z = rng.uniform(-240, 420), rng.uniform(232, 400)
        q = np.array([[x, z]])
        if shore(q)[0] < 6.0 or world.off_road(q)[0] < 9.0 * g:
            continue
        if p.place("np_polarbear", "Polar Bears", x, z, p.r(0, 360), p.r(0.9, 1.2), 1.0):
            bears += 1


def candy_forest(ctx) -> None:
    """Giant candy canes beside the forest road, their hooks over the road's edge, strings of lights sagging from cane
    to cane along each side, and candy-striped gates with lights across the road."""
    world, p, rng = ctx.world, ctx.props, ctx.rng
    g = world.track.size
    road = world.main
    s = road.spline
    m = world.track.mat
    canes = MeshData("CandyCanes", [m("Candy")])
    lights = MeshData("StringLights", [m("StringWire"), m("StringLamp"), m("Candy")])
    a, b = span(road, "forest")
    last = {-1.0: None, 1.0: None}
    for d in np.arange(a + 8.0 * g, b - 8.0 * g, 17.0 * g):
        for side in (-1.0, 1.0):
            dd = d + (8.5 * g if side > 0 else 0.0) + rng.uniform(-2.0, 2.0) * g
            if road.zone(dd).item() != "forest":
                continue
            height = rng.uniform(8.0, 15.0) * g
            q = beside(road, dd, side, rng.uniform(1.8, 4.0) * g)
            xz = q[[0, 2]][None]
            if world.clearance(xz)[0] < 1.2 * g or not p.free(q[0], q[2], 1.2 * g):
                last[side] = None
                continue
            q[1] = float(ctx.terrain.surface(xz)[0])
            toward = s.point(dd) - q
            cane(canes, 0, q, toward, height, 0.55 * g, 1.6 * g)
            p.occupied.append((float(q[0]), float(q[2]), 1.4 * g))
            hang = q + UP * (height - 2.4 * g)
            if last[side] is not None and np.linalg.norm(hang - last[side]) < 32.0 * g:
                string_lights(lights, 0, 1, last[side], hang, 1.4 * g, g)
            last[side] = hang
    for k in range(4):
        d = a + (b - a) * (0.12 + 0.25 * k)
        if road.zone(d).item() == "dispatch":
            continue
        tops = []
        for side in (-1.0, 1.0):
            q = beside(road, d, side, 1.6 * g)
            q[1] = float(ctx.terrain.surface(q[[0, 2]][None])[0]) - 0.4
            pillar(lights, 2, q, 13.0 * g, 0.85 * g)
            tops.append(q + UP * 12.4 * g)
            p.occupied.append((float(q[0]), float(q[2]), 1.5 * g))
        for drop in (0.0, 1.6 * g):
            string_lights(lights, 0, 1, tops[0] - UP * drop, tops[1] - UP * drop, 1.6 * g + drop, g)
    ctx.details += [canes, lights]
    for d in np.arange(a + 30.0 * g, b, 70.0 * g):
        side = 1.0 if int(d / (70.0 * g)) % 2 else -1.0
        q = beside(road, d, side, 4.0 * g + p.footprint("np_tree", 1.3))
        p.place("np_tree", "Forest Christmas Trees", q[0], q[2], p.r(0, 360), 1.3, 0.5)


def cave_lights(ctx) -> None:
    """Low survey lamps on the cave shoulder throw cold pools onto the fluted ice between warm mouths."""
    t, road = ctx.world.track, ctx.world.main
    a, b = span(road, "tunnel")
    mesh = MeshData("CaveSurveyLamps", [t.mat("Iron"), t.mat("CaveLamp"), t.mat("GoldLamp")])
    s = road.spline
    for k, d in enumerate(np.arange(a + 10., b - 8., 40.)):
        side = -1 if k % 2 else 1
        c, r, f = s.point(d), s.right(d) * side, s.tangent(d)
        foot = c + r * (road.half_at(d) + 1.1)
        # Use the cave floor, not the terrain cap above the tunnel.
        foot[1] -= 0.15
        warm = k == 0 or d + 40. >= b - 8.
        head = foot + UP * 4.2
        mesh.box(0, foot + UP * 2., r * 0.26, UP * 2.2, f * 0.26)
        mesh.box(0, head + UP * 0.48, r * 0.8, UP * 0.18, f * 0.8)
        mesh.box(2 if warm else 1, head, r * 0.5, UP * 0.4, f * 0.5)
        ctx.layout.setdefault("bakedLights", []).append(
            {"pos": (head - r * 0.7).tolist(), "color": [1., 0.66, 0.3] if warm else [0.18, 0.58, 1.],
             "intensity": 2.8 if warm else 3.2, "range": 13.0})
    ctx.details.append(mesh)


def forest(ctx) -> None:
    """Snowy pines beside the roads beyond the barriers, thick along the forest road, as models near the road and single
    cards further off, each standing on the ground at its trunk, and lit pines in bands round the land."""
    world, p, rng = ctx.world, ctx.props, ctx.rng
    g = world.track.size
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    for road in world.roads:
        s = road.spline
        for d in np.arange(0.0, s.length, 6.0 * g):
            zone = road.zone(d).item()
            if zone in ("village", "factory", "belt", "beltway", "dispatch", "sea", "channel", "gap", "ramp", "tunnel", "runway") or rng.random() < (
                    0.15 if zone == "forest" else 0.6):
                continue
            side = -1.0 if rng.random() < 0.5 else 1.0
            sc = p.r(0.8, 1.25)
            q = beside(road, d, side, p.r(2.0, 9.0) * g + p.footprint("al_pine", sc))
            if not in_hall(q[[0, 2]][None], 30.0)[0] and shore(q[[0, 2]][None])[0] < -4.0:
                p.place("al_pine", "Pines", q[0], q[2], p.r(0, 360), sc, 1.5)

    def wooded(xz: np.ndarray) -> np.ndarray:
        x, z = xz[:, 0], xz[:, 1]
        patches = np.sin(x / 37.0 + 0.4) * np.cos(z / 29.0 - 0.3) > -0.25
        return (shore(xz) < -12.0) & ~in_hall(xz, 50.0) & patches & (z > -470.0)

    pts = np.stack([rng.uniform(x0 + 20, x0 + w - 20, 16000), rng.uniform(z0 + 20, z0 + h - 20, 16000)], 1)
    pts = pts[wooded(pts) & (world.bound_clearance(pts) > 4.0 * g) & ~ctx.terrain.capped(pts)]
    near = world.clearance(pts) < 60.0
    for x, z in pts[near][:220]:
        p.place("al_pine", "Pines", x, z, p.r(0, 360), p.r(0.8, 1.3), 2.0)
    far = pts[~near][:2400]
    tints = np.clip(np.array([0.94, 0.97, 1.0]) * rng.uniform(0.85, 1.05, (len(far), 1)), 0, 1)
    ctx.foliage.trees("Pines", "PineTree", far, (9.0, 15.0), PINE_ASPECT, tints=tints)
    # Trace the banks even where the forest thins. Keep the whole card behind the snow apron.
    cells = ctx.terrain.centres
    distance = shore(cells)
    bank = cells[(distance < -19) & (distance > -29)]
    bank = bank[world.bound_clearance(bank) > 10]
    ctx.foliage.trees("ShorePines", "PineTree", bank, (8.0, 12.0), PINE_ASPECT)
    ctx.foliage.tree_bands("LitPines", ((548.0, 440.0, 20.0), (520.0, 420.0, 16.0)), LIT_PINES_ASPECT,
                           ok=lambda xz: (shore(xz) < -20.0) & (world.bound_clearance(xz) > 18.0))
