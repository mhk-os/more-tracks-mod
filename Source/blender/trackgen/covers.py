# myoo-ignore: comments-in-file-header
"""Roofed stretches of road built along the road's centre line: a barn to drive through, a timber-framed mine tunnel,
an avalanche gallery against the slope, a natural rock arch and an ice cave inside a mountain. Each stands just beyond
the road's barriers, whose collision keeps the karts off it."""
import numpy as np

from .meshdata import MeshData
from .terrain import Terrain
from .track import CoverSpec, side_uv, smooth
from .world import World

STEP = 1.5
UP = np.array([0.0, 1.0, 0.0])
CAVE_MARGIN = 1.2   # the cave's walls stand this far beyond the barriers
CAVE_SHELL = 2.5    # thickness of the cave's shell under the mountain
PORTAL_CALM = 8.0   # metres from each portal over which the cave's walls settle to a plain arch


class Frame:
    """The road at d: centre, right, forward and the barrier distance."""

    def __init__(self, road, d: float):
        s = road.spline
        self.d = d
        self.c = s.point(d)
        self.r = s.right(d)
        self.f = s.tangent(d)
        self.w = float(road.barrier_at(d))


def build(world: World, terrain: Terrain, spec: CoverSpec, rng: np.random.Generator) -> MeshData:
    """The cover's mesh, its sizes times Track.size like the road's."""
    road = world.road(spec.road)
    s = road.spline
    g = world.track.size
    d0 = float(s.nearest(np.array(spec.start, float))[0][0])
    d1 = float(s.nearest(np.array(spec.end, float))[0][0])
    d0, d1 = min(d0, d1), max(d0, d1)
    ds = np.linspace(d0, d1, max(2, int(np.ceil((d1 - d0) / (STEP * g))) + 1))
    frames = [Frame(road, float(d)) for d in ds]
    mesh = MeshData(f"Cover_{spec.road}_{spec.style}_{int(d0)}", [])
    m = world.track.mat
    height = spec.height * g
    match spec.style:
        case "barn":
            _barn(mesh, m, frames, height, g)
        case "mine":
            _mine(mesh, m, frames, height, g)
            _arch(mesh, m(spec.material), frames, height + 0.9 * g, rng, g, margin=1.4)
        case "gallery":
            _gallery(mesh, m, frames, height, spec.side, g)
        case "arch":
            _arch(mesh, m(spec.material), frames, height, rng, g)
        case "icecave":
            cave = IceCave(frames, height, rng, g)
            cave.build(mesh, m)
            _cap(mesh, world, terrain, road, cave)
        case "tunnel":
            # A rock tunnel through a mountain, its walls in the cover's material, the mountain closed over it.
            cave = IceCave(frames, height, rng, g, inner=spec.material + "Tunnel", shell=spec.material, icy=False)
            cave.build(mesh, m)
            _cap(mesh, world, terrain, road, cave)
        case _:
            raise ValueError(f"unknown cover style {spec.style}")
    return mesh


def _both(mesh: MeshData, slot: int, corners, uvs, col=(1.0, 1.0, 1.0)) -> None:
    """A quad seen from both sides."""
    mesh.flat_quad(slot, corners, uvs, col)
    mesh.flat_quad(slot, corners[::-1], uvs[::-1], col)


def _walls(mesh, slot, frames, offset: float, bottom: float, top: float, tile: float, sides=(-1.0, 1.0)) -> None:
    """Vertical walls offset metres beyond the barrier on each side, seen from both sides."""
    for a, b in zip(frames[:-1], frames[1:]):
        for side in sides:
            pa = a.c + a.r * side * (a.w + offset)
            pb = b.c + b.r * side * (b.w + offset)
            u0, u1 = a.d / tile, b.d / tile
            v0, v1 = bottom / tile, top / tile
            _both(mesh, slot, (pa + UP * bottom, pa + UP * top, pb + UP * top, pb + UP * bottom),
                  ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))


def _barn(mesh: MeshData, m, frames: list, height: float, g: float) -> None:
    """Plank walls with a gable roof overhanging them and gable ends over the doorways."""
    walls, roof = mesh.slot(m("BarnWall")), mesh.slot(m("Roof"))
    eave, rise, overhang, gap, tile = height, 2.6 * g, 0.7 * g, 0.35 * g, 2.4 * g
    _walls(mesh, walls, frames, gap, -0.4 * g, eave, tile)
    for a, b in zip(frames[:-1], frames[1:]):
        ridge_a, ridge_b = a.c + UP * (eave + rise), b.c + UP * (eave + rise)
        for side in (-1.0, 1.0):
            ea = a.c + a.r * side * (a.w + gap + overhang) + UP * (eave - gap)
            eb = b.c + b.r * side * (b.w + gap + overhang) + UP * (eave - gap)
            slope = np.linalg.norm(ea - ridge_a) / (2.0 * g)
            u0, u1 = a.d / (2.0 * g), b.d / (2.0 * g)
            _both(mesh, roof, (ea, ridge_a, ridge_b, eb), ((u0, 0), (u0, slope), (u1, slope), (u1, 0)))
    for f in (frames[0], frames[-1]):
        left = f.c - f.r * (f.w + gap) + UP * eave
        right = f.c + f.r * (f.w + gap) + UP * eave
        apex = f.c + UP * (eave + rise)
        span = (f.w + gap) / (1.2 * g)
        uvs = ((0, eave / tile), (span, (eave + rise) / tile), (2 * span, eave / tile))
        front = [mesh.vertex(q, f.f, uv) for q, uv in zip((left, apex, right), uvs)]
        back = [mesh.vertex(q, -f.f, uv) for q, uv in zip((left, apex, right), uvs)]
        mesh.tri(walls, *front)
        mesh.tri(walls, back[2], back[1], back[0])


def _mine(mesh: MeshData, m, frames: list, height: float, g: float) -> None:
    """Timber frames of two posts and a cap beam every few metres, planks between the posts and over the caps."""
    wood, planks = mesh.slot(m("Wood")), mesh.slot(m("Planks"))
    tile = 3.0 * g
    _walls(mesh, planks, frames, 0.25 * g, -0.3 * g, height - 0.1 * g, tile)
    for a, b in zip(frames[:-1], frames[1:]):
        la, ra = a.c - a.r * (a.w + 0.6 * g), a.c + a.r * (a.w + 0.6 * g)
        lb, rb = b.c - b.r * (b.w + 0.6 * g), b.c + b.r * (b.w + 0.6 * g)
        lift = UP * (height + 0.3 * g)
        span = 2 * (a.w + 0.6 * g) / tile
        _both(mesh, planks, (la + lift, lb + lift, rb + lift, ra + lift), ((0, a.d / tile), (0, b.d / tile), (span, b.d / tile), (span, a.d / tile)))
    total = frames[-1].d - frames[0].d
    count = max(2, int(round(total / tile)) + 1)
    for k in range(count):
        d = frames[0].d + total * k / (count - 1)
        f = min(frames, key=lambda fr: abs(fr.d - d))
        for side in (-1.0, 1.0):
            p = f.c + f.r * side * (f.w + 0.45 * g)
            mesh.box(wood, p + UP * height / 2, f.r * 0.2 * g, UP * (height / 2 + 0.3 * g), f.f * 0.2 * g, uv_scale=1.2 * g)
        mesh.box(wood, f.c + UP * (height + 0.1 * g), f.r * (f.w + 0.7 * g), UP * 0.2 * g, f.f * 0.22 * g, uv_scale=1.2 * g)


def _gallery(mesh: MeshData, m, frames: list, height: float, side: float, g: float) -> None:
    """A concrete back wall on the slope side, square pillars on the valley side and a roof slab carrying snow."""
    wall, snow = mesh.slot(m("Gallery")), mesh.slot(m("Snow"))
    tile = 3.0 * g
    _walls(mesh, wall, frames, 0.4 * g, -0.6 * g, height + 0.2 * g, tile, sides=(side,))
    thick = 0.8 * g
    for a, b in zip(frames[:-1], frames[1:]):
        ia, ib = a.c - a.r * side * (a.w + 1.4 * g), b.c - b.r * side * (b.w + 1.4 * g)
        oa, ob = a.c + a.r * side * (a.w + 2.4 * g), b.c + b.r * side * (b.w + 2.4 * g)
        lo, hi = UP * height, UP * (height + thick)
        span = np.linalg.norm(oa - ia) / tile
        va, vb = a.d / tile, b.d / tile
        _both(mesh, wall, (ia + lo, ib + lo, ob + lo, oa + lo), ((0, va), (0, vb), (span, vb), (span, va)))
        mesh.flat_quad(snow, (ia + hi, oa + hi, ob + hi, ib + hi), ((0, va * 0.75), (span, va * 0.75), (span, vb * 0.75), (0, vb * 0.75)))
        _both(mesh, wall, (ia + lo, ia + hi, ib + hi, ib + lo), ((va, 0), (va, 0.3), (vb, 0.3), (vb, 0)))
    total = frames[-1].d - frames[0].d
    count = max(2, int(round(total / (5.0 * g))) + 1)
    for k in range(count):
        d = frames[0].d + total * k / (count - 1)
        f = min(frames, key=lambda fr: abs(fr.d - d))
        p = f.c - f.r * side * (f.w + 0.75 * g)
        mesh.box(wall, p + UP * (height / 2 - 0.3 * g), f.r * 0.4 * g, UP * (height / 2 + 0.3 * g), f.f * 0.4 * g, uv_scale=1.5 * g)


def _arch(mesh: MeshData, material: str, frames: list, height: float, rng: np.random.Generator, g: float,
          margin: float = 0.8) -> None:
    """A rock arch over the road: an irregular half ring across it, its feet sunk into the ground beyond the
    barriers."""
    rock = mesh.slot(material)
    angles = np.linspace(0.0, np.pi, 15)
    depth = (2.6 + rng.uniform(-0.3, 0.3, len(angles))) * g
    bulge = rng.uniform(-0.4, 0.4, (len(frames), len(angles))) * g
    tile = 3.0 * g

    def ring(k: int, f: Frame) -> tuple[list, list]:
        span = f.w + margin * g
        inner, outer_ring = [], []
        for j, a in enumerate(angles):
            x, y = -np.cos(a), np.sin(a)
            n = np.array([x / span, y / height])
            n /= np.linalg.norm(n)
            base = f.c + f.r * (x * span) + UP * (y * height - (1.2 * g if j in (0, len(angles) - 1) else 0.0))
            out = base + (f.r * n[0] + UP * n[1]) * (depth[j] + bulge[k, j])
            inner.append(base)
            outer_ring.append(out)
        return inner, outer_ring

    rings = [ring(k, f) for k, f in enumerate(frames)]
    for k in range(len(frames) - 1):
        (ia, oa), (ib, ob) = rings[k], rings[k + 1]
        u0, u1 = frames[k].d / tile, frames[k + 1].d / tile
        for j in range(len(angles) - 1):
            v0, v1 = j * 0.4, (j + 1) * 0.4
            _both(mesh, rock, (ia[j], ib[j], ib[j + 1], ia[j + 1]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
            _both(mesh, rock, (oa[j], oa[j + 1], ob[j + 1], ob[j]), ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))
    for inside, outside in (rings[0], rings[-1]):
        for j in range(len(angles) - 1):
            quad = (inside[j], outside[j], outside[j + 1], inside[j + 1])
            uvs = ((j * 0.4, 0), (j * 0.4, 0.9), ((j + 1) * 0.4, 0.9), ((j + 1) * 0.4, 0))
            _both(mesh, rock, quad, uvs)


class IceCave:
    """An ice cave carved into a mountain: a lumpy vault that swells into chambers and narrows between them, hung with
    icicles and big ice spikes, with ice columns standing in the chambers and glowing crystals on the floor beside the
    road. The walls settle to a plain arch at the portals, where the rock face round the opening meets them. Without
    the ice (icy False) it is a bare rock tunnel of the inner material through the mountain."""

    def __init__(self, frames: list, height: float, rng: np.random.Generator, g: float, inner: str = "CaveIce",
                 shell: str = "Rock", icy: bool = True):
        self.frames = frames
        self.rng = rng
        self.g = g
        self.inner, self.shell, self.icy = inner, shell, icy
        self.angles = np.linspace(0.0, np.pi, 17)
        self.phase = rng.uniform(0, 2 * np.pi, 3)
        d0, d1 = frames[0].d, frames[-1].d
        length = d1 - d0
        bumps = [(rng.uniform(d0 + 0.12 * length, d1 - 0.12 * length), rng.uniform(12.0, 24.0) * g, rng.uniform(0.55, 1.0))
                 for _ in range(max(2, int(length / (80.0 * g))))]
        self.calm = [float(smooth(min(f.d - d0, d1 - f.d) / (PORTAL_CALM * g))) for f in frames]
        self.swell = [max(a * np.exp(-((f.d - c) / w) ** 2) for c, w, a in bumps) * calm for f, calm in zip(frames, self.calm)]
        self.spans = [f.w + (CAVE_MARGIN + 2.5 * sw) * g for f, sw in zip(frames, self.swell)]
        self.heights = [height * (1.0 + 0.5 * sw) for sw in self.swell]
        self.rings = [self._ring(k) for k in range(len(frames))]

    def roof(self, k: int, x: float) -> float:
        """Height of the vault over the road at the fraction x of the half span (-1 to 1) at frame k."""
        return float(np.sqrt(max(1.0 - x * x, 0.0)) * self.heights[k])

    def _ring(self, k: int) -> list:
        f, span, h, ph, g = self.frames[k], self.spans[k], self.heights[k], self.phase, self.g
        out = []
        last = len(self.angles) - 1
        for j, a in enumerate(self.angles):
            x, y = -np.cos(a), np.sin(a)
            n = np.array([x / span, y / h])
            n /= np.linalg.norm(n)
            t = f.d / g
            wobble = (0.55 * np.sin(t * 0.19 + j * 1.1 + ph[0]) + 0.35 * np.sin(t * 0.47 - j * 0.6 + ph[1])
                      + 0.25 * np.sin(t * 1.1 + j * 2.3 + ph[2])) * self.calm[k] * (0.8 if y < 0.75 else 0.5) * g
            base = f.c + f.r * (x * span) + UP * (y * h - (1.2 * g if j in (0, last) else 0.0))
            out.append(base + (f.r * n[0] + UP * n[1]) * wobble)
        return out

    def build(self, mesh: MeshData, m) -> None:
        ice, shell = mesh.slot(m(self.inner)), mesh.slot(m(self.shell))
        frames, rings, g = self.frames, self.rings, self.g
        outer = []
        for k, ring in enumerate(rings):
            f = frames[k]
            row = []
            for q, a in zip(ring, self.angles):
                x, y = -np.cos(a), np.sin(a)
                n = np.array([x / self.spans[k], y / self.heights[k]])
                n /= np.linalg.norm(n)
                row.append(q + (f.r * n[0] + UP * n[1]) * CAVE_SHELL * g)
            outer.append(row)
        for k in range(len(frames) - 1):
            u0, u1 = frames[k].d / (3.0 * g), frames[k + 1].d / (3.0 * g)
            # The ice darkens to a deep blue away from the mouths, with lighter and darker patches in the vault.
            deep = 1.0 - 0.38 * self.calm[k]
            for j in range(len(self.angles) - 1):
                v0, v1 = j * 1.4 / 3.0, (j + 1) * 1.4 / 3.0
                ia, ib, oa, ob = rings[k], rings[k + 1], outer[k], outer[k + 1]
                s = deep * (0.86 + 0.14 * np.sin(k * 0.61 + j * 1.27 + self.phase[0]) * np.sin(k * 0.23 - j * 0.71))
                tint = (0.82 * s + 0.1, 0.92 * s + 0.05, s) if self.icy else (s, s, s)
                _both(mesh, ice, (ia[j], ib[j], ib[j + 1], ia[j + 1]), ((u0, v0), (u1, v0), (u1, v1), (u0, v1)), tint)
                _both(mesh, shell, (oa[j], oa[j + 1], ob[j + 1], ob[j]), ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))
        for inside, outside in ((rings[0], outer[0]), (rings[-1], outer[-1])):
            for j in range(len(self.angles) - 1):
                uvs = ((j * 0.4, 0), (j * 0.4, 0.9), ((j + 1) * 0.4, 0.9), ((j + 1) * 0.4, 0))
                _both(mesh, ice, (inside[j], outside[j], outside[j + 1], inside[j + 1]), uvs)
        if not self.icy:
            return
        self._icicles(mesh, ice)
        self._spikes(mesh, ice)
        self._columns(mesh, ice)
        self._crystals(mesh, mesh.slot(m("Crystal")))

    def _icicles(self, mesh: MeshData, ice: int) -> None:
        """Icicles hanging from the vault over the sides of the road, longer and thicker in the chambers."""
        rng, g = self.rng, self.g
        for k in range(1, len(self.frames) - 1):
            f, span, sw = self.frames[k], self.spans[k], self.swell[k]
            for _ in range(2 + int(4 * sw)):
                x = rng.uniform(0.45, 0.95) * (1 if rng.random() < 0.5 else -1)
                top = f.c + f.r * (x * span) + UP * (self.roof(k, x) - 0.1 * g)
                length = rng.uniform(0.6, 1.8) * (abs(x) + 0.2) * (1.0 + 0.8 * sw) * g
                _spike(mesh, ice, top, top - UP * length, rng.uniform(0.12, 0.25) * (1.0 + sw) * g, f)

    def _spikes(self, mesh: MeshData, ice: int) -> None:
        """Big ice spikes in clusters, hanging from the vault beyond the barriers and rising from the floor beside the
        road, longest in the chambers. Over the road they hang only in the chambers' high vaults and keep well above
        the karts."""
        rng, g = self.rng, self.g
        clearance = 4.5 * g
        last = -1e9
        for k in range(1, len(self.frames) - 1):
            f, span, sw = self.frames[k], self.spans[k], self.swell[k]
            if f.d - last < rng.uniform(3.0, 5.5) * g or self.calm[k] < 0.5:
                continue
            last = f.d
            beyond = min((f.w + 0.6 * g) / span, 0.9)
            for _ in range(int(rng.integers(3, 5 + int(3 * sw)))):
                side = 1 if rng.random() < 0.5 else -1
                if rng.random() < 0.55:
                    # From the vault, over the floor beside the road or (in a chamber) over the road itself.
                    x = side * (rng.uniform(beyond, 0.95) if sw < 0.35 or rng.random() < 0.6 else rng.uniform(0.0, beyond))
                    top = f.c + f.r * (x * span) + f.f * rng.uniform(-1.0, 1.0) * g + UP * (self.roof(k, x) + 0.3 * g)
                    length = rng.uniform(0.4, 0.85) * self.roof(k, x) * (1.0 + 0.4 * sw)
                    # Clear of the floor, and well above the karts over the road.
                    length = min(length, self.roof(k, x) - (clearance if abs(x) * span < f.w + 0.6 * g else 1.0 * g))
                    if length < 1.5 * g:
                        continue
                    tip = top - UP * length + (f.r * rng.uniform(-0.4, 0.4) + f.f * rng.uniform(-0.4, 0.4)) * g
                else:
                    # From the floor between the barrier and the wall, leaning out of the road's way.
                    lat = rng.uniform(f.w + 0.9 * g, max(span - 0.6 * g, f.w + 1.0 * g))
                    top = f.c + f.r * side * lat + f.f * rng.uniform(-1.0, 1.0) * g - UP * 0.8 * g
                    length = rng.uniform(3.0, 7.5) * (1.0 + 0.6 * sw) * g
                    lean = f.r * side * rng.uniform(0.0, 0.35) + f.f * rng.uniform(-0.25, 0.25) + UP
                    tip = top + lean / np.linalg.norm(lean) * length
                _ice_spike(mesh, ice, top, tip, rng.uniform(0.18, 0.3) * length, f, rng)

    def _columns(self, mesh: MeshData, ice: int) -> None:
        """Ice columns from the floor to the vault in the chambers, waisted in the middle, on alternating sides."""
        g = self.g
        side = 1.0
        last = -1e9
        for k, f in enumerate(self.frames):
            if self.swell[k] < 0.35 or f.d - last < 9.0 * g:
                continue
            last = f.d
            side = -side
            lat = (f.w + self.spans[k] + 0.4 * g) / 2
            x = lat / self.spans[k]
            foot = f.c + f.r * side * lat - UP * 0.6 * g
            top = f.c + f.r * side * lat + UP * (self.roof(k, x) + 0.6 * g)
            radius = self.rng.uniform(0.7, 1.1) * g
            _pillar(mesh, ice, foot, top, (radius, radius * 0.45, radius * 1.1), f, g)

    def _crystals(self, mesh: MeshData, crystal: int) -> None:
        """Clusters of glowing crystals on the floor between the barrier and the wall, leaning outwards."""
        rng, g = self.rng, self.g
        side = 1.0
        last = -1e9
        for k, f in enumerate(self.frames):
            if f.d - last < rng.uniform(5.0, 9.0) * g:
                continue
            last = f.d
            side = -side
            lat = rng.uniform(f.w + 0.8 * g, max(self.spans[k] - 0.4 * g, f.w + 0.9 * g))
            centre = f.c + f.r * side * lat - UP * 0.15 * g
            for _ in range(int(rng.integers(3, 6))):
                foot = centre + (f.r * rng.uniform(-0.4, 0.4) + f.f * rng.uniform(-0.6, 0.6)) * g
                lean = f.r * side * rng.uniform(0.1, 0.6) + f.f * rng.uniform(-0.4, 0.4) + UP
                tip = foot + lean / np.linalg.norm(lean) * rng.uniform(0.8, 2.2) * g
                _spike(mesh, crystal, foot, tip, rng.uniform(0.15, 0.3) * g, f, sides=6)


def _spike(mesh: MeshData, slot: int, base, tip, radius: float, f: Frame, sides: int = 5) -> None:
    """A cone from a ring round base to tip (icicles, crystals), seen from both sides."""
    ring = [base + (f.r * np.cos(a) + f.f * np.sin(a)) * radius for a in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
    for k, a in enumerate(ring):
        _both(mesh, slot, (a, ring[(k + 1) % sides], tip, tip), ((0, 1), (0.2, 1), (0.1, 0), (0.1, 0)))


def _ice_spike(mesh: MeshData, slot: int, base, tip, radius: float, f: Frame, rng: np.random.Generator, sides: int = 7) -> None:
    """A big faceted ice spike from a jagged ring round base to tip, its middle bent a little off the straight line
    and its facets of uneven width, seen from both sides."""
    axis = tip - base
    bend = (f.r * rng.uniform(-1, 1) + f.f * rng.uniform(-1, 1)) * 0.06 * np.linalg.norm(axis)
    levels = ((0.0, 1.0), (0.45, 0.62), (0.8, 0.28))
    angles = np.sort(rng.uniform(0, 2 * np.pi, sides))
    jag = rng.uniform(0.75, 1.15, sides)
    rings = []
    for t, share in levels:
        c = base + axis * t + bend * np.sin(np.pi * t)
        rings.append([c + (f.r * np.cos(a) + f.f * np.sin(a)) * radius * share * j for a, j in zip(angles, jag)])
    for lo, hi in zip(rings[:-1], rings[1:]):
        for k in range(sides):
            _both(mesh, slot, (lo[k], hi[k], hi[(k + 1) % sides], lo[(k + 1) % sides]), ((0, 0), (0, 1), (0.3, 1), (0.3, 0)))
    for k in range(sides):
        _both(mesh, slot, (rings[-1][k], tip, tip, rings[-1][(k + 1) % sides]), ((0, 0), (0.15, 1), (0.15, 1), (0.3, 0)))


def _pillar(mesh: MeshData, slot: int, foot, top, radii: tuple, f: Frame, g: float, sides: int = 7) -> None:
    """A column from foot to top through rings of the radii (foot, waist, top), seen from both sides."""
    levels = (foot, (foot + top) / 2, top)
    rings = [[c + (f.r * np.cos(a) + f.f * np.sin(a)) * r for a in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
             for c, r in zip(levels, radii)]
    height = float(top[1] - foot[1]) / g
    for lo, hi, v0, v1 in ((rings[0], rings[1], 0.0, height / 6), (rings[1], rings[2], height / 6, height / 3)):
        for k in range(sides):
            u0, u1 = k / sides * 2, (k + 1) / sides * 2
            _both(mesh, slot, (lo[k], hi[k], hi[(k + 1) % sides], lo[(k + 1) % sides]), ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))


def _cap(mesh: MeshData, world: World, terrain: Terrain, road, cave: IceCave) -> None:
    """The mountain over a cave: the ground at its natural height again over the corridor the road is levelled in,
    from portal to portal, lifted over the cave's shell where the mountain is too low. A rock face round each portal's
    opening closes it off. The capped cells are marked in the terrain, so nothing stands on the ground under the cap."""
    t = world.track
    s = road.spline
    cell = terrain.cell
    d0, d1 = cave.frames[0].d, cave.frames[-1].d
    reach = road.barrier_at(np.array([d0, d1])).max() + 1.5 + 1.2 * cell + t.road_blend + cell
    along = s.point(np.linspace(d0, d1, 64))[:, [0, 2]]
    lo, hi = along.min(0) - reach - cell, along.max(0) + reach + cell
    gi = np.flatnonzero((terrain.min[0] + np.arange(terrain.nx + 1) * cell >= lo[0]) & (terrain.min[0] + np.arange(terrain.nx + 1) * cell <= hi[0]))
    gj = np.flatnonzero((terrain.min[1] + np.arange(terrain.nz + 1) * cell >= lo[1]) & (terrain.min[1] + np.arange(terrain.nz + 1) * cell <= hi[1]))
    xx, zz = np.meshgrid(terrain.min[0] + gi * cell, terrain.min[1] + gj * cell, indexing="ij")
    xz = np.stack([xx.ravel(), zz.ravel()], 1)
    d, dist = s.nearest(xz)
    h = terrain.h[np.ix_(gi, gj)].ravel()
    top = np.where((d >= d0 - cell) & (d <= d1 + cell), np.maximum(world.natural(xz), _shell_top(s, cave, d, dist)), h)
    top = np.where(top > h + 0.05, top, h).reshape(len(gi), len(gj))
    h = h.reshape(len(gi), len(gj))
    raised = top > h + 0.05
    centres = (xz.reshape(len(gi), len(gj), 2)[:-1, :-1] + cell / 2).reshape(-1, 2)
    dc = s.nearest(centres)[0].reshape(len(gi) - 1, len(gj) - 1)
    lift = raised[:-1, :-1] | raised[1:, :-1] | raised[:-1, 1:] | raised[1:, 1:]
    chosen = lift & (dc >= d0) & (dc <= d1)
    near_portal = (dc < d0 + 2 * cell) | (dc > d1 - 2 * cell)
    gx, gz = np.gradient(top, cell)
    normals = np.stack([-gx, np.ones_like(top), -gz], -1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    cn = (normals[:-1, :-1] + normals[1:, 1:]).reshape(-1, 3) / 2
    ch = (top[:-1, :-1] + top[1:, 1:]).ravel() / 2
    slots = t.ground(world, centres, ch, cn / np.linalg.norm(cn, axis=1, keepdims=True)).reshape(chosen.shape)
    tint = t.tint(xz, top.ravel()).reshape(len(gi), len(gj), 3)
    shared = {}

    def vertex(slot: int, i: int, j: int) -> int:
        if (slot, i, j) not in shared:
            q = np.array([xz[i * len(gj) + j, 0], top[i, j], xz[i * len(gj) + j, 1]])
            n = normals[i, j]
            shared[(slot, i, j)] = mesh.vertex(q, n, t.ground_uv(int(slots_of[slot]), q / t.size, n), (0, 0), tint[i, j])
        return shared[(slot, i, j)]

    slots_of = {}
    for i, j in zip(*np.nonzero(chosen)):
        k = int(slots[i, j])
        slot = mesh.slot(t.mat(t.ground_materials[k]))
        slots_of[slot] = k
        quad = (vertex(slot, i, j), vertex(slot, i, j + 1), vertex(slot, i + 1, j + 1), vertex(slot, i + 1, j))
        mesh.quad(slot, *quad)
        if near_portal[i, j]:
            # Seen from below too where it overhangs a portal, split along the same diagonal.
            mesh.quad(slot, quad[0], quad[3], quad[2], quad[1])
        terrain.cap[gi[i], gj[j]] = True
    for k, outward in ((0, -1.0), (len(cave.frames) - 1, 1.0)):
        _portal_face(mesh, world, terrain, s, cave, k, outward, reach)


def _shell_top(s, cave: IceCave, d: np.ndarray, dist: np.ndarray) -> np.ndarray:
    """Height the mountain must reach over the cave's shell (with a little rock over it), falling off beside it."""
    ds = np.array([f.d for f in cave.frames])
    k = np.clip(np.searchsorted(ds, d), 0, len(ds) - 1)
    spans = np.array(cave.spans)[k]
    g = cave.g
    roof = s.point(d)[:, 1] + np.array(cave.heights)[k] + (CAVE_SHELL + 1.2) * g
    shell = spans + CAVE_SHELL * g
    return np.where(dist < shell + 6.0 * g, roof - 1.5 * g * smooth((dist - shell) / (6.0 * g)), -np.inf)


def _portal_face(mesh: MeshData, world: World, terrain: Terrain, s, cave: IceCave, k: int, outward: float, reach: float) -> None:
    """Rock face across a portal, from the levelled ground (or the arch of the opening) up to the mountain over it."""
    f = cave.frames[k]
    slot = mesh.slot(world.track.mat(cave.shell))
    span, height = cave.spans[k], cave.heights[k]
    us = np.arange(-reach, reach + 0.01, 1.0)
    q = f.c[None, :] + f.r[None, :] * us[:, None] + f.f[None, :] * outward * 0.05
    ground = terrain.surface(q[:, [0, 2]])
    mountain = np.maximum(world.natural(q[:, [0, 2]]), _shell_top(s, cave, np.full(len(us), f.d), np.abs(us)))
    over = np.where(mountain > ground + 0.05, mountain + 0.3, ground - 0.4)
    arch = np.where(np.abs(us) < span, f.c[1] + np.sqrt(np.clip(1 - (us / span) ** 2, 0, 1)) * height, -np.inf)
    bottom = np.maximum(ground - 0.4, arch)
    n = f.f * outward
    for a in range(len(us) - 1):
        b = a + 1
        if over[a] - bottom[a] < 0.05 and over[b] - bottom[b] < 0.05:
            continue
        corners = [q[a].copy(), q[a].copy(), q[b].copy(), q[b].copy()]
        corners[0][1], corners[1][1] = bottom[a], max(over[a], bottom[a])
        corners[2][1], corners[3][1] = max(over[b], bottom[b]), bottom[b]
        _both(mesh, slot, tuple(corners), tuple(side_uv(c, n, 4.0 * cave.g) for c in corners))
