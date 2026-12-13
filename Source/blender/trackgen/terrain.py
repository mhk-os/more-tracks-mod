# myoo-ignore: comments-in-file-header
"""Terrain height grid in tiles, each cell drawn with the ground material the track picks for it."""
import numpy as np

from .meshdata import MeshData
from .world import World

TILE = 16  # cells per terrain tile side
BLEND_LIFT = 0.04  # height of the material blends over the terrain
HOLE_JAG = 0.2     # a ground hole's rim wanders this share of its radius in and out
HOLE_WATER, HOLE_DROP, HOLE_WALL = 0.9, 0.75, 1.6  # depths under the ground of a hole's water, reset floor and rim wall


class Terrain:
    """Height grid of the terrain; surface() samples the triangulated surface itself, so details sit on it exactly."""

    def __init__(self, world: World):
        self.world = world
        t = world.track
        self.track = t
        self.cell = t.cell
        self.min = np.array(t.terrain_min, float)
        self.nx = int(round(t.terrain_size[0] / t.cell))
        self.nz = int(round(t.terrain_size[1] / t.cell))
        gx = self.min[0] + np.arange(self.nx + 1) * t.cell
        gz = self.min[1] + np.arange(self.nz + 1) * t.cell
        xx, zz = np.meshgrid(gx, gz, indexing="ij")
        self.xz = np.stack([xx.ravel(), zz.ravel()], axis=1)
        self.h = world.height(self.xz).reshape(self.nx + 1, self.nz + 1)
        self.normals = self._normals()
        cx = self.min[0] + (np.arange(self.nx) + 0.5) * t.cell
        cz = self.min[1] + (np.arange(self.nz) + 0.5) * t.cell
        xx, zz = np.meshgrid(cx, cz, indexing="ij")
        self.centres = np.stack([xx.ravel(), zz.ravel()], axis=1)
        ch = (self.h[:-1, :-1] + self.h[1:, :-1] + self.h[:-1, 1:] + self.h[1:, 1:]).ravel() / 4
        cn = (self.normals[:-1, :-1] + self.normals[1:, :-1] + self.normals[:-1, 1:] + self.normals[1:, 1:]).reshape(-1, 3)
        cn /= np.linalg.norm(cn, axis=1, keepdims=True)
        self.material = t.ground(world, self.centres, ch, cn).reshape(self.nx, self.nz)
        self.cap = np.zeros((self.nx, self.nz), bool)  # cells under a cave's mountain cap (covers.py)
        # Cells cut out for the ground holes (Track.ground_holes), and each hole's centre, rim radius by angle and the
        # reach of its cut.
        self.hole = np.zeros((self.nx, self.nz), bool)
        self.holes = []
        for x, z, r in t.ground_holes:
            self._cut_hole(np.array([x, z], float), r)

    def _cut_hole(self, c: np.ndarray, r: float) -> None:
        """Removes the cells a hole touches, with a cell's margin round its jagged rim. Its round edge is laid in
        between by hole_ground."""
        def radius(a, c=c, r=r):
            return r * (1.0 + 0.6 * HOLE_JAG * np.sin(3 * a + c[0]) + 0.4 * HOLE_JAG * np.sin(7 * a + c[1]))
        reach = r * (1.0 + HOLE_JAG) + 0.75 * self.cell
        near = np.hypot(self.centres[:, 0] - c[0], self.centres[:, 1] - c[1]).reshape(self.nx, self.nz) < reach
        self.hole |= near
        self.holes.append((c, radius, reach))

    def _ray_exit(self, c: np.ndarray, d: np.ndarray) -> np.ndarray:
        """Where a ray from c (inside the cut cells) along d leaves them, walking the grid cell by cell."""
        i, j = (int(v) for v in np.floor((c - self.min) / self.cell))
        step = np.where(d > 0, 1, -1)
        with np.errstate(divide="ignore", invalid="ignore"):
            t_max = np.where(d != 0, (self.min + (np.array([i, j]) + (d > 0)) * self.cell - c) / d, np.inf)
            t_delta = np.where(d != 0, self.cell / np.abs(d), np.inf)
        while True:
            k = 0 if t_max[0] < t_max[1] else 1
            t = t_max[k]
            t_max[k] += t_delta[k]
            if k == 0:
                i += step[0]
            else:
                j += step[1]
            if not (0 <= i < self.nx and 0 <= j < self.nz) or not self.hole[i, j]:
                return c + d * t

    def _hole_rays(self, c: np.ndarray, radius) -> list:
        """Rim and cut edge of a hole along rays from its centre, as (rim point, edge point) pairs (x, z) in angle
        order. A ray runs through every corner of the cut, so the strips between neighbouring rays fill the ground
        between rim and cut exactly."""
        angles = list(np.linspace(0.0, 2 * np.pi, 72, endpoint=False))
        ci, cj = (int(v[0]) for v in self.cell_of(c))
        span = int(np.ceil(radius(0.0) * (1.0 + 2 * HOLE_JAG) / self.cell)) + 3
        for gi in range(max(ci - span, 1), min(ci + span, self.nx - 1)):
            for gj in range(max(cj - span, 1), min(cj + span, self.nz - 1)):
                cut = int(self.hole[gi - 1, gj - 1]) + int(self.hole[gi, gj - 1]) + int(self.hole[gi - 1, gj]) + int(self.hole[gi, gj])
                if 0 < cut < 4:
                    corner = self.min + np.array([gi, gj]) * self.cell
                    angles.append(float(np.arctan2(corner[1] - c[1], corner[0] - c[0])))
        out = []
        for a in np.unique(np.round(np.mod(angles, 2 * np.pi), 9)):
            d = np.array([np.cos(a), np.sin(a)])
            out.append((c + d * radius(a), self._ray_exit(c, d)))
        return out

    def _point(self, xz: np.ndarray) -> np.ndarray:
        return np.array([xz[0], float(self.surface(xz)[0]), xz[1]])

    @staticmethod
    def facing(mesh: MeshData, slot: int, ids: list, normal) -> None:
        """Triangle or quad of the vertices ids, turned so its front faces along normal."""
        a, b, c = (np.array(mesh.v[k]) for k in ids[:3])
        if np.dot(np.cross(b - a, c - a), normal) < 0:
            ids = ids[::-1]
        if len(ids) == 3:
            mesh.tri(slot, *ids)
        else:
            mesh.quad(slot, *ids)

    def hole_ground(self, c: np.ndarray, radius) -> list:
        """The ground between a hole's rim and the cut edge of its cells, as quads of 4 points."""
        rays = self._hole_rays(c, radius)
        return [[self._point(q) for q in (ia, ib, ob, oa)] for (ia, oa), (ib, ob) in zip(rays, rays[1:] + rays[:1])]

    def hole_parts(self) -> tuple[MeshData, MeshData, MeshData]:
        """The ground holes' rim walls down into dark water, the reset floor just above the water (COL_Drop) and the
        rim walls' collision, so a kart falling in stays in the hole."""
        t = self.track
        mesh = MeshData("GroundHoles", [t.mat("Water")])
        drop = MeshData("COL_Drop", ["COL"])
        sides = MeshData("COL_HoleSides", ["COL"])
        up = np.array([0.0, 1.0, 0.0])
        for c, radius, reach in self.holes:
            i, j = (int(v[0]) for v in self.cell_of(c))
            slot = mesh.slot(t.mat(t.ground_materials[int(self.material[i, j])]))
            top = float(self.surface(c)[0])
            middle = np.array([c[0], top, c[1]])
            water_y, drop_y, wall = top - HOLE_WATER * t.size, top - HOLE_DROP * t.size, HOLE_WALL * t.size
            centre = mesh.vertex((c[0], water_y, c[1]), up, (c[0] / 12, c[1] / 12))
            low = drop.vertex((c[0], drop_y, c[1]))
            rays = self._hole_rays(c, radius)
            for (ra, _), (rb, _) in zip(rays, rays[1:] + rays[:1]):
                pa, pb = self._point(ra), self._point(rb)
                inward = middle - (pa + pb) / 2
                inward[1] = 0.0
                inward /= np.linalg.norm(inward)
                corners = (pa, pb, pb - up * wall, pa - up * wall)
                ids = [mesh.vertex(q, inward, (q[0] / 8, q[1] / 8)) for q in corners]
                self.facing(mesh, slot, ids, inward)
                self.facing(sides, 0, [sides.vertex(q) for q in corners], inward)
                water = [mesh.vertex((q[0], water_y, q[2]), up, (q[0] / 12, q[2] / 12)) for q in (pa, pb)]
                self.facing(mesh, 0, [centre, *water], up)
                floor = [drop.vertex((q[0], drop_y, q[1])) for q in (c + (r - c) / np.linalg.norm(r - c) * reach for r in (ra, rb))]
                self.facing(drop, 0, [low, *floor], up)
        mesh.compact()
        return mesh, drop, sides

    def _normals(self) -> np.ndarray:
        h = self.h
        dx = np.gradient(h, self.cell, axis=0)
        dz = np.gradient(h, self.cell, axis=1)
        n = np.stack([-dx, np.ones_like(h), -dz], axis=-1)
        return n / np.linalg.norm(n, axis=-1, keepdims=True)

    def cell_of(self, xz: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        xz = np.atleast_2d(xz)
        i = np.clip(((xz[:, 0] - self.min[0]) // self.cell).astype(int), 0, self.nx - 1)
        j = np.clip(((xz[:, 1] - self.min[1]) // self.cell).astype(int), 0, self.nz - 1)
        return i, j

    def capped(self, xz: np.ndarray) -> np.ndarray:
        """Whether points lie under a cave's mountain cap, where nothing may stand on the ground."""
        i, j = self.cell_of(xz)
        return self.cap[i, j]

    def surface(self, xz: np.ndarray) -> np.ndarray:
        """Height of the triangulated terrain (quads split along the a-c diagonal, as built below)."""
        xz = np.atleast_2d(xz)
        fx = (xz[:, 0] - self.min[0]) / self.cell
        fz = (xz[:, 1] - self.min[1]) / self.cell
        i = np.clip(np.floor(fx).astype(int), 0, self.nx - 1)
        j = np.clip(np.floor(fz).astype(int), 0, self.nz - 1)
        u, v = fx - i, fz - j
        h00, h01, h11, h10 = self.h[i, j], self.h[i, j + 1], self.h[i + 1, j + 1], self.h[i + 1, j]
        # Quad (i,j)-(i,j+1)-(i+1,j+1)-(i+1,j) is split into (00,01,11) and (00,11,10).
        upper = v >= u
        return np.where(upper, h00 + v * (h01 - h00) + u * (h11 - h01), h00 + u * (h10 - h00) + v * (h11 - h10))

    def normal_at(self, xz: np.ndarray) -> np.ndarray:
        i, j = self.cell_of(xz)
        return self.normals[i, j]

    def tiles(self, colour_of) -> list[MeshData]:
        """Terrain tiles of TILE x TILE cells. colour_of(xz, h) gives the vertex colours."""
        cols = colour_of(self.xz, self.h.ravel()).reshape(self.nx + 1, self.nz + 1, -1)
        touches = self._touches()
        return [self._tile(ti, tj, cols, touches, colour_of) for ti in range(0, self.nx, TILE) for tj in range(0, self.nz, TILE)]

    def _touches(self) -> np.ndarray:
        """For each material and grid vertex, whether one of the up to four cells around the vertex has the material."""
        out = np.zeros((len(self.track.ground_materials), self.nx + 1, self.nz + 1), bool)
        for k in range(len(self.track.ground_materials)):
            cells = np.pad(self.material == k, 1)
            out[k] = cells[:-1, :-1] | cells[1:, :-1] | cells[:-1, 1:] | cells[1:, 1:]
        return out

    def _tile(self, ti: int, tj: int, cols: np.ndarray, touches: np.ndarray, colour_of) -> MeshData:
        t = self.track
        mesh = MeshData(f"Terrain_{ti // TILE:02d}_{tj // TILE:02d}", [t.mat(m) for m in t.ground_materials])
        i1, j1 = min(ti + TILE, self.nx), min(tj + TILE, self.nz)
        x0, z0 = self.min + np.array([ti, tj]) * self.cell
        span = np.array([(i1 - ti), (j1 - tj)]) * self.cell
        shared = {}

        def p(i, j):
            return np.array([self.min[0] + i * self.cell, self.h[i, j], self.min[1] + j * self.cell])

        def lm(q):
            return tuple((np.array([q[0] - x0, q[2] - z0]) / span) * 0.98 + 0.01)

        def vertex(slot, i, j):
            # Cells of one material share their corner vertices.
            if (slot, i, j) not in shared:
                q, n = p(i, j), self.normals[i, j]
                shared[(slot, i, j)] = mesh.vertex(q, n, t.ground_uv(slot, q / t.size, n), lm(q), cols[i, j])
            return shared[(slot, i, j)]

        for i in range(ti, i1):
            for j in range(tj, j1):
                if self.hole[i, j]:
                    continue
                slot = int(self.material[i, j])
                mesh.quad(slot, vertex(slot, i, j), vertex(slot, i, j + 1), vertex(slot, i + 1, j + 1), vertex(slot, i + 1, j))
        # The ground round a hole whose centre lies in this tile (the holes keep clear of the tiles' edges).
        for c, radius, _ in self.holes:
            ci, cj = (int(v[0]) for v in self.cell_of(c))
            if not (ti <= ci < i1 and tj <= cj < j1):
                continue
            slot = int(self.material[ci, cj])
            for quad in self.hole_ground(c, radius):
                n = np.array([0.0, 1.0, 0.0])
                colours = colour_of(np.array([[q[0], q[2]] for q in quad]), np.array([q[1] for q in quad]))
                ids = [mesh.vertex(q, n, t.ground_uv(slot, q / t.size, n), lm(q), col) for q, col in zip(quad, colours)]
                self.facing(mesh, slot, ids, n)
        self._blends(mesh, ti, tj, i1, j1, p, lm, cols, touches)
        mesh.compact()
        return mesh

    def _blends(self, mesh: MeshData, ti: int, tj: int, i1: int, j1: int, p, lm, cols: np.ndarray, touches: np.ndarray) -> None:
        """Where cells of two materials meet, the one that comes first in Track.ground_fades is laid over the other's
        cells as a fading cut-out: opaque at the corners its own cells touch, thinning out towards the far corners."""
        t = self.track
        names = t.ground_materials
        rank = {names.index(m): k for k, m in enumerate(t.ground_fades) if m in names}
        corners = ((0, 0), (0, 1), (1, 1), (1, 0))
        for i in range(ti, i1):
            for j in range(tj, j1):
                a = int(self.material[i, j])
                if self.hole[i, j]:
                    continue
                for b, order in rank.items():
                    if b == a or (a in rank and rank[a] <= order):
                        continue
                    near = [bool(touches[b, i + di, j + dj]) for di, dj in corners]
                    if not any(near):
                        continue
                    slot = mesh.slot(t.mat(names[b] + "_Blend"))
                    ids = []
                    for (di, dj), on in zip(corners, near):
                        q, n = p(i + di, j + dj), self.normals[i + di, j + dj]
                        lifted = q + n * (BLEND_LIFT - .006 * order) * t.size
                        ids.append(mesh.vertex(lifted, n, t.ground_uv(b, q / t.size, n), lm(q), (*cols[i + di, j + dj][:3], 1.0 if on else 0.45)))
                    mesh.quad(slot, *ids)

    def collision(self, kinds: np.ndarray) -> dict[str, MeshData]:
        """Collision of the terrain, one mesh per kind of cell (a name per cell, see build.terrain_kinds)."""
        meshes: dict[str, MeshData] = {}
        ids = {}
        for i in range(self.nx):
            for j in range(self.nz):
                kind = kinds[i, j]
                if self.hole[i, j]:
                    continue
                mesh = meshes.setdefault(kind, MeshData(f"COL_{kind}", ["COL"]))
                quad = []
                for di, dj in ((0, 0), (0, 1), (1, 1), (1, 0)):
                    key = (kind, i + di, j + dj)
                    if key not in ids:
                        x, z = self.min[0] + (i + di) * self.cell, self.min[1] + (j + dj) * self.cell
                        ids[key] = mesh.vertex((x, self.h[i + di, j + dj], z))
                    quad.append(ids[key])
                mesh.quad(0, *quad)
        for c, radius, _ in self.holes:
            kind = kinds[tuple(int(v[0]) for v in self.cell_of(c))]
            mesh = meshes.setdefault(kind, MeshData(f"COL_{kind}", ["COL"]))
            for quad in self.hole_ground(c, radius):
                self.facing(mesh, 0, [mesh.vertex(q) for q in quad], (0.0, 1.0, 0.0))
        return meshes
