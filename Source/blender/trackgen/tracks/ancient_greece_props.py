# myoo-ignore: comments-in-file-header
"""Where Ancient Greece's buildings, props and plants go: the Agora with the Stoa and the Temple of Hephaestus, the
houses of the Plaka, the Odeon, the Propylaea, Parthenon, Erechtheion and Athena Promachos on the Acropolis, the
broken city wall at the trench, the vineyards and the olive grove, the stadium, the columns of Olympian Zeus and
Hadrian's Arch, the braziers, lanterns and the triremes out at sea, and the extras of the layout (fires, sounds,
movers, lighting). Offsets beside the roads are times Track.size like the props."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from ..meshdata import MeshData
from . import ancient_greece_buildings as bld

SHADE = {
    "ag_house": 0.42,
    "ag_house_b": 0.42,
    "ag_taverna": 0.4,
    "ag_olive": 0.33,
    "ag_cypress": 0.3,
    "ag_stall": 0.24,
    "ag_statue": 0.22,
    "ag_horse": 0.22,
    "ag_ruins": 0.18,
    "ag_chariot": 0.18,
    "ag_amphorae": 0.16,
    "ag_brazier": 0.14,
}
GROVE_ASPECT = 1.07  # one tree group's width over its height in ag_cut_grove (printed by the texture module)


@dataclass(frozen=True, slots=True)
class Sites:
    """The landmarks' places, from the track module."""

    knoll: tuple  # x, z, top radius and height of the knoll of the Temple of Hephaestus
    odeon: tuple  # centre of the Odeon's orchestra
    odeon_arch: tuple  # the road's archway through its stage building
    stadium: tuple  # centre of the stadium's curved end
    jump_at: tuple  # middle of the jump over the trench
    sea_level: float
    plateau_out: Callable  # distance outside the edge of the Acropolis plateau, for points (N, 2)


def place_all(ctx, sites: Sites) -> None:
    ctx.shade.update(SHADE)
    walls = MeshData("COL_Buildings", ["COL"])
    lanterns = MeshData("Lanterns", [])
    fires: list = []
    agora(ctx, sites, lanterns, fires)
    ctx.layout["movers"] = triremes(sites.sea_level)
    pottery(ctx)
    plaka(ctx, lanterns)
    odeon(ctx, sites, walls, fires)
    acropolis(ctx, sites, fires)
    trench(ctx, sites)
    _wine_press(ctx, walls)
    vineyards(ctx)
    stadium(ctx, sites, fires)
    olympieion(ctx, fires)
    climb_slopes(ctx)
    town(ctx)
    plants(ctx)
    ctx.details.append(lanterns)
    ctx.walls.append(walls)
    ctx.layout["campfires"] = fires
    # 10 braziers with smoke over each came to some 900 particles, almost twice the Low preset's budget for a frame.
    ctx.layout["campfireSmoke"] = False
    ctx.layout["lighting"] = {
        "minimum": 0.12,
        "sunShadowStrength": 0.78,
        "indirectIntensity": 0.9,
        "emitters": [
            {
                "label": "Lantern",
                "objectPattern": "Lanterns*",
                "materialPattern": "AG_Lantern*",
                "glowColor": [1.0, 0.72, 0.4],
                "glowBake": 3.0,
                "lights": "Point",
                "lightColor": [1.0, 0.72, 0.42],
                "lightIntensity": 2.3,
                "lightRange": 10.0,
                "offset": 0.3,
                "mergeDistance": 4.0,
            }
        ],
    }


def span(road, zone: str) -> tuple[float, float]:
    """Start and end of a zone along the road, the end past the start where it wraps over the loop's start."""
    a, b = next((a, b) for a, b, z in road.zones if z == zone)
    return a, a + (b - a) % road.spline.length


def beside(road, d: float, side: float, extra: float) -> np.ndarray:
    """Point extra metres beyond the barrier of road at d on side (+1 right, -1 left)."""
    s = road.spline
    return s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + extra)


def slots(ctx, name: str) -> bld.Slots:
    """A new details mesh for one landmark, so each is culled and lightmapped on its own."""
    mesh = MeshData(name, [])
    ctx.details.append(mesh)
    return bld.Slots(mesh, ctx.world.track.mat)


def brazier(ctx, fires: list, x: float, z: float, fire: bool = True, force: bool = True, y: float | None = None) -> None:
    """A bronze tripod brazier, with a fire in its bowl that glows at night. Those of the landmarks stand where they
    are put (force), just beyond the barriers or on a pillar (y)."""
    p = ctx.props
    item = p.place("ag_brazier", "Braziers", x, z, p.r(0, 360), 1.0, 0.3, force=force, y=y)
    if item and fire:
        bowl = item["pos"][1] + p.sizes["ag_brazier"][1] * item["scale"]
        fires.append([x, bowl, z])
        # The high braziers on the stadium piers throw light farther across the gate.
        ctx.layout.setdefault("bakedLights", []).append({
            "pos": [x, bowl + 1.2, z], "color": [1.0, 0.4, 0.1],
            "intensity": 6.0 if y is not None else 3.2, "range": 17 if y is not None else 11,
        })


def agora(ctx, sites: Sites, lanterns: MeshData, fires: list) -> None:
    """The Stoa of Attalos over the road, the Temple of Hephaestus on its knoll, and the market square round the grid:
    stalls with amphorae, statues, the bronze horse, braziers by the start and lanterns round the square."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    s = road.spline
    a, b = span(road, "stoa")
    hanging = bld.stoa(slots(ctx, "Stoa"), road, a, b, float(s.point(a)[1]))
    # Stagger the lights between the shop doors and the open colonnade.
    for i, q in enumerate(hanging):
        d = s.nearest(q[[0, 2]])[0][0]
        bld.hanging_lantern(lanterns, world.track.mat, q + s.right(d) * (5 if i % 2 else -9), g)
    for d in np.arange(a - 3.0 * g, b + 3.0 * g, 2.5 * g):
        for side, reach in ((1.0, 8.0), (-1.0, 3.0)):
            q = beside(road, d, side, reach * g / 2)
            p.occupied.append((float(q[0]), float(q[2]), reach * g / 2 + 1.0))
    kx, kz, kr, _ = sites.knoll
    sl = slots(ctx, "Hephaesteion")
    hb = bld.Basis((kx, 0.0, kz), (1.0, 0.0, 0.0))
    lo, hi = bld.foot_height(ctx.terrain, hb, 36.0, 18.0)
    half = bld.temple(sl, (kx, kz), (1.0, 0.0, 0.0), hi + 1.6, lo, 13, 6, 5.2, 10.5, 0.85, "doric")
    p.occupied.append((kx, kz, float(np.hypot(*half)) + 2.0))
    for ang in np.linspace(0, 2 * np.pi, 9, endpoint=False):
        x, z = kx + np.cos(ang) * (kr + 6.0), kz + np.sin(ang) * (kr + 6.0)
        p.place("ag_cypress", "Hephaesteion", x, z, p.r(0, 360), p.r(0.9, 1.1), 1.0)
    for ang in np.linspace(0.2, 2 * np.pi, 7, endpoint=False):
        x, z = kx + np.cos(ang) * (kr - 6.0), kz + np.sin(ang) * (kr - 6.0)
        p.place("ag_olive", "Hephaesteion", x, z, p.r(0, 360), p.r(0.8, 1.0), 0.5)
    a0, a1 = span(road, "agora")
    f = world.finish
    for side in (-1.0, 1.0):
        q = beside(road, f + 9.0 * g, side, 2.0 * g)
        brazier(ctx, fires, q[0], q[2])
    for d in np.arange(a0 + 14.0 * g, a1 - 6.0 * g, 13.0 * g):
        for side in (-1.0, 1.0):
            if abs(d - f) < 16.0 * g:
                continue
            q = beside(road, d + p.r(-3, 3) * g, side, p.r(3.0, 12.0) * g)
            item = p.place("ag_stall", "Market", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-15, 15), p.r(0.95, 1.1), 0.6)
            if item:
                off = np.array([p.r(-1, 1), 0.0, p.r(-1, 1)]) * 4.0 * g
                p.place("ag_amphorae", "Market", q[0] + off[0], q[2] + off[2], p.r(0, 360), p.r(0.9, 1.15), 0.2)
    for d, side, prop, scale in (
        (a0 + 30.0 * g, -1.0, "ag_horse", 1.0),
        (a0 + 70.0 * g, 1.0, "ag_statue", 0.9),
        (a1 - 24.0 * g, -1.0, "ag_statue", 0.9),
        (a1 - 50.0 * g, 1.0, "ag_horse", 0.9),
    ):
        q = beside(road, d, side, 20.0 * g)
        p.place(prop, "Agora Statues", q[0], q[2], p.face_road(q[0], q[2]), scale, 1.0)
    for d in np.arange(a0 + 6.0 * g, a1, 20.0 * g):
        for side in (-1.0, 1.0):
            q = beside(road, d, side, 26.0 * g)
            if world.clearance(q[[0, 2]][None])[0] > 1.0 and p.free(q[0], q[2], 1.0):
                q[1] = float(ctx.terrain.surface(q[[0, 2]][None])[0])
                bld.lantern_post(lanterns, world.track.mat, q, g)
                p.occupied.append((float(q[0]), float(q[2]), 0.6 * g))
    p.scatter(
        "ag_cypress",
        "Agora Trees",
        24,
        (-450, 260, -40, 420),
        (0.85, 1.15),
        4.0 * g,
        lambda x, z: world.clearance(np.array([[x, z]]))[0] > 30.0 * g,
    )


def pottery(ctx) -> None:
    """Each cart reaches both walls. Stagger the waits at the kilns and the crossing speeds."""
    yard = slots(ctx, "PottersYard")
    cart = MeshData("KilnCart", [])
    bld.kiln_cart(bld.Slots(cart, ctx.world.track.mat))
    collider = np.ptp(cart.v, axis=0).tolist()
    ctx.models["ag_movers"] = [cart]
    road = ctx.world.main
    # All three crossings lie on the straight, level, full-width stretch of cobbles.
    for i, (z, wait, crossing) in enumerate(((96, 0.4, 2.6), (18, 1.45, 2.2), (-60, 0.85, 3.0))):
        side = 1 if i % 2 == 0 else -1
        d = road.spline.nearest(np.array([-565, z]))[0][0]
        x, y, _ = road.spline.point(d)
        half = float(road.barrier_at(d)) - 0.45 * ctx.world.track.size
        travel = half - collider[0] / 2
        foot = (x + side * 24, y, z)
        bld.kiln(yard, bld.Basis(foot, (-side, 0, 0)))
        ctx.props.occupied.append((foot[0], z, 7.5))
        for dz in (-1.6, 1.6):
            yard.mesh.box(yard.get("Glaze"), (x, y + 0.025, z + dz),
                          (half, 0, 0), (0, 0.03, 0), (0, 0, 0.14))
        far = wait + crossing
        back = far + 0.7
        period = back + crossing
        keys = [[t, x + side * travel * end, y + 0.055, z, 0, 0, 0, 1]
                for t, end in ((0, 1), (wait, 1), (far, -1), (back, -1), (period, 1))]
        ctx.layout["movers"].append({
            "name": f"KilnCart{i + 1}", "model": "ag_movers", "object": cart.name,
            "period": period, "keys": keys, "hazard": "Touch", "aiAvoids": True, "collider": collider,
            "sound": "ag_cart.ogg", "soundVolume": 0.6, "soundRange": [3, 28],
        })


def plaka(ctx, lanterns: MeshData) -> None:
    """The houses of the Plaka shoulder to shoulder along both sides of its lanes, tavernas among them, a second row
    behind, and lanterns on posts along the walls."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    a, b = span(road, "plaka")
    rows = ("ag_house", "ag_house_b", "ag_house", "ag_taverna", "ag_house_b", "ag_house", "ag_house", "ag_taverna")
    for side in (-1.0, 1.0):
        d, k = a + 4.0 * g, 0 if side > 0 else 3
        while d < b - 4.0 * g:
            prop = rows[k % len(rows)]
            k += 1
            scale = p.r(0.95, 1.05)
            rad = p.footprint(prop, scale)
            q = beside(road, d + rad, side, 0.6 * g + rad)
            p.place(prop, "Plaka", q[0], q[2], p.face_road(q[0], q[2]), scale, 0.3)
            d += 2 * rad + p.r(0.8, 2.4) * g
    for d in np.arange(a + 20.0 * g, b, 34.0 * g):
        for side in (-1.0, 1.0):
            q = beside(road, d + p.r(-6, 6) * g, side, p.r(16.0, 22.0) * g)
            prop = ("ag_house", "ag_house_b")[int(p.rng.integers(2))]
            p.place(prop, "Plaka Back", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-20, 20), p.r(0.9, 1.1), 0.5)
    for d in np.arange(a + 10.0 * g, b, 17.0 * g):
        side = 1.0 if int(d / (17.0 * g)) % 2 else -1.0
        q = beside(road, d, side, 0.5 * g)
        if p.free(q[0], q[2], 0.4 * g):
            q[1] = float(ctx.terrain.surface(q[[0, 2]][None])[0])
            bld.lantern_post(lanterns, world.track.mat, q, g)
            p.occupied.append((float(q[0]), float(q[2]), 0.5 * g))


def odeon(ctx, sites: Sites, walls: MeshData, fires: list) -> None:
    """The Odeon with braziers either side of its archway and statues by the passage out."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    s = road.spline
    d = float(s.nearest(np.array(sites.odeon_arch))[0][0])
    bld.odeon(slots(ctx, "Odeon"), walls, road, sites.odeon, float(s.point(d)[1]), d)
    cx, cz = sites.odeon
    p.occupied.append((cx - 10.0, cz, 112.0))
    for side in (-1.0, 1.0):
        q = beside(road, d - 9.0 * g, side, 1.5 * g)
        brazier(ctx, fires, q[0], q[2])
    a, b = span(road, "passage")
    for side in (-1.0, 1.0):
        q = beside(road, b + 6.0 * g, side, 2.5 * g)
        p.place("ag_statue", "Odeon", q[0], q[2], p.face_road(q[0], q[2]), 0.9, 0.5, force=True)


def acropolis(ctx, sites: Sites, fires: list) -> None:
    """The Propylaea across the road onto the summit, the Parthenon south of the road and the Erechtheion north of it,
    the bronze Athena Promachos, the horse monument by the gate, braziers and ruins on the plateau."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    s = road.spline
    a, b = span(road, "propylaea")
    sl = slots(ctx, "Propylaea")
    bld.propylaea(sl, ctx.terrain, road, a, b)
    mid = s.point((a + b) / 2)
    p.occupied.append((float(mid[0]) - 10.0, float(mid[2]), 62.0))
    pb = bld.Basis((28.0, 0.0, -27.0), (1.0, 0.0, 0.0))
    lo, hi = bld.foot_height(ctx.terrain, pb, 56.0, 28.0)
    half = bld.temple(slots(ctx, "Parthenon"), (28.0, -27.0), (1.0, 0.0, 0.0), hi + 2.0, lo, 17, 8, 6.4, 16.5, 1.45, "doric")
    p.occupied.append((28.0, -27.0, float(half[0])))
    eb = bld.Basis((-58.0, 0.0, 63.0), (1.0, 0.0, 0.0))
    lo, hi = bld.foot_height(ctx.terrain, eb, 23.0, 14.0)
    reach = bld.erechtheion(slots(ctx, "Erechtheion"), ctx.terrain, (-58.0, 63.0), (1.0, 0.0, 0.0), hi + 1.2)
    p.occupied.append((-58.0, 63.0, float(np.hypot(*reach))))
    p.place("ag_statue", "Athena Promachos", -128.0, 47.0, p.face_road(-128.0, 47.0, 40.0), 3.6, 0.5)
    q = beside(road, a - 18.0 * g, -1.0, 3.0 * g)
    p.place("ag_horse", "Propylaea", q[0], q[2], p.face_road(q[0], q[2]), 1.5, 0.5)
    for side in (-1.0, 1.0):
        q = beside(road, b + 5.0 * g, side, 1.2 * g)
        brazier(ctx, fires, q[0], q[2])
    sa, sb = span(road, "summit")
    for d in np.arange(sa + 30.0 * g, sb, 34.0 * g):
        for side in (-1.0, 1.0):
            q = beside(road, d, side, 1.4 * g)
            brazier(ctx, fires, q[0], q[2], fire=False, force=False)

    def inside(margin: float):
        return lambda x, z: float(sites.plateau_out(np.array([[x, z]]))[0]) < -margin

    p.scatter("ag_ruins", "Summit Ruins", 18, (-170, -80, 190, 90), (0.8, 1.3), 2.0 * g, inside(6.0))
    p.scatter("ag_statue", "Summit Statues", 5, (-150, -80, 190, 90), (0.8, 1.0), 4.0 * g, inside(8.0))


def trench(ctx, sites: Sites) -> None:
    """The broken city wall either side of the road at the trench, ruins in the trench and on its edges."""
    world, p = ctx.world, ctx.props
    road = world.main
    jump = world.jumps[0]
    bar = float(road.barrier_at(jump.centre))
    spans = ((bar + 1.0, bar + 14.0, 3.0), (bar + 14.0, bar + 30.0, 6.5), (bar + 30.0, bar + 52.0, 8.0))
    sl = slots(ctx, "CityWall")
    bld.city_wall(sl, ctx.terrain, road, jump.b + jump.spec.ramp + 6.0, spans)
    s = road.spline
    d = jump.b + jump.spec.ramp + 6.0
    for side in (-1.0, 1.0):
        for b0, b1, _ in spans:
            q = s.point(d) + s.right(d) * side * (b0 + b1) / 2
            p.occupied.append((float(q[0]), float(q[2]), (b1 - b0) / 2 + 3.0))
    water = world.waters[0]
    for along in np.linspace(12.0, water.spline.length - 12.0, 6):
        c = water.spline.point(along)
        if abs(float(np.hypot(c[0] - sites.jump_at[0], c[2] - sites.jump_at[1]))) < bar + 10.0:
            continue
        p.place(
            "ag_ruins",
            "Trench",
            c[0] + p.r(-2, 2),
            c[2],
            p.r(0, 360),
            p.r(0.9, 1.2),
            0.0,
            force=True,
            water_ok=True,
            y=water.spec.bed - 0.2,
        )
    p.scatter(
        "ag_ruins",
        "Trench Edge",
        8,
        (330, 140, 460, 310),
        (0.8, 1.2),
        1.0,
        lambda x, z: 2.0 < float(water.distance(np.array([[x, z]]))[0]) - water.spec.half < 20.0,
    )


def _wine_press(ctx, walls: MeshData) -> None:
    """Vine-covered stone sheds at both ends of the grove and a ruined press in the middle of the vineyard."""
    sl = slots(ctx, "WinePress")
    mesh = sl.mesh
    east, up, north = np.eye(3)
    p = ctx.props
    # Stagger the ends of the courses so the sheds break up into fallen stone beside the olives.
    for x, z, along, heights in (
        (506, 265, east * 0.6 + north * 0.8, (5.5, 8, 8, 7, 4.5, 2)),
        (503, 271, north, (4, 6, 8, 8, 6, 4)),
        (484, 415, east * 0.6 - north * 0.8, (5.5, 8, 8, 7, 4.5, 2)),
    ):
        across = np.cross(up, along)
        for k, height in enumerate(heights):
            q = np.array([x, 0, z]) + along * (5 * k)
            q[1] = ctx.terrain.surface(q[[0, 2]][None])[0] - 0.6
            centre = q + up * (height / 2)
            for part, slot in ((mesh, sl.ashlar), (walls, 0)):
                part.box(slot, centre, along * 2.5, up * (height / 2), across * 1.5, uv_scale=4)
            mesh.box(sl.marbleblock, q + up * (height + 0.2), along * 2.5, up * 0.2, across * 1.65, uv_scale=4)
            p.occupied.append((q[0], q[2], 3.6))
            for side in (-1, 1):
                foot = q + up * 0.5 + across * side * 1.6
                mesh.card(sl.get("Vines"), foot, 2.5, min(height, 4.5), np.arctan2(-along[2], along[0]))
    for x, z in ((501, 265), (480, 413)):
        p.place("ag_amphorae", "Wine Press", x, z, 45, 1.1, force=True)
    # A lintel survives on the middle pair. Drive either side or thread the wide bay underneath it.
    feet = np.array([[633., 0, z] for z in (300, 319, 345, 364)])
    feet[:, 1] = ctx.terrain.surface(feet[:, [0, 2]]) - 0.5
    for foot, height in zip(feet, (3.7, 11.5, 11.5, 5.5)):
        bld.column(sl, foot, height, 1.9)
        walls.box(0, foot + up * (height / 2), east * 1.8, up * (height / 2), north * 1.8)
        p.occupied.append((foot[0], foot[2], 4))
    mesh.beam(sl.ashlar, feet[1] - north * 2, feet[2] + north * 2, 4.5, 11.4, 2.5, 4)
    for x, z in ((621, 299), (645, 365), (638, 318)):
        p.place("ag_ruins", "Wine Press", x, z, 20, 1.4)
    # Keep both the east and west lines and the gap under the lintel clear of scattered trees and vine cards.
    for x in (606, 660):
        p.occupied.extend((x, z, 10) for z in range(256, 426, 12))
    p.occupied.extend((x, 332, 8) for x in range(577, 692, 10))


def vineyards(ctx) -> None:
    """Rows of vines on the hills round the vineyard road, old olive trees along the grove route and through the
    grove, cypresses lining the main road, and the cicadas in the trees."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    grove = world.road("Grove")
    gs = grove.spline
    p.along_road(grove, "ag_olive", "Olive Grove Lane", 9.0 * g, 1.8 * g, (0.8, 1.1), 1.5, start=4.0 * g,
                 end=gs.length - 4.0 * g, face=False)

    def in_grove(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return float(gs.nearest(q)[1][0]) < 28.0 and world.clearance(q)[0] > 3.0 * g

    p.scatter("ag_olive", "Olive Grove", 40, (440, 200, 720, 470), (0.8, 1.2), 2.5 * g, in_grove)
    road = world.main
    a, b = span(road, "vines")
    for d in np.arange(a + 8.0 * g, b, 16.0 * g):
        q = beside(road, d, 1.0, 2.0 * g)
        p.place("ag_cypress", "Vineyard Cypresses", q[0], q[2], p.r(0, 360), p.r(0.9, 1.1), 0.5)
    _vine_rows(ctx)
    sounds = ctx.layout.setdefault("sounds", [])
    for d in np.linspace(gs.length * 0.2, gs.length * 0.8, 3):
        q = gs.point(d)
        sounds.append(
            {
                "clip": "ag_cicadas.ogg",
                "pos": [float(q[0]), float(q[1]) + 4.0, float(q[2])],
                "volume": 0.55,
                "full": 14.0,
                "fade": 70.0,
            }
        )


def _vine_rows(ctx) -> int:
    """Vine rows as cut-out cards running east to west across the vineyard hills, broken where a road, a tree or the
    olive grove is in the way."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    terrain, foliage = ctx.terrain, ctx.foliage
    gs = world.road("Grove").spline
    seg, height = 7.0 * g, 1.6 * g
    count = 0
    for z in np.arange(150.0, 500.0, 5.5 * g):
        for x in np.arange(420.0, 760.0, seg):
            a, b = np.array([x, z]), np.array([x + seg, z])
            ends = np.array([a, (a + b) / 2, b])
            if world.clearance(ends).min() < 3.0 * g or float(gs.nearest(ends)[1].min()) < 34.0:
                continue
            if any(not p.free(q[0], q[1], 1.5 * g) for q in ends) or terrain.capped(ends).any():
                continue
            hs = terrain.surface(ends)
            if hs.max() - hs.min() > 1.6 or hs.min() > 20.0:
                continue
            mesh = foliage.mesh("Vines", x, z)
            mesh.card(
                mesh.slot(world.track.mat("Vines")),
                np.array([x + seg / 2, hs.min() - 0.1, z]),
                seg / 2,
                height,
                0.0,
                (0.0, seg / (6.0 * g)),
                (0.95, 1.0, 0.95),
            )
            count += 1
    return count


def stadium(ctx, sites: Sites, fires: list) -> None:
    """The marble horseshoe of the stadium, the spine down the middle of the arena with chariots and statues, braziers
    at the gate."""
    p = ctx.props
    sx, sz = sites.stadium
    sl = slots(ctx, "Stadium")
    ground = 4.0
    bld.stadium(sl, ctx.terrain, sites.stadium, sx, 452.0, ground)
    # The quickest line switches lanes on each straight. Diamonds read the same in reverse.
    pads = []
    for side in (-1, 1):
        for z, lane in ((495, 1), (569, -1)):
            x = sx + side * (26 + lane * 5)
            bld.prize_pad(sl, bld.Basis((x, ground, z), (0, 0, 1)), side * lane)
            pads.append({"kind": "Boost", "centre": [x, ground + 1, z], "size": [8, 4, 13],
                         "yaw": 180 if side < 0 else 0})
    ctx.layout["zones"] = pads
    spine = bld.Basis((sx, 0.0, 522.0), (0.0, 0.0, 1.0))
    bld.spina(sl, spine, 120.0, ground)
    for z, prop, yaw in ((480.0, "ag_chariot", 0.0), (540.0, "ag_statue", 90.0), (565.0, "ag_chariot", 180.0)):
        p.place(prop, "Stadium Spine", sx, z, yaw, 1.0, 0.0, force=True, y=ground + 0.7)
    p.occupied.append((sx, 522.0, 8.0))
    for x in (sx - 44.0, sx + 44.0):
        for z in np.arange(470.0, sz, 30.0):
            p.occupied.append((x + np.sign(x - sx) * 20.0, z, 26.0))
    p.occupied.append((sx, sz, 86.0))
    for x in (sx - 44.8, sx + 44.8):
        brazier(ctx, fires, x, 452.0, y=ground + 13.5)


def olympieion(ctx, fires: list) -> None:
    """The giant columns of the Temple of Olympian Zeus either side of the road with fallen drums beside them, and
    Hadrian's Arch where the road comes into the Agora."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    s = road.spline
    a, b = span(road, "zeus")
    d0 = a + 0.28 * (b - a)
    d1 = d0 + 100.0
    sl = slots(ctx, "Olympieion")
    ground = float(s.point((d0 + d1) / 2)[1])
    fallen = bld.zeus_columns(sl, road, d0, d1, ground)
    for q in fallen[:3]:
        bld.fallen_column(sl, ctx.terrain, q, s.tangent(float(s.nearest(q[[0, 2]][None])[0][0])), 6, 1.35)
    for d in np.arange(d0 - 6.0, d1 + 6.0, 4.0):
        for side in (-1.0, 1.0):
            for off in (4.0, 12.0):
                q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + off)
                p.occupied.append((float(q[0]), float(q[2]), 4.0))
    x0, x1 = span(road, "arch")
    depth = bld.arch(slots(ctx, "HadriansArch"), road, (x0 + x1) / 2, float(s.point((x0 + x1) / 2)[1]))
    for side in (-1.0, 1.0):
        q = beside(road, (x0 + x1) / 2, side, 4.0 * g)
        p.occupied.append((float(q[0]), float(q[2]), 10.0 * g))
        q = beside(road, x0 - depth - 4.0 * g, side, 1.5 * g)
        brazier(ctx, fires, q[0], q[2])
    for d in np.arange(a + 10.0 * g, d0, 14.0 * g):
        for side in (-1.0, 1.0):
            q = beside(road, d, side, 2.0 * g)
            p.place("ag_cypress", "Olympieion", q[0], q[2], p.r(0, 360), p.r(0.9, 1.1), 0.5)


def town(ctx) -> None:
    """Houses of the town in small groups with their olive trees on the plain north of the Acropolis, between the
    Agora and the vineyards, and south of the Odeon towards the shore."""
    world, p, terrain = ctx.world, ctx.props, ctx.terrain
    g = world.track.size

    def plain(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return world.clearance(q)[0] > 4.0 * g and 1.5 < terrain.surface(q)[0] < 7.0 and terrain.normal_at(q)[0, 1] > 0.94

    for area, count in (
        ((-280.0, 130.0, 330.0, 320.0), 26),
        ((-200.0, 380.0, 200.0, 470.0), 8),
        ((-640.0, -420.0, -300.0, -330.0), 6),
        ((-720.0, -300.0, -650.0, 330.0), 9),
        ((-260.0, -400.0, 520.0, -200.0), 16),
    ):
        for _ in range(count):
            x, z = p.r(area[0], area[2]), p.r(area[1], area[3])
            if not plain(x, z):
                continue
            prop = ("ag_house", "ag_house_b", "ag_house")[int(p.rng.integers(3))]
            if p.place(prop, "Town", x, z, p.face_road(x, z) + p.r(-30, 30), p.r(0.9, 1.1), 2.0):
                ox, oz = x + p.r(-14, 14) * g, z + p.r(-14, 14) * g
                tree = "ag_olive" if p.rng.random() < 0.6 else "ag_cypress"
                if plain(ox, oz):
                    p.place(tree, "Town Trees", ox, oz, p.r(0, 360), p.r(0.8, 1.1), 1.0)


def climb_slopes(ctx) -> None:
    """Cypresses and olives on the slopes of the rock between the hairpins and down its north-east side."""
    world, p, g = ctx.world, ctx.props, ctx.world.track.size
    road = world.main
    for zone, step in (("climb", 15.0), ("descent", 13.0)):
        a, b = span(road, zone)
        for d in np.arange(a + 6.0 * g, b, step * g):
            side = -1.0 if p.rng.random() < 0.5 else 1.0
            prop = "ag_cypress" if p.rng.random() < 0.6 else "ag_olive"
            q = beside(road, d, side, p.r(1.5, 5.0) * g)
            p.place(prop, "Rock Slopes", q[0], q[2], p.r(0, 360), p.r(0.8, 1.1), 0.5)


def plants(ctx) -> None:
    """Oleander bushes beside the roads, tufts of dry grass on the open ground, single cypresses and olives on the
    plain and the bands of the olive groves on the hills at the edge."""
    world, terrain, foliage, rng = ctx.world, ctx.terrain, ctx.foliage, ctx.rng
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    pts = np.stack([rng.uniform(x0 + 20, x0 + w - 20, 9000), rng.uniform(z0 + 20, z0 + h - 20, 9000)], 1)
    clear = world.clearance(pts)
    dry = terrain.surface(pts) > 1.5
    scrub = (2.4, 3.6)
    near = pts[(clear > scrub[1] * world.track.size / 2 + 1.0) & (clear < 14.0) & dry]
    near = near[[ctx.props.free(x, z, 1.5) for x, z in near]][:900]
    foliage.clumps("Scrub", "Scrub", near, scrub, (1.8, 3.0))
    far = pts[(clear > 14.0) & dry][:1600]
    far = far[[ctx.props.free(x, z, 1.0) for x, z in far]]
    foliage.clumps("Tufts", "Tuft", far, (1.4, 2.2), (0.8, 1.3))
    p = ctx.props

    def open_ground(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return world.clearance(q)[0] > 12.0 and terrain.surface(q)[0] > 1.5 and terrain.normal_at(q)[0, 1] > 0.85

    p.scatter("ag_cypress", "Cypresses", 70, (x0 + 40, z0 + 40, x0 + w - 40, z0 + h - 40), (0.8, 1.2), 3.0, open_ground)
    p.scatter("ag_olive", "Olives", 60, (x0 + 40, z0 + 40, x0 + w - 40, z0 + h - 40), (0.8, 1.2), 3.0, open_ground)
    hx, hz = w / 2 - 50.0, h / 2 - 40.0

    def distant_grove(across: np.ndarray) -> np.ndarray:
        # The eastern bands cross the vineyard bend. Keep the full card, including its tips, beyond the rails.
        return (terrain.surface(across) > 4.0) & (world.bound_clearance(across) > 20.0)

    foliage.tree_bands(
        "Grove", ((hx + 30.0, hz + 26.0, 12.0), (hx, hz, 11.0), (hx - 30.0, hz - 26.0, 9.0)), GROVE_ASPECT, distant_grove
    )

    def hillside(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return terrain.surface(q)[0] > 12.0 and terrain.normal_at(q)[0, 1] > 0.9 and world.clearance(q)[0] > 30.0

    p.scatter("ag_house", "Hill Houses", 12, (x0 + 10, z0 + 10, x0 + w - 10, z0 + h - 10), (1.0, 1.25), 6.0, hillside)


def triremes(sea_level: float) -> list:
    """Triremes rowing slow loops out at sea, each a cosmetic mover on its own course."""
    out = []
    courses = (
        (-520.0, 520.0, -620.0, 70.0, 0.0),
        (-640.0, 300.0, -760.0, 90.0, 0.35),
        (-200.0, 700.0, -900.0, 80.0, 0.6),
        (-800.0, -100.0, -980.0, 60.0, 0.15),
    )
    for k, (xa, xb, z, width, phase) in enumerate(courses):
        corners = [
            (xa, z),
            (xb, z),
            (xb + width * 0.5, z - width * 0.5),
            (xb, z - width),
            (xa, z - width),
            (xa - width * 0.5, z - width * 0.5),
        ]
        pts = np.array(corners + corners[:1], float)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        dist = np.concatenate([[0.0], np.cumsum(seg)])
        speed = 9.0  # design metres a second, 4.5 m/s in the game
        period = float(dist[-1] / speed)
        shift = phase * dist[-1]
        stops = np.unique(np.concatenate([(dist - shift) % dist[-1], [0.0]]))
        keys = []
        for st in np.concatenate([stops, [dist[-1]]]):
            along = (st + shift) % dist[-1]
            x = float(np.interp(along, dist, pts[:, 0]))
            zz = float(np.interp(along, dist, pts[:, 1]))
            keys.append([round(st / speed, 3), x, sea_level - 0.6, zz])
        out.append(
            {
                "name": f"Trireme{k + 1}",
                "prefab": "ag_trireme",
                "period": round(period, 3),
                "keys": keys,
                "hazard": None,
                "aiAvoids": False,
            }
        )
    return out
