# myoo-ignore: comments-in-file-header
"""Tulip Valley: a long country circuit from the Dutch polder up into a green valley with cows, a river and farms.

The main loop runs counter-clockwise seen from above. The grid stands on the start straight along the south of the
polder, heading east. The road follows the canal past a row of windmills, jumps the canal where the drawbridge is up
and runs north through the village. It turns west across the tulip fields, climbs the pass into the valley and runs
east along its floor between the pastures and the river (the barn shortcut cuts through the farm there). At the head
of the valley it climbs to the balcony road along the northern slope, high above the cows, and runs back west. From
the top of the valley it winds down through the woods on the western hills to the polder and the start.
"""
import numpy as np

from ..meshdata import MeshData
from ..track import CoverSpec, JumpSpec, RoadSpec, Track, WaterSpec, side_uv, smooth
from . import tulip_props

COLOURS = ("red", "yellow", "pink", "orange", "purple")
FIELD_SLOT = 3  # ground material index of the first tulip field colour
# Tulip rows and the ditches, sized like the props (times Track.size).
ROW_SPACING = 0.9 * Track.size
ROW_HEIGHT = 0.7 * Track.size
ROW_SEGMENT = 6.0
ROW_TILE = 2.6 * Track.size
DITCH_HALF = 1.1 * Track.size
CANAL_Z = -300.0  # the canal runs east and west along the south of the polder


def valley_floor(x):
    """Height of the valley floor along it, rising gently towards the head of the valley in the west."""
    x = np.asarray(x, float)
    return 6.0 + 8.0 * smooth((350.0 - x) / 650.0) + 10.0 * smooth((-250.0 - x) / 200.0)


def _floor(x, z, lift=0.9, half=7.0):
    return (x, z, float(valley_floor(x)) + lift, half)


# Main loop as (x, z, road height, half width), counter-clockwise from the start straight.
LAYOUT = (
    # The start straight along the south of the polder, heading east.
    (-380, -410, 0.0, 7.5), (-300, -412, 0.0, 7.5), (-220, -410, 0.0, 7.5), (-140, -406, 0.0, 7.5),
    # Along the canal past the windmills.
    (-70, -392, 0.0, 7.0), (0, -370, 0.0, 7.0), (70, -356, 0.0, 7.0), (150, -360, 0.0, 7.0), (230, -352, 0.0, 7.0),
    (300, -356, 0.0, 7.0), (346, -346, 0.0, 7.0),
    # Over the canal, jumping the raised drawbridge, and north through the village.
    (378, -326, 0.0, 7.0), (392, -300, 0.0, 7.0), (398, -262, 0.0, 7.0), (404, -200, 0.4, 6.5), (412, -140, 0.6, 6.5),
    (404, -80, 0.8, 6.5), (410, -24, 0.8, 6.5),
    # West across the tulip fields.
    (392, 28, 0.6, 7.0), (340, 50, 0.4, 7.0), (270, 38, 0.3, 7.0), (200, 58, 0.3, 7.0), (130, 42, 0.3, 7.0),
    (60, 60, 0.3, 7.0), (-10, 44, 0.3, 7.0), (-80, 62, 0.3, 7.0), (-150, 48, 0.4, 7.0), (-212, 64, 0.8, 7.0),
    # Up the pass into the valley.
    (-258, 96, 2.0, 7.0), (-276, 146, 5.5, 7.0), (-262, 196, 9.5, 7.0), (-226, 236, 12.5, 7.0),
    # East along the valley floor, round the farm (the shortcut runs through its barn).
    _floor(-170, 262), _floor(-100, 280), _floor(-30, 296), _floor(40, 300), _floor(90, 262), _floor(150, 244),
    _floor(206, 280), _floor(260, 304), _floor(320, 300), _floor(372, 308),
    # Up to the balcony road at the head of the valley.
    (420, 330, 9.0, 7.0), (444, 370, 12.5, 7.0), (430, 410, 16.5, 7.0), (390, 432, 20.0, 7.0),
    # West along the northern slope, high above the valley.
    (320, 446, 22.5, 7.0), (240, 452, 24.5, 7.0), (160, 444, 26.5, 7.0), (80, 456, 28.5, 7.0), (0, 448, 30.0, 7.0),
    (-80, 458, 31.5, 7.0), (-160, 448, 32.5, 7.0), (-240, 456, 33.5, 7.0), (-316, 444, 34.0, 7.0), (-380, 424, 34.0, 7.0),
    # Down through the woods on the western hills.
    (-430, 392, 32.5, 7.0), (-466, 344, 30.0, 7.0), (-488, 284, 27.0, 7.0), (-494, 214, 23.0, 7.0), (-478, 146, 19.0, 7.0),
    (-494, 76, 15.0, 7.0), (-476, 6, 11.0, 7.0), (-494, -64, 7.5, 7.0), (-476, -134, 4.5, 7.0), (-488, -204, 2.2, 7.0),
    (-470, -276, 0.8, 7.0), (-446, -346, 0.2, 7.2), (-420, -394, 0.0, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
SHORTCUT = [(40, float(valley_floor(40)) + 0.9, 302), (96, float(valley_floor(96)) + 0.9, 306),
            (150, float(valley_floor(150)) + 0.9, 300), (206, float(valley_floor(206)) + 0.9, 282)]
BARN = ((88, 306), (130, 304))  # the shortcut runs through the barn between these points

# The canal ends in rounded basins short of the hills, the river runs down the valley and south into the canal.
CANAL = [(-520, 0, CANAL_Z - 20), (-400, 0, CANAL_Z - 22), (-200, 0, CANAL_Z - 18), (0, 0, CANAL_Z - 16),
         (200, 0, CANAL_Z - 14), (392, 0, CANAL_Z), (520, 0, CANAL_Z + 12)]
RIVER_PATH = [(-380, 352), (-300, 350), (-200, 346), (-100, 352), (0, 346), (100, 350), (180, 342), (260, 344),
              (330, 338), (380, 318), (420, 270), (466, 200), (482, 120), (476, 40), (486, -50), (480, -150),
              (484, -230), (490, CANAL_Z + 4)]
RIVER = [(x, float(valley_floor(x)) - 0.4 if z > 200 else max(0.0, float(valley_floor(x)) * smooth((z - CANAL_Z) / 480.0)), z)
         for x, z in RIVER_PATH]


def _fields() -> list:
    """Tulip fields as (x, z, width, depth, colour, rows run along x) on a grid over the polder, with meadows between
    some of them. Terrain cuts them back near roads and water."""
    out = []
    for i, x in enumerate(range(-440, 380, 48)):
        for j, z in enumerate(range(-280, 10, 44)):
            if (i * 7 + j * 3) % 9 == 4:
                continue
            out.append((x, z, 44, 40, (i * 3 + j * 2) % 5, (i + j) % 2 == 0))
    for i, x in enumerate(range(-420, 340, 52)):
        out.append((x, -478, 48, 42, (i * 2 + 1) % 5, True))
    return out


FIELDS = _fields()


def field_at(xz: np.ndarray) -> np.ndarray:
    """Index into FIELDS of the field covering each point, -1 for none."""
    xz = np.atleast_2d(xz)
    out = np.full(len(xz), -1)
    for i, (x, z, w, d, _, _) in enumerate(FIELDS):
        out = np.where((xz[:, 0] >= x) & (xz[:, 0] < x + w) & (xz[:, 1] >= z) & (xz[:, 1] < z + d), i, out)
    return out


def ditches() -> list:
    """Ditch segments ((x0, z0), (x1, z1)) along the long sides of every tulip field."""
    out = []
    for x, z, w, dpt, _, along_x in FIELDS:
        if along_x:
            out += [((x - 1, z - 1.5), (x + w + 1, z - 1.5)), ((x - 1, z + dpt + 1.5), (x + w + 1, z + dpt + 1.5))]
        else:
            out += [((x - 1.5, z - 1), (x - 1.5, z + dpt + 1)), ((x + w + 1.5, z - 1), (x + w + 1.5, z + dpt + 1))]
    return out


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance outside the land of the track (wavy in plan), 0 inside it."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 12.0 * np.sin(x / 41.0 + 0.3) + 9.0 * np.sin(z / 33.0 - 0.7)
    ex = np.maximum(np.abs(x) - 535.0 - wave, 0)
    ez = np.maximum(np.maximum(z - 505.0 - wave, -492.0 - wave - z), 0)
    return np.hypot(ex, ez)


def _bump(x, z, cx, cz, rx, rz):
    return np.exp(-(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2))


class TulipValley(Track):
    name = "tulip_valley"
    title = "Tulip Valley"
    prefix = "TV"
    terrain_min = (-570.0, -520.0)
    terrain_size = (1140.0, 1060.0)
    centre = (0.0, 0.0)
    sky_radius = 1300.0
    road_blend = 16.0
    roads = (RoadSpec("Main", MAIN, 6.5, 4.5, widths=WIDTHS),
             RoadSpec("Shortcut", SHORTCUT, 4.2, 1.6, zone="farm", route="Route 1 (barn)"))
    finish_at = (-260.0, -411.0)
    zones = (("Main", (404.0, -200.0), (410.0, -24.0), "village"),
             ("Main", (-170.0, 262.0), (372.0, 308.0), "lane"),
             ("Main", (-430.0, 392.0), (-470.0, -276.0), "woods"))
    covers = (CoverSpec("Shortcut", BARN[0], BARN[1], "barn", height=5.0),)
    jumps = (JumpSpec("Main", (392.0, -300.0), gap=9.0, lip=1.5, ramp=12.0, drop=-2.0),)
    surfaces = {"country": "Road", "village": "Cobble", "lane": "Dirt", "woods": "Road", "farm": "Dirt",
                "bridge": "Road", "ramp": "Planks", "bridge_deck": "Planks"}
    surface_tiles = {"Cobble": 2.6, "Dirt": 6.0, "Planks": 3.0}
    surface_across = {"Road": 14.0, "Dirt": 14.0}
    surface_physics = {"Dirt": "Dirt", "Cobble": "Road"}
    runoff_physics = "Grass"
    fade_surfaces = ("Dirt", "Cobble", "Road")
    soft_edges = ("Dirt",)
    barrier_styles = {"country": "fence", "village": "hedge", "bridge": "wall", "lane": "woodrail", "woods": "rail",
                      "farm": "fence"}
    runoff_zones = {"bridge": 0.9, "village": 2.5, "lane": 2.0}
    curb_zones = ("country", "woods")
    shoulder_zones = ("country", "woods")
    gutter_zones = ("village",)
    tinted_surfaces = ("Cobble", "Dirt")
    waters = (WaterSpec("Canal", CANAL, 9.0, 6.0, -2.6, -1.4),
              WaterSpec("River", RIVER, 5.0, 6.0, -1.8, -0.7, sloped=True))
    ground_materials = ("Grass", "Rock", "Meadow", *(f"TulipField_{c}" for c in COLOURS))
    ground_tiles = {"Grass": 10.0, "Rock": 8.0, "Meadow": 10.0}
    ground_fades = ("Grass", "Meadow")
    mountains = {"peak": (60, 110), "hills": (16, 34), "snow": 10000, "foot": "Grass", "rock": "Rock",
                 "snow_mat": "Grass", "forest": ("TreeLine", 1.52, 70, (9, 15)),
                 "houses": ("farmhouse", "barn", "house_a", "house_b", "windmill", "church")}
    unity = {
        "sky": "tv_sky", "sun": [46, 68, 0], "sunColor": [1.0, 0.95, 0.86], "sunIntensity": 1.25,
        "fill": [35, -115, 0], "fillColor": [0.75, 0.85, 1.0], "fillIntensity": 0.3,
        "ambientSky": [0.62, 0.7, 0.82], "ambientEquator": [0.56, 0.62, 0.6], "ambientGround": [0.36, 0.34, 0.28],
        "fog": [0.62, 0.86, 0.93], "fogDensity": 0.0009, "killHeight": -4.0,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """The flat polder in the south, the ridge between it and the valley, the valley rising gently westwards between
        its slopes, and the wooded hills along the west that fall towards the polder."""
        x, z = xz[:, 0], xz[:, 1]
        polder = 0.15 * np.sin(x / 31.0 + z / 43.0)
        # The ridge south of the valley, ending at the pass in the west and at the valley's mouth in the east.
        ends = smooth((x + 230.0) / 60.0) * smooth((380.0 - x) / 80.0)
        ridge = (30.0 + 6.0 * np.sin(x / 57.0) + 3.0 * np.sin(x / 19.0 + 1.0)) * np.exp(-((z - 160.0) / 52.0) ** 2) * ends
        # The valley floor lies north of the ridge, and the northern slope climbs to the rim behind the balcony road.
        inside = smooth((z - 190.0) / 50.0)
        floor = valley_floor(x) + 0.6 * np.sin(x / 23.0 + z / 29.0)
        slope = 46.0 * smooth((z - 360.0) / 170.0) + 6.0 * np.sin(x / 37.0) * smooth((z - 380.0) / 60.0)
        valley = (floor + slope) * inside
        # Hills along the west, high in the north and falling to the polder in the south.
        west = (36.0 * smooth((z + 420.0) / 820.0) + 4.0 * np.sin(z / 29.0)) * smooth((-340.0 - x) / 140.0)
        west += 8.0 * smooth((-500.0 - x) / 40.0)
        # A few low rises in the polder, where the windmills catch the wind.
        rises = 2.5 * _bump(x, z, 140, -160, 45, 35) + 2.0 * _bump(x, z, -260, -140, 50, 40)
        h = np.maximum.reduce([polder + rises, ridge, valley, west])
        r = rim(xz)
        crags = 4.0 * np.sin(x / 13.0 + z / 11.0) * np.cos(x / 7.0 - z / 9.0)
        return h + smooth(r / 90.0) * (30.0 + 8.0 * np.sin(x / 47.0) + crags) + np.maximum(r - 70.0, 0) * 0.3

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Grass colour in large soft patches, yellower on rises, bluer and darker in hollows."""
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 37.0 + 0.7) * np.cos(z / 29.0 - 0.3) + 0.6 * np.sin(x / 13.0 - z / 17.0 + 2.1)
             + 0.35 * np.sin(x / 5.3 + z / 6.1)) / 1.95
        rise = np.clip((heights - 1.5) / 20.0, -1, 1)
        bright = 0.86 + 0.1 * n + 0.04 * rise
        return np.clip(np.stack([bright * (0.93 + 0.07 * rise + 0.03 * n), bright, bright * (0.88 - 0.05 * rise)], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Rock on steep faces, meadow (long grass) on the valley's pastures and the hills, tulips in the fields, grass
        elsewhere."""
        x, z = centres[:, 0], centres[:, 1]
        out = np.zeros(len(centres), int)
        patches = np.sin(x / 41.0 + 0.4) * np.cos(z / 37.0 - 1.1) + 0.5 * np.sin(x / 17.0 + z / 23.0)
        out[((z > 200.0) | (x < -360.0)) & (patches > -0.6)] = 2
        out[(normals[:, 1] < 0.8) | ((rim(centres) > 40) & (patches > 0.2))] = 1
        idx = field_at(centres)
        corners = np.concatenate([centres + np.array(o) for o in ((-4, -4), (4, -4), (-4, 4), (4, 4))])
        corner_clear = world.clearance(corners).reshape(4, -1).min(0)
        corner_water = world.water_distance(corners).reshape(4, -1).min(0)
        ok = (idx >= 0) & (corner_clear > 2.5) & (corner_water > 7.5) & (normals[:, 1] > 0.97)
        colours = np.array([f[4] for f in FIELDS])
        out[ok] = FIELD_SLOT + colours[idx[ok]]
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 1:
            return side_uv(p, n, 8.0) if n[1] < 0.8 else (p[0] / 8.0, p[2] / 8.0)
        if slot >= FIELD_SLOT:
            f = field_at(np.array([[p[0] + 0.01, p[2] + 0.01]]))[0]
            along_x = f < 0 or FIELDS[f][5]
            return (p[0] / 7, p[2] / 7) if along_x else (p[2] / 7, p[0] / 7)
        return p[0] / 10.0, p[2] / 10.0

    def decorate(self, ctx) -> None:
        terrain = ctx.terrain
        ctx.props.blocked = lambda x, z, r: planted(terrain, x, z, r)
        hub = np.array(ctx.report["windmill"]["hub"])
        tulip_props.place_all(ctx, float(np.degrees(np.arctan2(hub[0], hub[2]))), ditches())
        ctx.shade.update({k: 0.42 for k in ("house_a", "house_b", "barn", "farmhouse", "church", "windmill", "grandstand")})
        ctx.shade.update({k: 0.33 for k in ("tree_round", "tree_poplar", "willow", "bush", "flower_stall", "tractor")})
        ctx.layout["windmillHub"] = hub.tolist()
        # The sails hang in the windmill prefab, at its model's own size, so they make up for the export's scale.
        blades = sails()
        blades.v = [tuple(c / self.scale for c in v) for v in blades.v]
        ctx.models["tv_sails"] = [blades]
        tulip_rows(ctx)
        banks = ditch_water(ctx)
        ground_cover(ctx, banks)


def planted(terrain, x: float, z: float, r: float) -> bool:
    """Whether the circle (x, z, r) touches a terrain cell planted with tulips."""
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    pts = np.concatenate([[[x, z]], np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1)])
    i, j = terrain.cell_of(pts)
    return bool((terrain.material[i, j] >= FIELD_SLOT).any())


def tulip_rows(ctx) -> int:
    """Rows of upright tulip cards along every planted cell of each field."""
    t, rng = ctx.terrain, ctx.rng
    count = 0
    for x, z, w, d, colour, along_x in FIELDS:
        length, across = (w, d) if along_x else (d, w)
        ts = np.arange(0.0, length + 1e-6, ROW_SEGMENT)
        ts = np.append(ts, length) if ts[-1] < length else ts
        for k in np.arange(ROW_SPACING / 2, across, ROW_SPACING):
            pts = np.array([(x + s, z + k) if along_x else (x + k, z + s) for s in ts])
            i, j = t.cell_of(pts - 0.01)
            i2, j2 = t.cell_of(pts + 0.01)
            cells = (t.material[i, j] == FIELD_SLOT + colour) | (t.material[i2, j2] == FIELD_SLOT + colour)
            hs = t.surface(pts)
            for n in range(len(pts) - 1):
                if cells[n] and cells[n + 1]:
                    _row_card(ctx, pts[n], pts[n + 1], hs[n], hs[n + 1], ts[n], ts[n + 1], colour, along_x, rng)
                    count += 1
    return count


def _row_card(ctx, a, b, ha, hb, ta, tb, colour, along_x, rng) -> None:
    mesh = ctx.foliage.mesh("TulipRows", a[0], a[1])
    slot = mesh.slot(f"TV_TulipRow_{COLOURS[colour]}")
    jitter = rng.uniform(-0.06, 0.06)
    up = np.array([0, ROW_HEIGHT * rng.uniform(0.9, 1.1), 0])
    off = np.array([0, 0, jitter]) if along_x else np.array([jitter, 0, 0])
    pa, pb = np.array([a[0], ha - 0.05, a[1]]) + off, np.array([b[0], hb - 0.05, b[1]]) + off
    n = np.array([0, 0.3, 1.0]) if along_x else np.array([1.0, 0.3, 0])
    n /= np.linalg.norm(n)
    u0, u1 = ta / ROW_TILE, tb / ROW_TILE
    idx = [mesh.vertex(pa, n, (u0, 0.0)), mesh.vertex(pa + up, n, (u0, 1.0)), mesh.vertex(pb + up, n, (u1, 1.0)),
           mesh.vertex(pb, n, (u1, 0.0))]
    mesh.quad(slot, *idx)


def ditch_water(ctx) -> list:
    """Narrow water ribbons lying on the terrain along the fields. Returns points along their banks (for reeds)."""
    mesh = MeshData("DitchWater", ["TV_Water_Ditch"])
    banks = []
    for a, b in ditches():
        a, b = np.array(a, float), np.array(b, float)
        length = np.linalg.norm(b - a)
        d = (b - a) / length
        side = np.array([d[1], -d[0]])
        prev = None
        for t in np.unique(np.concatenate([np.arange(0, length, 2.0), [length]])):
            q = a + d * t
            if ctx.world.clearance(q[None])[0] < 3 or ctx.world.water_distance(q[None])[0] < 4:
                prev = None
                continue
            ql, qr = q - side * DITCH_HALF, q + side * DITCH_HALF
            hl, hr = ctx.terrain.surface(np.array([ql, qr])) + 0.04
            vl = mesh.vertex((ql[0], hl, ql[1]), (0, 1, 0), (-0.5, t / 4))
            vr = mesh.vertex((qr[0], hr, qr[1]), (0, 1, 0), (0.5, t / 4))
            if prev:
                mesh.quad(0, prev[0], vl, vr, prev[1])
            prev = (vl, vr)
            banks += [ql - side * 0.3, qr + side * 0.3]
    ctx.details.append(mesh)
    return banks


def ground_cover(ctx, banks: list) -> None:
    """Grass tufts along the fences and in the meadows, reeds by the water and patches of dry grass, clover and mud."""
    world, terrain, rng, fol = ctx.world, ctx.terrain, ctx.rng, ctx.foliage
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    pts = []
    for road in world.roads:
        s = road.spline
        for d in np.arange(0.0, s.length, 1.6):
            if road.zone(d).item() in ("bridge", "ramp", "gap"):
                continue
            for side in (-1, 1):
                if rng.random() < 0.55:
                    pts.append((s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + rng.uniform(-0.5, 3.5)))[[0, 2]])
    pts += list(np.stack([rng.uniform(x0 + 30, x0 + w - 30, 9000), rng.uniform(z0 + 30, z0 + h - 30, 9000)], 1))
    pts = np.array(pts)
    i, j = terrain.cell_of(pts)
    keep = (world.clearance(pts) > -0.7) & (world.water_distance(pts) > 1.5) & np.isin(terrain.material[i, j], (0, 2))
    tufts = pts[keep]
    tints = np.clip(world.track.tint(tufts, terrain.surface(tufts)) * rng.uniform(0.9, 1.1, (len(tufts), 1)), 0, 1)
    fol.clumps("Tufts", "Tuft", tufts, (0.6, 1.1), (0.35, 0.7), tints)
    reeds = np.concatenate([_canal_banks(world, rng), np.array(banks)[::2]])
    fol.clumps("Reeds", "Reeds", reeds, (0.8, 1.4), (1.1, 1.8))
    spots = np.stack([rng.uniform(x0 + 30, x0 + w - 30, 3000), rng.uniform(z0 + 30, z0 + h - 30, 3000)], 1)
    i, j = terrain.cell_of(spots)
    spots = spots[(world.clearance(spots) > 1.0) & np.isin(terrain.material[i, j], (0, 2)) & (world.water_distance(spots) > 2)]
    tints = world.track.tint(spots, terrain.surface(spots)) * 0.95
    fol.patches("Patches", "Patch_Clover", spots[:420], (4.0, 9.0), tints[:420])
    fol.patches("Patches", "Patch_Dry", spots[420:640], (4.0, 10.0), tints[420:640] * np.array([1.0, 0.97, 0.9]))
    fol.patches("Patches", "Patch_Mud", spots[640:760], (2.0, 5.0), tints[640:760])


def _canal_banks(world, rng) -> np.ndarray:
    out = []
    for water in world.waters:
        s, half = water.spline, water.spec.half
        for d in np.arange(0.0, s.length, 2.2):
            c, r = s.point(d), s.right(d)
            for side in (-1, 1):
                q = (c + r * side * (half + rng.uniform(-0.6, 0.6)))[[0, 2]]
                if world.clearance(q[None])[0] > 2:
                    out.append(q)
    return np.array(out)


def sails() -> MeshData:
    """Four windmill sails in the local XY plane around the hub (local +Z points out of the windmill)."""
    mesh = MeshData("WindmillSails", ["TV_Wood", "TV_Sail"])
    length, inner, width = 8.2, 1.6, 1.7
    mesh.box(0, (0, 0, 0), (0.45, 0, 0), (0, 0.45, 0), (0, 0, 0.35))
    for k in range(4):
        a = np.radians(k * 90)
        d = np.array([-np.sin(a), np.cos(a), 0])
        s = np.array([np.cos(a), np.sin(a), 0])
        mesh.box(0, d * length / 2, s * 0.12, d * length / 2, (0, 0, 0.12))
        f = np.array([0, 0, 0.05])
        mesh.flat_quad(1, (d * inner + s * 0.12 + f, d * length + s * 0.12 + f, d * length + s * (0.12 + width) + f,
                           d * inner + s * (0.12 + width) + f), ((0, 0), (0, 1), (1, 1), (1, 0)))
    return mesh


TRACK = TulipValley()
