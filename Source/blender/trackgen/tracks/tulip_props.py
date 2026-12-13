# myoo-ignore: comments-in-file-header
"""Where the Tulip Valley props stand: the windmills along the canal, the start area, the village, the canal's boats
and houses, the farms, cows and hedgerows of the valley, the woods on the western hills, tyre stacks and trees."""
import numpy as np

from ..props import along_x

VALLEY = (-330.0, 230.0, 420.0, 480.0)  # x0, z0, x1, z1 of the valley floor and slopes
WOODS = (-560.0, -330.0, -380.0, 430.0)  # the wooded western hills
FARMS = ((-60, 380), (250, 392), (330, 250), (-230, 300))  # farmsteads in the valley, besides the one at the barn


def place_all(ctx, mill_axis_yaw: float, ditch_lines: list) -> None:
    windmills(ctx, mill_axis_yaw)
    start_area(ctx)
    village(ctx)
    canal(ctx)
    _flower_stalls(ctx)
    _orchard(ctx)
    _windbreaks(ctx)
    barn_farm(ctx)
    valley(ctx)
    corners(ctx)
    trees(ctx, ditch_lines)
    woods(ctx)


def windmills(ctx, axis_yaw: float) -> None:
    """A row of windmills along the canal's north bank and a few more on the rises of the polder."""
    p, water = ctx.props, ctx.world.waters[0]
    c, w = water.spline, water.spec
    for k, x in enumerate(np.arange(-330.0, 320.0, 72.0)):
        d = c.nearest(np.array([[x, -300.0]]))[0][0]
        q = c.point(d) + c.right(d) * -(w.half + w.bank + 9.0)
        p.place("windmill", "Windmills", q[0], q[2], p.face_road(q[0], q[2], 70.0) - axis_yaw, 1.15 if k == 4 else p.r(0.95, 1.1), 2.0)
    for x, z in ((140, -160), (-260, -140), (-60, -30), (250, -60), (-380, -200)):
        p.place("windmill", "Windmills", x, z, p.face_road(x, z, 70.0) - axis_yaw, p.r(0.9, 1.05), 2.0)


def start_area(ctx) -> None:
    p, road, f = ctx.props, ctx.world.main, ctx.world.finish
    s = road.spline

    def at(k: float, side: float, extra: float, prop: str, scale: float = 1.0):
        d = f + k
        q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra + p.footprint(prop, scale))
        return q[0], q[2]

    # Grandstands behind the fence on the north side, facing the start.
    for k in (-50.0, -39.0, -28.0):
        x, z = at(k, -1, 2.0, "grandstand", 1.6)
        p.place("grandstand", "Start", x, z, p.face_road(x, z), 1.6, 0.5)
    for k, prop, side, extra in ((-75, "cheese", -1, 0.8), (-12, "clog", -1, 1.2), (34, "cheese", -1, 0.8), (62, "cheese", -1, 0.8),
                                 (50, "clog", -1, 1.2), (20, "clog", 1, 1.2), (-20, "flower_stall", 1, 1.0), (66, "cheese", 1, 0.8)):
        x, z = at(k, side, extra, prop)
        p.place(prop, "Start", x, z, p.face_road(x, z) + p.r(-25, 25), 1.0, 0.3)
    for k in range(-70, 80, 12):
        for side in (-1, 1):
            if p.rng.random() < 0.7:
                x, z = at(k + p.r(-3, 3), side, 0.4, "tulips")
                p.place("tulips", "Start", x, z, p.face_road(x, z) + p.r(-10, 10), 1.0, 0.2)


def village(ctx) -> None:
    """Gabled houses with front gardens along both sides of the village street, lamps, and the church behind them."""
    p, road = ctx.props, ctx.world.main
    a, b, _ = next(zn for zn in road.zones if zn[2] == "village")
    s = road.spline
    n = 0
    for d in np.arange(a + 4, b - 4, 9.5):
        for side in (-1.0, 1.0):
            prop = ("house_a", "house_b")[n % 2]
            n += 1
            scale = p.r(0.9, 1.05)
            depth = p.sizes[prop][2] * scale * p.g
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 2.4 + depth / 2)
            if p.rng.random() < 0.14:
                p.place("bush", "Village", q[0], q[2], p.r(0, 360), p.r(1.2, 1.6), 0.3)
                continue
            if p.place(prop, "Village", q[0], q[2], p.face_road(q[0], q[2]), scale, -0.4):
                _front_garden(p, s.point(d), q, depth)
    for d in np.arange(a + 10, b - 6, 19.0):
        side = 1.0 if int(d / 19) % 2 else -1.0
        q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 0.9)
        lamp = p.place("street_lamp", "Village", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.2)
        if lamp:
            bulb = np.array(lamp["pos"]) - s.right(d) * side
            bulb[1] += p.sizes["street_lamp"][1] * lamp["scale"] * .85
            ctx.layout["bakedLights"].append({"pos": bulb.tolist(), "color": [1, .71, .35],
                                               "intensity": 4.5, "range": 10})
    mid = (a + b) / 2
    q = s.point(mid) + s.right(mid) * (float(road.barrier_at(mid)) + 24.0)
    p.place("church", "Village", q[0], q[2], p.face_road(q[0], q[2]), 1.3, 2.0)


def _front_garden(p, centre, house, depth: float) -> None:
    front = centre - house
    front[1] = 0
    front /= np.linalg.norm(front)
    q = house + front * (depth / 2 + 0.9)
    roll = p.rng.random()
    if roll < 0.3:
        p.place("tulips", "Village", q[0], q[2], p.face_road(q[0], q[2]), 0.9, 0.1)
    elif roll < 0.5:
        q2 = q + np.array([front[2], 0, -front[0]]) * 2.5
        p.place("bicycle", "Village", q2[0], q2[2], p.face_road(q2[0], q2[2]) + 90 + p.r(-10, 10), 1.0, 0.1)


def canal(ctx) -> None:
    """Houses along the canal's south bank, boats on it, a drawbridge further west and lamps on the quay."""
    p, water = ctx.props, ctx.world.waters[0]
    c, w = water.spline, water.spec
    for x in np.arange(-350.0, -215.0, 11.5):
        prop = ("house_a", "house_b")[int(p.rng.integers(2))]
        depth = p.sizes[prop][2] * p.g
        d = c.nearest(np.array([[x, -320.0]]))[0][0]
        q = c.point(d) + c.right(d) * (w.half + w.bank + 1.5 + depth / 2)
        t = c.point(d) - q
        p.place(prop, "Canal Houses", q[0], q[2], float(np.degrees(np.arctan2(t[0], t[2]))), p.r(0.9, 1.05), 1.0)
    for x in (-420.0, -250.0, -90.0, 60.0, 200.0, 300.0):
        d = c.nearest(np.array([[x, -320.0]]))[0][0]
        q = c.point(d) - c.right(d) * (w.half - 2.6)
        item = p.place("canal_boat", "Canal", q[0], q[2], along_x(c.tangent(d)), 1.4, force=True)
        if item:
            item["pos"][1] = w.level - 0.5
    d = c.nearest(np.array([[-180.0, -320.0]]))[0][0]
    q = c.point(d)
    item = p.place("drawbridge", "Canal", q[0], q[2], along_x(c.right(d)), 2.3, force=True)
    if item:
        item["pos"][1] = w.level - 0.3
    for x in np.arange(-346.0, -215.0, 23.0):
        d = c.nearest(np.array([[x, -320.0]]))[0][0]
        q = c.point(d) + c.right(d) * (w.half + 1.6)
        p.place("street_lamp", "Canal", q[0], q[2], 0.0, 1.0, 0.2, water_ok=True)


def _flower_stalls(ctx) -> None:
    """Striped awnings set back from the pennant poles, with the wooden clogs at the ends of the market."""
    p, road = ctx.props, ctx.world.main
    s = road.spline
    for x, z in ((246, 24), (-108, 30)):
        d = s.nearest(np.array([x, z]))[0][0]
        for side in (-1, 1):
            for delta in (-24, -15, -7, 7, 15, 24):
                name = "clog" if abs(delta) == 24 else "flower_stall"
                k = d + delta
                offset = 6.5 if name == "clog" else 4
                q = s.point(k) + s.right(k) * side * (float(road.barrier_at(k)) + offset)
                p.place(name, "Bulb Market", q[0], q[2], p.face_road(q[0], q[2]), 1.15, 0.1)


def _orchard(ctx) -> None:
    """Stagger the trees so a kart can swing round either side of each row or cut across the grass between rows."""
    p, road = ctx.props, ctx.world.main
    a, b, _ = next(zone for zone in road.zones if zone[2] == "orchard")
    for d, side in zip(np.linspace(a + 24, b - 24, 6), (-1, 1, 1, -1, 1, -1)):
        c, r = road.spline.point(d), road.spline.right(d)
        q = c + r * side * 23
        p.place("tree_round", "Orchard", q[0], q[2], d, 0.86)
        q = c - r * side * 38
        p.place("haybale", "Orchard", q[0], q[2], d, 1.2)
    # Keep the scatter passes out of the alleys on both sides.
    for d in np.arange(a, b, 11):
        for side in (-1, 1):
            q = road.spline.point(d) + road.spline.right(d) * side * 28
            p.occupied.append((q[0], q[2], 15))


def _windbreaks(ctx) -> None:
    """Field corners on the sightlines from both approaches. A milk churn peeks out just past the poplars."""
    p = ctx.props
    for x, z, hand in ((70, 304, 1), (203, 301, -1), (172, 416, -1), (-171, 416, 1)):
        p.place("bush", "Windbreaks", x, z, 35, 2.1, 0.2)
        back = 1 if z < 350 else -1
        p.place("tree_poplar", "Windbreaks", x - hand * 6, z + back * 4, 70, 1.1, 0.2)
        p.place("bush", "Windbreaks", x + hand * 7, z + back * 2, 80, 1.65, 0.2)
        p.place("tree_round", "Windbreaks", x, z + back * 11, 150, 0.86, 0.2)
        p.place("milk_cans", "Windbreaks", x - hand * 6, z + back, 35, 1.0, 0.2)


def barn_farm(ctx) -> None:
    """The farmstead round the barn the shortcut runs through, with hay, milk cans and a tractor."""
    p = ctx.props
    sc = ctx.world.road("Shortcut")
    s = sc.spline
    mid = s.length * 0.5
    c, r = s.point(mid), s.right(mid)
    q = c + r * (float(sc.barrier_at(mid)) + 15.0)
    p.place("farmhouse", "Farm", q[0], q[2], p.face_road(q[0], q[2]), 1.1, 1.0)
    for k in range(3):
        q = c + r * (float(sc.barrier_at(mid)) + 5.2) + s.tangent(mid) * (k * 2.4 - 24)
        p.place("milk_cans", "Farm", q[0], q[2], p.r(0, 360), 1.0, 0.2)
    p.along_road(sc, "haybale", "Farm", 9.0, 1.6, (0.9, 1.1), 0.3, start=6.0, end=s.length * 0.3, face=False)
    d = s.length * 0.75
    q = s.point(d) - s.right(d) * (float(sc.barrier_at(d)) + 4.5)
    p.place("tractor", "Farm", q[0], q[2], p.face_road(q[0], q[2]) + 70, 1.0, 0.5)


def valley(ctx) -> None:
    """Farmsteads with hay round them, cows grazing all over the valley floor, sheep higher up the slopes, and
    hedgerows of bushes and poplars between the pastures."""
    p, world, terrain = ctx.props, ctx.world, ctx.terrain
    for fx, fz in FARMS:
        p.place("farmhouse", "Valley Farms", fx, fz, p.face_road(fx, fz), p.r(1.0, 1.15), 2.0)
        p.place("barn", "Valley Farms", fx + 16.0, fz + p.r(-8, 8), p.face_road(fx + 16, fz), p.r(1.0, 1.1), 2.0)
        for _ in range(8):
            a = p.r(0, 2 * np.pi)
            p.place("haybale", "Valley Farms", fx + 8 + np.cos(a) * p.r(10, 20), fz + np.sin(a) * p.r(10, 20), p.r(0, 360),
                    p.r(0.9, 1.15), 0.5)

    def pasture(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return terrain.normal_at(q)[0][1] > 0.93 and world.clearance(q)[0] > 4.0

    def slope(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return 0.8 < terrain.normal_at(q)[0][1] < 0.96 and world.clearance(q)[0] > 4.0

    for hx, hz in ((-150, 330), (0, 336), (120, 360), (160, 330), (320, 360), (-280, 280), (60, 410), (230, 420)):
        for _ in range(14):
            x, z = hx + p.r(-35, 35), hz + p.r(-22, 22)
            if pasture(x, z):
                p.place("cow", "Cows", x, z, p.r(0, 360), p.r(0.95, 1.1), 1.0)

    def roadside(x: float, z: float) -> bool:
        return pasture(x, z) and world.clearance(np.array([[x, z]]))[0] < 30.0

    dairy = world.road("Dairy")
    p.along_road(dairy, "milk_cans", "Dairy", 44, 1.5, (1.0, 1.2), .2, start=80, end=dairy.spline.length - 80)
    p.along_road(dairy, "haybale", "Dairy", 21, 2.0, (.95, 1.3), .2, start=91, end=dairy.spline.length - 80)
    p.scatter("cow", "Cows", 55, VALLEY, (0.95, 1.1), 1.5, roadside)
    p.scatter("cow", "Cows", 40, VALLEY, (0.95, 1.1), 1.5, pasture)
    p.scatter("sheep", "Sheep", 60, VALLEY, (0.9, 1.1), 1.0, slope)
    for _ in range(14):
        gx, gz = p.r(VALLEY[0], VALLEY[2]), p.r(VALLEY[1], VALLEY[3])
        for _ in range(int(p.rng.integers(3, 8))):
            p.place("tree_round", "Valley Trees", gx + p.r(-14, 14), gz + p.r(-14, 14), p.r(0, 360), p.r(0.8, 1.25), 1.0)
    for x0 in np.arange(-300.0, 420.0, 85.0):
        for z in np.arange(236.0, 420.0, 5.0):
            x = x0 + 4.0 * np.sin(z / 11.0)
            if p.rng.random() < 0.75:
                p.place("bush", "Hedgerows", x, z, p.r(0, 360), p.r(0.9, 1.4), 0.2)
            elif p.rng.random() < 0.4:
                p.place("tree_poplar", "Hedgerows", x, z, p.r(0, 360), p.r(0.85, 1.1), 0.5)
    river = world.waters[1]
    s, w = river.spline, river.spec
    for d in np.arange(0.0, s.length, 17.0):
        side = 1.0 if int(d / 17) % 2 else -1.0
        q = s.point(d) + s.right(d) * side * (w.half + w.bank + p.r(1.0, 4.0))
        p.place("willow", "River Willows", q[0], q[2], p.r(0, 360), p.r(0.85, 1.15), 1.0)


def corners(ctx) -> None:
    p, road = ctx.props, ctx.world.main
    s = road.spline
    last = -100.0
    for d in np.arange(0.0, s.length, 2.0):
        k = float(s.curvature(d))
        if abs(k) < 1 / 34 or d - last < 40 or road.zone(d).item() not in ("country", "woods"):
            continue
        if abs(float(s.curvature(d - 2))) > abs(k) or abs(float(s.curvature(d + 2))) > abs(k):
            continue
        last = d
        side = -1.0 if k > 0 else 1.0
        for j in range(-3, 4):
            dd = d + j * 2.6
            q = s.point(dd) + s.right(dd) * side * (float(road.barrier_at(dd)) + 1.1)
            p.place("tires", "Tire Stacks", q[0], q[2], p.r(0, 360), p.r(0.95, 1.05), 0.2)


def trees(ctx, ditch_lines: list) -> None:
    """Poplars along the canal, willows by the ditches, and round trees and bushes over the polder."""
    p, world = ctx.props, ctx.world
    water = world.waters[0]
    c, w = water.spline, water.spec
    for d in np.arange(0.0, c.length, 21.0):
        for side in (-1.0, 1.0):
            q = c.point(d) + c.right(d) * side * (w.half + w.bank + 2.2)
            p.place("tree_poplar", "Poplars", q[0], q[2], p.r(0, 360), p.r(0.9, 1.15), 3.0)
    for a, b in ditch_lines[::3]:
        a, b = np.array(a), np.array(b)
        length = np.linalg.norm(b - a)
        for t in np.arange(4.0, length, 15.0):
            q = a + (b - a) * t / length + np.array([(b - a)[1], -(b - a)[0]]) / length * 2.6
            p.place("willow", "Willows", q[0], q[1], p.r(0, 360), p.r(0.85, 1.15), 2.5)

    def low(x: float, z: float) -> bool:
        return world.natural(np.array([[x, z]]))[0] < 40 and world.water_distance(np.array([[x, z]]))[0] > 9

    (x0, z0), (wd, ht) = world.track.terrain_min, world.track.terrain_size
    area = (x0 + 40, z0 + 40, x0 + wd - 40, z0 + ht - 40)
    p.scatter("tree_round", "Trees", 135, area, (0.8, 1.3), 6.0, low)
    p.scatter("bush", "Bushes", 120, area, (0.8, 1.5), 1.5, lambda x, z: world.clearance(np.array([[x, z]]))[0] < 14)


def woods(ctx, cards: int = 2400) -> int:
    """The woods on the western hills: round trees and poplars close to the road and tree cards behind them, facing the
    road and thick enough that the road runs through forest."""
    p, world, terrain, rng = ctx.props, ctx.world, ctx.terrain, ctx.rng
    x0, z0, x1, z1 = WOODS

    def near(x: float, z: float) -> bool:
        return world.clearance(np.array([[x, z]]))[0] < 22.0

    p.scatter("tree_round", "Woods", 150, WOODS, (0.9, 1.35), 1.5, near)
    p.scatter("tree_poplar", "Woods", 60, WOODS, (0.9, 1.2), 1.0, near)
    mat = world.track.mat("TreeLine")
    placed = 0
    for _ in range(cards * 6):
        if placed >= cards:
            break
        x, z = rng.uniform(x0, x1), rng.uniform(z0, z1)
        q = np.array([[x, z]])
        clear = world.clearance(q)[0]
        if clear < 9.0 or not p.free(x, z, 2.0) or world.water_distance(q)[0] < 4.0:
            continue
        y = float(terrain.surface(q)[0])
        h = rng.uniform(9.0, 15.0)
        yaw = np.radians(p.face_road(x, z)) + rng.uniform(-0.4, 0.4)
        mesh = ctx.foliage.mesh("Woods", x, z)
        u0 = int(rng.integers(0, 3)) / 3
        shade = 0.78 + 0.16 * rng.random()
        mesh.card(mesh.slot(mat), np.array([x, y - 1.0, z]), h * 1.52 / 2, h, yaw, (u0, u0 + 1 / 3),
                  (shade * 0.94, shade, shade * 0.92))
        placed += 1
    return placed
