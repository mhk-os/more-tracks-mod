# myoo-ignore: comments-in-file-header
"""Mesh data in Unity's frame (clockwise front faces), turned into Blender meshes by build.py."""
import numpy as np


def rgba(col) -> tuple:
    c = tuple(map(float, col))
    return c if len(c) == 4 else (*c, 1.0)


class MeshData:
    """Vertices with normal, UV, lightmap UV and RGBA colour, and triangles per material slot."""

    def __init__(self, name: str, materials: list[str]):
        self.name = name
        self.materials = materials
        self.v: list = []
        self.n: list = []
        self.uv: list = []
        self.uv2: list = []
        self.col: list = []
        self.tris: list = []
        self.mat: list = []

    def __len__(self) -> int:
        return len(self.tris)

    def slot(self, material: str) -> int:
        """Index of `material`, added when missing."""
        if material not in self.materials:
            self.materials.append(material)
        return self.materials.index(material)

    def vertex(self, p, n=(0.0, 1.0, 0.0), uv=(0.0, 0.0), uv2=(0.0, 0.0), col=(1.0, 1.0, 1.0)) -> int:
        self.v.append(tuple(map(float, p)))
        self.n.append(tuple(map(float, n)))
        self.uv.append(tuple(map(float, uv)))
        self.uv2.append(tuple(map(float, uv2)))
        self.col.append(rgba(col))
        return len(self.v) - 1

    def tri(self, slot: int, a: int, b: int, c: int) -> None:
        self.tris.append((a, b, c))
        self.mat.append(slot)

    def quad(self, slot: int, a: int, b: int, c: int, d: int) -> None:
        """Quad a-b-c-d, clockwise seen from the front."""
        self.tri(slot, a, b, c)
        self.tri(slot, a, c, d)

    def flat_quad(self, slot: int, corners, uvs, col=(1.0, 1.0, 1.0)) -> None:
        a, b, c, d = (np.asarray(x, float) for x in corners)
        n = np.cross(b - a, c - a)
        n = n / max(np.linalg.norm(n), 1e-9)
        idx = [self.vertex(p, n, uv, (0, 0), col) for p, uv in zip((a, b, c, d), uvs)]
        self.quad(slot, *idx)

    def box(self, slot: int, c, x, y, z, uvs_per_face=None, uv_scale: float = 1.0) -> None:
        """Box around c with half-axes x, y, z and outward faces."""
        c, x, y, z = (np.asarray(v, float) for v in (c, x, y, z))
        for k, (n, u, v) in enumerate(((x, z, y), (-x, z, y), (y, x, z), (-y, x, z), (z, x, y), (-z, x, y))):
            if np.dot(np.cross(n, v), u) < 0:
                u = -u
            o = c + n
            su, sv = 2 * np.linalg.norm(u) / uv_scale, 2 * np.linalg.norm(v) / uv_scale
            uvs = uvs_per_face[k] if uvs_per_face else ((0, 0), (0, sv), (su, sv), (su, 0))
            self.flat_quad(slot, (o - u - v, o - u + v, o + u + v, o + u - v), uvs)

    def beam(self, slot: int, a, b, width: float, bottom: float, height: float, uv_scale: float, ends: bool = True) -> None:
        """Box along the ground from a to b, without a bottom face."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        d[1] = 0
        length = np.linalg.norm(d)
        d = d / length if length > 1e-4 else np.array([0.0, 0.0, 1.0])
        s = np.array([d[2], 0.0, -d[0]]) * width * 0.5
        lo, hi = np.array([0, bottom, 0.0]), np.array([0, bottom + height, 0.0])
        u, h, w = length / uv_scale, height / uv_scale, width / uv_scale
        self.flat_quad(slot, (a + s + lo, a + s + hi, b + s + hi, b + s + lo), ((0, 0), (0, h), (u, h), (u, 0)))
        self.flat_quad(slot, (b - s + lo, b - s + hi, a - s + hi, a - s + lo), ((0, 0), (0, h), (u, h), (u, 0)))
        self.flat_quad(slot, (a - s + hi, b - s + hi, b + s + hi, a + s + hi), ((0, 0), (u, 0), (u, w), (0, w)))
        if ends:
            self.flat_quad(slot, (a - s + lo, a - s + hi, a + s + hi, a + s + lo), ((0, 0), (0, h), (w, h), (w, 0)))
            self.flat_quad(slot, (b + s + lo, b + s + hi, b - s + hi, b - s + lo), ((0, 0), (0, h), (w, h), (w, 0)))

    def mound(self, slot: int, a, b, width: float, height: float, uv_scale: float, steps: int = 4) -> None:
        """Rounded ridge from a to b (snow banks, sand dunes along a road), half an ellipse in cross-section."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        d[1] = 0
        length = max(np.linalg.norm(d), 1e-4)
        side = np.array([d[2], 0.0, -d[0]]) / length
        prev = None
        for k in range(steps + 1):
            t = np.pi * k / steps
            off = side * (np.cos(t) * width * 0.5) + np.array([0.0, np.sin(t) * height - 0.15, 0.0])
            n = side * np.cos(t) / (width * 0.5) + np.array([0.0, np.sin(t) / height, 0.0])
            n /= np.linalg.norm(n)
            v = k / steps * (width + height) / uv_scale
            pair = (self.vertex(a + off, n, (0, v)), self.vertex(b + off, n, (length / uv_scale, v)))
            if prev:
                self.quad(slot, prev[0], pair[0], pair[1], prev[1])
            prev = pair

    def wall_run(self, slot: int, points, width: float, bottom: float, height: float, uv_scale: float) -> None:
        half, top = width / 2, bottom + height
        self._profile(slot, points, np.array([(-half, bottom), (-half, top), (half, top), (half, bottom)]), uv_scale)

    def bank(self, slot: int, points, side: float, profile, uv_scale: float) -> None:
        if side < 0:
            profile = profile[::-1] * (-1, 1)
        self._profile(slot, points, profile, uv_scale, snow=True)

    def _profile(self, slot: int, points, profile: np.ndarray, uv_scale: float, snow: bool = False) -> None:
        """Sweep a convex cross section from left to right. Adjacent spans share a miter at each bend."""
        path = np.asarray(points, float)
        delta = np.diff(path, axis=0)
        length = np.hypot(delta[:, 0], delta[:, 2])
        normals = np.column_stack((delta[:, 2], np.zeros(len(delta)), -delta[:, 0])) / length[:, None]
        closed = np.linalg.norm(path[-1] - path[0]) < 1e-4
        before = np.vstack((normals[-1 if closed else 0], normals))
        after = np.vstack((normals, normals[0 if closed else -1]))
        bisector = (before + after) / np.maximum(1 + (before * after).sum(1, keepdims=True), .5)
        sections = path[:, None, :] + bisector[:, None, :] * profile[None, :, :1]
        rise = profile[None, :, 1]
        if snow:
            x, z = path[:, 0], path[:, 2]
            rise = rise * (1 + .1 * np.sin(.61*x + .37*z) + .06 * np.sin(1.7*x - 1.3*z))[:, None]
        sections[:, :, 1] += rise
        u = np.r_[0, np.cumsum(length)] / uv_scale
        v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(profile, axis=0), axis=1))] / uv_scale
        for i, (a, b) in enumerate(zip(sections, sections[1:])):
            for k in range(len(profile) - 1):
                self.flat_quad(slot, (a[k], b[k], b[k+1], a[k+1]),
                               ((u[i], v[k]), (u[i+1], v[k]), (u[i+1], v[k+1]), (u[i], v[k+1])))
        if closed:
            return
        uv = (profile - profile.min(axis=0)) / uv_scale
        for end, sign in ((0, 1), (-1, -1)):
            direction = delta[end].copy()
            direction[1] = 0
            normal = -sign * direction / length[end]
            face = [self.vertex(p, normal, coord) for p, coord in zip(sections[end][::sign], uv[::sign])]
            for k in range(1, len(face) - 1):
                self.tri(slot, face[0], face[k], face[k+1])

    def card(self, slot: int, base, half_width: float, height: float, yaw: float, uv=(0.0, 1.0), col=(1, 1, 1)) -> None:
        """Vertical double-sided card (one quad, the material draws both sides) standing on base."""
        base = np.asarray(base, float)
        s = np.array([np.cos(yaw), 0.0, -np.sin(yaw)]) * half_width
        up = np.array([0.0, height, 0.0])
        n = np.array([np.sin(yaw), 0.3, np.cos(yaw)])
        n = n / np.linalg.norm(n)
        u0, u1 = uv
        idx = [self.vertex(p, n, t, (0, 0), col) for p, t in
               ((base - s, (u0, 0)), (base - s + up, (u0, 1)), (base + s + up, (u1, 1)), (base + s, (u1, 0)))]
        self.quad(slot, *idx)

    def merge(self, other: "MeshData") -> None:
        base = len(self.v)
        remap = [self.slot(m) for m in other.materials]
        self.v += other.v
        self.n += other.n
        self.uv += other.uv
        self.uv2 += other.uv2
        self.col += other.col
        self.tris += [(a + base, b + base, c + base) for a, b, c in other.tris]
        self.mat += [remap[m] for m in other.mat]

    def compact(self) -> None:
        """Drops the material slots no triangle uses."""
        used = sorted(set(self.mat))
        remap = {old: new for new, old in enumerate(used)}
        self.materials = [self.materials[k] for k in used]
        self.mat = [remap[m] for m in self.mat]
