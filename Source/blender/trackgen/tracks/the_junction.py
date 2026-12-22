# myoo-ignore: comments-in-file-header
"""The Junction. A broken launch rail and three exposed causeways between four intact worlds.

Leave the station for the Sun Court, cross the refinery on the serpent's spine,
dive with the mantas and wind the clock before the spiral back to the grid.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track
from . import (
    the_junction_collapse, the_junction_land, the_junction_machines, the_junction_shelves, the_junction_waymarks,
    the_junction_worlds,
)


def _move(points, x, z):
    return tuple((px + x, pz + z, h) for px, pz, h in points)


# Offsets leave room for a stretch of exposed road plus a separate gate at each end.
WASTE_ORIGIN = (780, 840)
REEF_ORIGIN = (0, 840)
CLOCK_ORIGIN = (-780, 840)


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
    (1020, -520, 20), (1093, -473, 14), (1175, -480, 14), (1240, -546, 14),
    # The compass square below the cliffs, then a long ramp up between the tombs.
    (1265, -645, 14), (1325, -713, 14), (1415, -732, 14), (1510, -699, 14),
    (1560, -615, 14), (1572, -508, 23), (1625, -456, 30), (1695, -469, 39),
    (1752, -562, 46), (1810, -598, 47), (1883, -566, 40), (1910, -494, 32),
    (1910, -405, 28), (1910, -350, 28), (1910, -300, 28),
)
WASTE = _move((
    (1130, 20, 28), (1130, 70, 28), (1130, 111, 28), (1170, 155, 23),
    (1242, 150, 21), (1313, 92, 23), (1375, 71, 22), (1410, 114, 22),
    (1410, 174, 22), (1410, 269, 22), (1410, 364, 22), (1410, 422, 22),
    (1360, 456, 25), (1291, 415, 28), (1229, 409, 28), (1199, 458, 28),
    (1218, 521, 28), (1280, 558, 31), (1325, 589, 39), (1338, 633, 44),
    (1313, 695, 39), (1274, 726, 31), (1233, 759, 28), (1220, 800, 28),
    (1201, 864, 29), (1140, 897, 32), (1060, 871, 40), (990, 869, 49),
    # Across the yellow sump to the north cooling towers, then double back through the scrubbers.
    (970, 938, 54), (1012, 1017, 54), (1125, 1072, 52), (1220, 1072, 52),
    (1330, 1094, 52), (1380, 1152, 52), (1375, 1236, 52), (1306, 1295, 52),
    (1168, 1300, 52), (1058, 1285, 48), (1014, 1218, 44), (956, 1172, 40),
    (895, 1156, 40), (872, 1116, 46), (870, 1047, 54), (826, 1000, 56),
    (770, 1000, 56), (715, 1000, 56),
), *WASTE_ORIGIN)
REEF = _move((
    (395, 1000, 56), (345, 1000, 56), (295, 1000, 56), (236, 1000, 56),
    (171, 1031, 56), (142, 1113, 56), (90, 1196, 56), (9, 1195, 56), (-54, 1131, 56),
    (-66, 1047, 56), (-50, 975, 56), (6, 904, 56), (89, 827, 56), (118, 705, 42),
    (51, 618, 27), (-52, 646, 11), (-122, 774, -4), (-127, 855, -15),
    (-202, 918, -20), (-266, 966, -22), (-309, 1039, -18), (-360, 1092, -10),
    (-435, 1085, -3), (-473, 1011, 3), (-436, 927, 9), (-403, 852, 12),
    (-434, 799, 12), (-497, 799, 12), (-592, 799, 12), (-687, 799, 12),
    (-752, 799, 12), (-821, 844, 16), (-827, 931, 22), (-755, 1005, 24),
    # Rise into the kelp beds. The nursery's flat sand can be crossed between the nests.
    (-649, 1042, 24), (-600, 1104, 24), (-620, 1186, 24), (-721, 1220, 24),
    (-782, 1283, 24), (-864, 1314, 24), (-978, 1285, 24), (-1020, 1211, 24),
    (-983, 1137, 24), (-920, 1082, 24), (-906, 1032, 24), (-944, 1000, 24),
    (-993, 1000, 24), (-1048, 1000, 24),
), *REEF_ORIGIN)
CLOCK = _move((
    (-1368, 1000, 24), (-1422, 1000, 24), (-1476, 1000, 24), (-1540, 1042, 29),
    (-1591, 1126, 39), (-1659, 1150, 38), (-1710, 1095, 36), (-1710, 1030, 36),
    (-1710, 935, 36), (-1710, 840, 36), (-1710, 778, 36), (-1651, 747, 38),
    (-1591, 793, 42), (-1532, 824, 47), (-1488, 797, 48), (-1480, 698, 48),
    (-1480, 628, 48), (-1480, 550, 48), (-1480, 470, 48), (-1480, 394, 48),
    (-1480, 328, 48), (-1452, 261, 44), (-1377, 241, 38), (-1305, 254, 38),
    (-1262, 215, 43), (-1289, 156, 50), (-1375, 130, 61), (-1430, 81, 65), (-1430, 0, 65),
    # The winding house feeds into the great pendulum at the foot of the spiral staircase.
    (-1430, -90, 65), (-1430, -198, 65), (-1430, -280, 65), (-1471, -341, 62),
    (-1572, -375, 53), (-1676, -337, 41), (-1725, -249, 30), (-1783, -196, 24),
    (-1875, -196, 24), (-1948, -267, 24), (-1950, -358, 24), (-1879, -425, 24),
    (-1778, -478, 24), (-1725, -564, 24), (-1752, -638, 24), (-1840, -674, 24),
    (-1922, -708, 30), (-1938, -781, 35), (-1882, -835, 41), (-1776, -835, 46),
    (-1660, -760, 53), (-1552, -655, 59), (-1426, -608, 65), (-1330, -643, 65),
    (-1300, -724, 65), (-1300, -779, 65), (-1300, -835, 65),
), *CLOCK_ORIGIN)
# The last transfer exits south, away from the winder and outside its sky. A broken
# viaduct takes the fourth falling verge past the doors of the Hall of Worlds.
VIADUCT = (
    (-2080, -315, 65), (-2080, -375, 65), (-2080, -430, 65), (-2039, -488, 65),
    (-1960, -500, 65), (-1860, -500, 65), (-1760, -500, 65), (-1698, -484, 67),
    (-1650, -417, 78), (-1641, -341, 82), (-1589, -270, 75), (-1516, -233, 68), (-1450, -253, 65),
)
HOME = (
    (-1430, -315, 65), (-1430, -370, 65), (-1430, -426, 65), (-1480, -507, 61),
    (-1559, -550, 54), (-1598, -621, 50), (-1578, -713, 56), (-1522, -795, 63), (-1456, -836, 74),
    (-1369, -811, 83), (-1314, -731, 90), (-1298, -652, 94), (-1263, -570, 92),
    (-1184, -518, 83), (-1078, -494, 71), (-978, -515, 57), (-921, -568, 46),
    (-922, -639, 39), (-978, -691, 32), (-1050, -706, 25), (-1135, -740, 18),
    (-1184, -811, 12), (-1166, -892, 11), (-1092, -938, 15), (-1018, -945, 16), (-957, -945, 16),
)


def _crossing(a, b, offset, rise):
    """Leave a level central shelf and straight paired approaches on either side."""
    p, q = np.array(a), np.array(b)
    f = (q - p) / np.linalg.norm(q - p)
    mid = (p + q) / 2 + np.array((offset * f[1], -offset * f[0], rise))
    return (*(p + f * k for k in (320, 365, 403)),
            *(mid + f * k for k in (-112, -77, 0, 77, 112)),
            *(q - f * k for k in (403, 365, 320)))


NORTH = _crossing(SUN[-1], WASTE[0], -36, 7)
WEST = _crossing(WASTE[-1], REEF[0], 12, -5)
LAST = _crossing(REEF[-1], CLOCK[0], -16, 5)
RETURN = VIADUCT + HOME
SECTIONS = (STATION, SUN, NORTH, WASTE, WEST, REEF, LAST, CLOCK, RETURN)
GATES = tuple((a[-1], b[0]) for a, b in zip(SECTIONS, SECTIONS[1:]))


def _main() -> RoadSpec:
    path, widths = [], []
    for i, world in enumerate(SECTIONS):
        if i:
            a, b = GATES[i - 1]
            path.extend(np.linspace(a, b, 5)[1:-1])
            widths.extend([7.5] * 3)
        for k, point in enumerate(world):
            path.append(point)
            if (i and k <= 1) or (world is not RETURN and k >= len(world) - 2):
                width = 7.5
            elif (world is STATION and abs(k - 17) <= 2) or i in (2, 4, 6) or (world is RETURN and 3 <= k <= 7):
                width = 10
            elif (world is STATION and k < 2) or (world is RETURN and k >= len(RETURN) - 2):
                width = 8.2
            elif (world is STATION and 24 <= k <= 28) or (world is CLOCK and 15 <= k <= 20):
                width = 8.7
            elif world is REEF and 16 <= k <= 21:
                width = 8
            elif world is SUN and 31 <= k <= 36:
                width = 8
            elif world is WASTE and 29 <= k <= 36:
                width = 8.5
            elif world is CLOCK and 28 <= k <= 32:
                width = 12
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
    centre = (-100, 300)
    sky_radius = 3500.0
    # Only the worlds have terrain. Make their four disconnected grids in decorate().
    terrain_size = (12, 12)
    roads = (_main(),
             _route("Spine", "Route 1 (sky serpent)", "spine", WASTE, 15, 23,
                    _move([(1183, 514, 28), (1189, 573, 27), (1210, 637, 22), (1221, 695, 26),
                           (1220, 750, 28)], *WASTE_ORIGIN)),
             _route("Gear", "Route 2 (high gear)", "gear", CLOCK, 15, 20,
                    _move([(-1499, 642, 48), (-1541, 599, 49), (-1568, 556, 54), (-1567, 491, 57),
                           (-1540, 431, 51), (-1499, 379, 48)], *CLOCK_ORIGIN)),
             _route("Sluice", "Route 3 (clinker chute)", "sluice", STATION, 5, 13,
                    [(-824, -1188, 28), (-926, -1225, 25), (-1030, -1248, 20), (-1108, -1322, 24)]),
             _route("Eclipse", "Route 4 (eclipse)", "eclipse", SUN, 2, 11,
                    [(245, -944, 48), (305, -982, 46), (385, -985, 41), (448, -1015, 48)]),
             _route("Salt", "Route 5 (salt mirror)", "salt", REEF, 3, 11,
                    _move([(168, 987, 56), (90, 1002, 56), (25, 1044, 56), (-20, 1026, 56),
                           (-25, 968, 56)], *REEF_ORIGIN)))
    finish_at = STATION[0][:2]
    zones = (("Main", HOME[-2][:2], STATION[1][:2], "platform"),
             ("Main", STATION[3][:2], STATION[23][:2], "ash"),
             ("Main", STATION[23][:2], STATION[28][:2], "lift"),
             ("Main", SUN[0][:2], SUN[-1][:2], "court"),
             ("Main", SUN[12][:2], SUN[25][:2], "aqueduct"),
             ("Main", SUN[29][:2], SUN[36][:2], "dunes"),
             ("Main", WASTE[0][:2], WASTE[-1][:2], "works"),
             ("Main", WASTE[15][:2], WASTE[23][:2], "stairs"),
             ("Main", WASTE[29][:2], WASTE[37][:2], "sump"),
             ("Main", REEF[0][:2], REEF[-1][:2], "reef"),
             ("Main", REEF[16][:2], REEF[21][:2], "cave"),
             ("Main", REEF[33][:2], REEF[42][:2], "nursery"),
             ("Main", CLOCK[0][:2], CLOCK[-1][:2], "clock"),
             ("Main", CLOCK[15][:2], CLOCK[20][:2], "hammer"),
             ("Main", CLOCK[28][:2], CLOCK[32][:2], "winder"),
             ("Main", CLOCK[37][:2], CLOCK[44][:2], "dial"),
             ("Main", HOME[2][:2], HOME[7][:2], "hall"),
             ("Main", HOME[7][:2], HOME[12][:2], "ash"),
             ("Main", HOME[12][:2], HOME[21][:2], "spiral"), *_cuts())
    jumps = (JumpSpec("Main", (-445, -1180), gap=9.375, lip=1.55, ramp=13, lip_far=0, drop=44, width=48),)
    surfaces = {"country": "Cinder", "sill": "Slab", "ash": "Cinder", "lift": "Runway", "ramp": "Runway",
                "court": "Chalk", "aqueduct": "Marble", "dunes": "Dune", "eclipse": "Chalk",
                "works": "Bitumen", "stairs": "Grate", "spine": "Silt", "sump": "Silt",
                "reef": "Sand", "salt": "Shoal", "cave": "Mosaic", "nursery": "Shoal",
                "clock": "Patina", "hammer": "Tread", "gear": "Brass", "winder": "Tread", "dial": "Ivory",
                "hall": "Slab", "spiral": "Cinder", "sluice": "Cinder", "platform": "Slab"}
    deck_zones = ()
    stilt_zones = ("country", "sill", "ash", "lift", "ramp", "hall", "spiral", "sluice", "platform")
    open_zones = dict.fromkeys(surfaces, 72.0)
    del open_zones["sill"], open_zones["ramp"], open_zones["platform"]
    line_widths = dict.fromkeys(surfaces, 13.5)
    line_widths.update(ash=9, hammer=8, spine=10, gear=10, sluice=10, eclipse=10, salt=10)
    surfaces.update(bridge_walk="Cinder", bridge_deck="Basalt")
    surface_across = {"Runway": 14, "Tread": 10, "Grate": 8, "Bitumen": 12, "Patina": 14, "Ivory": 15}
    surface_physics = {"Cinder": "Dirt", "Silt": "Shoulder", "Dune": "Sand", "Sand": "Sand", "Shoal": "Sand"}
    dust_colours = {"Dirt": (.53, .51, .57, .72), "Sand": (.8, .83, .67, .6), "Shoulder": (.66, .78, .21, .74)}
    fade_surfaces = ("Sand", "Silt", "Dune", "Patina")
    tinted_surfaces = tuple(surfaces.values())
    barrier_styles = {"country": "rail", "sill": "rail", "ramp": "rail", "platform": "rail"}
    bridge_piers = ""
    gantry_post = "Brass"
    runoff_zones = {"ramp": 1.6}
    curb_zones = ()
    shoulder_zones = ()
    runoff_physics = "Road"
    runoff_material = "Cinder"
    runoff_surfaces = {**dict.fromkeys(("court", "aqueduct", "dunes", "eclipse"), "Ochre"),
                       **dict.fromkeys(("works", "stairs", "spine", "sump"), "Sulphur"),
                       **dict.fromkeys(("reef", "salt", "cave", "nursery"), "Lagoon"),
                       **dict.fromkeys(("clock", "hammer", "gear", "dial", "winder"), "Foundry")}
    runoff_zone_physics = {"court": "Sand", "aqueduct": "Sand", "dunes": "Sand", "eclipse": "Sand",
                           "works": "Shoulder", "stairs": "Shoulder", "spine": "Shoulder", "sump": "Shoulder",
                           "reef": "Sand", "salt": "Sand", "cave": "Sand", "nursery": "Sand"}
    ground_tiles = {"Ochre": 12, "Sulphur": 9, "Lagoon": 13, "Foundry": 10, "Basalt": 13, "Cinder": 11,
                    "Chalk": 8, "Sand": 10, "Shoal": 11, "Mosaic": 8, "Marble": 8}
    unity = {"sky": "jx_sky", "sun": [26, 123, 0], "sunColor": [.82, .88, 1], "sunIntensity": 1.03,
             "fill": [15, -52, 0], "fillColor": [.65, .56, .87], "fillIntensity": .21,
             "ambientSky": [.41, .47, .61], "ambientEquator": [.42, .43, .52],
             "ambientGround": [.32, .29, .41], "fog": [.145, .15, .235], "fogDensity": .00475,
             "cullGround": True, "panoramaFog": [85, 150], "killHeight": -40}

    def decorate(self, ctx) -> None:
        sections = [ctx.world.main.spline.nearest(np.array(w)[:, :2])[0] for w in SECTIONS]
        marks = [sections[i] for i in (0, 1, 3, 5, 7)] + [sections[-1][len(VIADUCT):]]
        links = sections[2:7:2]
        faults = [marks[0][17], *(link[5] for link in links), sections[-1][5]]
        ctx.layout["laps"] = 2
        the_junction_shelves.build(ctx, sections, faults)
        terrain = the_junction_land.build(ctx, marks)
        origins = {"Spine": WASTE_ORIGIN, "Gear": CLOCK_ORIGIN, "Salt": REEF_ORIGIN}
        the_junction_worlds.build(ctx, marks, GATES, sections, links, origins, terrain["Sun"])
        the_junction_machines.sun_wings(ctx, marks[1])
        the_junction_machines.refinery(ctx, marks[2])
        the_junction_machines.reef(ctx, marks[3], terrain["Reef"], REEF_ORIGIN)
        the_junction_machines.clock(ctx, marks[4])
        the_junction_collapse.build(ctx, marks, links, faults, sections[-1][:len(VIADUCT)])
        void = [(ds[0], ds[-1]) for ds in sections[:-1:2]]
        the_junction_waymarks.build(ctx, [*void, (sections[-1][0], ctx.world.main.spline.length)])


TRACK = Junction()
