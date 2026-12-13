# myoo-ignore: comments-in-file-header
"""Forest: mill race, twin sequoia hollows, a ford below the cabin and the broken high trestle.

The road climbs anticlockwise out of the mill valley. At the head of the brook, the dry ridge
wraps around a line through the shallows; after the switchbacks, ride the current in one half of
the timber flume or take the dry boards. The falling water makes this a forward-only course.
"""
import numpy as np

from ..spline import Spline
from ..track import JumpSpec, RoadSpec, Track, WaterSpec, road_field, smooth
from .forest_timber import timberworks
from .forest_woods import grove

# x, z, height, road half width. The shelf across each merge stays level while the paths part.
LAYOUT = (
    (-350, -404, 9, 8), (-230, -404, 9, 8), (-168, -400, 9, 7.5), (-108, -373, 9, 7.5),
    (-67, -329, 9, 8), (-42, -318, 9, 9), (0, -318, 9, 9), (58, -318, 9, 9), (90, -330, 9, 8),
    (144, -372, 11, 7.5), (225, -380, 13, 7.5), (283, -369, 15, 8), (330, -322, 20, 9), (330, -260, 25, 10),
    # Root slalom, crown of the rise and drop into the second hollow.
    (275, -187, 30, 10), (267, -126, 32, 9), (321, -90, 30, 10), (407, -115, 25, 9),
    (462, -81, 23, 9), (461, -9, 22, 8), (419, 35, 21, 7.5), (347, 80, 20, 7.5),
    (331, 134, 18, 8), (366, 196, 16, 8), (361, 254, 17, 7.5), (309, 290, 18, 7.5),
    # Cabin ridge. The stream bed runs west from 229 to -110.
    (229, 304, 18, 8), (180, 331, 18, 7), (131, 398, 24, 7), (75, 417, 29, 7),
    (8, 394, 24, 7), (-54, 329, 18, 7), (-110, 304, 18, 8), (-190, 304, 18, 8),
    # Climb, rolling log slide, ravine. The last 80 m either side of the gap are level.
    (-254, 349, 25, 7.5), (-344, 410, 36, 7.5), (-408, 395, 40, 8), (-416, 341, 43, 8),
    (-365, 303, 48, 9), (-289, 258, 56, 9), (-250, 207, 63, 8), (-267, 154, 67, 8),
    (-319, 148, 70, 8), (-370, 182, 75, 9), (-437, 210, 80, 8), (-485, 177, 82, 8),
    (-488, 112, 82, 8.5), (-488, 46, 82, 8.5), (-488, -54, 82, 8.5),
    # Down the flume and through the log yard back to the grid.
    (-481, -133, 80, 8), (-437, -165, 75, 8), (-350, -162, 65, 8), (-306, -132, 59, 8),
    (-256, -145, 54, 8), (-247, -208, 48, 8), (-305, -239, 39, 8), (-393, -244, 30, 8),
    (-442, -292, 22, 8), (-429, -364, 13, 8), (-390, -403, 9, 8),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
LINE = Spline(MAIN, True)
BROOK = [(229, 18, 304), (193, 18, 295), (151, 18, 278), (104, 17, 297), (60, 16, 294), (5, 16, 293),
         (-32, 17, 297), (-72, 18, 301), (-110, 18, 304)]
MILLRACE = [(87, 5, -273), (36, 4, -286), (-18, 3.5, -286), (-100, 3, -300),
            (-145, 2, -335), (-151, 1, -401), (-179, 0, -469), (-212, -1, -555)]
CREEK = [(99, 17, 344), (84, 16.8, 318), (59, 16.6, 299), (12, 16.4, 288),
         (2, 15.5, 258), (36, 14, 219), (91, 11, 205)]
RIFT = [(-638, 0, 76), (-553, 0, 52), (-488, 0, 46), (-420, 0, 47), (-348, 0, 24), (-297, 0, 32)]


class Forest(Track):
    name = 'forest'
    title = 'Forest'
    prefix = 'FR'
    terrain_min = (-612, -528)
    terrain_size = (1200, 1068)
    centre = (-12, 6)
    sky_radius = 1420
    road_blend = 27.0
    roads = (RoadSpec('Main', MAIN, 8, 1.8, widths=tuple(p[3] for p in LAYOUT)),
             RoadSpec('Brook', BROOK, 6.4, 1.0, zone='shingle', route='Route 1 (stream bed)'))
    finish_at = (-350, -404)
    zones = (
        ('Main', (-429, -364), (-168, -400), 'yard'), ('Main', (-42, -318), (58, -318), 'mill'),
        ('Main', (144, -372), (283, -369), 'heartwood'),
        ('Main', (330, -322), (465, -40), 'roots'), ('Main', (461, -9), (347, 80), 'heartwood'),
        ('Main', (334, 105), (309, 290), 'meadow'), ('Brook', (229, 304), (104, 297), 'bank'),
        ('Main', (229, 304), (-110, 304), 'ridge'), ('Main', (-190, 304), (-485, 177), 'climb'),
        ('Main', (-363, 301), (-305, 269), 'slide'),
        ('Main', (-485, 177), (-481, -133), 'viaduct'), ('Main', (-481, -133), (-442, -292), 'flume'),
    )
    jumps = (JumpSpec('Main', (-488, 46), gap=9.375, ramp=12, lip=1.6, drop=44),)
    waters = (WaterSpec('Millrace', MILLRACE, 14, 8, -4, 0, sloped=True),
              WaterSpec('ColdBrook', CREEK, 17, 7, -1.35, 0, sloped=True, ford=True),
              WaterSpec('Ravine', RIFT, 38, 19, 34, 39))
    wade_depth = 1.55
    open_zones = {'ford': 29.0, 'meadow': 46.0}
    surfaces = {'country': 'Loam', 'yard': 'Shingle', 'mill': 'Planks', 'heartwood': 'Heartwood',
                'roots': 'Loam', 'meadow': 'Loam', 'ridge': 'Loam', 'bank': 'Loam', 'shingle': 'Shingle', 'ford': 'BrookBed',
                'climb': 'Shingle', 'slide': 'Planks', 'viaduct': 'Planks', 'flume': 'Flume',
                'bridge': 'Planks', 'ramp': 'Planks', 'bridge_walk': 'Planks', 'bridge_deck': 'Wood'}
    surface_tiles = {'Loam': 6.5, 'Shingle': 5, 'BrookBed': 5, 'Planks': 5, 'Heartwood': 8, 'Flume': 5}
    surface_physics = {'Loam': 'Dirt', 'Shingle': 'Dirt', 'BrookBed': 'Ford', 'Heartwood': 'Wood', 'Flume': 'Wood'}
    runoff_zone_physics = {'ford': 'Ford', 'shingle': 'Shoulder', 'heartwood': 'Wood', 'mill': 'Wood', 'slide': 'Wood',
                           'meadow': 'Dirt'}
    runoff_zones = {'bridge': 1.2, 'viaduct': 1.2, 'mill': 1.1, 'heartwood': 1.1, 'flume': 1.1}
    runoff_surfaces = {'ford': 'BrookBed', 'shingle': 'Shingle', 'heartwood': 'Heartwood', 'mill': 'Planks', 'slide': 'Planks'}
    dust_colours = {'Grass': (0.48, 0.57, 0.17, 0.85), 'Dirt': (0.81, 0.56, 0.25, 0.9),
                    'Shoulder': (0.67, 0.56, 0.41, 0.85)}
    fade_surfaces = ('Loam', 'Shingle', 'Heartwood', 'Planks')
    soft_edges = ('Loam', 'Shingle')
    tinted_surfaces = ('Loam', 'Shingle', 'Heartwood')
    curb_zones = shoulder_zones = ()
    barrier_styles = {'country': 'rope', 'yard': 'fence', 'mill': 'none', 'heartwood': 'woodrail', 'roots': 'rope',
                      'climb': 'rockwall', 'slide': 'none', 'ridge': 'woodrail', 'bank': 'woodrail', 'shingle': 'rockwall',
                      'bridge': 'woodrail', 'viaduct': 'woodrail', 'flume': 'none'}
    line_widths = {'roots': 6.5, 'slide': 6.0, 'mill': 6.25, 'ridge': 7.0}

    bridge_piers = 'wood'

    gantry_post = 'Wood'
    ground_materials = ('Moss', 'Cliff', 'GravelBank')
    ground_physics = {'Moss': 'Dirt'}
    ground_tiles = {'Moss': 7, 'Cliff': 11, 'GravelBank': 4.5}
    ground_fades = ('Moss', 'GravelBank')
    runoff_material = 'Moss'
    mountains = {'peak': (150, 236), 'hills': (47, 86), 'snow': 165, 'foot': 'Moss', 'rock': 'Cliff',
                 'snow_mat': 'Snow', 'forest': ('Sequoias', 0.38, 129, (17, 32), 3300)}
    unity = {'sky': 'fr_sky', 'sun': [53, 134, 0], 'sunColor': [1.0, 0.91, 0.67], 'sunIntensity': 1.56,
             'fill': [33, -29, 0], 'fillColor': [0.54, 0.81, 1.0], 'fillIntensity': 0.22,
             'ambientSky': [0.48, 0.68, 0.86], 'ambientEquator': [0.54, 0.66, 0.53],
             'ambientGround': [0.43, 0.4, 0.31], 'fog': [0.67, 0.81, 0.78], 'fogDensity': 0.0012, 'killHeight': -8}

    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz.T
        h = road_field(LINE, xz) + 1 + 3 * np.sin(x / 23) * np.cos(z / 32) + 1.3 * np.sin(x / 12 + z / 9)
        for a, b, rx, rz, rise in ((-343, 64, 136, 135, 62), (185, 71, 100, 110, 95),
                                    (37, -164, 203, 67, 54), (263, 493, 126, 92, 81), (-528, 313, 78, 162, 92)):
            h += rise * np.exp(-(((x - a) / rx) ** 2 + ((z - b) / rz) ** 2))
        # A meadow between the hollow and ridge, with the same shallow dip as the racing line.
        clearing = smooth((143 - abs(x - 345)) / 35) * smooth((181 - abs(z - 196)) / 30)
        meadow = 15.9 + np.minimum((z - 201) ** 2 * 0.00026, 4)
        h += (meadow - h) * clearing
        # A low gravel shelf round the ford, and higher ground behind both cascade springs.
        basin = smooth((150 - np.hypot(x - 53, (z - 281) * 1.7)) / 65)
        h += (18.7 - h) * basin
        h += 21 * np.exp(-((x - 116) / 28) ** 2 - ((z - 374) / 28) ** 2)
        h += 26 * smooth((np.maximum(np.abs(x) - 480, np.abs(z) - 420)) / 105)
        for cx, cz, shelf in ((-277, -449, 10), (32, 351, 19.5), (56, 464, 31), (-317, 454, 37)):
            h += (shelf - h) * smooth((41 - np.hypot(x - cx, z - cz)) / 16)
        return h

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        bank = world.water_distance(centres) < 4.0
        return np.where(normals[:, 1] < 0.77, 1, np.where(bank, 2, 0))

    def tint(self, xz, heights) -> np.ndarray:
        x, z = xz.T
        light = 0.87 + 0.1 * np.sin(x / 21) * np.cos(z / 33)
        return np.stack((light, light + 0.03, light * 0.92), 1)

    def decorate(self, ctx) -> None:
        timberworks(ctx)
        grove(ctx)
        ctx.layout['noShadow'] = ['Forest_', 'MountainTrees_', 'Rapids', 'Whitewater']
        ctx.layout['lighting'] = {
            'minimum': 0.24, 'sunShadowStrength': 0.87, 'indirectIntensity': 0.9,
            'unbaked': 'Undergrowth|Whitewater*|Rapids*',
            'emitters': [
                {'label': 'Trail lanterns', 'materialPattern': 'FR_Lantern', 'glowColor': [1, 0.63, 0.22],
                 'glowBake': 1.6, 'lights': 'None'},
                {'label': 'Cabin windows', 'objectPattern': 'Cabin*', 'materialPattern': 'FR_Window',
                 'glowColor': [1, 0.77, 0.35], 'glowBake': 2.5, 'lights': 'None'}],
        }


TRACK = Forest()
