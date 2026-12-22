# myoo-ignore: comments-in-file-header
"""The wharf, salt flats, suspension bridge, cathedral of woven willow and mushroom beds."""
from math import atan2, cos, degrees, pi, sin, tau

import numpy as np

from ..meshdata import MeshData
from .firefly_fen_fauna import animate, lily
from .firefly_fen_models import (GOLD, JADE, RUBY, X, Y, Z, branch, house, lantern,
                                 mushroom, oval, turn, willow)

WARM = [1, .49, .15]
COOL = [.28, 1, .73]


def light(ctx, p, color=WARM, power=7, reach=14) -> None:
    ctx.layout['bakedLights'].append({'pos': p.tolist(), 'color': color, 'intensity': power, 'range': reach})


def plaque(mesh, c, r, up, badge) -> None:
    u = .5 * (badge % 2)
    v = .5 if badge < 2 else 0
    uv = [(u+x, v+y) for x, y in ((.005, .005), (.005, .495), (.495, .495), (.495, .005))]
    mesh.flat_quad(mesh.slot('FF_Signs'), (c-r-up, c-r+up, c+r+up, c+r-up), uv)


def signs(ctx, mesh) -> None:
    s = ctx.world.main.spline
    wood = mesh.slot('FF_Wood')
    for station, badge in ((27, 0), (304, 1), (420, 1), (501, 1), (650, 2), (1150, 1)):
        d = station * 2
        r, f, c = s.right(d), s.tangent(d), s.point(d)
        w = float(ctx.world.main.barrier_at(d)) + .61
        if not badge:
            for side in (-1, 1):
                mesh.box(wood, c + r*side*w + Y*6, r*.52, Y*9, f*.61, uv_scale=4)
                lantern(mesh, c + r*side*(w-2) + Y*10.4)
            mesh.box(wood, c+Y*12.6, r*(w+1.6), Y*.41, f*.6, uv_scale=4)
            mesh.box(wood, c+Y*14.75, r*8.46, Y*4.34, f*.58, uv_scale=4)
            plaque(mesh, c+Y*14.75-f*.61, r*8.2, Y*4.1, badge)
        elif ctx.world.main.zone(d) == 'vault':
            # Hang the crossing pictogram inside the arch, between two lanterns.
            for side in (-1, 1):
                mesh.box(mesh.slot('FF_Rope'), c+r*side*2.6+Y*15.65, r*.12, Y*2.13, f*.12)
            mesh.box(wood, c+Y*11.8, r*3.78, Y*2, f*.33, uv_scale=4)
            plaque(mesh, c+Y*11.8-f*.35, r*3.7, Y*1.85, badge)
        else:
            for side in (-1, 1):
                q = c + r*side*(w+3.68)
                base = ctx.terrain.surface(q[[0, 2]])[0] - .8
                height = q[1]+6.2-base
                mesh.box(wood, q+Y*(6.2-height/2), r*.35, Y*(height/2), f*.28, uv_scale=4)
                mesh.box(wood, q+Y*5.7, r*3.78, Y*2, f*.33, uv_scale=4)
                plaque(mesh, q+Y*5.7-f*.35, r*3.7, Y*1.85, badge)


def boosts(ctx, mesh) -> None:
    s = ctx.world.main.spline
    for station, offset in ((52, -6), (866, 6), (1086, -6), (1416, 28), (1841, -6)):
        d = station*2
        r, f, c = s.right(d), s.tangent(d), s.point(d)
        p = c+r*offset
        if offset > 20:
            p[1] = ctx.terrain.surface(p[[0, 2]])[0]
            slope = 0
        else:
            slope = (s.point(d+4)[1] - s.point(d-4)[1])/8
        plaque(mesh, p + Y*.075, r*3.6, (f+Y*slope)*4.3, 3)
        ctx.layout['zones'].append({'kind': 'Boost', 'centre': (p+Y*1.7).tolist(), 'size': [7.2, 4.2, 8.6],
                                    'yaw': degrees(atan2(f[0], f[2]))})


def wharf(ctx) -> None:
    road = ctx.world.main
    s = road.spline
    for i, d in enumerate(range(-61, 96, 19)):
        for side in (-1, 1):
            if (i + side) % 4 == 1:
                continue
            mesh = MeshData(f'House_{d}_{side}', [])
            u = 2*d + side*4
            p = s.point(u) + s.right(u)*side*(35 + 3*cos(i))
            p[1] = 2.45
            scale = .94+.22*sin(i + side*2)
            house(mesh, p, scale, (RUBY, JADE, (.24, .12, .62))[(i+side) % 3])
            ctx.details.append(mesh)
    mesh = MeshData('Moorings', [])
    for i, d in enumerate(range(-51, 101, 12)):
        side = (-1)**i
        r, f, p = s.right(2*d)*side, s.tangent(2*d), s.point(2*d)
        post = p + r*(road.barrier_at(2*d)+.55)
        mesh.box(mesh.slot('FF_Wood'), post, r*.34, Y*8.5, f*.34, uv_scale=3)
        mesh.box(mesh.slot('FF_Wood'), post + Y*8-r*1.5, r*2.7, Y*.3, f*.35, uv_scale=3)
        lantern(mesh, post + Y*6 - r*3)
        light(ctx, post + Y*5 - r*5)
    ctx.details.append(mesh)


def bridge(ctx) -> None:
    """The broken pier gives way to three suspended spans over the tall reed beds."""
    s = ctx.world.main.spline
    mesh = MeshData('FishingPier', [])
    wood = mesh.slot('FF_Wood')
    for side in (-1, 1):
        for i, (start, end) in enumerate(((596, 685), (739, 816), (816, 883), (883, 948))):
            cables = []
            for j, d in enumerate(np.linspace(start*2, end*2, 15)):
                p = s.point(d) + s.right(d)*side*15.3
                crown = p+Y*(10+20*((j-7)/7)**2)
                cables.append(crown)
                if j == 0 and i >= 2:
                    continue
                if 0 < j < 14:
                    h = (crown[1] - p[1])*.5
                    mesh.box(mesh.slot('FF_Rope'), p+Y*h, X*.15, Y*(h+.2), Z*.15, uv_scale=2)
                    continue
                mesh.box(wood, p-Y*3, X*1.12, Y*35, Z*1.12, uv_scale=5)
                if side == 1:
                    mesh.box(wood, crown-s.right(d)*15.3, s.right(d)*16.8, Y*1.42, s.tangent(d)*1.32, uv_scale=5)
                lantern(mesh, crown - s.right(d)*side*6 - Y*5, 2.1)
                turn(mesh, 'Paint', crown + Y*2, [(0, 2.6), (6, 0)], RUBY)
            branch(mesh, cables, [.46]*len(cables), 'Rope')
    for d in (688, 699, 716, 725):
        for side in (-1, 1):
            q = s.point(2*d) + s.right(2*d)*side*14.85
            mesh.box(wood, q-Y*16, X*.67, Y*18, Z*.67, uv_scale=4)
            oval(mesh, q+Y*2.3, (1.1, 1.31, 1.1), GOLD, 'Firefly')
    ctx.details.append(mesh)


def vault(ctx) -> None:
    """A closed arcade with a woven inner face, crossing ribs and lamps hung from the crown."""
    road = ctx.world.main
    s = road.spline
    a, b = next((a, b) for a, b, name in road.zones if name == 'vault')
    for span, ds in enumerate(np.array_split(np.linspace(a, b, 129)[:-1], 8)):
        mesh = MeshData(f'Wicker_{span}', [])
        step = (b-a)/128
        prev = None
        for i, d in enumerate([*ds, ds[-1]+step]):
            c, r, f = s.point(d), s.right(d), s.tangent(d)
            rim = []
            for k, angle in enumerate(np.linspace(0, pi, 13)):
                q = c + r*(19*cos(angle)) + Y*(20*sin(angle)-2)
                normal = -r*cos(angle) - Y*sin(angle)
                rim.append(mesh.vertex(q, normal, (k*.48, d/14)))
            if prev is not None:
                for k in range(12):
                    mesh.quad(mesh.slot('FF_Weave'), prev[k], rim[k], rim[k+1], prev[k+1])
            prev = rim
            if i % 4 or (i == 16 and span != 7):
                continue
            for sign in (-1, 1):
                arc = [c + r*(17.4*cos(t)) + Y*(19*sin(t)-2) + f*sign*3.5*sin(2*t)
                       for t in np.linspace(0, pi, 13)]
                branch(mesh, arc, [1.32 if k in (0, 12) else .71 for k in range(13)])
                mesh.card(mesh.slot('FF_Fronds'), c + r*sign*14.8 + Y*6, 8.6, 8.8, atan2(r[0], r[2]))
            side = (-1)**(span + i//4)
            q = c + r*side*6.4 + Y*12
            mesh.box(mesh.slot('FF_Rope'), q+Y*3.1, X*.14, Y*2, Z*.14)
            lantern(mesh, q, 1.24)
            light(ctx, q-Y*3, COOL if i % 8 else WARM, 10, 13)
        ctx.details.append(mesh)


def stem_collision(ctx, p, radius, height) -> None:
    collider = MeshData('Stem', ['COL'])
    rim = [p + (X*cos(a)+Z*sin(a))*radius - Y*1.2 for a in np.linspace(0, tau, 11)]
    for a, b in zip(rim, rim[1:]):
        collider.flat_quad(0, (a, a+Y*height, b+Y*height, b), ((0, 0),)*4)
    ctx.walls.append(collider)


def clearings(ctx) -> None:
    """The current runs along the inner bar. Farther on, take either side of the mushroom stems."""
    s = ctx.world.main.spline
    marsh = MeshData('ReedIslands', [])
    grove = MeshData('Mooncaps', [])
    for d, side in ((167, 1), (188, -1), (215, 1), (237, -1), (254, 1)):
        q = s.point(d*2) + s.right(d*2)*side*22.4
        q[1] = ctx.terrain.surface(q[[0, 2]])[0]
        oval(marsh, q, (4.6, 2.1, 4.6), (.57, 1, .47), 'Leaf')
        stem_collision(ctx, q, 4.28, 3.27)
        for k in range(6):
            angle = tau*k/6
            foot = q + X*2*cos(angle) + Z*2*sin(angle)
            marsh.card(marsh.slot('FF_Reeds'), foot, 3.3, 8+1.4*cos(2*angle), angle)
    for d in range(154, 272, 8):
        for side in (-1, 1):
            # Grow the giant bulrushes outside the ford, beyond even the widest playable line.
            q = s.point(2*d) + s.right(2*d)*side*48
            q[1] = ctx.terrain.surface(q[[0, 2]])[0] - .44
            for k in range(3):
                r = X*cos(k*2+d) + Z*sin(k*2+d)
                tip = q + Y*(10 + 3.2*cos(d+k)) + r*3
                branch(marsh, [q, tip], [.56, .31], 'Paint', (.28, .63, .18), 5)
                oval(marsh, tip+Y*1.67, (1.12, 3, 1.11), (.49, .15, .043), sides=6)
                oval(marsh, tip+Y*4.68, (.32, .8, .32), GOLD, 'Firefly', 5, 3)
    for d in (198, 208, 218):
        f, r, p = s.tangent(d*2), s.right(d*2), s.point(d*2)
        point = p-r*32
        point[1] = .057
        ctx.layout['zones'].append({'kind': 'Push', 'centre': (point+Y).tolist(), 'size': [13, 4, 17],
                                    'yaw': degrees(atan2(f[0], f[2])), 'value': 8})
        for offset in (-4, 0, 4):
            for side in (-1, 1):
                a = point + r*offset + f*3
                b = a - f*4 + r*side*1.67
                marsh.beam(marsh.slot('FF_Gills'), a, b, .34, 0, .05, 2)
    for i, d in enumerate((1352, 1371, 1388, 1400, 1418, 1435, 1455, 1469)):
        for j in (0, 1):
            side = (-1)**(i+j)
            reach = 20 if not j else 39
            q = s.point(2*d + j*7) + s.right(2*d + j*7)*reach*side
            q[1] = ctx.terrain.surface(q[[0, 2]])[0]
            h = 16 + 7*j + 2*cos(i)
            mushroom(grove, q, h, (RUBY, JADE, (.56, .12, .89))[(i+j) % 3])
            stem_collision(ctx, q, h*.126, h*.61)
            light(ctx, q+Y*h*.46-s.right(2*d)*side*4, COOL, 6, 11)
    ctx.details.extend([marsh, grove])


def roots(ctx) -> None:
    """The root curtain conceals the straight boards. No arrow or boost gives the mouth away."""
    mesh = MeshData('RootTangle', [])
    for x, z, h in ((-463, 43, 35), (-462, 15, 39), (-488, -55, 25), (-494, -76, 34), (-503, -97, 46),
                    (-487, -140, 27), (-481, -183, 41), (-465, -202, 25)):
        p = np.array([x, ctx.terrain.surface(np.array([x, z]))[0], z])
        willow(mesh, p, h, x)
    s = ctx.world.shortcuts[0].spline
    for d in np.arange(93, 229, 22):
        c, r, f = s.point(d), s.right(d), s.tangent(d)
        arc = [c+r*14*cos(t)+Y*(19*sin(t)-4)+f*3*cos(t*3) for t in np.linspace(0, pi, 11)]
        branch(mesh, arc, [2.4, 1.84, 1.7, 1.4, 1.22, 1, 1.2, 1.3, 1.65, 1.9, 2.5])
        lantern(mesh, c+Y*12.35)
        light(ctx, c+Y*9)
    ctx.details.append(mesh)


def pots(ctx) -> None:
    s = ctx.world.main.spline
    mesh = MeshData('LanternPots', [])
    for i, station in enumerate(range(1817, 1952, 14)):
        d = station*2
        side = (-1)**i
        q = s.point(d) + s.right(d)*side*23
        h = q[1]
        q[1] = -4
        turn(mesh, 'Paint', q, [(0, 4), (h+3, 7), (h+6, 6), (h+8, 4), (h+9, 5), (h+10, 4)],
             RUBY if i % 3 else JADE, 10)
        turn(mesh, 'Lantern', q, [(h+9.5, 4), (h+14, 6), (h+18, 4)], repeat=8)
        turn(mesh, 'Paint', q, [(h+17.9, 4.3), (h+18.6, 5), (h+22, 0)], GOLD)
        light(ctx, q+Y*(h+12)-s.right(d)*side*7, WARM, 9)
    ctx.details.append(mesh)


def marsh(ctx) -> None:
    """Cluster reeds along the banks, break up the shallows with lily beds and vary the tree line."""
    world, rng = ctx.world, ctx.rng
    s = world.main.spline
    for i, d in enumerate(range(114, 1951, 21)):
        if 575 < d < 951 or 1520 < d < 1593:
            continue
        side = (-1)**i
        p = s.point(2*d) + s.right(2*d)*side*rng.uniform(32, 49)
        h = rng.uniform(27, 45)
        q = p[[0, 2]]
        if world.clearance(q)[0] < h*.36 or world.bound_clearance(q)[0] < 13:
            continue
        p[1] = ctx.terrain.surface(q)[0]
        willow(ctx.foliage.mesh('Bog', *q), p, h, rng.uniform(0, tau))
    # Harvest racks stand on the outside of the soft bed. The dry yellow strip is the faster shoulder.
    racks = MeshData('DryingRacks', [])
    for d in range(1598, 1742, 10):
        c, f = s.point(2*d), s.tangent(2*d)
        q = c + s.right(2*d)*24
        wood = racks.slot('FF_Wood')
        for side in (-1, 1):
            racks.box(wood, q+f*side*7.7, X*.46, Y*8, Z*.46, uv_scale=3)
        for h in (1, 4.6):
            racks.box(wood, q+Y*h, f*8.5, Y*.35, s.right(2*d)*2.1, uv_scale=4)
            for k in range(4):
                racks.box(racks.slot('FF_Peat'), q+f*(k-1.5)*3.58+Y*(h+1.49),
                          f*1.62, Y*1.14, s.right(2*d)*1.76, uv_scale=4)
    ctx.details.append(racks)
    positions = rng.uniform([-705, -585], [705, 585], (11500, 2))
    edge = world.clearance(positions)
    bound = world.bound_clearance(positions)
    height = ctx.terrain.surface(positions)
    for (x, z), y in zip(positions[(edge > 43) & (bound > 22)], height[(edge > 43) & (bound > 22)]):
        if rng.random() > .24:
            continue
        mesh = ctx.foliage.mesh('Marsh', x, z)
        h = rng.uniform(19, 42)
        mesh.card(mesh.slot('FF_Willow'), (x, y-.21, z), h*.5, h, rng.uniform(0, pi), col=(.72, .91, .94))
    bank = (edge > 5) & (edge < 49) & (bound > 2.5) & (height > -2.7)
    ctx.foliage.clumps('Rushes', 'Reeds', positions[bank], (2, 4.6), (2, 5.2))
    for x, z in positions[(height < -.52) & (edge > 10) & (edge < 82)][::3]:
        mesh = ctx.foliage.mesh('Lily', x, z)
        a = rng.uniform(0, tau)
        for k in range(3):
            p = np.array([x+3.4*cos(a+2*k), .11+.05*k, z+3.4*sin(a+2*k)])
            lily(mesh, p, X*cos(a)+Z*sin(a), Z*cos(a)-X*sin(a), rng.uniform(1.3, 3.4))
    # Frame the open areas with a continuous screen outside the reset limit.
    for a, b, zone in world.main.zones:
        if zone not in world.track.open_zones:
            continue
        for side in (-1, 1):
            ds = np.arange(a+1, b, 3.8)
            reach = world.track.open_zones[zone]+2 + rng.uniform(0, 2, (len(ds), 1))
            points = s.point(ds) + s.right(ds)*side*reach
            ctx.foliage.clumps('Rushes', 'Reeds', points[:, [0, 2]], (3.4, 6), (3.3, 6))


def decorate(ctx) -> None:
    ctx.layout.update(bakedLights=[], zones=[], sounds=[])
    mesh = MeshData('WharfSigns', [])
    signs(ctx, mesh)
    boosts(ctx, mesh)
    ctx.details.append(mesh)
    wharf(ctx)
    animate(ctx)
    clearings(ctx)
    bridge(ctx)
    vault(ctx)
    roots(ctx)
    pots(ctx)
    marsh(ctx)
    s = ctx.world.main.spline
    for clip, stations in (('lamps', (27, 832, 1056, 1156, 1253, 1394, 1885)),
                           ('shallows', (165, 221, 294, 402, 518, 700, 982, 1460, 1622, 1742))):
        for d in stations:
            q = s.point(2*d) + Y*3
            ctx.layout['sounds'].append({'clip': f'ff_{clip}.ogg', 'pos': q.tolist(), 'volume': .7,
                                         'full': 10, 'fade': 57})
