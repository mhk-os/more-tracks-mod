# myoo-ignore: comments-in-file-header
"""Cakelandia. Slide off the birthday cake, race through the bakers' village and under the biscuit cutters.
A wafer jumps the chocolate river. Peppermint hooks lead up round Strawberry Stack to the candles.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec, smooth
from .cakelandia_bakery import bakery, village
from .cakelandia_landscape import birthday, candy_country, chute, directions, layers

# East from the cake stand. Control points are x, z, elevation and road half-width.
LAYOUT = (
    (0, -420, 84, 8), (82, -420, 84, 8), (170, -410, 84, 8), (223, -376, 83, 8),
    (242, -322, 79, 8), (259, -268, 70, 7), (305, -229, 65, 7), (385, -218, 51, 8),
    (463, -208, 46, 8), (532, -176, 34, 8), (560, -120, 30, 9), (560, -63, 30, 9),
    # The main branch winds round the gingerbread house. Keep both approaches to the cut level.
    (560, -10, 30, 8), (579, 35, 30, 8), (645, 91, 30, 8), (660, 130, 30, 8),
    (639, 180, 30, 8), (579, 225, 30, 8), (560, 270, 30, 8), (520, 315, 30, 9),
    (454, 333, 30, 10), (380, 324, 26, 8), (326, 350, 26, 7), (304, 400, 25, 7),
    # Over the river and into the oven. Straight, with room beside the cutters.
    (260, 430, 24, 8), (195, 440, 24, 9), (115, 440, 24, 9), (15, 440, 24, 9),
    (-65, 440, 24, 9), (-143, 440, 24, 9), (-200, 411, 26, 8), (-223, 353, 32, 7),
    (-275, 323, 39, 7), (-348, 339, 43, 7), (-432, 350, 48, 7), (-480, 307, 49, 8),
    # The jump launches south over the second reach. Leave the far wafer flat.
    (-515, 240, 49, 9), (-520, 150, 49, 10), (-520, 50, 49, 11), (-520, -48, 49, 11),
    (-505, -126, 46, 9), (-461, -177, 39, 7), (-418, -218, 38, 7), (-400, -272, 42, 7),
    # Two stacked, opposite-hand climbs, the first on biscuit and the second on icing.
    (-423, -341, 50, 7), (-406, -406, 56, 8), (-360, -449, 60, 8), (-291, -449, 63, 8),
    (-238, -413, 66, 8), (-224, -353, 69, 7), (-222, -277, 72, 7), (-198, -237, 74, 8),
    (-153, -231, 75, 8), (-112, -263, 78, 8), (-104, -343, 81, 8), (-88, -398, 84, 8),
    (-49, -420, 84, 8),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
CUT = [(560, 30, -10), (546, 30, 22), (541, 30, 44), (548, 30, 72), (556, 30, 105),
       (556, 30, 190), (559, 30, 237), (560, 30, 270)]
RIVER = [(236, 0, 558), (226, 0, 432), (223, 0, 350), (167, 0, 262), (50, 0, 253),
         (-43, 0, 191), (-146, 0, 196), (-268, 0, 139), (-410, 0, 60), (-520, 0, 58), (-640, 0, 58)]


class Cakelandia(Track):
    name = "cakelandia"
    prefix = "CK"
    title = "Cakelandia"
    terrain_min = (-714, -588)
    terrain_size = (1512, 1248)
    centre = (42, 36)
    sky_radius = 1490
    road_blend = 24
    line_widths = {"taffy": 8.5, "oven": 6.5}
    roads = (RoadSpec("Main", MAIN, 8, 1.5, widths=tuple(p[3] for p in LAYOUT)),

             RoadSpec("Pantry", CUT, 5.5, 1, zone="flour", route="Route 1 (gingerbread house)"))
    finish_at = (0, -420)
    zones = tuple(("Main", LAYOUT[a][:2], LAYOUT[b][:2], zone) for a, b, zone in (
        (56, 2, "birthday"), (2, 5, "frost"), (5, 8, "steps"), (8, 10, "biscuit"),
        (10, 19, "taffy"), (19, 20, "market"), (20, 25, "biscuit"), (25, 29, "oven"),
        (29, 32, "taffy"), (32, 35, "biscuit"), (35, 40, "wafer"), (40, 43, "chute"),
        (43, 49, "tiers"), (49, 56, "glaze"))) + (
            ("Main", (454, 333), (304, 400), "picnic"),
            ("Pantry", (560, -10), (548, 72), "backstreet"))
    # JumpSpec scales dimensions by size before the whole model is halved. The landing has no reverse lip.
    jumps = (JumpSpec("Main", (-520, 58), gap=9.375, lip=1.6, ramp=9, lip_far=0, drop=15),)
    waters = (WaterSpec("Fudge", RIVER, 23, 12, 4, 12, material="Fudge"),)
    stilt_zones = ("birthday", "frost", "steps", "tiers", "glaze")
    bridge_piers = ""
    surfaces = {"country": "Biscuit", "birthday": "Frost", "frost": "Icing", "steps": "Sponge",
                "biscuit": "Biscuit", "taffy": "Taffy", "market": "Taffy", "flour": "Flour", "oven": "Biscuit",
                "picnic": "Biscuit", "backstreet": "Taffy",
                "bridge": "Wafer", "ramp": "Wafer", "bridge_walk": "Cream", "bridge_deck": "Crumb",
                "wafer": "Wafer", "chute": "Taffy", "tiers": "Biscuit", "glaze": "Icing"}
    surface_tiles = {"Biscuit": 5, "Sponge": 6, "Taffy": 9, "Wafer": 10}
    surface_across = {"Flour": 6, "Frost": 14, "Icing": 14}
    surface_physics = {"Icing": "Snow", "Sponge": "Dirt", "Flour": "Wood"}
    runoff_physics = "DeepSand"
    runoff_zone_physics = {"market": "Road", "picnic": "Road", "oven": "Road", "taffy": "Road",
                           "backstreet": "Road", "flour": "Wood"}
    runoff_material = "Cream"
    ground_physics = {"Cream": "Road"}
    open_zones = {"market": 40, "picnic": 44}
    curb_zones = ()
    shoulder_zones = ()
    fade_surfaces = ("Flour", "Taffy", "Biscuit", "Wafer")
    soft_edges = ("Biscuit", "Taffy")
    barrier_styles = {"country": "wall", "frost": "hedge", "steps": "woodrail", "biscuit": "woodrail",
                      "taffy": "hedge", "backstreet": "hedge", "flour": "rail", "oven": "rail", "bridge": "wall", "wafer": "wall",
                      "chute": "woodrail", "tiers": "hedge", "glaze": "wall"}
    gantry_post = "Stripe"
    dust_colours = {"Snow": (1, 0.64, 0.8, 0.69), "Dirt": (1, 0.72, 0.31, 0.88),
                    "DeepSand": (1, 0.89, 0.67, 0.85)}
    ground_materials = ("Cream", "Crumb", "Ganache")
    ground_tiles = {"Cream": 12, "Crumb": 10, "Ganache": 20}
    ground_fades = ("Cream", "Crumb")
    mountains = {"peak": (126, 214), "hills": (36, 68), "snow": 101,
                 "foot": "Crumb", "rock": "Ganache", "snow_mat": "Cream"}
    unity = {
        "sky": "ck_sky", "sun": [39, 142, 0], "sunColor": [1, 0.89, 0.78], "sunIntensity": 1.4,
        "fill": [28, -45, 0], "fillColor": [0.82, 0.84, 1], "fillIntensity": 0.24,
        "ambientSky": [0.61, 0.72, 0.91], "ambientEquator": [0.68, 0.54, 0.65], "ambientGround": [0.52, 0.4, 0.5],
        "fog": [0.99, 0.74, 0.75], "fogDensity": 0.00115, "killHeight": -8,
    }

    def natural(self, xz):
        x, z = xz.T
        h = 25 + 4 * np.sin(x / 68) * np.cos(z / 42) + 2.8 * np.cos((x - z) / 27)
        for px, pz, radius, height in ((66, -97, 105, 50), (-341, 490, 73, 68), (452, -394, 89, 73),
                                      (-578, -381, 103, 53), (425, 123, 66, 38), (31, 87, 66, 53)):
            h += height * np.exp(-((x - px) ** 2 + (z - pz) ** 2) / radius ** 2)
        # The cream continues down the gentle step from the stalls to the river bend.
        plaza = np.minimum(np.hypot(x - 490, z - 326), np.hypot(x - 364, z - 348))
        shelf = 25.6 + 4.2 * smooth((x - 378) / 79) - smooth((z - 353) / 55)
        return shelf + (h - shelf) * smooth((plaza - 105) / 30)

    def ground(self, world, centres, heights, normals):
        x, z = centres.T
        crumb = (np.sin(x / 61) + np.cos(z / 72) > 0) | (normals[:, 1] < 0.88)
        out = crumb.astype(int)
        out[(heights < 17) | (normals[:, 1] < 0.68)] = 2
        out[(np.hypot(x - 490, z - 326) < 90) | (np.hypot(x - 364, z - 348) < 107)] = 0
        return out

    def decorate(self, ctx) -> None:
        layers(ctx)
        birthday(ctx)
        village(ctx)
        bakery(ctx)
        chute(ctx)
        directions(ctx)
        candy_country(ctx)


TRACK = Cakelandia()
