# myoo-ignore: comments-in-file-header
"""Moving foam over the three HD streams, spring falls and the rideable sluice."""
from math import atan2, cos, degrees, sin

import numpy as np

from ..meshdata import MeshData
from .forest_shapes import Y, Z, beam, lamplight, lantern, reserve, site, sound, stone, turned


def cascade(ctx, mouth, direction, height: float, width: float) -> None:
    """Split the flow at the lip and carry it over a second shelf into the spray pool."""
    m = MeshData(f'Whitewater{int(mouth[0])}', [])
    right = np.cross(Y, direction)
    reserve(ctx, mouth - direction * 11, 24)
    for distance, scale in ((-14, 1.0), (-6, 0.53)):
        q = mouth + direction * distance
        stone(m, q, width * 0.85, height * scale)
        for side in (-1, 1):
            stone(m, q + right * side * width * 0.67, width * 0.46, height * (scale + 0.11))
    # The overhanging stream leaves each ledge on a shallow arc, then falls almost vertically.
    for layer in range(3):
        rows = [(-12, 1.04), (-8, 1.04), (-5, 1.0), (-3.4, 0.89), (-2.2, 0.62), (-2, 0.56),
                (0.2, 0.55), (2.1, 0.51), (3.4, 0.37), (4.6, 0.08), (5, -0.035)]
        v = 0
        for k, (off, fraction) in enumerate(rows):
            q = mouth + Y * height * fraction + direction * (off + layer * 0.35)
            q += right * width * (layer - 1) * (0.21 + k * 0.007)
            span = right * width * (0.131 + k * 0.004 + 0.019 * cos(k * 1.2 + layer))
            if k:
                end = v + np.linalg.norm(q - previous) / 10
                m.flat_quad(m.slot('FR_Cascade'), (a, q - span, q + span, b), ((0, v), (0, end), (1, end), (1, v)))
                v = end
            previous, a, b = q, q - span, q + span
    for k in range(15):
        p = mouth + (5.1 + (k % 3) * 0.61) * direction + right * (k - 7) * width / 14
        r = 1.5 + 0.91 * sin(k * 2.2)
        turned(m, 'Froth', p, Y, ((-1, r), (0.4, r), (1.3, r * 0.53), (1.6, 0.1)), 6, phase=k, flute=0.25)
    sound(ctx, mouth, 'brook', 0.92, 83)
    ctx.details.append(m)


def ribbon(m, points, slot, tile: float) -> None:
    """Pairs are ordered left, right looking downstream. Increasing V follows the current."""
    for (a, b, d0), (c, e, d1) in zip(points[:-1], points[1:]):
        m.flat_quad(slot, (a, c, e, b), ((0, d0 / tile), (0, d1 / tile), (1, d1 / tile), (1, d0 / tile)))


def streams(ctx) -> None:
    for water in ctx.world.waters:
        s, spec = water.spline, water.spec
        m = MeshData(f'Rapids{spec.name}', [])
        pts = []
        for d in np.arange(2, s.length - 2, 3):
            c, right = s.point(d), s.right(d)
            c[1] += spec.level + 0.1
            centre = c + 0.12 * spec.half * sin(d / 29) * right
            w = right * spec.half * (0.5 + 0.13 * cos(d / 13))
            pts.append((centre - w, centre + w, d))
        ribbon(m, pts, m.slot('FR_Ripples'), 15)
        for i, d in enumerate(np.arange(18, s.length - 12, 15)):
            side = 1 if i % 2 else -1
            p = s.point(d) + s.right(d) * side * (spec.half - 1 + sin(d))
            xz = p[[0, 2]][None]
            if ctx.world.bound_clearance(xz)[0] < 6 or min(p[0], p[2]) < -518:
                continue
            q = site(ctx, p[0], p[2])
            stone(m, q, 3.8 + cos(i), 4.7 + 1.1 * sin(i))
            reserve(ctx, q, 5)
        ctx.details.append(m)
    cascade(ctx, np.array([87, 5, -273]), np.array([-0.96, 0, -0.28]), 22, 16)
    # Keep the view from both forks open across the pool to the cabin steps.
    reserve(ctx, np.array([113, 18, 328]), 19)
    reserve(ctx, np.array([118, 18, 375]), 15)
    cascade(ctx, np.array([88, 17, 341]), np.array([0.6, 0, -0.8]), 29, 18)
    cascade(ctx, np.array([5, 15.3, 251]), Z, 21, 14)
    sound(ctx, np.array([-151, 2, -402]), 'brook', 0.61, 43)
    sound(ctx, np.array([28, 17, 292]), 'brook', 0.67, 45)


def flume(ctx) -> None:
    """The wet lane swaps sides at each settling box. Dry boards leave room to brake for the next turn."""
    road = ctx.world.main
    s = road.spline
    start, end, _ = next(span for span in road.zones if span[2] == 'flume')
    m = MeshData('FlumeTimber', [])
    for side in (-1, 1):
        for k, d in enumerate(np.linspace(start, end, 98)):
            foot = s.point(d) + s.right(d) * side * 15.3
            if k:
                m.beam(m.slot('FR_Heartwood'), last, foot, 1.9, -1.7, 4.6, 7, ends=False)
                m.beam(m.slot('FR_Planks'), last, foot, 2.1, 2.9, 0.51, 6, ends=False)
            if k % 4 == 0:
                beam(m, foot - Y * 2, foot + Y * 3.9, 0.81)
                reserve(ctx, foot, 3.5)
            if k % 16 == 0:
                lantern(m, foot + Y * 4.5, 0.73)
                if side == (1 if k % 32 else -1):
                    lamplight(ctx, foot + Y * 4.5 - s.right(d) * side, 4, 11)
            last = foot
    # Short trigger boxes follow the bends without accelerating karts on the dry half.
    spans = ((0.025, 0.244, -1), (0.285, 0.463, 1), (0.51, 0.685, -1), (0.735, 0.95, 1))
    for lo, hi, side in spans:
        a, b = start + lo * (end - start), start + hi * (end - start)
        pts = []
        for d in np.linspace(a, b, 48):
            p, r = s.point(d) + Y * 0.16, s.right(d)
            flow = min(1.0, (d - a) / 6, (b - d) / 6)
            width = flow * 4.5 + 0.81
            c = p + r * side * (7.6 + (1 - flow) * 5.85)
            pts.append((c - width * r, c + width * r, d))
        ribbon(m, pts, m.slot('FR_Current'), 11)
        out = s.right(a) * side
        mouth = s.point(a) + 15.1 * out + 2.4 * Y
        for sign in (-1, 1):
            beam(m, mouth + s.tangent(a) * sign * 2.1 - Y * 2.4,
                 mouth + s.tangent(a) * sign * 2.1 + Y * 1.8, 0.38, 'Wood')
        beam(m, mouth - s.tangent(a) * 2.4 + Y * 1.75, mouth + s.tangent(a) * 2.4 + Y * 1.75, 0.39)
        top = mouth + Y * 1.55
        toe = s.point(a) + 12.35 * out + 0.15 * Y
        edge = s.tangent(a) * 1.9 * side
        m.flat_quad(m.slot('FR_Cascade'), (top - edge, toe - edge, toe + edge, top + edge),
                    ((0, 0), (0, 1), (1, 1), (1, 0)))
        count = int(np.ceil((b - a - 8) / 11))
        edges = np.linspace(a + 4, b - 4, count + 1)
        for left, right in zip(edges[:-1], edges[1:]):
            middle = (left + right) / 2
            forward = s.tangent(middle)
            centre = s.point(middle) + s.right(middle) * side * 7.6 + Y
            length = np.linalg.norm(s.point(right) + s.right(right) * side * 7.6 - s.point(left) - s.right(left) * side * 7.6)
            ctx.layout.setdefault('zones', []).append({'kind': 'Push', 'centre': centre.tolist(),
                                                        'size': [9.4, 4.6, float(length)], 'value': 4.5,
                                                        'yaw': degrees(atan2(forward[0], forward[2]))})
        sound(ctx, s.point((a + b) / 2), 'brook', 0.42, 43)
    ctx.details.append(m)


def waterways(ctx) -> None:
    streams(ctx)
    flume(ctx)
