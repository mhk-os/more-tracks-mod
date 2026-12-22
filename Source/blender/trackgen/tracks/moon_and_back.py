# myoo-ignore: comments-in-file-header
"""Race under the interchange, branch at the terminal and jump onto the spiral above it.
Through the glass tube and the blue gate lie the crater, observatory, impact pit and lunar base.
The amber gate leads up over Skyline Boulevard to the rooftop jump and the canal fork.
Pass over the grid before the arcade and park bring the road back to street level.
"""
import numpy as np

from ..spline import Spline
from ..track import JumpSpec, RoadSpec, Track, WaterSpec, rock_uv, smooth
from . import moon_and_back_city, moon_and_back_moon, moon_and_back_portals

ORIGIN = (418.0, 120.0)
CITY_GATE, MOON_GATE = -38.0, 138.0
CROSSINGS = (322.0, -228.0)
CITY_Y = 1.0            # height of the city's roads, the paving lying a little lower
SKYWAY_Y = 15.0         # deck height of the skyway
# Lunar survey points below use design-metre offsets from ORIGIN.
CRATER = (-18.0, 110.0, 181.0)
CRATER_FLOOR = -4.0
JUMP_AT = (412.0, -70.0)
PIT_HALF = 13.0
LAUNCH_PADS = ((-228.0, -30.0, 24.0), (-178.0, -132.0, 22.0), (-214.0, 84.0, 22.0))
BASE_LINE = ((196.0, -130.0), (122.0, -186.0), (42.0, -206.0), (-36.0, -200.0))
BASE_REACH, BASE_Y = 70.0, 1.2


def lunar(x: float, z: float) -> tuple:
    return ORIGIN[0] + x, ORIGIN[1] + z


# Main loop as (x, z, road height, half width), clockwise from the south end of Skyline Boulevard.
LAYOUT = (
    # Skyline Boulevard, heading north between the glass towers.
    (-484, -404, CITY_Y, 7.5), (-490, -330, CITY_Y, 7.5), (-486, -250, CITY_Y, 7.5), (-476, -170, CITY_Y, 7.5),
    (-474, -90, CITY_Y, 7.5), (-482, -10, CITY_Y, 11.5), (-494, 60, 1.8, 8.5),
    # Climb through the terminal platforms, crest above the western rooftops and descend to the glass tube.
    (-524, 94, 5, 7.3), (-576, 100, 14, 7.3), (-646, 85, 27, 7.3), (-680, 35, 39, 7.3),
    (-677, -27, 52, 7.3), (-710, -98, 64, 7.3), (-769, -114, 72, 7.3), (-831, -62, 76, 7.3),
    (-841, 34, 72, 7.3), (-805, 108, 62, 7.3), (-817, 183, 53, 7.3), (-785, 236, 44, 7.3),
    # Keep both ends of the terminal fork level. Both lines join before the jump straight.
    (-711, 248, 42, 7.5), (-620, 258, 42, 7.5), (-565, 307, 42, 7.5), (-556, 383, 42, 7.5),
    (-579, 448, 42, 7.5), (-648, 480, 42, 7.5), (-734, 480, 42, 7.5), (-824, 480, 42, 8.5),
    (-895, 480, 42, 8.5), (-982, 480, 42, 8.5), (-1053, 480, 42, 8.5), (-1132, 480, 42, 7.5),
    # Curl up onto the transparent span across that straight, then back over the first climb.
    (-1220, 480, 42, 7.5), (-1280, 501, 47, 7.5), (-1303, 554, 55, 7.5), (-1289, 620, 64, 7.5),
    (-1237, 674, 74, 7.5), (-1170, 676, 83, 7.5), (-1105, 623, 96, 7.5), (-1086, 548, 106, 7.5),
    (-1086, 413, 126, 7.5), (-1067, 326, 128, 7.5), (-1016, 268, 119, 7.5), (-931, 241, 106, 7.5),
    (-828, 232, 93, 7.5), (-770, 195, 82, 7.5), (-713, 151, 72, 7.5), (-646, 136, 60, 7.5),
    (-592, 167, 50, 7.5), (-539, 156, 40, 7.5), (-486, 188, 30, 7.5), (-446, 236, 21, 7.5),
    (-390, 258, SKYWAY_Y, 7.0),
    (-334, 280, SKYWAY_Y, 7.0), (-288, 322, SKYWAY_Y, 7.0), (-236, 350, SKYWAY_Y, 7.0), (-190, 384, 11.0, 7.0),
    (-154, 368, 6.0, 7.0), (-122, 336, 1.6, 7.5), (-89, 322, CITY_Y, 7.5),
    (-62, 322, CITY_Y, 7.0), (CITY_GATE, 322, CITY_Y, 7.0), (50, 322, CITY_Y, 7.0),
    (MOON_GATE, 322, CITY_Y, 7.0), (164, 322, CITY_Y, 8.6), (204, 312, 1.6, 12.5),
    # Level forks on either shore. The rim rises over the crater floor to the north.
    (240, 304, 2.0, 7.0), (279, 321, 2.0, 7.0), (306, 382, 2.5, 7.0),
    (346, 425, 3.2, 7.0), (403, 439, 3.6, 7.0), (463, 417, 3.2, 7.0),
    (497, 365, 2.4, 7.0), (525, 317, 2.0, 7.0), (560, 304, 2.0, 7.0),
    # Telescope array, tracking tunnel, then the hairpin round the radio mast.
    (622, 307, 2.1, 7.0),
    (661, 332, 6, 7.3), (677, 400, 15, 7.3), (653, 486, 24, 7.3), (680, 549, 35, 7.3),
    (750, 578, 41, 7.3), (816, 554, 40, 7.3), (860, 479, 34, 7.3), (920, 446, 25, 7.3),
    (982, 455, 15, 7.3), (1019, 427, 12, 7.3), (1016, 375, 10, 7.3), (968, 354, 9, 7.3),
    (909, 369, 7, 7.3), (859, 359, 4, 7.3),
    (830, 304, 3.0, 8.5),
    # Give the jump a full straight in both directions. Keep a collinear control
    # beyond each end so the bends cannot pull the landing out of line.
    (830, 270, 3.0, 9.0), (830, 160, 3.0, 9.0), (830, 50, 3.0, 9.0),
    (830, -60, 3.0, 9.0), (830, -170, 3.0, 9.0), (830, -204, 3.0, 8.5),
    # The collectors wrap around the southern end of the ridge.
    (830, -300, 4, 7.3), (824, -368, 7, 7.3), (777, -431, 13, 7.3), (703, -435, 17, 7.3),
    (639, -388, 12, 7.3), (645, -334, 7, 7.3), (703, -290, 4, 7.3),
    (714, -251, 3.0, 7.0),
    # The rovers share the descent to the landing pad.
    (678, -200, 2.8, 7.0), (665, -136, 2.4, 7.0), (628, -81, 2.0, 7.0), (581, -46, 1.8, 7.5),
    (510, -75, 1.4, 7.5), (460, -86, 1.4, 7.5), (382, -80, 1.4, 7.5), (304, -101, 1.3, 7.0),
    (257, -178, 1.2, 7.0), (208, -222, 1.1, 12.5), (164, -228, CITY_Y, 8.6),
    (MOON_GATE, -228, CITY_Y, 7.0), (50, -228, CITY_Y, 7.0), (CITY_GATE, -228, CITY_Y, 7.0),
    (-62, -228, CITY_Y, 7.0), (-120, -228, CITY_Y, 7.0),
    # The expressway clears the boulevard and both arms of the interchange on the way to the roof.
    (-200, -207, 3, 7.5), (-241, -147, 10, 7.5), (-247, -74, 22, 7.5), (-304, -16, 33, 7.5),
    (-378, 10, 46, 7.5), (-437, 10, 56, 7.5), (-539, 10, 70, 7.5), (-627, 10, 85, 7.5),
    (-747, 10, 104, 7.5), (-817, -16, 112, 7.5), (-863, -80, 121, 7.5), (-874, -162, 124, 7.5),
    (-893, -227, 124, 7.5), (-945, -251, 124, 7.5), (-978, -251, 124, 8.5), (-1010, -251, 124, 8.5),
    (-1080, -251, 124, 8.5), (-1178, -251, 124, 8.5), (-1242, -251, 124, 8.5), (-1276, -251, 124, 7.5),
    (-1332, -282, 118, 7.5), (-1338, -349, 107, 7.5), (-1295, -404, 95, 7.5), (-1219, -413, 82, 7.5),
    # Descend to the canal fork, cross the starting grid and meet the street at the arcade.
    (-1115, -385, 70, 7.5), (-1018, -379, 57, 7.5), (-936, -416, 43, 7.5), (-854, -448, 36, 7.5),
    (-785, -416, 36, 7.5), (-747, -346, 36, 7.5), (-673, -313, 36, 7.5), (-617, -360, 36, 7.5),
    (-549, -377, 36, 7.5), (-450, -377, 36, 7.5), (-380, -349, 28, 7.5), (-332, -303, 17, 7.5),
    (-283, -296, 7, 7.5), (-238, -317, 1.4, 7.5), (-207, -330, CITY_Y, 7.5),
    (-146, -355, CITY_Y, 7.5), (-97, -392, CITY_Y, 7.5), (-92, -437, CITY_Y, 7.5),
    (-112, -475, CITY_Y, 7.5), (-152, -516, CITY_Y, 7.0),
    (-202, -534, CITY_Y, 7.0), (-268, -504, CITY_Y, 7.0), (-318, -510, CITY_Y, 7.0),
    (-388, -530, CITY_Y, 7.5), (-442, -506, CITY_Y, 7.5), (-474, -464, CITY_Y, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
BOULEVARD = np.asarray(LAYOUT[:6])[:, :2]
WIDTHS = tuple(half for *_, half in LAYOUT)
# Unmarked wheel tracks dip behind natural ejecta shoulders before the crater floor is revealed.
# Keep both ends level while their corridors still touch the rim road.
CRATER_ROUTE = [(240, 2, 304), (267, 2, 300), (288, 1.9, 276), (322, 1.05, 272), (356, -2.35, 288),
                (382, -3.3, 300), (400, CRATER_FLOOR, 304), (418, -3.3, 300), (444, -2.35, 288),
                (478, 1.05, 272), (512, 1.9, 276), (533, 2, 300), (560, 2, 304)]
EJECTA = ((324., 319., 29., 21., 14.), (476., 319., 29., 21., 14.))
TERMINAL_ROUTE = [(-711, 42, 248), (-665, 42, 267), (-649, 42, 308), (-670, 42, 356),
                  (-654, 42, 407), (-679, 42, 461), (-734, 42, 480)]
CANAL_ROUTE = [(-854, 36, -448), (-801, 36, -462), (-739, 43, -511), (-680, 49, -513),
               (-640, 43, -478), (-620, 36, -428), (-593, 36, -391), (-549, 36, -377)]
CITY_JUMPS = ((-912, 480, 42), (-1110, -251, 124))
_RELAY_ENDS = [next(k for k, point in enumerate(LAYOUT) if point[:2] == end) for end in ((714, -251), (581, -46))]
RELAY_LINE = Spline(MAIN[_RELAY_ENDS[0]:_RELAY_ENDS[1] + 1], False)
# The canal along the south of the park.
CANAL = [(30, 0, -566), (-20, 0, -576),
         (-120, 0, -566), (-220, 0, -578), (-320, 0, -570), (-420, 0, -584), (-520, 0, -590)]
# The pit of the crater the jump crosses. Its short centre line digs a round hole.
PIT = [(*lunar(JUMP_AT[0] - 0.5, JUMP_AT[1]),), (*lunar(JUMP_AT[0] + 0.5, JUMP_AT[1]),)]
PIT = [(x, 0.0, z) for x, z in PIT]


def _crater(d: np.ndarray, radius: float, depth: float, rim: float) -> np.ndarray:
    """Height of a crater over the plain at distances d from its centre, a flat-bottomed bowl with a raised rim."""
    u = d / radius
    bowl = -depth * (1.0 - smooth((u - 0.35) / 0.6))
    return bowl * (u < 1.05) + rim * np.exp(-((u - 1.0) / 0.2) ** 2)


# Local centres, radii, depths and lip heights of the small craters.
CRATERS = ((-262, 26, 20, 3.0, 2.0), (-196, 30, 18, 2.6, 1.8), (-130, -112, 20, 3.0, 2.0), (60, 300, 24, 3.0, 2.0),
           (-60, 290, 18, 2.4, 1.6), (290, 120, 28, 3.6, 2.4), (280, -120, 20, 2.8, 1.6), (40, -290, 24, 3.0, 1.8),
           (-110, -300, 18, 2.4, 1.4), (150, 260, 18, 2.4, 1.6), (-260, 160, 16, 2.0, 1.4), (120, -40, 22, 3.0, 2.0),
           (160, 20, 16, 2.2, 1.4), (-120, -40, 18, 2.6, 1.6))


def _segment_distance(xz: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((xz - a) @ ab) / max(float(ab @ ab), 1e-9), 0.0, 1.0)
    return np.linalg.norm(xz - (a + t[:, None] * ab), axis=1)


def moon_height(xz: np.ndarray) -> np.ndarray:
    """Crater field, landing pads and the sunlit ridge between the two arms of the solar farm."""
    q = xz - ORIGIN
    x, z = q[:, 0], q[:, 1]
    r = np.hypot(x, z)
    h = 1.0 + 0.9 * np.sin(x / 37.0 + 0.4) * np.cos(z / 31.0 - 0.7) + 0.4 * np.sin(x / 13.0 - z / 17.0)
    cx, cz, cr = CRATER
    d = np.hypot(x - cx, z - cz)
    h += _crater(d, cr, 1.0 - CRATER_FLOOR, 5.0) + 7.0 * np.exp(-(d / 22.0) ** 2)
    # These are terrain, including their collision, not a wall planted across the shortcut.
    for ex, ez, ax, az, height in EJECTA:
        distance = np.hypot((xz[:, 0] - ex) / ax, (xz[:, 1] - ez) / az)
        h += height * smooth(1.0 - distance) ** 0.7
    for kx, kz, kr, depth, rim in CRATERS:
        h += _crater(np.hypot(x - kx, z - kz), kr, depth, rim)
    jd = np.hypot(x - JUMP_AT[0], z - JUMP_AT[1])
    h += 4.0 * np.exp(-((jd - 34.0) / 8.0) ** 2)
    for px, pz, pr in LAUNCH_PADS:
        h = h + (1.0 - h) * smooth((pr + 14.0 - np.hypot(x - px, z - pz)) / 12.0)
    pad = np.full(len(q), np.inf)
    for (ax, az), (bx, bz) in zip(BASE_LINE[:-1], BASE_LINE[1:]):
        pad = np.minimum(pad, _segment_distance(q, np.array([ax, az]), np.array([bx, bz])))
    h = h + (BASE_Y - h) * smooth((BASE_REACH + 20.0 - pad) / 20.0)
    a = np.arctan2(z, x)
    hills = 24.0 + 8.0 * np.sin(3 * a + 0.5) + 6.0 * np.sin(7 * a - 1.2) + 3.0 * np.sin(17 * a)
    h += hills * smooth((r - 236.0) / 50.0) * smooth((344.0 - r) / 34.0)
    h += 39.0 * np.exp(-((x - 333) / 32) ** 2 - ((z + 206) / 135) ** 2)
    h += 30 * np.exp(-((x - 335) / 140) ** 2 - ((z - 430) / 110) ** 2)
    h += _crater(np.hypot(x - 515, z - 299), 42, 9, 6)
    h += _crater(np.hypot(x - 310, z + 491), 54, 7, 9)
    along, distance = RELAY_LINE.nearest(xz)
    apron = smooth((79.0 - distance) / 24.0)
    h += (RELAY_LINE.point(along)[:, 1] - 0.2 - h) * apron
    edge = np.minimum.reduce((x + 355, 761 - x, z + 830, 648 - z))
    spurs = 18 * np.sin(x / 32 + z / 53) + 10 * np.cos(z / 18 - x / 25) + 7 * np.sin(x / 10 + z / 9)
    return h + (49 + hills + spurs) * smooth((118 + spurs * 0.6 - edge) / 114)


def _uneven(terrain, x: float, z: float, r: float) -> float:
    """Height range of the terrain over the circle (x, z, r)."""
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    hs = terrain.surface(np.concatenate([[[x, z]], np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1)]))
    return float(hs.max() - hs.min())


def _batch_neon(details) -> None:
    """One emissive draw per building, including in the view through a gate."""
    # The shared base colour carries the HDR peaks. FBX vertex colours stay between zero and one.
    tint = {"MB_Neon_Cyan": (0.35 / 1.3, 1., 1., 1.), "MB_Neon_Pink": (1.1 / 1.3, .35, .9 / 1.1, 1.),
            "MB_Lamp": (1. / 1.3, .95, .8 / 1.1, 1.), "MB_PortalAmber": (1., .51, .1 / 1.1, 1.)}
    for mesh in details:
        shades = {i: tint[m] for i, m in enumerate(mesh.materials) if m in tint}
        if not shades:
            continue
        shared = mesh.slot("MB_Neon")
        for face, old in enumerate(mesh.mat):
            if old in shades:
                mesh.mat[face] = shared
                for v in mesh.tris[face]:
                    mesh.col[v] = shades[old]


class MoonAndBack(Track):
    name = "moon_and_back"
    title = "To Moon and Back"
    prefix = "MB"
    ORIGIN, CITY_GATE, MOON_GATE, CROSSINGS = ORIGIN, CITY_GATE, MOON_GATE, CROSSINGS
    LAUNCH_PADS, CRATER, JUMP_AT, SKYWAY_Y = LAUNCH_PADS, CRATER, JUMP_AT, SKYWAY_Y
    HOVERCAR_YAW = -90.0  # turns the hover car's nose (its +x) to the direction it flies
    terrain_min = (-1536.0, -864.0)
    terrain_size = (2736.0, 1760.0)
    cell = 8.0
    centre = (0.0, 0.0)
    sky_radius = 2800.0
    road_blend = 18.0
    roads = (RoadSpec("Main", MAIN, 7.0, 3.0, zone="city", widths=WIDTHS),
             RoadSpec("CraterRoute", CRATER_ROUTE, 6.5, 2.0, zone="crater", route="Route 1 (crater floor)"),
             RoadSpec("Terminal", TERMINAL_ROUTE, 5.8, 1.2, zone="branch", route="Route 2 (terminal cut)"),
             RoadSpec("Canal", CANAL_ROUTE, 5.8, 1.2, zone="branch", route="Route 3 (canal express)"))
    finish_at = (-488.0, -300.0)
    # Bring the walls in on the straights. A blunt end on the inside of a turn caught karts
    # dodging the second taxi and, in reverse, taking the wide line out of the crater.
    zones = (("Main", (-484.0, -404.0), (-482, -10), "boulevard"),
             ("Main", (-482, -10), (-494, 60), "terminal"),
             ("Main", (-494, 60), (-711, 248), "interchange"),
             ("Main", (-711, 248), (-390, 258), "spiral"),
             ("Main", (-1086, 548), (-1086, 413), "glass"),
             ("Main", (-828, 232), (-713, 151), "glass"),
             ("Main", (-390, 258), (-154, 368), "skyway"),
             ("Main", (-154, 368), (-62, 322), "plaza"),
             ("Main", (-62, 322), (MOON_GATE, 322), "portal"),
             ("Main", (MOON_GATE, 322), (204, 312), "throat"),
             ("Main", (204, 312), (622, 307), "moon"),
             ("Main", (622, 307), (830, 304), "array"),
             ("Main", (830, 304), (830, -170), "impact"),
             ("Main", (830, -170), (714, -251), "solar"),
             ("Main", (714, -251), (581, -46), "relay"),
             ("Main", (581, -46), (382, -80), "base"),
             ("Main", (382, -80), (208, -222), "moon"),
             ("Main", (208, -222), (MOON_GATE, -228), "throat"),
             ("Main", (MOON_GATE, -228), (-62, -228), "portal"),
             ("Main", (-120, -228), (-238, -317), "express"),
             ("Main", (-437, 10), (-853, -61), "glass"),
             ("Main", (-530, -379), (-450, -377), "glass"),
             ("Canal", (-739, -511), (-640, -478), "glass"),
             ("Main", (-238, -317), (-92, -437), "arcade"),
             ("Main", (-112, -475), (-388, -530), "park"),
             ("Main", (32, 322), (72, 322), "gap"), ("Main", (72, -228), (32, -228), "gap"))
    jumps = (JumpSpec("Main", lunar(*JUMP_AT), gap=15.0, lip=1.5, ramp=16.0, drop=2.0, width=40.0),
             *(JumpSpec("Main", (x, z), gap=7.5, lip=1.65, ramp=12, drop=y - 7, width=40, ramp_zone="cityRamp")
               for x, z, y in CITY_JUMPS))
    # A gap is no longer a stilt zone. Keep the terrain underneath at street level, below the reset plane.
    waters = (WaterSpec("Canal", CANAL, 9.0, 4.0, -2.4, -0.4),
              WaterSpec("Pit", PIT, PIT_HALF, 11.0, -5.5, -3.6, material=""),
              *(WaterSpec(f"Underpass{i}", [(x, 0, z - 50), (x, 0, z + 50)], 15, 5, 0.8, 0, material="")
                for i, (x, z, _) in enumerate(CITY_JUMPS)))
    line_widths = {"boulevard": 11, "terminal": 8.5, "interchange": 11, "throat": 8.5, "portal": 9, "moon": 11}
    surfaces = {"terminal": "Boulevard", "throat": "MoonRoad",
                "city": "Boulevard", "boulevard": "Boulevard", "skyway": "SkyRoad", "plaza": "Boulevard",
                "portal": "Boulevard", "moon": "MoonRoad", "impact": "MoonRoad", "base": "PadRoad", "crater": "MoonRoad", "ramp": "MoonRoad",
                "interchange": "SkyRoad", "array": "PadRoad", "spiral": "SkyRoad", "express": "SkyRoad",
                "glass": "GlassFloor", "branch": "SkyRoad", "cityRamp": "SkyRoad",
                "solar": "PadRoad", "relay": "MoonRoad", "arcade": "ArcadeFloor", "park": "ParkPath", "bridge": "ParkPath"}
    surface_tiles = {"ArcadeFloor": 7.0, "ParkPath": 6.0, "PadRoad": 8.0, "GlassFloor": 4.0}
    surface_across = {"Boulevard": 14.0, "SkyRoad": 14.0, "MoonRoad": 16.0}
    surface_physics = {"MoonRoad": "Dirt"}
    runoff_physics = "Road"
    runoff_zone_physics = {"moon": "Dirt", "crater": "Dirt", "relay": "Dirt", "impact": "DeepSand", "park": "Grass"}
    dust_colours = {"Dirt": (0.62, 0.62, 0.64, 1.0), "DeepSand": (0.7, 0.7, 0.72, 1.0), "Grass": (0.4, 0.44, 0.3, 0.8)}
    fade_surfaces = ("MoonRoad", "Boulevard", "ParkPath", "ArcadeFloor")
    soft_edges = ("MoonRoad",)
    barrier_styles = {"terminal": "wall", "throat": "wall",
                      "city": "rail", "boulevard": "rail", "skyway": "wall", "portal": "wall", "moon": "rockwall",
                      "crater": "rockwall", "arcade": "wall", "park": "hedge", "bridge": "rail", "ramp": "wall",
                      "interchange": "wall", "array": "rail", "solar": "wall", "relay": "rockwall", "impact": "rockwall",
                      "spiral": "wall", "express": "wall", "glass": "wall", "branch": "wall", "cityRamp": "wall"}
    runoff_zones = {"terminal": 1.2, "throat": 2.0,
                    "bridge": 0.9, "skyway": 1.2, "portal": 2.0, "arcade": 1.6, "boulevard": 2.6, "moon": 3.0,
                    "interchange": 1.2, "array": 2.0, "ramp": 3.0, "base": 3.0, "impact": 3.0,
                    "spiral": 1.2, "express": 1.2, "glass": 1.2, "cityRamp": 1.2}
    # Surface choices stay on the ground. Rooftop decks and the complete impact-jump runouts retain their rails.
    open_zones = {"city": 44.0, "boulevard": 50.0, "plaza": 60.0, "park": 62.0,
                  "moon": 80.0, "crater": 68.0, "relay": 62.0, "base": 62.0}
    flush_zones = ("crater",)
    stilt_zones = ("interchange", "skyway", "spiral", "express", "glass", "branch", "cityRamp")
    open_deck_zones = ("glass",)
    curb_zones = ("arcade",)
    shoulder_zones = ()
    tinted_surfaces = ("MoonRoad", "ParkPath")
    bridge_piers = ""  # The city places its supports clear of the lower roads.
    gantry_post = "Steel"
    ground_materials = ("Plaza", "Park", "Regolith", "MoonRock", "Pad")
    ground_tiles = {"Regolith": 16.0, "MoonRock": 12.0}
    ground_fades = ("Park", "Regolith")
    ground_physics = {"Regolith": "Dirt", "MoonRock": "DeepSand", "Park": "Grass"}
    runoff_material = "Sidewalk"
    runoff_surfaces = {"moon": "Regolith", "crater": "Regolith", "base": "Pad", "park": "Park", "solar": "Pad",
                       "relay": "Regolith", "array": "Regolith", "impact": "Regolith"}
    mountains = {"peak": (50, 95), "hills": (8, 18), "snow": 10000, "foot": "Park", "rock": "Rock", "snow_mat": "Rock"}
    unity = {
        "sky": "mb_sky", "sun": [50, 140, 0], "sunColor": [1.0, 0.96, 0.9], "sunIntensity": 1.35,
        "fill": [30, -40, 0], "fillColor": [0.7, 0.8, 1.0], "fillIntensity": 0.22,
        "ambientSky": [0.54, 0.63, 0.81], "ambientEquator": [0.48, 0.51, 0.62], "ambientGround": [0.29, 0.3, 0.35],
        "fog": [0.78, 0.84, 0.96], "fogDensity": 0.0007, "renderDistance": 600, "cullGround": True, "killHeight": -12.0,
    }

    def open_ground(self, xz: np.ndarray) -> np.ndarray:
        """Keep the street playable even where the nearest centre line in plan is the expressway."""
        x, z = xz.T
        centre = np.interp(z, BOULEVARD[:, 1], BOULEVARD[:, 0])
        reach = np.where(z <= BOULEVARD[-1, 1], self.open_zones["boulevard"], 19.0)
        return np.maximum.reduce((np.abs(x - centre) - reach, BOULEVARD[0, 1] - z, z - 60))

    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz[:, 0], xz[:, 1]
        park = smooth((-420.0 - z) / 40.0) * 0.9 * (np.sin(x / 41.0 + 0.3) * np.cos(z / 29.0) + 0.5)
        city = 0.8 + np.maximum(park, 0.0)
        inner = smooth((x - 74.0) / 38.0)
        return city * (1 - inner) + moon_height(xz) * inner

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 33.0 + 0.7) * np.cos(z / 27.0 - 0.3) + 0.6 * np.sin(x / 13.0 - z / 17.0 + 2.1)
             + 0.35 * np.sin(x / 5.3 + z / 6.1)) / 1.95
        moon = x > 50
        bright = 0.93 + 0.06 * n - 0.06 * moon * smooth((1.0 - heights) / 6.0)
        return np.clip(np.stack([bright, bright, bright * (1.0 + 0.02 * (1 - moon))], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """City paving, park lawns, regolith, exposed rock on steep crater walls and the landing pad."""
        out = np.zeros(len(centres), int)
        x, z = centres[:, 0], centres[:, 1]
        park = (z < -430.0 + 8.0 * np.sin(x / 23.0)) | (world.waters[0].distance(centres) < 21.0)
        out[park] = 1
        moon = x > 50
        out[moon] = 2
        out[moon & (normals[:, 1] < 0.86)] = 3
        main = world.main
        d, dist = main.spline.nearest(centres)
        pad = moon & (main.zone(d) == "base") & (dist < 58.0) & (normals[:, 1] > 0.97) & (heights < BASE_Y + 1.5)
        out[pad] = 4
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 3:
            return rock_uv(p, n, 12.0)
        size = (12.0, 10.0, 16.0, 12.0, 10.0)[slot]
        return p[0] / size, p[2] / size

    def mountain_ridge(self, angle: float, ridge: float) -> float:
        return ridge

    def decorate(self, ctx) -> None:
        ctx.layout["laps"] = 2
        # No prop stands on a slope, where its feet would float on one side.
        ctx.props.blocked = lambda x, z, r: _uneven(ctx.terrain, x, z, r) > 1.2 * self.size
        # Positions along the full line, accounting for both transfers and leaving both landings clear.
        ctx.layout["itemRows"] = [2 * d for d in (48, 510, 895, 1310, 1750, 2270, 2710, 3180, 3630, 4160, 4580, 5040, 5500)]
        moon_and_back_portals.build(ctx)
        moon_and_back_moon.build(ctx)
        moon_and_back_city.build(ctx)
        _batch_neon(ctx.details)
        ctx.layout["lighting"] = {
            "minimum": 0.1, "sunShadowStrength": 0.82, "indirectIntensity": 0.85,
            "unbaked": "PortalFilm*|PortalWindow*|GlassTube*|HoloSigns*|Towers*|Skyline*|SpaceSky*|FlyoverPiers*",
            "emitters": [
                {"label": "Neon", "objectPattern": "Arcade*", "materialPattern": "MB_Neon*", "glowColor": [1.0, 0.45, 0.9],
                 "glowBake": 3.2, "lights": "None", "lightColor": [1.0, 0.55, 0.95], "lightIntensity": 2.0, "lightRange": 12.0,
                 "offset": 0.4, "mergeDistance": 8.0},
                {"label": "Lamp", "objectPattern": "StreetLamps*", "materialPattern": "MB_Neon", "glowColor": [1.0, 0.95, 0.85],
                 "glowBake": 3, "lights": "None", "offset": 0.3, "mergeDistance": 1.0},
                {"label": "Lunar work lights", "objectPattern": "Runway*|TrackingStation*|SunTrackers*",
                 "materialPattern": "MB_Neon", "glowColor": [0.25, 0.8, 1.], "glowBake": 2.3, "lights": "None"},
                {"label": "Rover bay lanterns", "objectPattern": "RoverBeacons*", "materialPattern": "MB_RoverLamp*",
                 "glowColor": [1., 0.54, 0.16], "glowBake": 2.5, "lights": "None"},
                {"label": "Gate rim and lamps", "objectPattern": "PortalRing*", "materialPattern": "MB_Neon",
                 "glowColor": [1., 0.72, 0.3], "glowBake": 2.0, "lights": "None"},
            ],
        }


TRACK = MoonAndBack()
