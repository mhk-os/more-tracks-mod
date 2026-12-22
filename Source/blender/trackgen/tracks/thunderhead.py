# myoo-ignore: comments-in-file-header
"""Thunderhead. Ride the wind from a runway into the belly of a freight zeppelin.

Jump into the hangar, dive to the balloon regatta and leap twice up the wings before the low passes.
The weather station splits the way home into a short climb and a wind-assisted mail run.
"""
from math import atan2, degrees, tau

import numpy as np

from ..track import JumpSpec, RoadSpec, Track
from .thunderhead_art import GOLD, IVORY, MINT, RED, Y, Paint, light, pose, sound, windsock, windsock_parts
from .thunderhead_flights import flights
from .thunderhead_port import aprons, clouds, dirigible, fleet, tower

# Flight chart in game metres (x, z, altitude, model half width). The zero bearing is east along the grid.
CHART = (
    (0, 0, 20, 7.5), (70, 0, 20, 7.5), (123, 1, 24, 7.5), (167, 23, 33, 8), (178, 62, 42, 8),
    (159, 108, 53, 7.5), (174, 151, 63, 7.5), (215, 168, 73, 8), (243, 185, 80, 8),
    # Level off above the last turn. The landing fans out, then narrows again at the ship's mouth.
    (251, 220, 86, 8), (251, 239, 87, 8.5), (251, 260, 87, 10), (251, 290, 87, 14),
    (251, 316, 88.5, 11), (251, 341, 90, 7.5), (251, 398, 90, 7.5), (242, 460, 90, 8),
    (254, 523, 90, 8), (251, 568, 90, 7.5), (251, 608, 83, 7.5), (241, 648, 70, 8),
    (207, 667, 57, 8), (165, 658, 44, 7.5), (118, 643, 37, 7.5), (77, 643, 37, 7.5),
    (20, 643, 37, 7.5), (-38, 643, 37, 7.5), (-78, 639, 37, 7.5), (-110, 616, 43, 8),
    # Climb between level kickers, then descend under the biplanes.
    (-125, 577, 50, 8), (-125, 545, 52, 8.5), (-125, 522, 52, 10), (-125, 489, 53, 14),
    (-125, 458, 59, 11), (-125, 426, 64, 8.5), (-125, 402, 64, 10), (-125, 367, 64, 14),
    (-125, 333, 62.5, 12), (-125, 291, 51, 11), (-125, 250, 40, 11), (-125, 215, 31, 11),
    (-125, 190, 28, 10), (-124, 173, 27, 8),
    (-112, 145, 27, 8), (-81, 140, 27, 8), (-46, 169, 27, 7.5), (-16, 198, 27, 7.5),
    (20, 206, 27, 7.5), (54, 205, 27, 7.5), (82, 182, 27, 8), (76, 138, 25, 8),
    (48, 98, 22, 7.5), (10, 81, 20, 7.5), (-43, 81, 20, 7.5), (-85, 75, 20, 8),
    (-104, 50, 20, 8), (-99, 20, 20, 8), (-73, 2, 20, 7.5), (-39, 0, 20, 7.5),
)
MAIL = ((-124, 173), (-119, 147), (-93, 120), (-57, 116), (-24, 135), (-3, 171), (21, 195), (54, 205))


def _zone(a: int, b: int, name: str) -> tuple:
    return 'Main', tuple(2*v for v in CHART[a][:2]), tuple(2*v for v in CHART[b][:2]), name


class Thunderhead(Track):
    name = 'thunderhead'
    title = 'Thunderhead'
    prefix = 'TH'
    centre = (120, 575)
    terrain_min = (-1080, -720)
    terrain_size = (2400, 2600)
    cell = 20
    sky_radius = 2200
    roads = (RoadSpec('Main', [(x*2, y*2, z*2) for x, z, y, _ in CHART], 7.5, 1.72,
                      widths=tuple(p[3] for p in CHART)),
             RoadSpec('Post', [(x*2, 54, z*2) for x, z in MAIL], 6.3, 1.15, zone='post', route='Route 1 (air mail)'))
    zones = (_zone(4, 14, 'sail'), _zone(14, 18, 'bay'), _zone(18, 23, 'rigging'),
             _zone(23, 27, 'moorings'), _zone(27, 41, 'wing'), _zone(41, 50, 'forecast'),
             _zone(52, 54, 'beacons'))
    jumps = tuple(JumpSpec('Main', (x*2, z*2), gap=8.75, lip=1.5, lip_far=0, ramp=12, drop=(y-5)*2)
                  for x, z, y, _ in (CHART[11], CHART[31], CHART[35]))
    stilt_zones = ('country', 'sail', 'bay', 'rigging', 'moorings', 'wing', 'forecast', 'beacons', 'post', 'ramp', 'gap')
    bridge_piers = ''
    surfaces = {'country': 'Runway', 'sail': 'Silk', 'bay': 'Hold', 'rigging': 'Silk', 'moorings': 'Hold',
                'wing': 'Wing', 'ramp': 'Wing', 'forecast': 'Runway', 'post': 'Silk', 'beacons': 'Wing',
                'bridge_deck': 'Plate', 'bridge_walk': 'Plate'}
    fade_surfaces = ('Runway', 'Silk', 'Hold', 'Wing')
    surface_across = {'Runway': 16, 'Silk': 15, 'Hold': 14, 'Wing': 15}
    surface_physics = {'Hold': 'Wood'}
    runoff_material = 'Plate'
    runoff_physics = 'Road'
    runoff_zones = {'ramp': 1.72}
    open_zones = {'moorings': 0, 'beacons': 0}
    # Carry the same line across the takeoff and landing, even as the deck gets wider.
    line_widths = {'sail': 10, 'bay': 7, 'wing': 10, 'ramp': 10, 'gap': 10}
    barrier_styles = {'country': 'rail', 'sail': 'rope', 'bay': 'woodrail', 'rigging': 'rope',
                      'wing': 'wall', 'ramp': 'wall', 'forecast': 'rail', 'post': 'rope'}
    curb_zones = ('forecast',)
    ground_materials = ('Cloudbank',)
    unity = {'sky': 'th_sky', 'sun': [41, 143, 0], 'sunColor': [1, .95, .82], 'sunIntensity': 1.27,
             'fill': [26, -48, 0], 'fillColor': [.56, .76, 1], 'fillIntensity': .24,
             'ambientSky': [.62, .8, 1], 'ambientEquator': [.57, .68, .87], 'ambientGround': [.45, .54, .7],
             'fog': [.74, .88, .98], 'fogDensity': .00245, 'renderDistance': 380, 'killHeight': 10}

    def natural(self, xz: np.ndarray) -> np.ndarray:
        x, z = xz.T
        return -47 + 11*np.cos(x/44+z/62) + 10*np.sin(z/31-x/87)

    def ground_uv(self, slot, p, n) -> tuple:
        return p[0]/64, p[2]/64

    def decorate(self, ctx) -> None:
        ctx.layout.update(lighting={'minimum': .14, 'sunShadowStrength': .76, 'indirectIntensity': .82,
                                    'unbaked': '*Terrain_*|Cloud*|Fleet*|Turbine*|Envelope*|Gust*'},
                          bakedLights=[], sounds=[], movers=[], zones=[], noShadow=['Cloud', 'Gust'])
        ctx.models['th_movers'] = windsock_parts()
        airfield(ctx)
        wind(ctx)
        dirigible(ctx)
        aprons(ctx)
        tower(ctx)
        fleet(ctx)
        clouds(ctx)
        flights(ctx)


def airfield(ctx) -> None:
    road = ctx.world.main
    mesh = Paint('RunwayLights')
    for i, d in enumerate(range(-48, 204, 9)):
        c, r, f = pose(road, d)
        for side in (-1, 1):
            q = c + r*side*(road.barrier_at(2*d)/2 + .12)
            if i % 5 == 2 and d > 0:
                windsock(ctx, mesh, q, f, .86)
            else:
                mesh.block(q+Y*.57, r*.18, Y*.81, f*.19)
                mesh.lamp(q+Y*1.52, MINT if d < 0 else GOLD, .39)
                if i % 5 == 3:
                    light(ctx, q+Y*2.1-r*side, (.35, .89, 1), 8, 3)
    for d in (-30, 24):
        c, r, f = pose(road, d)
        for k in (-5, -4, -3, -2, 2, 3, 4, 5):
            mesh.block(c+r*k+Y*.02, r*.3, Y*.01, f*3.1, IVORY)
    ctx.details.append(mesh)
    # The suspension lines run diagonally above the exposed stretches. Keep the centre clear for the camera.
    for a, b, name in road.zones:
        if name not in ('sail', 'rigging'):
            continue
        mesh = Paint(f'Stays_{name}')
        for d in np.arange(a/2+14, b/2-14, 31):
            if any(abs(d-j.centre/2) < 20 for j in ctx.world.jumps):
                continue
            c, r, f = pose(road, d)
            for side in (-1, 1):
                foot = c + r*side*(road.barrier_at(2*d)/2+.14)
                top = foot + Y*10
                mesh.stay(foot-Y*.6, top, .31)
                mesh.lamp(top, RED, .66)
                for delta in (-14, 14):
                    q, right, _ = pose(road, d+delta)
                    q += side*right*road.barrier_at(2*(d+delta))/2
                    mesh.stay(q, top, .11, IVORY)
        ctx.details.append(mesh)
    mesh = Paint('WingTips')
    for d in (lip for jump in ctx.world.jumps for lip in (jump.a, jump.b)):
        c, r, f = pose(road, d/2)
        for side in (-1, 1):
            q = c + r*side*road.barrier_at(d)/2
            mesh.block(q+Y*2.7, r*.37, Y*3.1, f*.42, RED)
            for h in (1, 3, 5):
                mesh.block(q+Y*h, r*.4, Y*.48, f*.45, IVORY)
            mesh.lamp(q+Y*6.12, GOLD, .76)
            light(ctx, q+Y*5.7-r*side, reach=11)
    ctx.details.append(mesh)


def wind(ctx) -> None:
    """Put the wind indicators on the upwind rail of each crosswind and along the mail chute."""
    masts = Paint('WindMasts')
    for road in ctx.world.roads:
        if road.shortcut:
            # Linked chutes along the delivery route, broken before each bend.
            pockets = [(d, 0, 8, 10, 0, 8) for d in (68, 79, 90, 101, 135, 146, 157, 168, 183, 194)]
        else:
            # Distance, lateral offset, width, length, crosswind direction, speed in game metres per second.
            pockets = [(63, -3, 4.7, 29, 0, 7), (123, 3, 4.9, 20, 0, 7), (229, -2.6, 5.1, 18, 0, 6),
                       (310, 2.45, 6.8, 15, -1, 3), (405, -2.45, 6.8, 16, 1, 3.2),
                       (828, 2.5, 6.8, 17, -1, 3.5), (954, -2.5, 6.8, 14, 1, 3.5),
                       # Skirt the moorings for a longer tailwind or cut between the baskets.
                       (1052, -10.8, 5, 22, 0, 7), (1088, 11.6, 5, 27, 0, 8), (1141, -10.2, 5, 22, 0, 7),
                       (1239, 2.34, 5.8, 15, 0, 5), (1385, -3, 5.8, 16, 0, 6),
                       (1779, -2.8, 5, 15, -1, 2.5), (1950, -2.5, 6.8, 15, 1, 3),
                       (2036, 2.55, 5.4, 12, 0, 5), (2102, -8.7, 4, 12, 0, 6),
                       (2130, 13.2, 4, 13, 0, 7), (2274, 2.5, 5.1, 15, 0, 6)]
        for d, offset, width, length, cross, speed in pockets:
            gust(ctx, road, d, offset, width, length, cross, speed)
            if cross or road.shortcut and d in (79, 157):
                c, r, f = pose(road, d)
                side = -cross if cross else 1
                foot = c + side*r*(road.barrier_at(2*d)/2+.14)
                windsock(ctx, masts, foot, r*cross if cross else f, 1.)
    ctx.details.append(masts)


def gust(ctx, road, d, offset, width, length, cross, speed) -> None:
    """Curve translucent wisps through the box, with one texture cycle per second of actual drift."""
    c, r, f = pose(road, d)
    direction = r*cross if cross else f
    w, l = (length, width) if cross else (width, length)
    centre = c + r*offset
    rise = abs(road.spline.point(d*2+length)[1] - road.spline.point(d*2-length)[1])/2
    ctx.layout['zones'].append({'kind': 'Push', 'centre': (centre*2+Y*2).tolist(), 'size': [w*2, 8+rise*2, l*2],
                                'yaw': degrees(atan2(direction[0], direction[2])), 'value': speed})
    if not road.shortcut or d in (79, 157):
        sound(ctx, centre+Y, volume=.47, fade=32)
    mesh = Paint(f'Gust_{road.name}_{d}')
    # Roll the ribbons in a loose helix around each stream. Stagger the strokes so the
    # translucent crests never form a sheet across a driver's view. V grows downwind.
    t = np.linspace(0, 1, 17)
    taper = .04 + .96*np.sin(np.pi*t)**.65
    slot = mesh.slot('TH_Gust')
    along = (t-.5)*l
    for i, lane in enumerate((-.38, -.2, 0, .22, .39)):
        phase = i*2.4 + d*.31
        angle = tau*t + phase
        across = w*lane + np.cos(angle)*.49
        station, lateral = (across, cross*along) if cross else (along, across)
        slope = (road.spline.point((d+station)*2)[:, 1]/2-c[1])[:, None]
        height = (1.52 + .44*np.sin(angle) + .27*(i%3-1))[:, None]
        path = centre + station[:, None]*f + lateral[:, None]*r + (slope+height)*Y
        tilt = (f if cross else r)*np.cos(angle[:, None])*.7 + Y
        edge = tilt * (.52*taper[:, None])
        for k, v in enumerate(t*l/speed + phase):
            a = mesh.vertex((path[k]-edge[k])*2, uv=(0, v))
            b = mesh.vertex((path[k]+edge[k])*2, uv=(1, v))
            if k:
                mesh.quad(slot, a-2, a, b, b-2)
    ctx.details.append(mesh)


TRACK = Thunderhead()
