# myoo-ignore: comments-in-file-header
"""Thunderhead's painted aircraft parts. Build in game metres, then pass design metres to MeshData."""
from math import atan2, cos, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
NAVY = (.049, .106, .21)
GOLD = (1, .52, .035)
RED = (.96, .07, .033)
IVORY = (1, .94, .72)
MINT = (.07, .83, .67)
BLUE = (.03, .4, .84)
PINK = (1, .15, .41)
WOOD = (.63, .28, .069)
IRON = (.22, .39, .51)
WINDOW = (.035, .24, .38)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))


def xyz(x: float, y: float, z: float) -> np.ndarray:
    return np.array([x, y, z], float)


def pose(road, d: float) -> tuple:
    s = road.spline
    return s.point(2*d) / 2, s.right(2*d), s.tangent(2*d)


def light(ctx, c, colour=(1, .55, .19), reach=13, intensity=6) -> None:
    ctx.layout['bakedLights'].append({'pos': (c*2).tolist(), 'range': reach, 'color': colour, 'intensity': intensity})


def sound(ctx, c, clip='gust', volume=.55, fade=42) -> None:
    ctx.layout['sounds'].append({'pos': (c*2).tolist(), 'clip': f'th_{clip}.ogg', 'full': 6, 'volume': volume, 'fade': fade})


def mover(ctx, name: str, part: str, period: float, keys: list, **fields) -> None:
    ctx.layout['movers'].append({'name': name, 'model': 'th_movers', 'object': part, 'period': period, 'keys': keys, **fields})


class Paint(MeshData):
    """One enamel tile with vertex colour for painted wood, aircraft skin and metal."""

    def __init__(self, name: str):
        super().__init__(name, ['TH_Enamel'])

    def block(self, c, x, y, z, colour=NAVY, material='TH_Enamel') -> None:
        start = len(self.v)
        self.box(self.slot(material), c*2, x*2, y*2, z*2, uv_scale=6)
        self.col[start:] = [(*colour, 1)] * (len(self.v) - start)

    def stay(self, a, b, size: float, colour=NAVY) -> None:
        axis = (b-a)*.5
        u = np.cross(axis, X if abs(axis[0]) < abs(axis[1]) + abs(axis[2]) else Z)
        u *= size / np.linalg.norm(u)
        v = np.cross(axis, u) / np.linalg.norm(axis)
        self.block(a+axis, u, v, axis, colour)

    def face(self, corners, colour, material='TH_Enamel', uv=UV) -> None:
        self.flat_quad(self.slot(material), np.asarray(corners)*2, uv, colour)

    def turn(self, c, axis, radial, profile, colours, segments=12, material='TH_Enamel', caps=True) -> None:
        """Turn an axial profile, with one colour per band or alternating colours around its gores."""
        slot = self.slot(material)
        angles = np.arange(segments + 1)[:, None] * (tau / segments)
        dirs = np.cos(angles) * radial + np.sin(angles) * np.cross(radial, axis)
        rings = [c + axis*h + dirs*r for h, r in profile]
        for k, (a, b) in enumerate(zip(rings, rings[1:])):
            h0, r0 = profile[k]
            h1, r1 = profile[k+1]
            norms = dirs*(h1-h0) + axis*(r0-r1)
            norms /= np.linalg.norm(norms, axis=1, keepdims=True)
            paint = colours[k % len(colours)]
            for i in range(segments):
                tint = paint[i % len(paint)] if isinstance(paint[0], tuple) else paint
                face = [self.vertex(p[j]*2, norms[j], (j/3, h/5), col=tint)
                        for p, h, j in ((a, h0, i), (b, h1, i), (b, h1, i+1), (a, h0, i+1))]
                self.quad(slot, *face)
        if caps:
            for k, sign, paint in ((0, -1, colours[0]), (-1, 1, colours[(len(profile)-2) % len(colours)])):
                tint = paint[0] if isinstance(paint[0], tuple) else paint
                cap = [self.vertex(p*2, axis*sign, (.5+.5*cos(i*tau/segments), .5+.5*sin(i*tau/segments)), col=tint)
                       for i, p in enumerate(rings[k][:-1][::-sign])]
                for j in range(2, segments):
                    self.tri(slot, cap[0], cap[j-1], cap[j])

    def sign(self, c, r, f, half: float) -> None:
        self.block(c, r*(half+.3), Y*(half*.19+.23), f*.27, GOLD)
        front = c-f*.28
        x, y = r*half, Y*(half*.19)
        self.face((front-x-y, front-x+y, front+x+y, front+x-y), IVORY, 'TH_Badge')

    def lamp(self, c, colour=GOLD, size=.5) -> None:
        self.turn(c, Y, X, [(-size, size), (-size*.45, size*1.1)], [NAVY], 8)
        self.turn(c, Y, X, [(-size*.45, size*.84), (size*.58, size*.79), (size, size*.46)], [colour], 8, 'TH_Lamp')

    def crate(self, foot, r, f, scale=1.) -> None:
        x, y, z = r*scale, Y*scale, f*scale
        c = foot + y
        self.block(c, x, y, z, WOOD)
        for s in (-1, 1):
            self.block(c + y*s*.78, x*1.05, y*.12, z*1.05, GOLD)
            self.block(c + x*s*.72, x*.1, y*1.04, z*1.07, NAVY)
        self.block(c-z*1.02, x*.44, y*.38, z*.03, IVORY)
        self.block(c-z*1.06, x*.32, y*.08, z*.02, RED)


def balloon(mesh: Paint, basket, size: float, colour, trim=GOLD) -> None:
    """Woven basket, four suspension lines, burner and a scalloped silk envelope."""
    x, y, z = X*size, Y*size, Z*size
    mesh.block(basket + y*.8, x*1.15, y*.8, z*1.15, WOOD)
    mesh.block(basket + y*1.48, x*1.24, y*.17, z*1.24, NAVY)
    for i in (-1, 1):
        for j in (-1, 1):
            arm = x*i + z*j
            mesh.stay(basket + arm + y*1.4, basket + arm*1.63 + y*6, .085*size)
    mesh.turn(basket, Y, X, [(2*size, .6*size), (4.8*size, .43*size)], [GOLD], 8, 'TH_Lamp')
    mesh.block(basket+y*1.8, x, y*.25, z, IRON)
    stripes = (colour, IVORY, colour, trim)
    profile = [(4.2, 1.32), (4.8, 1.58), (7.5, 3.26), (10.4, 5.19), (11.4, 5.55), (13.7, 5.95),
               (15, 5.86), (16.1, 5.54), (18.2, 4.25), (19.6, 2.4), (19.9, .93)]
    mesh.turn(basket, Y, X, [(h*size, r*size) for h, r in profile],
              [NAVY, colour, stripes, trim, colour, stripes, trim, stripes, colour, trim], 16)
    for j in range(0, 16, 2):
        a = tau*j/16
        out, right = x*sin(a)+z*cos(a), x*cos(a)-z*sin(a)
        c = basket + out*5.87 + y*12.55
        up = y-out*.175
        mesh.face((c-up*.97, c+right*.92, c+up*.97, c-right*.92), IVORY)


def rotation(yaw: float, pitch: float, roll: float = 0.) -> tuple:
    """Unity quaternion for heading, elevation and bank around local +Z, all in radians."""
    a, b = sin(yaw/2), cos(yaw/2)
    c, d = sin(pitch/2), cos(pitch/2)
    e, f = sin(roll/2), cos(roll/2)
    return b*c*f+a*d*e, a*d*f-b*c*e, b*d*e-a*c*f, b*d*f+a*c*e


def windsock_parts() -> list[Paint]:
    """The loose half of the sock slips under a reinforced cuff as it flaps."""
    head, tail = Paint('SockMouth'), Paint('SockTail')
    for side in (-1, 1):
        head.stay(X*0, Z*.8 + Y*side*.96, .065, GOLD)
    head.turn(X*0, Z, X, [(.8, 1), (2, .88), (3.2, .76), (4.39, .66), (4.56, .67)],
              [RED, IVORY, RED, GOLD], 10, 'TH_Windsock', caps=False)
    tail.turn(X*0, Z, X, [(-.29, .6), (1.2, .54), (2.4, .42), (3.6, .31)],
              [IVORY, RED, IVORY], 10, 'TH_Windsock', caps=False)
    return [head, tail]


def windsock(ctx, mesh: Paint, foot, axis, scale=1.) -> None:
    """Keep the hoop pinned to the mast and let each puff reach the tail a little later."""
    top = foot + Y*(6.5*scale)
    mesh.stay(foot - Y*.34, top, .13*scale)
    bearing = atan2(axis[0], axis[2])
    phase = foot[0]*.05 + foot[2]*.08
    head, tail = [], []
    for k in range(48):
        t = 4*k/48
        a = phase + t*tau/4
        yaw = bearing + .14*sin(2*a) + .048*sin(5*a)
        pitch = .11 + .09*sin(3*a) + .04*sin(7*a)
        joint = top + xyz(sin(yaw)*cos(pitch), -sin(pitch), cos(yaw)*cos(pitch))*(4.4*scale)
        head.append([t, *(2*top), *rotation(yaw, pitch), scale])
        flutter = .18 + .16*sin(3*a-1) + .12*sin(7*a-1.6)
        tail.append([t, *(2*joint), *rotation(yaw+.17*sin(5*a-1), flutter), scale])
    index = len(ctx.layout['movers'])
    mover(ctx, f'Hoop{index}', 'SockMouth', 4., head)
    mover(ctx, f'Cloth{index}', 'SockTail', 4., tail)
