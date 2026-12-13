# myoo-ignore: comments-in-file-header
"""North Pole: Santa's village, the toy factory and the frozen sea, in snow all the way round.

The main loop runs clockwise seen from above. The grid stands on the cobbled main street of Santa's village in the
south-west, heading east, between gingerbread houses, Santa's cottage and the big Christmas tree. The road leaves the
village past the reindeer stables and their paddock and runs into the toy factory, a long red-brick hall, through the
door in its west end. Inside, the main aisle winds over the wooden floor between workbenches, giant gears and
candy-cane pillars, while the conveyor belt route (Route 1) runs straight along the north wall under the gift-wrapping
stompers, the belt pushing the karts on. Out of the east door both turn north onto the sleigh runway, which ends in a
jump over an ice crevasse. The polar beacon overlooks open ice, with another channel hidden among the floes past the
igloos. Beyond the floes the road winds through the candy canes, widens for the post sleighs
coming the other way and doubles back through the ice tunnel to the village.

The belts push one way, so the track runs forward only.
"""
import numpy as np

from ..spline import Spline
from ..track import CoverSpec, JumpSpec, RoadSpec, Track, WaterSpec, road_field, rock_uv, smooth
from . import north_pole_factory, north_pole_props
from .north_pole_land import BELT_Z, GROUND, HALL, JUMP_TOP, SEA_ICE, in_hall, shore

# Main loop as (x, z, road height, half width), clockwise from the west end of the village street.
LAYOUT = (
    # The village main street, heading east.
    (-440, -404, GROUND, 7.5), (-370, -406, GROUND, 7.5), (-300, -402, GROUND, 7.5), (-230, -406, GROUND, 7.5),
    (-160, -398, GROUND, 7.5),
    # Past the reindeer stables and the paddock, bending north-east.
    (-100, -384, GROUND, 7.0), (-52, -356, GROUND, 7.0), (-26, -316, GROUND, 7.0),
    # Into the toy factory through its west door, and along the winding aisle inside.
    (0, -276, GROUND, 7.0), (36, -252, GROUND, 7.5), (90, -244, GROUND, 7.5), (150, -254, GROUND, 7.5),
    (215, -234, GROUND, 7.5), (280, -254, GROUND, 7.5), (340, -240, GROUND, 7.5), (396, -244, GROUND, 7.5),
    # Out of the east door and round to the north.
    (444, -232, GROUND, 7.5), (480, -200, 2.2, 7.5), (496, -150, 2.6, 7.5),
    # The sleigh runway, climbing to the crevasse jump.
    (500, -90, 3.4, 8.0), (500, -20, 4.6, 8.0), (500, 50, 5.8, 8.0), (500, 96, JUMP_TOP, 8.0),
    (500, 150, JUMP_TOP, 8.0), (494, 200, 4.6, 7.5),
    # Down onto the frozen sea, and west across the open ice.
    (466, 250, 2.0, 7.5), (414, 284, SEA_ICE, 7.5), (330, 304, SEA_ICE, 7.5), (240, 282, SEA_ICE, 7.5),
    (140, 310, SEA_ICE, 7.5), (40, 284, SEA_ICE, 7.5), (-60, 312, SEA_ICE, 7.5), (-160, 290, SEA_ICE, 7.5),
    (-246, 300, SEA_ICE, 7.5),
    # Ashore in the west and into the candy-cane forest, winding south and east.
    (-318, 268, 1.6, 7.0), (-350, 206, 2.6, 7.0), (-326, 140, 3.4, 7.0), (-262, 100, 4.0, 8.0), (-180, 116, 4.4, 9.5),
    (-100, 84, 4.6, 9.5), (-20, 106, 4.4, 9.5), (60, 74, 4.0, 9.5), (128, 40, 3.6, 8.0),
    # The hairpin, and back west.
    (164, -14, 3.4, 7.5), (140, -70, 3.2, 7.5), (80, -96, 3.0, 7.0), (0, -86, 3.0, 7.0), (-80, -110, 3.0, 7.0),
    (-160, -96, 3.0, 7.0), (-236, -120, 3.0, 7.0),
    # Through the ice ridge in the ice tunnel, and down to the village.
    (-300, -142, 3.0, 7.0), (-360, -176, 3.0, 7.0), (-410, -224, 3.0, 7.0), (-446, -284, 2.8, 7.0),
    (-470, -340, 2.4, 7.5), (-466, -388, 2.1, 7.5),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
ROAD_SPLINE = Spline(MAIN, True)

# The conveyor belt route leaves the main road before the factory, runs straight along the hall's north side and comes
# back onto the main road on the way to the runway.
BELT_ROUTE = [(-22, GROUND, -306), (-8, GROUND, -270), (20, GROUND, -224), (56, GROUND, -196), (100, GROUND, BELT_Z),
              (170, GROUND, BELT_Z), (240, GROUND, BELT_Z), (310, GROUND, BELT_Z), (380, GROUND, BELT_Z),
              (428, GROUND, -184), (466, GROUND, -160), (486, GROUND, -120), (497, GROUND, -84)]
# Around the floes on the seaward side. Both channels are on the same continuous ice sheet.
CHANNEL = [(x, SEA_ICE, z) for x, z in ((330, 304), (286, 315), (235, 345), (159, 360), (67, 344),
                                       (0, 354), (-61, 348), (-121, 303), (-160, 290))]
VILLAGE = ((-470.0, -340.0), (-100.0, -384.0))
STABLES = ((-100.0, -384.0), (0.0, -276.0))
FACTORY = ((HALL[0], -246.0), (HALL[2], -244.0))
BELT = ((HALL[0], BELT_Z), (HALL[2], BELT_Z))
# The runway goes on past the crevasse through the bend down to the sea, so the computer drivers, which brake before
# a jump for the first bend after it, plan that bend on the runway's grip.
RUNWAY = ((496.0, -150.0), (486.0, 222.0))
LANDFALL = (461.0, 255.0)
SEA = ((414.0, 284.0), (-246.0, 300.0))
FOREST = ((-350.0, 206.0), (-160.0, -96.0))
DISPATCH = ((-262.0, 100.0), (128.0, 40.0))
TUNNEL = ((-236.0, -120.0), (-446.0, -284.0))
CREVASSE = [(380, 0, 112), (440, 0, 120), (500, 0, 116), (560, 0, 122), (620, 0, 114)]
JUMP_AT = (500.0, 118.0)
TUNNEL_LINE = Spline([(x, 0.0, z) for x, z in ((-236, -120), (-300, -142), (-360, -176), (-410, -224), (-446, -284))], False)
COMMON_LINE = Spline([(-470, 2.4, -340), (-466, 2.1, -388), *MAIN[:6]], False)
_POST_ENDS = [next(k for k, point in enumerate(LAYOUT) if point[:2] == end) for end in DISPATCH]
POST_LINE = Spline(MAIN[_POST_ENDS[0]:_POST_ENDS[1] + 1], False)
# Summits of the ice ridge the tunnel bores through as (x, z, height above the road field, radius).
RIDGE = ((-262.0, -138.0, 30.0, 45.0), (-320.0, -165.0, 44.0, 60.0), (-385.0, -205.0, 52.0, 75.0),
         (-440.0, -262.0, 38.0, 55.0), (-470.0, -150.0, 42.0, 80.0), (-330.0, -250.0, 30.0, 60.0),
         (-540.0, -240.0, 34.0, 70.0))
CREVASSE_LINE = Spline(CREVASSE, False)
# Holes in the sea ice beside the road, each inside one terrain tile.
ICE_HOLES = ((356, 329, 7), (331, 271, 9), (220, 316, 11), (158, 278, 7), (130, 262, 8), (123, 396, 7),
             (45, 316, 10), (35, 377, 9), (-119, 366, 7), (-127, 266, 8), (-150, 330, 7), (-223, 268, 8))


def rim(xz: np.ndarray) -> np.ndarray:
    """Distance outside the land of the track (wavy in plan), 0 inside it and over the frozen sea in the north."""
    x, z = xz[:, 0], xz[:, 1]
    wave = 12.0 * np.sin(x / 41.0 + 0.4) + 9.0 * np.sin(z / 33.0 - 0.9)
    ex = np.maximum(np.abs(x) - 548.0 - wave, 0) * smooth((250.0 - z) / 60.0)
    ez = np.maximum(-490.0 - wave - z, 0)
    return np.hypot(ex, ez)


def ridge(xz: np.ndarray) -> np.ndarray:
    """Height of the ice ridge above the land, highest over the tunnel."""
    x, z = xz[:, 0], xz[:, 1]
    out = np.zeros(len(xz))
    for px, pz, ph, pr in RIDGE:
        d = np.hypot(x - px, z - pz)
        crest = 0.1 * ph * np.sin(np.arctan2(z - pz, x - px) * 3.0 + px / 40.0)
        out = np.maximum(out, (ph + crest) * np.exp(-(d / pr) ** 1.7))
    return out + 4.0 * np.sin(x / 13.0 + z / 17.0) * np.cos(x / 9.0 - z / 11.0) * smooth(out / 25.0)


class NorthPole(Track):
    name = "north_pole"
    title = "North Pole"
    prefix = "NP"
    terrain_min = (-580.0, -520.0)
    terrain_size = (1200.0, 996.0)
    centre = (0.0, -40.0)
    sky_radius = 1300.0
    road_blend = 16.0
    roads = (RoadSpec("Main", MAIN, 6.5, 4.0, widths=WIDTHS),
             RoadSpec("Belt", BELT_ROUTE, 7.0, 1.0, zone="beltway", route="Route 1 (conveyor belt)"),
             RoadSpec("Channel", CHANNEL, 6.5, 0.0, zone="channel", route="Route 2 (lantern channel)"))
    finish_at = (-300.0, -402.0)
    zones = (("Main", *VILLAGE, "village"),
             ("Main", *STABLES, "stables"),
             ("Main", *FACTORY, "factory"),
             ("Main", *RUNWAY, "runway"),
             ("Main", RUNWAY[1], LANDFALL, "landing"),
             ("Main", LANDFALL, SEA[0], "shore"),
             ("Main", *SEA, "sea"),
             ("Main", SEA[1], (-345, 224), "shore"),
             ("Main", *FOREST, "forest"),
             ("Main", *DISPATCH, "dispatch"),
             ("Main", *TUNNEL, "tunnel"),
             ("Belt", *BELT, "belt"))
    covers = (CoverSpec("Main", *TUNNEL, "icecave", height=5.6),)
    # Off the end of the sleigh runway over the ice crevasse. The fall zone lies over the crevasse's uneven floor, so the
    # ground under the gap is the fall zone and the computer drivers know it for a jump (TrackGaps) instead of braking
    # at its edge. The runway is packed snow with road grip and speed, and the gap of 7 is one the slowest AI karts clear.
    jumps = (JumpSpec("Main", JUMP_AT, gap=7.0, lip=1.4, ramp=12.0, drop=JUMP_TOP - 1.5),)
    waters = (WaterSpec("Crevasse", CREVASSE, 6.5, 6.0, JUMP_TOP - 8.0, JUMP_TOP - 1.7, material=""),)
    surfaces = {"country": "SnowRoad", "village": "Cobble", "stables": "SnowRoad", "factory": "Floor", "runway": "Runway",
                "landing": "Runway", "shore": "SnowRoad", "sea": "SeaIce", "channel": "SeaIce",
                "forest": "SnowRoad", "dispatch": "PostRoad", "tunnel": "FrostSnow", "beltway": "Snow", "belt": "Belt",
                "bridge": "Runway", "ramp": "Runway", "bridge_deck": "Planks", "bridge_walk": "Planks"}
    surface_tiles = {"Cobble": 2.6, "Floor": 5.0}
    surface_across = {"SnowRoad": 16.0, "PostRoad": 18.0, "FrostSnow": 20.0, "Runway": 14.0, "Belt": 6.0}
    surface_physics = {"SnowRoad": "Snow", "Snow": "Snow", "PostRoad": "Snow", "FrostSnow": "Snow", "SeaIce": "Ice"}
    runoff_physics = "DeepSnow"
    # The hall's floor beside the aisle and the belt is wooden floor like the aisle.
    runoff_zone_physics = {"factory": "Road", "belt": "Road", "village": "Snow", "dispatch": "Snow", "beltway": "Snow"}
    # Keep racing traffic near the seam between the alternating left and right press heads.
    line_widths = {"belt": 5.0}
    ground_physics = {"Snow": "Snow", "SeaIce": "Ice", "HallFloor": "Road"}
    dust_colours = {"Snow": (0.94, 0.96, 1.0, 1.0), "DeepSnow": (0.95, 0.97, 1.0, 1.0)}
    fade_surfaces = ("SnowRoad", "Cobble", "Floor", "Runway")
    soft_edges = ("SnowRoad", "PostRoad", "FrostSnow")
    barrier_styles = {"country": "snowbank", "village": "fence", "stables": "woodrail", "factory": "rail",
                      "beltway": "snowbank", "belt": "rail", "runway": "rail", "forest": "snowbank", "tunnel": "none",
                      "dispatch": "woodrail", "bridge": "rail", "ramp": "rail"}
    runoff_zones = {"bridge": 0.9, "village": 2.5, "stables": 2.5, "factory": 2.0, "beltway": 1.0, "belt": 1.0,
                    "runway": 2.0, "landing": 2.0, "forest": 2.5, "dispatch": 1.5, "tunnel": 1.0, "sea": 0.0}
    # The village common and postal aprons leave room to choose a line around the traffic, not just on the sea.
    # An unmarked snowy sorting yard hides the belt approach instead of drawing a fork in front of the factory.
    # Open the walls on dry ground at both ends. The shoreline, not either route, sets the limit on ice.
    open_zones = {"village": 56.0, "dispatch": 54.0, "beltway": 42.0, "landing": 28.0, "shore": 32.0,
                  "sea": 0.0, "channel": 0.0}
    flush_zones = ("sea", "channel", "beltway")
    ground_holes = ICE_HOLES
    curb_zones = ()
    shoulder_zones = ()
    gutter_zones = ("village",)
    tinted_surfaces = ("Cobble", "SnowRoad", "PostRoad", "Floor")
    bridge_piers = "wood"
    gantry_post = "Rail"
    wade_depth = 0.6
    ground_materials = ("Snow", "SeaIce", "Glacier", "HallFloor", "Rock")
    ground_tiles = {"Snow": 9.0, "SeaIce": 14.0, "Glacier": 10.0, "Rock": 8.0}
    ground_fades = ("Snow",)
    runoff_material = "Snow"
    runoff_surfaces = {"factory": "HallFloor", "belt": "HallFloor"}
    mountains = {"peak": (110, 190), "hills": (24, 46), "snow": 70, "foot": "Snow", "rock": "Rock", "snow_mat": "Snow",
                 "forest": ("PineTree", 0.93, 64, (9, 15), 4000), "houses": ("np_cottage", "np_gingerbread", "np_igloo")}
    unity = {
        "sky": "np_sky", "sun": [24, 210, 0], "sunColor": [1.0, 0.9, 0.82], "sunIntensity": 1.25,
        "fill": [30, 20, 0], "fillColor": [0.7, 0.8, 1.0], "fillIntensity": 0.24,
        "ambientSky": [0.55, 0.65, 0.84], "ambientEquator": [0.5, 0.55, 0.68], "ambientGround": [0.58, 0.63, 0.73],
        "fog": [0.82, 0.86, 0.96], "fogDensity": 0.0008, "killHeight": -6.0,
    }

    def open_ground(self, xz: np.ndarray) -> np.ndarray:
        """Leave one snowy cell beyond the last ice for the feathered shore texture."""
        return -shore(xz) - self.cell

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Snowfields rising and falling with the road, the level floor round the toy factory, the ice ridge over the
        tunnel, the flat frozen sea in the north and snowy mountains at the rim."""
        x, z = xz[:, 0], xz[:, 1]
        h = road_field(ROAD_SPLINE, xz) - 0.4
        dist = ROAD_SPLINE.nearest(xz)[1]
        away = smooth((dist - 14.0) / 50.0)
        h += (1.4 * np.sin(x / 37.0 + 0.6) * np.cos(z / 43.0 - 0.2) + 0.7 * np.sin(x / 15.0 + z / 19.0)) * away
        # The ice ridge stands clear of the roads, except over the tunnel, where the cave's cap takes its height.
        cover = np.maximum(away, smooth((70.0 - TUNNEL_LINE.nearest(xz)[1]) / 40.0))
        h += ridge(xz) * cover
        # Keep the new snow aprons gently graded right out to their reset distance. The tunnel ridge stays intact.
        for line, reach in ((COMMON_LINE, self.open_zones["village"]), (POST_LINE, self.open_zones["dispatch"])):
            along, distance = line.nearest(xz)
            weight = smooth((reach + 16.0 - distance) / 20.0)
            h += (line.point(along)[:, 1] - self.terrain_below_road - h) * weight
        # The yard round the factory lies level.
        x0, z0, x1, z1 = HALL
        yard = smooth((x - x0 + 40.0) / 20.0) * smooth((x1 + 40.0 - x) / 20.0) * smooth((z - z0 + 40.0) / 20.0) * smooth((z1 + 30.0 - z) / 20.0)
        h = h + (GROUND - 0.1 - h) * yard
        # The sea ice lies level, the land coming down to it at the shore.
        s = shore(xz)
        h = SEA_ICE + (h - SEA_ICE) * smooth((-s - self.cell) / 40.0)
        r = rim(xz)
        crags = 6.0 * np.sin(x / 11.0 + z / 13.0) * np.cos(x / 6.0 - z / 8.0)
        return h + smooth(r / 90) * (40 + 12 * (np.sin(x / 43.0) + np.cos(z / 37.0)) + crags) + np.maximum(r - 50, 0) * 0.4

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Snow a little bluer in hollows and on the ridge, the floor of the hall warm and even."""
        x, z = xz[:, 0], xz[:, 1]
        n = np.sin(x / 29.0 + 0.3) * np.cos(z / 23.0 - 0.8) * 0.5 + 0.5
        b = 0.84 + 0.1 * n + 0.04 * np.clip(heights / 60.0, 0, 1)
        out = np.stack([b * 0.96, b * 0.98, b * 1.03], 1)
        out[in_hall(xz, 2.0)] = (0.92, 0.9, 0.88)
        return np.clip(out, 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """The frozen sea in ice, the hall's floor in planks, blue glacier ice on the steep faces of the ridge and the
        crevasse, rock on the other steep slopes towards the rim, snow elsewhere."""
        out = np.zeros(len(centres), int)
        steep = normals[:, 1] < 0.82
        icy = (ridge(centres) > 6.0) | (CREVASSE_LINE.nearest(centres)[1] < 20.0)
        out[steep & ~icy] = 4
        out[(steep & icy) | ((ridge(centres) > 18.0) & (normals[:, 1] < 0.93))] = 2
        out[(shore(centres) > 0) & (heights < SEA_ICE + 0.3)] = 1
        # The floor reaches a little beyond the walls, so the snow fading over its edge stays outside the hall.
        out[in_hall(centres, 5.0)] = 3
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 2:
            return rock_uv(p, n, 10.0)
        if slot == 4:
            return rock_uv(p, n, 8.0)
        if slot == 1:
            return p[0] / 14.0, p[2] / 14.0
        if slot == 3:
            return p[2] / 5.0, p[0] / 5.0
        return p[0] / 9.0, p[2] / 9.0

    def mountain_ridge(self, angle: float, ridge_height: float) -> float:
        """Low ice cliffs over the frozen sea in the north, snowy mountains elsewhere."""
        north = float(smooth((np.degrees(abs((angle + np.pi) % (2 * np.pi) - np.pi)) - 40.0) / 50.0))
        return ridge_height * (0.22 + 0.78 * north)

    def backdrop_hills(self, angle: float) -> float:
        """Foothills with forest all round but over the sea."""
        return float(smooth((np.degrees(abs((angle + np.pi) % (2 * np.pi) - np.pi)) - 45.0) / 40.0))

    def decorate(self, ctx) -> None:
        north_pole_factory.build(ctx, HALL, BELT_Z)
        north_pole_props.place_all(ctx)


TRACK = NorthPole()
