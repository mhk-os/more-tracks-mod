# myoo-ignore: comments-in-file-header
"""The Junction: a station on the edge of a fault between five worlds.

Leave the updraft on a broken launch rail, visit the sun court, cut through the
skeleton of a sky serpent, dive into the reef, run the escapement and spiral back
down to the platforms. Each pair of gates faces across real empty space.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track
from . import the_junction_machines, the_junction_worlds

# x, z, height. Each straight transfer has level lead-in, runout and intermediate
# knots so the race clock can follow the same spline even on the legacy bridge.
STATION = (
    (-900, -945, 16), (-810, -945, 16), (-733, -957, 20), (-680, -1008, 24),
    (-689, -1075, 28), (-754, -1130, 26), (-793, -1203, 19), (-765, -1268, 14),
    (-701, -1306, 12), (-645, -1377, 18), (-600, -1425, 27), (-544, -1443, 36),
    (-479, -1428, 45), (-445, -1360, 54),
    (-445, -1280, 58), (-445, -1180, 58), (-445, -1080, 58), (-445, -1020, 58),
    (-407, -960, 54), (-340, -930, 48), (-290, -930, 48), (-240, -930, 48),
)
SUN = (
    (80, -930, 48), (135, -930, 48), (187, -930, 48), (264, -904, 44),
    (318, -839, 36), (377, -769, 27), (440, -754, 24), (498, -789, 30),
    (536, -846, 38), (594, -871, 48), (674, -853, 59), (751, -795, 66),
    (837, -773, 67), (915, -802, 58), (985, -790, 49), (1010, -729, 42),
    (966, -666, 35), (962, -585, 27), (1020, -520, 20), (1093, -473, 14), (1130, -406, 14),
    (1130, -352, 14), (1130, -300, 14),
)
BONES = (
    (1130, 20, 14), (1130, 70, 14), (1130, 111, 14), (1098, 177, 12),
    (1088, 250, 10), (1130, 312, 18), (1199, 381, 27), (1220, 460, 28),
    # The outer staircase runs to the east of the spine. Both forks leave the
    # same flat apron. Height changes only after the rails separate.
    (1231, 508, 28), (1279, 550, 31), (1324, 586, 39), (1338, 633, 44),
    (1313, 695, 40), (1274, 726, 33), (1233, 759, 28), (1220, 800, 28),
    (1201, 864, 29), (1140, 897, 32), (1060, 871, 40), (990, 869, 49),
    (937, 931, 54), (893, 981, 56), (823, 1000, 56), (770, 1000, 56), (715, 1000, 56),
)
REEF = (
    (395, 1000, 56), (345, 1000, 56), (295, 1000, 56), (210, 1033, 48),
    (155, 1082, 36), (90, 1104, 24), (27, 1071, 13), (-17, 1002, 2),
    (-58, 950, -7), (-126, 914, -15), (-202, 918, -20), (-266, 966, -22),
    (-309, 1039, -18), (-360, 1092, -10), (-446, 1082, -3), (-516, 1000, 4),
    (-582, 946, 11), (-654, 928, 17), (-724, 976, 22), (-795, 1000, 24),
    (-859, 1000, 24), (-920, 1000, 24),
)
CLOCK = (
    (-1240, 1000, 24), (-1294, 1000, 24), (-1348, 1000, 24), (-1443, 981, 29),
    (-1505, 908, 39), (-1514, 839, 47), (-1488, 764, 48), (-1480, 698, 48),
    # Hammers on the short brass line. The outside chain climb bypasses both.
    (-1480, 628, 48), (-1480, 550, 48), (-1480, 470, 48), (-1480, 394, 48),
    (-1480, 328, 48), (-1452, 261, 44), (-1377, 241, 38), (-1305, 254, 38),
    (-1262, 215, 43), (-1289, 156, 50), (-1375, 130, 61),
    (-1430, 81, 65), (-1430, 42, 65), (-1430, 5, 65),
)
HOME = (
    (-1430, -315, 65), (-1430, -370, 65), (-1430, -426, 65), (-1480, -507, 61),
    (-1559, -550, 54), (-1598, -621, 50), (-1578, -713, 56), (-1522, -795, 63), (-1456, -836, 74),
    (-1369, -811, 83), (-1314, -731, 90), (-1298, -652, 94), (-1263, -570, 92),
    (-1184, -518, 83), (-1078, -494, 71), (-978, -515, 57), (-921, -568, 46),
    (-922, -639, 39), (-978, -691, 32), (-1050, -706, 25), (-1135, -740, 18),
    (-1184, -811, 12), (-1166, -892, 11), (-1092, -938, 15), (-1018, -945, 16), (-957, -945, 16),
)
WORLDS = (STATION, SUN, BONES, REEF, CLOCK, HOME)
GATES = tuple((start[-1], end[0]) for start, end in zip(WORLDS, WORLDS[1:]))
SPINE = [(1220, h, z) for z, h in ((460, 28), (524, 28), (583, 26), (637, 22), (695, 26), (742, 28), (800, 28))]
GEAR = [(-1480, 48, 698), (-1491, 48, 650), (-1526, 49, 603), (-1554, 54, 556),
        (-1558, 57, 491), (-1540, 51, 431), (-1499, 48, 379), (-1480, 48, 328)]


def _main() -> RoadSpec:
    path = []
    for i, world in enumerate(WORLDS):
        if i:
            a, b = GATES[i - 1]
            path.extend(np.linspace(a, b, 5)[1:-1])
        path.extend(world)
    widths = tuple(8.7 if x == -445 or (x == -1480 and 328 <= z <= 698) else
                   8.2 if (x, z) in ((-900, -945), (-810, -945), (-957, -945)) else 7.5 for x, z, y in path)
    return RoadSpec("Main", [(x, y, z) for x, z, y in path], 7.5, 1.6, widths=widths)


def _cuts() -> tuple:
    cuts = []
    for a, b in GATES:
        start, end = np.array(a[:2]), np.array(b[:2])
        reserve = (end - start) * 0.1
        cuts.extend((("Main", a[:2], b[:2], "sill"), ("Main", start + reserve, end - reserve, "gap")))
    return tuple(cuts)


class Junction(Track):
    name = "the_junction"
    title = "The Junction"
    prefix = "JX"
    centre = (-220, -135)
    sky_radius = 2800.0
    # Only the lagoon has a continuous seabed. The rest of the world consists
    # of broken floating islands, including the two roads above the forks.
    terrain_min = (-900, 708)
    terrain_size = (1272, 600)
    cell = 6.0
    terrain_below_road = 1.25
    road_blend = 24.0
    line_widths = {"ash": 6.25, "hammer": 7.5}
    roads = (_main(), RoadSpec("Spine", SPINE, 5.7, 1.2, zone="spine", route="Route 1 (sky serpent)"),
             RoadSpec("Gear", GEAR, 6.2, 1.5, zone="gear", route="Route 2 (high gear)"))
    finish_at = STATION[0][:2]
    zones = (("Main", STATION[3][:2], STATION[12][:2], "ash"),
             ("Main", STATION[12][:2], STATION[17][:2], "lift"),
             ("Main", SUN[0][:2], SUN[-1][:2], "court"),
             ("Main", SUN[9][:2], SUN[15][:2], "aqueduct"),
             ("Main", BONES[2][:2], BONES[6][:2], "ash"),
             ("Main", BONES[7][:2], BONES[15][:2], "stairs"),
             ("Main", REEF[0][:2], REEF[-1][:2], "reef"),
             ("Main", REEF[8][:2], REEF[13][:2], "cave"),
             ("Main", CLOCK[0][:2], CLOCK[-1][:2], "clock"),
             ("Main", CLOCK[7][:2], CLOCK[12][:2], "hammer"),
             ("Main", HOME[2][:2], HOME[7][:2], "hall"),
             ("Main", HOME[7][:2], HOME[12][:2], "ash"),
             ("Main", HOME[12][:2], HOME[21][:2], "spiral"), *_cuts())
    jumps = (JumpSpec("Main", (-445, -1180), gap=9.375, lip=1.55, ramp=13, lip_far=0, drop=44, width=48),)
    stilt_zones = ("country", "ash", "lift", "ramp", "court", "aqueduct", "stairs", "spine", "clock", "hammer",
                   "gear", "hall", "spiral", "sill")
    surfaces = {"country": "Slab", "sill": "Slab", "ash": "Cinder", "lift": "Runway", "ramp": "Runway",
                "court": "Marble", "aqueduct": "SunTile", "stairs": "Marble", "spine": "Cinder", "reef": "Sand",
                "cave": "Mosaic", "clock": "Copper", "hammer": "Tread", "gear": "Runway", "hall": "SunTile",
                "spiral": "Runway", "bridge_walk": "Edging", "bridge_deck": "Basalt"}
    surface_across = {"Runway": 14, "SunTile": 12, "Tread": 10, "Copper": 13, "Mosaic": 13}
    surface_tiles = {"Slab": 8, "Cinder": 7, "Marble": 8, "Sand": 8}
    surface_physics = {"Cinder": "Dirt", "Sand": "Sand"}
    dust_colours = {"Dirt": (0.53, 0.47, 0.66, 0.82), "Sand": (0.81, 0.86, 0.78, 0.72),
                    "DeepSand": (0.79, 0.8, 0.72, 0.8)}
    fade_surfaces = ("Sand", "Cinder", "Runway")
    soft_edges = ("Sand",)
    tinted_surfaces = ("Slab", "Marble", "Cinder", "Sand", "Copper", "SunTile", "Runway", "Tread", "Mosaic")
    barrier_styles = {"country": "rockwall", "ash": "rockwall", "lift": "rail", "ramp": "rail", "court": "wall",
                      "aqueduct": "wall", "stairs": "wall", "spine": "rope", "reef": "rope", "cave": "rockwall",
                      "clock": "rail", "hammer": "rail", "gear": "rail", "hall": "wall", "spiral": "rail"}
    bridge_piers = ""
    gantry_post = "Brass"
    runoff_zones = {"ramp": 1.6}
    curb_zones = ("court", "aqueduct", "clock", "spiral")
    shoulder_zones = ()
    runoff_physics = "DeepSand"
    runoff_material = "Shoal"
    ground_materials = ("Shoal", "Lagoon")
    ground_fades = ("Shoal",)
    ground_tiles = {"Shoal": 8, "Lagoon": 13, "Basalt": 13}
    unity = {"sky": "jx_sky", "sun": [47, 138, 0], "sunColor": [1, 0.84, 0.72], "sunIntensity": 1.21,
             "fill": [24, -45, 0], "fillColor": [0.5, 0.74, 1], "fillIntensity": 0.47,
             "ambientSky": [0.52, 0.54, 0.81], "ambientEquator": [0.64, 0.53, 0.76],
             "ambientGround": [0.5, 0.48, 0.65], "fog": [0.19, 0.15, 0.34], "fogDensity": 0.0085, "drawDistance": 96,

             "killHeight": -40}


    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz.T
        ridge = np.sin(x / 32 + z / 45) * 12 + np.cos(x / 19 - z / 35) * 7
        return 40 + ridge + np.sin(z / 13) * 4 + 0.00052 * (z - 1000) ** 2

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        return ((normals[:, 1] < 0.8) | (world.clearance(centres) > 24)).astype(int)

    def decorate(self, ctx) -> None:
        marks = [ctx.world.main.spline.nearest(np.array(w)[:, :2])[0] for w in WORLDS]
        the_junction_worlds.build(ctx, marks, GATES)
        the_junction_machines.sun_wings(ctx, marks[1])
        the_junction_machines.reef(ctx, marks[3])
        the_junction_machines.clock(ctx, marks[4])


TRACK = Junction()
