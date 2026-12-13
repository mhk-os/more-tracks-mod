# myoo-ignore: comments-in-file-header
"""Four separate terrain grids. Keep the transfer strips empty except for the gate sills."""
from copy import copy

import numpy as np

from ..meshdata import MeshData
from ..terrain import Terrain
from ..track import smooth
from .the_junction_bounds import curtain

# Sky, surface, alternate line and range of the enclosing ridge in design metres.
_BASINS = (("Sun", "Ochre", "Eclipse", 68), ("Smog", "Sulphur", "Spine", 45),
           ("Reef", "Lagoon", "Salt", 56), ("Gear", "Foundry", "Gear", 38))


class _Basin:
    """Local height source for Terrain. No grid or nearest-point scan over the intervening void."""

    def __init__(self, world, marks, material: str, route: str, ridge: float):
        self.track = copy(world.track)
        self.track.ground_materials = (material,)
        self.track.cell = 6
        self.ridge = ridge
        main, branch = world.main, world.road(route)
        self.lines = ((main, marks[0], marks[-1]), (branch, 0, branch.spline.length))
        path = main.spline.point(np.arange(marks[0], marks[-1] + 1, 4))[:, [0, 2]]
        lo = np.floor(path.min(0) / 6) * 6 - 144
        hi = np.ceil(path.max(0) / 6) * 6 + 144
        self.track.terrain_min = lo
        self.track.terrain_size = hi - lo

    def region(self, name: str) -> dict:
        width, depth = self.track.terrain_size
        x, z = self.track.terrain_min + self.track.terrain_size / 2
        return {"centre": [x, 50, z], "size": [width + 8, 460, depth + 8],
                "material": f"JX_{name}Sky", "sheltered": name == "Reef"}

    def height(self, xz: np.ndarray) -> np.ndarray:
        """Project a small grid neighbourhood onto each road segment, including the side route.

        Every point along an open bank follows the grade. Between lanes, blend toward both edges
        rather than snapping to whichever centre is nearer. The ridges start beyond playable ground.
        """
        cell = self.track.cell
        shape = tuple((self.track.terrain_size / cell).astype(int) + 1)
        grid = xz.reshape(*shape, 2)
        extent = 156
        self.distance = np.full(shape, float(extent))
        level = np.zeros(shape)
        weights = np.zeros(shape)
        cap = np.full(shape, np.inf)
        # A 90 m disc can cover at most 180 m of a straight road. A longer span
        # means two arms of a bend share this bank. Never compare across routes.
        radius_of_search = 90
        first = np.full(shape, np.inf)
        last = np.zeros(shape)
        for road, start, end in self.lines:
            ds = np.linspace(start, end, int((end - start) / 4) + 2)
            line = road.spline.point(ds)
            reach = road.barrier_at(ds)
            dist = np.full(shape, extent ** 2, dtype=float)
            height = np.zeros(shape)
            width = np.zeros(shape)
            for k, (p, q) in enumerate(zip(line, line[1:])):
                i, j = np.rint((p[[0, 2]] - self.track.terrain_min) / cell).astype(int)
                radius = extent // cell + 2
                patch = np.s_[max(i - radius, 0):i + radius, max(j - radius, 0):j + radius]
                x, z = grid[patch].transpose(2, 0, 1)
                dx, dy, dz = q - p
                u = np.clip(((x - p[0]) * dx + (z - p[2]) * dz) / (dx * dx + dz * dz), 0, 1)
                d2 = (x - p[0] - u * dx) ** 2 + (z - p[2] - u * dz) ** 2
                if not road.shortcut:
                    near = d2 < radius_of_search ** 2
                    np.minimum(first[patch], ds[k], out=first[patch], where=near)
                    np.copyto(last[patch], ds[k], where=near)
                closer = d2 < dist[patch]
                dist[patch][closer] = d2[closer]
                height[patch][closer] = p[1] + u[closer] * dy
                width[patch][closer] = reach[k] + u[closer] * (reach[k + 1] - reach[k])
            np.sqrt(dist, out=dist)
            self.distance = np.minimum(self.distance, dist)
            edge = np.maximum(0, dist - width - 8)
            weight = 1 / (1 + edge * edge) ** 1.5
            weights += weight
            level += weight * height
            cap = np.minimum(cap, np.where(edge == 0, height, np.inf))
        x, z = grid.transpose(2, 0, 1)
        wave = np.sin(x / 39 - z / 32) + .5 * np.cos(x / 23 + z / 17)
        # Lift the hills behind each gate even where the road ends at the edge of the grid.
        h = np.where(np.isfinite(cap), cap, level / weights) - .16
        h += smooth((self.distance - 75) / 54) * self.ridge * (.88 + wave * .22)
        # Keep the whole width of both routes and the pads 26 m off centre.
        # Only lift vertices whose incident cells all become reset ground.
        fold = smooth((last - first - 2 * radius_of_search - 20) / 80)
        ridge = fold * smooth((self.distance - 42) / 22)
        self.infield = ridge > 0
        h += 10 * ridge
        return h.ravel()


def _tint(xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
    x, z = xz.T
    mottling = .86 + .07 * np.sin(x / 26 + z / 21) + .05 * np.cos(z / 8 - x / 15)
    return np.repeat(mottling[:, None], 3, axis=1)


def _mouths(ground: Terrain, road, ds, kinds: np.ndarray) -> None:
    """Keep the transfer deck clear. Catch drivers trying to pass outside the gate's piers."""
    for d, outward in ((ds[0], -1), (ds[-1], 1)):
        origin = road.spline.point(d)[[0, 2]]
        forward = road.spline.point(d + outward)[[0, 2]] - origin
        delta = ground.centres - origin
        depth = (delta @ forward).reshape(ground.hole.shape)
        across = abs(delta @ road.spline.right(d)[[0, 2]]).reshape(ground.hole.shape)
        ground.hole |= (depth > 27) & (depth < 155) & (across < 21)
        kinds[(depth > -12) & (depth < 155) & (across > 18) & (across < 82)] = "Bounds"


def _edges(bounds: MeshData, ground: Terrain, playable: np.ndarray) -> None:
    """Follow the exact grid edges between playable and reset triangles, not the portal holes."""
    solid = ~ground.hole
    x0, z0 = ground.min
    cell = ground.cell
    for axis, (di, dj) in enumerate(((1, 0), (0, 1))):
        shared = solid[:-1, :] & solid[1:, :] if axis == 0 else solid[:, :-1] & solid[:, 1:]
        for i, j in zip(*np.nonzero(shared & np.diff(playable, axis=axis))):
            i, j = i + di, j + dj
            x, z = x0 + i * cell, z0 + j * cell
            a = (x, ground.h[i, j], z)
            b = (x + dj * cell, ground.h[i + dj, j + di], z + di * cell)
            curtain(bounds, a, b, ground.track.size)


def build(ctx, marks) -> dict[str, Terrain]:
    """Use the same triangulation for the visible land, wheel contacts and scenery roots."""
    ctx.terrain.hole[:] = True
    ctx.layout["skyRegions"] = []
    grounds = {}
    for ds, (name, material, route, ridge) in zip(marks[1:-1], _BASINS):
        basin = _Basin(ctx.world, ds, material, route, ridge)
        ground = Terrain(basin)
        grounds[name] = ground
        ctx.layout["skyRegions"].append(basin.region(name))
        d = basin.distance
        nearest = np.minimum.reduce((d[:-1, :-1], d[1:, :-1], d[:-1, 1:], d[1:, 1:]))
        ground.hole[:] = nearest > 138
        physics = {"Sun": "Sand", "Smog": "Shoulder", "Reef": "Sand", "Gear": "Road"}[name]
        # Physics ends before the rising rim. Do not pave the empty strip behind either portal.
        cut = basin.infield
        playable = (nearest < 70) & ~(cut[:-1, :-1] | cut[1:, :-1] | cut[:-1, 1:] | cut[1:, 1:])
        kinds = np.where(playable, physics, "Bounds")
        _mouths(ground, ctx.world.main, ds, kinds)
        _edges(ctx.collision["Bounds"], ground, playable)
        for tile in ground.tiles(_tint):
            if len(tile):
                tile.name = name + tile.name
                ctx.details.append(tile)
        for kind, collision in ground.collision(kinds).items():
            ctx.collision.setdefault(kind, MeshData(name + kind, ["COL"])).merge(collision)
    return grounds
