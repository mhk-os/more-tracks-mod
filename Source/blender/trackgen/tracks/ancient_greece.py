# myoo-ignore: comments-in-file-header
"""Ancient Greece: Athens in its golden age, a lap round and over the Acropolis.

The main loop runs counter-clockwise seen from above, the rock in the south of the map and the town north of it. The
grid stands on the flagstones of the Agora heading west, open to the market square on both sides, and the road runs
under the double colonnade of the Stoa of Attalos past the Temple of Hephaestus on its knoll. It turns south into the
lanes of the Plaka, dodges kiln carts in the potters' yard and at the south-west foot of the rock drives in
through the arched facade of the Odeon of Herodes Atticus, across its orchestra (open ground) and out through a
passage cut through the marble seating. A ladder of hairpins climbs the west face of the Acropolis between limestone
cliffs to the Propylaea, the gateway onto the summit. The road crosses the plateau between the Erechtheion with its
Caryatid porch and the Parthenon, past the bronze Athena Promachos, and goes down the north-east slope, jumping the
excavation trench where the city wall lies broken. It runs through the vineyards on a dirt road (the olive grove route
cuts across on limestone between the old trees), chases boost pads around the Panathenaic Stadium's marble horseshoe and
comes back west between the giant Corinthian columns of the Temple of Olympian Zeus and under Hadrian's Arch to the
Agora. The sea with its triremes lies to the south, Lycabettus and Hymettus rise to the north-east and east.
"""

import numpy as np

from ..spline import Spline
from ..track import JumpSpec, RoadSpec, Track, WaterSpec, rock_uv, smooth
from . import ancient_greece_props

SEA_LEVEL = -0.6
COAST_Z = -420.0  # where the land starts falling towards the sea
TOP = 36.0  # height of the Acropolis plateau
# The plateau as capsules (ax, az, bx, bz, radius), its cliffs falling all round.
PLATEAU = ((-120.0, 0.0, 130.0, 6.0, 84.0),)
KNOLL = (-330.0, 236.0, 46.0, 12.0)  # the knoll (Kolonos Agoraios) of the Temple of Hephaestus, as x, z, top radius, height
ODEON = (-470.0, -290.0)  # centre of the Odeon's orchestra, its stage building to the west
STADIUM = (270.0, 600.0)  # centre of the stadium's curved end (sphendone), its open end to the south
TRENCH = [(392.0, 0.0, 150.0), (398.0, 0.0, 200.0), (394.0, 0.0, 250.0), (400.0, 0.0, 300.0)]
JUMP_AT = (396.0, 222.0)
GROUND_Y = 3.0  # the town's ground

# Main loop as (x, z, road height, half width), counter-clockwise from the east end of the Agora.
LAYOUT = (
    # The Agora, heading west, and under the Stoa of Attalos.
    (-20, 338, 3.0, 7.5),
    (-90, 332, 3.0, 7.5),
    (-160, 330, 3.0, 7.5),
    (-230, 332, 3.0, 7.5),
    (-300, 334, 3.0, 7.0),
    (-370, 333, 3.0, 7.0),
    (-430, 326, 3.0, 6.8),
    # The lanes of the Plaka, south down the west of the town.
    (-485, 305, 3.1, 6.0),
    (-525, 262, 3.2, 6.0),
    (-555, 216, 3.3, 6.0),
    (-565, 166, 3.3, 7.0),
    # Level cobbled yard between the workshops. Carts cross from alternate sides.
    (-565, 120, 3.3, 9.0),
    (-565, 60, 3.3, 9.0),
    (-565, 0, 3.3, 9.0),
    (-565, -60, 3.3, 9.0),
    (-565, -110, 3.3, 8.0),
    (-587, -150, 3.1, 6.2),
    (-605, -195, 3.0, 6.2),
    (-598, -250, 3.0, 6.5),
    # Into the Odeon through its facade, across the orchestra and out through the seating.
    (-575, -284, 3.0, 7.0),
    (-540, -291, 3.0, 7.0),
    (-500, -290, 3.0, 7.0),
    (-470, -282, 3.0, 7.0),
    (-446, -262, 3.0, 7.0),
    (-428, -236, 3.0, 7.0),
    (-412, -206, 3.4, 7.0),
    # The hairpins up the west face of the Acropolis.
    (-398, -168, 4.0, 7.0),
    (-393, -100, 5.6, 7.0),
    (-394, -20, 7.8, 7.0),
    (-391, 50, 10.4, 7.0),
    (-389.1, 100.9, 12.0, 7.5),
    (-375, 117.7, 12.6, 7.5),
    (-359, 122, 13.0, 7.5),
    (-343, 117.7, 13.4, 7.5),
    (-328.9, 100.9, 14.0, 7.5),
    (-327, 40, 16.0, 7.0),
    (-328, -30, 18.8, 7.0),
    (-326, -90, 21.6, 7.0),
    (-324.2, -122.3, 22.4, 7.5),
    (-311, -138, 22.9, 7.5),
    (-296, -142, 23.3, 7.5),
    (-281, -138, 23.7, 7.5),
    (-267.8, -122.3, 24.2, 7.5),
    (-262, -62, 27.2, 7.0),
    (-252, -24, 30.2, 7.0),
    (-228, -3, 33.0, 7.0),
    # Through the Propylaea onto the summit, between the Erechtheion and the Parthenon.
    (-196, 4, 35.4, 7.0),
    (-160, 9, 36.0, 7.0),
    (-110, 17, TOP, 7.0),
    (-50, 24, TOP, 7.0),
    (15, 25, TOP, 7.0),
    (78, 24, TOP, 7.0),
    (122, 34, TOP, 7.0),
    (150, 60, 35.6, 7.0),
    # Down the north-east slope and over the trench in the broken city wall.
    (168, 96, 33.0, 7.0),
    (186, 132, 28.6, 7.0),
    (212, 166, 22.6, 7.0),
    (248, 194, 16.0, 7.0),
    (292, 212, 10.0, 7.0),
    (338, 220, 6.0, 7.0),
    (372, 222, 5.0, 7.0),
    (420, 224, 5.0, 7.0),
    (462, 230, 5.0, 7.0),
    # Through the vineyards on a dirt road.
    (515, 246, 5.0, 7.0),
    (575, 226, 5.0, 7.0),
    (642, 246, 5.0, 7.0),
    (692, 300, 5.0, 7.0),
    (700, 370, 5.0, 7.0),
    (660, 424, 4.8, 7.0),
    (590, 446, 4.6, 7.0),
    (520, 440, 4.4, 7.0),
    (458, 432, 4.2, 7.0),
    (400, 428, 4.0, 7.0),
    # Round inside the Panathenaic Stadium.
    (342, 426, 4.0, 7.0),
    (302, 448, 4.0, 7.0),
    (296, 490, 4.0, 7.0),
    (296, 545, 4.0, 7.0),
    (296, 600, 4.0, 7.0),
    (288.4, 618.4, 4.0, 7.0),
    (270, 626, 4.0, 7.0),
    (251.6, 618.4, 4.0, 7.0),
    (244, 600, 4.0, 7.0),
    (244, 545, 4.0, 7.0),
    (244, 490, 4.0, 7.0),
    (238, 448, 4.0, 7.0),
    # Between the columns of the Temple of Olympian Zeus and under Hadrian's Arch, back to the Agora.
    (205, 418, 3.8, 7.5),
    (150, 400, 3.6, 7.5),
    (90, 388, 3.4, 7.5),
    (40, 372, 3.2, 7.5),
    (10, 356, 3.0, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
ROAD_SPLINE = Spline(MAIN, True)
# One sweep inside the vineyard bend. Its first and last chords follow the main road in both directions.
GROVE = [
    (493, 5.0, 241.5),
    (516.8, 5.0, 250.3),
    (537.6, 5.0, 265),
    (553.8, 4.95, 284.5),
    (564.4, 4.9, 307.6),
    (568.7, 4.8, 332.6),
    (566.4, 4.7, 357.9),
    (557.6, 4.6, 381.7),
    (542.9, 4.5, 402.5),
    (523.4, 4.4, 418.7),
    (500.3, 4.3, 429.3),
    (475.3, 4.25, 433.6),
    (450, 4.17, 431.3),
]

# Zone ends along the main road.
STOA = ((-246.0, 332.0), (-400.0, 331.0))
ODEON_ARCH = (-516.0, -291.0)
PASSAGE = ((-430.0, -240.0), (-410.0, -203.0))
PROPYLAEA = ((-204.0, 3.0), (-172.0, 7.0))
SUMMIT_END = (150.0, 60.0)
DESCENT_END = (372.0, 222.0)
VINES = ((462.0, 230.0), (342.0, 426.0))
STADIUM_ZONE = ((342.0, 426.0), (238.0, 448.0))
ARCH = ((24.0, 365.0), (4.0, 352.0))
AGORA = ((-20.0, 338.0), (-246.0, 332.0))


def _segment_distance(xz: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    ab = b - a
    t = np.clip(((xz - a) @ ab) / max(float(ab @ ab), 1e-9), 0.0, 1.0)
    return np.linalg.norm(xz - (a + t[:, None] * ab), axis=1)


def plateau_out(xz: np.ndarray) -> np.ndarray:
    """Distance outside the edge of the Acropolis plateau (negative on it), the edge wavering a little."""
    x, z = xz[:, 0], xz[:, 1]
    u = np.full(len(xz), np.inf)
    for ax, az, bx, bz, r in PLATEAU:
        u = np.minimum(u, _segment_distance(xz, np.array([ax, az]), np.array([bx, bz])) - r)
    return u + 3.0 * np.sin(x / 13.0 + z / 17.0) * np.cos(z / 11.0 - x / 19.0)


def acropolis(xz: np.ndarray) -> np.ndarray:
    """Height of the Acropolis rock: the flat plateau, a band of limestone cliffs round it and the long slopes below,
    reaching furthest to the west, where the ladder of hairpins climbs them."""
    x = xz[:, 0]
    u = plateau_out(xz)
    reach = 120.0 + 130.0 * smooth((-x - 150.0) / 120.0)
    fall = 0.32 * smooth(u / 14.0) + 0.68 * smooth((u - 10.0) / reach)
    return GROUND_Y + (TOP + 0.4 - GROUND_Y) * (1.0 - fall)


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance beyond the playable land to the north, east and west, where the ground rises into the hills."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 12.0 * np.sin(x / 41.0 + 0.3) + 9.0 * np.sin(z / 33.0 - 0.7)
    ex = np.maximum(np.abs(x - 10.0) - 715.0 - wave, 0)
    ez = np.maximum(z - 735.0 - wave, 0)
    return np.hypot(ex, ez)


def coast(xz: np.ndarray) -> np.ndarray:
    """How far seaward of the shore line points lie (negative inland)."""
    x = xz[:, 0]
    return COAST_Z + 9.0 * np.sin(x / 61.0 + 0.8) + 5.0 * np.sin(x / 23.0) - xz[:, 1]


class AncientGreece(Track):
    name = "ancient_greece"
    title = "Ancient Greece"
    prefix = "AG"
    terrain_min = (-770.0, -476.0)
    terrain_size = (1540.0, 1260.0)
    cell = 7.0
    centre = (0.0, 140.0)
    sky_radius = 1400.0
    road_blend = 16.0
    roads = (
        RoadSpec("Main", MAIN, 7.0, 4.0, zone="city", widths=WIDTHS),
        RoadSpec("Grove", GROVE, 6.5, 1.6, zone="olives", route="Route 1 (olive grove)"),
    )
    finish_at = (-120.0, 331.0)
    zones = (
        ("Main", AGORA[0], AGORA[1], "agora"),
        ("Main", STOA[0], STOA[1], "stoa"),
        ("Main", STOA[1], (-598.0, -250.0), "plaka"),
        ("Main", (-598.0, -250.0), ODEON_ARCH, "city"),
        ("Main", ODEON_ARCH, PASSAGE[0], "odeon"),
        ("Main", PASSAGE[0], PASSAGE[1], "passage"),
        ("Main", PASSAGE[1], PROPYLAEA[0], "climb"),
        ("Main", PROPYLAEA[0], PROPYLAEA[1], "propylaea"),
        ("Main", PROPYLAEA[1], SUMMIT_END, "summit"),
        ("Main", SUMMIT_END, DESCENT_END, "descent"),
        ("Main", DESCENT_END, VINES[0], "trench"),
        ("Main", VINES[0], VINES[1], "vines"),
        # The pale path starts behind the press walls. The turn-offs lie flush in the vineyard turf.
        ("Grove", (493, 241.5), (564.4, 307.6), "headland"),
        ("Grove", (557.6, 381.7), (450, 431.3), "headland"),
        ("Main", STADIUM_ZONE[0], STADIUM_ZONE[1], "stadium"),
        ("Main", STADIUM_ZONE[1], ARCH[0], "zeus"),
        ("Main", ARCH[0], ARCH[1], "arch"),
    )
    # The excavators' plank ramps over the trench, on timber trestles.
    jumps = (JumpSpec("Main", JUMP_AT, gap=7.5, lip=1.3, ramp=12.0, drop=4.0),)
    deck_zones = ("bridge", "ramp")
    surfaces = {
        "city": "Flagstones",
        "agora": "Flagstones",
        "stoa": "Flagstones",
        "plaka": "Cobble",
        "odeon": "MarbleFloor",
        "passage": "MarbleFloor",
        "climb": "Path",
        "propylaea": "MarbleFloor",
        "summit": "MarbleFloor",
        "descent": "Path",
        "trench": "Path",
        "ramp": "Planks",
        "bridge_deck": "Planks",
        "bridge_walk": "Planks",
        "vines": "Dirt",
        "olives": "Path",
        "headland": "Meadow",
        "stadium": "StadiumSand",
        "zeus": "Flagstones",
        "arch": "Flagstones",
        "bridge": "Flagstones",
    }
    surface_tiles = {"Flagstones": 7.0, "Cobble": 2.6, "MarbleFloor": 6.0, "Dirt": 6.0, "Planks": 3.0}
    surface_across = {"Path": 16.0, "StadiumSand": 14.0}
    surface_physics = {"Dirt": "Dirt", "StadiumSand": "Dirt", "Meadow": "Dirt"}
    runoff_physics = "Grass"
    dust_colours = {"Dirt": (0.72, 0.5, 0.32, 1.0), "Grass": (0.66, 0.56, 0.36, 0.8)}
    fade_surfaces = ("Flagstones", "MarbleFloor", "Cobble", "Path", "StadiumSand", "Dirt")
    soft_edges = ("Path", "Dirt")
    barrier_styles = {
        "city": "wall",
        "agora": "none",
        "stoa": "none",
        "plaka": "wall",
        "odeon": "none",
        "passage": "none",
        "climb": "rockwall",
        "propylaea": "none",
        "summit": "wall",
        "descent": "rockwall",
        "trench": "rockwall",
        "stadium": "wall",
        "zeus": "hedge",
        "arch": "none",
        "ramp": "woodrail",
        "bridge": "wall",
        "country": "wall",
    }
    runoff_zones = {
        "bridge": 0.9,
        "agora": 3.0,
        "stoa": 1.0,
        "plaka": 1.6,
        "odeon": 2.0,
        "passage": 1.0,
        "propylaea": 1.0,
        "summit": 2.5,
        "stadium": 2.0,
        "arch": 1.0,
        "zeus": 3.0,
        "vines": 3.0,
    }
    # The open stretches overlap behind the press. Keep the outside of the bend below the eastern hillside.
    open_zones = {"agora": 52.0, "odeon": 80.0, "vines": 52.0, "olives": 89.0, "headland": 72.0}
    flush_zones = ("headland",)
    curb_zones = ()
    shoulder_zones = ()
    runoff_surfaces = {
        "agora": "Plaza",
        "stoa": "Plaza",
        "plaka": "Plaza",
        "odeon": "Plaza",
        "passage": "Plaza",
        "propylaea": "Plaza",
        "summit": "Plaza",
        "olives": "GrovePath",
        "vines": "Meadow",
        "stadium": "StadiumSand",
        "zeus": "Plaza",
        "arch": "Plaza",
        "city": "Plaza",
    }
    # A strip on the edge of a street and the matching square beyond it have the same grip.
    runoff_zone_physics = {zone: "Road" if material == "Plaza" else "Dirt"
                           for zone, material in runoff_surfaces.items()}
    tinted_surfaces = ("Flagstones", "Path", "Dirt", "StadiumSand")
    bridge_piers = "wood"
    gantry_post = "MarbleBlock"
    waters = (WaterSpec("Trench", TRENCH, 7.0, 6.0, 0.6, 3.3, material=""),)
    sea = {"level": SEA_LEVEL, "material": "Sea"}
    ground_materials = ("Ground", "Limestone", "Plaza", "Meadow")
    ground_tiles = {"Ground": 10.0, "Limestone": 9.0, "Plaza": 7.0, "Meadow": 10.0}
    ground_fades = ("Plaza", "Meadow", "Ground")
    ground_physics = {"Plaza": "Road", "Meadow": "Dirt"}
    runoff_material = "Ground"
    # The ring's own forest and houses are left out, as on the ring under the sea they would stand in the water. The
    # olive groves and houses on the hills at the edge of the terrain take their place (decorate).
    mountains = {
        "peak": (70, 150),
        "hills": (16, 36),
        "snow": 10000,
        "foot": "Ground",
        "rock": "Limestone",
        "snow_mat": "Meadow",
    }
    unity = {
        "sky": "ag_sky",
        "sun": [50, 210, 0],
        "sunColor": [1.0, 0.95, 0.84],
        "sunIntensity": 1.4,
        "fill": [30, 30, 0],
        "fillColor": [0.74, 0.84, 1.0],
        "fillIntensity": 0.21,
        "ambientSky": [0.66, 0.76, 0.92],
        "ambientEquator": [0.76, 0.72, 0.62],
        "ambientGround": [0.5, 0.44, 0.34],
        "fog": [0.86, 0.88, 0.9],
        "fogDensity": 0.0007,
        "killHeight": -3.0,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """The flat town round the Acropolis rock, the knoll of the Temple of Hephaestus, gentle hills in the north-east
        under the vineyards and round the stadium, rising into the hills at the edge, and the shore falling to the sea in
        the south."""
        x, z = xz[:, 0], xz[:, 1]
        h = GROUND_Y + 0.45 * np.sin(x / 57.0 + 0.3) * np.cos(z / 49.0 - 0.4) + 0.2 * np.sin(x / 17.0 + z / 23.0)
        # Low hills in the north-east, under the vineyards and either side of the stadium.
        h += 4.0 * smooth((x - 380.0) / 260.0) * smooth((z - 120.0) / 200.0) * (0.6 + 0.4 * np.sin(x / 71.0 + z / 53.0))
        side = np.abs(x - STADIUM[0]) - 130.0
        h += 14.0 * smooth(side / 60.0) * smooth((z - 480.0) / 120.0) * smooth((560.0 - x) / 80.0)
        h += 12.0 * smooth((z - STADIUM[1] - 90.0) / 50.0) * smooth((140.0 - np.abs(x - STADIUM[0])) / 60.0)
        h = np.maximum(h, acropolis(xz))
        kx, kz, kr, kh = KNOLL
        h = np.maximum(h, GROUND_Y + kh * smooth((kr + 34.0 - np.hypot(x - kx, z - kz)) / 34.0))
        r = rim(xz)
        crags = 4.0 * np.sin(x / 13.0 + z / 11.0) * np.cos(x / 7.0 - z / 9.0)
        h += smooth(r / 90.0) * (30.0 + 8.0 * (np.sin(x / 47.0) + np.cos(z / 39.0)) + crags) + np.maximum(r - 60.0, 0) * 0.3
        s = coast(xz)
        return np.where(s > 0, h - (h - SEA_LEVEL + 2.5) * smooth(s / 40.0), h)

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Sun-baked ground in soft lighter and warmer patches."""
        x, z = xz[:, 0], xz[:, 1]
        n = (
            np.sin(x / 37.0 + 0.4) * np.cos(z / 29.0 - 0.6)
            + 0.6 * np.sin(x / 13.0 - z / 17.0 + 1.9)
            + 0.3 * np.sin(x / 5.9 + z / 6.7)
        ) / 1.9
        b = 0.93 + 0.06 * n
        return np.clip(np.stack([b * 1.0, b * 0.98, b * 0.93], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """Paving in the town's squares, along its streets and on the summit, limestone on the cliffs and steep slopes,
        green meadow under the olive grove and the vineyards, dry ground elsewhere."""
        out = np.zeros(len(centres), int)
        x, z = centres[:, 0], centres[:, 1]
        main = world.main
        d, dist = main.spline.nearest(centres)
        zone = main.zone(d)
        paved = np.isin(zone, ("agora", "stoa", "plaka", "odeon", "passage", "zeus", "arch", "city", "stadium"))
        # Continue paving beyond the drivable square, including the grid in either direction.
        reach = np.maximum(40.0, main.bound_at(d) + self.cell)
        out[paved & (dist < reach)] = 2
        out[np.isin(zone, ("summit", "propylaea")) & (plateau_out(centres) < -4.0)] = 2
        kx, kz, kr, _ = KNOLL
        out[np.hypot(x - kx, z - kz) < kr - 4.0] = 2
        ox, oz = ODEON
        out[(np.hypot(x - ox, z - oz) < 60.0) | ((np.abs(z - oz) < 60.0) & (x > ox - 70.0) & (x < ox))] = 2
        sx, sz = STADIUM
        out[(np.abs(x - sx) < 44.0) & (z > 440.0) & (z < sz)] = 2
        grove = (x > 430.0) & (x < 745.0) & (z > 180.0) & (z < 480.0) & (heights < 14.0)
        out[grove & (out == 0)] = 3
        steep = normals[:, 1] < 0.82
        cliff = (plateau_out(centres) > -2.0) & (plateau_out(centres) < 22.0)
        out[(steep | (cliff & (normals[:, 1] < 0.94))) & (rim(centres) < 1.0) & (coast(centres) < -10.0)] = 1
        out[(rim(centres) > 30.0) & (normals[:, 1] < 0.9)] = 1
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 1:
            return rock_uv(p, n, 9.0)
        size = (10.0, 9.0, 7.0, 10.0)[slot]
        return p[0] / size, p[2] / size

    def mountain_ridge(self, angle: float, ridge: float) -> float:
        """Lycabettus as a steep cone in the north-east, Hymettus as a long ridge in the east, Parnitha far in the
        north, and under the sea towards the south."""

        def near(centre: float, width: float) -> float:
            da = abs((angle - np.radians(centre) + np.pi) % (2 * np.pi) - np.pi)
            return float(smooth(1.0 - da / np.radians(width)))

        lycabettus = 175.0 * near(32.0, 14.0) ** 1.1
        hymettus = 170.0 * near(100.0, 46.0) ** 0.7
        land = self.backdrop_hills(angle)
        return max(ridge * 0.8, lycabettus, hymettus) * land - 14.0 * (1 - land)

    def backdrop_hills(self, angle: float) -> float:
        """Land all round but out to sea from south-east to south-west."""
        from_south = abs(angle % (2 * np.pi) - np.pi)
        return float(smooth((np.degrees(from_south) - 50.0) / 40.0))

    def decorate(self, ctx) -> None:
        ancient_greece_props.place_all(
            ctx,
            ancient_greece_props.Sites(
                knoll=KNOLL,
                odeon=ODEON,
                odeon_arch=ODEON_ARCH,
                stadium=STADIUM,
                jump_at=JUMP_AT,
                sea_level=SEA_LEVEL,
                plateau_out=plateau_out,
            ),
        )


TRACK = AncientGreece()
