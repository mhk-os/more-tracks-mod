# myoo-ignore: comments-in-file-header
"""Eroded shoulders, their cliff faces and a reset surface below the floating land."""
import numpy as np

from ..meshdata import MeshData
from ..roads import RUNOFF_DROP, samples
from ..track import smooth
from .the_junction_stone import UP, mesh


def _catch(ctx) -> None:
    """Drape one floor under every shelf, never through an adjacent lower road.

    Take the lowest nearby road at each shared grid corner. A kart leaving an
    edge will hit this long before the world kill plane. The jump's own closer
    drop is still the first surface under its gap.
    """
    floor = MeshData("FaultFloor", ["COL"])
    cell = 32
    levels = {}
    for road in ctx.world.roads:
        for p in road.spline.point(np.arange(0, road.spline.length, 16)):
            x, z = np.rint(p[[0, 2]] / cell).astype(int)
            for i in range(x - 4, x + 5):
                for j in range(z - 4, z + 5):
                    levels[i, j] = min(levels.get((i, j), np.inf), p[1] - 16)
    ids = {key: floor.vertex((key[0] * cell, y, key[1] * cell)) for key, y in levels.items()}
    for (i, j), a in ids.items():
        if (i, j + 1) in ids and (i + 1, j + 1) in ids and (i + 1, j) in ids:
            floor.quad(0, a, ids[i, j + 1], ids[i + 1, j + 1], ids[i + 1, j])
    ctx.collision["Drop"] = floor


def _reach(ctx, road, d, along, side, edge, marks, faults):
    """Vary the projection of each shelf independently, pinching at engineered spans."""
    s = road.spline
    t = d + 83 * side
    span = 25 + 10 * np.sin(t / 49) + 7 * np.cos(t / 21) + 4 * np.sin(t / 9)
    span += ctx.rng.uniform(-2.2, 2.2, len(d))
    if road.shortcut:
        span *= .46 * smooth((np.minimum(d, s.length - d) - 60) / 45)
        if road.name == "Salt":
            return np.zeros_like(d)
    else:
        for section in marks[:-1]:
            span *= smooth((np.abs(d - section[-1] - 160) - 224) / 55)
        span *= smooth((np.minimum(d, s.length - d) - 85) / 54)
        span *= smooth((np.abs(d - ctx.world.jumps[0].centre) - 29) / 46)
        if side > 0:
            for section, index in zip(marks, faults):
                span *= smooth((np.abs(d - section[index]) - 86) / 42)
        for k, a, b in ((3, 3, 10), (3, 16, 21), (4, 16, 19), (5, 2, 7)):
            span *= smooth(np.maximum(marks[k][a] - d, d - marks[k][b]) / 52)
    # Stop clear of the other line where the dry bed and crest part company.
    # Where the two lanes touch the shared road builder joins the decks itself.
    centre = along[:, [0, 2]]
    for other in ctx.world.roads:
        if other is road:
            continue
        od, distance = other.spline.nearest(centre)
        limit = (distance - other.barrier_at(od) - edge - 4) * .45
        span = np.minimum(span, np.maximum(limit, 0))
    # Limit the inner edge using the actual change of heading between adjacent
    # rings. This also covers abrupt changes of radius at a control point.
    forward = s.tangent(d)
    turn = np.diff(forward, axis=0)
    delta = (turn * s.right(d[:-1])).sum(axis=1) * side
    radius = np.diff(d) / np.maximum(delta, 1e-6)
    # Shortening the inside of a climbing turn also steepens it. Keep the
    # erosion line outside the steepest part of the fan.
    grade = np.abs(np.diff(along[:, 1])) / np.diff(d)
    radius *= np.clip(1 - grade / .31, 0, .78)
    limit = np.minimum(np.r_[radius[0], radius], np.r_[radius, radius[-1]])
    return np.minimum(span, np.maximum(limit - edge, 0))


def _strip(ctx, road, d, side, marks, faults) -> None:
    s, g = road.spline, ctx.world.track.size
    edge = road.barrier_at(d) + .6 * g
    along = s.point(d)
    reach = _reach(ctx, road, d, along, side, edge, marks, faults)
    out = s.right(d) * side
    inner = along + out * (edge - .36)[:, None] - UP * (RUNOFF_DROP * g + .048)
    outer = inner + out * (reach + .36)[:, None]
    # The rock face falls inward. It has no upward-facing, non-driveable cap.
    toe = outer - out * np.minimum(9, reach * .34 + 1)[:, None]
    toe -= np.outer(10 + 3 * np.sin(d / 14) + ctx.rng.random(len(d)) * 3, UP)
    zones = road.zone((d[:-1] + d[1:]) / 2)
    surface = cliff = None
    for i, zone in enumerate(zones):
        if zone not in road.open or max(reach[i], reach[i + 1]) < .1:
            continue
        if surface is None or d[i] - start >= 180:
            start = d[i]
            key = f"{road.name}_{side}_{int(start)}"
            surface = mesh("Terrace" + key)
            cliff = mesh("Scarp" + key, "Basalt")
            ctx.details.extend((surface, cliff))
        material = ctx.world.track.surfaces[zone]
        if material not in ("Sand", "Chalk"):
            material = "Cinder"
        slot = surface.slot("JX_" + material)
        physics = ctx.world.track.surface_physics[material]
        collision = ctx.collision[physics]
        # Share the exact triangles, including the diagonal on a changing grade.
        points = (inner[i], inner[i + 1], outer[i + 1], outer[i])
        rim = (outer[i], outer[i + 1], toe[i + 1], toe[i])
        if side < 0:
            points, rim = points[::-1], rim[::-1]
        ids = []
        for q in points:
            shade = .85 + .085 * np.sin(q[0] / 18 + q[2] / 15)
            ids.append(surface.vertex(q, UP, q[[0, 2]] / 17.6, col=(shade, shade, shade)))
        surface.quad(slot, *ids)
        collision.quad(0, *(collision.vertex(q) for q in points))
        cliff.flat_quad(0, rim, ((0, 1), (1, 1), (1, 0), (0, 0)))


def build(ctx, marks, faults) -> None:
    """Extend the deck at the same sample distances as Roads, outside its UV chart."""
    _catch(ctx)
    for key in ("Dirt", "Sand"):
        ctx.collision[key] = MeshData("Shelf" + key, ["COL"])
    for road in ctx.world.roads:
        d = samples(road)
        for side in (-1, 1):
            _strip(ctx, road, d, side, marks, faults)
