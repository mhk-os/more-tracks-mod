# myoo-ignore: comments-in-file-header
"""Placement of the Meshy props: deterministic for the seed, clear of the roads, the water and each other.

A placement is (prefab, group, position, yaw degrees, scale) in Unity's frame; models face +z at yaw 0. The scales
the tracks give are relative to the props' modelled size and come out times Track.size, like the roads.
"""
import numpy as np

from .terrain import Terrain
from .world import World


def along_x(direction: np.ndarray) -> float:
    """Yaw in degrees that turns a model's local +x axis to the horizontal direction (x, y, z)."""
    return float(np.degrees(np.arctan2(-direction[2], direction[0])))


class Props:
    def __init__(self, world: World, terrain: Terrain, sizes: dict, seed: int, blocked=None):
        self.world = world
        self.terrain = terrain
        self.sizes = sizes
        self.g = world.track.size
        self.rng = np.random.default_rng(seed)
        self.blocked = blocked
        self.items: list[dict] = []
        self.occupied: list[tuple] = []

    def r(self, a: float, b: float) -> float:
        return float(self.rng.uniform(a, b))

    def footprint(self, prop: str, scale: float) -> float:
        if prop not in self.sizes:
            return 0.0
        sx, _, sz = self.sizes[prop]
        return max(sx, sz) * 0.5 * scale * self.g

    def free(self, x: float, z: float, r: float) -> bool:
        return all((x - ox) ** 2 + (z - oz) ** 2 >= (r + orr) ** 2 for ox, oz, orr in self.occupied)

    def place(self, prop: str, group: str, x: float, z: float, yaw: float, scale: float = 1.0, margin: float = 1.0,
              force: bool = False, water_ok: bool = False, y: float | None = None) -> dict | None:
        """Places prop on the terrain (or at height y) unless it would touch a road, water, another prop or blocked
        ground."""
        if prop not in self.sizes:
            return None
        rad = self.footprint(prop, scale)
        q = np.array([[x, z]])
        if not force:
            if self.world.clearance(q)[0] < rad + margin or not self.free(x, z, rad) or self.terrain.capped(q)[0]:
                return None
            if self.blocked is not None and self.blocked(x, z, rad):
                return None
            if not water_ok and self.world.water_distance(q)[0] < 1.5 + rad:
                return None
        ring = np.array([[x + np.cos(a) * rad * 0.6, z + np.sin(a) * rad * 0.6] for a in np.linspace(0, 2 * np.pi, 4, endpoint=False)])
        if y is None:
            y = float(min(self.terrain.surface(q)[0], self.terrain.surface(ring).min())) - 0.08
        item = {"prefab": prop, "group": group, "pos": [x, y, z], "yaw": float(yaw), "scale": float(scale * self.g), "radius": rad}
        self.items.append(item)
        self.occupied.append((x, z, rad))
        return item

    def face_road(self, x: float, z: float, ahead: float = 0.0) -> float:
        """Yaw that turns a model's front to the nearest road (to a point `ahead` metres before the nearest one)."""
        q = np.array([[x, z]])
        best, road = np.inf, self.world.main
        for rd in self.world.roads:
            d, dist = rd.spline.nearest(q)
            c = dist[0] - rd.barrier_at(d)[0]
            if c < best:
                best, road = c, rd
        d, _ = road.spline.nearest(q)
        p = road.spline.point(d[0] - ahead)
        return float(np.degrees(np.arctan2(p[0] - x, p[2] - z)))

    def scatter(self, prop: str, group: str, count: int, area: tuple, scale: tuple, margin: float, accept=None,
                tries: int = 40) -> int:
        """Up to count props at random spots in area (x0, z0, x1, z1) where accept(x, z) holds."""
        placed = 0
        for _ in range(count * tries):
            if placed >= count:
                break
            x, z = self.r(area[0], area[2]), self.r(area[1], area[3])
            if accept is not None and not accept(x, z):
                continue
            if self.place(prop, group, x, z, self.r(0, 360), self.r(*scale), margin):
                placed += 1
        return placed

    def along_road(self, road, prop: str, group: str, step: float, offset: float, scale: tuple, margin: float,
                   sides=(-1.0, 1.0), start: float = 0.0, end: float | None = None, face: bool = True) -> int:
        """Props every step metres beside a road, offset metres beyond its barrier."""
        s = road.spline
        placed = 0
        for d in np.arange(start, s.length if end is None else end, step):
            for side in sides:
                sc = self.r(*scale)
                p = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + offset + self.footprint(prop, sc))
                yaw = self.face_road(p[0], p[2]) if face else self.r(0, 360)
                if self.place(prop, group, p[0], p[2], yaw, sc, margin):
                    placed += 1
        return placed
