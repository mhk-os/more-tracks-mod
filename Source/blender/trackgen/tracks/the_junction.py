# myoo-ignore: comments-in-file-header
"""The Junction. Traverse 5 remnants of other worlds stranded in a dry fault.

Leave the updraft on the broken launch rail, cross the Sun Court and climb the
serpent's spine. Drop from the salt pan into the reef, run the escapement and
spiral back to the station. Both sides of the finish share the same world.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track
from . import the_junction_collapse, the_junction_machines, the_junction_shelves, the_junction_worlds

# x, z, height. Level approaches and intermediate knots at each transfer keep
# the racing line and the old bridge aligned with both apertures.
STATION = (
    (-900, -945, 16), (-810, -945, 16), (-733, -957, 20), (-680, -1008, 24),
    (-689, -1075, 28), (-754, -1130, 28), (-836, -1152, 28), (-941, -1126, 32),
    (-1047, -1087, 37), (-1144, -1110, 41), (-1198, -1189, 37), (-1188, -1271, 29),
    (-1150, -1357, 24), (-1148, -1440, 24), (-1123, -1500, 24), (-1065, -1530, 24),
    (-992, -1530, 24), (-897, -1530, 24), (-802, -1530, 24), (-729, -1530, 24),
    (-651, -1491, 25), (-600, -1440, 30), (-544, -1432, 38), (-479, -1414, 45),
    (-445, -1360, 54), (-445, -1280, 58), (-445, -1180, 58), (-445, -1080, 58), (-445, -1020, 58),
    (-407, -960, 54), (-340, -930, 48), (-290, -930, 48), (-240, -930, 48),
)
SUN = (
    (80, -930, 48), (135, -930, 48), (187, -930, 48), (264, -904, 48),
    (318, -839, 47), (377, -769, 36), (440, -754, 29), (503, -790, 26),
    (528, -864, 31), (503, -954, 42), (480, -1030, 48), (480, -1102, 48),
    (520, -1160, 48), (559, -1160, 48), (654, -1160, 48), (749, -1160, 48),
    (824, -1160, 48), (910, -1129, 56), (934, -1052, 64), (882, -981, 68),
    (807, -928, 66), (773, -846, 61), (825, -776, 56), (915, -802, 52),
    (985, -790, 49), (1010, -729, 42), (966, -666, 35), (962, -585, 27),
    (1020, -520, 20), (1093, -473, 14), (1130, -406, 14), (1130, -352, 14), (1130, -300, 14),
)
BONES = (
    (1130, 20, 14), (1130, 70, 14), (1130, 111, 14), (1170, 155, 16),
    (1242, 150, 21), (1313, 92, 23), (1375, 71, 22), (1410, 114, 22),
    (1410, 174, 22), (1410, 269, 22), (1410, 364, 22), (1410, 422, 22),
    (1360, 456, 25), (1291, 415, 28), (1229, 409, 28), (1199, 458, 28),
    (1218, 521, 28), (1280, 558, 31), (1325, 589, 39), (1338, 633, 44),
    (1313, 695, 39), (1274, 726, 31), (1233, 759, 28), (1220, 800, 28),
    (1201, 864, 29), (1140, 897, 32), (1060, 871, 40), (990, 869, 49),
    (937, 931, 54), (893, 981, 56), (823, 1000, 56), (770, 1000, 56), (715, 1000, 56),
)
REEF = (
    (395, 1000, 56), (345, 1000, 56), (295, 1000, 56), (236, 1000, 56),
    (171, 1031, 56), (142, 1113, 56), (90, 1196, 56), (9, 1195, 56), (-54, 1131, 56),
    (-66, 1047, 56), (-50, 975, 56), (6, 904, 56), (89, 827, 56), (118, 705, 42),
    (51, 618, 27), (-52, 646, 11), (-122, 774, -4), (-127, 855, -15),
    (-202, 918, -20), (-266, 966, -22), (-309, 1039, -18), (-360, 1092, -10),
    (-435, 1085, -3), (-473, 1011, 3), (-436, 927, 9), (-403, 852, 12),
    (-434, 799, 12), (-497, 799, 12), (-592, 799, 12), (-687, 799, 12),
    (-752, 799, 12), (-821, 844, 16), (-842, 931, 22), (-876, 992, 24),
    (-938, 1000, 24), (-993, 1000, 24), (-1048, 1000, 24),
)
CLOCK = (
    (-1368, 1000, 24), (-1422, 1000, 24), (-1476, 1000, 24), (-1540, 1042, 29),
    (-1591, 1126, 39), (-1659, 1150, 38), (-1710, 1095, 36), (-1710, 1030, 36),
    (-1710, 935, 36), (-1710, 840, 36), (-1710, 778, 36), (-1651, 747, 38),
    (-1591, 793, 42), (-1532, 824, 47), (-1488, 797, 48), (-1480, 698, 48),
    (-1480, 628, 48), (-1480, 550, 48), (-1480, 470, 48), (-1480, 394, 48),
    (-1480, 328, 48), (-1452, 261, 44), (-1377, 241, 38), (-1305, 254, 38),
    (-1262, 215, 43), (-1289, 156, 50), (-1375, 130, 61), (-1430, 81, 65), (-1430, 42, 65), (-1430, 5, 65),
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
# Control points facing the breakaway edge on the right of each straight.
FAULTS = (17, 14, 9, 28, 8)


def _main() -> RoadSpec:
    path, widths = [], []
    for i, world in enumerate(WORLDS):
        if i:
            a, b = GATES[i - 1]
            path.extend(np.linspace(a, b, 5)[1:-1])
            widths.extend([7.5] * 3)
        for k, point in enumerate(world):
            path.append(point)
            if (i and k <= 1) or (i < 5 and k >= len(world) - 2):
                width = 7.5
            elif i < 5 and abs(k - FAULTS[i]) <= 2:
                width = 10
            elif i == 0 and k in (0, 1) or i == 5 and k >= 24:
                width = 8.2
            elif i == 0 and 24 <= k <= 28 or i == 4 and 15 <= k <= 20:
                width = 8.7
            elif i == 3 and 16 <= k <= 21:
                width = 8
            else:
                width = 10 + 1.4 * np.sin(.93 * k + i)
            widths.append(width)
    return RoadSpec("Main", [(x, y, z) for x, z, y in path], 10, 1.6, widths=tuple(widths))


def _route(name, label, zone, section, start, end, through):
    points = [section[start], *through, section[end]]
    return RoadSpec(name, [(x, y, z) for x, z, y in points], 6.4, 1.5, zone=zone, route=label)


def _cuts() -> tuple:
    cuts = []
    for a, b in GATES:
        start, end = np.array(a[:2]), np.array(b[:2])
        reserve = (end - start) * .1
        cuts.extend((("Main", start - reserve * 2, end + reserve * 2, "sill"),
                     ("Main", start + reserve, end - reserve, "gap")))
    return tuple(cuts)


class Junction(Track):
    name = "the_junction"
    title = "The Junction"
    prefix = "JX"
    centre = (-220, -135)
    sky_radius = 2800.0
    # The salt pan is the one continuous patch of land. Beyond it every shelf
    # has its own edge and underside, including both branches of a fork.
    terrain_min = (-174, 912)
    terrain_size = (468, 384)
    cell = 6.0
    terrain_below_road = .08
    roads = (_main(),
             _route("Spine", "Route 1 (sky serpent)", "spine", BONES, 15, 23,
                    [(1183, 514, 28), (1189, 573, 27), (1210, 637, 22), (1221, 695, 26), (1220, 750, 28)]),
             _route("Gear", "Route 2 (high gear)", "gear", CLOCK, 15, 20,
                    [(-1499, 642, 48), (-1541, 599, 49), (-1568, 556, 54), (-1567, 491, 57),
                     (-1540, 431, 51), (-1499, 379, 48)]),
             _route("Sluice", "Route 3 (clinker chute)", "sluice", STATION, 5, 13,
                    [(-824, -1188, 28), (-926, -1225, 25), (-1030, -1248, 20), (-1108, -1322, 24)]),
             _route("Eclipse", "Route 4 (eclipse)", "eclipse", SUN, 2, 11,
                    [(245, -944, 48), (305, -982, 46), (385, -985, 41), (448, -1015, 48)]),
             _route("Salt", "Route 5 (salt mirror)", "salt", REEF, 3, 11,
                    [(168, 987, 56), (90, 1002, 56), (25, 1044, 56), (-20, 1026, 56), (-25, 968, 56)]))
    finish_at = STATION[0][:2]
    zones = (("Main", HOME[-2][:2], STATION[1][:2], "platform"),
             ("Main", STATION[3][:2], STATION[23][:2], "ash"),
             ("Main", STATION[23][:2], STATION[28][:2], "lift"),
             ("Main", SUN[0][:2], SUN[-1][:2], "court"),
             ("Main", SUN[12][:2], SUN[25][:2], "aqueduct"),
             ("Main", BONES[2][:2], BONES[15][:2], "ash"),
             ("Main", BONES[15][:2], BONES[23][:2], "stairs"),
             ("Main", REEF[0][:2], REEF[-1][:2], "reef"),
             ("Main", REEF[4][:2], REEF[9][:2], "crust"),
             ("Salt", (168, 987), (-20, 1026), "crust"),
             ("Main", REEF[16][:2], REEF[21][:2], "cave"),
             ("Main", CLOCK[0][:2], CLOCK[-1][:2], "clock"),
             ("Main", CLOCK[15][:2], CLOCK[20][:2], "hammer"),
             ("Main", HOME[2][:2], HOME[7][:2], "hall"),
             ("Main", HOME[7][:2], HOME[12][:2], "ash"),
             ("Main", HOME[12][:2], HOME[21][:2], "spiral"), *_cuts())
    jumps = (JumpSpec("Main", (-445, -1180), gap=9.375, lip=1.55, ramp=13, lip_far=0, drop=44, width=48),)
    surfaces = {"country": "Cinder", "sill": "Slab", "ash": "Cinder", "lift": "Runway", "ramp": "Runway",
                "court": "Chalk", "aqueduct": "Chalk", "stairs": "Chalk", "spine": "Chalk", "reef": "Sand",
                "cave": "Mosaic", "clock": "Cinder", "hammer": "Tread", "gear": "Cinder", "hall": "Chalk",
                "spiral": "Cinder", "sluice": "Cinder", "eclipse": "Chalk", "salt": "Sand",
                "platform": "Slab", "crust": "Sand"}
    flush_zones = ("crust",)
    stilt_zones = tuple(z for z in surfaces if z != "crust")
    open_zones = dict.fromkeys(surfaces, 72.0)
    open_zones.update(reef=112, salt=112, crust=112)
    del open_zones["sill"], open_zones["ramp"], open_zones["platform"]
    line_widths = dict.fromkeys(surfaces, 13.5)
    line_widths.update(ash=9, hammer=8, spine=10, gear=10, sluice=10, eclipse=10, salt=10)
    surfaces.update(bridge_walk="Cinder", bridge_deck="Basalt")
    surface_across = {"Runway": 14, "Tread": 10}
    surface_physics = {"Cinder": "Dirt", "Chalk": "Dirt", "Sand": "Sand"}
    dust_colours = {"Dirt": (.53, .51, .57, .72), "Sand": (.76, .78, .76, .66)}
    fade_surfaces = ()
    tinted_surfaces = ("Slab", "Chalk", "Cinder", "Sand", "Runway", "Tread", "Mosaic")
    barrier_styles = {"country": "rail", "sill": "rail", "ramp": "rail", "platform": "rail"}
    bridge_piers = ""
    gantry_post = "Brass"
    runoff_zones = {"ramp": 1.6}
    curb_zones = ()
    shoulder_zones = ()
    runoff_physics = "Sand"
    runoff_material = "Shoal"
    ground_materials = ("Shoal", "Lagoon")
    ground_fades = ("Shoal",)
    ground_tiles = {"Shoal": 11, "Lagoon": 13, "Basalt": 13, "Cinder": 11, "Chalk": 11, "Sand": 11, "Mosaic": 11}
    unity = {"sky": "jx_sky", "sun": [26, 123, 0], "sunColor": [.82, .88, 1], "sunIntensity": 1.03,
             "fill": [15, -52, 0], "fillColor": [.65, .56, .87], "fillIntensity": .21,
             "ambientSky": [.41, .47, .61], "ambientEquator": [.42, .43, .52],
             "ambientGround": [.32, .29, .41], "fog": [.145, .15, .235], "fogDensity": .0085,
             "drawDistance": 96, "killHeight": -40}

    def natural(self, xz: np.ndarray) -> np.ndarray:
        return np.full(len(xz), 56 - self.terrain_below_road)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        x, z = centres.T
        return (np.sin(x / 28 + z / 32) + np.cos(x / 18 - z / 43) > 1.4).astype(int)

    def decorate(self, ctx) -> None:
        marks = [ctx.world.main.spline.nearest(np.array(w)[:, :2])[0] for w in WORLDS]
        ctx.layout["laps"] = 2
        the_junction_shelves.build(ctx, marks, FAULTS)
        the_junction_worlds.build(ctx, marks, GATES)
        the_junction_machines.sun_wings(ctx, marks[1])
        the_junction_machines.reef(ctx, marks[3])
        the_junction_machines.clock(ctx, marks[4])
        the_junction_collapse.build(ctx, marks, FAULTS)


TRACK = Junction()
