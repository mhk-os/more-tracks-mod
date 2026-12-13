# myoo-ignore: comments-in-file-header
"""Local carving tools shared by the forest and sawmill."""
from math import cos, sin, tau

import numpy as np

from ..meshdata import MeshData

X, Y, Z = np.eye(3)


def frame(road, point: tuple) -> tuple:
    s = road.spline
    d = s.nearest(np.asarray(point))[0][0]
    return s.point(d), s.right(d), s.tangent(d)


def reserve(ctx, p, radius: float) -> None:
    ctx.props.occupied.append((p[0], p[2], radius))


def site(ctx, x: float, z: float) -> np.ndarray:
    return np.array([x, ctx.terrain.surface(np.array([[x, z]]))[0], z])


def beam(m: MeshData, a, b, half: float, mat='Wood') -> None:
    """Square-cut beam, including the end faces on a slope."""
    span = (b - a) / 2
    side = np.cross(span, Y if abs(span[1]) < 0.99 * np.linalg.norm(span) else X)
    side *= half / np.linalg.norm(side)
    m.box(m.slot('FR_' + mat), a + span, side, np.cross(span, side) / np.linalg.norm(span), span, uv_scale=6)


def turned(m: MeshData, mat: str, origin, axis, profile, n: int, *, cap='', tile=8, tint=(1, 1, 1),
           flute=0.0, phase=0.0, moss=False) -> None:
    """Revolve (distance along axis, radius) rings; keep a shared seam in each figured log.

    Axial quads wind from increasing angle towards increasing height. End UVs centre the
    annual rings on the cut, rather than wrapping the grain of the bark over the end.
    """
    u = np.cross(axis, Z if abs(axis[2]) < 0.95 else Y)
    u /= np.linalg.norm(u)
    v = np.cross(axis, u)
    angles = np.linspace(0, tau, n + 1)
    radials = np.outer(np.cos(angles), u) + np.outer(np.sin(angles), v)
    radii = 1 + flute * (0.62 * np.sin(angles * 3 + phase) + 0.38 * np.cos(angles * 5 - phase))
    repeats = max(1, round(tau * max(r for _, r in profile) / tile))
    slot = m.slot('FR_' + mat)
    for k, (h, r) in enumerate(profile):
        centre = origin + h * axis
        positions = centre + radials * (radii * r)[:, None]
        lo, hi = profile[max(k - 1, 0)], profile[min(k + 1, len(profile) - 1)]
        normals = radials * (hi[0] - lo[0]) - axis * (hi[1] - lo[1])
        normals /= np.linalg.norm(normals, axis=1)[:, None]
        colour = np.asarray(tint) * (0.66 + 0.34 * k / (len(profile) - 1))
        base = len(m.v)
        for i in range(n + 1):
            m.vertex(positions[i], normals[i], (repeats * i / n, h / tile), col=colour)
        if k:
            if moss and k == len(profile) - 1:
                slot = m.slot('FR_Moss')
            for i in range(base, base + n):
                m.quad(slot, i - n - 1, i - n, i + 1, i)
        if cap and k in (0, len(profile) - 1):
            normal = axis if k else -axis
            end = m.slot('FR_' + ('Moss' if k and moss else cap))
            hub = m.vertex(centre, normal, (0.5, 0.5), col=tint)
            for a, point in zip(angles, positions):
                j = m.vertex(point, normal, (0.5 + 0.5 * cos(a), 0.5 + 0.5 * sin(a)), col=tint)
                if j > hub + 1:
                    left, right = (j - 1, j) if k else (j, j - 1)
                    m.tri(end, hub, left, right)


def log(m: MeshData, a, b, radius: float, n=8, mat='Bark', cap='Rings') -> None:
    length = np.linalg.norm(b - a)
    turned(m, mat, a, (b - a) / length, ((0, radius), (length, radius)), n, cap=cap, tile=5)


def stone(m: MeshData, p, r: float, h: float) -> None:
    turned(m, 'Cliff', p, Y, ((-h, r * 0.63), (0, r), (h * 0.64, r * 0.83), (h, r * 0.48)),
           7, flute=0.22, phase=p[0], cap='Cliff', moss=True)


def lantern(m: MeshData, p, r=0.68) -> None:
    turned(m, 'Lantern', p, Y, ((-r, r * 0.6), (0.85 * r, r)), 6, cap='Lantern')
    turned(m, 'Iron', p, Y, ((r * 0.82, 1.4 * r), (r * 1.55, r * 0.41)), 6, cap='Iron')
    turned(m, 'Iron', p, Y, ((-r * 1.28, 0.85 * r), (-r * 0.95, r)), 6, cap='Iron')


def lamplight(ctx, p, intensity: float, reach: float) -> None:
    """Oil light on the open side of a fixture, outside its iron shade."""
    ctx.layout.setdefault('bakedLights', []).append(
        {'pos': p.tolist(), 'color': [1, 0.61, 0.21], 'intensity': intensity, 'range': reach})


def badge(m: MeshData, p, right, forward, index: int, width: float, *, flip=False) -> None:
    """Inlaid name boards and arrows, facing the approaching driver."""
    x, y = right * width / 2, Y * width / 4
    m.box(m.slot('FR_Wood'), p + forward * 0.27, x * 1.04, y * 1.08, forward * 0.26, uv_scale=6)
    u, v = index % 2 / 2, 1 - index // 2 / 3
    l, r = u + 0.004, u + 0.496
    if flip:
        l, r = r, l
    m.flat_quad(m.slot('FR_Badges'), (p - x - y, p - x + y, p + x + y, p + x - y),
                ((l, v - 0.33), (l, v - 0.003), (r, v - 0.003), (r, v - 0.33)))


def marker(ctx, m: MeshData, point: tuple, side: int, index=5, width=8.5) -> None:
    road = ctx.world.main
    s = road.spline
    d = s.nearest(np.array(point))[0][0]
    forward, right = s.tangent(d), s.right(d)
    q = s.point(d) + right * side * (road.bound_at(d) + width / 2 + 1.2)
    base = site(ctx, q[0], q[2])
    p = (base if road.zone(d).item() == 'meadow' else q) + Y * (width / 4 + 2.4)
    beam(m, base - Y, p + Y * (width / 4), 0.42)
    badge(m, p - forward * 0.65, right, forward, index, width, flip=index == 5 and side > 0)
    reserve(ctx, q, width * 0.64)


def sound(ctx, p, name: str, volume: float, fade: int) -> None:
    ctx.layout.setdefault('sounds', []).append({'clip': f'fr_{name}.ogg', 'pos': p.tolist(),
                                                 'volume': volume, 'full': 5, 'fade': fade})
