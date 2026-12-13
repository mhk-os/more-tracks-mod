# myoo-ignore: comments-in-file-header
"""Santa's toy factory: the red-brick hall the main road and the conveyor belt route run through, and its machines.

The hall stands over both roads with a door in each end wall where they pass, cut to their barriers. Inside are roof
trusses with lamps hanging over the aisle and the belt (the bake's lights), candy-cane pillars, workbenches with elves
and toys, giant gears turning on the walls, a small conveyor along the north wall carrying presents and toys from one
wrapping machine to the other, and the gift-wrapping stompers over the drivable belt. The stompers come down one
after the other in a green wave: a kart riding the belt at full speed meets each one open, a slower one has to wait or
take the free lane beside each press head. Sizes are in the layout's metres times Track.size like the props.
"""
import numpy as np

from ..meshdata import MeshData
from .north_pole_shapes import UP, gear, lamp, pillar, string_lights

WALL_H = 18.0      # height of the hall's walls over the floor (times Track.size / 1.6)
RISE = 12.0        # height of the roof's ridge over the walls
DOOR_H = 12.0      # clear height of the doors
TRUSS_STEP = 30.0  # spacing of the roof trusses along the hall
STOMPERS = (130.0, 190.0, 250.0, 310.0)  # x of the stompers over the belt, halfway between the roof trusses
PERIOD = 3.2       # one stomp cycle (s)
# Unity puts the presses and post sleighs in one physical clip. Repeat the presses through a whole flight.
STAMPS_PER_FLIGHT = 5
FLIGHT_PERIOD = STAMPS_PER_FLIGHT * PERIOD
WAVE = 0.9         # each stomper's cycle runs this much later than the one before (s), a fast kart's travel time
UP_AT, DOWN_AT = 7.0, 0.25  # height of the press head's bottom over the belt when raised and when down
# Press head across the belt, high, along it. Each covers two fifths of the belt from its own side, so the swerve from
# one press to the next is short enough for the slower computer drivers.
HEAD = (9.0, 3.0, 8.0)
ROD = 7.5
PUSH = 6.0         # push of the belt (game m/s), matched by its texture's scroll
BELT_TILE = 6.0    # metres (before Track.size) per tile of the belt texture along it, Track.surface_across["Belt"]
BRICK_TILE = 4.8   # metres per tile of the brick texture
LAMP_Y = 11.0      # height of the hanging lamps' bulbs over the floor


def build(ctx, hall: tuple, belt_z: float) -> None:
    world = ctx.world
    g = world.track.size
    fy = float(world.road("Belt").spline.point(world.road("Belt").spline.nearest(np.array([[(hall[0] + hall[2]) / 2, belt_z]]))[0][0])[1])
    m = world.track.mat
    shell = MeshData("ToyFactory", [m("Brick"), m("RoofSnow"), m("Ceiling"), m("Window"), m("Candy"), m("Trim"), m("Stone"),
                                    m("Sign"), m("Wreath")])
    lights = MeshData("EaveLights", [m("StringWire"), m("StringLamp")])
    _walls(ctx, shell, hall, fy, belt_z)
    _roof(ctx, shell, lights, hall, fy)
    ctx.details += [shell, lights]
    inside = MeshData("HallFrame", [m("Iron"), m("Candy"), m("Wood")])
    lamps = MeshData("HallLamps", [m("Iron"), m("LampShade"), m("HallLamp")])
    _trusses(ctx, inside, lamps, hall, fy, belt_z)
    ctx.details += [inside, lamps]
    machines = MeshData("Machines", [m("Iron"), m("Wrap"), m("Belt"), m("Wood"), m("Brass"), m("Candy")])
    movers = ctx.models.setdefault(f"{world.track.prefix.lower()}_movers", [])
    _side_conveyor(ctx, machines, movers, hall, fy)
    _stompers(ctx, machines, movers, hall, fy, belt_z)
    _gears(ctx, movers, hall, fy)
    _sorting_racks(ctx, fy)
    _workshop(ctx, machines, hall, fy)
    ctx.details.append(machines)
    x0, z0, x1, z1 = hall
    ctx.layout.setdefault("zones", []).append({"kind": "Push", "centre": [(x0 + x1) / 2, fy + 1.5 * g, belt_z],
                                               "size": [2 * float(world.road("Belt").half_at(0.0)), 4.0 * g, x1 - x0],
                                               "yaw": 90.0, "value": PUSH})
    ctx.layout.setdefault("sounds", []).extend(
        {"clip": "np_factory.ogg", "pos": [x, fy + 6.0 * g, (z0 + z1) / 2], "volume": 0.75, "full": 24.0, "fade": 80.0}
        for x in (x0 + (x1 - x0) * 0.25, x0 + (x1 - x0) * 0.75))
    lighting = ctx.layout.setdefault("lighting", {"minimum": 0.18, "sunShadowStrength": 0.82, "indirectIntensity": 0.85})
    lighting.setdefault("emitters", []).append(
        {"label": "Hall lamp", "objectPattern": "HallLamps*", "materialPattern": "NP_HallLamp*", "glowColor": [1.0, 0.78, 0.5],
         "glowBake": 4, "lights": "Point", "lightColor": [1.0, 0.82, 0.6], "lightIntensity": 4.0, "lightRange": 20,
         "offset": 0.5, "mergeDistance": 1})


def _sorting_racks(ctx, fy: float) -> None:
    """Loaded parcel racks screen the belt from the west doors without crossing either driving corridor."""
    t = ctx.world.track
    x, z = np.array([1., 0., 0.]), np.array([0., 0., 1.])
    mesh = MeshData("ParcelSorting", [t.mat(m) for m in ("Wood", "Wrap", "Brass", "HallLamp", "Iron")])
    walls = MeshData("COL_ParcelSorting", ["COL"])
    for cx, length, height in ((86., 14., 10.), (113., 10., 8.)):
        c = np.array([cx, fy + height / 2 - 0.25, -216.])
        mesh.box(1, c, x * length, UP * height / 2, z * 5, uv_scale=6)
        walls.box(0, c, x * length, UP * height / 2, z * 5)
        for along in (-length, 0., length):
            mesh.box(0, c + x * along, x * 0.4, UP * (height / 2 + 0.7), z * 5.55, uv_scale=3)
        for lift in (-height / 2 + 0.5, 0., height / 2):
            mesh.box(0, c + UP * lift, x * (length + 0.5), UP * 0.35, z * 5.4, uv_scale=3)
        mesh.box(2, c, x * (length + 0.1), UP * (height / 2 + 0.1), z * 0.65, uv_scale=3)
        # A low work light and the parcels around the corner become visible only once alongside the racks.
        light = np.array([cx, fy + height + 0.4, -210.4])
        mesh.box(4, light + UP * 0.45, x * 1.5, UP * 0.25, z * 0.8)
        mesh.box(3, light, x * 1.1, UP * 0.18, z * 0.55)
        ctx.layout.setdefault("bakedLights", []).append(
            {"pos": (light - UP * 0.5).tolist(), "color": [1., 0.67, 0.3], "intensity": 2.6, "range": 11.})
        ctx.props.occupied.append((cx, -216., float(np.hypot(length, 5.5)) + 1))
    ctx.details.append(mesh)
    ctx.walls.append(walls)


def _crossings(world, x: float) -> list:
    """The stretches (z from, z to) where a road's corridor, out to its barriers, crosses the line at x."""
    out = []
    for road in world.roads:
        s = road.spline
        ds = np.arange(0.0, s.length, 0.5)
        c, r = s.point(ds), s.right(ds)
        bar = road.barrier_at(ds)
        sides = []
        for side in (-1.0, 1.0):
            q = c + r * (side * bar)[:, None]
            k = np.flatnonzero(np.diff(np.sign(q[:, 0] - x)) != 0)
            for i in k:
                t = (x - q[i, 0]) / (q[i + 1, 0] - q[i, 0])
                sides.append(float(q[i, 2] + t * (q[i + 1, 2] - q[i, 2])))
        sides.sort()
        out += [(a, b) for a, b in zip(sides[::2], sides[1::2])]
    return out


def _walls(ctx, mesh: MeshData, hall: tuple, fy: float, belt_z: float) -> None:
    """Brick side walls with pilasters, a stone plinth, a white cornice and two rows of framed windows, end walls with a
    door over each road in a candy-striped frame, the factory's name board over the main road's doors and a wreath over
    the belt's, and the gables over the end walls."""
    g = ctx.world.track.size / 1.6
    x0, z0, x1, z1 = hall
    t = 0.6 * g
    top = fy + WALL_H * g
    base = fy - 1.5
    tile = BRICK_TILE * g
    walls = MeshData("COL_ToyFactoryWalls", ["COL"])
    for z, out in ((z0, -1.0), (z1, 1.0)):
        mesh.box(0, np.array([(x0 + x1) / 2, (base + top) / 2, z]), np.array([(x1 - x0) / 2 + t, 0, 0]), UP * (top - base) / 2,
                 np.array([0, 0, t]), uv_scale=tile)
        walls.box(0, np.array([(x0 + x1) / 2, (base + top) / 2, z]), np.array([(x1 - x0) / 2 + t, 0, 0]), UP * (top - base) / 2,
                  np.array([0, 0, t]))
        _bands(mesh, np.array([x0 - t, 0, z]), np.array([x1 + t, 0, z]), np.array([0, 0, out]), t, base, top, fy, g)
        # Seat pilasters inside the plinth and finish them inside the cornice.
        foot, cap = fy, top - 0.5 * g
        for x in np.arange(x0 + 6.0 * g, x1, 16.0 * g):
            mesh.box(0, np.array([x, (foot + cap) / 2, z + out * (t + 0.35 * g)]), np.array([1.0 * g, 0, 0]), UP * (cap - foot) / 2,
                     np.array([0, 0, 0.4 * g]), uv_scale=tile)
        for x in np.arange(x0 + 14.0 * g, x1 - 8.0 * g, 16.0 * g):
            for y in (fy + 7.0 * g, fy + 12.5 * g):
                _window(mesh, np.array([x, y, z]), t, g, out)
    for x in (x0, x1):
        doors = sorted((max(a - 1.2 * g, z0), min(b + 1.2 * g, z1)) for a, b in _crossings(ctx.world, x) if b > z0 and a < z1)
        solid, at = [], z0 + t
        for a, b in doors:
            if a > at:
                solid.append((at, a))
            at = max(at, b)
        if at < z1 - t:
            solid.append((at, z1 - t))
        out = -1.0 if x == x0 else 1.0
        for a, b in solid:
            mesh.box(0, np.array([x, (base + top) / 2, (a + b) / 2]), np.array([t, 0, 0]), UP * (top - base) / 2,
                     np.array([0, 0, (b - a) / 2]), uv_scale=tile)
            walls.box(0, np.array([x, (base + top) / 2, (a + b) / 2]), np.array([t, 0, 0]), UP * (top - base) / 2,
                      np.array([0, 0, (b - a) / 2]))
            _bands(mesh, np.array([x, 0, a]), np.array([x, 0, b]), np.array([out, 0, 0]), t, base, top, fy, g)
        main_door = max(doors, key=lambda door: abs((door[0] + door[1]) / 2 - belt_z))
        for a, b in doors:
            front = np.array([x + out * (t + 0.7 * g), 0.0, (a + b) / 2])
            if (a, b) == main_door:
                _sign(mesh, front, out, fy + (DOOR_H + 3.6) * g, 24.0 * g, 6.0 * g, g)
            else:
                _wreath(mesh, front, out, fy + (DOOR_H + 3.4) * g, 3.4 * g)
        for a, b in doors:
            lintel = fy + DOOR_H * g
            mesh.box(0, np.array([x, (lintel + top) / 2, (a + b) / 2]), np.array([t, 0, 0]), UP * (top - lintel) / 2,
                     np.array([0, 0, (b - a) / 2]), uv_scale=tile)
            walls.box(0, np.array([x, (lintel + top) / 2, (a + b) / 2]), np.array([t, 0, 0]), UP * (top - lintel) / 2,
                      np.array([0, 0, (b - a) / 2]))
            for z in (a, b):
                mesh.box(4, np.array([x, fy + DOOR_H * g / 2 - 0.5, z]), np.array([t + 0.5 * g, 0, 0]), UP * (DOOR_H * g / 2 + 0.5),
                         np.array([0, 0, 0.8 * g]), uv_scale=2.0 * g)
            mesh.box(4, np.array([x, lintel + 0.55 * g, (a + b) / 2]), np.array([t + 0.6 * g, 0, 0]), UP * 0.65 * g,
                     np.array([0, 0, (b - a) / 2 + 0.9 * g]), uv_scale=2.0 * g)
        # The gable over the end wall, seen from both sides.
        zm = (z0 + z1) / 2
        for face in (-1.0, 1.0):
            xx = x + face * t
            tri = [np.array([xx, top, z0]), np.array([xx, top + RISE * g, zm]), np.array([xx, top, z1])]
            uvs = [(q[2] / tile, q[1] / tile) for q in tri]
            ids = [mesh.vertex(q, np.array([face, 0, 0]), uv) for q, uv in zip(tri, uvs)]
            if face > 0:
                mesh.tri(0, *ids)
            else:
                mesh.tri(0, ids[2], ids[1], ids[0])
    ctx.walls.append(walls)


def _window(mesh: MeshData, centre: np.ndarray, t: float, g: float, out: float) -> None:
    """A window on both faces of a long wall at its centre's x, from its centre's height up, with a white frame and sill
    on the outside (out is the side of the outer face along z)."""
    for face in (-1.0, 1.0):
        a = centre + np.array([-2.4 * g, 0.0, face * (t + 0.05)])
        corners = (a, a + UP * 3.6 * g, a + UP * 3.6 * g + np.array([4.8 * g, 0, 0]), a + np.array([4.8 * g, 0, 0]))
        uvs = ((0, 0), (0, 1), (1, 1), (1, 0))
        if np.cross(corners[1] - corners[0], corners[2] - corners[0])[2] * face < 0:
            corners, uvs = corners[::-1], uvs[::-1]
        mesh.flat_quad(3, corners, uvs)
    z = centre[2] + out * (t + 0.15 * g)
    mid = np.array([centre[0], centre[1] + 1.8 * g, z])
    for dx in (-2.55, 2.55):
        mesh.box(5, mid + np.array([dx * g, 0, 0]), np.array([0.2 * g, 0, 0]), UP * 1.8 * g, np.array([0, 0, 0.15 * g]), uv_scale=g)
    mesh.box(5, mid + UP * 1.95 * g, np.array([2.9 * g, 0, 0]), UP * 0.25 * g, np.array([0, 0, 0.2 * g]), uv_scale=g)
    mesh.box(5, mid - UP * 1.95 * g + np.array([0, 0, out * 0.2 * g]), np.array([3.0 * g, 0, 0]), UP * 0.2 * g,
             np.array([0, 0, 0.4 * g]), uv_scale=g)


def _bands(mesh: MeshData, a: np.ndarray, b: np.ndarray, out: np.ndarray, t: float, base: float, top: float, fy: float,
           g: float) -> None:
    """A stone plinth along the foot of a wall from a to b and a white cornice along its top, on its outer face."""
    centre = (a + b) / 2
    along = (b - a) / 2
    base += 0.2 * g
    mesh.box(6, np.array([centre[0], (base + fy + 2.2 * g) / 2, centre[2]]) + out * (t + 0.1 * g), along + along / max(np.linalg.norm(along), 1e-6) * 0.3 * g,
             UP * (fy + 2.2 * g - base) / 2, out * 0.35 * g, uv_scale=3.0 * g)
    mesh.box(5, np.array([centre[0], top - 0.6 * g, centre[2]]) + out * (t + 0.2 * g), along + along / max(np.linalg.norm(along), 1e-6) * 0.5 * g,
             UP * 0.5 * g, out * 0.5 * g, uv_scale=2.0 * g)


def _sign(mesh: MeshData, front: np.ndarray, out: float, y: float, width: float, height: float, g: float) -> None:
    """The factory's name board over a door, in a white frame, its face turned out along x."""
    c = np.array([front[0], y + height / 2, front[2]])
    mesh.box(5, c, np.array([0.3 * g, 0, 0]), UP * (height / 2 + 0.4 * g), np.array([0, 0, width / 2 + 0.4 * g]), uv_scale=g)
    x = c[0] + out * 0.35 * g
    corners = [np.array([x, y, c[2] - width / 2]), np.array([x, y + height, c[2] - width / 2]),
               np.array([x, y + height, c[2] + width / 2]), np.array([x, y, c[2] + width / 2])]
    # Seen from outside, the face's right runs along z times out.
    uvs = [(0, 0), (0, 1), (1, 1), (1, 0)]
    if out < 0:
        uvs = [(1, 0), (1, 1), (0, 1), (0, 0)]
    if np.cross(corners[1] - corners[0], corners[2] - corners[0])[0] * out < 0:
        corners, uvs = corners[::-1], uvs[::-1]
    mesh.flat_quad(7, corners, uvs)


def _wreath(mesh: MeshData, front: np.ndarray, out: float, y: float, radius: float) -> None:
    """A big Christmas wreath hung over a door, facing out along x."""
    x = front[0] + out * 0.1
    c = np.array([x, y, front[2]])
    corners = [c + np.array([0, -radius, -radius]), c + np.array([0, radius, -radius]), c + np.array([0, radius, radius]),
               c + np.array([0, -radius, radius])]
    # Seen from outside, the face's right runs along z times out.
    uvs = [(0, 0), (0, 1), (1, 1), (1, 0)]
    if out < 0:
        uvs = [(1, 0), (1, 1), (0, 1), (0, 0)]
    if np.cross(corners[1] - corners[0], corners[2] - corners[0])[0] * out < 0:
        corners, uvs = corners[::-1], uvs[::-1]
    mesh.flat_quad(8, corners, uvs)


def _roof(ctx, mesh: MeshData, lights: MeshData, hall: tuple, fy: float) -> None:
    """A gable roof overhanging the walls, snow on top and painted boards underneath, strings of Christmas lights along
    its eaves and gables, and tall brick chimneys with smoke."""
    g = ctx.world.track.size / 1.6
    x0, z0, x1, z1 = hall
    zm = (z0 + z1) / 2
    top = fy + WALL_H * g
    over = 2.5 * g
    slope = RISE * g / (zm - z0)
    ridge = top + RISE * g
    xa, xb = x0 - over, x1 + over
    for z, sign in ((z0, -1.0), (z1, 1.0)):
        eave = np.array([0.0, top - slope * over, z + sign * over])
        crest = np.array([0.0, ridge, zm])
        for dy, slot, up in ((0.5 * g, 1, True), (0.0, 2, False)):
            a = np.array([xa, eave[1] + dy, eave[2]])
            b = np.array([xa, crest[1] + dy, crest[2]])
            c = np.array([xb, crest[1] + dy, crest[2]])
            d = np.array([xb, eave[1] + dy, eave[2]])
            span = float(np.linalg.norm(b - a)) / (6.0 * g)
            quad = [a, b, c, d]
            uvs = [(0, 0), (0, span), ((xb - xa) / (6.0 * g), span), ((xb - xa) / (6.0 * g), 0)]
            n = np.cross(b - a, c - a)
            if (n[1] > 0) != up:
                quad, uvs = quad[::-1], uvs[::-1]
            mesh.flat_quad(slot, quad, uvs)
            if not up:
                # The underside is seen from both sides, so it closes the roof from inside whichever way a renderer culls.
                mesh.flat_quad(slot, quad[::-1], uvs[::-1])
        # The roof's edge along the eave.
        mesh.box(5, np.array([(xa + xb) / 2, eave[1] + 0.25 * g, eave[2]]), np.array([(xb - xa) / 2, 0, 0]), UP * 0.25 * g,
                 np.array([0, 0, 0.1 * g]), uv_scale=3.2 * g)
        hang = [np.array([x, eave[1] - 0.1 * g, eave[2] + sign * 0.15 * g]) for x in np.linspace(xa + 0.5, xb - 0.5, 23)]
        for p, q in zip(hang[:-1], hang[1:]):
            string_lights(lights, 0, 1, p, q, 0.9 * g, 1.6 * g)
    for x, out in ((xa, -1.0), (xb, 1.0)):
        for z_end in (z0 - over, z1 + over):
            low = np.array([x + out * 0.15 * g, top - slope * over - 0.1 * g, z_end])
            high = np.array([x + out * 0.15 * g, ridge - 0.1 * g, zm])
            for k in range(4):
                string_lights(lights, 0, 1, low + (high - low) * k / 4, low + (high - low) * (k + 1) / 4, 0.6 * g, 1.6 * g)
    smoke = ctx.layout.setdefault("fx", [])
    for k, x in enumerate((x0 + 50 * g, x0 + 105 * g, x1 - 105 * g, x1 - 50 * g)):
        z = zm + (-1 if k % 2 else 1) * 22.0 * g
        roof_y = ridge - slope * abs(z - zm)
        height = RISE * g + 12.0 * g
        mesh.box(0, np.array([x, roof_y + height / 2 - 1.0, z]), np.array([2.6 * g, 0, 0]), UP * (height / 2 + 1.0),
                 np.array([0, 0, 2.6 * g]), uv_scale=BRICK_TILE * g)
        for band in (0.55, 0.85):
            mesh.box(5, np.array([x, roof_y + height * band, z]), np.array([2.9 * g, 0, 0]), UP * 0.35 * g,
                     np.array([0, 0, 2.9 * g]), uv_scale=g)
        mesh.box(0, np.array([x, roof_y + height + 0.3 * g, z]), np.array([3.2 * g, 0, 0]), UP * 0.4 * g,
                 np.array([0, 0, 3.2 * g]), uv_scale=BRICK_TILE * g)
        # Leave particle headroom for snow bursts and all 6 karts kicking up powder.
        if k == 0:
            smoke.append({"prefab": "VFX_Smoke", "pos": [x, roof_y + height + 1.5 * g, z], "scale": 3.0})


def _strut(mesh: MeshData, slot: int, a, b, w: float) -> None:
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / 2
    d = along / np.linalg.norm(along)
    side = np.cross(d, UP if abs(d[1]) < 0.9 else np.array([1.0, 0, 0]))
    side /= np.linalg.norm(side)
    other = np.cross(side, d)
    mesh.box(slot, (a + b) / 2, along, side * w / 2, other * w / 2, uv_scale=1.5)


def _trusses(ctx, frame: MeshData, lamps: MeshData, hall: tuple, fy: float, belt_z: float) -> None:
    """Steel roof trusses across the hall with lamps hanging over the aisle, the belt and the workshop, and
    candy-cane pillars under them wherever they stand clear of the roads."""
    world = ctx.world
    g = world.track.size / 1.6
    x0, z0, x1, z1 = hall
    zm = (z0 + z1) / 2
    tie = fy + (WALL_H - 2.0) * g
    ridge = fy + (WALL_H + RISE) * g
    main = world.main.spline
    for k, x in enumerate(np.arange(x0 + TRUSS_STEP * g / 2, x1, TRUSS_STEP * g)):
        frame.box(0, np.array([x, tie, zm]), np.array([0.5 * g, 0, 0]), UP * 0.5 * g, np.array([0, 0, (z1 - z0) / 2]), uv_scale=1.5 * g)
        for z in (z0, z1):
            # Butt the rafters against opposite sides of the king post at the ridge.
            end = zm + np.sign(z - zm) * 0.25 * g
            _strut(frame, 0, (x, tie + 0.4 * g, z), (x, ridge - 1.0 * g, end), 0.9 * g)
            _strut(frame, 0, (x, tie, (z + zm) / 2), (x, tie + (ridge - tie) * 0.5 - 0.5 * g, (z + zm) / 2), 0.6 * g)
        _strut(frame, 0, (x, tie, zm), (x, ridge - 1.0 * g, zm), 0.7 * g)
        aisle = _aisle_z(main, x, z0, z1)
        for z in (aisle, belt_z, z0 + 18.0 * g):
            lamp(lamps, 0, 1, 2, np.array([x, tie - 0.5 * g, z]), tie - 0.5 * g - (fy + LAMP_Y * g), 1.6 * g)
        mid = x + TRUSS_STEP * g / 2
        if mid < x1 - 5.0 * g:
            z = _aisle_z(main, mid, z0, z1)
            roof = ridge - RISE * g * abs(z - zm) / (zm - z0) - 0.2 * g
            lamp(lamps, 0, 1, 2, np.array([mid, roof, z]), roof - (fy + LAMP_Y * g), 1.6 * g)
        candidates = [z1 - 5.0 * g, z0 + 6.0 * g, (belt_z + aisle) / 2]
        for z in candidates:
            foot = np.array([x, fy - 0.3, z])
            if world.clearance(np.array([[x, z]]))[0] > 2.2 * g:
                pillar(frame, 1, foot, tie - fy + 0.3, 1.1 * g)
                ctx.props.occupied.append((x, z, 2.0 * g))


def _aisle_z(main, x: float, z0: float, z1: float) -> float:
    """z of the main road's centre line where it crosses x inside the hall."""
    ds = np.arange(0.0, main.length, 0.5)
    p = main.point(ds)
    inside = (p[:, 2] > z0) & (p[:, 2] < z1) & (np.abs(p[:, 0] - x) < 0.5)
    return float(p[inside, 2].mean())


def _side_conveyor(ctx, mesh: MeshData, movers: list, hall: tuple, fy: float) -> None:
    """A small conveyor along the north wall from one wrapping machine to the other, carrying wrapped presents and toys
    at the drivable belt's speed (12 m a second at the layout's scale)."""
    world = ctx.world
    g = world.track.size / 1.6
    x0, z0, x1, z1 = hall
    zc = z1 - 4.0 * g
    xa, xb = x0 + 20.0 * g, x1 - 20.0 * g
    top = fy + 2.2 * g
    mesh.box(0, np.array([(xa + xb) / 2, (fy + top) / 2 - 0.1, zc]), np.array([(xb - xa) / 2, 0, 0]), UP * ((top - fy) / 2 - 0.1),
             np.array([0, 0, 2.3 * g]), uv_scale=2.0 * g)
    tile = BELT_TILE * world.track.size
    a, b = np.array([xa, top + 0.02, zc - 2.0 * g]), np.array([xa, top + 0.02, zc + 2.0 * g])
    c, d = np.array([xb, top + 0.02, zc + 2.0 * g]), np.array([xb, top + 0.02, zc - 2.0 * g])
    quad, uvs = [a, b, c, d], [(1, xa / tile), (0, xa / tile), (0, xb / tile), (1, xb / tile)]
    if np.cross(b - a, c - a)[1] < 0:
        quad, uvs = quad[::-1], uvs[::-1]
    mesh.flat_quad(2, quad, uvs)
    for x in (xa - 6.0 * g, xb + 6.0 * g):
        mesh.box(0, np.array([x, fy + 4.4 * g, zc]), np.array([7.0 * g, 0, 0]), UP * 4.6 * g, np.array([0, 0, 3.6 * g]), uv_scale=2.0 * g)
        mesh.box(1, np.array([x, fy + 4.5 * g, zc]), np.array([7.1 * g, 0, 0]), UP * 1.2 * g, np.array([0, 0, 3.7 * g]), uv_scale=3.0 * g)
        mesh.box(5, np.array([x, fy + 9.6 * g, zc]), np.array([7.3 * g, 0, 0]), UP * 0.6 * g, np.array([0, 0, 3.9 * g]), uv_scale=2.0 * g)
    speed = PUSH * 2.0  # the layout's metres a second, twice the game's
    start, end = xa - 2.0 * g, xb + 2.0 * g
    period = (end - start) / speed
    count = 10
    rng = ctx.rng
    m = world.track.mat
    for k in range(count):
        phase = period * k / count
        kind = k % 5
        y = top
        if kind in (1, 3):
            entry = {"name": f"Toy{k}", "prefab": ("np_teddy", "np_horse")[kind // 2]}
        else:
            name = f"Gift{k}"
            gift = MeshData(name, [m("Wrap"), m("Brass")])
            w, h, dd = (float(rng.uniform(1.4, 2.4)) * g for _ in range(3))
            gift.box(0, np.array([0, h / 2, 0]), np.array([w / 2, 0, 0]), UP * h / 2, np.array([0, 0, dd / 2]), uv_scale=2.0 * g)
            gift.box(1, np.array([0, h / 2, 0]), np.array([w / 2 + 0.03, 0, 0]), UP * (h / 2 + 0.03), np.array([0, 0, 0.18 * g]), uv_scale=g)
            gift.box(1, np.array([0, h / 2, 0]), np.array([0.18 * g, 0, 0]), UP * (h / 2 + 0.06), np.array([0, 0, dd / 2 + 0.03]), uv_scale=g)
            gift.box(1, np.array([0, h + 0.25 * g, 0]), np.array([0.5 * g, 0, 0]), UP * 0.25 * g, np.array([0, 0, 0.5 * g]), uv_scale=g)
            movers.append(gift)
            entry = {"name": name, "model": f"{world.track.prefix.lower()}_movers", "object": name}
        rot = [0.0, 0.70710678, 0.0, 0.70710678]
        x_at = start + phase * speed
        wrap = period - phase
        keys = [[0.0, x_at, y, zc, *rot]]
        if 0.0 < wrap < period:
            keys += [[wrap - 1e-3, end, y, zc, *rot], [wrap, start, y, zc, *rot]]
        keys.append([period, x_at if phase > 0 else end, y, zc, *rot])
        entry.update({"period": period, "keys": keys, "hazard": None, "aiAvoids": False})
        if "prefab" in entry:
            entry["scale"] = 0.9 * world.track.size
        ctx.layout.setdefault("movers", []).append(entry)


def stomp_height(t: float, phase: float) -> float:
    """Height of a press head's bottom over the belt at race time t: raised, slamming down, held on the belt, rising."""
    u = (t - phase) % PERIOD
    keys = ((0.0, UP_AT), (1.4, UP_AT), (1.65, DOWN_AT), (2.3, DOWN_AT), (PERIOD, UP_AT))
    for (ta, ya), (tb, yb) in zip(keys[:-1], keys[1:]):
        if ta <= u <= tb:
            return ya + (yb - ya) * (u - ta) / (tb - ta)
    return UP_AT


def _stompers(ctx, mesh: MeshData, movers: list, hall: tuple, fy: float, belt_z: float) -> None:
    """Gift-wrapping presses over the belt, each hanging from a gantry and covering two fifths of the belt, on
    alternate sides, so a lane stays free beside each when it is down. They stamp in a wave down the belt."""
    world = ctx.world
    g = world.track.size / 1.6
    belt = world.road("Belt")
    half = float(belt.half_at(0.0))
    post = float(belt.barrier_at(0.0)) + 1.8 * g
    m = world.track.mat
    head_x, head_y, head_z = (v * g for v in HEAD)
    rod = ROD * g
    for k, x in enumerate(STOMPERS):
        y0 = float(belt.spline.point(belt.spline.nearest(np.array([[x, belt_z]]))[0][0])[1])
        offset = (half - head_x / 2) * (1.0 if k % 2 else -1.0)
        zc = belt_z + offset
        for side in (-1.0, 1.0):
            foot = np.array([x, y0 - 0.5, belt_z + side * post])
            mesh.box(0, foot + UP * 9.0 * g, np.array([0.9 * g, 0, 0]), UP * 9.0 * g, np.array([0, 0, 0.9 * g]), uv_scale=2.0 * g)
            mesh.box(5, foot + UP * 3.1 * g, np.array([1.0 * g, 0, 0]), UP * 2.9 * g, np.array([0, 0, 1.0 * g]), uv_scale=2.0 * g)
        mesh.box(0, np.array([x, y0 + 16.0 * g, belt_z]), np.array([1.1 * g, 0, 0]), UP * 0.6 * g, np.array([0, 0, post + 1.1 * g]),
                 uv_scale=2.0 * g)
        housing_lo, housing_hi = y0 + (UP_AT + HEAD[1] + 0.2) * g, y0 + 18.0 * g
        mesh.box(1, np.array([x, (housing_lo + housing_hi) / 2, zc]), np.array([head_z / 2 + 0.6 * g, 0, 0]),
                 UP * (housing_hi - housing_lo) / 2, np.array([0, 0, head_x / 2 + 0.6 * g]), uv_scale=3.0 * g)
        mesh.box(0, np.array([x, housing_lo + 0.2 * g, zc]), np.array([head_z / 2 + 0.8 * g, 0, 0]), UP * 0.3 * g,
                 np.array([0, 0, head_x / 2 + 0.8 * g]), uv_scale=2.0 * g)
        name = f"Stomper{k}"
        head = MeshData(name, [m("Wrap"), m("Iron"), m("Brass")])
        head.box(0, UP * (head_y / 2 + 0.4 * g), np.array([head_x / 2, 0, 0]), UP * (head_y / 2 - 0.4 * g), np.array([0, 0, head_z / 2]),
                 uv_scale=3.0 * g)
        head.box(1, UP * 0.2 * g, np.array([head_x / 2 + 0.2 * g, 0, 0]), UP * 0.2 * g, np.array([0, 0, head_z / 2 + 0.2 * g]),
                 uv_scale=2.0 * g)
        for axis in (np.array([head_x / 2 + 0.05, 0, 0]), np.array([0, 0, head_z / 2 + 0.05])):
            other = np.array([0, 0, 0.5 * g]) if axis[0] else np.array([0.5 * g, 0, 0])
            inset = 0.35 if axis[0] else 0.3
            head.box(2, UP * (head_y / 2 + 0.4 * g), axis, UP * (head_y / 2 - inset * g), other, uv_scale=g)
        head.box(1, UP * (head_y + rod / 2), np.array([0.7 * g, 0, 0]), UP * rod / 2, np.array([0, 0, 0.7 * g]), uv_scale=2.0 * g)
        movers.append(head)
        phase = k * WAVE
        times = sorted({0.0, FLIGHT_PERIOD, *(round((t + phase + i * PERIOD) % FLIGHT_PERIOD, 6)
                                               for i in range(STAMPS_PER_FLIGHT) for t in (0.0, 1.4, 1.65, 2.3))})
        # Turned so the head's local x runs across the belt (the computer drivers' dodge reads its width there).
        rot = [0.0, 0.70710678, 0.0, 0.70710678]
        keys = [[t, x, y0 + stomp_height(t, phase) * g, zc, *rot] for t in times]
        ctx.layout.setdefault("movers", []).append(
            {"name": name, "model": f"{world.track.prefix.lower()}_movers", "object": name, "period": FLIGHT_PERIOD, "keys": keys,
             "hazard": "Stomp", "aiAvoids": True, "collider": [head_x + 0.4 * g, head_y + rod, head_z + 0.4 * g],
             "sound": "np_stomp.ogg", "soundVolume": 0.85, "soundRange": [5.0, 40.0]})
        ctx.props.occupied.append((x, zc, 2.0 * g))


def _gears(ctx, movers: list, hall: tuple, fy: float) -> None:
    """Pairs of giant brass gears turning against each other on the inside of the long walls."""
    world = ctx.world
    g = world.track.size / 1.6
    x0, z0, x1, z1 = hall
    m = world.track.mat
    pairs = ((x0 + 40.0 * g, z0, 7.0, 4.6, 12.0), (x1 - 70.0 * g, z0, 8.0, 5.0, 14.0), (x0 + 160.0 * g, z1, 6.0, 4.0, 10.0))
    for k, (x, wall, r1, r2, p1) in enumerate(pairs):
        face = 1.0 if wall == z0 else -1.0
        z = wall + face * 1.8 * g
        centres = ((x, fy + 10.5 * g, r1, p1, 1.0), (x + (r1 + r2 * 0.92) * g, fy + 10.5 * g - 2.5 * g, r2, p1 * r2 / r1, -1.0))
        for j, (cx, cy, r, period, turn) in enumerate(centres):
            name = f"Gear{k}{j}"
            mesh = MeshData(name, [m("Brass"), m("Iron")])
            gear(mesh, 0, 1, r * g, 1.2 * g, int(10 + r * 2), np.array([0.0, 0.0, 1.0]))
            movers.append(mesh)
            keys = []
            for step in range(9):
                a = turn * step * np.pi / 4
                keys.append([period * step / 8, cx, cy, z, 0.0, 0.0, float(np.sin(a / 2)), float(np.cos(a / 2))])
            ctx.layout.setdefault("movers", []).append(
                {"name": name, "model": f"{world.track.prefix.lower()}_movers", "object": name, "period": period, "keys": keys,
                 "hazard": None, "aiAvoids": False})


def _workshop(ctx, mesh: MeshData, hall: tuple, fy: float) -> None:
    """Workbenches along the south side with elves at work and toys on them, toys and presents piled beside the roads,
    and big nutcrackers guarding the doors."""
    world, p = ctx.world, ctx.props
    g = world.track.size / 1.6
    x0, z0, x1, z1 = hall
    rng = ctx.rng
    toys = ("np_teddy", "np_horse", "np_gifts", "np_nutcracker")
    for x in np.arange(x0 + 30.0 * g, x1 - 20.0 * g, 42.0 * g):
        z = z0 + 13.0 * g
        if world.clearance(np.array([[x, z]]))[0] < 8.0 * g:
            continue
        top = fy + 1.7 * g
        mesh.box(3, np.array([x, top - 0.15 * g, z]), np.array([6.0 * g, 0, 0]), UP * 0.15 * g, np.array([0, 0, 2.2 * g]), uv_scale=2.0 * g)
        for dx in (-5.4, 5.4):
            for dz in (-1.8, 1.8):
                mesh.box(3, np.array([x + dx * g, (fy + top) / 2 - 0.2, z + dz * g]), np.array([0.25 * g, 0, 0]), UP * ((top - fy) / 2),
                         np.array([0, 0, 0.25 * g]), uv_scale=g)
        p.occupied.append((x, z, 6.5 * g))
        for dx in (-3.6, 0.0, 3.6):
            toy = toys[int(rng.integers(len(toys)))]
            p.place(toy, "Workbench Toys", x + dx * g, z + p.r(-0.5, 0.5) * g, p.r(0, 360), 0.65, 0.0, force=True, y=top)
        for dx in (-4.0, 0.0, 4.0):
            for side in (-1.0, 1.0):
                if rng.random() < 0.35:
                    continue
                ex, ez = x + (dx + p.r(-0.6, 0.6)) * g, z + side * 3.4 * g
                yaw = float(np.degrees(np.arctan2(0.0, -side)))
                p.place("np_elf", "Elves", ex, ez, yaw, p.r(1.0, 1.15), 0.0, force=True)
    # Piles of presents and toys on the floor between the barriers and the walls.
    for _ in range(160):
        x, z = rng.uniform(x0 + 6.0 * g, x1 - 6.0 * g), rng.uniform(z0 + 4.0 * g, z1 - 9.0 * g)
        prop = ("np_gifts", "np_gifts", "np_teddy", "np_horse", "np_elf")[int(rng.integers(5))]
        p.place(prop, "Factory Floor", x, z, p.r(0, 360), p.r(0.9, 1.4), 1.0 * g)
    for x, face in ((x0, 1.0), (x1, -1.0)):
        for z in np.arange(z0 + 6.0 * g, z1 - 4.0 * g, 3.0 * g):
            q = np.array([[x + face * 4.0 * g, z]])
            if world.clearance(q)[0] > 1.5 * g and world.clearance(q - np.array([[face * 4.0 * g, 0]]))[0] < 6.0 * g:
                p.place("np_nutcracker", "Nutcrackers", float(q[0, 0]), z, 90.0 * face, 2.0, 0.3)
