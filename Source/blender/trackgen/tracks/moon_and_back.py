# myoo-ignore: comments-in-file-header
"""To Moon and Back: a futuristic city with a portal gate to a Moon base inside a huge dome.

The main loop runs clockwise seen from above. The grid stands on Skyline Boulevard in the west, a glossy road between
glass towers heading north. At its north end the road climbs onto the skyway, which weaves north-east between the
towers on stilts, through a glass tube, and comes down into Portal Plaza, open paving in front of the Lunar Gateway.
The gateway is a closed dome 360 m across in the east of the city, dark metal outside, the starry sky of space inside.
The road runs through a glowing ring in its wall onto the Moon: a regolith road round the north rim of the big crater
(the crater route dips across its floor instead), down the east side over the jump across a small crater, through the
moon base on its landing pad and out of the dome through the second ring in its south-west wall. Back in the city it
turns east under the roof of the neon arcade, round the hairpin at the east end and back west through the park along
the canal to the boulevard. The whole dome is a low-gravity zone.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec, rock_uv, smooth
from . import moon_and_back_city, moon_and_back_dome, moon_and_back_moon

DOME = (260.0, 120.0)   # centre of the Lunar Gateway (x, z), its floor at y 0
DOME_R = 360.0          # radius of the inner shell, the space sky
DOME_SHELL = 6.0        # thickness of the shell, the outer one being the arcology
RING_A, RING_B = 150.0, 245.0  # directions of the 2 rings from the dome's centre (degrees, counter-clockwise from +x)
CITY_Y = 1.0            # height of the city's roads, the paving lying a little lower
SKYWAY_Y = 15.0         # deck height of the skyway
CRATER = (-20.0, 10.0, 140.0)    # the big crater in the dome, (x, z) from the dome's centre and the radius of its rim
CRATER_FLOOR = -7.0
JUMP_AT = (228.0, -20.0)         # the small crater the main road jumps, from the dome's centre
PIT_HALF = 13.0                  # radius of its pit floor
# Launch pads west of the big crater as (x, z) from the dome's centre and radius, the ground level round them.
LAUNCH_PADS = ((-228.0, -30.0, 24.0), (-178.0, -132.0, 22.0), (-236.0, 84.0, 22.0))
# The moon base's landing pad, flat ground along the road through the base, as (x, z) from the dome's centre.
BASE_LINE = ((196.0, -130.0), (122.0, -186.0), (42.0, -206.0), (-36.0, -200.0))
BASE_REACH, BASE_Y = 70.0, 1.2


def dome_point(x: float, z: float) -> tuple:
    return DOME[0] + x, DOME[1] + z


def ring_point(angle: float, r: float = DOME_R) -> tuple:
    a = np.radians(angle)
    return DOME[0] + r * float(np.cos(a)), DOME[1] + r * float(np.sin(a))


def _p(xz: tuple, y: float, half: float) -> tuple:
    return xz[0], xz[1], y, half


# Main loop as (x, z, road height, half width), clockwise from the south end of Skyline Boulevard.
LAYOUT = (
    # Skyline Boulevard, heading north between the glass towers.
    (-484, -404, CITY_Y, 7.5), (-490, -330, CITY_Y, 7.5), (-486, -250, CITY_Y, 7.5), (-476, -170, CITY_Y, 7.5),
    (-474, -90, CITY_Y, 7.5), (-482, -10, CITY_Y, 7.5), (-494, 60, CITY_Y, 7.5),
    # Up onto the skyway, weaving north-east between the towers.
    (-500, 124, 3.0, 7.0), (-486, 188, 8.5, 7.0), (-446, 236, 13.0, 7.0), (-390, 258, SKYWAY_Y, 7.0),
    (-334, 280, SKYWAY_Y, 7.0), (-288, 322, SKYWAY_Y, 7.0), (-236, 350, SKYWAY_Y, 7.0), (-190, 384, 11.0, 7.0),
    (-150, 392, 6.0, 7.0),
    # Down into Portal Plaza and on to the first ring.
    (-112, 374, 1.6, 7.5), _p(ring_point(RING_A, DOME_R + 50), CITY_Y, 7.0), _p(ring_point(RING_A), CITY_Y, 7.0),
    # On the Moon, round the north rim of the big crater.
    _p(ring_point(RING_A, DOME_R - 44), 1.2, 7.0), _p(dome_point(-236, 158), 1.6, 7.0), _p(dome_point(-188, 184), 2.4, 7.0),
    _p(dome_point(-136, 202), 3.4, 7.0), _p(dome_point(-70, 216), 4.6, 7.0), _p(dome_point(8, 226), 5.6, 7.0),
    _p(dome_point(86, 210), 5.2, 7.0),
    # Down the east side and over the crater jump.
    _p(dome_point(156, 166), 4.6, 7.0), _p(dome_point(204, 100), 4.0, 7.0), _p(dome_point(226, 30), 3.6, 7.0),
    _p(dome_point(224, -70), 3.0, 7.0), _p(dome_point(188, -138), 2.4, 7.0),
    # Through the moon base on its landing pad, and out through the second ring.
    _p(dome_point(122, -186), 1.4, 7.5), _p(dome_point(42, -206), 1.4, 7.5), _p(dome_point(-36, -200), 1.4, 7.5),
    _p(dome_point(-92, -232), 1.2, 7.0), _p(ring_point(RING_B, DOME_R - 40), 1.0, 7.0), _p(ring_point(RING_B), CITY_Y, 7.0),
    # Back in the city, round to the east and under the roof of the neon arcade.
    _p(ring_point(RING_B, DOME_R + 44), CITY_Y, 7.0), (74, -298, CITY_Y, 7.0), (92, -336, CITY_Y, 7.5),
    (134, -360, CITY_Y, 7.5), (190, -366, CITY_Y, 7.5), (250, -362, CITY_Y, 7.5), (306, -368, CITY_Y, 7.5),
    (356, -384, CITY_Y, 7.5),
    # Round the hairpin at the east end and back west through the park along the canal.
    (398, -416, CITY_Y, 7.5), (410, -462, CITY_Y, 7.5), (380, -504, CITY_Y, 7.5), (318, -518, CITY_Y, 7.0),
    (240, -506, CITY_Y, 7.0), (160, -522, CITY_Y, 7.0), (80, -508, CITY_Y, 7.0), (0, -524, CITY_Y, 7.0),
    (-80, -508, CITY_Y, 7.0), (-160, -528, CITY_Y, 7.0), (-240, -534, CITY_Y, 7.0), (-318, -522, CITY_Y, 7.0),
    (-388, -530, CITY_Y, 7.5), (-442, -506, CITY_Y, 7.5), (-474, -464, CITY_Y, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
# The crater route leaves the rim road, drops onto the crater floor, passes north of the central peak and climbs out
# over the east rim back onto the road.
CRATER_ROUTE = [(*dome_point(-128, 200), 3.4), (*dome_point(-100, 160), 1.2), (*dome_point(-70, 112), -4.0),
                (*dome_point(-34, 78), -6.0), (*dome_point(20, 74), -6.0), (*dome_point(64, 50), -5.4),
                (*dome_point(104, 52), -2.0), (*dome_point(146, 74), 2.6), (*dome_point(186, 106), 4.0),
                (*dome_point(208, 82), 4.0)]
CRATER_ROUTE = [(x, y, z) for x, z, y in CRATER_ROUTE]
# The canal along the south of the park.
CANAL = [(470, 0, -560), (380, 0, -566), (280, 0, -560), (180, 0, -572), (80, 0, -566), (-20, 0, -576),
         (-120, 0, -566), (-220, 0, -578), (-320, 0, -570), (-420, 0, -584), (-520, 0, -590)]
# The pit of the crater the jump crosses. Its short centre line digs a round hole.
PIT = [(*dome_point(JUMP_AT[0] - 0.5, JUMP_AT[1]),), (*dome_point(JUMP_AT[0] + 0.5, JUMP_AT[1]),)]
PIT = [(x, 0.0, z) for x, z in PIT]


def dome_local(xz: np.ndarray) -> np.ndarray:
    return xz - np.array(DOME)


def _crater(d: np.ndarray, radius: float, depth: float, rim: float) -> np.ndarray:
    """Height of a crater over the plain at distances d from its centre, a flat-bottomed bowl with a raised rim."""
    u = d / radius
    bowl = -depth * (1.0 - smooth((u - 0.35) / 0.6))
    return bowl * (u < 1.05) + rim * np.exp(-((u - 1.0) / 0.2) ** 2)


# Small craters on the Moon as (x, z) from the dome's centre, radius, depth, rim. They keep clear of the roads.
CRATERS = ((-262, 26, 20, 3.0, 2.0), (-196, 30, 18, 2.6, 1.8), (-130, -112, 20, 3.0, 2.0), (60, 300, 24, 3.0, 2.0),
           (-60, 290, 18, 2.4, 1.6), (290, 120, 28, 3.6, 2.4), (280, -120, 20, 2.8, 1.6), (40, -290, 24, 3.0, 1.8),
           (-110, -300, 18, 2.4, 1.4), (150, 260, 18, 2.4, 1.6), (-260, 160, 16, 2.0, 1.4), (120, -40, 22, 3.0, 2.0),
           (160, 20, 16, 2.2, 1.4), (-120, -40, 18, 2.6, 1.6))


def _segment_distance(xz: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((xz - a) @ ab) / max(float(ab @ ab), 1e-9), 0.0, 1.0)
    return np.linalg.norm(xz - (a + t[:, None] * ab), axis=1)


def moon_height(xz: np.ndarray) -> np.ndarray:
    """The Moon's floor inside the dome, a gently rolling plain with craters, the big crater with its central peak and
    a ring of lunar hills along the dome's wall, falling again to the wall's foot."""
    q = dome_local(xz)
    x, z = q[:, 0], q[:, 1]
    r = np.hypot(x, z)
    h = 1.0 + 0.9 * np.sin(x / 37.0 + 0.4) * np.cos(z / 31.0 - 0.7) + 0.4 * np.sin(x / 13.0 - z / 17.0)
    cx, cz, cr = CRATER
    d = np.hypot(x - cx, z - cz)
    h += _crater(d, cr, 1.0 - CRATER_FLOOR, 5.0) + 7.0 * np.exp(-(d / 22.0) ** 2)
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
    return h


def _uneven(terrain, x: float, z: float, r: float) -> float:
    """Height range of the terrain over the circle (x, z, r)."""
    a = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    hs = terrain.surface(np.concatenate([[[x, z]], np.stack([x + np.cos(a) * r, z + np.sin(a) * r], 1)]))
    return float(hs.max() - hs.min())


class MoonAndBack(Track):
    name = "moon_and_back"
    title = "To Moon and Back"
    prefix = "MB"
    DOME, DOME_R, DOME_SHELL, RING_A, RING_B = DOME, DOME_R, DOME_SHELL, RING_A, RING_B
    LAUNCH_PADS, CRATER, JUMP_AT, SKYWAY_Y = LAUNCH_PADS, CRATER, JUMP_AT, SKYWAY_Y
    HOVERCAR_YAW = -90.0  # turns the hover car's nose (its +x) to the direction it flies
    terrain_min = (-600.0, -660.0)
    terrain_size = (1300.0, 1200.0)
    centre = (50.0, -60.0)
    sky_radius = 1400.0
    road_blend = 18.0
    roads = (RoadSpec("Main", MAIN, 7.0, 3.0, zone="city", widths=WIDTHS),
             RoadSpec("CraterRoute", CRATER_ROUTE, 6.5, 2.0, zone="crater", route="Route 1 (crater floor)"))
    finish_at = (-488.0, -300.0)
    zones = (("Main", (-484.0, -404.0), (-494.0, 60.0), "boulevard"),
             ("Main", (-500.0, 124.0), (-150.0, 392.0), "skyway"),
             ("Main", (-112.0, 374.0), ring_point(RING_A, DOME_R + 50), "plaza"),
             ("Main", ring_point(RING_A, DOME_R + 50), ring_point(RING_A, DOME_R - 44), "portal"),
             ("Main", ring_point(RING_A, DOME_R - 44), dome_point(188, -138), "moon"),
             ("Main", dome_point(188, -138), dome_point(-36, -200), "base"),
             ("Main", dome_point(-36, -200), ring_point(RING_B, DOME_R - 40), "moon"),
             ("Main", ring_point(RING_B, DOME_R - 40), ring_point(RING_B, DOME_R + 44), "portal"),
             ("Main", (134.0, -360.0), (356.0, -384.0), "arcade"),
             ("Main", (380.0, -504.0), (-388.0, -530.0), "park"))
    jumps = (JumpSpec("Main", dome_point(*JUMP_AT), gap=15.0, lip=1.8, ramp=14.0, drop=-4.6, width=40.0),)
    waters = (WaterSpec("Canal", CANAL, 9.0, 4.0, -2.4, -0.4),
              WaterSpec("Pit", PIT, PIT_HALF, 11.0, -5.5, -3.6, material=""))
    surfaces = {"city": "Boulevard", "boulevard": "Boulevard", "skyway": "SkyRoad", "plaza": "Boulevard",
                "portal": "Boulevard", "moon": "MoonRoad", "base": "PadRoad", "crater": "MoonRoad", "ramp": "MoonRoad",
                "arcade": "ArcadeFloor", "park": "ParkPath", "bridge": "ParkPath"}
    surface_tiles = {"ArcadeFloor": 7.0, "ParkPath": 6.0, "PadRoad": 8.0}
    surface_across = {"Boulevard": 14.0, "SkyRoad": 14.0, "MoonRoad": 16.0}
    surface_physics = {"MoonRoad": "Dirt"}
    runoff_physics = "Road"
    runoff_zone_physics = {"moon": "DeepSand", "crater": "DeepSand", "park": "Grass"}
    dust_colours = {"Dirt": (0.62, 0.62, 0.64, 1.0), "DeepSand": (0.7, 0.7, 0.72, 1.0), "Grass": (0.4, 0.44, 0.3, 0.8)}
    fade_surfaces = ("MoonRoad", "Boulevard", "ParkPath", "ArcadeFloor")
    soft_edges = ("MoonRoad",)
    barrier_styles = {"city": "rail", "boulevard": "rail", "skyway": "wall", "portal": "wall", "moon": "rockwall",
                      "crater": "rockwall", "arcade": "wall", "park": "hedge", "bridge": "rail", "ramp": "wall",
                      "country": "rail"}
    runoff_zones = {"bridge": 0.9, "skyway": 1.2, "portal": 2.0, "arcade": 1.6, "boulevard": 2.6, "moon": 3.0, "base": 3.0}
    # Portal Plaza is open paving in front of the dome, the moon base its landing pad.
    open_zones = {"plaza": 52.0, "base": 46.0}
    stilt_zones = ("skyway",)
    curb_zones = ("city", "boulevard", "arcade", "park")
    shoulder_zones = ()
    tinted_surfaces = ("MoonRoad", "ParkPath")
    bridge_piers = "stone"
    gantry_post = "Steel"
    ground_materials = ("Plaza", "Park", "Regolith", "MoonRock", "Pad")
    ground_tiles = {"Regolith": 16.0, "MoonRock": 12.0}
    ground_fades = ("Park", "Regolith")
    ground_physics = {"Regolith": "DeepSand", "MoonRock": "DeepSand", "Park": "Grass"}
    runoff_material = "Sidewalk"
    runoff_surfaces = {"moon": "Regolith", "crater": "Regolith", "base": "Pad", "park": "Park"}
    mountains = {"peak": (50, 95), "hills": (8, 18), "snow": 10000, "foot": "Park", "rock": "Rock", "snow_mat": "Rock"}
    unity = {
        "sky": "mb_sky", "sun": [50, 140, 0], "sunColor": [1.0, 0.96, 0.9], "sunIntensity": 1.35,
        "fill": [30, -40, 0], "fillColor": [0.7, 0.8, 1.0], "fillIntensity": 0.3,
        "ambientSky": [0.62, 0.7, 0.9], "ambientEquator": [0.62, 0.64, 0.74], "ambientGround": [0.4, 0.4, 0.44],
        "fog": [0.78, 0.84, 0.96], "fogDensity": 0.0007, "killHeight": -12.0,
    }

    def inside_dome(self, xz: np.ndarray, margin: float = 0.0) -> np.ndarray:
        q = dome_local(np.atleast_2d(xz))
        return np.hypot(q[:, 0], q[:, 1]) < DOME_R + margin

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Flat city paving outside the dome (the park rolling a little), the Moon inside it."""
        x, z = xz[:, 0], xz[:, 1]
        q = dome_local(xz)
        r = np.hypot(q[:, 0], q[:, 1])
        park = smooth((-420.0 - z) / 40.0) * 0.9 * (np.sin(x / 41.0 + 0.3) * np.cos(z / 29.0) + 0.5)
        city = 0.8 + np.maximum(park, 0.0)
        inner = smooth((DOME_R - 4.0 - r) / 8.0)
        return city * (1 - inner) + moon_height(xz) * inner

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 33.0 + 0.7) * np.cos(z / 27.0 - 0.3) + 0.6 * np.sin(x / 13.0 - z / 17.0 + 2.1)
             + 0.35 * np.sin(x / 5.3 + z / 6.1)) / 1.95
        moon = self.inside_dome(xz).astype(float)
        bright = 0.93 + 0.06 * n - 0.06 * moon * smooth((1.0 - heights) / 6.0)
        return np.clip(np.stack([bright, bright, bright * (1.0 + 0.02 * (1 - moon))], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Paving in the city, lawns in the park, regolith on the Moon with bare rock on its steep crater walls and
        the hills along the dome's wall, and the moon base's landing pad."""
        out = np.zeros(len(centres), int)
        x, z = centres[:, 0], centres[:, 1]
        park = (z < -430.0 + 8.0 * np.sin(x / 23.0)) | (world.water_distance(centres) < 12.0)
        out[park] = 1
        moon = self.inside_dome(centres, -2.0)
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
        # No prop stands on a slope, where its feet would float on one side.
        ctx.props.blocked = lambda x, z, r: _uneven(ctx.terrain, x, z, r) > 1.2 * self.size
        moon_and_back_dome.build(ctx)
        moon_and_back_moon.build(ctx)
        moon_and_back_city.build(ctx)
        # The dome, the portals' films, the glass and the towers stay out of the bake (big or see-through surfaces
        # that would take the roads' lightmap space), the arcade's neon lights it.
        ctx.layout["lighting"] = {
            "minimum": 0.14, "sunShadowStrength": 0.6,
            "unbaked": "MoonDome*|PortalFilm*|PortalRing*|GlassTube*|HoloSigns*|Towers*",
            "emitters": [
                {"label": "Neon", "objectPattern": "Arcade*", "materialPattern": "MB_Neon*", "glowColor": [1.0, 0.45, 0.9],
                 "glowBake": 4, "lights": "Point", "lightColor": [1.0, 0.55, 0.95], "lightIntensity": 2.0, "lightRange": 12.0,
                 "offset": 0.4, "mergeDistance": 8.0},
                {"label": "Lamp", "objectPattern": "StreetLamps*", "materialPattern": "MB_Lamp*", "glowColor": [1.0, 0.95, 0.85],
                 "glowBake": 3, "lights": "None", "offset": 0.3, "mergeDistance": 1.0},
            ],
        }


TRACK = MoonAndBack()
