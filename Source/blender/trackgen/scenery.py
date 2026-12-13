# myoo-ignore: comments-in-file-header
"""Sky dome, start gantry, water surfaces and the ring of mountains around the terrain."""
import numpy as np

from .meshdata import MeshData
from .terrain import Terrain
from .track import smooth
from .world import World


def sky_dome(track) -> MeshData:
    mesh = MeshData("Sky", [track.mat("Sky")])
    segs, rings, lo, hi, repeats = 48, 12, -14.0, 88.0, 3.0
    index = {}
    for j in range(rings + 1):
        e = np.radians(lo + (hi - lo) * j / rings)
        v = float(np.clip((np.degrees(e) + 4) / 66.0, 0.02, 0.985))
        for i in range(segs + 1):
            a = i / segs * 2 * np.pi
            d = np.array([np.cos(e) * np.sin(a), np.sin(e), np.cos(e) * np.cos(a)])
            index[(i, j)] = mesh.vertex(d * track.sky_radius, -d, (i / segs * repeats, v))
    for i in range(segs):
        for j in range(rings):
            mesh.quad(0, index[(i, j)], index[(i, j + 1)], index[(i + 1, j + 1)], index[(i + 1, j)])
    return mesh


def start(world: World) -> tuple[MeshData, list]:
    """Finish line, gantry posts and banner (sizes times Track.size). Returns the mesh and the post positions."""
    m = world.track.mat
    g = world.track.size
    road, d = world.main, world.finish
    s = road.spline
    half = float(road.half_at(d))
    mesh = MeshData("StartGantry", [m(world.track.gantry_post), m("Banner"), m("Checker")])
    lift = np.array([0, 0.015 * g, 0])
    a0, a1 = s.point(d - 0.8 * g) + lift, s.point(d + 0.8 * g) + lift
    ra, rb = s.right(d - 0.8 * g) * half, s.right(d + 0.8 * g) * half
    mesh.flat_quad(2, (a0 - ra, a1 - rb, a1 + rb, a0 + ra), ((0, 0), (0, 1), (1, 1), (1, 0)))
    c, right, fwd = s.point(d), s.right(d), s.tangent(d)
    span, post, height, banner = half + 1.8 * g, 0.35 * g, 6.5 * g, 0.8 * g
    posts = [c - right * span, c + right * span]
    upright = np.array([0, height / 2 + 0.05 * g, 0])
    for q in posts:
        mesh.box(0, q + upright, right * post, upright, fwd * post, uv_scale=1.2 * g)
    full = ((0, 0), (0, 1), (1, 1), (1, 0))
    sliver = ((0, 0), (0, 0.5), (0.04, 0.5), (0.04, 0))
    mesh.box(1, c + np.array([0, height - banner, 0]), right * span, np.array([0, banner, 0]), fwd * 0.25 * g,
             uvs_per_face=[sliver, sliver, sliver, sliver, full, full])
    return mesh, posts


def waters(world: World) -> list[MeshData]:
    """A ribbon on each water's centre line, reaching over its banks (the terrain hides it where they rise out of the
    water, so no strip of lower ground shows between the water and its shore), and the sea to the horizon."""
    out = []
    t = world.track
    for water in world.waters:
        w = water.spec
        if not w.material:
            continue
        mesh = MeshData(f"{w.name}Water", [t.mat(w.material)])
        s = water.spline
        half = w.half + max(1.5, w.bank)
        prev = None
        for d in np.arange(0.0, s.length + 0.01, 6.0):
            c = s.point(d)
            c[1] = w.level + (c[1] if w.sloped else 0.0)
            r = s.right(d)
            left = _water_vertex(mesh, c - r * half)
            right = _water_vertex(mesh, c + r * half)
            if prev:
                mesh.quad(0, prev[0], left, right, prev[1])
            prev = (left, right)
        if not w.closed:
            for d, back in ((0.0, -1.0), (s.length, 1.0)):
                c = s.point(d)
                c[1] = w.level + (c[1] if w.sloped else 0.0)
                r, fwd = s.right(d), s.tangent(d) * back
                rim = [c + r * half * np.cos(a) + fwd * half * np.sin(a) for a in np.linspace(0, np.pi, 12)]
                _fan(mesh, c, rim)
        out.append(mesh)
    if t.sea:
        out.append(sea(t))
    return out


def _water_vertex(mesh: MeshData, q) -> int:
    return mesh.vertex(q, (0, 1, 0), (q[0] / 12, q[2] / 12))


def _fan(mesh: MeshData, centre, rim: list) -> None:
    """Triangles from centre to each rim edge, turned clockwise seen from above."""
    c = _water_vertex(mesh, centre)
    for a, b in zip(rim[:-1], rim[1:]):
        cross = (a[0] - centre[0]) * (b[2] - centre[2]) - (a[2] - centre[2]) * (b[0] - centre[0])
        ia, ib = _water_vertex(mesh, a), _water_vertex(mesh, b)
        if cross < 0:
            mesh.tri(0, c, ia, ib)
        else:
            mesh.tri(0, c, ib, ia)


def sea(track) -> MeshData:
    """Disc of open water at sea level out to the sky, in rings so far waves keep their size per texel."""
    mesh = MeshData("Sea", [track.mat(track.sea["material"])])
    cx, cz = track.centre
    level = track.sea["level"]
    radii = [0, 60, 140, 260, 420, track.sky_radius - 20]
    segs = 48
    index = {}
    for j, r in enumerate(radii):
        for i in range(segs + 1 if r else 1):
            a = i / segs * 2 * np.pi
            q = (cx + np.sin(a) * r, level, cz + np.cos(a) * r)
            index[(i, j)] = mesh.vertex(q, (0, 1, 0), (q[0] / 12, q[2] / 12))
    for i in range(segs):
        mesh.tri(0, index[(0, 0)], index[(i, 1)], index[(i + 1, 1)])
        for j in range(1, len(radii) - 1):
            mesh.quad(0, index[(i, j)], index[(i, j + 1)], index[(i + 1, j + 1)], index[(i + 1, j)])
    return mesh


RING_STEPS = np.array([-24.0, 0.0, 12.0, 26.0, 42.0, 60.0, 70.0, 80.0, 91.0, 102.0, 115.0, 128.0, 143.0, 158.0, 175.0, 192.0,
                       212.0, 232.0, 256.0, 280.0, 310.0, 340.0, 375.0, 410.0])
RIDGE_REACH = 230.0  # metres beyond the terrain edge where the main range reaches its ridge
HILL_REACH = 70.0    # metres beyond the terrain edge where the foothills top out
BACK_RISE_FROM, BACK_RISE = 280.0, 0.35  # where the range starts climbing to its outer edge, and how steeply
OVER_FROM, OVER_FULL = 0.1, 0.95  # weights of a layer over the rock that it starts showing at and covers it from


def mountains(world: World, terrain: Terrain, foliage, props, rng: np.random.Generator) -> MeshData | None:
    """Ring of mountains from just inside the terrain's edge out towards the sky (Track.mountains): green foothills in
    front, forested up to a ragged tree line and dotted with houses, and behind them a higher range of rock with single
    peaks, gullies, snow on its tops and waterfalls. Shaded smoothly, so the low-poly faces do not show.

    The inner ring sits below the terrain edge, so the two meet without a visible seam.
    """
    t = world.track
    cfg = t.mountains
    if not cfg:
        return None
    m = t.mat
    mesh = MeshData("Mountains", [m(cfg["foot"]), m(cfg["rock"]), m(cfg["snow_mat"])])
    cx, cz = t.centre
    lo, hi = np.array(t.terrain_min), np.array(t.terrain_min) + np.array(t.terrain_size)
    segs = 360
    steps = RING_STEPS
    phase = rng.uniform(0, 2 * np.pi, 8)
    # Peaks span several of the ring's segments, so their silhouettes stay round at the distance of the range.
    peaks = [(rng.uniform(0, 2 * np.pi), rng.uniform(0.09, 0.2), rng.uniform(0.4, 0.9)) for _ in range(14)]
    falls = [(np.radians(a), w) for a, w in cfg.get("falls", ())]
    low, high = cfg["peak"]
    hill_low, hill_high = cfg.get("hills", (low * 0.25, low * 0.45))
    grid = np.zeros((segs + 1, len(steps), 3))
    for i in range(segs + 1):
        a = i / segs * 2 * np.pi
        d = np.array([np.sin(a), np.cos(a)])
        edge = _ray_to_box(np.array([cx, cz]), d, lo, hi)
        for j, step in enumerate(steps):
            r = min(edge + step, t.sky_radius - 60)
            q = np.array([cx, cz]) + d * r
            grid[i, j] = (q[0], 0.0, q[1])
        inner = grid[i, 0, [0, 2]]
        grid[i, 0, 1] = terrain.surface(inner)[0] - 2.0
        rim = terrain.surface(np.clip(grid[i, 1, [0, 2]], lo + 0.1, hi - 0.1))[0]
        spike = max(s * np.exp(-(_angle_between(a, pa) / w) ** 2) for pa, w, s in peaks)
        base = 0.38 + 0.16 * np.sin(3 * a + phase[0]) + 0.08 * np.sin(7 * a + phase[1]) + 0.05 * np.sin(17 * a + phase[2])
        ridge = t.mountain_ridge(a, low + (high - low) * (base + 0.45 * spike))
        hills = rim + (hill_low + (hill_high - hill_low) * (0.5 + 0.3 * np.sin(5 * a + phase[5]) + 0.2 * np.sin(13 * a + phase[6]))
                       - rim) * t.backdrop_hills(a)
        notch = max((float(smooth(1 - _angle_between(a, fa) / (w / 300.0 + 0.02))) for fa, w in falls), default=0.0)
        for j in range(1, len(steps)):
            s = steps[j]
            foot = smooth(s / HILL_REACH) * (1 - 0.3 * smooth((s - HILL_REACH - 20) / 50))
            range_up = smooth((s - HILL_REACH - 30) / (RIDGE_REACH - HILL_REACH - 30))
            rough = 0.07 * np.sin(23 * a + phase[3] + 0.021 * s) + 0.04 * np.sin(57 * a + phase[4] + 0.05 * s)
            y = rim + max(max(hills - rim, 0.0) * foot * (1 + rough), max(ridge - rim, 0.0) * range_up * (1 + rough * 1.5))
            # Beyond the main ridge the range keeps climbing gently to the ring's outer edge, so that edge is the
            # skyline from anywhere on the track and the ring never ends in mid-air in view.
            y += max(s - BACK_RISE_FROM, 0.0) * BACK_RISE
            grid[i, j, 1] = rim + (y - rim) * (1 - 0.2 * notch)
        grid[i, 1, 1] = rim - 0.5
    _mountain_mesh(mesh, grid, cfg["snow"], rng)
    for fa, width in falls:
        _waterfall(mesh, t, grid, fa, width)
    if "forest" in cfg:
        _mountain_forest(foliage, t, grid, cfg["forest"], cfg["snow"], rng)
    if "houses" in cfg:
        _mountain_houses(props, t, grid, cfg["houses"], rng)
    mesh.compact()
    return mesh


def _angle_between(a: float, b: float) -> float:
    return abs((a - b + np.pi) % (2 * np.pi) - np.pi)


def _grid_point(grid: np.ndarray, a: float, step: float) -> np.ndarray:
    """Point of the ring's surface towards angle a, step metres beyond the terrain edge."""
    segs = grid.shape[0] - 1
    f = (a % (2 * np.pi)) / (2 * np.pi) * segs
    i = int(np.floor(f)) % segs
    u = f - np.floor(f)
    j = int(np.clip(np.searchsorted(RING_STEPS, step) - 1, 0, len(RING_STEPS) - 2))
    v = float(np.clip((step - RING_STEPS[j]) / (RING_STEPS[j + 1] - RING_STEPS[j]), 0, 1))
    p0 = grid[i, j] * (1 - v) + grid[i, j + 1] * v
    p1 = grid[i + 1, j] * (1 - v) + grid[i + 1, j + 1] * v
    return p0 * (1 - u) + p1 * u


def _waterfall(mesh: MeshData, track, grid: np.ndarray, a: float, width: float) -> None:
    """A cascade down the face towards angle a from two thirds of the way up to the foot, a little in front of it."""
    slot = mesh.slot(track.mat("Waterfall"))
    cx, cz = track.centre
    top = RIDGE_REACH * 0.62
    steps = np.linspace(top, 4.0, 24)
    half = width / 2
    prev = None
    v = 0.0
    for k, step in enumerate(steps):
        p = _grid_point(grid, a, step)
        towards = np.array([cx - p[0], 0.0, cz - p[2]])
        towards /= np.linalg.norm(towards)
        side = np.array([towards[2], 0.0, -towards[0]])
        spread = half * (0.55 + 0.45 * k / (len(steps) - 1))
        q = p + towards * 1.5
        if prev is not None:
            v += np.linalg.norm(q - prev[2]) / width
        n = towards
        pair = (mesh.vertex(q - side * spread, n, (0, v)), mesh.vertex(q + side * spread, n, (1, v)), q)
        if prev is not None:
            mesh.quad(slot, prev[0], pair[0], pair[1], prev[1])
        prev = pair


def _mountain_forest(foliage, track, grid: np.ndarray, forest: tuple, snow: float, rng: np.random.Generator) -> int:
    """Tree cards (band clumps or single trees) on the foothills and the lower slopes of the range, thick below a
    ragged tree line and thinning out towards it, each facing the valley. The forest entry may give the number of
    cards and the number of columns in the texture."""
    material, aspect, top, (h_low, h_high) = forest[:4]
    count = forest[4] if len(forest) > 4 else 2600
    columns = forest[5] if len(forest) > 5 else 3
    cx, cz = track.centre
    placed = 0
    for _ in range(count * 12):
        if placed >= count:
            break
        a = rng.uniform(0, 2 * np.pi)
        step = rng.uniform(3.0, RIDGE_REACH * 0.85)
        p = _grid_point(grid, a, step)
        below = _grid_point(grid, a, step - 6.0)
        slope = (p[1] - below[1]) / 6.0
        line = top * (0.82 + 0.18 * np.sin(5 * a + 1.3) + 0.1 * np.sin(17 * a))
        under_sea = track.sea and p[1] < track.sea["level"] + 1.0
        if under_sea or p[1] > min(line, snow - 12) or slope > 1.0 or rng.random() < p[1] / max(line, 1.0) * 0.6:
            continue
        far = step / RIDGE_REACH
        h = rng.uniform(h_low, h_high) * (1 + 0.6 * far) * track.size
        yaw = float(np.arctan2(p[0] - cx, p[2] - cz)) + rng.uniform(-0.3, 0.3)
        mesh = foliage.mesh("MountainTrees", p[0], p[2])
        u0 = int(rng.integers(0, columns)) / columns
        shade = 0.8 + 0.14 * rng.random() - 0.12 * far
        mesh.card(mesh.slot(track.mat(material)), p - np.array([0, 1.2, 0]), h * aspect / 2, h, yaw, (u0, u0 + 1 / columns),
                  (shade * 0.94, shade, shade))
        placed += 1
    return placed


def _mountain_houses(props, track, grid: np.ndarray, houses: tuple, rng: np.random.Generator) -> int:
    """Farms and houses on the gentle spots of the lower foothills, in small groups, turned towards the valley. They
    stay well below the crests, where a house would stand out against the sky as a grey block in the haze."""
    cx, cz = track.centre
    placed = 0
    spots = []
    for _ in range(4000):
        if placed >= 26:
            break
        a = rng.uniform(0, 2 * np.pi)
        step = rng.uniform(10.0, HILL_REACH * 0.55)
        p = _grid_point(grid, a, step)
        q = _grid_point(grid, a + 0.01, step)
        r = _grid_point(grid, a, step + 8.0)
        if track.sea and p[1] < track.sea["level"] + 1.0:
            continue
        if abs(r[1] - p[1]) / 8.0 > 0.22 or abs(q[1] - p[1]) / max(np.linalg.norm(q - p), 1.0) > 0.22:
            continue
        if any(np.hypot(p[0] - x, p[2] - z) < 60 for x, z in spots):
            continue
        spots.append((p[0], p[2]))
        group = 1 + int(rng.integers(0, 3))
        for k in range(group):
            off = np.array([rng.uniform(-9, 9), 0.0, rng.uniform(-9, 9)]) * track.size if k else np.zeros(3)
            pos = p + off - np.array([0.0, 0.6, 0.0])
            prop = houses[int(rng.integers(0, len(houses)))]
            yaw = float(np.degrees(np.arctan2(cx - pos[0], cz - pos[2]))) + rng.uniform(-30, 30)
            props.items.append({"prefab": prop, "group": "Backdrop Houses", "pos": [float(pos[0]), float(pos[1]), float(pos[2])],
                                "yaw": yaw, "scale": float(rng.uniform(1.0, 1.3) * track.size), "radius": 0.0})
            placed += 1
    return placed


def _ray_to_box(o: np.ndarray, d: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> float:
    """Distance from o (inside the box) along d to the box edge."""
    ts = []
    for k in range(2):
        if abs(d[k]) > 1e-9:
            ts += [(lo[k] - o[k]) / d[k], (hi[k] - o[k]) / d[k]]
    return min(t for t in ts if t > 0)


def _mountain_mesh(mesh: MeshData, grid: np.ndarray, snow: float, rng: np.random.Generator) -> None:
    """Smoothly shaded faces of rock, with meadow or sand on the gentle foot and snow on the flatter tops above the
    snow line laid over it. Each of those has a weight per vertex (height, slope and some noise), and where it is
    partly there it is drawn as a see-through layer over the rock (its "_Over" material) whose opacity follows the
    weight, so rock and snow blend into each other across the faces. The rock is a little darker in the hollows and
    lighter on the ridges."""
    segs, rings = grid.shape[0] - 1, grid.shape[1]
    normals = _grid_normals(grid)
    relief = np.zeros(grid.shape[:2])
    ys = grid[..., 1]
    relief[1:-1, 1:-1] = ys[1:-1, 1:-1] - (ys[:-2, 1:-1] + ys[2:, 1:-1] + ys[1:-1, :-2] + ys[1:-1, 2:]) / 4
    phase = rng.uniform(0, 2 * np.pi, 4)
    ii = np.arange(segs + 1)[:, None] * np.ones((1, rings))
    noise = (np.sin(ii * 0.53 + ys * 0.07 + phase[0]) * 0.6 + np.sin(ii * 1.37 - ys * 0.11 + phase[1]) * 0.4)
    # Patches a few faces across, so snow and rock meet along ragged lines that run up and down the slopes as well as
    # along them.
    patches = 0.6 * _ring_noise(segs, rings, 9, 2, rng) + 0.4 * _ring_noise(segs, rings, 4, 1, rng)
    up = normals[..., 1]
    weights = {2: smooth((ys - snow + 14.0 * noise + 20.0 * patches) / 22.0) * smooth((up - 0.42 + 0.25 * patches) / 0.25),
               0: smooth((snow * 0.55 - ys + 10.0 * noise + 12.0 * patches) / 16.0) * smooth((up - 0.72 + 0.12 * patches) / 0.16)}
    weights = {slot: _soften(w, 1) for slot, w in weights.items()}
    lifts = {0: 0.5, 2: 0.8}
    shared = {}

    def vertex(slot: int, kind: int, i: int, j: int, alpha: float = 1.0, lift: float = 0.0) -> int:
        """A vertex of the material slot, textured and shaded as the kind (0 foot, 1 rock, 2 snow). The materials
        project their textures in world space (Track.ground_tiles), the UVs serve the lightmapper."""
        key = (slot, kind, i, j)
        if key not in shared:
            q, n = grid[i, j] + normals[i, j] * lift, normals[i, j]
            uv = (q[0] / 12.0, q[2] / 12.0) if kind == 0 else (i * 2.2, q[1] / 10.0)
            ridge = float(np.clip(relief[i, j] / 6.0, -1, 1))
            if kind == 2:
                shade = 0.9 + 0.1 * float(n[1])
                col = (shade * 0.97, shade * 0.99, shade * 1.03, alpha)
            else:
                shade = 0.8 + 0.1 * ridge + 0.05 * np.sin(q[1] / 9.0 + i * 0.37)
                col = (shade, shade, shade, alpha)
            shared[key] = mesh.vertex(q, n, uv, (0, 0), col)
        return shared[key]

    corners = ((0, 0), (0, 1), (1, 1), (1, 0))
    overlays = {slot: mesh.slot(mesh.materials[slot] + "_Over") for slot in (0, 2)}
    for i in range(segs):
        for j in range(rings - 1):
            w = {slot: np.array([weights[slot][i + di, j + dj] for di, dj in corners]) for slot in (0, 2)}
            base = next((slot for slot in (0, 2) if w[slot].min() > OVER_FULL), 1)
            mesh.quad(base, *(vertex(base, base, i + di, j + dj) for di, dj in corners))
            for slot in (0, 2):
                if slot == base or w[slot].max() <= OVER_FROM:
                    continue
                # Clear where the weight falls to OVER_FROM, opaque from OVER_FULL, so the layer meets the bare rock
                # and the quads of its own material without a seam.
                ids = [vertex(overlays[slot], slot, i + di, j + dj, float(smooth((a - OVER_FROM) / (OVER_FULL - OVER_FROM))), lifts[slot])
                       for (di, dj), a in zip(corners, w[slot])]
                mesh.quad(overlays[slot], *ids)


def _grid_normals(grid: np.ndarray) -> np.ndarray:
    """Vertex normals of the ring's surface from its neighbours (around the ring and outwards), facing up."""
    around = np.roll(grid, -1, axis=0) - np.roll(grid, 1, axis=0)
    around[0] = grid[1] - grid[-2]
    around[-1] = around[0]
    out = np.zeros_like(grid)
    out[:, 1:-1] = grid[:, 2:] - grid[:, :-2]
    out[:, 0] = grid[:, 1] - grid[:, 0]
    out[:, -1] = grid[:, -1] - grid[:, -2]
    n = np.cross(around, out)
    n *= np.where(n[..., 1:2] < 0, -1.0, 1.0)
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)


def _soften(w: np.ndarray, passes: int) -> np.ndarray:
    """The ring's per-vertex weights averaged with their neighbours (wrapping round the ring) a few times."""
    w = w[:-1].copy()
    for _ in range(passes):
        around = (np.roll(w, 1, axis=0) + np.roll(w, -1, axis=0)) * 0.25
        outward = np.empty_like(w)
        outward[:, 1:-1] = (w[:, :-2] + w[:, 2:]) * 0.25
        outward[:, 0] = (w[:, 0] + w[:, 1]) * 0.25
        outward[:, -1] = (w[:, -1] + w[:, -2]) * 0.25
        w = 0.5 * w + 0.5 * (around + outward)
    return np.vstack([w, w[:1]])


def _ring_noise(segs: int, rings: int, cell_around: int, cell_out: int, rng: np.random.Generator) -> np.ndarray:
    """Smooth value noise from -1 to 1 over the ring's vertices, with lattice cells of the given numbers of faces
    around and outwards, wrapping round the ring."""
    around = max(segs // cell_around, 1)
    lattice = rng.uniform(-1.0, 1.0, (around, rings // cell_out + 2))
    fi = np.arange(segs + 1) / segs * around
    fj = np.arange(rings) / cell_out
    i0, j0 = np.floor(fi).astype(int), np.floor(fj).astype(int)
    u, v = smooth(fi - i0)[:, None], smooth(fj - j0)[None, :]
    a, b = i0 % around, (i0 + 1) % around
    return ((lattice[a][:, j0] * (1 - v) + lattice[a][:, j0 + 1] * v) * (1 - u)
            + (lattice[b][:, j0] * (1 - v) + lattice[b][:, j0 + 1] * v) * u)
