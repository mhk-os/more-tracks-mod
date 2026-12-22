# myoo-ignore: comments-in-file-header
"""Turned wood, bent roots, glowing paper houses and the inhabitants of the marsh."""
from math import cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))
CREAM = (1, .9, .55)
WHITE = (1, 1, 1)
GOLD = (1, .39, .037)
JADE = (.032, .57, .51)
RUBY = (.87, .091, .124)
INK = (.024, .012, .048)


def shell(mesh, material, rings, color=WHITE, repeat=1) -> None:
    """Sweep equal-sized rings. A radius of zero closes an end with a triangle fan."""
    slot = mesh.slot('FF_' + material)
    last = None
    n = len(rings[0])
    for i, row in enumerate(rings):
        across = np.roll(row, -1, axis=0) - np.roll(row, 1, axis=0)
        axis = rings[min(len(rings)-1, i+1)] - rings[max(0, i-1)]
        normals = np.cross(axis, across)
        close = np.linalg.norm(across[0]) < 1e-6
        if close:
            normals[:] = np.mean(axis, axis=0) * (1 if i else -1)
        normals /= np.maximum(1e-8, np.linalg.norm(normals, axis=1)[:, None])
        shade = np.asarray(color) * (.8 + .2 * i / (len(rings)-1))
        ring = [mesh.vertex(row[k % n], normals[k % n], (k / n * repeat, i / (len(rings)-1)), col=shade)
                for k in range(n + 1)]
        if last is not None:
            for k in range(n):
                if not close:
                    mesh.tri(slot, last[k], ring[k], ring[k+1])
                if not previous_closed:
                    mesh.tri(slot, last[k], ring[k+1], last[k+1])
        last, previous_closed = ring, close


def turn(mesh, material, base, profile, color=WHITE, sides=8, repeat=1) -> None:
    angle = np.arange(sides) * tau / sides
    rim = X * np.cos(angle)[:, None] + Z * np.sin(angle)[:, None]
    shell(mesh, material, [base + Y * h + rim * radius for h, radius in profile], color, repeat)


def oval(mesh, p, radii, color, material='Paint', sides=8, steps=4) -> None:
    angle = np.arange(sides) * tau / sides
    x, y, z = radii
    rim = X * x * np.cos(angle)[:, None] + Z * z * np.sin(angle)[:, None]
    shell(mesh, material, [p + Y * y * sin(a) + rim * cos(a) for a in np.linspace(-pi/2, pi/2, steps+1)], color)


def branch(mesh, points, radii, material='Root', color=WHITE, sides=6) -> None:
    """Parallel transport a hexagonal stem around a bend without twisting the grain."""
    rings = []
    normal = np.cross(points[1] - points[0], X if abs((points[1] - points[0])[1]) > .01 else Y)
    angle = np.arange(sides) * tau / sides
    for i, (p, r) in enumerate(zip(points, radii, strict=True)):
        axis = points[min(len(points)-1, i+1)] - points[max(i-1, 0)]
        axis = axis / np.linalg.norm(axis)
        normal -= axis * np.dot(normal, axis)
        normal /= np.linalg.norm(normal)
        cross = np.cross(normal, axis)
        rings.append(p + r * (normal * np.cos(angle)[:, None] + cross * np.sin(angle)[:, None]))
    shell(mesh, material, rings, color)


def frog() -> MeshData:
    """One squat emerald bullfrog, toes on the origin plane and face towards approaching karts."""
    m = MeshData('Bullfrog', [])
    green, lime = (.07, .59, .112), (.39, .88, .069)
    oval(m, Y*2.15 + Z*.62, (3.4, 2.11, 2.94), green, sides=12, steps=6)
    oval(m, Y*2.18 - Z*.97, (2.79, 1.99, 2.17), CREAM, sides=12, steps=6)
    oval(m, Y*3.86 - Z*.96, (3.55, 1.9, 2.6), lime, sides=12, steps=6)
    for side in (-1, 1):
        right = X * side
        eye = right*1.89 + Y*5.1 - Z*1.43
        oval(m, eye, (1.36, 1.55, 1.36), green)
        oval(m, eye - Z*.57 + Y*.12, (1.13, 1.28, 1.13), WHITE, 'Gills')
        oval(m, eye - Z*1.45 + Y*.11 - right*.12, (.79, .84, .52), GOLD)
        oval(m, eye - Z*1.76 + Y*.12 - right*.12, (.51, .65, .28), INK)
        oval(m, eye - Z*2.01 + Y*.36 - right*.28, (.17, .18, .1), WHITE, 'Gills', 6)
        oval(m, right*.52 + Y*4.32 - Z*3.43, (.15, .16, .12), INK, sides=6)
        oval(m, right*2.32 + Y*3.79 - Z*2.83, (.53, .28, .23), (.99, .24, .12))
        oval(m, right*3.03 + Y*1.46 + Z*1.09, (1.32, 1.37, 2.08), lime)
        oval(m, right*2.19 + Y*1.68 - Z*1.87, (.64, 1.48, .73), green)
        for k in range(3):
            toe = right * (1.52 + k*.58) + Y*.29 - Z*(3.28 - abs(k-1)*.34)
            oval(m, toe, (.39, .28, .73), GOLD, sides=6)
            oval(m, toe + right*1.63 + Z*3.1, (.4, .27, 1), green, sides=6)
        for k in range(3):
            oval(m, right*(3.9 - .18*k) + Y*(2.27 + .15*k) + Z*(.48 + k*.71), (.24, .25, .31), green, sides=6)
    smile = [X*x + Y*(3.08 + x*x*.076) - Z*(3.41 - x*x*.098) for x in np.linspace(-2.2, 2.2, 11)]
    branch(m, smile, [.092]*11, 'Paint', INK)
    return m


def lantern(mesh, p, scale=1) -> None:
    """Ribbed silk stretched over a pair of bronze hoops."""
    def spun(material, profile, color, n):
        turn(mesh, material, p, [(s*scale, r*scale) for s, r in profile], color, 8, n)
    spun('Lantern', [(-1.54, .77), (-1, 1.31), (0, 1.49), (1, 1.31), (1.54, .77)], WHITE, 4)
    for sign in (-1, 1):
        y = 1.61*sign
        spun('Paint', [(y-.19, 0), (y-.19, .97), (y+.19, .97), (y+.19, 0)], INK, 1)
    spun('Paint', [(-3.23, .36), (-2.23, .14), (-2, .38), (-1.71, .14)], RUBY, 1)


def house(mesh, p, scale, roof) -> None:
    """Pagoda lantern on stilts with scalloped roof, gallery and paper screens."""
    def tower(material, profile, color=WHITE, repeat=4):
        turn(mesh, material, p, [(h*scale, r*scale) for h, r in profile], color, 10, repeat)
    tower('Wood', [(0, 0), (0, 11), (1.7, 11), (1.7, 0)])
    tower('Lantern', [(1.68, 7.7), (5, 8), (9, 7.7)], repeat=10)
    tower('Root', [(8.8, 8.2), (9.5, 8.2)])
    tower('Paint', [(9, 6), (8.2, 12.8), (9.4, 13.1), (10.3, 10), (13.7, 6.2), (14.2, 0)], roof)
    tower('Paint', [(8.27, 12.92), (9.03, 13.24)], GOLD)
    tower('Lantern', [(13.3, 4.3), (18.2, 4.3)], repeat=10)
    tower('Paint', [(17.7, 4), (17.1, 8.12), (18.5, 7.4), (21, 3.2), (26, 0)], roof)
    tower('Paint', [(17.12, 8.22), (17.61, 8)], GOLD)
    oval(mesh, p+Y*25.55*scale, (1.3*scale, 1.6*scale, 1.3*scale), GOLD, 'Gills')
    for k in range(10):
        a = tau*k/10
        r = (X*cos(a)+Z*sin(a))*scale
        for lower, upper, radius, width in ((-12, 4, 10, .45), (1, 10, 7.94, .46), (13, 19, 4.32, .25)):
            mesh.box(mesh.slot('FF_Wood'), p + r*radius + Y*(upper+lower)*scale*.5,
                     X*width*scale, Y*(upper-lower)*scale*.5, Z*width*scale, uv_scale=4)
        other = (X*cos(a + tau/10)+Z*sin(a + tau/10))*scale
        mesh.beam(mesh.slot('FF_Wood'), p+r*10, p+other*10, .5*scale, 3.65*scale, .5*scale, 4)
        if k % 2 == 0:
            lantern(mesh, p + r*11.85 + Y*6.79*scale, scale*.91)


def willow(mesh, p, h, phase) -> None:
    """A hollow bole with a fan of buttress roots and four drooping crowns."""
    drift = X * sin(phase) * .1 + Z * cos(phase) * .1
    branch(mesh, [p - Y*4, p + Y*h*.17, p + (.43*Y + drift)*h, p + Y*h*.71],
           [h*.135, h*.084, h*.078, h*.066], sides=8)
    for k in range(4):
        a = phase + k*pi/2
        r = X*cos(a) + Z*sin(a)
        branch(mesh, [p + Y*h*.26, p + (Y*.07 + .15*r)*h, p + .26*r*h - Y*5], [h*.07, h*.052, h*.018])
        crown = p + (.25*r + Y*(.75 + .08*cos(4.5*a)))*h
        branch(mesh, [p + (Y*.43+drift)*h, crown-Y*h*.13, crown], [h*.056, h*.04, h*.015])
        oval(mesh, crown, (.25*h, .24*h, .26*h), (.88, 1, .86), 'Leaf', 7)
        for j in (-1, 0, 1):
            b = a + j*.86
            base = crown + (X*cos(b)+Z*sin(b))*.196*h - Y*h*(.38+.08*cos(a*7+j))
            mesh.card(mesh.slot('FF_Fronds'), base, h*.15, crown[1]-base[1]+h*.083, pi/2-b)
    oval(mesh, p+Y*h*.87, (h*.28, h*.25, h*.27), WHITE, 'Leaf')


def mushroom(mesh, p, h, color) -> None:
    """Bell-shaped cap with a glowing skirt and spots."""
    def spun(mat, profile, tint):
        turn(mesh, mat, p, [(y*h, r*h) for y, r in profile], tint, 10)
    spun('Paint', [(-.22, .18), (.13, .12), (.55, .077), (.77, .14)], CREAM)
    spun('Gills', [(.59, .08), (.54, .31), (.58, .44)], (.25, 1, .74))
    spun('Paint', [(.58, .44), (.66, .45), (.87, .29), (.98, .13), (1, 0)], color)
    for k in range(6):
        a = tau*k/6
        q = p + (X*cos(a) + Z*sin(a))*.349*h + Y*.776*h
        oval(mesh, q, (.064*h, .068*h, .064*h), CREAM, 'Gills', 5, 3)
