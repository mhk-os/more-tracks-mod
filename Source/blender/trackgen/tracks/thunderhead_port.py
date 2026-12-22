# myoo-ignore: comments-in-file-header
"""The air harbour: a through-hangar, balloon moorings, cloud banks and the forecasting station."""
from math import cos, sin, tau

import numpy as np

from ..meshdata import MeshData
from ..roads import RUNOFF_DROP, samples
from ..track import smooth
from .thunderhead_art import (
    BLUE, GOLD, IRON, IVORY, MINT, NAVY, PINK, RED, UV, WINDOW, X, Y, Z, Paint,
    balloon, light, pose, sound, windsock, xyz,
)
from .thunderhead_flights import cargo


def dirigible(ctx) -> None:
    mesh = Paint('Envelope')
    road = ctx.world.main
    a, b = next((lo/2, hi/2) for lo, hi, name in road.zones if name == 'bay')
    origin = pose(road, a)[0] + Y*5
    gores = (IVORY, IVORY, RED, GOLD, BLUE, BLUE, IVORY, RED)
    profile = [(0, 14), (3, 17), (8, 21), (16, 25), (30, 30), (40, 32), (55, 34),
               (85, 36), (140, 36), (169, 34), (181, 32), (200, 28), (214, 24), (222, 19), (227, 14)]
    mesh.turn(origin, Z, X, profile, [GOLD, NAVY, RED, gores, IVORY, RED, gores, gores, gores, GOLD,
                                    RED, gores, NAVY, GOLD], 32, 'TH_Skin', caps=False)
    for side in (-1, 1):
        # Stabiliser fins, striping at the tips, a passenger pod and underslung prop nacelles.
        for axis in (X, Y):
            c = origin + Z*194 + axis*side*35
            u = np.cross(axis, Z)
            wing = axis*side*14 + Z*9
            mesh.block(c, wing, u*1.6, Z*16, RED)
            mesh.block(c+wing*.73, wing*.11, u*1.68, Z*16.1, IVORY)
        pod = origin + X*side*33 + Z*96 - Y*9
        mesh.turn(pod, Z, X, [(-42, 2), (-36, 5), (28, 5), (34, 3)], [RED, NAVY, GOLD])
        for dz in range(-30, 30, 6):
            mesh.block(pod + X*side*4.85 + Z*dz, X*.15, Y*1.54, Z*1.86, GOLD, 'TH_Lamp')
        for dz in (38, 156):
            core = origin + X*side*31 - Y*18 + Z*dz
            mesh.stay(core, core-X*side*16+Y*6, 1.8, NAVY)
            mesh.turn(core, Z, X, [(-11, 3.5), (-9, 4.7), (0, 5), (7, 4.3), (10, 2)], [GOLD, RED, IVORY, NAVY])
            mesh.turn(core, Z, X, [(-11.1, 3.25), (-11, 3.25)], [NAVY], 16)
            for i in range(6):
                direction = X*sin(i*tau/6)+Y*cos(i*tau/6)
                mesh.block(core-Z*11.36+direction*1.6, direction*1.46, np.cross(Z, direction)*.36, Z*.25, IRON)
            mesh.lamp(core-Z*11.8, MINT, .99)
    ctx.details.append(mesh)
    for d, facing in ((a, 1), (b, -1)):
        c, r, f = pose(road, d)[0], X*facing, Z*facing
        frame = Paint(f'Mouth{round(c[2])}')
        for side in (-1, 1):
            p = c+r*side*10
            frame.block(p+Y*4, r*1.62, Y*8, f*1.28, NAVY)
            for h in range(1, 11, 2):
                frame.block(p+Y*h, r*1.65, Y*.45, f*1.31, GOLD if h%4 == 1 else RED)
            frame.lamp(p+Y*12.55, MINT, .95)
        frame.block(c+Y*11.74, r*12.6, Y*2.83, f*1.38, NAVY)
        frame.sign(c+Y*11.92-f*1.64, r, f, 12.22)
        light(ctx, c+Y*8-f*3, (.56, .9, 1), 17, 7)
        sound(ctx, c, 'radial', volume=.32, fade=51)
        ctx.details.append(frame)
    # The roof, ribs and lamps follow the bends of the service road, not the long axis of the ship.
    frames = np.linspace(a+2, b-2, 17)
    for i, d in enumerate(frames):
        c, r, f = pose(road, d)
        mesh = Paint(f'Hold{i:02}')
        beam = 10.1 if i in (0, 16) else 12.5
        for side in (-1, 1):
            post = c+r*side*beam
            mesh.block(post+Y*5.7, r*.46, Y*7.55, f*.58, IRON)
            mesh.stay(post+Y*7, post-r*side*4+Y*12.5, .47, GOLD)
            mesh.block(post+Y*1.2, r*.57, Y*1.36, f*.72, RED)
            if 1 <= i < 16:
                for j in range((2*i+side)%3+1):
                    mesh.crate(c+r*side*9.7 + f*(j*2.42-4.1)-Y*.92, r, f, 1.17)
        mesh.block(c+Y*12.52, r*(beam+.4), Y*.51, f*.65, IRON)
        mesh.block(c+Y*11.4, r*4.5, Y*.64, f*.66, NAVY)
        glow = MINT if i%4 == 1 else GOLD
        mesh.block(c+Y*10.67, r*4.21, Y*.23, f*.46, glow, 'TH_Lamp')
        light(ctx, c+Y*9.8, (.28, .9, 1) if i%4 == 1 else (1, .61, .22), 21, 14)
        if i:
            last, right, _ = pose(road, frames[i-1])
            for side in (-1, 1):
                p, q = last+right*side*13, c+r*side*13
                mesh.face((last-Y*.92, c-Y*.92, q-Y*.92, p-Y*.92)[::side], IRON)
                for low, high, colour in ((-.92, 3, NAVY), (3, 6, WINDOW), (6, 13, BLUE)):
                    mesh.face((p+Y*low, p+Y*high, q+Y*high, q+Y*low)[::-side], colour)
                mesh.stay(p+Y*3, q+Y*3, .15, IVORY)
                mesh.stay(p+Y*6, q+Y*6, .15, IVORY)
            mesh.face((last-right*13+Y*13, last+right*13+Y*13, c+r*13+Y*13, c-r*13+Y*13), NAVY)
        ctx.details.append(mesh)
    for i, d in enumerate((a+62, b-56)):
        mesh = Paint(f'Freight{i}')
        c, _, _ = pose(road, d)
        cargo(ctx, mesh, c, i, 1 if i == 0 else -1)
        ctx.details.append(mesh)


def _pylon(ctx, mesh: Paint, c, scale: float, colour, moored: bool) -> None:
    profile = [(-.6, 1.75), (.4, 1.75), (.65, 1.26), (3, .93), (3.4, 1.36), (4.1, 1.36), (4.3, .92)]
    mesh.turn(c, Y, X, [(h*scale, r*scale) for h, r in profile], [NAVY, GOLD, colour, NAVY, IVORY, GOLD])
    mesh.lamp(c+Y*4.92*scale, colour, .79*scale)
    light(ctx, c+Y*5*scale, (1, .55, .14) if moored else (.29, .76, 1), 11, 6)
    wall = ctx.walls[0]
    for i in range(12):
        points = [c+(X*cos(a)+Z*sin(a))*1.65*scale for a in (i*tau/12, (i+1)*tau/12)]
        p, q = points
        wall.flat_quad(0, np.array([p-Y, p+Y*5*scale, q+Y*5*scale, q-Y])*2, UV)
    if moored:
        basket = c+Y*(8.4*scale)
        for k in (-1, 1):
            mesh.stay(c+Y*4*scale+X*k*scale, basket+X*k*scale, .1)
        balloon(mesh, basket, scale, colour, GOLD)


def _paving(mesh, drive, inner, outer, side) -> None:
    strip = []
    for p, q in zip(inner, outer):
        vi = mesh.vertex(p*2, uv=(p[0]/5, p[2]/5)), drive.vertex(p*2)
        vo = vi if np.linalg.norm(q-p) < .001 else (mesh.vertex(q*2, uv=(q[0]/5, q[2]/5)), drive.vertex(q*2))
        strip.append((vi, vo))
    for (a, b), (c, d) in zip(strip, strip[1:]):
        for k, (part, slot) in enumerate(((mesh, mesh.slot('TH_Plate')), (drive, 0))):
            face = list(dict.fromkeys((a[k], c[k], d[k], b[k])[::side]))
            if len(face) == 4:
                part.quad(slot, *face)
            elif len(face) == 3:
                part.tri(slot, *face)


def aprons(ctx) -> None:
    """Taper the aprons back to the exact rail endpoints. The deck, tire contact and fall floor use the same rings."""
    road, g = ctx.world.main, ctx.world.track.size
    drive = ctx.collision['Road'] = MeshData('ApronRoad', ['COL'])
    floor = ctx.collision['Drop'] = MeshData('ApronDrop', ['COL'])
    ctx.walls.append(MeshData('Bollards', ['COL']))
    rings = samples(road)
    for a, b, name in road.zones:
        if name not in road.open:
            continue
        moored = name == 'moorings'
        size = 25.5 if moored else 18.5
        mesh = Paint(f'Apron_{name}')
        ds = rings[(rings >= a) & (rings <= b)]
        c = road.spline.point(ds)/2 - Y*RUNOFF_DROP*g/2
        r = road.spline.right(ds)
        half = (road.barrier_at(ds)+.6*g)/2
        extra = (size-half)*smooth(np.minimum(ds-a, b-ds)/(70 if moored else 46))
        for side in (-1, 1):
            inner = c + r * (half*side)[:, None]
            outer = c + r * ((half+extra)*side)[:, None]
            _paving(mesh, drive, inner, outer, side)
            for i in range(len(ds)-1):
                p, q = outer[i], outer[i+1]
                mesh.face((p-Y, p, q, q-Y)[::side], NAVY)
                fall = (c[i], c[i+1], q+r[i+1]*side*24, p+r[i]*side*24)[::side]
                floor.flat_quad(0, (np.asarray(fall)-Y*3)*2, UV)
            mesh.wall_run(0, outer*2, .5, -.48, .53, 5)
            for i in range(4, len(ds)-3, 6):
                mesh.lamp(outer[i]+Y*.38, GOLD if moored else MINT, .42)
        # Each offset leaves a clear outside lane and room for a diagonal between two staggered rows.
        placements = ((.17, 10.9), (.24, -15), (.38, 17), (.52, -10.8), (.62, 10.3), (.72, -17.5), (.8, 13)) if moored else (
            (.22, -9.5), (.32, 12), (.48, -12.4), (.56, 9.3), (.68, -9.5), (.76, 12))
        for i, (fraction, lat) in enumerate(placements):
            pos, right, _ = pose(road, (a+(b-a)*fraction)/2)
            _pylon(ctx, mesh, pos+right*lat-Y*.016, .9+.18*(i%3), (RED, BLUE, MINT, PINK)[i%4], moored)
        ctx.details.append(mesh)


def tower(ctx) -> None:
    for x, z, y, angle, label in ((61, -22, 21, 1.99, 'Tower'), (-67, 175, 27, -2.35, 'WeatherStation'),
                                (27, 159, 27, 1.65, 'PostOffice')):
        mesh = Paint(label)
        foot = xyz(x, y, z)
        f = X*sin(angle)+Z*cos(angle)
        r = np.cross(Y, f)
        mesh.turn(foot, Y, X, [(-60, 4.6), (-3, 4), (0, 6), (3, 6), (13, 3.7), (15, 8), (16, 8),
                               (21, 9), (22, 9.5), (23, 8), (25, 4)],
                  [IRON, NAVY, RED, (IVORY, RED), NAVY, GOLD, WINDOW, NAVY, GOLD, RED], 16)
        for i in range(16):
            a = tau*i/16
            u = X*cos(a) + Z*sin(a)
            mesh.stay(foot+Y*15.8+u*7.98, foot+Y*21.5+u*9.17, .19, IVORY)
        mesh.stay(foot+Y*23, foot+Y*32, .26)
        if label == 'WeatherStation':
            mesh.turn(foot, Y, X, [(24, 2.5), (26, 4.51), (29, 4.51), (31, 3.4), (32, 1.4)], [IVORY], 12)
            mesh.lamp(foot+Y*32.5, RED, .7)
        else:
            mesh.lamp(foot+Y*32, RED, .85)
            if label == 'Tower':
                mesh.block(foot+Y*10-f*4, r*2.5, Y*1.23, f*1.78, NAVY)
                mesh.sign(foot+Y*10-f*5.78, r, f, 9.4)
            else:
                windsock(ctx, mesh, foot+Y*24, X, 1.3)
        ctx.details.append(mesh)


def fleet(ctx) -> None:
    for i, (x, y, z, size) in enumerate(((-20, 12, 31, 1.25), (94, 29, 34, 1.25), (159, 8, -24, 2),
                                         (205, 38, 75, 1.6), (117, 22, 105, 1.6), (198, 61, 206, 1.2),
                                         (290, 62, 225, 2.2), (303, 78, 312, 1.8), (198, 62, 550, 2.5),
                                         (292, 63, 601, 1.8), (270, 48, 703, 2.3), (185, 49, 705, 1.4),
                                         (146, 17, 596, 2.3), (116, 35, 709, 2.1), (59, 49, 693, 1.6),
                                         (80, 14, 600, 2.3), (27, 21, 572, 2.2), (-28, 44, 709, 1.9),
                                         (-66, 30, 588, 1.3), (-122, 34, 679, 2.1), (-158, 29, 588, 1.85),
                                         (-95, 40, 522, 1.4), (-171, 53, 401, 1.3), (-69, 14, 333, 2),
                                         (-167, 19, 73, 1.5), (-116, 12, -38, 2.2), (-44, 18, -32, 1.3))):
        mesh = Paint(f'Fleet{i}')
        balloon(mesh, xyz(x, y, z), size, (RED, BLUE, GOLD, MINT, PINK)[i%5], (BLUE, GOLD, IVORY)[i%3])
        ctx.details.append(mesh)


def clouds(ctx) -> None:
    """Soft-sided sunlit cumulus banks, grouped for culling like foliage."""
    road = ctx.world.main
    for i, d in enumerate(np.arange(0, road.spline.length/2, 26)):
        c, r, _ = pose(road, d)
        side = 1 if i%2 else -1
        p = c + r*side*ctx.rng.uniform(32, 98)
        p[1] = ctx.rng.uniform(-19, 3)
        mesh = Paint(f'Cloud{i}')
        for j in range(5):
            radius = ctx.rng.uniform(12, 29)
            q = p+xyz(ctx.rng.uniform(-24, 24), 0, ctx.rng.uniform(-17, 17))
            height = min(radius*.74, 15-q[1])
            profile = [(-12, .63*radius), (0, radius), (height*.47, radius*.91), (height*.84, .57*radius), (height, .19*radius)]
            mesh.turn(q, Y, X, profile, [(.41, .59, .87), (.65, .81, 1), (.83, .91, 1), (1, .98, .9)], 10, 'TH_Cloudbank')
        ctx.foliage.meshes[mesh.name] = mesh
