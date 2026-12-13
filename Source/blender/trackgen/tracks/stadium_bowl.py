# myoo-ignore: comments-in-file-header
"""The stadium of the Stadium track: the running track round the pitch, the goals, the stands on their tiers packed
with crowd cards, the roof ring with its floodlights, the masts, the big screens, the players' tunnels under the
stands, the advertising boards and the concourse's promenade with its kiosks. Sizes are in the layout's metres."""
import numpy as np

from ..meshdata import MeshData
from . import stadium_plan as sd

UP = np.array([0.0, 1.0, 0.0])
PITCH_HALF = (88.0, 56.0)          # half length and half width of the pitch (the texture module draws the same)
PITCH_UV_HALF = (162.0, 92.0)      # the pitch texture spans this much round the stadium's centre
TIERS = 12
TIER_FROM, TIER_DEPTH = 20.5, 3.0  # offset of the first row and the depth of a row
PODIUM, RISE = 9.5, 2.0            # height of the first row and the rise of a row
TOP = PODIUM + TIERS * RISE        # the last row, at the back wall
ROOF_IN, ROOF_OUT = 26.0, 64.0     # offsets of the roof's inner and outer edges
ROOF_LOW, ROOF_HIGH = 41.0, 46.0   # its height at the outer and the inner edge
GOAL = (12.3, 4.1, 3.4)            # width, height and depth of a goal
TUNNEL_CLEAR = 8.4                 # clear height of the players' tunnels over the road
BOARD = 16.8                       # offset of the advertising boards round the running track


def pitch_uv(x: float, z: float) -> tuple:
    """UV of the pitch texture, one image over the whole inside of the running track."""
    return (x + PITCH_UV_HALF[0]) / (2 * PITCH_UV_HALF[0]), (z + PITCH_UV_HALF[1]) / (2 * PITCH_UV_HALF[1])


def quad(mesh: MeshData, slot: int, pts, uvs, facing, col=(1.0, 1.0, 1.0)) -> None:
    """A quad turned to face along facing."""
    a, b, c, d = (np.asarray(q, float) for q in pts)
    if np.dot(np.cross(b - a, c - a), facing) < 0:
        pts, uvs = (a, d, c, b), (uvs[0], uvs[3], uvs[2], uvs[1])
    mesh.flat_quad(slot, pts, uvs, col)


def both(mesh: MeshData, slot: int, pts, uvs, col=(1.0, 1.0, 1.0)) -> None:
    """For collision and single-sided materials only. Cutouts and rails already draw both faces."""
    mesh.flat_quad(slot, pts, uvs, col)
    mesh.flat_quad(slot, (pts[0], pts[3], pts[2], pts[1]), (uvs[0], uvs[3], uvs[2], uvs[1]), col)


class Station:
    """A cross-section of the stadium: the centre its offsets are measured from and the outward direction."""

    def __init__(self, cx: float, cz: float, nx: float, nz: float, along: float):
        self.c = np.array([cx, 0.0, cz])
        self.n = np.array([nx, 0.0, nz])
        self.along = along

    def at(self, off: float, y: float) -> np.ndarray:
        return self.c + self.n * (sd.R0 + off) + UP * y


def stations(curve_step: float = 7.5, straight_steps: int = 10) -> list:
    """Cross-sections round the stadium, clockwise from above starting at the east end, closed (the first repeated
    last). along is the distance along the running track's centre line."""
    out = []
    a = sd.A
    along = 0.0
    r = sd.R0

    def add(cx, cz, nx, nz):
        nonlocal along
        if out:
            prev = out[-1].at(0.0, 0.0)
            along += float(np.hypot(*(np.array([cx + nx * r, cz + nz * r]) - prev[[0, 2]])))
        out.append(Station(cx, cz, nx, nz, along))

    for t in np.arange(90.0, -90.0, -curve_step):
        add(a, 0.0, np.cos(np.radians(t)), np.sin(np.radians(t)))
    for x in np.linspace(a, -a, straight_steps + 1)[:-1]:
        add(x, 0.0, 0.0, -1.0)
    for t in np.arange(270.0, 90.0, -curve_step):
        add(-a, 0.0, np.cos(np.radians(t)), np.sin(np.radians(t)))
    for x in np.linspace(-a, a, straight_steps + 1)[:-1]:
        add(x, 0.0, 0.0, 1.0)
    add(a, 0.0, 0.0, 1.0)
    return out


def build(ctx) -> None:
    ctx.shade.update({"sd_camera": 0.18, "sd_kiosk": 0.3, "sd_scarfstand": 0.25})
    sts = stations()
    running_track(ctx)
    stands(ctx, sts)
    roof(ctx, sts)
    screens(ctx)
    tunnels(ctx)
    boards(ctx)
    goals(ctx)
    _camera_pits(ctx)
    promenade(ctx)
    touchline(ctx)
    ctx.layout.setdefault("sounds", []).append({"clip": "sd_crowd.ogg", "pos": [0.0, 24.0, 0.0], "volume": 0.9, "full": 55.0,
                                                "fade": 170.0})


def running_track(ctx) -> None:
    """The whole red oval round the pitch, lanes and all, lying on the ground. The main road covers the part it runs
    on, the rest shows beside it."""
    m = ctx.world.track.mat
    mesh = MeshData("RunningTrack", [m("Track"), m("TrackApron")])
    sts = stations(3.75, 20)
    half = 7.5 * ctx.world.track.size

    def at(st: Station, off: float) -> np.ndarray:
        p = st.at(off, 0.0)
        p[1] = float(ctx.terrain.surface(p[[0, 2]][None])[0]) + 0.04
        return p

    for a, b in zip(sts[:-1], sts[1:]):
        va, vb = a.along / 16.0, b.along / 16.0
        quad(mesh, 0, (at(a, -half), at(b, -half), at(b, half), at(a, half)), ((0, va), (0, vb), (1, vb), (1, va)), UP)
        for lo, hi in ((-sd.STAND_FRONT + 1.5, -half), (half, sd.STAND_FRONT)):
            pts = (at(a, lo), at(b, lo), at(b, hi), at(a, hi))
            quad(mesh, 1, pts, tuple((p[0] / 8.0, p[2] / 8.0) for p in pts), UP)
    ctx.details.append(mesh)


def _near_road(world, p: np.ndarray, extra: float) -> bool:
    """Whether p lies within the main road's barriers grown by extra, at the road's height (a tunnel's mouth)."""
    road = world.main
    d, dist = road.spline.nearest(p[[0, 2]][None])
    return bool(dist[0] < float(road.barrier_at(d)[0]) + extra and road.spline.point(d[0])[1] < 3.0)


def _crowd(seg: int, st: Station) -> int:
    """Which crowd stands on a segment: red at the west end, blue at the east, in blocks on the sides."""
    x = float(st.c[0] + st.n[0] * sd.R0)
    if abs(x) > sd.A + 10:
        return 0 if x < 0 else 1
    return (seg // 3) % 2


def stands(ctx, sts: list) -> None:
    """The bowl: the podium wall behind the advertising boards, the rows of seats rising to the back wall, crowd cards
    on every second row, the back wall's facade with the stadium's name over the concourse, and openings where the
    tunnels pass."""
    world = ctx.world
    m = world.track.mat
    mesh = MeshData("Stands", [m("Concrete"), m("Seats"), m("BowlWall")])
    crowd = MeshData("Crowd", [m("CrowdRed"), m("CrowdBlue")])
    g = sd.GROUND - 0.6
    rows = [(TIER_FROM + k * TIER_DEPTH, PODIUM + k * RISE) for k in range(TIERS + 1)]
    for seg, (a, b) in enumerate(zip(sts[:-1], sts[1:])):
        inward = -(a.n + b.n) / 2
        # The podium wall and the back wall, cut open over a tunnel's mouth.
        for off, top, slot, facing in ((sd.STAND_FRONT, PODIUM + 0.6, 0, inward), (sd.STAND_BACK, TOP + 2.0, 2, -inward)):
            parts = 6
            for k in range(parts):
                t0, t1 = k / parts, (k + 1) / parts
                pa = a.at(off, 0.0) * (1 - t0) + b.at(off, 0.0) * t0
                pb = a.at(off, 0.0) * (1 - t1) + b.at(off, 0.0) * t1
                bottom = g
                if _near_road(world, (pa + pb) / 2, 1.0):
                    bottom = sd.FLOOR + TUNNEL_CLEAR
                u0 = (a.along + (b.along - a.along) * t0) / 6.0
                u1 = (a.along + (b.along - a.along) * t1) / 6.0
                pts = (pa + UP * bottom, pa + UP * top, pb + UP * top, pb + UP * bottom)
                span = 6.0 if slot == 0 else top - g
                vb, vt = (bottom - g) / span, (top - g) / span
                quad(mesh, slot, pts, ((u0, vb), (u0, vt), (u1, vt), (u1, vb)), facing)
        # The podium's walkway and each row's tread and riser.
        walk = ((sd.STAND_FRONT, rows[0][0], PODIUM),)
        for off0, off1, h in walk:
            pts = (a.at(off0, h), a.at(off1, h), b.at(off1, h), b.at(off0, h))
            quad(mesh, 0, pts, tuple((p[0] / 6.0, p[2] / 6.0) for p in pts), UP)
        for k in range(TIERS):
            (o0, h0), (o1, h1) = rows[k], rows[k + 1]
            ua, ub = a.along / 4.0, b.along / 4.0
            quad(mesh, 1, (a.at(o0, h0), a.at(o1, h0), b.at(o1, h0), b.at(o0, h0)), ((ua, 0), (ua, 0.5), (ub, 0.5), (ub, 0)), UP)
            quad(mesh, 1, (a.at(o1, h0), a.at(o1, h1), b.at(o1, h1), b.at(o1, h0)), ((ua, 0.5), (ua, 1), (ub, 1), (ub, 0.5)), inward)
        # The back wall's parapet.
        back, last = sd.STAND_BACK, rows[-1]
        pts = (a.at(last[0], last[1]), a.at(back, last[1]), b.at(back, last[1]), b.at(last[0], last[1]))
        quad(mesh, 0, pts, tuple((p[0] / 6.0, p[2] / 6.0) for p in pts), UP)
        quad(mesh, 0, (a.at(last[0], last[1]), a.at(last[0], TOP + 2.0), b.at(last[0], TOP + 2.0), b.at(last[0], last[1])),
             ((0, 0), (0, 0.3), (1, 0.3), (1, 0)), inward)
        quad(mesh, 0, (a.at(last[0], TOP + 2.0), a.at(back, TOP + 2.0), b.at(back, TOP + 2.0), b.at(last[0], TOP + 2.0)),
             ((0, 0), (0, 0.3), (1, 0.3), (1, 0)), UP)
        # Crowd cards on every second row, standing on its tread.
        slot = _crowd(seg, a)
        for k in range(0, TIERS - 1, 2):
            off, h = rows[k][0] + 0.8, rows[k][1]
            u0, u1 = a.along / 8.2, b.along / 8.2
            shade = 0.9 + 0.1 * np.sin(seg * 1.7 + k)
            crowd.flat_quad(slot, (a.at(off, h - 0.1), a.at(off, h + 4.6), b.at(off, h + 4.6), b.at(off, h - 0.1)),
                            ((u0, 0), (u0, 1), (u1, 1), (u1, 0)), (shade, shade, shade))
    ctx.details += [mesh, crowd]
    _name_sign(ctx)


def _name_sign(ctx) -> None:
    """STADIUM in big letters on the back wall over the concourse along the north and the south straights."""
    mesh = MeshData("StadiumSign", [ctx.world.track.mat("Sign")])
    off = sd.STAND_BACK + 0.4
    for side in (1.0, -1.0):
        z = side * (sd.R0 + off)
        lo, hi = 21.0, 31.0
        x0, x1 = -54.0, 54.0
        pts = ((x0, lo, z), (x0, hi, z), (x1, hi, z), (x1, lo, z))
        uvs = ((0, 0), (0, 1), (1, 1), (1, 0)) if side < 0 else ((1, 0), (1, 1), (0, 1), (0, 0))
        quad(mesh, 0, pts, uvs, np.array([0.0, 0.0, side]))
    ctx.details.append(mesh)


def roof(ctx, sts: list) -> None:
    """The roof ring over the back of the stands on columns from the back wall, a row of floodlights under its inner
    edge, and 4 floodlight masts rising through it."""
    m = ctx.world.track.mat
    mesh = MeshData("Roof", [m("Roof"), m("Steel")])
    lamps = MeshData("Floodlights", [m("FloodLamp"), m("Steel")])
    for k, (a, b) in enumerate(zip(sts[:-1], sts[1:])):
        inward = -(a.n + b.n) / 2
        ia, ib = a.at(ROOF_IN, ROOF_HIGH), b.at(ROOF_IN, ROOF_HIGH)
        oa, ob = a.at(ROOF_OUT, ROOF_LOW), b.at(ROOF_OUT, ROOF_LOW)
        u0, u1 = a.along / 10.0, b.along / 10.0
        span = (ROOF_OUT - ROOF_IN) / 10.0
        quad(mesh, 0, (ia, oa, ob, ib), ((u0, 0), (u0, span), (u1, span), (u1, 0)), UP)
        quad(mesh, 0, (ia - UP * 1.2, oa - UP * 1.2, ob - UP * 1.2, ib - UP * 1.2), ((u0, 0), (u0, span), (u1, span), (u1, 0)), -UP)
        quad(mesh, 0, (ia - UP * 1.2, ia, ib, ib - UP * 1.2), ((u0, 0), (u0, 0.1), (u1, 0.1), (u1, 0)), inward)
        quad(mesh, 0, (oa - UP * 1.2, oa, ob, ob - UP * 1.2), ((u0, 0), (u0, 0.1), (u1, 0.1), (u1, 0)), -inward)
        # Lamp banks under the inner edge, facing the pitch and down.
        mid = (a.at(ROOF_IN + 1.0, ROOF_HIGH - 1.6) + b.at(ROOF_IN + 1.0, ROOF_HIGH - 1.6)) / 2
        along = b.at(0, 0) - a.at(0, 0)
        along /= max(np.linalg.norm(along), 1e-6)
        for t in (-0.25, 0.25):
            c = mid + along * t * np.linalg.norm(b.at(ROOF_IN, 0) - a.at(ROOF_IN, 0))
            face = inward * 0.8 - UP * 0.6
            face /= np.linalg.norm(face)
            right = along * 1.8
            up = np.cross(right / 1.8, face) * 0.9
            if up[1] < 0:
                up = -up
            quad(lamps, 0, (c - right - up, c - right + up, c + right + up, c + right - up), ((0, 0), (0, 1), (1, 1), (1, 0)), face)
            lamps.box(1, c - face * 0.4, right * 1.05, up * 1.05, face * 0.35, uv_scale=2.0)
        if k % 2 == 0:
            base = a.at(sd.STAND_BACK - 1.0, TOP + 2.0)
            top = a.at(sd.STAND_BACK - 1.0, ROOF_LOW + (ROOF_HIGH - ROOF_LOW) * (ROOF_OUT - sd.STAND_BACK + 1.0) / (ROOF_OUT - ROOF_IN) - 1.2)
            mesh.box(1, (base + top) / 2, a.n * 0.6, UP * (top[1] - base[1]) / 2, np.cross(UP, a.n) * 0.6, uv_scale=2.0)
    for angle in (38.0, 142.0, 218.0, 322.0):
        x, z = sd.oval(angle, 44.0)
        foot = np.array([x, PODIUM + 10.0, z])
        head = np.array([x, 74.0, z])
        toward = -np.array([x - np.sign(x) * sd.A, 0.0, z])
        toward /= np.linalg.norm(toward)
        side = np.cross(UP, toward)
        mesh.box(1, (foot + head) / 2, toward * 1.1, UP * (head[1] - foot[1]) / 2, side * 1.1, uv_scale=2.0)
        face = toward * 0.85 - UP * 0.5
        face /= np.linalg.norm(face)
        up = np.cross(side, face)
        if up[1] < 0:
            up = -up
        c = head + toward * 1.6 + UP * 2.0
        quad(lamps, 0, (c - side * 8 - up * 4, c - side * 8 + up * 4, c + side * 8 + up * 4, c + side * 8 - up * 4),
             ((0, 0), (0, 2), (4, 2), (4, 0)), face)
        lamps.box(1, c - face * 0.6, side * 8.3, up * 4.3, face * 0.5, uv_scale=3.0)
    ctx.details += [mesh, lamps]


def screens(ctx) -> None:
    """The 2 big screens hanging from the roof at the ends of the stadium, facing the pitch."""
    m = ctx.world.track.mat
    mesh = MeshData("Screens", [m("Scoreboard"), m("Steel")])
    for angle in (0.0, 180.0):
        x, z = sd.oval(angle, ROOF_IN + 4.0)
        toward = np.array([-np.sign(x), 0.0, 0.0])
        side = np.cross(UP, toward)
        c = np.array([x, 33.0, z])
        half_w, half_h = 17.0, 6.5
        quad(mesh, 0, (c - side * half_w - UP * half_h, c - side * half_w + UP * half_h, c + side * half_w + UP * half_h,
                       c + side * half_w - UP * half_h), ((1, 0), (1, 1), (0, 1), (0, 0)), toward)
        mesh.box(1, c - toward * 1.0, side * (half_w + 0.6), UP * (half_h + 0.6), toward * 0.9, uv_scale=3.0)
        for s in (-1.0, 1.0):
            hang = c + side * s * (half_w - 3.0)
            top = ROOF_HIGH - 1.5
            mesh.box(1, np.array([hang[0], (c[1] + half_h + top) / 2, hang[2]]) - toward * 1.0, side * 0.25,
                     UP * (top - c[1] - half_h) / 2, toward * 0.25, uv_scale=2.0)
    ctx.details.append(mesh)


def tunnels(ctx) -> None:
    """The players' tunnels under the stands: walls beyond the barriers, a ceiling with a row of lamps, from a little
    outside the back wall to a little inside the podium wall."""
    world = ctx.world
    road = world.main
    s = road.spline
    m = world.track.mat
    mesh = MeshData("Tunnels", [m("TunnelWall"), m("Concrete"), m("TunnelLamp")])
    for a, b, zone in road.zones:
        if zone != "tunnel":
            continue
        ds = np.arange(a - 6.0, b + 4.0, 2.0)
        frames = [(s.point(d), s.right(d), float(road.barrier_at(d)) + 0.9) for d in ds]
        for d, (ca, ra, wa), (cb, rb, wb) in zip(ds, frames[:-1], frames[1:]):
            u0, u1 = d / 6.0, (d + 2.0) / 6.0
            top_a, top_b = ca[1] + TUNNEL_CLEAR, cb[1] + TUNNEL_CLEAR
            for side in (-1.0, 1.0):
                pa, pb = ca + ra * side * wa, cb + rb * side * wb
                quad(mesh, 0, (np.array([pa[0], ca[1] - 1.0, pa[2]]), np.array([pa[0], top_a, pa[2]]),
                               np.array([pb[0], top_b, pb[2]]), np.array([pb[0], cb[1] - 1.0, pb[2]])),
                     ((u0, 0), (u0, 1.4), (u1, 1.4), (u1, 0)), -ra * side)
            la, lb = ca - ra * wa, cb - rb * wb
            qa, qb = ca + ra * wa, cb + rb * wb
            ceil = [np.array([p[0], t, p[2]]) for p, t in ((la, top_a), (lb, top_b), (qb, top_b), (qa, top_a))]
            span = 2 * wa / 6.0
            quad(mesh, 1, ceil, ((u0, 0), (u1, 0), (u1, span), (u0, span)), -UP)
            quad(mesh, 1, [q + UP * 0.6 for q in ceil], ((u0, 0), (u1, 0), (u1, span), (u0, span)), UP)
            bay = int(round((d - a) / 2.0))
            if bay % 4:
                continue
            f = s.tangent(d)
            bank = ca + UP * (TUNNEL_CLEAR - 0.15)
            for lat in (-0.45, 0.45):
                mesh.box(2, bank + ra * wa * lat, f * 1.6, UP * 0.15, ra * 0.5, uv_scale=1.0)
            # Alternate active banks so the dark bays break up the warm light before the pitch.
            if bay % 8 == 0 and a < d < b:
                light = bank + ra * wa * (0.45 if bay % 16 == 0 else -0.45)
                ctx.layout.setdefault("bakedLights", []).append({
                    "pos": (light - UP * 0.8).tolist(), "color": [1.0, 0.53, 0.24], "intensity": 4.5, "range": 9,
                })
    ctx.details.append(mesh)


def boards(ctx) -> None:
    """Advertising boards round the running track in front of the podium wall, left out at the tunnels' mouths."""
    world = ctx.world
    m = world.track.mat
    mesh = MeshData("AdBoards", [m("AdBoard"), m("Steel")])
    sts = stations(3.75, 20)
    for a, b in zip(sts[:-1], sts[1:]):
        pa, pb = a.at(BOARD, sd.GROUND), b.at(BOARD, sd.GROUND)
        if _near_road(world, pa, 0.8) or _near_road(world, pb, 0.8):
            continue
        u0, u1 = a.along / 12.0, b.along / 12.0
        inward = -(a.n + b.n) / 2
        quad(mesh, 0, (pa + UP * 0.2, pa + UP * 1.6, pb + UP * 1.6, pb + UP * 0.2), ((u0, 0), (u0, 1), (u1, 1), (u1, 0)), inward)
        back = (a.n + b.n) / 2 * 0.5
        quad(mesh, 1, (pa + back, pa + back + UP * 1.6, pb + back + UP * 1.6, pb + back), ((0, 0), (0, 0.3), (1, 0.3), (1, 0)), -inward)
        quad(mesh, 1, (pa + UP * 1.6, pa + back + UP * 1.6, pb + back + UP * 1.6, pb + UP * 1.6), ((0, 0), (0, 0.1), (1, 0.1), (1, 0)), UP)
    ctx.details.append(mesh)


def goals(ctx) -> None:
    """A goal at each end of the pitch, posts and crossbar with a net, its frame a wall for the karts, and a flag at
    each corner."""
    m = ctx.world.track.mat
    mesh = MeshData("Goals", [m("GoalPost"), m("Net"), m("Flag")])
    wall = MeshData("COL_Goals", ["COL"])
    w, h, depth = GOAL
    y = sd.GROUND
    post = 0.22
    for sign in (-1.0, 1.0):
        x = sign * PITCH_HALF[0]
        back = x + sign * depth
        for z in (-w / 2, w / 2):
            mesh.box(0, (x + sign * post, y + h / 2, z), (post, 0, 0), (0, h / 2, 0), (0, 0, post), uv_scale=1.0)
        mesh.box(0, (x + sign * post, y + h, 0.0), (post, 0, 0), (0, post, 0), (0, 0, w / 2 + post), uv_scale=1.0)
        net = ((x, y + h, -w / 2), (back, y + h * 0.7, -w / 2), (back, y + h * 0.7, w / 2), (x, y + h, w / 2))
        mesh.flat_quad(1, net, ((0, 0), (0, 2), (6, 2), (6, 0)))
        mesh.flat_quad(1, ((back, y, -w / 2), (back, y + h * 0.7, -w / 2), (back, y + h * 0.7, w / 2), (back, y, w / 2)),
             ((0, 0), (0, 2), (6, 2), (6, 0)))
        for z in (-w / 2, w / 2):
            mesh.flat_quad(1, ((x, y, z), (x, y + h, z), (back, y + h * 0.7, z), (back, y, z)), ((0, 0), (0, 2), (2, 2), (2, 0)))
            both(wall, 0, ((x, y - 0.5, z), (x, y + h, z), (back, y + h, z), (back, y - 0.5, z)), ((0, 0),) * 4)
        both(wall, 0, ((back, y - 0.5, -w / 2), (back, y + h, -w / 2), (back, y + h, w / 2), (back, y - 0.5, w / 2)), ((0, 0),) * 4)
        for zs in (-1.0, 1.0):
            fx, fz = x, zs * PITCH_HALF[1]
            mesh.box(0, (fx, y + 1.4, fz), (0.08, 0, 0), (0, 1.4, 0), (0, 0, 0.08), uv_scale=1.0)
            mesh.flat_quad(2, ((fx, y + 2.0, fz), (fx, y + 2.8, fz), (fx - sign * 1.2, y + 2.7, fz), (fx - sign * 1.2, y + 1.9, fz)),
                 ((0, 0), (0, 0.25), (0.25, 0.25), (0.25, 0)))
    ctx.details.append(mesh)
    ctx.walls.append(wall)


def _camera_pits(ctx) -> None:
    """TV platforms along the south touchline and behind the west goal. The grass run starts past each camera."""
    m = ctx.world.track.mat
    mesh = MeshData("CameraPits", [m("Steel"), m("AdBoard"), m("Banners")])
    walls = MeshData("COL_CameraPits", ["COL"])
    for x, z, along, half in ((8, -59, (1, 0, 0), 10), (-114, 2, (0.96, 0, -0.28), 7.5)):
        f = np.array(along, float)
        r = np.cross(UP, f)
        foot = np.array([x, sd.GROUND, z])
        for part in (mesh, walls):
            part.box(0, foot + UP * 1.9, f * half, UP * 2.1, r * 1.4, uv_scale=3)
        for side in (-1, 1):
            face = foot + r * side * 1.41
            quad(mesh, 1, (face - f * half, face - f * half + UP * 3, face + f * half + UP * 3, face + f * half),
                 ((0, 0), (0, 1), (2, 1), (2, 0)), r * side)
            mesh.box(2, face + UP * 3.55, f * half, UP * 0.5, r * 0.08, uv_scale=4)
        ctx.props.place("sd_camera", "TV Cameras", x, z, float(np.degrees(np.arctan2(-x, -z))),
                        1.15, force=True, y=sd.GROUND + 4)
    ctx.details.append(mesh)
    ctx.walls.append(walls)


def touchline(ctx) -> None:
    """TV cameras along the north touchline and behind the east goal, the trophy on its plinth by the halfway line."""
    p = ctx.props
    y = sd.GROUND
    z = PITCH_HALF[1] + 2.4
    for x in (-50.0, 0.0, 50.0):
        p.place("sd_camera", "TV Cameras", x, z, 180.0, 1.0, 0.0, force=True, y=y)
    for zc in (-26.0, 26.0):
        p.place("sd_camera", "TV Cameras", PITCH_HALF[0] + 8.0, zc, -90.0, 1.0, 0.0, force=True, y=y)


def promenade(ctx) -> None:
    """A walkway on the outer side of the concourse from the landing round the north-east, at the deck's height on
    columns, with a railing along its edge, flags along the railing and kiosks and scarf stands on it."""
    world = ctx.world
    road = world.main
    s = road.spline
    g = world.track.size
    m = world.track.mat
    mesh = MeshData("Promenade", [m("Concrete"), m("Rail"), m("Flag"), m("Steel")])
    spans = [(a, b) for a, b, zone in road.zones if zone == "concourse"]
    width = 11.0
    p = ctx.props
    for a, b in spans:
        a += 14.0
        ds = np.arange(a, b, 3.0)
        for k, (d0, d1) in enumerate(zip(ds[:-1], ds[1:])):
            c0, c1 = s.point(d0), s.point(d1)
            r0, r1 = s.right(d0), s.right(d1)
            w0, w1 = float(road.barrier_at(d0)) + 0.25 * g, float(road.barrier_at(d1)) + 0.25 * g
            y0, y1 = c0[1] - 0.04, c1[1] - 0.04
            i0, i1 = c0 - r0 * w0, c1 - r1 * w1
            o0, o1 = c0 - r0 * (w0 + width), c1 - r1 * (w1 + width)
            for q in (i0, i1, o0, o1):
                q[1] = 0.0
            pts = [i0 + UP * y0, o0 + UP * y0, o1 + UP * y1, i1 + UP * y1]
            quad(mesh, 0, pts, tuple((q[0] / 6.0, q[2] / 6.0) for q in pts), UP)
            low = [q - UP * 1.2 for q in pts]
            quad(mesh, 0, low, tuple((q[0] / 6.0, q[2] / 6.0) for q in low), -UP)
            quad(mesh, 0, (o0 + UP * (y0 - 1.2), o0 + UP * y0, o1 + UP * y1, o1 + UP * (y1 - 1.2)), ((0, 0), (0, 0.2), (0.5, 0.2), (0.5, 0)), -r0)
            if k == 0:
                quad(mesh, 0, (low[0], pts[0], pts[1], low[1]), ((0, 0), (0, 0.2), (2, 0.2), (2, 0)), -s.tangent(d0))
            if k == len(ds) - 2:
                quad(mesh, 0, (low[3], pts[3], pts[2], low[2]), ((0, 0), (0, 0.2), (2, 0.2), (2, 0)), s.tangent(d1))
            # A top rail and a lower one along the edge.
            for hgt in (0.55, 1.1):
                mesh.flat_quad(1, (o0 + UP * (y0 + hgt), o0 + UP * (y0 + hgt + 0.12), o1 + UP * (y1 + hgt + 0.12), o1 + UP * (y1 + hgt)),
                     ((0, 0), (0, 0.1), (2, 0.1), (2, 0)))
            if k % 4 == 0:
                mesh.box(3, o0 + UP * (y0 + 0.6), r0 * 0.06, UP * 0.6, s.tangent(d0) * 0.06, uv_scale=1.0)
            if k % 6 == 0:
                foot = o0 + r0 * 0.4
                mesh.box(3, foot + UP * (y0 / 2), r0 * 0.5, UP * (y0 / 2), s.tangent(d0) * 0.5, uv_scale=2.0)
                # A flag on a pole over the railing, in red or blue.
                pole = foot + r0 * 0.2
                mesh.box(3, pole + UP * (y0 + 4.5), r0 * 0.07, UP * 4.5, s.tangent(d0) * 0.07, uv_scale=1.0)
                f = s.tangent(d0)
                u = 0.0 if (k // 6) % 2 else 0.5
                mesh.flat_quad(2, (pole + UP * (y0 + 6.0), pole + UP * (y0 + 8.8), pole + f * 4.2 + UP * (y0 + 8.7), pole + f * 4.2 + UP * (y0 + 6.1)),
                     ((u, 0.5), (u, 1.0), (u + 0.5, 1.0), (u + 0.5, 0.5)))
        props = ("sd_kiosk", "sd_scarfstand", "sd_kiosk", "sd_scarfstand", "sd_kiosk")
        for k, d in enumerate(np.arange(a + 30.0, b - 20.0, 46.0)):
            c, r = s.point(d), s.right(d)
            q = c - r * (float(road.barrier_at(d)) + 0.25 * g + 4.0)
            toward = np.degrees(np.arctan2(r[0], r[2]))
            p.place(props[k % len(props)], "Concourse", float(q[0]), float(q[2]), float(toward), 1.0, 0.0, force=True,
                    y=float(c[1] - 0.04))
    ctx.details.append(mesh)
