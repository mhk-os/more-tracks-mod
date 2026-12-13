# myoo-ignore: comments-in-file-header
"""Dusty Gulch: a Wild West circuit with 2 steam trains on the railway and an ore skip on the mine siding.

The main loop runs clockwise seen from above. The grid stands on the main street of the frontier town in the
south-west, heading north past the depot with the railway down the middle of the street. It enters a slot canyon
under a natural arch, climbs a switchback onto the high mesa and jumps the crack in it. Down from the mesa it joins the
railroad on the ledge under the northern rim and drives on the line, the trains coming the other way, with sand
shoulders to dodge onto. It follows the line round the north-east corner and down the east side (the hoodoo trail
beside it winds between the rock towers instead). Back on dirt it weaves between cattle pens, crosses the creek twice
and runs across the mine siding. It bores through the butte in the old mine and takes the railroad again west over
the dunes back into town. Over the open sand drivers can cross from the railway to the dune trail and back.
"""
import numpy as np

from ..spline import Spline
from ..track import CoverSpec, JumpSpec, RailSpec, RoadSpec, Track, WaterSpec, rock_uv, smooth
from . import dusty_props
from .dusty_props import RANCH, TOWN_BOX

PLATEAU = 22.0  # height of the big mesa the road climbs onto
LEDGE = 8.0     # height of the ledge under the northern rim the railroad runs along
STEEP = 0.8     # cells with a flatter normal than this are sand, steeper ones canyon rock
ROCKY = 0.93    # on a mesa's flanks even gentler slopes are rock
TRACK_HALF = 3.0  # half width of the railroad's bed the karts drive on, the sand shoulders beside it
RAIL_SHOULDER = 8.5
RAIL_LINE = 2 * (TRACK_HALF + RAIL_SHOULDER) - 2.0

# Main loop as (x, z, road height, half width), clockwise from the south end of the main street.
LAYOUT = (
    # Main street of the town, heading north.
    (-380, -452, 1.0, 7.5), (-380, -400, 1.0, 7.5), (-380, -346, 1.0, 7.5), (-372, -300, 1.0, 7.0),
    # The slot canyon, narrow and winding.
    (-352, -262, 1.0, 6.0), (-326, -228, 1.0, 5.2), (-322, -190, 1.0, 4.8), (-342, -152, 1.0, 4.8), (-338, -112, 1.0, 4.8),
    (-310, -84, 1.2, 5.0), (-306, -46, 2.0, 5.4),
    # The switchback up the mesa's flank.
    (-322, -10, 4.0, 6.0), (-356, 14, 7.5, 6.0), (-378, 46, 11.0, 6.0), (-362, 78, 14.5, 6.0), (-324, 84, 18.0, 6.0),
    (-282, 92, 21.0, 6.2),
    # Across the mesa, the crack jump on the way.
    (-232, 108, PLATEAU, 6.8), (-176, 118, PLATEAU, 7.0), (-116, 126, PLATEAU, 7.0), (-64, 140, PLATEAU, 6.8),
    # Down onto the ledge and the railroad.
    (-26, 170, 19.0, 6.6), (6, 210, 13.2, 7.0), (50, 246, LEDGE, 6.0),
    # On the railroad along the ledge, round the corner and down the east side of the valley.
    (110, 266, LEDGE, TRACK_HALF), (180, 274, LEDGE, TRACK_HALF), (250, 274, LEDGE, TRACK_HALF),
    (320, 268, LEDGE, TRACK_HALF), (390, 262, LEDGE - 0.2, TRACK_HALF), (452, 246, 7.5, TRACK_HALF),
    (500, 206, 6.5, TRACK_HALF), (522, 150, 5.0, TRACK_HALF), (526, 84, 3.5, TRACK_HALF), (516, 16, 2.5, TRACK_HALF),
    (494, -48, 1.8, TRACK_HALF),
    # West between the pens, then round the creek bend. Leave a level straight across the mine tramway.
    (462, -92, 1.5, 6.5), (389, -111, 1.3, 6.5), (326, -90, 1.2, 4.7), (253, -124, 1.1, 4.7), (193, -102, 1.0, 6.5),
    (130, -118, 1.0, 6.5), (92, -150, 1.0, 6.5), (104, -196, 1.0, 6.5), (150, -214, 1.0, 7.0), (220, -214, 1.0, 7.0),
    (290, -214, 1.0, 7.0), (356, -214, 1.0, 6.8),
    # Through the butte in the old mine.
    (404, -244, 1.5, 6.0), (428, -290, 1.5, 5.5), (440, -360, 1.5, 5.5), (430, -404, 1.3, 6.0),
    # On the railroad again west over the dunes, and round the corner into town.
    (380, -436, 1.2, TRACK_HALF), (300, -426, 1.0, TRACK_HALF), (220, -442, 1.0, TRACK_HALF), (140, -428, 1.0, TRACK_HALF),
    (60, -446, 1.0, TRACK_HALF), (-20, -432, 1.0, TRACK_HALF), (-100, -448, 1.0, TRACK_HALF), (-180, -434, 1.0, TRACK_HALF),
    (-260, -452, 1.0, TRACK_HALF), (-310, -472, 1.0, 6.5), (-354, -477, 1.0, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
# The trails beside the railroad, the hoodoo trail down the east side and the dune trail in the south.
HOODOO_TRAIL = [(390, 7.8, 262), (420, 6.0, 226), (444, 4.0, 178), (428, 2.6, 130), (452, 1.9, 86), (428, 1.6, 42),
                (461, 1.5, -1), (481, 1.7, -25), (487, 1.7, -42), (490, 1.7, -56)]
DUNE_TRAIL = [(300, 1.0, -426), (271, 1.1, -404), (238, 1.2, -378), (195, 1.3, -374),
              (100, 1.3, -392), (20, 1.3, -376), (-60, 1.3, -392),
              (-140, 1.2, -378), (-210, 1.1, -404), (-260, 1.0, -452)]
RAILROADS = (((110.0, 266.0), (494.0, -48.0)), ((380.0, -436.0), (-260.0, -452.0)))
# The railway's own stretches are railroads the karts may take as well. The west railroad runs from the north end of
# the town up the west side of the valley and along under the northern rim to the ledge. The east railroad mirrors
# the main road's loop through the valley. Where the road turns west it bends east in a wide U into the mountains, out
# through a slot canyon, round the bend in a tunnel and back through another slot canyon, about as long as the loop.
# Each railroad of its own starts along the main road and veers off it gently, so the rails curve away without a kink.
RAIL_WEST = [(-380, 1.0, -346), (-376, 1.0, -322), (-381, 1.0, -298), (-396, 1.0, -268), (-420, 1.0, -236), (-450, 1.1, -196),
             (-474, 1.2, -140), (-492, 1.4, -40), (-490, 1.8, 80), (-474, 2.5, 200), (-430, 3.5, 290), (-340, 4.5, 330),
             (-220, 5.0, 340), (-100, 5.8, 326), (0, 6.8, 304), (60, 7.6, 282), (110, 8.0, 266)]
RAIL_EAST = [(516, 2.5, 16), (505, 2.1, -18), (502, 1.7, -52), (512, 1.6, -86), (530, 1.5, -116), (566, 1.5, -136),
             (622, 1.5, -144), (680, 1.5, -154), (734, 1.5, -180), (772, 1.5, -226), (788, 1.5, -284), (772, 1.5, -344),
             (730, 1.5, -388), (670, 1.5, -406), (606, 1.5, -410), (548, 1.4, -414), (490, 1.2, -426), (430, 1.2, -434),
             (380, 1.2, -436)]
RAIL_TUNNEL = ((734.0, -180.0), (730.0, -388.0))
# The railway in the order of the road, the trains running against it. It runs on the main road along both railroads
# and the main street, and on the 2 railroads of its own between them.
RAIL = [
    ("road", "Main", (110.0, 266.0), (516.0, 16.0)),
    ("road", "RailEast", (516.0, 16.0), (380.0, -436.0)),
    ("road", "Main", (380.0, -436.0), (-380.0, -346.0)),
    ("road", "RailWest", (-380.0, -346.0), (110.0, 266.0)),
]
# The crack in the mesa (jumped), the arroyo under the ledge (bridged) and the creek through the middle.
CRACK = [(-146, 0, 60), (-152, 0, 122), (-144, 0, 170), (-150, 0, 210)]
ARROYO = [(214, 0, 360), (218, 0, 320), (212, 0, 278), (220, 0, 236), (208, 0, 190)]
CREEK = [(330, 0, 120), (290, 0, 40), (230, 0, -10), (180, 0, -80), (150, 0, -160), (110, 0, -220), (80, 0, -300),
         (72, 0, -320)]

# Mesas as (top height, capsules (ax, az, bx, bz, radius)), the union of the capsules forms the flat top.
MESAS = (
    (PLATEAU + 0.5, ((-310, 120, -60, 128, 44), (-240, 70, -120, 80, 28))),
    (34.0, ((-250, -30, -230, 40, 22),)),
    (30.0, ((-210, -250, -170, -232, 20),)),
    (38.0, ((-60, 10, 20, 40, 34),)),
    (26.0, ((120, 120, 220, 150, 30),)),
    (30.0, ((0, -262, 40, -244, 22),)),
    (28.0, ((-120, -320, -40, -300, 26),)),
    (22.0, ((-262, -300, -214, -318, 20),)),
)
BUTTE = ((444, -294, 448, -364, 34),)
BUTTE_TOP = 30.0
HOODOOS = (450, 90)  # centre of the hoodoo valley


def base(x, z):
    """Broad ground level: the desert floor, rising under the northern rim into the ledge the railway runs along."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    floor = 0.8 + 0.6 * np.sin(x / 67.0 + 0.4) * np.cos(z / 59.0 - 0.6)
    return floor + (LEDGE - 0.6) * smooth((z - 200.0) / 70.0) * smooth((x + 60.0) / 60.0)


def mesa_cover(xz: np.ndarray, mesas=MESAS) -> tuple[np.ndarray, np.ndarray]:
    """For each point, how much it is covered by a mesa (0 on the desert floor, 1 on a flat top) and that mesa's top."""
    x, z = xz[:, 0], xz[:, 1]
    wobble = 3.5 * np.sin(x / 11.0 + z / 13.0) * np.cos(z / 9.0 - x / 23.0) + 1.5 * np.sin(x / 4.3 - z / 5.1)
    cover = np.zeros(len(xz))
    top = np.zeros(len(xz))
    for height, capsules in mesas:
        u = np.full(len(xz), -np.inf)
        for ax, az, bx, bz, r in capsules:
            u = np.maximum(u, r - _segment_distance(xz, np.array([ax, az]), np.array([bx, bz])))
        u += wobble
        p = 0.8 * smooth((u + 2.0) / 5.0) + 0.2 * smooth((u + 16.0) / 14.0)
        better = p > cover
        cover = np.where(better, p, cover)
        top = np.where(better, height, top)
    return cover, top


def _segment_distance(xz: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((xz - a) @ ab) / max(float(ab @ ab), 1e-9), 0.0, 1.0)
    return np.linalg.norm(xz - (a + t[:, None] * ab), axis=1)


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance beyond the edge of the desert floor (wavy in plan), 0 inside it."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 14.0 * np.sin(x / 37.0 + 0.6) + 9.0 * np.sin(z / 29.0 - 1.1)
    ex = np.maximum(np.abs(x) - 540.0 - wave, 0)
    ez = np.maximum(np.maximum(z - 352.0 - wave, -470.0 - wave - z), 0)
    return np.hypot(ex, ez)


def dunes(xz: np.ndarray) -> np.ndarray:
    """Dune crests across the desert floor, smoothed out where the town and the ranch stand."""
    x, z = xz[:, 0], xz[:, 1]
    x0, z0, x1, z1 = TOWN_BOX
    town = smooth((x - x0) / 25.0) * smooth((x1 - x) / 25.0) * smooth((z - z0) / 25.0) * smooth((z1 - z) / 25.0)
    ranch = smooth((70.0 - np.hypot(x - RANCH[0], z - RANCH[1])) / 30.0)
    calm = 1.0 - 0.85 * np.maximum(town, ranch)
    crest = 0.5 + 0.5 * np.sin((0.8 * x + 0.6 * z) / 17.0 + 2.0 * np.sin(z / 53.0) + np.cos(x / 71.0))
    south = 1.0 + 2.6 * smooth((-250.0 - z) / 90.0)
    return 0.4 + calm * south * (1.5 * crest ** 2 * (0.6 + 0.4 * np.sin(x / 61.0 - z / 47.0)) + 0.25 * np.sin(x / 9.0 + z / 7.0))


SLOT = Spline([(x, 0.0, z) for x, z, *_ in LAYOUT[4:11]], False)


class DustyGulch(Track):
    name = "dusty_gulch"
    title = "Dusty Gulch"
    prefix = "DG"
    # Reaching east into the mountains, where the east railroad's U runs.
    terrain_min = (-580.0, -540.0)
    terrain_size = (1460.0, 960.0)
    centre = (0.0, -80.0)
    sky_radius = 1300.0
    road_blend = 14.0
    roads = (RoadSpec("Main", MAIN, 6.5, 3.0, zone="trail", widths=WIDTHS),
             RoadSpec("HoodooTrail", HOODOO_TRAIL, 5.5, 1.5, zone="hoodoos", route="Route 1 (hoodoo trail)"),
             RoadSpec("DuneTrail", DUNE_TRAIL, 5.0, 1.5, zone="dunetrail", route="Route 2 (dune trail)"),
             RoadSpec("RailWest", RAIL_WEST, TRACK_HALF, RAIL_SHOULDER, zone="spur", route="Route 3 (west railroad)"),
             RoadSpec("RailEast", RAIL_EAST, TRACK_HALF, RAIL_SHOULDER, zone="spur", route="Route 4 (railroad tunnel)"))
    finish_at = (-380.0, -410.0)
    zones = (("Main", (-380.0, -452.0), (-372.0, -300.0), "town"),
             ("Main", (-352.0, -262.0), (-306.0, -46.0), "slot"),
             # Widen the shoulders before the racing line opens up and keep them until the train clears the fork.
             ("Main", (72, 255), (110, 266), "siding"),
             ("Main", (494, -48), (462, -92), "siding"),
             ("Main", (389, -111), (193, -102), "ranch"),
             ("Main", (264, -214), (276, -214), "crossing"),
             ("Main", (428.0, -288.0), (438.0, -356.0), "mine"),
             *(("Main", a, b, "railroad") for a, b in RAILROADS),
             ("Main", (181, -434), (-167, -435), "openrail"),
             ("DuneTrail", (181, -376), (-167, -384), "apron"),
             ("DuneTrail", (300, -426), (260, -381), "drift"),
             ("DuneTrail", (-201, -399), (-260, -452), "drift"),
             ("HoodooTrail", (390, 262), (433, 207), "drift"),
             ("HoodooTrail", (461, -1), (490, -56), "drift"))
    covers = (CoverSpec("Main", (428, -288), (438, -356), "mine", height=4.4, material="Canyon"),
              CoverSpec("Main", (-324, -222), (-322, -206), "arch", height=9.0, material="Canyon"),
              CoverSpec("RailEast", *RAIL_TUNNEL, "tunnel", height=7.0, material="Canyon"))
    jumps = (JumpSpec("Main", (-150.0, 122.0), gap=9.0, lip=1.5, ramp=12.0, drop=4.0),)
    rail = RailSpec(RAIL, speed=14.0, reverse=True, trains=2)
    rail_surfaces = ("Railroad",)
    surfaces = {"trail": "Trail", "town": "Trail", "slot": "Trail", "hoodoos": "Trail", "dunetrail": "Trail",
                "railroad": "Railroad", "openrail": "Railroad", "spur": "Railroad", "apron": "Trail", "drift": "Sand",
                "mine": "MineFloor", "siding": "Trail", "bridge": "Planks", "bridge_deck": "Planks",
                "bridge_walk": "Planks", "ranch": "MineFloor", "crossing": "Planks"}
    surface_tiles = {"Planks": 3.0, "MineFloor": 5.0}
    surface_across = {"Trail": 16.0, "Railroad": 2.4}
    surface_physics = {"Trail": "Dirt", "Railroad": "Dirt", "MineFloor": "Dirt", "Sand": "Dirt"}
    runoff_physics = "DeepSand"
    # The railroad's shoulders are slow sand, still road to the computer drivers, whose racing line spans them so they
    # can swerve out of a train's way.
    # The open strips overlap across the widest part of the dune field. The sand between them is slow but driveable.
    open_zones = {"openrail": 43.0, "apron": 43.0}
    runoff_zone_physics = dict.fromkeys(("railroad", "openrail", "apron", "siding", "spur"), "Shoulder")
    ground_physics = {"Sand": "Shoulder"}
    # Match the trestle on the main line. Only the two spurs have room for a wider passing lane.
    line_widths = {"railroad": 19.0, "openrail": 19.0, "spur": RAIL_LINE, "siding": 15.0,
                   "hoodoos": 8.0, "drift": 8.0}
    dust_colours = {"Dirt": (0.74, 0.46, 0.3, 1.0), "DeepSand": (0.86, 0.56, 0.36, 1.0), "Shoulder": (0.86, 0.56, 0.36, 1.0)}
    fade_surfaces = ("Trail",)
    soft_edges = ("Trail",)
    barrier_styles = {"trail": "woodrail", "town": "fence", "slot": "rockwall", "railroad": "woodrail",
                      "hoodoos": "woodrail", "dunetrail": "rope", "mine": "none", "bridge": "rope", "country": "woodrail",
                      "siding": "woodrail", "spur": "woodrail", "ranch": "fence", "crossing": "none", "drift": "rope"}
    # Keep a train's width of planking free on each side of the trestle. The jump only needs narrow lips.
    runoff_zones = {"bridge": 5.0, "ramp": 0.9, "town": 2.5, "slot": 1.0, "mine": 0.6, "siding": 5.8,
                    "railroad": 7.0, "openrail": 7.0, "ranch": 1.2}
    curb_zones = ()
    shoulder_zones = ()
    tinted_surfaces = ("Trail", "MineFloor", "Sand")
    bridge_piers = "wood"
    gantry_post = "Wood"
    waters = (WaterSpec("Crack", CRACK, 7.0, 7.0, 4.0, PLATEAU - 1.7, material=""),
              WaterSpec("Arroyo", ARROYO, 6.0, 7.0, -3.0, -1.6, material=""),
              WaterSpec("Creek", CREEK, 6.0, 7.0, -2.4, -0.6))
    ground_materials = ("Sand", "Canyon", "CanyonTop")
    ground_tiles = {"Sand": 9.0, "Canyon": 12.0, "CanyonTop": 14.0}
    ground_fades = ("Sand", "CanyonTop")
    runoff_material = "Sand"
    mountains = {"peak": (60, 120), "hills": (14, 30), "snow": 10000, "foot": "Sand", "rock": "Canyon",
                 "snow_mat": "CanyonTop", "houses": ("dg_watertower", "dg_windpump", "dg_saloon")}
    unity = {
        "sky": "dg_sky", "sun": [23, 112, 0], "sunColor": [1.0, 0.74, 0.47], "sunIntensity": 1.65,
        "fill": [32, -68, 0], "fillColor": [0.62, 0.74, 1.0], "fillIntensity": 0.22,
        "ambientSky": [0.61, 0.6, 0.73], "ambientEquator": [0.7, 0.5, 0.39], "ambientGround": [0.41, 0.27, 0.2],
        "fog": [0.94, 0.73, 0.53], "fogDensity": 0.0008, "killHeight": -1.2,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Dune-covered desert floor with mesas and the butte rising from it, sheer walls along the slot canyon, and
        the canyon's rim all around."""
        floor = base(xz[:, 0], xz[:, 1]) + dunes(xz)
        cover, top = mesa_cover(xz)
        h = floor + np.maximum(top - floor, 0) * cover
        butte, _ = mesa_cover(xz, ((BUTTE_TOP, BUTTE),))
        h = np.maximum(h, floor + (BUTTE_TOP - floor) * butte)
        x, z = xz[:, 0], xz[:, 1]
        ledge = 4.0 * np.sin(x / 19.0 + z / 23.0) * np.cos(x / 13.0 - z / 17.0)
        along, dist = SLOT.nearest(xz)
        ends = smooth(along / 25.0) * smooth((SLOT.length - along) / 25.0)
        walls = smooth((dist - 12.0) / 10.0) * smooth((80.0 - dist) / 30.0)
        h = np.maximum(h, floor + (24.0 + ledge) * walls * ends)
        r = rim(xz)
        # Rising further out to a plateau, the height of the walls of the slot canyons cut through it to the east.
        wall = 26.0 * smooth(r / 10.0) + (28.0 + ledge) * smooth((r - 34.0) / 10.0) + 0.3 * np.clip(r - 60.0, 0, 60.0)
        h = np.maximum(h, floor + wall)
        # Recess the southern cliffs and the toe of the mesa beyond the playable sand. Keep the rolling dune crests.
        apron = smooth((249 - np.abs(x)) / 47) * smooth((z + 525) / 30) * smooth((-299 - z) / 27)
        return h + (1.0 + .23 * (floor - 1.0) - h) * apron

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Sand in soft lighter and darker drifts, the rock in faint bands with height."""
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 41.0 + 0.3) * np.cos(z / 33.0 - 0.8) + 0.6 * np.sin(x / 14.0 - z / 19.0 + 1.7)
             + 0.3 * np.sin(x / 5.7 + z / 6.3)) / 1.9
        bands = np.sin(heights / 2.3) * smooth((heights - base(x, z) - 4.0) / 8.0)
        bright = 0.92 + 0.07 * n + 0.04 * bands
        return np.clip(np.stack([bright, bright * (0.97 - 0.02 * bands), bright * (0.93 - 0.04 * bands)], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Canyon rock on the steep faces and mesa flanks, the flat mesa tops in weathered slickrock, sand elsewhere."""
        cover, _ = mesa_cover(centres)
        butte, _ = mesa_cover(centres, ((BUTTE_TOP, BUTTE),))
        cover = np.maximum(cover, butte)
        steep = (normals[:, 1] < STEEP) | (((cover > 0.3) | (rim(centres) > 2.0)) & (normals[:, 1] < ROCKY))
        top = (cover > 0.9) & (normals[:, 1] >= ROCKY) & (world.clearance(centres) > 4.0)
        out = np.zeros(len(centres), int)
        out[top] = 2
        out[steep] = 1
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 1:
            return rock_uv(p, n, 12.0)
        if slot == 2:
            return p[0] / 14.0, p[2] / 14.0
        return p[0] / 9.0, p[2] / 9.0

    def mountain_ridge(self, angle: float, ridge: float) -> float:
        """Flat-topped like the mesas, in steps of 22 m with short steep slopes between them."""
        step = 22.0
        k = ridge / step
        return step * (np.floor(k) + smooth((k - np.floor(k) - 0.75) / 0.25))

    def decorate(self, ctx) -> None:
        dusty_props.place_all(ctx, HOODOOS)


TRACK = DustyGulch()
