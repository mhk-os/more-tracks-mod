# myoo-ignore: comments-in-file-header
"""Scorpion Dungeon. Jump the spillway, descend into the five-storey cistern, then climb out around
an idol in the treasury and escape along the high aqueduct. The only other way across the cistern is
up the dry sluice. Coordinates are twice game metres; the grid at the first point faces east.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec, smooth
from . import scorpion_dungeon_halls as halls
from . import scorpion_dungeon_highland as highland
from . import scorpion_dungeon_traps as traps

# x, z, height, road half width. The horizontal approach carries on through the guardian's mouth.
LAYOUT = (
    (-250, -450, 68, 8), (-128, -450, 68, 8), (-42, -416, 70, 10), (48, -386, 78, 8),
    (125, -400, 88, 7), (204, -414, 92, 8), (295, -414, 92, 8.5), (370, -414, 92, 8.5),
    # Vault. The drop eases on the tight inside bend between the two stamping galleries.
    (445, -414, 92, 8), (521, -369, 85, 8), (545, -297, 75, 9), (514, -239, 67, 9),
    (448, -203, 58, 8), (410, -151, 54, 7), (432, -92, 51, 8), (505, -39, 45, 9),
    (536, 22, 38, 9), (530, 112, 30, 8), (490, 168, 26, 7),
    # Cistern. Both of the reservoir's causeways are above one pool at the foot of the falls.
    (437, 220, 15, 7), (421, 300, 9, 7), (367, 357, 8, 8), (285, 360, 8, 8),
    (233, 376, 8, 7), (173, 447, 8, 7), (115, 467, 8, 8), (44, 454, 8, 8),
    (-11, 391, 8, 7), (-55, 360, 8, 8), (-141, 360, 8, 8),
    # Turn away from the murals three times under the swinging suns.
    (-210, 380, 8, 7), (-262, 365, 9, 7), (-284, 305, 11, 8.5), (-300, 252, 11, 8.5),
    (-373, 208, 9, 7), (-446, 224, 9, 8.5), (-535, 214, 12, 8.5), (-574, 158, 17, 7),
    (-555, 88, 21, 7), (-489, 58, 21, 9), (-395, 69, 18, 8),
    # Treasury. The lower corridor and the high exit are in the same east wall of the room.
    (-338, 21, 15, 7), (-335, -38, 15, 7), (-370, -86, 20, 8), (-444, -104, 28, 8),
    (-541, -87, 38, 7), (-601, -128, 48, 7), (-600, -194, 57, 7), (-535, -233, 67, 8),
    (-463, -236, 78, 8), (-404, -260, 88, 7), (-399, -330, 88, 7),
    (-443, -392, 80, 7), (-422, -445, 74, 7), (-352, -450, 68, 8),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
SLUICE = [(285, 8, 360), (251, 8, 350), (221, 8, 339), (188, 10, 345), (143, 17, 349), (98, 17, 349),
          (46, 10, 351), (-9, 8, 356), (-55, 8, 360)]


class ScorpionDungeon(Track):
    name = 'scorpion_dungeon'
    title = 'Scorpion Dungeon'
    prefix = 'SP'
    terrain_min = (-720, -600)
    terrain_size = (1440, 1200)
    cell = 8.0
    centre = (0, 0)
    sky_radius = 1500
    road_blend = 24.0
    line_widths = {'vault': 8.0, 'maze': 6.0, 'gallery': 6.0, 'cloister': 6.0, 'treasury': 6.0,
                   'sluice': 5.2, 'inlet': 5.2}
    terrain_below_road = 0.31

    roads = (RoadSpec('Main', MAIN, 8, 1.35, widths=tuple(q[3] for q in LAYOUT)),
             RoadSpec('Sluice', SLUICE, 5, 0.75, zone='sluice', route='Route 1 (dry sluice)'))
    finish_at = LAYOUT[0][:2]
    zones = (
        ('Main', (-146, -451), (-20, -406), 'plaza'),
        ('Main', (48, -386), (394, -415), 'spillway'),
        ('Main', (394, -415), (490, 168), 'vault'),
        ('Main', (490, 168), (329, 361), 'channel'),
        ('Main', (329, 361), (-100, 356), 'pool'),
        ('Main', (-100, 356), (-171, 370), 'channel'),
        ('Main', (-171, 370), (-395, 69), 'maze'),
        ('Main', (-395, 69), (-420, -102), 'gallery'),
        ('Main', (-371, 57), (-372, -87), 'cloister'),
        ('Sluice', (285, 360), (188, 345), 'inlet'),
        ('Main', (-420, -102), (-437, -242), 'treasury'),
        ('Main', (-437, -242), (-342, -450), 'aqueduct'),
    )
    open_zones = {'plaza': 30, 'cloister': 40}
    stilt_zones = ('pool', 'inlet', 'sluice', 'treasury', 'aqueduct')
    jumps = (JumpSpec('Main', (295, -414), gap=9.375, lip=1.5, ramp=12, lip_far=0, drop=85, width=55),)
    waters = (WaterSpec('Spillway', [(295, 0, -367), (295, 0, -414), (295, 0, -482), (250, 0, -568)],
                        10, 9, 40, 48),)
    surfaces = {'country': 'Ashlar', 'plaza': 'Ashlar', 'spillway': 'Steps', 'bridge': 'Steps', 'ramp': 'Steps',
                'vault': 'Obsidian', 'channel': 'Jade', 'pool': 'Jade', 'sluice': 'Steps', 'maze': 'Ochre',
                'gallery': 'Royal', 'cloister': 'Royal', 'inlet': 'Jade', 'treasury': 'Royal', 'aqueduct': 'Ashlar',
                'bridge_deck': 'Wall', 'bridge_walk': 'Wall'}
    surface_tiles = {'Ashlar': 6.5}
    surface_across = {'Steps': 12, 'Jade': 13, 'Obsidian': 15, 'Ochre': 13, 'Royal': 14}
    fade_surfaces = ('Steps', 'Obsidian', 'Jade', 'Royal', 'Ochre', 'Ashlar')
    tinted_surfaces = ('Ashlar', 'Steps', 'Jade', 'Obsidian', 'Ochre', 'Royal')
    barrier_styles = {'country': 'rope', 'spillway': 'rockwall', 'bridge': 'wall', 'vault': 'rockwall',
                      'channel': 'wall', 'pool': 'rope', 'sluice': 'wall', 'maze': 'wall', 'gallery': 'rockwall',
                      'inlet': 'rope', 'treasury': 'rockwall', 'aqueduct': 'wall'}
    runoff_material = 'Moss'
    runoff_surfaces = {'vault': 'Relief', 'channel': 'Wall', 'maze': 'Relief', 'gallery': 'Wall',
                       'cloister': 'Wall', 'spillway': 'Wall'}
    runoff_zone_physics = {z: 'Road' for z in runoff_surfaces}
    runoff_zones = {'bridge': 1.35, 'plaza': 3.5, 'country': 2.4}
    dust_colours = {'Grass': (0.46, 0.56, 0.18, 0.85)}
    curb_zones = shoulder_zones = ()
    bridge_piers = ''
    gantry_post = 'Gold'
    ground_materials = ('Moss', 'Rock', 'Wall')
    ground_physics = {'Wall': 'Road'}
    ground_tiles = {'Rock': 16, 'Moss': 7, 'Wall': 6.5}
    ground_fades = ('Moss',)
    mountains = {'peak': (195, 335), 'hills': (77, 120), 'snow': 167, 'foot': 'Moss', 'rock': 'Rock',
                 'snow_mat': 'Moss', 'forest': ('Palm', 1.0, 145, (11, 18), 1650, 1),
                 'falls': ((142, 35), (202, 25), (245, 42))}
    unity = {
        'sky': 'sp_sky', 'sun': [41, 132, 0], 'sunColor': [1, 0.88, 0.65], 'sunIntensity': 1.72,
        'fill': [33, -50, 0], 'fillColor': [0.46, 0.72, 1], 'fillIntensity': 0.12,
        'ambientSky': [0.32, 0.46, 0.64], 'ambientEquator': [0.31, 0.34, 0.42],
        'ambientGround': [0.19, 0.15, 0.17], 'fog': [0.28, 0.48, 0.54], 'fogDensity': 0.00078, 'killHeight': -25,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz.T
        hill = 12 * np.cos(x / 33) * np.sin(z / 57) + 4 * np.sin(z / 17 + x / 21)
        plateau = 67.7 + 25 * smooth((x + 25) / 190) + hill * smooth((-z - 470) / 80)
        valley = -14 + hill + 6 * np.sin(x / 17)
        mesa = smooth((x + 382) / 55) * smooth((343 - x) / 48) * smooth((-z - 260) / 95)
        # The central massif hides the buried vaults from the exposed stretches. Keep the two
        # large atriums below deck height, and the southwest gorge open through to the finish.
        mass = 250 * np.exp(-((x - 30) / 285)**2 - ((z + 32) / 183)**2)
        mass += 170 * np.exp(-((x - 447) / 112)**2 - ((z + 305) / 93)**2)
        mass += 165 * np.exp(-((x + 230) / 115)**2 - ((z + 194) / 114)**2)
        h = mesa * plateau + (1 - mesa) * valley + mass * smooth((z + 378) / 125)
        h = np.where((x < -406) & (z > -313) & (z < -32), -4, h)
        # Cut the entire cloister out of the massif, not just the royal carpet down the middle.
        court = smooth((100 - abs(x + 345)) / 22) * smooth((154 - abs(z + 15)) / 24)
        ascent = -z - 32 + 0.6 * np.maximum(-x - 340, 0)
        floor = 14.3 + 0.044 * np.maximum(z - 8, 0) + 0.088 * np.maximum(ascent, 0)
        h += (floor - h) * court
        return np.where((z > 275) & (x > -170) & (x < 390), -3, h)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        x, z = centres.T
        slot = (normals[:, 1] < 0.8).astype(int)
        slot[(z > -288) & (heights < 93)] = 2
        return slot

    def decorate(self, ctx) -> None:
        highland.build(ctx)
        halls.build(ctx)
        traps.build(ctx)
        ctx.layout['lighting'] = {
            'minimum': 0.045, 'sunShadowStrength': 1.0, 'indirectIntensity': 0.62,
            'unbaked': 'Jungle*|Offerings*|Houses*|Sierra*|ReservoirWater*|CisternSpouts*',
            'emitters': [
                {'label': f'{name} jewels', 'materialPattern': f'SP_{name}Lamp*', 'objectPattern': 'Shrine*',
                 'glowColor': colour, 'glowBake': 2.6, 'lights': 'None'}
                for name, colour in (('Amber', [1, 0.48, 0.09]), ('Blue', [0.05, 0.83, 1]))
            ],
        }


TRACK = ScorpionDungeon()
