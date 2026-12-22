# myoo-ignore: comments-in-file-header
"""Sketchbook Sprint. Cut between crayons on a drawing desk, climb the pencils and jump a torn page.
Take a dry line around the wet palette, pass the rolling erasers in the pencil case and look behind
the bookends for a ribbon returning to the chalkboard below the paper dart.
"""
from math import atan2, degrees

import numpy as np

from ..track import JumpSpec, RoadSpec, Track
from .sketchbook_sprint_desk import case, desk, notebook, palette, viaduct
from .sketchbook_sprint_stationery import BLUE, GOLD, PAPER, PINK, PURPLE, RED, Y, Paint

# x, z, height, half width. Low paper and tin lie flat on the same desktop. The raised pencils
# carry the sketch over the desk and keep the tear open all the way down to the reset floor.
LAYOUT = (
    (-230, -420, 0, 7.5), (-145, -420, 0, 7.5), (-72, -420, 0, 7.5), (12, -406, 0, 7.5),
    (105, -360, 0, 7.5), (183, -366, 0, 7.5), (240, -397, 0, 7.5), (288, -387, 0, 7.5),
    (325, -323, 0, 7.5), (308, -264, 3, 7.5), (269, -206, 12, 8), (285, -151, 22, 8),
    (343, -133, 31, 8), (432, -143, 45, 8), (500, -133, 52, 8.5), (537, -76, 54, 9),
    (542, -15, 54, 9.5), (542, 72, 54, 10), (542, 148, 54, 10), (542, 242, 54, 10),
    (542, 329, 50, 9), (531, 390, 39, 8), (487, 441, 26, 8), (422, 465, 13, 8),
    (358, 452, 4, 8), (307, 399, 0, 8), (232, 378, 0, 8), (150, 410, 0, 8),
    (67, 462, 0, 8), (-10, 477, 0, 8), (-81, 449, 0, 8), (-138, 397, 0, 8),
    (-172, 335, 0, 8), (-229, 307, 0, 9), (-300, 307, 0, 9), (-398, 307, 0, 9),
    (-488, 307, 0, 9), (-552, 307, 0, 9), (-607, 279, 0, 8), (-628, 207, 0, 8),
    (-584, 146, 0, 8), (-516, 100, 0, 7.5), (-473, 40, 0, 7.5), (-469, -20, 0, 7.5),
    (-497, -82, 0, 7.5), (-555, -126, 0, 7.5), (-592, -181, 0, 7.5), (-574, -243, 0, 7.5),
    (-513, -289, 0, 7.5), (-462, -330, 0, 7.5), (-436, -379, 0, 7.5), (-392, -412, 0, 7.5),
    (-318, -420, 0, 7.5),
)
# Hold the graph-paper deck level beyond the entire 81 m landing before starting the descent.
CONTROL = (*LAYOUT[:20], (542, 268, 54, 10), *LAYOUT[20:])
MAIN = [(x, y, z) for x, z, y, _ in CONTROL]
BOOKMARK = [(-470.78, 0, -28.2), (-457, 0, -60), (-445, 0, -87), (-444, 0, -115), (-458, 0, -164),
            (-475, 0, -228), (-483, 0, -277), (-479, 0, -302), (-465.3, 0, -326.26)]


class SketchbookSprint(Track):
    name = 'sketchbook_sprint'
    title = 'Sketchbook Sprint'
    prefix = 'SK'
    terrain_min = (-870, -654)
    terrain_size = (1656, 1344)
    terrain_below_road = .15
    centre = (-42, 18)
    sky_radius = 1490
    roads = (RoadSpec('Main', MAIN, 7.5, 1.5, widths=tuple(q[3] for q in CONTROL)),
             RoadSpec('Bookmark', BOOKMARK, 5.5, 1, zone='ribbon', route='Route 1 (bookmark)'))
    finish_at = LAYOUT[0][:2]
    zones = tuple(('Main', LAYOUT[a][:2], LAYOUT[b][:2], name) for a, b, name in (
        (1, 6, 'notebook'), (6, 9, 'curl'), (9, 15, 'pencils'), (15, 17, 'ruler'),
        (17, 20, 'graph'), (20, 25, 'tin'), (25, 30, 'palette'), (30, 33, 'fold'),
        (33, 38, 'case'), (38, 51, 'chalk'))) + (
            ('Bookmark', (-470.78, -28.2), (-445, -87), 'inside'),
            ('Bookmark', (-483, -277), (-465.3, -326.26), 'inside'))
    stilt_zones = ('pencils', 'ruler', 'graph', 'tin', 'gap', 'ramp')
    jumps = (JumpSpec('Main', (542, 72), gap=9.375, lip=1.6, ramp=9, lip_far=0, drop=43),)
    bridge_piers = ''
    surfaces = {'country': 'Desk', 'notebook': 'Page', 'curl': 'Page', 'pencils': 'Barrels', 'ruler': 'Ruler',
                'ramp': 'Ruler', 'graph': 'Graph', 'tin': 'Enamel', 'palette': 'Enamel', 'fold': 'Page',
                'case': 'Card', 'chalk': 'Slate', 'inside': 'Slate', 'ribbon': 'Ribbon',
                'bridge_walk': 'Pages', 'bridge_deck': 'Pages'}
    surface_across = {'Desk': 15, 'Page': 16, 'Barrels': 29, 'Ruler': 20, 'Graph': 19, 'Enamel': 16,
                      'Card': 17, 'Slate': 17, 'Ribbon': 11}
    surface_physics = {'Desk': 'Wood', 'Barrels': 'Wood', 'Ruler': 'Wood', 'Slate': 'Dirt'}
    fade_surfaces = ('Page', 'Slate', 'Ribbon')
    line_widths = {'notebook': 10, 'palette': 10, 'ribbon': 9, 'inside': 9}
    runoff_physics = 'Road'
    runoff_zone_physics = {'chalk': 'Dirt', 'inside': 'Dirt'}
    dust_colours = {'Dirt': (.85, .92, 1, .53)}
    open_zones = {'notebook': 63, 'palette': 63}
    runoff_material = 'Oak'
    runoff_surfaces = {'notebook': 'Paper', 'curl': 'Paper', 'palette': 'Ivory', 'case': 'Card',
                       'chalk': 'Chalk', 'inside': 'Chalk', 'ribbon': 'Chalk'}
    runoff_zones = {'bridge': 1.5, 'case': 2}
    ground_materials = ('Oak', 'Paper', 'Ivory')
    ground_tiles = {'Oak': 29, 'Paper': 15, 'Ivory': 12}
    ground_fades = ('Paper', 'Ivory')
    barrier_styles = {'country': 'wall', 'curl': 'hedge', 'pencils': 'wall', 'ruler': 'rail',
                      'ramp': 'rail', 'graph': 'wall', 'tin': 'rail', 'fold': 'hedge', 'case': 'wall',
                      'chalk': 'woodrail', 'inside': 'woodrail', 'ribbon': 'wall'}
    curb_zones = ()
    shoulder_zones = ()
    gantry_post = 'Wall'
    unity = {
        'sky': 'sk_sky', 'sun': [41, 154, 0], 'sunColor': [1, .89, .73], 'sunIntensity': 1.32,
        'fill': [24, -45, 0], 'fillColor': [.8, .88, 1], 'fillIntensity': .27,
        'ambientSky': [.64, .77, .98], 'ambientEquator': [.74, .66, .72], 'ambientGround': [.63, .49, .43],
        'fog': [.96, .81, .7], 'fogDensity': .00185, 'killHeight': -5,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        return np.full(len(xz), -self.terrain_below_road)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        x, z = centres.T
        page = (x > -156) & (x < 300) & (z > -508) & (z < -280)
        tin = (x > -146) & (x < 346) & (z > 300) & (z < 562)
        return np.where(page, 1, np.where(tin, 2, 0))

    def decorate(self, ctx) -> None:
        ctx.layout.update(lighting={'minimum': .14, 'sunShadowStrength': .72, 'indirectIntensity': .82},
                          zones=[], sounds=[], bakedLights=[], movers=[], itemRows=[244, 1060, 2020, 2980, 3770],
                          effects={'wet_paint': {'name': 'Wet paint', 'duration': .32, 'gripMultiplier': .48},
                                   'chalk_dust': {'name': 'Chalk dust', 'duration': .35, 'gripMultiplier': .61}})
        notebook(ctx)
        viaduct(ctx)
        palette(ctx)
        case(ctx)
        desk(ctx)
        strokes(ctx)


def strokes(ctx) -> None:
    """Paint the low-grip strokes on the inside of the bends. The outer line stays clear.

    Place each decal in short chord sections on the actual road grade. Split the longer effect
    volumes along the same curve rather than running a box across the dry lane on a corner.
    """
    s = ctx.world.main.spline
    mesh = Paint('BrushStrokes')
    for distance, offset, width, length, colour, effect in (
        (295, -6, 10, 42, PURPLE, 'wet_paint'), (462, 5, 9, 13, GOLD, 'Boost'),
        (783, -6, 11, 52, PINK, 'wet_paint'), (880, -6, 11, 47, BLUE, 'wet_paint'),
        (1000, 6, 10, 48, RED, 'wet_paint'), (1110, -6, 11, 43, PURPLE, 'wet_paint'),
        (1198, 6, 10, 37, BLUE, 'wet_paint'), (1547, 6, 10, 45, PAPER, 'chalk_dust'),
        (1752, -6, 11, 54, PAPER, 'chalk_dust'), (1917, -5, 9, 13, GOLD, 'Boost')):
        at = distance*2
        boost = effect == 'Boost'
        material = 'SK_Dash' if boost else 'SK_Dust' if effect == 'chalk_dust' else 'SK_Smear'
        ds = np.linspace(at-length/2, at+length/2, 17)
        centres = s.point(ds) + s.right(ds)*offset
        left, right = (centres + s.right(ds)*(side*width/2) + .084*Y for side in (-1, 1))
        for i in range(16):
            a, b = i/16, (i+1)/16
            mesh.flat_quad(mesh.slot(material), (left[i], left[i+1], right[i+1], right[i]),
                           ((0, a), (0, b), (1, b), (1, a)), colour if not boost else PAPER)
        step = 16 if boost else 4
        for i in range(0, 16, step):
            c = centres[i+step//2]
            tangent = s.tangent(ds[i+step//2])
            depth = np.linalg.norm(centres[i+step]-centres[i])
            zone = {'centre': (c+Y).tolist(), 'size': [width*.91, 4, depth],
                    'yaw': degrees(atan2(tangent[0], tangent[2])), 'kind': 'Boost' if boost else 'Effect'}
            if not boost:
                zone['effect'] = effect
            ctx.layout['zones'].append(zone)
    ctx.details.append(mesh)


TRACK = SketchbookSprint()
