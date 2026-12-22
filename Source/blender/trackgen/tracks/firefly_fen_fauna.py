# myoo-ignore: comments-in-file-header
"""Bullfrogs spring across pairs of pads; shoals of lantern flies eddy under the willow."""
from math import atan2, cos, sin, tau

import numpy as np

from ..meshdata import MeshData
from .firefly_fen_models import GOLD, RUBY, UV, X, Y, Z, frog, turn


def lily(mesh, point, right, forward, size) -> None:
    r, f = right * size, forward * size
    mesh.flat_quad(mesh.slot('FF_Lily'), (point-r-f, point-r+f, point+r+f, point+r-f), UV)


def leap(ctx, mesh, station, side, period, collider) -> None:
    """Keep both leaves inside the rails and the apex below the willow ribs."""
    road = ctx.world.main
    s = road.spline
    d = station * 2
    c, r, f = s.point(d) + Y*.065, s.right(d), s.tangent(d)
    yaw = atan2(f[0], f[2])
    reach = float(road.half_at(d)) - 4.9
    apex = 7.4 if road.zone(d) == 'vault' else 9.5
    for sign in (-1, 1):
        lily(mesh, c + r * reach * sign, r*sign, f*sign, 5)
    keys = []
    for i in range(2):
        start = i * period/2
        sign = side * (-1)**i
        # Crouch and turn to the next lily before springing across.
        for dt, turn, scale in ((0, -.38, 1), (.32, 0, 1), (period/2-1.42, .38, 1), (period/2-1.2, .38, .91)):
            rot = (yaw + sign*turn)/2
            keys.append([start+dt, *(c + sign*r*reach), 0, sin(rot), 0, cos(rot), scale])
        for j in range(1, 12):
            t = j/12
            q = c + r*sign*reach*(1-2*t) + Y*(4*apex*t*(1-t))
            rot = (yaw + sign*.38)/2
            keys.append([start+period/2-1.2+1.2*t, *q, 0, sin(rot), 0, cos(rot), 1])
    ctx.layout['movers'].append({'name': f'Bullfrog {station}', 'model': 'ff_movers', 'object': 'Bullfrog',
                                 'keys': keys, 'period': period, 'hazard': 'Touch', 'aiAvoids': True,
                                 'collider': collider, 'sound': 'ff_croak.ogg', 'soundAt': period/2-1.91,
                                 'soundVolume': .93, 'soundRange': [8, 64]})


def _flight(mesh, path, phase, radius, color, offset=0) -> None:
    """One UV turn along a flight. Fade the ends before the scrolling spot wraps."""
    prev = None
    # Crop the black margins of the glow to limit transparent overdraw.
    up = Y*radius*.7
    for i, p in enumerate(path):
        t = i / (len(path)-1)
        tint = color * sin(t*np.pi)**2
        pair = [mesh.vertex(p + offset + up*side, -Z, (phase+t, .5+.35*side), col=tint)
                for side in (-1, 1)]
        if prev:
            mesh.quad(0, prev[0], prev[1], pair[1], pair[0])
        prev = pair


def swarm(seeds: np.ndarray, variant: int) -> MeshData:
    """Three flights ripple through a shoal. Their sparks, wings and wakes share one additive pass."""
    mesh = MeshData(f'LanternFlies{variant}', ['FF_Halo'])
    for i, (x, y, z, size) in enumerate(seeds):
        group = i % 3
        sign = (-1)**(group+variant)
        centre = X*(6.8*x-3.4) + Y*(2.4*y-1.2 + (group-1)*1.7) + Z*(3*z-1.5 + (group-1)*3)
        across = X*sign + Z*(z-.5)
        radius = 1.5 + size*.84
        path = [centre + across*(t*radius) + Y*(t*(y-.5)*1.25 + .42*cos(3*t+i))
                for t in (-1, -.5, 0, .5, 1)]
        phase = .37*variant + .31*group + i*.064 + x*.11
        # The bright head leaves two diminishing amber afterimages along the same curve.
        _flight(mesh, path, phase, radius, np.array([1, .73 + .27*z, .38 + size*.62]))
        _flight(mesh, path, phase+.095, radius*.7, np.array([.34, .16, .03]))
        _flight(mesh, path, phase+.2, radius*.44, np.array([.15, .06, .01]))
        if i < 6:
            for side in (-1, 1):
                _flight(mesh, path, phase, radius*.53, np.array([.32, .54, .97]),
                        (X*side + Y)*radius*.17)
    return mesh


def _shoal(ctx, road, station, offset, scale) -> None:
    """Drift and rise as a group while the individual lights move along their own paths."""
    s = road.spline
    d = station*2
    f, r, c = s.tangent(d), s.right(d), s.point(d)
    yaw = atan2(f[0], f[2])
    i = len(ctx.layout['movers'])
    centre = c + r*offset + Y*(5.6*scale + 1)
    keys = []
    for k in range(16):
        a = tau*k/16 + i
        q = centre + scale*(r*1.9*cos(a) + Y*1.15*sin(2*a) + f*2.2*sin(a))
        rot = (yaw + .32*sin(a))/2
        keys.append([k*.375, *q, 0, sin(rot), 0, cos(rot), scale])
    ctx.layout['movers'].append({'name': f'Shoal {i}', 'object': f'LanternFlies{i%3}', 'model': 'ff_movers',
                                 'period': 6, 'keys': keys})
    if road.zone(d) in ('flats', 'pond', 'beds'):
        ctx.layout['bakedLights'].append({'pos': centre.tolist(), 'color': [1, .67, .12],
                                          'range': 7, 'intensity': 3.4})


def _fireflies(ctx) -> None:
    """Follow the banks closely, then thread the gaps between the lamps in both tunnels."""
    road = ctx.world.main
    for i, d in enumerate((13, 47, 86, 118, 144, 163, 183, 197, 213, 232, 249, 265, 286, 317, 336, 367,
                           387, 405, 433, 468, 489, 513, 547, 572, 613, 671, 726, 772, 835, 904, 972, 1008,
                           1296, 1322, 1347, 1363, 1387, 1408, 1430, 1447, 1484, 1510, 1545, 1580,
                           1603, 1636, 1661, 1717, 1756, 1793, 1825, 1862, 1906, 1965, 2003)):
        _shoal(ctx, road, d, (-1)**i * (11.5 + 2*cos(i)), 1 + .14*sin(2*i))
    for i, d in enumerate((159, 192, 223, 246, 260, 331, 379, 411, 482, 538)):
        _shoal(ctx, road, d, (-1)**i * (32 if d < 300 else 25), .81)
    a, b = next((a, b) for a, b, name in road.zones if name == 'vault')
    for i in range(0, 32, 2):
        station = (a + (b-a)*(i+.5)/32)/2
        if abs(station-1191) > 10:
            _shoal(ctx, road, station, (-1)**(i//2)*7.8, .77)
    for i, d in enumerate(range(104, 229, 22)):
        _shoal(ctx, ctx.world.shortcuts[0], d/2, (-1)**i*5.7, .69)


def pots_on_lines(ctx) -> None:
    """Hoist the heavy lamps out of one lane. The rope reels into the hollow head of the jib."""
    load = MeshData('FishingLamp', [])
    turn(load, 'Paint', Y*.06, [(0, 0), (0, 3.08), (.8, 3.38), (1.35, 2.92)], RUBY, 12)
    turn(load, 'Lantern', Y*.06, [(1.31, 2.94), (3.4, 3.66), (5.4, 2.94)], sides=12, repeat=6)
    turn(load, 'Paint', Y*.06, [(5.35, 3.06), (5.8, 3.78), (6.6, 1.12), (7.5, 0)], GOLD, 12)
    rope = MeshData('LiftLine', [])
    rope.box(rope.slot('FF_Rope'), Y*12.98, X*.23, Y*6.23, Z*.23, uv_scale=2)
    ctx.models['ff_movers'].extend((load, rope))
    s = ctx.world.main.spline
    for station, side in ((987, -1), (1694, 1), (1931, -1)):
        mesh = MeshData(f'FishingJib_{station}', [])
        d = station*2
        c, r, f = s.point(d), s.right(d)*side, s.tangent(d)
        yaw = atan2(f[0], f[2]) / 2
        foot = c+r*(ctx.world.main.barrier_at(d)+1.55)
        hub = c+r*10
        wood = mesh.slot('FF_Wood')
        mesh.box(wood, foot, r*1, Y*23, f*1.1, uv_scale=4)
        mesh.box(wood, (foot+hub)/2+Y*20, (foot-hub)/2+r*2, Y*.96, f*.91, uv_scale=4)
        mesh.beam(wood, foot+Y*13, hub+r*3+Y*19, 1, 0, 1.32, 4)
        turn(mesh, 'Root', hub, [(18, .38), (18, 1.85), (19, 1.62), (29, 1.38)], sides=10)
        turn(mesh, 'Paint', hub, [(29, 2.67), (32, 0)], RUBY)
        turn(mesh, 'Lantern', hub, [(21, 1.68), (27, 1.68)], repeat=4)
        ctx.details.append(mesh)
        # One stroke covers the arm's mouth for the full travel. Only the lamp hits a kart.
        keys = [[t, *(hub + Y*h), 0, sin(yaw), 0, cos(yaw)] for t, h in (
            (0, .13), (1.25, .13), (1.5, 2.7), (1.99, 8.8), (2.19, 9.4), (3.29, 9.4),
            (3.56, 8.4), (3.85, 5.2), (4.11, .13), (4.2, .4), (4.34, .13))]
        for part in (load, rope):
            mover = {'name': f'{part.name} {station}', 'model': 'ff_movers', 'object': part.name,
                     'period': 4.6, 'keys': keys}
            if part is load:
                mover.update(hazard='Stomp', aiAvoids=True, collider=[6.64, 7.24, 6.64],
                             sound='ff_hoist.ogg', soundAt=3.33, soundVolume=.74, soundRange=[6, 52])
            ctx.layout['movers'].append(mover)


def animate(ctx) -> None:
    bullfrog = frog()
    seeds = ctx.rng.random((17, 4))
    ctx.models['ff_movers'] = [bullfrog, *(swarm(seeds, i) for i in range(3))]
    ctx.layout['movers'] = []
    pots_on_lines(ctx)
    mesh = MeshData('LilyLandings', [])
    # The scene centres the box on the model bounds. Include the toe tips and both eyes.
    collider = np.ptp(bullfrog.v, axis=0).tolist()
    for station, side, period in ((349, 1, 5.2), (453, -1, 4.8), (531, 1, 5.6), (1191, -1, 5.2)):
        leap(ctx, mesh, station, side, period, collider)
    ctx.details.append(mesh)
    _fireflies(ctx)
