# myoo-ignore: comments-in-file-header
"""Sketchbook Sprint's drawing desk and the rolling rubbers inside the zippered pencil box."""
from math import atan2, cos, sin, tau

import numpy as np

from ..meshdata import MeshData
from ..roads import CURTAIN_TOP, WALL_BOTTOM, WALL_TOP
from ..track import smooth
from .sketchbook_sprint_stationery import (
    BIRCH, BLUE, BRASS, GOLD, GREEN, INK, ORANGE, PAINTS, PAPER, PINK, PURPLE, RED, STEEL,
    UV, X, Y, Z, Paint, lamp, light,
)


def _loop(ctx, sound, q, volume=.5) -> None:
    ctx.layout['sounds'].append({'clip': f'sk_{sound}.ogg', 'pos': q.tolist(), 'volume': volume, 'full': 6, 'fade': 49})


def _zone(ctx, name) -> tuple[float, float]:
    return next((a, b) for a, b, zone in ctx.world.main.zones if zone == name)


def _wall(ctx, points) -> None:
    """Solid edge up to barrier height, then the same reset curtain as the main track."""
    wall = MeshData('StationeryWall', ['COL'])
    bounds = ctx.collision.setdefault('Bounds', MeshData('StationeryBounds', ['COL']))
    lo, hi, top = (Y*k*ctx.world.track.size for k in (WALL_BOTTOM, WALL_TOP, CURTAIN_TOP))
    for a, b in zip(points, points[1:]):
        for p, q in ((a, b), (b, a)):
            wall.flat_quad(0, (p+lo, p+hi, q+hi, q+lo), UV)
            bounds.flat_quad(0, (p+hi, p+top, q+top, q+hi), UV)
    ctx.walls.append(wall)


def _island(ctx, origin, r) -> None:
    angle = np.linspace(0, tau, 17)
    _wall(ctx, origin + r*(np.cos(angle)[:, None]*X + np.sin(angle)[:, None]*Z))


def _apron(ctx, mesh, zone, material):
    """The notebook binding and the rolled edge of the tin flare from the road posts."""
    road = ctx.world.main
    a, b = _zone(ctx, zone)
    ds = np.linspace(a, b, 105)
    w = road.barrier_at(ds)
    half = w + (49-w)*smooth(np.minimum(ds-a, b-ds)/85)
    for sign in (-1, 1):
        edge = road.spline.point(ds) + road.spline.right(ds)*(sign*half[:, None])
        mesh.wall_run(mesh.slot(material), edge, 1.24, -.35, 2.4, 6)
        _wall(ctx, edge)
        if zone == 'notebook' and sign == -1:
            for i in range(10, 96, 4):
                side = -road.spline.right(ds[i])
                arc = [edge[i] + side*(6.2 + 5.5*cos(t)) + Y*(.55+9*sin(t)) for t in np.linspace(0, np.pi, 10)]
                for p, q in zip(arc, arc[1:]):
                    mesh.rod(p, q, .62, STEEL, 6)
        if zone == 'palette':
            mesh.wall_run(mesh.slot('SK_Ivory'), edge, 1.48, 1.86, .46, 5)


def _sticker(ctx, q, f, height, index) -> None:
    """Die-cut doodles stand on the desk next to supplies. One folded tab each, no crossed cards."""
    mesh = ctx.foliage.mesh('Doodles', q[0], q[2])
    mesh.card(mesh.slot('SK_Doodle'), q, height*.5, height, atan2(f[0], f[2]), (index/3, (index+1)/3))


def notebook(ctx) -> None:
    mesh = Paint('SpiralBook')
    s = ctx.world.main.spline
    _apron(ctx, mesh, 'notebook', 'SK_Pages')
    for i, (d, offset) in enumerate(((93, 18), (112, -21), (129, 27), (149, -17), (171, 20), (185, -25), (203, 17))):
        base = s.point(2*d)+s.right(2*d)*offset - Y*.17
        mesh.pencil(base, PAINTS[i], 21 + 5*sin(i*7), 4.3, wax=True)
        _island(ctx, base, 4.3)
    for i, d in enumerate((72, 96, 134, 168, 194, 214)):
        q = s.point(2*d) + s.right(2*d)*56 - .17*Y
        _sticker(ctx, q, s.tangent(2*d), 20, i % 3)
    # The outer sheet lifts from the deck and rolls back over itself beside the curve.
    for side in (-1, 1):
        ds = np.linspace(501, 660, 36)
        path = s.point(ds) + side*s.right(ds)*16
        sections = []
        for d, c in zip(ds, path):
            h = 2+13*sin(np.pi*(d-ds[0])/(ds[-1]-ds[0]))
            sections.append([c+side*s.right(d)*h*(1-cos(t)) + h*Y*(1+sin(t)) for t in np.linspace(-np.pi/2, 1.25*np.pi, 17)])
        for a, b in zip(sections, sections[1:]):
            for i in range(16):
                mesh.flat_quad(mesh.slot('SK_Curl'), (a[i], b[i], b[i+1], a[i+1]), UV)
    _loop(ctx, 'flutter', s.point(598)+6*Y)
    _loop(ctx, 'sketch', s.point(286)-18*s.right(286))
    ctx.details.append(mesh)


def viaduct(ctx) -> None:
    """Pairs of upright pencils carry the climbing deck. Torn tabs flank the flat landing."""
    mesh = Paint('PigmentBridge')
    road = ctx.world.main
    s = road.spline
    start, end = _zone(ctx, 'pencils')
    for i, d in enumerate(np.arange(start+4, end, 8.6)):
        for side in (-1, 1):
            if i % 9 in (5, 6, 7) and side == np.sign(s.curvature(d)):
                continue
            c = s.point(d) + s.right(d)*side*(road.barrier_at(d)+3.6)
            h = c[1] + 8 + 5*(1+cos(d*.066))
            mesh.pencil(c-Y*(c[1]+.3), PAINTS[(i+side) % 7], h, 2.87)
    for d in np.arange(start+24, end, 29.):
        q = s.point(d)-Y*2.35
        mesh.block(q, s.right(d)*18, Y*1.1, s.tangent(d)*2.1, INK)
    # A ruler on the edge of a sheaf of graph paper. The break leaves both lips free.
    jump = ctx.world.jumps[0]
    for a, b in ((end, jump.a), (jump.b, _zone(ctx, 'tin')[1]-40)):
        ds = np.linspace(a, b, int((b-a)/4))
        for side in (-1, 1):
            edge = s.point(ds)+s.right(ds)*road.barrier_at(ds)[:, None]*side
            mesh.wall_run(mesh.slot('SK_Pages'), edge, .8, -4.5, 4.25, 10)
        for d in np.arange(a+21, b-10, 49):
            c, r, f = s.point(d), s.right(d), s.tangent(d)
            if c[1] > 4:
                for side in (-1, 1):
                    q = c + r*side*11
                    mesh.rod(q-(q[1]+.2)*Y, q-1.42*Y, 3.75, ORANGE, 6)
                mesh.block(c-2.6*Y, r*17, Y*1.3, f*4, BLUE)
    for d, sign in ((jump.a, -1), (jump.b, 1)):
        for side in (-1, 1):
            c = s.point(d) + X*side*20
            for i in range(7):
                q = c+side*X*3.2*i+sign*Z*(5+i%3*1.5)
                mesh.block(q-Y*1.35, X*1.6, Y*.45, Z*(4+1.6*sin(i*7))+Y*.9, PAPER, 'SK_Graph')
            mesh.block(c+X*side*9.5+Z*sign*12-Y*2.7, X*11, Y*.72, Z*9, BIRCH)
            q = c+sign*Z*20
            mesh.rod(q-4*Y, q+9*Y, .5, INK)
            for h in (4, 7):
                for k in (-1, 1):
                    mesh.block(q+Y*h+X*k*1.42, X*1.5-Y*k, Y*.66, Z*.4, GOLD, 'SK_Lamp')
    _loop(ctx, 'flutter', s.point(jump.a)+X*12)
    for i, d in enumerate((559, 598, 667, 710, 746)):
        side = (-1)**i
        q = s.point(2*d)+s.right(2*d)*side*54
        q[1] = -.17
        mesh.pot(q, PAINTS[(i+3) % 7], 17, brushes=i > 2)
    ctx.details.append(mesh)


def palette(ctx) -> None:
    s = ctx.world.main.spline
    mesh = Paint('EnamelBox')
    _apron(ctx, mesh, 'palette', 'SK_Rail')
    for i, (d, offset) in enumerate(((961, -21), (976, 22), (1006, -23), (1025, 20), (1040, -22),
                                     (1069, 21), (1096, -19))):
        q = s.point(d*2) + s.right(d*2)*offset - .17*Y
        colour = PAINTS[(i*3+1) % 7]
        mesh.lathe(q, Y, ((0, 7.6, INK), (.48, 7.6, colour), (2.2, 7.4, STEEL), (2.84, 7.6, PAPER),
                         (2.84, 6.7, INK), (2.45, 6.5, colour), (2.28, 5.7, colour)), 20)
        mesh.rod(q+Y*2.25, q+Y*2.32, 5.85, colour, 18)
        for j in range(4):
            phase = -.5+j*.29
            mesh.rod(q+Y*2.34+5*(sin(phase)*X+cos(phase)*Z),
                     q+Y*2.34+5*(sin(phase+.25)*X+cos(phase+.25)*Z), .16, PAPER)
        _island(ctx, q, 7.6)
    for i, d in enumerate((773, 802, 846, 879, 912, 960, 1031, 1085, 1146, 1189)):
        side = (-1)**i
        r = s.right(2*d)*side
        q = s.point(2*d) + r*(72 if 920 < d < 1140 else 43)
        q[1] = -.17
        mesh.pot(q, PAINTS[i % 7], 12+3*sin(i), brushes=True)
    # The open lid stands up behind the paint pans. Each colour has a mixing swatch under it.
    q = np.array([114., 44., 564.])
    mesh.block(q, X*200, Y*44.2, Z*3.5, BLUE)
    mesh.block(q-3*Z, X*196, Y*40, Z*1.1, PAPER)
    for i in range(7):
        c = q+X*(162-i*54)-Z*4.3+Y*10
        mesh.rod(c, c-3*Z, 20, PAINTS[i], 18)
        mesh.face(c-Y*32-Z*.16, X*22, Y*7, 'SK_Smear', PAINTS[i])
    _loop(ctx, 'paint', s.point(1566)-s.right(1566)*11)
    _loop(ctx, 'paint', s.point(2118)+s.right(2118)*18)
    ctx.details.append(mesh)


def _eraser(ctx, number, distance, tint) -> None:
    """A two-tone wheel rubs the wide lane. Roll angle follows signed travel over the card."""
    name = f'Rubber{number}'
    mesh = Paint(name)
    radius = 3.65
    mesh.lathe(0*Z, Z, ((-4.1, 3.03, tint), (-3.58, radius, tint), (-1.6, radius, PAPER),
                            (-1.28, radius, INK), (1.28, radius, PAPER), (1.6, radius, tint),
                            (3.58, radius, tint), (4.1, 3.03, tint)), 20)
    for k in (-1, 1):
        c = Z*k*4.1
        mesh.rod(c, c+Z*k*.16, 2.66, PAPER, 18)
        for j in range(5):
            t = j*tau/5
            out = X*cos(t)+Y*sin(t)
            tangent = np.cross(Z, out)
            mesh.block(c+Z*k*.21+out*1.7, out*.83, tangent*.37, Z*.09, INK)
        mesh.rod(c+Z*k*.19, c+Z*k*.38, 1.15, GOLD, 12)
    ctx.models.setdefault('sk_movers', []).append(mesh)
    period = 5.6
    road = ctx.world.main
    s = road.spline
    d = distance*2 + ctx.world.finish
    c, r, f = s.point(d), s.right(d), s.tangent(d)
    # The brass runners project just inside the wall. Rest the twenty-sided tread on its flats.
    travel = road.barrier_at(d) - radius - .25
    axle = c + Y*(radius*cos(tau/40))
    yaw = atan2(f[0], f[2])/2
    sy, cy = sin(yaw), cos(yaw)
    keys = []
    for i in range(64):
        offset = travel*cos(tau*(i/64 + number/8))
        roll = tau/16 - offset/(2*radius)
        sr, cr = sin(roll), cos(roll)
        keys.append([i*period/64, *(axle+r*offset), sy*sr, sy*cr, cy*sr, cy*cr])
    ctx.layout['movers'].append({'name': name, 'model': 'sk_movers', 'object': name, 'keys': keys,
                                 'period': period, 'hazard': 'Touch', 'aiAvoids': True,
                                 'collider': [6.5, 6.5, 8.4], 'sound': 'sk_erase.ogg',
                                 'soundVolume': .76, 'soundRange': [5, 43]})
    # The cleaner patch under each wheel and two files of crumbs show its whole swept lane.
    mark = Paint(f'ErasedPatch{number}')
    mark.face(c+Y*.05, r*(travel+1), f*7, 'SK_Dust', PAPER)
    for i, x in enumerate(np.linspace(-travel, travel, 12)):
        a = c+r*x+f*((-1)**i)*(5+sin(i)*.78)
        mark.block(a+Y*.14, r*.31, Y*.16, f*.23, tint)
    ctx.details.append(mark)


def case(ctx) -> None:
    """Corrugated inner lining capped with a toothed brass zipper and articulated clip lamps."""
    s = ctx.world.main.spline
    mesh = Paint('PencilCase')
    ds = np.linspace(2495, 2827, 85)
    centres, rights, forwards = s.point(ds), s.right(ds), s.tangent(ds)
    for side in (-1, 1):
        line = centres+rights*side*18.6
        mesh.wall_run(mesh.slot('SK_Corrugated'), line, 1.85, -.3, 17.45, 12)
        for h in (2, 11, 16):
            mesh.wall_run(0, line, 2.42, h, .55, 9)
        for i in range(0, len(ds), 2):
            mesh.block(line[i]+Y*12.7-rights[i]*side*.9, rights[i]*.82, Y*1.25, forwards[i]*1.18, BRASS)
        for i in range(0, len(ds), 7):
            c, r, f = line[i], rights[i], forwards[i]
            bulb = c-r*side*5+Y*9.65
            mesh.block(c-r*side*2.6+Y*11, r*2.65, Y*.46, f*.45, INK)
            mesh.lathe(bulb, Y, ((-.04, 1.86, RED), (1.7, .85, RED), (2, .8, GOLD)))
            mesh.lathe(bulb, -Y, ((0, 1.5, PAPER), (.52, 1.33, GOLD)), material='SK_Lamp')
            light(ctx, bulb-side*r-Y*1.6, 13, 6.6)
    for i in range(len(ds)-1):
        a, b = centres[i], centres[i+1]
        u, v = rights[i]*19.65, rights[i+1]*19.65
        for h, direction in ((15.8, -1), (17.2, 1)):
            mesh.flat_quad(mesh.slot('SK_Corrugated'), [p+Y*h for p in (a-u, b-v, b+v, a+u)][::direction],
                           ((0, 0), (0, 1), (3, 1), (3, 0)))
        if i % 6 == 0:
            mesh.block(a+Y*15.25, u, Y*.61, forwards[i]*.75, BIRCH)
    for i in (0, -1):
        c = centres[i]+Y*16.5
        r, f = rights[i], forwards[i]
        mesh.block(c, r*20, Y*2, f*.85, GREEN)
        mesh.block(c-f, r*4.3, Y*2.45, f*1.35, BRASS)
        mesh.clip(c+Y*3.2-f*2.65, Y, r, 9.5, GOLD)
    for i, (d, colour) in enumerate(((1283, PINK), (1330, BLUE), (1381, ORANGE))):
        _eraser(ctx, i, d, colour)
    ctx.details.append(mesh)


def desk(ctx) -> None:
    """Title pad at the grid, chalk curves, a concealed strip of red cloth and a dart on the rim."""
    s = ctx.world.main.spline
    mesh = Paint('DeskRim')
    base = s.point(0)
    q = base+Y*16
    mesh.block(q, Z*26, Y*5, X*.56, INK)
    mesh.face(q-X*.59, -Z*22, Y*4.85, 'SK_Title')
    for side in (-1, 1):
        mesh.pencil(base+side*Z*25-Y*.2, BLUE if side == 1 else RED, 31, 3.15)
        mesh.lathe(base+side*Z*25, Y, ((9, 3.2, GOLD), (10.4, 3.2, PAPER)), material='SK_Lamp')
    lamp(ctx, mesh, base-35*Z+41*X, Z, GREEN)
    lamp(ctx, mesh, base+44*Z-58*X, -Z, RED)
    mesh.pot(base-Y*.2+Z*45+X*52, ORANGE, 12)
    mesh.clip(base-Y*.12-Z*30-X*24, X, Z, 27, STEEL)
    for i, d in enumerate((1444, 1467, 1491, 1517, 1550, 1575, 1600, 1661, 1690, 1730, 1770, 1801, 1844, 1878)):
        r = s.right(2*d)
        f = s.tangent(2*d)
        sign = -1 if i%2 == 0 and d < 1570 else 1
        c = s.point(2*d)+r*sign*26-Y*.15
        for j in range(3):
            mesh.rod(c+f*(j-1)*6.5, c+f*(j-1)*6.5+Y*(12+6*cos(i+j)), 3, PAINTS[(j+i)%7], 9)
        _sticker(ctx, c+r*sign*8+f*10, f, 13, i % 3)
    # The bookend masks the cloth at turn-in, not the aperture. No arrow or line of boxes leads in.
    for x, z, count, angle, width, length in ((-432, 37, 4, .11, 16, 29), (-433, -23, 3, 0, 15, 23),
                                             (-469, -98, 4, -.1, 8, 13), (-490, -151, 6, 0, 13, 25),
                                             (-520, -222, 5, -.11, 18, 30), (-399, -132, 4, 0, 19, 39),
                                             (-421, -247, 6, -.2, 23, 41), (-416, -315, 3, .04, 17, 26)):
        mesh.books(np.array([x, -.16, z]), count, angle, width, length)
    mark = ctx.world.shortcuts[0].spline
    for d in (52, 147, 226):
        c, r = mark.point(d), mark.right(d)
        for side in (-1, 1):
            q = c+r*side*12.4
            mesh.rod(q-Y*.27, q+Y*6, .48, BRASS)
            mesh.lathe(q+Y*6, Y, ((-.75, 1.1, GOLD), (.8, 1.1, PAPER)), material='SK_Lamp')
            light(ctx, q-r*side*2+Y*5, 10, 5)
    _loop(ctx, 'flutter', mark.point(125))
    _loop(ctx, 'sketch', s.point(3422)+X*12)
    dart = s.point(3790) + Y*24
    mesh.plane(dart, X, -.16, 36)
    for i in range(4):
        c = s.point(3748+24*i) + s.right(3748+24*i)*((-1)**i*28)
        mesh.clip(c+Y*7, Y, X, 18, (RED, BLUE, GOLD, GREEN)[i])
    # Oversize supply pots and book spines break the horizon beyond the playable desk.
    for i, (x, z) in enumerate(((-242, -564), (23, -250), (323, -498), (437, -288), (125, 92),
                                (672, 467), (427, 594), (-42, 206), (-411, 432), (-765, 192),
                                (-261, -187), (-726, -283), (-573, -499), (-270, -335))):
        q = np.array([x, -.17, z])
        if i % 3 == 0:
            mesh.books(q, 9, .18*i, 44, 74)
        else:
            mesh.pot(q, PAINTS[i % 7], 27 if i < 13 else 11, brushes=i % 2 == 0)
    for i, (x, z, angle) in enumerate(((64, -572, .2), (36, 47, -.16), (-614, 459, -.22), (-766, -47, .24))):
        mesh.books(np.array([x, -.16, z]), 6+i, angle, 48, 65)
    ctx.details.append(mesh)
