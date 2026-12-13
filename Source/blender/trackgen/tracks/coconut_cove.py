# myoo-ignore: comments-in-file-header
"""Coconut Cove: a tropical island circuit, half of it through the rainforest.

The sea lies to the south. The main loop runs counter-clockwise seen from above. The grid stands on the beach road
heading east, open to the sand and the shallows on both sides. The road jumps the river's mouth from one pier to the
next, climbs over the headland under the rock arch and turns inland into the rainforest, where giant trees spread
their roots across the path. Beyond the waterfall the road curls under a canopy of kapoks. A high timber bridge cuts
across the bends through the village and its firelit square. Both lines climb to a hollow log over the river.
The last giants give way to palms on the way down to the lagoon. Beyond the lagoon
ford and the long way round its shore, beached fishing boats split the sand straight into lanes.
"""
import numpy as np

from ..spline import Spline
from ..track import CoverSpec, JumpSpec, RoadSpec, Track, WaterSpec, road_field, side_uv, smooth
from . import cove_props

SEA_LEVEL = -0.6
COAST_Z = -398.0  # where the sand starts falling towards the sea
LAGOON_LEVEL = 0.0
FALLS = (10.0, 330.0)
LOG = ((148, -66), (-140, -41))

# Main loop as (x, z, road height, half width), counter-clockwise from the west end of the beach road.
LAYOUT = (
    # The beach road, heading east.
    (-360, -380, 1.2, 7.5), (-280, -384, 1.2, 7.5), (-240, -382, 1.2, 8.0), (-200, -380, 1.2, 11.5),
    (-136, -386, 1.2, 11.5), (-97, -384, 1.2, 8.0), (-50, -380, 1.4, 7.5),
    # Over the river's mouth from pier to pier.
    (0, -378, 1.8, 8.0), (40, -376, 2.0, 8.0), (80, -374, 1.8, 8.0), (130, -366, 2.4, 7.0),
    # Over the headland under the rock arch.
    (180, -352, 5.0, 7.0), (230, -336, 9.0, 7.0), (280, -350, 12.0, 7.0), (330, -336, 12.0, 7.0), (370, -290, 10.0, 7.0),
    (392, -230, 8.0, 7.0),
    # Into the rainforest, north along the east of the island.
    (404, -170, 8.0, 6.5), (380, -102, 9.0, 7.5), (394, -46, 11.0, 7.0), (453, 18, 15.0, 6.5),
    (474, 88, 21.0, 6.5), (443, 158, 25.0, 7.0), (381, 184, 26.0, 7.0),
    # A descending hook up to the waterfall shelf, with the stream spilling over the road to the south.
    (330, 210, 24.0, 7.0), (292, 274, 21.0, 6.5), (233, 289, 19.0, 6.5), (156, 268, 20.0, 6.5),
    (88, 280, 22.0, 6.5), (42, 291, 23.0, 6.0), (10, 292, 23.0, 6.0), (-35, 290, 23.0, 6.0),
    (-95, 270, 22.0, 6.5), (-130, 244, 21.0, 6.5),
    # Climb the west bank and double back through the first houses.
    (-156, 241, 21.0, 7.0), (-211, 260, 23.0, 7.0), (-287, 286, 25.0, 7.0), (-375, 281, 24.0, 7.0),
    (-448, 247, 22.0, 7.5), (-488, 202, 20.0, 8.0), (-479, 154, 19.0, 8.0), (-430, 132, 18.0, 7.5),
    # Below the walkway, take the south loop or cut between the huts. Swing north around the fire.
    (-394, 121, 18.0, 7.0), (-372, 88, 17.5, 7.0), (-369, 37, 16.0, 7.0), (-348, 3, 15.0, 7.5),
    (-298, 4, 14.0, 7.5), (-258, 49, 14.5, 7.0), (-227, 117, 16.0, 7.0), (-183, 142, 17.0, 8.0),
    (-143, 129, 17.0, 7.5), (-100, 72, 16.0, 7.0), (-61, 55, 15.0, 7.0),
    # Cross the river low and wind round the east bank to the foot of the ridge.
    (14, 65, 14.0, 7.0), (77, 36, 13.0, 7.5), (125, 43, 12.0, 7.5), (160, 86, 12.0, 7.0),
    (212, 105, 11.5, 7.0), (270, 96, 11.5, 7.0),
    # Climb the ridge, then drop through a split trunk spanning the river.
    (310, 70, 12.0, 7.0), (318, 30, 14.0, 7.0), (290, -4, 17.0, 7.0), (240, -20, 21.0, 7.0),
    (189, -51, 24.0, 6.5), (148, -66, 23.0, 5.7), (69, -70, 18.0, 5.7), (-6, -60, 12.0, 5.7),
    (-80, -43, 9.0, 5.7), (-140, -41, 7.5, 5.7), (-193, -60, 6.5, 6.5), (-250, -56, 6.0, 6.5),
    # Out of the forest and down round the lagoon to the beach.
    (-310, -90, 5.0, 7.0), (-340, -150, 4.0, 7.0), (-400, -168, 3.0, 7.0), (-466, -178, 2.5, 7.0), (-516, -222, 2.0, 7.0),
    (-528, -292, 1.6, 7.0), (-500, -350, 1.4, 7.0), (-440, -384, 1.2, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
# Stay on the strand past the net sheds before swinging into the water behind them.
SHORTCUT = [(-352, 3.8, -160), (-381, 2.7, -173), (-405, 1.3, -196), (-415, 0.2, -222),
            (-418, -0.3, -262), (-428, -0.3, -312), (-424, 0.6, -350),
            (-404, 1.1, -373), (-370, 1.2, -381)]
# Both dirt approaches follow the street before peeling away behind the huts. The timber span clears the river
# upstream of the village bridge, crossing the valley in one sweep instead of following the meanders below.
TREETOPS = [(-430, 18, 132), (-394, 18, 125), (-332, 22, 159), (-245, 34, 194), (-173, 38, 202),
            (-91, 36, 181), (9, 33, 185), (93, 29, 178), (170, 19.5, 182), (213, 14, 170),
            (236, 11.5, 129), (249, 11.5, 106), (270, 11.5, 96)]
VILLAGE = ((-488, 202), (270, 96))
CAMPFIRE = (-181, 104)
ROAD_SPLINE = Spline(MAIN, True)
WALK_SPLINE = Spline(TREETOPS, False)

# The river from the pool under the waterfall down through the jungle valley to its mouth in the sea, heights along it.
RIVER = [(10, 19.0, 268), (12, 18.0, 240), (0, 16.0, 190), (20, 13.0, 128), (0, 10.5, 60), (14, 8.5, -10), (20, 7.0, -46),
         (30, 5.5, -120), (20, 4.0, -200), (40, 2.5, -280), (40, 1.0, -340), (40, 0.0, -390), (40, 0.0, -440)]
LAGOON = [(-430, 0, -236), (-430, 0, -312)]
# The headland as discs (x, z, radius) with a flat top.
HEADLAND = ((230, -372, 50), (292, -386, 56), (350, -366, 46), (322, -432, 42))
HEADLAND_TOP = 13.0
LIGHTHOUSE = (321.0, -383.0)


def coast(xz: np.ndarray) -> np.ndarray:
    """Distance seaward of the inland edge of the beach (negative inland)."""
    x = xz[:, 0]
    bays = 14.0 * smooth((np.abs(x) - 150) / 90) * np.sin(x / 41.0 + 0.5)
    return COAST_Z + 4.0 * np.sin(x / 57.0 + 1.0) + bays - xz[:, 1]


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance outside the island's playable interior (wavy in plan), 0 inside it and on the sea side."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 12.0 * np.sin(x / 37.0 + 0.2) + 9.0 * np.sin(z / 29.0 - 0.5)
    ex = np.maximum(np.abs(x) - 572.0 - wave, 0)
    ez = np.maximum(z - 392.0 - wave, 0)
    return np.hypot(ex, ez) * smooth((z + 420) / 90)


def headland(xz: np.ndarray) -> np.ndarray:
    """Height of the headland's plateau, falling in rocky cliffs to the sea (0 away from it)."""
    out = np.zeros(len(xz))
    for hx, hz, r in HEADLAND:
        d = np.hypot(xz[:, 0] - hx, xz[:, 1] - hz)
        out = np.maximum(out, smooth((r - d) / 20.0))
    return out


def cliffs(xz: np.ndarray) -> np.ndarray:
    """Height of the cliffs along the north of the island, rising behind the road at their foot, with the notch the
    waterfall comes down."""
    x, z = xz[:, 0], xz[:, 1]
    face = smooth((z - 300.0 - 8.0 * np.sin(x / 23.0)) / 26.0)
    notch = 1.0 - 0.35 * np.exp(-((x - FALLS[0]) / 14.0) ** 2) * smooth((z - 330.0) / 30.0)
    return (34.0 + 6.0 * np.sin(x / 41.0 + 0.7)) * face * notch


class CoconutCove(Track):
    name = "coconut_cove"
    title = "Coconut Cove"
    prefix = "CC"
    terrain_min = (-620.0, -560.0)
    terrain_size = (1240.0, 1000.0)
    centre = (0.0, -60.0)
    sky_radius = 1300.0
    road_blend = 16.0
    roads = (RoadSpec("Main", MAIN, 6.5, 4.0, widths=WIDTHS),
             RoadSpec("Shortcut", SHORTCUT, 4.6, 1.6, zone="lagoon", route="Route 1 (lagoon ford)"),
             RoadSpec("Treetops", TREETOPS, 5.0, 0.7, zone="treetops", route="Route 2 (treetops)"))
    finish_at = (-300.0, -383.0)
    zones = (("Main", (-360.0, -380.0), (-50.0, -380.0), "beach"),
             ("Main", (-240, -382), (-97, -384), "fishery"),
             ("Main", (180.0, -352.0), (370.0, -290.0), "headland"),
             ("Main", (404, -170), (156, 268), "jungle"),
             ("Main", (156, 268), (-95, 270), "ledge"),
             ("Main", (-95, 270), VILLAGE[0], "jungle"),
             ("Main", VILLAGE[0], VILLAGE[1], "village"),
             ("Main", VILLAGE[1], (189, -51), "jungle"),
             ("Main", (189, -51), LOG[0], "grove"),
             ("Main", *LOG, "log"),
             ("Main", LOG[1], (-193, -60), "grove"),
             ("Main", (-193, -60), (-250, -56), "jungle"),
             ("Main", (-320, -109), (-500, -350), "strand"),
             ("Main", (-500, -350), (-360, -380), "beach"),
             # Earth ramps up to the treetop walkways at both ends, so their decks start level with the ground.
             ("Treetops", (-430, 132), (-332, 159), "treeramp"),
             ("Treetops", (213, 170), (270, 96), "treeramp"),
             # The plank road starts behind the huts. At each fork the verge continues across its mouth.
             ("Treetops", (-430, 132), (-362, 140), "verge"),
             ("Treetops", (234, 133), (270, 96), "verge"))
    covers = (CoverSpec("Main", (272.0, -348.0), (290.0, -348.0), "arch", height=9.5, material="Rock"),)
    jumps = (JumpSpec("Main", (40.0, -376.0), gap=7.0, lip=1.7, ramp=12.0, drop=SEA_LEVEL + 0.2),)
    surfaces = {"country": "Road", "headland": "Road", "beach": "SandTrack", "jungle": "JunglePath", "village": "JunglePath",
                "treeramp": "JunglePath", "fishery": "SandTrack", "ledge": "Rock", "log": "Heartwood", "grove": "JunglePath",
                "strand": "SandTrack", "lagoon": "Sand", "treetops": "Planks", "ford": "Ford", "bridge": "Planks", "ramp": "Planks",
                "bridge_deck": "Planks", "bridge_walk": "Planks", "verge": "Meadow"}
    surface_tiles = {"Planks": 3.0, "Ford": 6.0, "Heartwood": 5.0, "Rock": 8.0}
    surface_across = {"Road": 14.0, "SandTrack": 16.0, "JunglePath": 16.0}
    surface_physics = {"SandTrack": "Sand", "Sand": "Sand", "JunglePath": "Dirt", "Meadow": "Dirt",
                       "Ford": "Ford", "Heartwood": "Wood"}
    runoff_physics = "Grass"
    dust_colours = {"Dirt": (0.6, 0.34, 0.22, 1.0)}
    fade_surfaces = ("JunglePath", "SandTrack", "Road")
    soft_edges = ("JunglePath", "SandTrack")
    barrier_styles = {"country": "rail", "headland": "wall", "jungle": "woodrail",
                      "treetops": "rope", "treeramp": "rope", "bridge": "rope", "log": "none", "grove": "woodrail",
                      "ledge": "rockwall"}
    runoff_zones = {"bridge": 0.9, "beach": 3.0, "fishery": 3.0, "ford": 1.2, "treetops": 0.7, "treeramp": 1.0,
                    "log": 0.6, "grove": 0.6, "ledge": 1.0}
    # Leave elbow room by the rope posts on both landings and on the turn down from the canopy.
    line_widths = {"fishery": 6.5, "jungle": 9.0, "treetops": 5.2, "treeramp": 5.2, "verge": 5.2,
                   "bridge": 8.0, "ramp": 8.0}
    # The lagoon is one continuous sand flat. The route has no painted edges or rope on the way into the water.
    open_zones = {"beach": 70.0, "fishery": 70.0, "village": 45.0, "verge": 16.0, "strand": 58.0, "lagoon": 58.0, "ford": 66.0}
    flush_zones = ("lagoon", "ford", "verge")
    stilt_zones = ("treetops", "log")
    runoff_surfaces = {"beach": "Sand", "fishery": "Sand", "strand": "Sand", "ledge": "Rock"}
    runoff_zone_physics = {"beach": "DeepSand", "fishery": "DeepSand", "strand": "DeepSand", "ledge": "Road"}
    ground_physics = {"Sand": "DeepSand"}
    curb_zones = ("country", "headland")
    shoulder_zones = ("country", "headland")
    tinted_surfaces = ("SandTrack", "JunglePath", "Planks", "Ford")
    bridge_piers = "wood"
    gantry_post = "Wood"
    waters = (WaterSpec("River", RIVER, 12.0, 6.0, -1.8, -0.7, sloped=True),
              WaterSpec("Lagoon", LAGOON, 38.0, 8.0, -0.64, LAGOON_LEVEL, ford=True))
    sea = {"level": SEA_LEVEL, "material": "Sea"}
    ground_materials = ("Sand", "Meadow", "Rock")
    ground_tiles = {"Sand": 6.0, "Meadow": 10.0, "Rock": 8.0}
    ground_fades = ("Sand", "Meadow")
    runoff_material = "Meadow"
    mountains = {"peak": (90, 160), "hills": (20, 40), "snow": 10000, "foot": "Meadow", "rock": "Rock", "snow_mat": "Rock",
                 "forest": ("Jungle", 3.28, 70, (10, 16)), "houses": ("cc_hut",)}
    unity = {
        "sky": "cc_sky", "sun": [55, 160, 0], "sunColor": [1.0, 0.96, 0.88], "sunIntensity": 1.35,
        "fill": [30, -20, 0], "fillColor": [0.65, 0.83, 1.0], "fillIntensity": 0.22,
        "ambientSky": [0.6, 0.75, 0.9], "ambientEquator": [0.6, 0.7, 0.66], "ambientGround": [0.42, 0.4, 0.32],
        "fog": [0.7, 0.88, 0.95], "fogDensity": 0.0008, "killHeight": -3.0,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Beach falling into the sea in the south, jungle hills inland rising with the road towards the cliffs in the
        north, the headland's plateau, and a rocky rim."""
        x, z = xz[:, 0], xz[:, 1]
        s = coast(xz)
        sea = 0.9 - 0.05 * np.maximum(s, 0) - 0.04 * np.maximum(s - 35, 0)
        u = np.maximum(-s, 0)
        hills = 3.0 * np.sin(x / 47.0 + 0.6) * np.cos(z / 43.0 - 0.4) + 1.5 * np.sin(x / 19.0 + z / 23.0)
        land = road_field(ROAD_SPLINE, xz) - 1.0 + hills * smooth((ROAD_SPLINE.nearest(xz)[1] - 12.0) / 40.0)
        # Hollows inland stay above the lagoon and the sea, which would otherwise show through them.
        land = np.maximum(land, LAGOON_LEVEL + 0.3)
        land = 0.9 + (land - 0.9) * smooth(u / 30.0)
        h = np.where(s > 0, sea, land) + cliffs(xz)
        # Ease the sand down to the ford on the open banks as well as along the racing line.
        distance = np.hypot(x - LAGOON[0][0], z - np.clip(z, LAGOON[-1][2], LAGOON[0][2]))
        sand = self.waters[1].bed + 0.11 * np.maximum(distance - 33.0, 0)
        h -= np.maximum(h - sand, 0) * smooth((75.0 - distance) / 17.0)
        # Leave daylight and a clear river valley beneath the unsupported road corridor.
        valley = smooth((110 - np.abs(z + 55)) / 65) * smooth((210 - np.abs(x)) / 60)
        river_bank = np.exp(-((x - 20) / 60) ** 2)
        h = h * (1 - valley) + (4 + 0.023 * (z + 70) + 4.5 * river_bank + hills * 0.2) * valley
        # The east bank rises towards the waterfall. Hollow it out under the last descending spans so the
        # bank never pierces the boards. The dirt ramps themselves are levelled by the road generator.
        east = (x > 92) & (x < 260) & (z > 106) & (z < 230)
        along, off = WALK_SPLINE.nearest(xz[east])
        under = WALK_SPLINE.point(along)[:, 1] - 4.0
        h[east] -= np.maximum(h[east] - under, 0) * smooth((38 - off) / 22)
        r = rim(xz)
        crags = 5.0 * np.sin(x / 13.0 + z / 11.0) * np.cos(x / 7.0 - z / 9.0)
        h += smooth(r / 110) * (34 + 9 * (np.sin(x / 47.0) + np.cos(z / 39.0)) + crags) + np.maximum(r - 70, 0) * 0.3
        top = HEADLAND_TOP + 0.4 * np.sin(x / 9.0) * np.cos(z / 7.0)
        return np.maximum(h, headland(xz) * (top + 20.0) - 20.0)

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Lush colour in soft patches, a little warmer near the beach and deeper green up in the jungle."""
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 33.0 + 0.7) * np.cos(z / 27.0 - 0.3) + 0.6 * np.sin(x / 13.0 - z / 17.0 + 2.1)
             + 0.35 * np.sin(x / 5.3 + z / 6.1)) / 1.95
        rise = np.clip((heights - 4.0) / 16.0, -1, 1)
        # The understorey stays cool even between shafts of sunlight. Let it run out at the lagoon.
        shade = smooth((z + 96) / 110) * smooth((300 - z) / 95) * smooth((405 - x) / 105)
        bright = (0.9 + 0.08 * n) * (1 - 0.31 * shade)
        return np.clip(np.stack([bright * (0.98 - 0.08 * rise), bright * (1.0 - 0.03 * rise), bright * (0.92 - 0.04 * rise)],
                                1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Sand on the beach (seaward of the beach road, so the edge hides under it), on the seabed, round the lagoon
        and on the river's banks near the sea, rock on the cliffs and steep cells and meadow everywhere else."""
        out = np.ones(len(centres), int)
        main = world.main
        d, dist = main.spline.nearest(centres)
        zone = main.zone(d)
        beach = np.isin(zone, ("beach", "fishery"))
        offset = ((centres - main.spline.point(d)[:, [0, 2]]) * main.spline.right(d)[:, [0, 2]]).sum(1)
        near_beach = beach & (dist < 40)
        sandy = np.where(near_beach, offset > 0, (coast(centres) > 2.0) & (headland(centres) < 0.3))
        sandy |= ((heights < 0.4) | (world.water_distance(centres) < 6.0)) & (coast(centres) > -40)
        sandy |= (world.waters[1].distance(centres) < 74.0) | ((zone == "strand") & (dist < 42))
        out[sandy] = 0
        cliff = headland(centres)
        cliff = (cliff > 0.02) & (cliff < 0.8) & (coast(centres) > 0)
        out[((normals[:, 1] < 0.84) | cliff) & (heights > -3.0)] = 2
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 2:
            return side_uv(p, n, 8.0) if n[1] < 0.8 else (p[0] / 8.0, p[2] / 8.0)
        if slot == 0:
            return p[0] / 6.0, p[2] / 6.0
        return p[0] / 10.0, p[2] / 10.0

    def mountain_ridge(self, angle: float, ridge: float) -> float:
        """Under water towards the sea, with a volcano rising out of the ring in the north-north-east."""
        land = self.backdrop_hills(angle)
        cone = np.radians(12.0)
        da = abs((angle - cone + np.pi) % (2 * np.pi) - np.pi)
        volcano = 255.0 - 420.0 * da - 40.0 * float(smooth(1 - da / 0.045))
        return max(ridge, volcano) * land - 12.0 * (1 - land)

    def backdrop_hills(self, angle: float) -> float:
        """Land in every direction but out to sea in the south."""
        from_south = abs(angle % (2 * np.pi) - np.pi)
        return float(smooth((np.degrees(from_south) - 60.0) / 40.0))

    def decorate(self, ctx) -> None:
        cove_props.place_all(ctx, LIGHTHOUSE, FALLS, CAMPFIRE)


TRACK = CoconutCove()
