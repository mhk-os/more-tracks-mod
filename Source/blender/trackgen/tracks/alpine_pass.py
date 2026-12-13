# myoo-ignore: comments-in-file-header
"""Alpine Pass: a mountain circuit from a village by a frozen lake into a big mountain and back down.

The main loop runs counter-clockwise seen from above. The grid stands on the village street in the south-west,
heading east. The road skirts the frozen lake (the lake itself is open to drive across) and climbs the mountain's
south-eastern face in a ladder of hairpins. Under an avalanche gallery it reaches the glacier and goes into the
mountain, through an ice cave of chambers and narrows. Jump the glacier rift, follow the ridge and jump onto a
straight southbound ski slope. The pines give way to a forest road across the foot of the slope. Turn left for
the mill's log chute and cargo lift, or meet the roadblocks on the right.
"""
import numpy as np

from ..meshdata import MeshData
from ..roads import CURTAIN_TOP, SNOWBANK, WALL_BOTTOM, WALL_TOP
from ..spline import Spline
from ..track import CoverSpec, JumpSpec, RoadSpec, Track, WaterSpec, road_field, side_uv, smooth

# Main loop as (x, z, road height, half width), counter-clockwise from the west end of the village street.
LAYOUT = (
    # The village street, heading east.
    (-400, -430, 2.0, 7.5), (-330, -432, 2.0, 7.5), (-260, -430, 2.0, 7.5), (-190, -424, 2.0, 7.5),
    # Round the north shore of the frozen lake.
    (-130, -420, 2.0, 7.0), (-80, -376, 2.2, 7.0), (-10, -342, 2.4, 7.0), (70, -332, 2.6, 7.0), (146, -350, 2.8, 7.0),
    (200, -390, 3.2, 7.0), (240, -390, 4.0, 7.0), (268, -350, 5.5, 7.0),
    # The ladder of hairpins up the mountain's south-eastern face.
    (270, -304, 7.0, 7.0), (200, -284, 10.0, 7.0), (130, -264, 13.0, 7.0),
    (98, -256, 14.5, 7.5), (84, -236, 15.5, 7.5), (98, -216, 16.5, 7.5),
    (140, -212, 18.5, 7.0), (210, -206, 22.0, 7.0), (260, -196, 25.0, 7.0),
    (335, -214, 26.0, 7.5), (391, -194, 27.0, 7.5), (409, -150, 28.0, 7.5),
    (383, -111, 29.5, 7.5), (316, -112, 31.0, 7.5), (230, -144, 32.5, 7.0),
    (170, -136, 34.0, 7.0), (120, -124, 36.0, 7.0),
    (98, -116, 37.5, 7.5), (84, -94, 38.5, 7.5), (100, -74, 39.5, 7.5),
    (150, -74, 41.5, 7.0), (210, -68, 44.5, 7.0), (260, -56, 47.0, 7.0),
    (286, -48, 48.5, 7.5), (296, -26, 49.5, 7.5), (282, -6, 50.5, 7.5),
    (232, -2, 52.5, 7.0), (190, 16, 55.0, 7.0), (160, 46, 58.0, 7.0),
    # Under the avalanche gallery up to the glacier.
    (150, 92, 62.0, 7.0), (156, 140, 66.0, 7.0), (150, 184, 68.0, 7.0),
    # The ice cave, west through the mountain.
    (122, 216, 68.5, 7.0), (76, 236, 69.0, 7.0), (24, 226, 69.0, 8.0), (-24, 200, 68.5, 9.0), (-74, 206, 68.0, 8.0),
    (-122, 236, 67.0, 7.0), (-164, 216, 66.0, 7.0), (-200, 222, 64.5, 7.0),
    # Across the rift, then along the ridge to the head of the run.
    (-220, 242, 62.8, 8.5), (-244, 266, 61.0, 9.0), (-282, 304, 58.2, 10.0), (-318, 340, 57.0, 10.0),
    (-332, 386, 56.5, 9.0), (-343, 437, 56.0, 9.0), (-365, 461, 56.0, 9.0), (-395, 458, 56.0, 9.0),
    (-412, 430, 56.0, 9.0), (-412, 398, 56.0, 10.0), (-412, 350, 54.5, 11.0),
    # Jump onto the fall line. The final snowfield and the entire forest junction lie level.
    (-412, 314, 51.0, 11.0), (-412, 252, 45.0, 10.0), (-412, 120, 32.5, 9.0), (-412, 20, 23.0, 8.0),
    (-412, -12, 21.5, 7.5), (-412, -32, 21.5, 7.5), (-412, -60, 21.5, 7.5),
    (-406, -82, 21.5, 7.5), (-390, -98, 21.5, 7.5), (-368, -104, 21.5, 7.5),
    (-350, -104, 21.5, 7.5), (-332, -104, 21.5, 7.5), (-320, -104, 21.5, 7.0),
    (-250, -120, 20.5, 7.0), (-226, -170, 18.5, 7.0),
    (-306, -202, 15.5, 7.0), (-388, -232, 11.5, 7.0), (-450, -290, 7.5, 7.0), (-440, -350, 5.0, 7.0), (-452, -398, 2.8, 7.0),
    (-432, -428, 2.0, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
LAKE = (40.0, -432.0, 150.0, 42.0)  # centre x, z and half axes of the frozen lake
LAKE_LEVEL = 1.5
# Swing round the wooded point on packed snow before the first ice. Keep the line north of the fishing holes.
SHORTCUT = [(-128, 1.9, -422), (-90, 1.7, -408), (-38, LAKE_LEVEL, -424),
            (60, LAKE_LEVEL, -422), (150, LAKE_LEVEL, -414), (196, 2.6, -402)]
SHORTCUT_SPLINE = Spline(SHORTCUT, False)
# Holes in the ice south of the route, each inside one terrain tile.
ICE_HOLES = ((-60.0, -446.0, 7.5), (40.0, -449.0, 8.5), (130.0, -443.0, 7.5))
CAVE_START, CAVE_END = (150.0, 184.0), (-200.0, 222.0)
_CAVE = [k for k, q in enumerate(LAYOUT) if q[:2] in (CAVE_START, CAVE_END)]
CAVE = Spline([(x, 0.0, z) for x, z, *_ in LAYOUT[_CAVE[0]:_CAVE[1] + 1]], False)
# The road runs along four whole rows of terrain cells. The racing line alone rounds the left turn.
PISTE_X, PISTE_HALF = -412, 60
CROSS_Z, CROSS_HALF, CROSS_Y = -104, 12, 21.5
BLOCK_X, CREST_X = -484, -646
PISTE_TOP, ROAD_JOIN = (PISTE_X, 314), (-339, CROSS_Z)
# Summits of the mountain's massif as (x, z, height above the road field, radius), the highest first. The ridge along
# the cave keeps the mountain high over it.
PEAKS = ((20.0, 80.0, 150.0, 140.0), (-70.0, 190.0, 100.0, 90.0), (110.0, 10.0, 70.0, 80.0), (-120.0, 40.0, 60.0, 90.0),
         (70.0, 250.0, 80.0, 70.0), (-150.0, 250.0, 70.0, 60.0))
ROAD_SPLINE = Spline(MAIN, True)


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance outside the land of the track (wavy in plan), 0 inside it."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 12.0 * np.sin(x / 39.0 + 0.4) + 10.0 * np.sin(z / 31.0 - 0.9)
    ex = np.maximum(np.maximum(x - 545, -636 - x) - wave, 0)
    ez = np.maximum(np.maximum(z - 524.0 - wave, -520.0 - wave - z), 0)
    return np.hypot(ex, ez)


def lake(xz: np.ndarray) -> np.ndarray:
    """How far inside the frozen lake's shore each point lies, in units of the half axes (negative outside)."""
    cx, cz, ax, az = LAKE
    return 1.0 - np.hypot((xz[:, 0] - cx) / ax, (xz[:, 1] - cz) / az)


class AlpinePass(Track):
    name = "alpine_pass"
    title = "Alpine Pass"
    prefix = "AL"
    terrain_min = (-676.0, -560.0)
    terrain_size = (1254.0, 1140.0)
    centre = (0.0, -80.0)
    sky_radius = 1300.0
    road_blend = 16.0
    roads = (RoadSpec("Main", MAIN, 6.5, 4.0, widths=WIDTHS),
             RoadSpec("Shortcut", SHORTCUT, 5.0, 0.0, zone="ice", route="Route 1 (frozen lake)"))
    finish_at = (-300.0, -431.0)
    zones = (("Main", (-400.0, -430.0), (-190.0, -424.0), "village"),
             ("Main", (260, -196), (230, -144), "lift"),
             ("Main", (150.0, 92.0), CAVE_START, "snow"),
             ("Main", CAVE_START, CAVE_END, "cave"),
             ("Main", CAVE_END, PISTE_TOP, "ski"),
             ("Main", PISTE_TOP, (PISTE_X, 300), "landing"),
             ("Main", (PISTE_X, 300), (PISTE_X, -60), "glade"),
             ("Main", (PISTE_X, -60), ROAD_JOIN, "junction"),
             ("Shortcut", (-128, -422), (-77, -410), "shore"),
             ("Main", ROAD_JOIN, (-320, CROSS_Z), "exit"),
             ("Main", (-320, CROSS_Z), (-450, -290), "mill"),
             ("Main", (-450, -290), (-452, -398), "forest"))
    covers = (CoverSpec("Main", (151.0, 96.0), (156.0, 150.0), "gallery", side=-1.0, height=5.2),
              CoverSpec("Main", CAVE_START, CAVE_END, "icecave", height=5.6))
    # Both landings are flat on the lower road. These drops rule out a reverse course.
    jumps = (JumpSpec("Main", (-244, 266), gap=7.0, lip=.9, ramp=9.0, drop=54.0, fall=5.0, lip_far=0.0),
             JumpSpec("Main", (PISTE_X, 350), gap=6.75, lip=.95, ramp=10.0, drop=46.0, fall=3.0, lip_far=0.0))
    # The rifts run at right angles to the kickers. Even the outer lanes have the full length of deck.
    waters = (WaterSpec("GlacierRift", [(-272, 0, 238), (-244, 0, 266), (-216, 0, 294)], 11, 6, 43, 54, material=""),
              WaterSpec("RunRift", [(-450, 0, 350), (-412, 0, 350), (-374, 0, 350)], 11, 6, 34, 46, material=""))
    deck_zones = ("bridge", "ramp")
    surfaces = {"country": "Road", "village": "Cobble", "snow": "SnowRoad", "cave": "GlacierSnow", "ski": "SnowRoad",
                "landing": "Piste", "glade": "Piste", "junction": "Crossroad", "shore": "Piste",
                "lift": "SnowRoad", "mill": "Planks", "exit": "Road", "forest": "Road",
                "ice": "Ice", "bridge": "Road", "ramp": "SnowRoad", "bridge_deck": "Planks"}
    surface_tiles = {"Cobble": 2.6, "Ice": 9.0, "Planks": 3.0}
    surface_across = {"Road": 14.0, "SnowRoad": 16.0, "GlacierSnow": 23.0}
    surface_physics = {"SnowRoad": "Snow", "GlacierSnow": "Snow", "Piste": "Snow", "Ice": "Ice"}
    runoff_physics = "DeepSnow"
    ground_physics = {"Ice": "Ice", "Piste": "Snow", "Crossroad": "Road"}
    fade_surfaces = ("SnowRoad", "Cobble", "Road")
    soft_edges = ("SnowRoad", "GlacierSnow")
    barrier_styles = {"country": "rail", "village": "fence", "snow": "snowbank", "cave": "none", "ski": "woodrail",
                      "forest": "woodrail", "exit": "woodrail", "bridge": "rail", "ramp": "snowbank",
                      "lift": "snowbank", "mill": "woodrail"}
    # The wide bed levels the terrain to the fall line. Keep the two end rings at the widths of the adjoining rails.
    runoff_zones = {"bridge": 0.9, "village": 2.5, "snow": 3.0, "cave": 1.0, "ski": 1.2, "landing": 1.2,
                    "glade": 32.0, "ice": 0.0, "exit": 3.75}
    open_zones = {"ice": 62.0, "shore": 32.0, "landing": 36.0, "glade": 92.0, "junction": 114.0}
    flush_zones = ("ice", "shore", "landing", "glade", "junction")
    ground_holes = ICE_HOLES
    line_widths = {"landing": 8.0, "glade": 8.0, "junction": 8.0}
    curb_zones = ("country",)
    shoulder_zones = ("country", "forest", "exit")
    gutter_zones = ("village",)
    tinted_surfaces = ("Cobble", "SnowRoad", "GlacierSnow")
    bridge_piers = "wood"
    gantry_post = "Wood"
    ground_materials = ("Snow", "Rock", "Ice", "Piste", "Crossroad")
    ground_tiles = {"Snow": 9.0, "Rock": 8.0, "Ice": 14.0, "Piste": 9.0}
    ground_fades = ("Snow", "Piste")
    runoff_material = "Snow"
    mountains = {"peak": (120, 200), "hills": (30, 55), "snow": 95, "foot": "Snow", "rock": "Rock", "snow_mat": "Snow",
                 "forest": ("PineTree", 0.93, 85, (9, 15), 6000), "houses": ("al_chalet", "al_hut", "al_chapel")}
    unity = {
        "sky": "al_sky", "sun": [38, 150, 0], "sunColor": [1.0, 0.97, 0.92], "sunIntensity": 1.3,
        "fill": [30, -40, 0], "fillColor": [0.6, 0.74, 1.0], "fillIntensity": 0.22,
        "ambientSky": [0.62, 0.74, 0.92], "ambientEquator": [0.53, 0.63, 0.78], "ambientGround": [0.55, 0.61, 0.76],
        "fog": [0.8, 0.87, 0.95], "fogDensity": 0.0008, "killHeight": -4.0,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Slopes through the road's climb with the summit massif rising above them (right over the cave, too), the
        flat ice of the lake, and rocky snow-covered mountains at the rim."""
        x, z = xz[:, 0], xz[:, 1]
        h = road_field(ROAD_SPLINE, xz) - 1.0 + 1.2 * np.sin(x / 33.0 + 0.6) * np.cos(z / 41.0 - 0.2) + 0.6 * np.sin(x / 13.0 + z / 17.0)
        away = smooth((ROAD_SPLINE.nearest(xz)[1] - 14.0) / 60.0)
        away = np.maximum(away, smooth((80.0 - CAVE.nearest(xz)[1]) / 40.0))
        massif = np.zeros(len(xz))
        for px, pz, ph, pr in PEAKS:
            d = np.hypot(x - px, z - pz)
            ridge = 0.12 * ph * np.sin(np.arctan2(z - pz, x - px) * 3.0 + px / 50.0)
            massif = np.maximum(massif, (ph + ridge) * np.exp(-(d / pr) ** 1.6))
        massif += 6.0 * np.sin(x / 17.0 + z / 23.0) * np.cos(x / 11.0 - z / 13.0) * smooth(massif / 40.0)
        h += massif * away
        # The lake's ice lies level, its shore a little above it.
        inside = lake(xz)
        h = np.where(inside > 0, LAKE_LEVEL, h + np.maximum(LAKE_LEVEL + 0.3 - h, 0) * smooth((inside + 0.12) / 0.12))
        r = rim(xz)
        crags = 7.0 * np.sin(x / 11.0 + z / 13.0) * np.cos(x / 6.0 - z / 8.0)
        h += smooth(r / 100) * (52 + 14 * (np.sin(x / 43.0) + np.cos(z / 37.0)) + crags) + np.maximum(r - 55, 0) * 0.45
        # The T spans ground far outside the spline's bend. Carry its grade over a brow beyond the roadblocks
        # and bury the far end of the asphalt on the reverse slope.
        apron = smooth((80 - np.abs(z - (CROSS_Z + 22))) / 28) * smooth((-299 - x) / 35)
        road = CROSS_Y + 9 * smooth((BLOCK_X - x) / 106) - 14 * smooth((-590 - x) / 62)
        return h + apron * (road - h)

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Snow a little bluer in hollows and under the forest line, brightest on open rises."""
        x, z = xz[:, 0], xz[:, 1]
        n = np.sin(x / 29.0 + 0.3) * np.cos(z / 23.0 - 0.8) * 0.5 + 0.5
        b = 0.8 + 0.1 * n + 0.04 * np.clip(heights / 80.0, 0, 1)
        return np.clip(np.stack([b * 0.97, b * 0.985, b * 1.03], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Rock on the steep faces and the crags, the frozen lake in ice and the route across it on to the roads,
        snow elsewhere."""
        x, z = centres[:, 0], centres[:, 1]
        crag = np.sin(x / 19.0 + 1.1) * np.cos(z / 23.0 + 0.4)
        out = np.zeros(len(centres), int)
        cap = (heights > 125.0) & (normals[:, 1] > 0.5 + 0.1 * crag)
        out[((normals[:, 1] < 0.8) & ~cap) | ((rim(centres) > 45) & (crag > 0.2))] = 1
        # The point projects into the lake. No stripe of blue ice leading out from the village.
        shore = (x < -75) & (z > -438)
        out[((lake(centres) > 0.02) | (SHORTCUT_SPLINE.nearest(centres)[1] < 10.0)) & ~shore] = 2
        out[shore & (x > -140) & (z < -385)] = 3
        out[(np.abs(x - PISTE_X) < PISTE_HALF + 6) & (z > CROSS_Z) & (z < 324)] = 3
        out[(x > CREST_X) & (x < ROAD_JOIN[0] + self.cell) & (np.abs(z - CROSS_Z) < CROSS_HALF)] = 4
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 1:
            return side_uv(p, n, 8.0) if n[1] < 0.8 else (p[0] / 8.0, p[2] / 8.0)
        if slot == 2:
            return p[0] / 14.0, p[2] / 14.0
        if slot == 4:
            return 0.5 - (p[2] * self.size - CROSS_Z) / (2 * CROSS_HALF), p[0] / self.surface_across["Road"]
        return p[0] / 9.0, p[2] / 9.0

    def decorate(self, ctx) -> None:
        ctx.shade.update({"al_chalet": 0.42, "al_chapel": 0.42, "al_hut": 0.33, "al_pine": 0.3, "al_boulder": 0.2})
        ctx.layout["lighting"] = {
            "minimum": .12, "sunShadowStrength": .76, "indirectIntensity": .82,
            "emitters": [{"label": "Glacier veins", "objectPattern": "Cover_Main_icecave*", "materialPattern": "AL_Crystal*",
                          "glowColor": [.12, .65, 1], "glowBake": 4, "lights": "Point", "lightColor": [.14, .67, 1],
                          "lightIntensity": 3.8, "lightRange": 10, "offset": .95, "mergeDistance": 2.2}]}
        ctx.layout["bakedLights"] = []
        ski_run(ctx)
        cableway(ctx)
        log_run(ctx)
        _wooded_point(ctx)
        _forest_junction(ctx)
        village(ctx)
        slopes(ctx)
        forest(ctx)


UP = np.array([0., 1., 0.])
EAST = np.array([1., 0., 0.])
NORTH = np.array([0., 0., 1.])


# Unity groups all cosmetic movers in one clip. Four complete crane cycles fit one gondola circuit.
LIFT_PERIOD = 50.4
CRANE_PERIOD = LIFT_PERIOD / 4


def cableway(ctx) -> None:
    """Six timber gondolas pass the uphill racers twice, on both traverses of the snowy spur."""
    t, terrain = ctx.world.track, ctx.terrain
    station = MeshData("LiftStations", [t.mat(m) for m in ("Wood", "Snow", "Rope", "Banner")])
    car = MeshData("CableCar", [t.mat(m) for m in ("Wood", "CaveIce", "Banner", "Snow")])
    for i, (y, h, width) in enumerate(((-5.3, 1.4, 3.2), (-2.9, 1.0, 3.1), (-6.2, 0.38, 3.3), (-1.6, 0.3, 3.5))):
        car.box(i, UP * y, EAST * width, UP * h, NORTH * width, uv_scale=5)
    for x in (-2.9, 2.9):
        for z in (-2.9, 2.9):
            car.box(0, EAST * x + NORTH * z - UP * 3, EAST * 0.22, UP * 1.3, NORTH * 0.22)
    car.box(0, -UP * 0.65, EAST * 0.2, UP * 0.7, NORTH * 0.65)
    ctx.models["al_lift"] = [car]
    path = []
    for x, direction in ((328, 1), (344, -1)):
        cable = [np.array([x, 47.0 + 26 * u - 5 * np.sin(np.pi * u), -278 + 285 * u]) for u in np.linspace(0, 1, 21)]
        for a, b in zip(cable, cable[1:]):
            station.beam(2, a, b, 0.5, -0.2, 0.45, 2.0)
        path.extend(cable[::direction])
        for end in (cable[0], cable[-1]):
            q = end - EAST * direction * 6.5
            y = float(terrain.surface(q[[0, 2]][None])[0]) - 1
            station.box(0, q - UP * (q[1] - y) / 2, EAST * 1.6, UP * (q[1] - y) / 2, NORTH * 2.6, uv_scale=4)
            ctx.props.occupied.append((q[0], q[2], 12.0))
    for a, b in ((path[20], path[21]), (path[-1], path[0])):
        mid = (a + b) / 2
        station.box(3, mid + UP, EAST * 17, UP * 1.8, NORTH * 6, uv_scale=8)
        station.box(1, mid + UP * 3, EAST * 18, UP * 0.6, NORTH * 7, uv_scale=6)
    for k in range(6):
        pts = path[7*k:] + path[:7*k]
        keys = [[i * LIFT_PERIOD / len(pts), *map(float, q), 0, 0, 0, 1] for i, q in enumerate(pts)]
        ctx.layout.setdefault("movers", []).append({"name": f"Gondola{k}", "model": "al_lift", "object": "CableCar",
                                                   "period": LIFT_PERIOD, "keys": keys, "hazard": None})
    ctx.details.append(station)


def _winch_lamp(ctx, mesh: MeshData, foot, outward, forward) -> None:
    """Hang a lamp below the high loads and outside the drop hoist's sling."""
    lamp = foot + UP * 8 - outward * 4
    mesh.box(0, lamp + UP + outward * 2, outward * 2.9, UP * .23, forward * .4)
    mesh.box(3, lamp, outward * .61, UP * .8, forward * .62)
    mesh.box(0, lamp - UP * .87, outward * .76, UP * .12, forward * .77)
    ctx.layout["bakedLights"].append({"pos": (lamp - outward * 1.9).tolist(), "color": [1, .52, .16],
                                       "intensity": 8, "range": 15})


def log_run(ctx) -> None:
    """Timber loads cross overhead. The middle crane lowers its load into the right lane on each return."""
    t, road = ctx.world.track, ctx.world.main
    s = road.spline
    a, b, _ = next(zone for zone in road.zones if zone[2] == "mill")
    mesh = MeshData("TimberSlide", [t.mat("Wood"), t.mat("Planks"), t.mat("Banner"), t.mat("WinchLamp")])
    ds = np.linspace(a, b, 85)
    centre = s.point(ds)
    offset = s.right(ds) * (road.barrier_at(ds)[:, None] + 1.2)
    for side in (-1, 1):
        edge = centre + side * offset
        mesh.wall_run(1, edge, 1.7, -1.5, 4.2, 4)
        mesh.wall_run(0, edge, 2.0, 2.7, 0.6, 3)
    load = MeshData("TimberLoad", [t.mat("Wood"), t.mat("Rope")])
    trolley = MeshData("Trolley", [t.mat("Wood"), t.mat("Banner")])
    cables = MeshData("Hoist", [t.mat("Rope")])
    slide = MeshData("DropHoist", [t.mat("Rope")])
    for x, y in ((-1.6, -3.2), (1.6, -3.2), (0, -0.4)):
        for angle in np.linspace(0, np.pi, 4, endpoint=False):
            radial = EAST * np.cos(angle) + UP * np.sin(angle)
            load.box(0, EAST * x + UP * y, radial * 1.46, np.cross(NORTH, radial) * 0.56, NORTH * 8, uv_scale=5)
    lift, stroke = 6.2, 10.4
    trolley.box(0, -UP * 1.7, EAST * 1.25, UP * 0.7, NORTH * 6.4, uv_scale=4)
    for z in (-5, 5):
        # Sling follows the convex hull of all three logs, from the ferrule down both sides and under the bundle.
        strap = [NORTH * z + EAST * x + UP * y for x, y in
                 ((0, 1.55), (1.35, 0.45), (3.15, -2.8), (2.9, -4.1), (2.2, -4.78),
                  (-2.2, -4.78), (-2.9, -4.1), (-3.15, -2.8), (-1.35, 0.45), (0, 1.55))]
        for start, end in zip(strap, strap[1:]):
            axis = (end - start) / 2
            unit = axis / np.linalg.norm(axis)
            load.box(1, start + axis, axis + unit * 0.1, np.cross(NORTH, unit) * 0.15, NORTH * 0.45, uv_scale=2)
        load.box(1, strap[0], EAST * 0.5, UP * 0.4, NORTH * 0.5)
        trolley.box(1, NORTH * z - UP * 2, EAST * 1.6, UP * 0.9, NORTH * 1, uv_scale=3)
        # Both sets of cables start inside the ferrules. The longer pair reels through the trolley into its tower.
        for pair, travel in ((cables, 0), (slide, stroke)):
            length = lift + travel - 3
            pair.box(0, strap[0] + UP * (length / 2 - 0.25), EAST * 0.24, UP * (length / 2), NORTH * 0.24)
    tower = MeshData("WinchTower", trolley.materials.copy())
    tower.merge(trolley)
    for z in (-5, 5):
        tower.box(0, NORTH * z + UP * 5, EAST * 0.9, UP * 6.4, NORTH * 0.9, uv_scale=4)
    ctx.models["al_logs"] = [load, trolley, tower, cables, slide]
    for j, fraction in enumerate((0.16, 0.62, 0.9)):
        d = a + (b - a) * fraction
        c, r, f = s.point(d), s.right(d), s.tangent(d)
        top = c + UP * 22
        for sign in (-1, 1):
            foot = c + sign * r * 24
            y = float(ctx.terrain.surface(foot[[0, 2]][None])[0]) - 1
            mesh.box(0, foot + UP * ((top[1]+y)/2 - c[1]), r * 1.6, UP * (top[1]-y)/2, f * 2, uv_scale=5)
            ctx.props.occupied.append((foot[0], foot[2], 7))
            _winch_lamp(ctx, mesh, foot, r * sign, f)
        mesh.box(2, top, r * 27, UP * 1.6, f * 2.2, uv_scale=7)
        if j == 1:
            for sign in (-1, 1):
                mesh.box(0, top + r * sign * 24 + UP * 6, r * 1.2, UP * 7, f * 1.2, uv_scale=5)
            mesh.box(0, top + UP * 13, r * 25.2, UP * 1.3, f * 6, uv_scale=6)
        yaw = np.arctan2(f[0], f[2]) / 2
        rotation = (0, float(np.sin(yaw)), 0, float(np.cos(yaw)))
        keys, trolley_keys = [], []
        for i in range(24):
            phase = np.cos(i * np.pi / 12 + j)
            offset = 11 * phase - 3 if j == 1 else 15 * phase
            lower = stroke * smooth((phase - 0.6) / 0.35) if j == 1 else 0
            carriage = top + r * offset
            time = i * CRANE_PERIOD / 24
            trolley_keys.append([time, *map(float, carriage), *rotation])
            keys.append([time, *map(float, carriage - UP * (lift + lower)), *rotation])
        movers = ctx.layout.setdefault("movers", [])
        carriage_part, rope_part = ("WinchTower", "DropHoist") if j == 1 else ("Trolley", "Hoist")
        for part, motion in ((carriage_part, trolley_keys), (rope_part, keys), ("TimberLoad", keys)):
            stomp = j == 1 and part == "TimberLoad"
            cycles = 1 if stomp else 4
            mover = {"name": f"Crane{j}" if part == "TimberLoad" else f"{part}{j}", "model": "al_logs",
                     "object": part, "period": cycles * CRANE_PERIOD,
                     "keys": [[time + cycle * CRANE_PERIOD, *pose] for cycle in range(cycles) for time, *pose in motion]}
            if stomp:
                mover.update(hazard="Stomp", aiAvoids=True, collider=[5.7, 6.6, 15.8], sound="al_winch.ogg", soundRange=[5, 54])
            movers.append(mover)
    ctx.details.append(mesh)


def _wooded_point(ctx) -> None:
    """Block the view straight down the lake with pines rooted on a spur of snow-covered rock."""
    p = ctx.props
    for x, z, size in ((-90, -424, 1.1), (-100, -429, .95), (-79, -425, .85), (-93, -437, .9)):
        p.place("al_pine", "Wooded Point", x, z, x, size, .2)
    for x, z, size in ((-98, -422, 1.1), (-84, -419, .97), (-83, -434, 2.0), (-74, -431, 1.45)):
        p.place("al_boulder", "Wooded Point", x, z, z, size, .2)


def _boundary(ctx, points: np.ndarray) -> None:
    """Join the shared barriers at their actual end posts. No curtain crosses the junction."""
    g = ctx.world.track.size
    wall = MeshData("PisteWalls", ["COL"])
    bounds = ctx.collision.setdefault("Bounds", MeshData("PisteBounds", ["COL"]))
    lo, hi, top = (UP * h * g for h in (WALL_BOTTOM, WALL_TOP, CURTAIN_TOP))
    for a, b in zip(points, points[1:]):
        for start, end in ((a, b), (b, a)):
            wall.flat_quad(0, (start + lo, start + hi, end + hi, end + lo), ((0, 0),) * 4)
            bounds.flat_quad(0, (start + hi, start + top, end + top, end + hi), ((0, 0),) * 4)
    ctx.walls.append(wall)


def _forest_junction(ctx) -> None:
    """Snowbanks flare out to the tree line. Beyond the full-width mouth the road is closed west of the pass."""
    road, t = ctx.world.main, ctx.world.track
    s = road.spline
    start = next(a for a, _, zone in road.zones if zone == "landing")
    end = next(b for _, b, zone in road.zones if zone == "junction")
    mesh = MeshData("ForestJunction", [t.mat(m) for m in ("Snow", "Wood", "Kerb", "TurnArrow", "WinchLamp")])
    near = s.point(end) - s.right(end) * road.barrier_at(end)
    far = s.point(end) + s.right(end) * road.barrier_at(end)
    west = np.array([BLOCK_X, CROSS_Y, near[2]])
    south = np.array([BLOCK_X, CROSS_Y, far[2]])
    for side, corner in ((-1, near), (1, west)):
        post = s.point(start) + s.right(start) * side * road.barrier_at(start)
        z = np.linspace(post[2], near[2], 68)
        x = post[0] + (PISTE_X - side * PISTE_HALF - post[0]) * smooth((post[2] - z) / 72)
        y = ctx.terrain.surface(np.column_stack((x, z)))
        edge = np.column_stack((x, y, z))
        edge[0] = post
        edge[-1, 1] = CROSS_Y
        mesh.bank(0, edge, side, np.asarray(SNOWBANK) * t.size, 4.8)
        _boundary(ctx, np.vstack((edge, corner)))
        mesh.beam(1, edge[-1], corner, .5, .2, 1.4, 3)
        for q in edge[4::9]:
            mesh.box(1, q + UP * 1.8, EAST * .15, UP * 2.2, NORTH * .15)
            mesh.box(2, q + UP * 3.4, EAST * .19, UP * .62, NORTH * .19, uv_scale=1.2)
    _boundary(ctx, np.array([west, south, far]))
    mesh.beam(1, south, far, .6, .3, 1.1, 3)
    for x in np.linspace(BLOCK_X, far[0], 24):
        mesh.box(1, np.array([x, CROSS_Y + .9, far[2]]), EAST * .28, UP * 1.3, NORTH * .42)

    # Red and white trestles span both lanes and shoulders. The road remains visible between the two boards.
    ends = np.linspace(west, south, 4)
    for a, b in zip(ends, ends[1:]):
        for q in (a + NORTH * -1.3, b + NORTH * 1.3):
            mesh.box(1, q + UP * 1.55, EAST * .34, UP * 1.8, NORTH * .32)
            mesh.box(4, q + UP * 3.65, EAST * .38, UP * .35, NORTH * .38)
        for h in (.8, 2.45):
            mesh.box(2, (a + b) / 2 + UP * h + EAST * .42, EAST * .18, UP * .55, (b - a) * .49, uv_scale=2.2)

    # East points left as seen looking downhill. Repeat the arrows across the whole approach.
    for x in (PISTE_X - 44, PISTE_X, PISTE_X + 44):
        board = np.array([x, CROSS_Y + 4.0, far[2]])
        mesh.box(1, board, EAST * 9, UP * 2.5, NORTH * .42, uv_scale=4)
        for offset in (-7, 7):
            mesh.box(1, board + EAST * offset - UP * 2.2, EAST * .32, UP * 2.1, NORTH * .35)
        for offset in (-5, 0, 5):
            for sign in (-1, 1):
                c = board + EAST * offset + UP * sign * .85 + NORTH * .5
                mesh.box(3, c, EAST * 1.2 - UP * sign * .85, UP * .47, NORTH * .1)
        ctx.layout["bakedLights"].append({"pos": (board + NORTH * 2).tolist(), "color": [1, .52, .16],
                                           "range": 9, "intensity": 4})
    ctx.details.append(mesh)

    # Reserve both shoulders as well as the asphalt over the brow, where there is no racing spline.
    p = ctx.props
    for x in range(CREST_X, -321, 10):
        p.occupied.append((x, CROSS_Z, 21))
    for x in range(CREST_X, BLOCK_X, 8):
        for side in (-1, 1):
            p.place("al_pine", "Winter Road", x + p.r(-2, 2), CROSS_Z + side * p.r(27, 38),
                    p.r(0, 360), p.r(.8, 1.35))


def village(ctx) -> None:
    """Chalets on both sides of the village street, snowmen and lamps, chapels on the knolls round the lake."""
    p, road = ctx.props, ctx.world.main
    g = ctx.world.track.size
    a, b, _ = next(zn for zn in road.zones if zn[2] == "village")
    s = road.spline
    for k, d in enumerate(np.arange(a + 6, b - 6, 15.0 * g)):
        for side in (-1.0, 1.0):
            depth = p.sizes["al_chalet"][2] * g
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 2.5 * g + depth / 2)
            if (k + (side > 0)) % 4 == 3:
                p.place("al_snowman", "Village", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.3)
                continue
            p.place("al_chalet", "Village", q[0], q[2], p.face_road(q[0], q[2]), p.r(0.9, 1.05), -0.4)
    for d in np.arange(a + 10, b - 6, 22.0 * g):
        side = 1.0 if int(d / (22 * g)) % 2 else -1.0
        q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 0.9 * g)
        lamp = p.place("street_lamp", "Village", q[0], q[2], p.face_road(q[0], q[2]), 1.0, 0.2)
        if lamp:
            bulb = np.array(lamp["pos"]) + UP * p.sizes["street_lamp"][1] * g * .85
            ctx.layout["bakedLights"].append({"pos": (bulb - s.right(d) * side).tolist(), "color": [1, .64, .29],
                                               "range": 12, "intensity": 5})
    f = ctx.world.finish
    for k in (14, 30, 46, -60):
        d = f + k * g
        for side in (-1.0, 1.0):
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 2.2 * g)
            p.place("al_snowman", "Start", q[0], q[2], p.face_road(q[0], q[2]) + p.r(-20, 20), p.r(0.9, 1.15), 0.3)
    for x, z, scale in ((-300, -370, 1.1), (60, -310, 0.95), (-150, -490, 1.0)):
        p.place("al_chapel", "Landmarks", x, z, p.face_road(x, z), scale, 3.0)
    for x, z in ((-480, -470), (-360, -480), (-220, -370), (-90, -320), (230, -470), (330, -420)):
        p.place("al_chalet", "Lake Chalets", x, z, p.face_road(x, z), p.r(0.9, 1.1), 2.0)


def slopes(ctx) -> None:
    """Hay huts and boulders on the open slopes, tyre stacks in the hairpins."""
    p, world = ctx.props, ctx.world
    g = world.track.size
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size

    def open_ground(x: float, z: float) -> bool:
        q = np.array([[x, z]])
        return lake(q)[0] < -0.25 and rim(q)[0] < 30

    for x, z in ((330, -260), (40, -200), (330, -100), (40, -40), (-120, 120), (-420, 260), (-100, 330), (-520, -200)):
        item = p.place("al_hut", "Huts", x, z, p.r(0, 360), p.r(0.9, 1.1), 3.0)
        if item:
            for _ in range(3):
                ang = p.r(0, 2 * np.pi)
                hx, hz = item["pos"][0] + np.cos(ang) * p.r(5, 8) * g, item["pos"][2] + np.sin(ang) * p.r(5, 8) * g
                p.place("haybale", "Huts", hx, hz, p.r(0, 360), p.r(0.9, 1.1), 0.5)
    p.scatter("al_boulder", "Boulders", 120, (x0 + 30, z0 + 30, x0 + w - 30, z0 + h - 30), (0.7, 1.8), 2.0, open_ground)
    road = world.main
    s = road.spline
    last = -100.0
    for d in np.arange(0.0, s.length, 2.0):
        k = float(s.curvature(d))
        if abs(k) < 1 / 30 or d - last < 40 or road.zone(d).item() not in ("country", "forest"):
            continue
        last = d
        side = -1.0 if k > 0 else 1.0
        for j in range(-3, 4):
            dj = d + j * 2.6 * g
            q = s.point(dj) + s.right(dj) * side * (float(road.barrier_at(dj)) + 1.4 * g)
            p.place("tires", "Tire Stacks", q[0], q[2], p.r(0, 360), p.r(0.95, 1.05), 0.2)


def ski_run(ctx) -> None:
    """Four staggered files of pines, with an open centre and two gently weaving side lanes."""
    p = ctx.props
    for row in range(12):
        for column, offset in enumerate((-49, -19, 19, 49)):
            z = -26 + row * 23 + (column % 2) * 11.5
            x = PISTE_X + offset + 4 * np.sin(z / 33)
            p.place("al_pine", "Ski Run Pines", x, z, p.r(0, 360), p.r(.65, 1.0), force=True)
    # The road bed excludes other scenery along the straight, but not inside the empty turning apron.
    for x in range(PISTE_X - PISTE_HALF, PISTE_X + PISTE_HALF + 1, 12):
        p.occupied.append((x, -66, 22))


def forest(ctx) -> None:
    """Pines beside the roads beyond the barriers, thick along the forest descent, more of them as models on the
    slopes near the road and as single-tree cards further off, every tree standing on the ground at its trunk."""
    p, world, rng = ctx.props, ctx.world, ctx.rng
    g = world.track.size
    (x0, z0), (w, h) = world.track.terrain_min, world.track.terrain_size
    for road in world.roads:
        s = road.spline
        for d in np.arange(0.0, s.length, 7.0 * g):
            zone = road.zone(d).item()
            if zone in road.open or zone in ("village", "bridge", "ramp", "gap", "cave") or p.rng.random() < (0.1 if zone in ("forest", "ski") else 0.5):
                continue
            side = -1.0 if p.rng.random() < 0.5 else 1.0
            sc = p.r(0.8, 1.25)
            q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + p.r(2.0, 8.0) * g + p.footprint("al_pine", sc))
            p.place("al_pine", "Pines", q[0], q[2], p.r(0, 360), sc, 1.5)

    def wooded(xz: np.ndarray) -> np.ndarray:
        x, z = xz[:, 0], xz[:, 1]
        return (lake(xz) < -0.25) & (rim(xz) < 40) & ((x < -300) | (np.sin(x / 37.0) * np.cos(z / 29.0) > -0.2))

    pts = np.stack([rng.uniform(x0 + 20, x0 + w - 20, 14000), rng.uniform(z0 + 20, z0 + h - 20, 14000)], 1)
    west = rng.random(len(pts)) < 0.5
    pts[west, 0] = rng.uniform(x0 + 20, -300, west.sum())
    pts = pts[wooded(pts) & (world.clearance(pts) > 4.0 * g) & ~ctx.terrain.capped(pts)]
    near = world.clearance(pts) < 70.0
    for x, z in pts[near][:300]:
        p.place("al_pine", "Pines", x, z, p.r(0, 360), p.r(0.8, 1.3), 2.0)
    # Tree cards have no occupied radius. Keep even the largest canopy off the full junction and the extension.
    apron = (pts[:, 0] < -320) & (pts[:, 1] > CROSS_Z - 34) & (pts[:, 1] < -38)
    far = pts[~near & ~apron][:2600]
    tints = np.clip(np.array([0.92, 0.96, 1.0]) * rng.uniform(0.85, 1.05, (len(far), 1)), 0, 1)
    ctx.foliage.trees("Pines", "PineTree", far, (9.0, 15.0), 0.93, tints=tints)


TRACK = AlpinePass()
