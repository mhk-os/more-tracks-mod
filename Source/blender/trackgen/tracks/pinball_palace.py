# myoo-ignore: comments-in-file-header
"""Pinball Palace. Launch north into the pop bumpers. Dodge two balls, climb the score
reels and jump the break in the wireform. Race down the jackpot table between live
flippers. Behind the bank of drop targets a rollover lane cuts out the bonus loop.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec
from .pinball_palace_cabinet import cabinet

# Playfield coordinates in game metres, x, z, deck height. The balls run in wider channels.
LAYOUT = (
    (200, -125, 0), (200, -62, 0), (190, -32, 0), (170, 2, 0), (165, 42, 0), (185, 85, 0),
    (218, 110, 0), (239, 140, 0), (239, 170, 0), (239, 200, 0), (218, 229, 0), (162, 241, 0),
    (128, 265, 0), (117, 300, 0), (85, 335, 4), (34, 341, 10), (-5, 319, 17), (-58, 310, 23),
    (-103, 330, 26), (-128, 335, 27), (-148, 335, 27), (-190, 335, 27), (-222, 335, 27),
    (-245, 335, 27), (-262, 333, 26), (-300, 315, 21), (-321, 275, 14), (-311, 225, 6),
    (-276, 187, 1), (-255, 148, 0), (-255, 90, 0), (-255, 39, 0), (-255, -9, 0),
    (-247, -64, 0), (-215, -99, 0), (-175, -115, 0), (-151, -149, 0), (-130, -175, 0),
    (-97, -184, 0), (-61, -177, 0), (-40, -147, 0), (-15, -115, 0), (22, -106, 0),
    (71, -128, 3), (102, -175, 5), (145, -199, 2), (183, -194, 0), (200, -168, 0),
)
MAIN = [(2*x, 2*y, 2*z) for x, z, y in LAYOUT]
CUT = [(2*x, 0, 2*z) for x, z in ((-175, -115), (-155, -123), (-126, -121), (-83, -119),
                                   (-47, -122), (-30, -121), (-15, -115))]


class PinballPalace(Track):
    name = 'pinball_palace'
    title = 'Pinball Palace'
    prefix = 'PP'
    terrain_min = (-768, -528)
    terrain_size = (1392, 1344)
    centre = (-72, 144)
    sky_radius = 1280
    terrain_below_road = .09
    roads = (RoadSpec('Main', MAIN, 7.5, 2, widths=tuple(10 if 7 <= i <= 12 else 7.5 for i in range(len(MAIN)))),
             RoadSpec('Rollover', CUT, 5, 1, zone='alley', route='Route 1 (rollover alley)'))
    finish_at = (400, -250)
    zones = tuple(('Main', LAYOUT[a][:2] * np.array([2, 2]), LAYOUT[b][:2] * np.array([2, 2]), zone)
                  for a, b, zone in ((0, 1, 'launch'), (1, 6, 'fan'), (6, 14, 'channels'), (14, 19, 'return'),
                                     (19, 29, 'rail'), (29, 33, 'jackpot'), (33, 42, 'bonus')))
    jumps = (JumpSpec('Main', (-308, 670), gap=9.375, lip=1.5, ramp=12, lip_far=0, drop=43),)
    waters = (WaterSpec('Drain', [(-308, 0, 608), (-308, 0, 670), (-308, 0, 732)], 14, 6, 20, 40, material=''),)
    bridge_piers = ''
    surfaces = {'country': 'Chute', 'launch': 'Chute', 'fan': 'Fan', 'channels': 'Channel',
                'return': 'Return', 'rail': 'Channel', 'jackpot': 'Pot', 'bonus': 'Fan', 'alley': 'Alley',
                'bridge': 'Channel', 'ramp': 'Chute', 'bridge_walk': 'Wall'}
    surface_across = {'Chute': 14, 'Fan': 21, 'Channel': 16, 'Return': 14, 'Pot': 18, 'Alley': 12}
    fade_surfaces = ('Alley', 'Pot', 'Chute', 'Return', 'Fan', 'Channel')
    ground_materials = ('Field',)
    runoff_material = 'Field'
    runoff_physics = 'Road'
    runoff_zones = {'bridge': 2}
    curb_zones = shoulder_zones = ()
    barrier_styles = {'country': 'wall', 'rail': 'rail', 'bridge': 'rail', 'channels': 'rail'}
    open_zones = {'fan': 62, 'jackpot': 64}
    line_widths = {'channels': 7, 'jackpot': 6.5}
    unity = {
        'sky': 'pp_sky', 'sun': [41, 136, 0], 'sunColor': [1, .88, .75], 'sunIntensity': 1.24,
        'fill': [26, -40, 0], 'fillColor': [.56, .8, 1], 'fillIntensity': .37,
        'ambientSky': [.69, .65, .93], 'ambientEquator': [.63, .53, .78], 'ambientGround': [.45, .37, .66],
        'fog': [.55, .4, .73], 'fogDensity': .0016, 'killHeight': -14, 'renderDistance': 320,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        return np.full(len(xz), -.09)

    def decorate(self, ctx) -> None:
        ctx.layout['lighting'] = {'minimum': .14, 'sunShadowStrength': .72, 'indirectIntensity': .83,
                                  'unbaked': 'CabinetRim*'}
        ctx.layout['itemRows'] = [2*d for d in (104, 512, 934, 1420, 1844)]
        cabinet(ctx)


TRACK = PinballPalace()
