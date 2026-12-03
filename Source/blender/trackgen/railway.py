# myoo-ignore: comments-in-file-header
"""The railway of a track (Track.rail): its bed of sleepers and ballast with the rails on top, rails set into the road
where it crosses one, rails on the road's own bed along a railroad (a road surface in Track.rail_surfaces), wooden
trestles where it crosses water, the train's cars and the path the scene animates them along. Sizes are times
Track.size."""
import numpy as np

from .meshdata import MeshData
from .terrain import Terrain
from .world import World

STEP = 2.0
BED_HALF = 2.2     # half width of the sleepers and ballast
GAUGE = 0.72       # half the distance between the rails
RAIL_W, RAIL_H = 0.08, 0.14
SHOULDER = 1.6     # width of the ballast shoulder sloping down to the ground
PATH_STEP = 1.0    # spacing of the train path's points
LOCOMOTIVE_YAW = -90.0  # turns the locomotive model (along x, chimney towards -x) to drive towards +z


def build(world: World, terrain: Terrain) -> tuple[MeshData, dict]:
    """The railway mesh and the train's layout entry (path points and speed)."""
    t = world.track
    g = t.size
    s = world.rail
    m = t.mat
    mesh = MeshData("Railway", [])
    bed, steel, wood = mesh.slot(m("Railbed")), mesh.slot(m("Rail")), mesh.slot(m("Wood"))
    ds = np.linspace(0.0, s.length, int(np.ceil(s.length / (STEP * g))) + 1)
    pts = s.point(ds)
    rights = s.right(ds)
    kind = lay(world, pts)
    # Rails stand on the ballast, rest on the sleepers a railroad's surface shows, and lie flush in a road they cross.
    heights = np.select([kind == 0, kind == 2], [RAIL_H, 0.06], 0.02) * g
    for k in range(len(ds) - 1):
        a, b = pts[k], pts[k + 1]
        ra, rb = rights[k], rights[k + 1]
        if kind[k] == 0 and kind[k + 1] == 0:
            _bed(mesh, bed, a, b, ra, rb, ds[k], ds[k + 1], g)
        for side in (-1.0, 1.0):
            pa = a + ra * side * GAUGE * g
            pb = b + rb * side * GAUGE * g
            mesh.beam(steel, pa, pb, RAIL_W * g, 0.0, min(heights[k], heights[k + 1]), 1.5 * g, ends=False)
    _trestles(mesh, wood, world, terrain, s, g)
    along = s.point(np.arange(0.0, s.length, PATH_STEP * g))
    along[:, 1] += np.select([lay(world, along) == 0, lay(world, along) == 2], [RAIL_H, 0.06], 0.02) * g
    path = [[round(float(v), 3) for v in q] for q in along]
    spec = t.rail
    layout = {"path": path, "length": float(s.length), "speed": spec.speed, "reverse": spec.reverse,
              "trains": spec.trains, "start": spec.start, "whistles": _whistles(kind, ds, spec.reverse, g),
              "cars": ["dg_locomotive", "Car_Tender", "Car_Box", "Car_Flat"], "locomotiveYaw": LOCOMOTIVE_YAW,
              "locomotiveScale": t.size * t.scale}
    return mesh, layout


def _whistles(kind: np.ndarray, ds: np.ndarray, reverse: bool, g: float) -> list[float]:
    """Distances along the rails where an engine whistles, 25 m before it runs onto each railroad's surface."""
    on = kind == 2
    out: list[float] = []
    for k in range(len(ds) - 1):
        if reverse and on[k] and not on[k + 1]:
            out.append(float(ds[k + 1] + 25.0 * g))
        elif not reverse and not on[k] and on[k + 1]:
            out.append(float(ds[k] - 25.0 * g))
    # A crossing road splitting one railroad's surface whistles only once.
    return [w for i, w in enumerate(out) if all(abs(w - v) > 80.0 * g for v in out[:i])]


def lay(world: World, pts: np.ndarray) -> np.ndarray:
    """How the rails lie at points: 0 on their own bed, 1 in a road they cross, 2 along a railroad's surface."""
    xz = np.atleast_2d(pts)[:, [0, 2]]
    out = np.zeros(len(xz), int)
    surfaces = world.track.surfaces
    for road in world.roads:
        d, dist = road.spline.nearest(xz)
        on = dist < road.half_at(d) + 1.0
        rail = np.array([surfaces.get(z, surfaces[road.spec.zone]) in world.track.rail_surfaces for z in road.zone(d)])
        out = np.where(on & (out == 0), np.where(rail, 2, 1), out)
    return out


def _bed(mesh: MeshData, slot: int, a, b, ra, rb, da: float, db: float, g: float) -> None:
    """Sleepers on ballast (one textured strip spanning the bed), with ballast shoulders sloping into the ground."""
    up = np.array([0.0, 1.0, 0.0])
    va, vb = da / (2.4 * g), db / (2.4 * g)
    half = BED_HALF * g
    quad = (a - ra * half, b - rb * half, b + rb * half, a + ra * half)
    idx = [mesh.vertex(q, up, uv) for q, uv in zip(quad, ((0, va), (0, vb), (1, vb), (1, va)))]
    mesh.quad(slot, *idx)
    down = np.array([0.0, -0.7 * g, 0.0])
    for side in (-1.0, 1.0):
        ia, ib = a + ra * side * half, b + rb * side * half
        oa, ob = ia + ra * side * SHOULDER * g + down, ib + rb * side * SHOULDER * g + down
        uvs = ((0.02, va), (0.02, vb), (0.0, vb), (0.0, va))
        corners = (ia, ib, ob, oa) if side > 0 else (ia, oa, ob, ib)
        n = np.cross(corners[1] - corners[0], corners[2] - corners[0])
        n /= max(np.linalg.norm(n), 1e-9)
        idx = [mesh.vertex(q, n, uv) for q, uv in zip(corners, uvs if side > 0 else (uvs[0], uvs[3], uvs[2], uvs[1]))]
        mesh.quad(slot, *idx)


def _trestles(mesh: MeshData, slot: int, world: World, terrain: Terrain, s, g: float) -> None:
    """Timber legs under the bed every 4 m where it runs high over the ground or the water."""
    for d in np.arange(0.0, s.length, 4.0 * g):
        c, r = s.point(d), s.right(d)
        ground = float(terrain.surface(c[[0, 2]][None])[0])
        if world.water_distance(c[[0, 2]][None])[0] > 2.0 * g and c[1] - ground < 1.5 * g:
            continue
        f = s.tangent(d)
        for side in (-1.0, 1.0):
            p = c + r * side * (BED_HALF - 0.3) * g
            top, bottom = c[1] - 0.25 * g, min(ground, float(terrain.surface(p[[0, 2]][None])[0])) - 1.0
            mesh.box(slot, np.array([p[0], (top + bottom) / 2, p[2]]), r * 0.15 * g, np.array([0, (top - bottom) / 2, 0]), f * 0.15 * g,
                     uv_scale=1.5 * g)


def cars(track) -> list[MeshData]:
    """The cars behind the locomotive as one mesh each in the train model: a tender, a box car and a flat car with
    crates, built from boxes and wheels and facing +z, times Track.size."""
    m = track.mat
    out = []
    for name, build_car in (("Car_Tender", _tender), ("Car_Box", _boxcar), ("Car_Flat", _flatcar)):
        mesh = MeshData(name, [m("Wood"), m("Planks"), m("TrainIron")])
        build_car(mesh)
        _wheels(mesh)
        mesh.v = [tuple(c * track.size for c in v) for v in mesh.v]
        out.append(mesh)
    return out


def _wheels(mesh: MeshData) -> None:
    iron = mesh.slot(mesh.materials[2])
    for z in (-1.9, 1.9):
        mesh.box(iron, np.array([0, 0.95, z]), np.array([1.25, 0, 0]), np.array([0, 0.22, 0]), np.array([0, 0, 0.9]), uv_scale=1.0)
        for x in (-0.78, 0.78):
            for dz in (-0.55, 0.55):
                _disc(mesh, iron, np.array([x, 0.42, z + dz]), 0.42, 0.12)


def _disc(mesh: MeshData, slot: int, centre, radius: float, half: float, sides: int = 10) -> None:
    """A wheel on an axle along x: a short cylinder with caps."""
    ang = np.linspace(0, 2 * np.pi, sides + 1)
    ring = [np.array([0.0, np.sin(a) * radius, np.cos(a) * radius]) for a in ang]
    for k in range(sides):
        a, b = ring[k], ring[k + 1]
        mesh.flat_quad(slot, (centre + a + [-half, 0, 0], centre + b + [-half, 0, 0], centre + b + [half, 0, 0], centre + a + [half, 0, 0]),
                       ((0, 0), (0, 1), (1, 1), (1, 0)))
        for x in (-half, half):
            ids = [mesh.vertex(centre + q + [x, 0, 0], (np.sign(x), 0, 0), (0.5 + q[2], 0.5 + q[1])) for q in (np.zeros(3), a, b)]
            if x > 0:
                mesh.tri(slot, *ids)
            else:
                mesh.tri(slot, ids[0], ids[2], ids[1])


def _chassis(mesh: MeshData, length: float) -> None:
    wood = mesh.slot(mesh.materials[0])
    mesh.box(wood, np.array([0, 1.3, 0]), np.array([1.35, 0, 0]), np.array([0, 0.14, 0]), np.array([0, 0, length / 2]), uv_scale=1.2)


def _tender(mesh: MeshData) -> None:
    _chassis(mesh, 5.2)
    iron = mesh.slot(mesh.materials[2])
    mesh.box(iron, np.array([0, 2.25, 0]), np.array([1.3, 0, 0]), np.array([0, 0.85, 0]), np.array([0, 0, 2.5]), uv_scale=1.2)
    mesh.box(mesh.slot(mesh.materials[1]), np.array([0, 3.15, -0.6]), np.array([1.1, 0, 0]), np.array([0, 0.12, 0]),
             np.array([0, 0, 1.6]), uv_scale=1.2)


def _boxcar(mesh: MeshData) -> None:
    _chassis(mesh, 6.4)
    planks = mesh.slot(mesh.materials[1])
    mesh.box(planks, np.array([0, 2.75, 0]), np.array([1.35, 0, 0]), np.array([0, 1.3, 0]), np.array([0, 0, 3.1]), uv_scale=1.5)
    mesh.box(mesh.slot(mesh.materials[2]), np.array([0, 4.12, 0]), np.array([1.5, 0, 0]), np.array([0, 0.08, 0]),
             np.array([0, 0, 3.25]), uv_scale=1.5)


def _flatcar(mesh: MeshData) -> None:
    _chassis(mesh, 6.4)
    wood = mesh.slot(mesh.materials[0])
    for x, z, size in ((-0.6, -1.8, 0.55), (0.55, -1.6, 0.5), (0.0, 0.4, 0.6), (-0.5, 2.1, 0.5), (0.6, 2.2, 0.45)):
        mesh.box(wood, np.array([x, 1.44 + size, z]), np.array([size, 0, 0]), np.array([0, size, 0]), np.array([0, 0, size]),
                 uv_scale=1.0)
