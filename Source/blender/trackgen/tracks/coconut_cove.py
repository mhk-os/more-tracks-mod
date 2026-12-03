# myoo-ignore: comments-in-file-header
"""Coconut Cove: a tropical island circuit, half of it through the rainforest.

The sea lies to the south. The main loop runs counter-clockwise seen from above. The grid stands on the beach road
heading east, open to the sand and the shallows on both sides. The road jumps the river's mouth from one pier to the
next, climbs over the headland under the rock arch and turns inland into the rainforest, where giant trees spread
their roots across the path. It runs north along the east of the island and west along the foot of the cliffs past
the waterfall. Back east down the jungle valley it runs through the village of huts round the campfire, open to drive
around in, while the treetop route climbs onto plank walkways on stilts past the treehouses above it. Lower down the
valley it winds west again between the giant trees, leaves the forest in the west and comes down past the lagoon (the
lagoon route fords straight through it) to the beach.
"""
import numpy as np

from ..spline import Spline
from ..track import CoverSpec, JumpSpec, RoadSpec, Track, WaterSpec, road_field, side_uv, smooth
from . import cove_props

SEA_LEVEL = -0.6
COAST_Z = -398.0  # where the sand starts falling towards the sea
LAGOON_LEVEL = 0.0
FALLS = (10.0, 330.0)  # foot of the cliff the waterfall comes down, where the river starts

# Main loop as (x, z, road height, half width), counter-clockwise from the west end of the beach road.
LAYOUT = (
    # The beach road, heading east.
    (-360, -380, 1.2, 7.5), (-280, -384, 1.2, 7.5), (-200, -380, 1.2, 7.5), (-120, -386, 1.2, 7.5), (-50, -380, 1.4, 7.5),
    # Over the river's mouth from pier to pier.
    (0, -378, 1.8, 6.5), (40, -376, 2.0, 6.5), (80, -374, 1.8, 6.5), (130, -366, 2.4, 7.0),
    # Over the headland under the rock arch.
    (180, -352, 5.0, 7.0), (230, -336, 9.0, 7.0), (280, -350, 12.0, 7.0), (330, -336, 12.0, 7.0), (370, -290, 10.0, 7.0),
    (392, -230, 8.0, 7.0),
    # Into the rainforest, north along the east of the island.
    (404, -170, 8.0, 6.5), (384, -110, 9.0, 6.5), (410, -50, 10.0, 6.5), (388, 10, 12.0, 6.5), (414, 70, 14.0, 6.5),
    (396, 130, 16.0, 6.5), (408, 184, 17.0, 6.5),
    # West along the foot of the cliffs, past the waterfall.
    (380, 232, 18.0, 6.5), (320, 254, 19.0, 6.5), (250, 240, 20.0, 6.5), (180, 262, 21.0, 6.5), (110, 244, 21.5, 6.5),
    (50, 262, 22.0, 6.5), (-10, 250, 22.0, 6.5), (-70, 262, 21.5, 6.5), (-130, 244, 21.0, 6.5),
    # Back east through the jungle valley over the river.
    (-180, 226, 20.0, 7.0), (-196, 190, 19.0, 7.0), (-176, 156, 18.0, 7.0), (-130, 136, 17.0, 7.0),
    (-60, 118, 16.0, 6.5), (10, 130, 15.0, 6.5), (80, 112, 14.0, 6.5), (150, 126, 13.0, 6.5), (220, 108, 12.0, 6.5),
    (270, 96, 11.5, 7.0),
    # And west again, lower down the valley.
    (310, 70, 11.0, 7.0), (318, 30, 10.5, 7.0), (290, -4, 10.0, 7.0), (240, -20, 9.5, 7.0),
    (170, -40, 9.0, 6.5), (100, -26, 8.5, 6.5), (30, -48, 8.0, 6.5), (-40, -30, 7.5, 6.5), (-110, -50, 7.0, 6.5),
    (-180, -34, 6.5, 6.5), (-250, -56, 6.0, 6.5),
    # Out of the forest and down round the lagoon to the beach.
    (-310, -90, 5.0, 7.0), (-340, -150, 4.0, 7.0), (-400, -168, 3.0, 7.0), (-466, -178, 2.5, 7.0), (-516, -222, 2.0, 7.0),
    (-528, -292, 1.6, 7.0), (-500, -350, 1.4, 7.0), (-440, -384, 1.2, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
SHORTCUT = [(-352, 3.8, -160), (-390, 1.0, -214), (-418, -0.3, -262), (-428, -0.3, -312), (-424, 0.6, -350),
            (-404, 1.1, -373), (-370, 1.2, -381)]
# The treetop walkways on stilts above the village, from the bend at the head of the valley to the village's east end.
# They leave and rejoin the main road level with it, so no step shows where their surface meets its.
TREETOPS = [(-190, 19.5, 206), (-175, 19.7, 201), (-148, 23.2, 191), (-100, 27.0, 186), (-40, 28.0, 194), (20, 27.0, 184),
            (80, 25.0, 190), (140, 22.0, 178), (190, 17.0, 152), (228, 11.8, 115), (240, 11.7, 103)]
VILLAGE = ((-176.0, 156.0), (220.0, 108.0))
CAMPFIRE = (44.0, 80.0)  # the village's plaza, south of the road
ROAD_SPLINE = Spline(MAIN, True)

# The river from the pool under the waterfall down through the jungle valley to its mouth in the sea, heights along it.
RIVER = [(10, 19.0, 300), (12, 18.0, 250), (0, 16.0, 190), (20, 13.0, 128), (0, 10.5, 60), (14, 8.5, -10), (20, 7.0, -46),
         (30, 5.5, -120), (20, 4.0, -200), (40, 2.5, -280), (40, 1.0, -340), (40, 0.0, -390), (40, 0.0, -440)]
LAGOON = [(-430, 0, -236), (-430, 0, -312)]
# The headland as discs (x, z, radius) with a flat top.
HEADLAND = ((230, -372, 50), (292, -386, 56), (350, -366, 46), (322, -432, 42))
HEADLAND_TOP = 13.0
LIGHTHOUSE = (326.0, -446.0)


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
             RoadSpec("Treetops", TREETOPS, 4.0, 0.4, zone="treetops", route="Route 2 (treetops)"))
    finish_at = (-300.0, -383.0)
    zones = (("Main", (-360.0, -380.0), (-50.0, -380.0), "beach"),
             ("Main", (180.0, -352.0), (370.0, -290.0), "headland"),
             ("Main", (404.0, -170.0), (408.0, 184.0), "jungle"),
             ("Main", (-180.0, 226.0), VILLAGE[0], "jungle"),
             ("Main", VILLAGE[0], VILLAGE[1], "village"),
             ("Main", (310.0, 70.0), (-250.0, -56.0), "jungle"),
             ("Main", (-500.0, -350.0), (-440.0, -384.0), "beach"),
             # Earth ramps up to the treetop walkways at both ends, so their decks start level with the ground.
             ("Treetops", (-190.0, 206.0), (-160.0, 194.0), "treeramp"),
             ("Treetops", (214.0, 130.0), (240.0, 103.0), "treeramp"))
    covers = (CoverSpec("Main", (272.0, -348.0), (290.0, -348.0), "arch", height=9.5, material="Rock"),)
    jumps = (JumpSpec("Main", (40.0, -376.0), gap=7.5, lip=1.6, ramp=13.0, drop=SEA_LEVEL - 0.6),)
    surfaces = {"country": "Road", "headland": "Road", "beach": "SandTrack", "jungle": "JunglePath", "village": "JunglePath",
                "treeramp": "JunglePath",
                "lagoon": "SandTrack", "treetops": "Planks", "ford": "Ford", "bridge": "Planks", "ramp": "Planks",
                "bridge_deck": "Planks", "bridge_walk": "Planks"}
    surface_tiles = {"Planks": 3.0, "Ford": 6.0}
    surface_across = {"Road": 14.0, "SandTrack": 16.0, "JunglePath": 16.0}
    surface_physics = {"SandTrack": "Sand", "JunglePath": "Dirt", "Ford": "Ford"}
    runoff_physics = "Grass"
    dust_colours = {"Dirt": (0.6, 0.34, 0.22, 1.0)}
    fade_surfaces = ("JunglePath", "SandTrack", "Road")
    soft_edges = ("JunglePath", "SandTrack")
    barrier_styles = {"country": "rail", "headland": "wall", "jungle": "woodrail", "lagoon": "rope", "ford": "rope",
                      "treetops": "rope", "treeramp": "rope", "bridge": "rope"}
    runoff_zones = {"bridge": 0.9, "beach": 3.0, "ford": 1.2, "treetops": 0.4, "treeramp": 0.8}
    # The beach is open to the sand and the shallows, the deep water resetting the karts, and so is the village.
    open_zones = {"beach": 70.0, "village": 58.0}
    stilt_zones = ("treetops",)
    runoff_surfaces = {"beach": "Sand", "lagoon": "Sand", "ford": "Sand"}
    curb_zones = ("country", "headland")
    shoulder_zones = ("country", "headland")
    tinted_surfaces = ("SandTrack", "JunglePath", "Planks", "Ford")
    bridge_piers = "wood"
    gantry_post = "Wood"
    waters = (WaterSpec("River", RIVER, 5.0, 6.0, -1.8, -0.7, sloped=True),
              WaterSpec("Lagoon", LAGOON, 38.0, 8.0, -2.6, LAGOON_LEVEL, ford=True))
    sea = {"level": SEA_LEVEL, "material": "Sea"}
    ground_materials = ("Sand", "Meadow", "Rock")
    ground_tiles = {"Sand": 6.0, "Meadow": 10.0, "Rock": 8.0}
    ground_fades = ("Sand", "Meadow")
    runoff_material = "Meadow"
    mountains = {"peak": (90, 160), "hills": (20, 40), "snow": 10000, "foot": "Meadow", "rock": "Rock", "snow_mat": "Rock",
                 "forest": ("Jungle", 3.28, 70, (10, 16)), "houses": ("cc_hut",)}
    unity = {
        "sky": "cc_sky", "sun": [55, 160, 0], "sunColor": [1.0, 0.96, 0.88], "sunIntensity": 1.35,
        "fill": [30, -20, 0], "fillColor": [0.72, 0.86, 1.0], "fillIntensity": 0.32,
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
        bright = 0.9 + 0.08 * n
        return np.clip(np.stack([bright * (0.98 - 0.08 * rise), bright * (1.0 - 0.03 * rise), bright * (0.92 - 0.04 * rise)],
                                1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Sand on the beach (seaward of the beach road, so the edge hides under it), on the seabed, round the lagoon
        and on the river's banks near the sea, rock on the cliffs and steep cells and meadow everywhere else."""
        out = np.ones(len(centres), int)
        main = world.main
        d, dist = main.spline.nearest(centres)
        beach = main.zone(d) == "beach"
        offset = ((centres - main.spline.point(d)[:, [0, 2]]) * main.spline.right(d)[:, [0, 2]]).sum(1)
        near_beach = beach & (dist < 40)
        sandy = np.where(near_beach, offset > 0, (coast(centres) > 2.0) & (headland(centres) < 0.3))
        sandy |= ((heights < 0.4) | (world.water_distance(centres) < 6.0)) & (coast(centres) > -40)
        sandy |= world.waters[1].distance(centres) < 52.0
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
