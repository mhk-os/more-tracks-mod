# myoo-ignore: comments-in-file-header
"""Cut-out cards on the terrain: crossed clumps (grass, reeds, bushes), ground patches and bands of trees at the rim.

Every helper puts its cards into meshes chunked by 96 m squares, so the engine can cull them.
"""
import numpy as np

from .meshdata import MeshData
from .terrain import Terrain

CHUNK = 96.0
PATCH_LIFT = 0.05


class Foliage:
    """Plant cards, their sizes times Track.size like the props'."""

    def __init__(self, terrain: Terrain, rng: np.random.Generator):
        self.terrain = terrain
        self.track = terrain.track
        self.g = self.track.size
        self.rng = rng
        self.meshes: dict[str, MeshData] = {}
        self.min = np.array(self.track.terrain_min) - 400.0

    def mesh(self, prefix: str, x: float, z: float) -> MeshData:
        name = f"{prefix}_{int((x - self.min[0]) // CHUNK):02d}_{int((z - self.min[1]) // CHUNK):02d}"
        if name not in self.meshes:
            self.meshes[name] = MeshData(name, [])
        return self.meshes[name]

    def clumps(self, prefix: str, material: str, points: np.ndarray, size: tuple, height: tuple, tints=None) -> int:
        """Crossed pairs of cards at points (x, z) on the terrain, or (x, y, z) at a given height. None stands under a
        cave's mountain cap."""
        if len(points) == 0:
            return 0
        pts = np.asarray(points, float)
        xz = pts[:, [0, 2]] if pts.shape[1] == 3 else pts
        keep = ~self.terrain.capped(xz)
        pts, xz = pts[keep], xz[keep]
        tints = None if tints is None else np.asarray(tints)[keep]
        hs = pts[:, 1] if pts.shape[1] == 3 else self.terrain.surface(xz)
        for k, (q, h) in enumerate(zip(xz, hs)):
            mesh = self.mesh(prefix, q[0], q[1])
            slot = mesh.slot(self.track.mat(material))
            w = self.rng.uniform(*size) / 2 * self.g
            ht = self.rng.uniform(*height) * self.g
            yaw = self.rng.uniform(0, np.pi)
            base = np.array([q[0], h - 0.05, q[1]])
            uv = (1.0, 0.0) if self.rng.random() < 0.5 else (0.0, 1.0)
            col = tuple(tints[k]) if tints is not None else (1, 1, 1)
            mesh.card(slot, base, w, ht, yaw, uv, col)
            mesh.card(slot, base, w, ht, yaw + np.pi / 2, uv, col)
        return len(pts)

    def patches(self, prefix: str, material: str, points: np.ndarray, size: tuple, tints=None, steps: int = 3) -> int:
        """Ground patches lying on the terrain (small grids following its surface), turned at random."""
        for k, q in enumerate(np.asarray(points, float)):
            if self.terrain.capped(q[None])[0]:
                continue
            mesh = self.mesh(prefix, q[0], q[1])
            slot = mesh.slot(self.track.mat(material))
            half = self.rng.uniform(*size) / 2 * self.g
            yaw = self.rng.uniform(0, 2 * np.pi)
            ax = np.array([np.cos(yaw), np.sin(yaw)]) * half
            az = np.array([-np.sin(yaw), np.cos(yaw)]) * half
            col = tuple(tints[k]) if tints is not None else (1, 1, 1)
            grid = {}
            for i in range(steps + 1):
                for j in range(steps + 1):
                    u, v = i / steps, j / steps
                    p = q + ax * (2 * u - 1) + az * (2 * v - 1)
                    y = self.terrain.surface(p)[0] + PATCH_LIFT
                    grid[(i, j)] = mesh.vertex((p[0], y, p[1]), self.terrain.normal_at(p)[0], (u, v), (0, 0), col)
            for i in range(steps):
                for j in range(steps):
                    a, b, c, d = grid[(i, j)], grid[(i, j + 1)], grid[(i + 1, j + 1)], grid[(i + 1, j)]
                    mesh.quad(slot, a, b, c, d)
        return len(points)

    def trees(self, prefix: str, material: str, points: np.ndarray, height: tuple, aspect: float, columns: int = 3,
              tints=None) -> int:
        """Single trees as crossed cards, each of one tree of an atlas with `columns` trees side by side (aspect is
        one tree's width over its height). Each stands on the lowest ground round its trunk, so none floats on a
        slope, and none under a cave's mountain cap."""
        placed = 0
        for k, q in enumerate(np.asarray(points, float)):
            if self.terrain.capped(q[None])[0]:
                continue
            h = self.rng.uniform(*height) * self.g
            trunk = q + np.array([[np.cos(a), np.sin(a)] for a in np.linspace(0, 2 * np.pi, 5)]) * h * 0.04
            base = np.array([q[0], float(self.terrain.surface(trunk).min()) - 0.15, q[1]])
            mesh = self.mesh(prefix, q[0], q[1])
            slot = mesh.slot(self.track.mat(material))
            u0 = int(self.rng.integers(0, columns)) / columns
            yaw = self.rng.uniform(0, np.pi)
            col = tuple(tints[k]) if tints is not None else (0.92, 0.96, 1.0)
            for turn in (0.0, np.pi / 2):
                mesh.card(slot, base, h * aspect / 2, h, yaw + turn, (u0, u0 + 1 / columns), col)
            placed += 1
        return placed

    def tree_bands(self, material: str, rings: tuple, aspect: float, ok=None) -> int:
        """Cards of a tree band texture (3 clumps side by side, each with clear edges) on rectangles around the
        valley centre, rings of (half x, half z, height). Each card stands on the lowest ground under it, and cards on
        steep ground or where ok(xz) is false are left out."""
        cx, cz = self.track.centre
        count = 0
        for hx, hz, height in rings:
            height *= self.g
            width = height * aspect
            per = 4 * (hx + hz)
            n = int(per / (width * 0.7))
            for k in range(n):
                s = (k + self.rng.uniform(-0.2, 0.2)) / n * per
                q = _on_rect(s, hx, hz) + np.array([cx, cz])
                yaw = np.arctan2(q[0] - cx, q[1] - cz)
                side = np.array([np.cos(yaw), -np.sin(yaw)])
                across = q + side * np.linspace(-0.5, 0.5, 5)[:, None] * width
                hs = self.terrain.surface(across)
                if hs.max() - hs.min() > height * 0.45 or (ok is not None and not ok(across).all()):
                    continue
                h = height * self.rng.uniform(0.85, 1.15)
                mesh = self.mesh("TreeBand", q[0], q[1])
                u0 = int(self.rng.integers(0, 3)) / 3
                mesh.card(mesh.slot(self.track.mat(material)), np.array([q[0], hs.min() - 0.6, q[1]]), width / 2, h, yaw,
                          (u0, u0 + 1 / 3), (0.92, 0.96, 1.0))
                count += 1
        return count


def _on_rect(s: float, hx: float, hz: float) -> np.ndarray:
    sides = [(2 * hx, np.array([-hx, -hz]), np.array([1, 0])), (2 * hz, np.array([hx, -hz]), np.array([0, 1])),
             (2 * hx, np.array([hx, hz]), np.array([-1, 0])), (2 * hz, np.array([-hx, hz]), np.array([0, -1]))]
    for length, start, d in sides:
        if s <= length:
            return start + d * s
        s -= length
    return np.array([-hx, -hz])
