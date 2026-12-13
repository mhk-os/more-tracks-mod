# myoo-ignore: comments-in-file-header
"""Dressed stone, tapered bronze castings, masks and the scorpion idols of the dungeon."""
from math import cos, pi, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)
UV = ((0, 0), (0, 1), (1, 1), (1, 0))


def part(ctx, name: str) -> MeshData:
    mesh = MeshData(name, [])
    ctx.details.append(mesh)
    return mesh


def frame(road, d: float) -> tuple:
    s = road.spline
    return s.point(d), s.right(d), s.tangent(d)


def block(m: MeshData, mat: str, centre, x, y, z, tile: float = 10) -> None:
    m.box(m.slot('SP_' + mat), centre, x, y, z, uv_scale=tile)


def panel(m: MeshData, mat: str, centre, right, up) -> None:
    """One picture facing the observer (right as seen from in front)."""
    m.flat_quad(m.slot('SP_' + mat), (centre - right - up, centre - right + up,
                                    centre + right + up, centre + right - up), UV)


def waterfall(m: MeshData, centre, right, half_height: float) -> None:
    """V increases down the falls, as on the mountain strips. The shader samples V - 0.55t."""
    panel(m, 'Waterfall', centre, -right, -Y * half_height)


def taper(m: MeshData, mat: str, a, b, ra: float, rb: float, sides: int = 8, *,
          guide=Y, squash: float = 1, caps: bool = True) -> None:
    """Faceted frustum with the minor ellipse axis along the projected guide."""
    shaft = b - a
    length = np.linalg.norm(shaft)
    n = shaft / length
    r = np.cross(guide, n)
    if np.linalg.norm(r) < 0.001:
        r = np.cross(Z, n)
    r /= np.linalg.norm(r)
    u = np.cross(n, r)
    ring = [r * cos(tau * i / sides) + u * (sin(tau * i / sides) * squash) for i in range(sides)]
    slot = m.slot('SP_' + mat)
    for i, p in enumerate(ring):
        q = ring[(i + 1) % sides]
        lo, hi = i / sides * 2, (i + 1) / sides * 2
        m.flat_quad(slot, (a + p * ra, a + q * ra, b + q * rb, b + p * rb),
                    ((lo, 0), (hi, 0), (hi, length / 6), (lo, length / 6)))
    if caps:
        for c, radius, sign in ((a, ra, -1), (b, rb, 1)):
            face = [m.vertex(c + p * radius, n * sign, (0.5 + p @ r * 0.5, 0.5 + p @ u * 0.5 / squash))
                    for p in ring[::sign]]
            for i in range(1, sides - 1):
                m.tri(slot, face[0], face[i], face[i + 1])


def scorpion(m: MeshData, c, right, forward, size: float, *, stone: bool = False) -> None:
    """An armoured scorpion watching the approach from its plinth. Feet are on the plinth,
    the pincers reach out in front of it. The telson hooks down at the end of the arched tail.
    """
    shell, rim, jewel = ('Wall', 'Relief', 'AmberLamp') if stone else ('Gold', 'Bronze', 'BlueLamp')

    def pt(x: float, y: float, z: float):
        return c + size * (x * right + y * Y + z * forward)

    def cast(mat, a, b, ra, rb, squash=1, sides=7):
        taper(m, mat, pt(*a), pt(*b), size * ra, size * rb, sides, squash=squash)

    # Overlapping tergites with a contrasting band at each joint.
    for i, (z, w) in enumerate(((-1.6, 2.45), (-0.5, 2.68), (0.55, 2.45), (1.6, 2.12), (2.55, 1.68))):
        y = 2.6 - 0.13 * i
        cast(rim, (0, y, z - 0.66), (0, y, z + 0.68), w * 0.91, w * 0.79, 0.62, 10)
        cast(shell, (0, y, z - 0.62), (0, y, z + 0.36), w, w * 0.92, 0.62, 10)
    cast(shell, (0, 2.5, -3.1), (0, 2.65, -1.6), 1.95, 2.57, 0.68, 10)
    for side in (-1, 1):
        cast('Floor', (1.05 * side, 2.8, -3.25), (1.05 * side, 2.85, -3.02), 0.67, 0.73, 0.87)
        cast(jewel, (1.05 * side, 2.8, -3.36), (1.05 * side, 2.8, -3.22), 0.43, 0.51, 0.83)
        cast(rim, (0.62 * side, 2.0, -2.94), (0.48 * side, 1.38, -3.7), 0.46, 0.1)
        for i in range(4):
            pos = (i - 1.5) * 1.17
            knee = ((4.9 - abs(pos) * 0.25) * side, 2.9 - i * 0.17, pos * 1.73)
            heel = ((5.75 - abs(pos) * 0.3) * side, 0.38, pos * 2)
            cast(rim, (1.35 * side, 1.85, pos + 0.3), knee, 0.37, 0.57, sides=5)
            cast(shell, knee, heel, 0.62, 0.29, sides=5)
            cast(rim, heel, (heel[0] * 1.12, -0.02, heel[2] + 0.14), 0.35, 0.14, sides=5)
        # A bent arm and a palm with two hooked, separated fingers.
        cast(rim, (1.56 * side, 2.15, -1.8), (3.4 * side, 2.65, -3.9), 0.67, 0.9)
        cast(shell, (3.4 * side, 2.65, -3.9), (4.25 * side, 2.75, -5.3), 0.95, 1.35)
        cast(shell, (4.25 * side, 2.75, -5.24), (4.08 * side, 2.48, -6.26), 1.41, 1.36, 0.8)
        for palm, bend, tip in ((5.0, 5.37, 4.12), (3.24, 2.84, 3.57)):
            cast(shell, (palm * side, 2.6, -5.85), (bend * side, 2.1, -7.27), 0.66, 0.56)
            cast(rim, (bend * side, 2.1, -7.27), (tip * side, 1.87, -8.13), 0.57, 0.055)
    tail = [(0, 2.1, 2.7), (0.2, 2.2, 4.5), (0.65, 3.3, 5.8), (1.2, 5.35, 6),
            (1.47, 7.3, 5.26), (1.06, 8.44, 3.32), (0.36, 8.73, 1.1), (-0.65, 8.3, -0.94)]
    for i, (a, b) in enumerate(zip(tail, tail[1:])):
        radius = 1.16 - 0.066 * i
        mid = tuple(0.82 * x + 0.18 * y for x, y in zip(a, b))
        joint = tuple(0.6 * x + 0.4 * y for x, y in zip(a, b))
        cast(rim, a, joint, radius * 0.92, radius * 0.89)
        cast(shell, mid, b, radius * 1.11, radius * 0.95)
    cast(shell, tail[-1], (-1.46, 7.8, -2.36), 0.69, 1.15)
    cast(rim, (-1.46, 7.8, -2.36), (-1.72, 7.05, -3.36), 1.17, 0.73)
    cast(jewel, (-1.72, 7.05, -3.36), (-1.47, 5.32, -3.85), 0.82, 0.045)


def mask(m: MeshData, c, right, up, size: float, lamp: str) -> None:
    """A rain god's protruding brow, square scroll eyes, hooked nose and two fangs."""
    back = np.cross(right, up)

    def relief(mat, x, y, width, height, depth):
        # Start the raised features inside the backing plate, not flush with its back.
        inset = 0 if mat == 'Floor' else depth * 0.22
        block(m, mat, c + size * (right * x + up * y - back * ((depth + inset) / 2)),
              right * width * size, up * height * size, back * (depth - inset) * size / 2, 6 * size)

    relief('Floor', 0, 0, 3, 2.7, 0.56)
    relief('Gold', 0, -1.36, 2.3, 0.38, 1.24)
    relief('Wall', 0, 0.36, 0.51, 1.55, 1.92)
    relief('Gold', 0, -0.81, 0.57, 0.48, 2.33)
    for sign in (-1, 1):
        relief('Gold', sign * 1.68, 1.68, 1.3, 0.49, 1.5)
        relief('Gold', sign * 2.6, 0.65, 0.36, 0.74, 1.25)
        relief('Relief', sign * 1.42, 0.42, 0.91, 0.78, 0.92)
        relief(lamp, sign * 1.4, 0.44, 0.5, 0.41, 1.06)
        relief('Wall', sign * 1.67, -2.15, 0.35, 0.72, 1.13)
        relief('Relief', sign * 3.37, -0.43, 0.58, 1.32, 0.96)


def sun(m: MeshData, c, right, up, radius: float, *, broken: bool = False) -> None:
    """Gold calendar wheel, with missing wedges and dislodged voussoirs on the escape gate."""
    axis = np.cross(right, up)
    for i in range(24):
        a = i * tau / 24
        if broken and i in (0, 4, 10, 11, 17, 18, 19, 21):
            continue
        radial, tangent = right * cos(a) + up * sin(a), up * cos(a) - right * sin(a)
        d = radius * (1.06 if broken and i in (1, 5, 12, 20) else 1)
        # The inner edge is only 0.86 radii from the hub. Leave a seam between the 15-degree wedges.
        block(m, 'Bronze', c + radial * d, radial * (0.14 * radius), tangent * (0.112 * radius), axis * (radius * 0.12))
        face = c + radial * d - axis * (radius * 0.13)
        block(m, 'Gold', face, radial * (0.117 * radius), tangent * (0.103 * radius), axis * (0.025 * radius))
        if not i % 2:
            taper(m, 'Gold', c + radial * (d + radius * 0.12), c + radial * (d + radius * 0.44),
                  radius * 0.13, radius * 0.012, 4, guide=axis)
        else:
            block(m, 'AmberLamp', face - axis * (radius * 0.032), (radial + tangent) * (radius * 0.03),
                  (radial - tangent) * (radius * 0.03), axis * (radius * 0.02))


def pool(ctx, pos, *, cold: bool = False, intensity: float = 16, reach: float = 16) -> None:
    """Place the bake source just outside the carving, clear of the bowl's shadow."""
    colour = [0.045, 0.84, 1] if cold else [1, 0.46, 0.095]
    ctx.layout.setdefault('bakedLights', []).append(
        {'pos': pos.tolist(), 'color': colour, 'intensity': intensity, 'range': reach})


def torch(m: MeshData, foot, height: float, lamp: str = 'AmberLamp') -> None:
    """A blue crystal or three tongues of fire in a flared bronze bowl."""
    p = foot + Y * height
    taper(m, 'Floor', foot - Y, p, 1.15, 0.78, 6)
    taper(m, 'Gold', p - Y * 1.35, p + Y * 0.2, 0.95, 1.94, 8)
    taper(m, lamp, p + Y * 0.14, p + Y * 1.8, 1.33, 1.03, 6)
    if lamp == 'BlueLamp':
        taper(m, lamp, p + Y * 1.8, p + Y * 3.38, 1.03, 0.045, 6)
    else:
        taper(m, 'FlameCore', p + Y * 0.44, p + Y * 2.45, 1.39, 0.74, 7)
        taper(m, 'FlameCore', p + Y * 2.45, p + Y * 4.68 + X * 0.55, 0.74, 0.04, 7)
        for side in (-1, 1):
            taper(m, lamp, p + X * side + Y * 0.46, p + X * side * 1.65 + Y * (3 + side * 0.6), 0.61, 0.04, 5)
