# myoo-ignore: comments-in-file-header
"""Firefly Fen: from the lantern wharf to the cattail flats, frog pond and broken pier.

The high bridge leads into a wicker vault. Leave it through a ring of luminous mushrooms,
find the plank run behind the willow roots or drift round the peat beds to the wharf.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec, smooth
from . import firefly_fen_scenery as scenery

# Survey in game metres (x, z, height, nominal half width). Heights stay level beside the
# open banks, under the leaping frogs and all the way through both ends of the plank run.
LAYOUT = (
    (0, -170, 3, 8), (65, -170, 3, 8), (102, -181, 1, 8),
    (136, -215, .13, 7), (179, -235, .13, 7), (216, -225, .13, 7), (230, -195, .13, 8),
    (213, -167, 1, 9), (150, -137, 1, 9), (133, -111, 1, 9), (148, -85, 1, 9),
    (188, -82, 1, 9), (230, -105, 1, 9), (262, -103, 1, 9),
    (280, -77, 4, 8), (280, -35, 10, 8), (280, 35, 14, 8), (280, 122, 14, 8),
    (280, 155, 14, 8), (264, 187, 13, 8), (229, 204, 10, 8), (174, 200, 6, 8),
    (117, 164, 3, 8), (74, 160, 2, 8), (36, 180, 2, 8), (2, 225, 2, 8),
    (-49, 239, 2, 8), (-104, 218, 2, 8), (-131, 171, 1, 8),
    (-140, 107, 1, 7.5), (-168, 81, 1, 7.5), (-212, 70, 1, 8), (-240, 50, 1, 8),
    (-245, 15, 1, 8), (-250, -12, 1, 8), (-290, -46, 1, 8), (-294, -82, 1, 8),
    (-270, -110, 1, 8), (-235, -116, 1, 8), (-195, -115, 1, 8),
    (-151, -95, 4, 8), (-120, -101, 6, 8), (-96, -138, 5, 8), (-66, -166, 3, 8), (-41, -170, 3, 8),
)
MAIN = [(2*x, 2*y, 2*z) for x, z, y, _ in LAYOUT]
CUT = [(-490, 2, 30), (-485, 2, -10), (-461, 2, -64), (-465, 2, -147),
       (-452, 2, -191), (-425, 2, -219), (-390, 2, -230)]


def area(start: int, end: int, zone: str) -> tuple:
    return 'Main', MAIN[start][::2], MAIN[end][::2], zone


class FireflyFen(Track):
    name = 'firefly_fen'
    title = 'Firefly Fen'
    prefix = 'FF'
    centre = (0, 0)
    terrain_min = (-720, -600)
    terrain_size = (1440, 1200)
    sky_radius = 1410
    road_blend = 15
    terrain_below_road = .16
    finish_at = (0, -340)
    roads = (RoadSpec('Main', MAIN, 8, 1.15, widths=tuple(p[3] for p in LAYOUT)),
             RoadSpec('Run', CUT, 5.2, .8, zone='roots', route='Route 1 (plank run)'))
    zones = (area(43, 2, 'dock'), area(3, 6, 'flats'), area(7, 13, 'pond'), area(13, 21, 'pier'),
             area(22, 27, 'vault'), area(28, 31, 'grove'), area(34, 38, 'beds'), area(40, 43, 'pots'),
             ('Run', (-490, 30), (-461, -64), 'hidden'), ('Run', (-425, -219), (-390, -230), 'hidden'))
    jumps = (JumpSpec('Main', (560, 70), gap=9.375, lip=1.5, ramp=12, drop=.52, lip_far=0, fall=1.2),)
    waters = (WaterSpec('Inlet', [(485, 0, 70), (560, 0, 70), (635, 0, 70)], 18, 8, -5, 0, material=''),)
    stilt_zones = ('dock', 'pier', 'ramp', 'pots')
    deck_zones = ()
    bridge_piers = 'wood'
    gantry_post = 'Wood'
    open_zones = {'flats': 43, 'grove': 47}
    # Keep the racing line between the lily pads and clear of the hoists on the wharf.
    line_widths = {'flats': 12, 'grove': 12, 'pond': 8, 'vault': 7, 'pots': 7}
    sea = {'level': 0, 'material': 'Water'}
    surfaces = {'country': 'Silt', 'flats': 'Silt', 'pond': 'Silt', 'dock': 'Planks', 'pier': 'Planks',
                'ramp': 'Planks', 'vault': 'Planks', 'grove': 'Silt', 'hidden': 'Silt', 'roots': 'Planks',
                'pots': 'Planks', 'beds': 'Peat', 'bridge_walk': 'Planks', 'bridge_deck': 'Wood'}
    surface_tiles = {'Silt': 5, 'Peat': 5, 'Planks': 4.7}
    surface_physics = {'Silt': 'Dirt', 'Peat': 'Shoulder', 'Planks': 'Wood'}
    runoff_physics = 'Grass'
    runoff_zone_physics = {'pond': 'Dirt', 'grove': 'Dirt', 'flats': 'Ford', 'beds': 'Dirt', 'vault': 'Wood'}
    runoff_surfaces = {'vault': 'Planks', 'flats': 'Clay', 'pond': 'Clay', 'beds': 'Clay'}
    runoff_zones = {'beds': 3.2, 'pond': 2.4, 'ramp': 1.15}
    ground_physics = {'Moss': 'Dirt', 'Clay': 'Dirt'}
    dust_colours = {'Dirt': (.68, .47, .31, .76), 'Grass': (.32, .56, .28, .71), 'Shoulder': (.46, .27, .22, .89)}
    fade_surfaces = ('Silt', 'Peat', 'Planks')
    soft_edges = ('Silt', 'Peat')
    tinted_surfaces = ('Silt', 'Peat')
    shoulder_zones = curb_zones = ()
    barrier_styles = {'country': 'woodrail', 'dock': 'rope', 'pier': 'rope', 'ramp': 'rope', 'pond': 'rope',
                      'vault': 'fence', 'pots': 'rope', 'beds': 'fence', 'roots': 'rope'}
    ground_materials = ('Moss', 'Clay')
    ground_tiles = {'Moss': 7, 'Clay': 6, 'Rock': 12}
    ground_fades = ('Moss', 'Clay')
    runoff_material = 'Moss'
    mountains = {'peak': (48, 96), 'hills': (12, 28), 'snow': 60, 'foot': 'Moss', 'rock': 'Rock',
                 'snow_mat': 'Moss', 'forest': ('Willow', 1, 44, (13, 22), 1800, 1)}
    unity = {'sky': 'ff_sky', 'sun': [23, 137, 0], 'sunColor': [1, .71, .46], 'sunIntensity': 1.04,
             'fill': [43, -30, 0], 'fillColor': [.39, .59, 1], 'fillIntensity': .38,
             'ambientSky': [.48, .55, .81], 'ambientEquator': [.57, .46, .66], 'ambientGround': [.4, .39, .52],
             'fog': [.55, .56, .72], 'fogDensity': .0025, 'killHeight': -2, 'renderDistance': 260}

    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz.T
        tide = -3.4 + 2.6 * np.sin(.044*x + .018*z) + 2.4 * np.cos(.034*z - .019*x)
        # Exposed toes of the reed beds are just under the surface. The other clearing stays dry.
        bars = smooth((1.1 - np.hypot((x - 344)/191, (z + 436)/126)) * 6)
        island = smooth((1.12 - np.hypot((x + 341)/182, (z - 244)/204)) * 6)
        tide += bars * (-.34 - tide)
        tide += island * (1.84 - tide)
        # Keep the bed below the drop trigger, including along the outer edges of the gap.
        return np.minimum(tide, -4 + np.maximum(np.hypot(x - 560, z - 70) - 70, 0) * .5)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        return (heights < .3).astype(int)

    def decorate(self, ctx) -> None:
        ctx.layout['lighting'] = {
            'minimum': .23, 'sunShadowStrength': .72, 'indirectIntensity': .86,
            'unbaked': 'Marsh*|Shoal*|Rushes*|Bog*|Sea|Lily*',
            'emitters': [{'label': 'Lantern houses', 'materialPattern': 'FF_Lantern', 'glowColor': [1, .49, .15],
                          'glowBake': 1.9, 'lights': 'None'},
                         {'label': 'Mooncaps', 'materialPattern': 'FF_Gills', 'glowColor': [.19, .98, .86],
                          'glowBake': 1.4, 'lights': 'None'}]}
        ctx.layout['noShadow'] = ['Bog', 'Shoal', 'Marsh', 'Rushes', 'MountainTrees_']
        scenery.decorate(ctx)


TRACK = FireflyFen()
