# myoo-ignore: comments-in-file-header
"""Turned pencils, brush tins, paper clips and stacks of books for Sketchbook Sprint."""
from math import cos, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))
PINK, RED, ORANGE, GOLD, GREEN, BLUE, PURPLE = PAINTS = (
    (1, .14, .33), (.91, .04, .065), (1, .31, .035), (1, .71, .06),
    (.04, .68, .47), (.04, .4, .94), (.41, .15, .81))
INK, PAPER, BIRCH = (.044, .052, .123), (1, .98, .87), (1, .69, .35)
BRASS, STEEL = (1, .53, .11), (.52, .69, .89)


class Paint(MeshData):
    """One colourable gouache tile for the bodies, separate slots for their printed faces."""

    def __init__(self, name: str):
        super().__init__(name, ['SK_Gouache'])

    def block(self, c, u, v, w, colour, material='SK_Gouache') -> None:
        start = len(self.v)
        self.box(self.slot(material), c, u, v, w, uv_scale=10)
        self.col[start:] = [(*colour, 1.)] * (len(self.v) - start)

    def face(self, c, u, v, material, colour=PAPER) -> None:
        """Print a label, u to the viewer's right and v towards the top of the artwork."""
        self.flat_quad(self.slot(material), (c-u-v, c-u+v, c+u+v, c+u-v), UV, colour)

    def lathe(self, base, axis, rings, sides=10, *, caps=True, material='SK_Gouache') -> None:
        """Sweep (height, radius, colour to next ring). Include flat shoulders and hollow rims."""
        slot = self.slot(material)
        v = np.cross(axis, X if abs(axis[0]) < .8 else Z)
        v /= np.linalg.norm(v)
        u = np.cross(v, axis)
        radial = [cos(a)*u + sin(a)*v for a in np.arange(sides) * tau/sides]
        points = [[base + axis*h + r*d for d in radial] for h, r, _ in rings]
        for k, ((a, _, colour), (b, _, _)) in enumerate(zip(rings, rings[1:])):
            y = a/10
            h = max(.08, abs(a-b)/10)
            for i in range(sides):
                j = (i+1) % sides
                self.flat_quad(slot, (points[k][i], points[k][j], points[k+1][j], points[k+1][i]),
                               ((i/4, y), ((i+1)/4, y), ((i+1)/4, y+h), (i/4, y+h)), colour)
        if caps:
            for end, sign in ((0, -1), (-1, 1)):
                cap = [self.vertex(pt, sign*axis, (.5+.5*cos(a*tau/sides), .5+.5*sin(a*tau/sides)), col=rings[end][2])
                       for a, pt in enumerate(points[end])][::sign]
                for i in range(1, sides-1):
                    self.tri(slot, cap[0], cap[i], cap[i+1])

    def rod(self, a, b, radius, colour, sides=8) -> None:
        h = np.linalg.norm(b-a)
        self.lathe(a, (b-a)/h, ((0, radius, colour), (h, radius, colour)), sides)

    def pencil(self, base, colour, h=32., r=2.8, axis=Y, *, wax=False) -> None:
        """Bevel the wax, leave the wood showing around the lead and stamp the barrel in foil."""
        tip = h-r*(1.55 if wax else 2.85)
        sleeve = tuple(.36 + .64*c for c in colour) if wax else colour
        self.lathe(base, axis, ((0, r*.94, colour), (.65*r, r, INK), (.84*r, r, sleeve),
                               (tip-.78*r, r, INK), (tip-.58*r, r, GOLD), (tip-.45*r, r, colour),
                               (tip, r, colour if wax else BIRCH), (h-.88*r, .4*r, colour),
                               (h, r*(.24 if wax else .06), colour)), 10 if wax else 6)
        if wax:
            # Stamp a dark lozenge on the side of each wrapper.
            for sign in (-1, 1):
                mid = base + axis*(.45*h) + sign*X*(.968*r)
                self.block(mid, X*(.035*r), Y*(.15*h), Z*(.28*r), colour)

    def pot(self, base, colour, r=13., *, brushes=False) -> None:
        """Fluted enamel pot on a brass foot. Five pencils or fan brushes splay from the lip."""
        self.lathe(base, Y, ((0, .8*r, INK), (.14*r, .87*r, colour), (.41*r, .89*r, GOLD),
                            (.53*r, .9*r, colour), (1.73*r, r, PAPER), (1.92*r, r, BRASS),
                            (1.97*r, 1.04*r, BRASS), (2.12*r, 1.04*r, GOLD), (2.12*r, .89*r, INK),
                            (1.84*r, .89*r, INK)), 14)
        for i in range(5):
            c = PAINTS[(i+2) % 7]
            d = X*cos(tau*i/5) + Z*sin(tau*i/5)
            axis = cos(.24)*Y + sin(.24)*d
            q = base + d*.38*r + Y*r
            h = (3.15 + .7*sin(i*8))*r
            if brushes:
                self.lathe(q, axis, ((0, .14*r, c), (h, .19*r, STEEL), (h+.52*r, .23*r, INK),
                                     (h+.76*r, .34*r, BIRCH), (h+r, .36*r, c), (h+1.62*r, .045*r, c)))
            else:
                self.pencil(q, c, h, .29*r, axis)

    def books(self, q, count, angle=0., w=23., length=37.) -> None:
        """Hard covers over fine ruled page blocks with gilt headbands on the spine."""
        for i in range(count):
            turn = angle + .108*sin(7*i)
            u = X*cos(turn) + Z*sin(turn)
            v = np.cross(u, Y)
            c = PAINTS[(3*i+5) % 7]
            for h in (.53, 8.53):
                self.block(q+Y*h, u*w, Y*.53, v*length, c)
            self.block(q+Y*4.53, u*(w-.88), Y*3.47, v*(length-.96), PAPER, 'SK_Pages')
            for side in (-1, 1):
                edge = q+Y*4.53+side*(w-.55)*u
                self.block(edge, u*.55, Y*3.47, v*length, c)
                for end in (-.81, .81):
                    self.block(edge+end*length*v, u*.61, Y*3.6, v*.95, BRASS)
            q = q + Y*9.06

    def clip(self, base, u, v, size, colour) -> None:
        """One length of wire coiled into two nested hairpins, lying in the u,v plane."""
        line = [(-.72, .24)]
        for x, r, side, offset in ((.6, .24, 1, 0), (-.6, .195, -1, -.045), (.53, .15, 1, 0)):
            line.extend((x+side*r*sin(a), offset+side*r*cos(a)) for a in np.linspace(0, np.pi, 8))
        line.append((-.36, -.15))
        pts = [base+(u*x+v*y)*size for x, y in line]
        for a, b in zip(pts, pts[1:]):
            self.rod(a, b, size*.037, colour, 6)

    def plane(self, c, forward, bank, size) -> None:
        """Paper dart with two turned-down flaps, a deep keel and contrasting wing stripes."""
        tip = c+forward*size
        for side in (-1, 1):
            wing = side*np.cross(Y, forward)*cos(bank) + Y*(.14+side*sin(bank))
            inner = c + size*(.09*wing - .58*forward)
            outer = c + size*(.84*wing - .85*forward)
            fold = c - (.5*forward + .31*Y)*size
            for a, b, colour in ((fold, inner, STEEL), (inner, outer, PAPER), (outer, outer-Y*.138*size, BLUE)):
                normal = np.cross(a-tip, b-tip)
                normal /= np.linalg.norm(normal)
                for sign in (-1, 1):
                    self.tri(0, *[self.vertex(pt, normal*sign, uv, col=colour) for pt, uv in
                                  ((tip, (0, 0)), (a, (.5, 1)), (b, (1, 1)))][::sign])
            for t, colour in ((.73, RED), (.8, BLUE)):
                a = outer-tip
                b = inner-tip
                self.flat_quad(0, [tip+.055*Y+d for d in (t*a, t*b, (t+.055)*b, (t+.055)*a)][::side], UV, colour)


def lamp(ctx, mesh: Paint, base, inward, colour, reach=30.) -> None:
    """Hinged anglepoise with a weighted stand, paired links, rolled shade and visible bulb."""
    mesh.lathe(base, Y, ((0, 10, INK), (1.4, 10, colour), (3.2, 8, colour), (4.6, 3, colour)))
    side = np.cross(inward, Y)
    elbow = base - 13*inward + Y*25
    socket = base + inward*reach + Y*38
    for a, b in ((base+3*Y, elbow), (elbow, socket)):
        for sign in (-1, 1):
            mesh.rod(a+side*sign*1.6, b+side*sign*1.6, .89, colour)
        mesh.rod(b-side*3, b+side*3, 2.5, INK)
        mesh.rod(b-side*3.3, b+side*3.3, 1.1, GOLD)
    mesh.lathe(socket, -Y, ((0, 3, INK), (3, 3, colour), (5, 6, colour), (13, 12, INK),
                            (14, 12.2, GOLD), (14, 11.6, PAPER), (9, 6, PAPER)))
    mesh.lathe(socket, -Y, ((10, 4, PAPER), (14.2, 5, GOLD), (16, 3, PAPER)), material='SK_Lamp')
    light(ctx, socket-17*Y, 20, 12)


def light(ctx, pos, radius=14, power=7) -> None:
    ctx.layout['bakedLights'].append({'pos': pos.tolist(), 'color': [1, .59, .25],
                                     'range': radius, 'intensity': power})
