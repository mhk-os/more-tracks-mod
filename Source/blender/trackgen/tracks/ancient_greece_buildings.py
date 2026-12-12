# myoo-ignore: comments-in-file-header
"""The procedural architecture of Ancient Greece: columns of the three orders and caryatids, temples with their
entablature, pediments and tiled roofs, the Stoa of Attalos over the road, the Propylaea, the Erechtheion, the Odeon's
stage building and seating, the Panathenaic Stadium's marble tiers, the giant columns of the Temple of Olympian Zeus,
Hadrian's Arch, the broken city wall and the lantern posts.

Every builder takes sizes in the layout's design metres (already times Track.size where they follow the karts) and
adds triangles to MeshData in Unity's frame. Foundations reach below the ground they stand on, so nothing floats on a
slope.
"""

import numpy as np

from ..meshdata import MeshData

UP = np.array([0.0, 1.0, 0.0])


class Basis:
    """A horizontal frame: origin, forward (a) and right (b) axes, heights (h) measured up from the origin."""

    def __init__(self, origin, forward):
        self.o = np.asarray(origin, float)
        f = np.array([forward[0], 0.0, forward[2]], float)
        self.f = f / np.linalg.norm(f)
        self.r = np.array([self.f[2], 0.0, -self.f[0]])

    def at(self, a: float, b: float, h: float = 0.0) -> np.ndarray:
        return self.o + self.f * a + self.r * b + UP * h

    def moved(self, a: float, b: float, h: float = 0.0) -> "Basis":
        return Basis(self.at(a, b, h), self.f)


def planar_uv(p: np.ndarray, n: np.ndarray, tile: float) -> tuple:
    """Texture coordinates projected along the face's main axis: from above for flat faces, along the wall for
    upright ones, so blocks stay square on every face."""
    if abs(n[1]) > 0.7:
        return p[0] / tile, p[2] / tile
    e = np.cross(UP, n)
    e /= max(np.linalg.norm(e), 1e-9)
    return float(p @ e) / tile, p[1] / tile


def quad(mesh: MeshData, slot: int, pts, outward, uvs=None, tile: float = 4.0, col=(1.0, 1.0, 1.0)) -> None:
    """Quad through pts (in order round its edge) facing outward, with planar UVs unless uvs are given."""
    pts = [np.asarray(p, float) for p in pts]
    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    if np.linalg.norm(n) < 1e-9:
        n = np.cross(pts[2] - pts[0], pts[3] - pts[0])
    if float(n @ np.asarray(outward, float)) < 0:
        pts = pts[::-1]
        uvs = None if uvs is None else list(uvs)[::-1]
    if uvs is None:
        nn = np.asarray(outward, float) / max(np.linalg.norm(outward), 1e-9)
        uvs = [planar_uv(p, nn, tile) for p in pts]
    mesh.flat_quad(slot, pts, uvs, col)


def tri(mesh: MeshData, slot: int, pts, outward, uvs) -> None:
    pts = [np.asarray(p, float) for p in pts]
    n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
    if float(n @ np.asarray(outward, float)) < 0:
        pts, uvs = pts[::-1], list(uvs)[::-1]
    n = n / max(np.linalg.norm(n), 1e-9)
    n = n if float(n @ np.asarray(outward, float)) >= 0 else -n
    ids = [mesh.vertex(p, n, uv) for p, uv in zip(pts, uvs)]
    mesh.tri(slot, *ids)


def cuboid(
    mesh: MeshData, slots: dict, b: Basis, a0: float, a1: float, b0: float, b1: float, h0: float, h1: float, tile: float = 4.0
) -> None:
    """Box in the basis from a0 to a1 along it, b0 to b1 across and h0 to h1 up. slots names the material of the
    "side", "top" and "bottom" faces, a missing one is left out."""
    c = {(i, j, k): b.at((a0, a1)[i], (b0, b1)[j], (h0, h1)[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
    side, top, bottom = slots.get("side"), slots.get("top"), slots.get("bottom")
    if top is not None:
        quad(mesh, top, (c[0, 0, 1], c[1, 0, 1], c[1, 1, 1], c[0, 1, 1]), UP, tile=tile)
    if bottom is not None:
        quad(mesh, bottom, (c[0, 0, 0], c[1, 0, 0], c[1, 1, 0], c[0, 1, 0]), -UP, tile=tile)
    if side is not None:
        quad(mesh, side, (c[0, 0, 0], c[0, 1, 0], c[0, 1, 1], c[0, 0, 1]), -b.f, tile=tile)
        quad(mesh, side, (c[1, 0, 0], c[1, 1, 0], c[1, 1, 1], c[1, 0, 1]), b.f, tile=tile)
        quad(mesh, side, (c[0, 0, 0], c[1, 0, 0], c[1, 0, 1], c[0, 0, 1]), -b.r, tile=tile)
        quad(mesh, side, (c[0, 1, 0], c[1, 1, 0], c[1, 1, 1], c[0, 1, 1]), b.r, tile=tile)


def prism(
    mesh: MeshData,
    slot: int,
    foot,
    r0: float,
    r1: float,
    h0: float,
    h1: float,
    sides: int = 10,
    u_turns: float = 1.0,
    v_tile: float = 4.0,
    cap: bool = False,
    phase: float = 0.0,
) -> None:
    """Upright tapering prism round foot from h0 (radius r0) to h1 (radius r1), smooth-shaded, optionally capped."""
    foot = np.asarray(foot, float)
    rows = []
    for h, r in ((h0, r0), (h1, r1)):
        row = []
        for k in range(sides + 1):
            a = phase + 2 * np.pi * k / sides
            d = np.array([np.cos(a), 0.0, np.sin(a)])
            n = d * (h1 - h0) + UP * (r0 - r1)
            n /= np.linalg.norm(n)
            row.append(mesh.vertex(foot + d * r + UP * h, n, (u_turns * k / sides, (foot[1] + h) / v_tile)))
        rows.append(row)
    for k in range(sides):
        mesh.quad(slot, rows[0][k], rows[1][k], rows[1][k + 1], rows[0][k + 1])
    if cap and r1 > 1e-3:
        centre = mesh.vertex(foot + UP * h1, UP, (0.5, 0.5))
        ring = [
            mesh.vertex(
                foot + np.array([np.cos(phase + 2 * np.pi * k / sides) * r1, h1, np.sin(phase + 2 * np.pi * k / sides) * r1]),
                UP,
                (0.5 + 0.5 * np.cos(2 * np.pi * k / sides), 0.5 + 0.5 * np.sin(2 * np.pi * k / sides)),
            )
            for k in range(sides)
        ]
        for k in range(sides):
            mesh.tri(slot, centre, ring[(k + 1) % sides], ring[k])


def _side_prism(mesh: MeshData, slot: int, centre, axis, radius: float, half_length: float, sides: int = 6) -> None:
    """A lying prism along axis (an Ionic volute), closed at both ends."""
    centre, axis = np.asarray(centre, float), np.asarray(axis, float)
    axis = axis / np.linalg.norm(axis)
    e1 = np.cross(axis, UP)
    if np.linalg.norm(e1) < 1e-6:
        e1 = np.array([1.0, 0.0, 0.0])
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(e1, axis)
    ring = [e1 * np.cos(2 * np.pi * k / sides) + e2 * np.sin(2 * np.pi * k / sides) for k in range(sides)]
    for k in range(sides):
        p, q = ring[k], ring[(k + 1) % sides]
        pts = (
            centre - axis * half_length + p * radius,
            centre + axis * half_length + p * radius,
            centre + axis * half_length + q * radius,
            centre - axis * half_length + q * radius,
        )
        quad(mesh, slot, pts, (p + q), tile=radius * 2)
    for end in (-1.0, 1.0):
        c = centre + axis * half_length * end
        for k in range(sides):
            tri(
                mesh,
                slot,
                (c, c + ring[k] * radius, c + ring[(k + 1) % sides] * radius),
                axis * end,
                (
                    (0.5, 0.5),
                    (0.5 + 0.5 * np.cos(2 * np.pi * k / sides), 0.5),
                    (0.5, 0.5 + 0.5 * np.sin(2 * np.pi * k / sides)),
                ),
            )


class Slots:
    """The material slots of the architecture in one mesh."""

    def __init__(self, mesh: MeshData, mat):
        self.mesh = mesh
        names = ("Column", "MarbleBlock", "Frieze", "Pediment", "RoofTiles", "Ceiling", "Door", "Ashlar")
        for name in names:
            setattr(self, name.lower(), mesh.slot(mat(name)))
        self.mat = mat

    def get(self, name: str) -> int:
        return self.mesh.slot(self.mat(name))


def column(s: Slots, foot, height: float, radius: float, order: str = "doric", facing=(1.0, 0.0, 0.0), sides: int = 10) -> None:
    """A column standing on foot: fluted shaft tapering to 0.82 of its radius, and the base and capital of its
    order. facing is the direction an Ionic capital's volutes look towards."""
    m = s.mesh
    foot = np.asarray(foot, float)
    top = radius * 0.82
    base_h = 0.0
    if order in ("ionic", "corinthian"):
        base_h = 0.05 * height
        prism(m, s.marbleblock, foot, radius * 1.3, radius * 1.18, 0.0, base_h * 0.5, sides, v_tile=radius * 2)
        prism(m, s.marbleblock, foot, radius * 1.18, radius * 1.02, base_h * 0.5, base_h, sides, v_tile=radius * 2)
    capital = {"doric": 0.07, "ionic": 0.07, "corinthian": 0.13}[order] * height
    shaft_top = height - capital
    flutes = {"doric": 2.0, "ionic": 3.0, "corinthian": 3.0}[order]
    prism(m, s.column, foot, radius, top, base_h, shaft_top, sides, u_turns=flutes, v_tile=radius * 6)
    if order == "doric":
        prism(m, s.marbleblock, foot, top, radius * 1.2, shaft_top, height - 0.035 * height, sides, v_tile=radius * 2)
        _abacus(s, foot, height - 0.035 * height, height, radius * 1.28, facing)
    elif order == "ionic":
        prism(m, s.marbleblock, foot, top, top * 1.1, shaft_top, shaft_top + 0.03 * height, sides, v_tile=radius * 2)
        _abacus(s, foot, shaft_top + 0.03 * height, height, radius * 1.15, facing)
        f = np.array([facing[0], 0.0, facing[2]], float)
        f /= np.linalg.norm(f)
        side = np.array([f[2], 0.0, -f[0]])
        for k in (-1.0, 1.0):
            _side_prism(
                m,
                s.marbleblock,
                foot + side * k * radius * 1.12 + UP * (shaft_top + 0.02 * height),
                f,
                radius * 0.36,
                radius * 0.75,
            )
    else:
        prism(m, s.marbleblock, foot, top, top * 1.12, shaft_top, shaft_top + capital * 0.45, sides, v_tile=radius * 2)
        prism(
            m,
            s.marbleblock,
            foot,
            top * 1.18,
            radius * 1.4,
            shaft_top + capital * 0.3,
            height - capital * 0.15,
            sides,
            v_tile=radius * 2,
            phase=np.pi / sides,
        )
        _abacus(s, foot, height - capital * 0.15, height, radius * 1.45, facing)


def _abacus(s: Slots, foot, h0: float, h1: float, half: float, facing) -> None:
    b = Basis(foot, facing)
    cuboid(
        s.mesh,
        {"side": s.marbleblock, "top": s.marbleblock, "bottom": s.marbleblock},
        b,
        -half,
        half,
        -half,
        half,
        h0,
        h1,
        tile=half * 2,
    )


def caryatid(s: Slots, foot, height: float, radius: float, facing) -> None:
    """A maiden column: plinth, long draped skirt, torso, head with braids and the basket capital on it."""
    m, foot = s.mesh, np.asarray(foot, float)
    b = Basis(foot, facing)
    cuboid(
        m,
        {"side": s.marbleblock, "top": s.marbleblock},
        b,
        -radius * 1.3,
        radius * 1.3,
        -radius * 1.3,
        radius * 1.3,
        -0.3,
        height * 0.08,
        tile=radius * 2,
    )
    h = height * 0.08
    prism(m, s.column, foot, radius * 1.15, radius * 0.85, h, height * 0.55, 8, u_turns=2.0, v_tile=radius * 5)
    prism(m, s.marbleblock, foot, radius * 0.85, radius * 0.95, height * 0.55, height * 0.72, 8, v_tile=radius * 2)
    prism(m, s.marbleblock, foot, radius * 0.95, radius * 0.4, height * 0.72, height * 0.78, 8, v_tile=radius * 2)
    prism(m, s.marbleblock, foot, radius * 0.5, radius * 0.55, height * 0.78, height * 0.86, 7, v_tile=radius * 2)
    prism(m, s.marbleblock, foot, radius * 0.5, radius * 0.85, height * 0.86, height * 0.94, 8, v_tile=radius * 2)
    _abacus(s, foot, height * 0.94, height, radius * 1.05, facing)


def entablature(
    s: Slots, b: Basis, length: float, width: float, base: float, depth: float, roof: bool = True, gables: bool = True
) -> float:
    """Architrave, painted frieze and cornice over a rectangle centred on the basis (length along it, width across)
    from height base, with pediments at both ends and a tiled gable roof. Returns the height of the cornice's top."""
    m = s.mesh
    hl, hw = length / 2, width / 2
    arch, frieze, cornice = depth * 0.42, depth * 0.4, depth * 0.18
    cuboid(m, {"side": s.marbleblock, "bottom": s.ceiling}, b, -hl, hl, -hw, hw, base, base + arch, tile=3.0)
    _frieze(s, b, hl, hw, base + arch, base + arch + frieze)
    over = depth * 0.22
    top = base + arch + frieze + cornice
    cuboid(
        m,
        {"side": s.marbleblock, "bottom": s.marbleblock, "top": None if roof else s.marbleblock},
        b,
        -hl - over,
        hl + over,
        -hw - over,
        hw + over,
        base + arch + frieze,
        top,
        tile=3.0,
    )
    if roof:
        gable_roof(s, b, hl + over, hw + over, top, width * 0.13, gables)
    return top


def _frieze(s: Slots, b: Basis, hl: float, hw: float, h0: float, h1: float) -> None:
    """The frieze band, its texture of triglyphs and metopes repeating every unit along each face."""
    unit = (h1 - h0) * 1.6
    for sign_a, sign_b, n in ((-1, 0, -b.f), (1, 0, b.f), (0, -1, -b.r), (0, 1, b.r)):
        if sign_a:
            p0, p1, span = b.at(sign_a * hl, -hw), b.at(sign_a * hl, hw), 2 * hw
        else:
            p0, p1, span = b.at(-hl, sign_b * hw), b.at(hl, sign_b * hw), 2 * hl
        u = span / unit
        quad(s.mesh, s.frieze, (p0 + UP * h0, p1 + UP * h0, p1 + UP * h1, p0 + UP * h1), n, ((0, 0), (u, 0), (u, 1), (0, 1)))


def gable_roof(s: Slots, b: Basis, hl: float, hw: float, eave: float, rise: float, gables: bool = True) -> None:
    """Two tiled roof slopes along the basis, their ridge rise above the eaves, with painted pediments in the
    triangles at both ends (or plain marble ones)."""
    m = s.mesh
    ridge0, ridge1 = b.at(-hl, 0, eave + rise), b.at(hl, 0, eave + rise)
    for side in (-1.0, 1.0):
        e0, e1 = b.at(-hl, side * hw, eave), b.at(hl, side * hw, eave)
        slope = float(np.hypot(hw, rise))
        uvs = ((0, 0), (2 * hl / 4.0, 0), (2 * hl / 4.0, slope / 4.0), (0, slope / 4.0))
        normal = b.r * side * rise + UP * hw
        quad(m, s.rooftiles, (e0, e1, ridge1, ridge0), normal, uvs)
        quad(m, s.marbleblock, (e0, e1, ridge1, ridge0), -normal, tile=3.0)
    slot = s.pediment if gables else s.marbleblock
    inset = 0.6
    for end in (-1.0, 1.0):
        a = end * (hl - inset)
        pts = (b.at(a, -hw + inset, eave), b.at(a, hw - inset, eave), b.at(a, 0, eave + rise - inset * rise / hw))
        tri(m, slot, pts, b.f * end, ((0, 0), (1, 0), (0.5, 1)))


def steps(
    s: Slots, b: Basis, length: float, width: float, top: float, ground: float, count: int = 3, step: float = 0.9
) -> None:
    """A stepped platform (crepidoma) with its top at height top, reaching down below the ground."""
    for k in range(count):
        grow = (count - 1 - k) * step
        h1 = top - k * step * 0.62
        h0 = ground - 1.5 if k == count - 1 else h1 - step * 0.62
        cuboid(
            s.mesh,
            {"side": s.marbleblock, "top": s.marbleblock},
            b,
            -length / 2 - grow - step,
            length / 2 + grow + step,
            -width / 2 - grow - step,
            width / 2 + grow + step,
            h0,
            h1,
            tile=3.0,
        )


def temple(
    s: Slots,
    centre,
    forward,
    top: float,
    ground: float,
    n_long: int,
    n_wide: int,
    spacing: float,
    height: float,
    radius: float,
    order: str = "doric",
    cella: bool = True,
    door_end: float = 1.0,
) -> tuple:
    """A peripteral temple: a stepped platform, a ring of columns n_wide across and n_long along, the walls of the
    cella inside, the entablature and a tiled roof with pediments. Returns its half length and half width."""
    b = Basis((centre[0], 0.0, centre[1]), forward)
    length, width = (n_long - 1) * spacing, (n_wide - 1) * spacing
    steps(s, b, length + 2 * radius, width + 2 * radius, top, ground)
    for i in range(n_long):
        for j in range(n_wide):
            if 0 < i < n_long - 1 and 0 < j < n_wide - 1:
                continue
            a, c = -length / 2 + i * spacing, -width / 2 + j * spacing
            column(s, b.at(a, c, top), height, radius, order, facing=b.f if i in (0, n_long - 1) else b.r)
    if cella:
        cl, cw = length / 2 - spacing * 1.2, width / 2 - spacing * 0.9
        cuboid(s.mesh, {"side": s.marbleblock}, b, -cl, cl, -cw, cw, top - 0.2, top + height, tile=3.0)
        door = b.at(door_end * (cl + 0.05), 0, top)
        dw = min(cw * 0.4, spacing * 0.7)
        quad(
            s.mesh,
            s.door,
            (door - b.r * dw, door + b.r * dw, door + b.r * dw + UP * height * 0.62, door - b.r * dw + UP * height * 0.62),
            b.f * door_end,
            ((0, 0), (1, 0), (1, 2), (0, 2)),
        )
    entablature(s, b, length + 2 * radius * 1.3, width + 2 * radius * 1.3, top + height, height * 0.3)
    return length / 2 + radius + 3.0, width / 2 + radius + 3.0


def foot_height(terrain, b: Basis, half_a: float, half_b: float) -> tuple[float, float]:
    """Lowest and highest ground under a rectangle of the basis."""
    pts = np.array([b.at(a, c)[[0, 2]] for a in np.linspace(-half_a, half_a, 7) for c in np.linspace(-half_b, half_b, 5)])
    hs = terrain.surface(pts)
    return float(hs.min()), float(hs.max())


def erechtheion(s: Slots, terrain, centre, forward, top: float) -> tuple:
    """The Erechtheion: a cella with an Ionic porch of 6 columns on its east front, the tall north porch and the porch
    of the 6 Caryatids facing south, onto the road."""
    b = Basis((centre[0], 0.0, centre[1]), forward)
    m = s.mesh
    hl, hw, h = 19.0, 10.0, 13.0
    lo, _ = foot_height(terrain, b, hl + 4, hw + 10)
    steps(s, b, 2 * hl, 2 * hw, top, lo, count=2)
    cuboid(m, {"side": s.marbleblock}, b, -hl + 6.0, hl - 1.0, -hw + 1.2, hw - 1.2, top - 0.2, top + h, tile=3.0)
    for k in range(6):
        column(s, b.at(hl - 2.0, -hw + 1.4 + k * (2 * hw - 2.8) / 5, top), h, 0.75, "ionic", facing=b.f)
    entablature(s, b, 2 * hl + 1.0, 2 * hw + 1.0, top + h, h * 0.26)
    # The north porch, taller and standing lower, with 4 columns across and 2 deep.
    nb = b.moved(-hl + 9.0, -hw - 6.0)
    steps(s, nb, 16.0, 11.0, top, lo, count=2)
    for i in range(4):
        for j in range(2):
            column(s, nb.at(-6.6 + i * 4.4, -4.2 + j * 6.0, top), h + 1.5, 0.75, "ionic", facing=-nb.r)
    entablature(s, nb, 16.0, 11.0, top + h + 1.5, h * 0.26, gables=True)
    # The Caryatid porch on the south side.
    cb = b.moved(-hl + 9.0, hw + 4.5)
    cuboid(m, {"side": s.marbleblock, "top": s.marbleblock}, cb, -6.5, 6.5, -4.5, 4.5, lo - 1.5, top + 2.2, tile=3.0)
    for i in range(4):
        caryatid(s, cb.at(-5.1 + i * 3.4, 3.2, top + 2.2), 6.0, 0.6, cb.r)
    for i in (0, 3):
        caryatid(s, cb.at(-5.1 + i * 3.4, -0.4, top + 2.2), 6.0, 0.6, cb.r)
    cuboid(
        m,
        {"side": s.marbleblock, "top": s.marbleblock, "bottom": s.ceiling},
        cb,
        -7.0,
        7.0,
        -5.0,
        5.0,
        top + 8.2,
        top + 10.0,
        tile=3.0,
    )
    return hl + 4.0, hw + 12.0


def colonnade(
    s: Slots, road, d0: float, d1: float, offset: float, spacing: float, height: float, radius: float, order: str, base_of
) -> list:
    """Columns every spacing along a road at offset metres right of its centre line (negative left), standing at
    base_of(point) high. Returns the column feet."""
    feet = []
    sp = road.spline
    for d in np.arange(d0 + spacing / 2, d1, spacing):
        q = sp.point(d) + sp.right(d) * offset
        q[1] = base_of(q)
        column(s, q, height, radius, order, facing=sp.right(d))
        feet.append(q)
    return feet


def _road_band(
    mesh: MeshData, slot: int, road, d0: float, d1: float, b0: float, b1: float, h_of, outward, step: float, uv=None
) -> None:
    """A band along the road between lateral offsets b0 and b1 at heights h_of(d, b) (a ceiling, roof or wall)."""
    sp = road.spline
    ds = np.linspace(d0, d1, max(2, int(np.ceil((d1 - d0) / step)) + 1))
    for da, db in zip(ds[:-1], ds[1:]):
        pts = []
        for d, b in ((da, b0), (db, b0), (db, b1), (da, b1)):
            q = sp.point(d) + sp.right(d) * b
            q[1] = h_of(d, b)
            pts.append(q)
        n = outward(da) if callable(outward) else outward
        quad(mesh, slot, pts, n, None if uv is None else uv(da, db), tile=4.0)


def _ribbon(
    mesh: MeshData,
    slot: int,
    road,
    d0: float,
    d1: float,
    offset: float,
    y0: float,
    y1: float,
    facing: float,
    step: float,
    unit: float | None = None,
) -> None:
    """An upright band along the road at offset metres right of its centre line from height y0 to y1, facing right
    (facing 1) or left (-1). With unit its texture repeats every unit metres along it and spans its height."""
    sp = road.spline
    ds = np.linspace(d0, d1, max(2, int(np.ceil((d1 - d0) / step)) + 1))
    for da, db in zip(ds[:-1], ds[1:]):
        qa, qb = sp.point(da) + sp.right(da) * offset, sp.point(db) + sp.right(db) * offset
        qa[1] = qb[1] = 0.0
        uvs = None if unit is None else ((da / unit, 0.0), (db / unit, 0.0), (db / unit, 1.0), (da / unit, 1.0))
        quad(mesh, slot, (qa + UP * y0, qb + UP * y0, qb + UP * y1, qa + UP * y1), sp.right(da) * facing, uvs, tile=3.0)


def stoa(s: Slots, road, d0: float, d1: float, ground: float) -> list:
    """The Stoa of Attalos over the road: a Doric colonnade on the left facing the Agora, an Ionic one on the right in
    front of the back wall with its shop doors, a coffered ceiling, an upper storey with its own colonnade and a tiled
    roof, and gable walls over the road at both ends. Returns the spots of the lanterns under the ceiling."""
    m = s.mesh
    sp = road.spline
    h1, h2 = 10.0, 8.0
    outer, inner, back, front = -15.0, 15.0, 22.0, -16.6
    ceiling = ground + h1
    upper = ceiling + 2.4
    eave = upper + h2 + 1.6
    ridge, rise = 4.0, 5.0
    floor = ground + 0.3
    colonnade(s, road, d0, d1, outer, 5.6, h1 - 0.3, 0.8, "doric", lambda q: floor)
    colonnade(s, road, d0, d1, inner, 11.2, h1 - 0.3, 0.7, "ionic", lambda q: floor)
    colonnade(s, road, d0, d1, outer, 5.6, h2, 0.6, "ionic", lambda q: upper)
    step = 8.0
    # The stylobates under the colonnades, either side of the road just beyond its barriers.
    for b0, b1, facing in ((13.4, back, -1.0), (front - 1.5, -13.4, 1.0)):
        _road_band(m, s.marbleblock, road, d0, d1, b0, b1, lambda d, b: floor, UP, step)
        _ribbon(m, s.marbleblock, road, d0, d1, b0 if facing < 0 else b1, ground - 1.0, floor, facing, step)
    _ribbon(m, s.get("StoaWall"), road, d0, d1, back, ground - 1.0, ceiling + 1.0, -1.0, step, unit=14.0)
    _ribbon(m, s.marbleblock, road, d0, d1, back, ceiling + 1.0, eave, -1.0, step)
    _ribbon(m, s.marbleblock, road, d0, d1, back, ground - 1.0, eave, 1.0, step)
    _road_band(m, s.ceiling, road, d0, d1, front, back, lambda d, b: ceiling, -UP, step)
    _road_band(m, s.marbleblock, road, d0, d1, front, back, lambda d, b: upper, UP, step)
    _road_band(m, s.ceiling, road, d0, d1, front, back, lambda d, b: upper + h2, -UP, step)
    _ribbon(m, s.frieze, road, d0, d1, front, ceiling, upper, -1.0, step, unit=(upper - ceiling) * 1.6)
    _ribbon(m, s.frieze, road, d0, d1, front, upper + h2, eave, -1.0, step, unit=(eave - upper - h2) * 1.6)

    def slope(b0: float, b1: float, y0: float, y1: float):
        return lambda d, b: y0 + (y1 - y0) * (b - b0) / (b1 - b0)

    tiles = lambda da, db: ((da / 4.0, 0.0), (db / 4.0, 0.0), (db / 4.0, 5.0), (da / 4.0, 5.0))
    _road_band(
        m,
        s.rooftiles,
        road,
        d0,
        d1,
        front - 1.0,
        ridge,
        slope(front - 1.0, ridge, eave, eave + rise),
        lambda d: -sp.right(d) * rise + UP * (ridge - front),
        step,
        uv=tiles,
    )
    _road_band(
        m,
        s.rooftiles,
        road,
        d0,
        d1,
        ridge,
        back + 2.0,
        slope(ridge, back + 2.0, eave + rise, eave),
        lambda d: sp.right(d) * rise + UP * (back - ridge),
        step,
        uv=tiles,
    )
    for d, sign in ((d0, -1.0), (d1, 1.0)):
        c, r, f = sp.point(d), sp.right(d), sp.tangent(d) * sign
        c[1] = 0.0
        for b0, b1, y0 in ((13.4, back, ground - 1.0), (front, 13.4, ceiling)):
            pts = (c + r * b0 + UP * y0, c + r * b1 + UP * y0, c + r * b1 + UP * eave, c + r * b0 + UP * eave)
            quad(m, s.marbleblock, pts, f, tile=3.0)
            quad(m, s.marbleblock, pts, -f, tile=3.0)
        apex = c + r * ridge + UP * (eave + rise)
        for n in (f, -f):
            tri(
                m,
                s.marbleblock,
                (c + r * (front - 1.0) + UP * eave, c + r * (back + 2.0) + UP * eave, apex),
                n,
                ((0, 0), (1, 0), (0.5, 0.4)),
            )
        cuboid(
            m,
            {"side": s.marbleblock, "top": s.marbleblock},
            Basis(c, sp.tangent(d)),
            -1.2,
            1.2,
            front,
            outer + 1.0,
            ground - 1.0,
            ceiling,
            tile=3.0,
        )
    return [sp.point(d) + UP * (h1 - 2.6) + sp.right(d) * 2.0 for d in np.arange(d0 + 11.0, d1 - 5.0, 22.0)]


def propylaea(s: Slots, terrain, road, d0: float, d1: float) -> None:
    """The gateway onto the summit across the road: a Doric portico of 6 columns at each end, the wide middle gap the
    road, side walls between them, a roof with pediments, the Pinakotheke wing to the north and the little Temple of
    Athena Nike on its bastion to the south."""
    m = s.mesh
    sp = road.spline
    dm = (d0 + d1) / 2
    c = sp.point(dm)
    floor = float(c[1])
    c[1] = 0.0
    b = Basis(c, sp.tangent(dm))
    half = (d1 - d0) / 2
    h = 14.0
    lo, _ = foot_height(terrain, b, half + 4, 42.0)
    for end in (-1.0, 1.0):
        a = end * half
        for lat in (-31.0, -23.0, -15.0, 15.0, 23.0, 31.0):
            y = float(sp.point(dm + a)[1])
            cuboid(
                m,
                {"side": s.marbleblock, "top": s.marbleblock},
                b,
                a - 1.6,
                a + 1.6,
                lat - 1.6,
                lat + 1.6,
                lo - 1.5,
                y + 0.4,
                tile=3.0,
            )
            column(s, b.at(a, lat, y + 0.4), h, 1.15, "doric", facing=b.f)
    for side in (-1.0, 1.0):
        cuboid(
            m,
            {"side": s.marbleblock, "top": s.marbleblock},
            b,
            -half + 1.5,
            half - 1.5,
            side * 33.0 - 1.2,
            side * 33.0 + 1.2,
            lo - 1.5,
            floor + h,
            tile=3.0,
        )
    entablature(s, b, 2 * half + 4.0, 70.0, floor + 0.4 + h, h * 0.3)
    # The Pinakotheke (picture gallery) to the north, left of the road heading east.
    wing = b.moved(-half - 6.0, -50.0)
    wl, _ = foot_height(terrain, wing, 12.0, 11.0)
    steps(s, wing, 22.0, 18.0, floor - 2.0, wl, count=2)
    cuboid(m, {"side": s.marbleblock}, wing, -9.0, 11.0, -9.0, 5.0, floor - 2.2, floor + 8.0, tile=3.0)
    for k in range(3):
        column(s, wing.at(-9.0 + k * 9.0, 8.0, floor - 2.0), 10.0, 0.75, "doric", facing=wing.r)
    entablature(s, wing, 22.0, 18.0, floor + 8.0, 3.0)
    # The Temple of Athena Nike, Ionic, on its bastion south of the gateway.
    nike = b.moved(-half - 14.0, 48.0)
    nl, _ = foot_height(terrain, nike, 14.0, 11.0)
    cuboid(m, {"side": s.get("Ashlar"), "top": s.marbleblock}, nike, -14.0, 14.0, -11.0, 11.0, nl - 2.0, floor - 0.5, tile=4.0)
    temple(s, nike.o[[0, 2]], -b.f, floor, floor - 0.5, 2, 4, 3.0, 7.5, 0.5, "ionic", cella=True, door_end=1.0)


ODEON_TALL = 30.0  # height of the Odeon's stage building
ODEON_ARCH = 18.0  # clear height of the road's archway through it
ODEON_ROWS = 22  # rows of seats, each SEAT_DEPTH deep and SEAT_RISE high, from the orchestra's edge
SEAT_DEPTH, SEAT_RISE = 2.3, 1.15


def odeon(s: Slots, walls: MeshData, road, centre, ground: float, arch_d: float, inner: float = 44.0) -> None:
    """The Odeon of Herodes Atticus: its stage building to the west with the road's archway through the middle, the
    marble seating rising in a half circle round the orchestra to the east, the road's passage cut through its northern
    wing under an arch, and the wall collision round the orchestra, the stage and the passage."""
    stage_x = float(road.spline.point(arch_d)[0])
    _stage(s, walls, road, arch_d, ground)
    outer = _seating(s, walls, road, centre, ground, inner)
    _passage_arch(s, road, centre, ground, outer)
    cx, cz = centre
    for sign in (-1.0, 1.0):
        a = np.array([stage_x, ground - 1.0, cz + sign * (outer + 4.0)])
        b = np.array([cx, ground - 1.0, cz + sign * (outer + 4.0)])
        _wall(walls, a, b, 16.0)
        cuboid(
            s.mesh,
            {"side": s.get("OdeonWall"), "top": s.marbleblock},
            Basis(a, b - a),
            0.0,
            float(np.linalg.norm(b - a)),
            -1.5,
            1.5,
            ground - 1.5,
            ground + 12.0,
            tile=4.0,
        )


def _stage(s: Slots, walls: MeshData, road, arch_d: float, ground: float) -> None:
    """The stage building (scaenae frons), its facades in the arched texture, the archway through it the road's,
    with a round vault, and wall collision along its inner face either side of the archway."""
    m = s.mesh
    wall = s.get("OdeonWall")
    sp = road.spline
    p = sp.point(arch_d)
    opening, thick, reach = float(road.barrier_at(arch_d)), 12.0, 106.0
    sb = Basis((p[0] - thick / 2, 0.0, p[2]), (1.0, 0.0, 0.0))
    for b0, b1, h0 in (
        (-reach, -opening, ground - 1.5),
        (opening, reach, ground - 1.5),
        (-opening, opening, ground + ODEON_ARCH),
    ):
        _stage_block(m, wall, s.marbleblock, sb, thick / 2, b0, b1, h0, ground)
    spring = 10.0
    rise = ODEON_ARCH - spring
    angles = np.linspace(0.0, np.pi, 13)

    def ring(a: float, t: float) -> np.ndarray:
        return sb.at(a, -np.cos(t) * opening, ground + spring + np.sin(t) * rise)

    def uv(t: float, y: float) -> tuple:
        return (-np.cos(t) * opening / 14.0, (y - ground) / ODEON_TALL)

    for t0, t1 in zip(angles[:-1], angles[1:]):
        tm = (t0 + t1) / 2
        quad(
            m,
            s.marbleblock,
            (ring(-thick / 2, t0), ring(thick / 2, t0), ring(thick / 2, t1), ring(-thick / 2, t1)),
            -(sb.r * -np.cos(tm) + UP * np.sin(tm)),
            tile=3.0,
        )
        for a, sign in ((-thick / 2, -1.0), (thick / 2, 1.0)):
            y0, y1 = ground + spring + np.sin(t0) * rise, ground + spring + np.sin(t1) * rise
            top = ground + ODEON_ARCH
            quad(
                m,
                wall,
                (ring(a, t0), ring(a, t1), sb.at(a, -np.cos(t1) * opening, top), sb.at(a, -np.cos(t0) * opening, top)),
                sb.f * sign,
                (uv(t0, y0), uv(t1, y1), uv(t1, top), uv(t0, top)),
            )
    for b0 in (-opening, opening):
        quad(
            m,
            s.marbleblock,
            (
                sb.at(-thick / 2, b0, ground - 0.5),
                sb.at(thick / 2, b0, ground - 0.5),
                sb.at(thick / 2, b0, ground + spring),
                sb.at(-thick / 2, b0, ground + spring),
            ),
            -sb.r * np.sign(b0),
            tile=3.0,
        )
    for b0, b1 in ((-reach, -opening), (opening, reach)):
        _wall(walls, sb.at(thick / 2 + 0.1, b0, ground - 1.0), sb.at(thick / 2 + 0.1, b1, ground - 1.0), 16.0)


def _stage_block(
    m: MeshData, wall: int, plain: int, b: Basis, half: float, b0: float, b1: float, h0: float, ground: float
) -> None:
    """A block of the stage building from h0 up to its top, its long faces in the arched facade texture."""
    h1 = ground + ODEON_TALL
    v0 = (h0 - ground) / ODEON_TALL
    for a, n in ((-half, -b.f), (half, b.f)):
        quad(
            m,
            wall,
            (b.at(a, b0, h0), b.at(a, b1, h0), b.at(a, b1, h1), b.at(a, b0, h1)),
            n,
            ((b0 / 14.0, v0), (b1 / 14.0, v0), (b1 / 14.0, 1.0), (b0 / 14.0, 1.0)),
        )
    for bb, n in ((b0, -b.r), (b1, b.r)):
        quad(m, plain, (b.at(-half, bb, h0), b.at(half, bb, h0), b.at(half, bb, h1), b.at(-half, bb, h1)), n, tile=3.0)
    quad(m, plain, (b.at(-half, b0, h1), b.at(half, b0, h1), b.at(half, b1, h1), b.at(-half, b1, h1)), UP, tile=3.0)


def _seating(s: Slots, walls: MeshData, road, centre, ground: float, inner: float) -> float:
    """The rows of seats in a half circle east of the orchestra, left out where the road's corridor passes, with
    stepped faces where they break off, an outer wall with a walkway on top, and the podium wall round the orchestra
    that the karts meet. Returns the seating's outer radius."""
    m = s.mesh
    wall, seats = s.get("OdeonWall"), s.get("Seats")
    sp = road.spline
    cx, cz = centre
    segs = 40
    angles = np.linspace(-np.pi / 2, np.pi / 2, segs + 1)
    outer = inner + ODEON_ROWS * SEAT_DEPTH
    top = ground + 1.6 + ODEON_ROWS * SEAT_RISE

    def at(r: float, t: float, y: float) -> np.ndarray:
        return np.array([cx + np.cos(t) * r, y, cz + np.sin(t) * r])

    def row_top(j: int) -> float:
        return ground + 1.6 + (j + 1) * SEAT_RISE

    cut = []
    for t0, t1 in zip(angles[:-1], angles[1:]):
        q = np.array([at(r, (t0 + t1) / 2, 0.0)[[0, 2]] for r in np.linspace(inner, outer, 7)])
        d, dist = sp.nearest(q)
        cut.append(bool(np.any(dist < road.barrier_at(d) + 2.0)))
    for k, (t0, t1) in enumerate(zip(angles[:-1], angles[1:])):
        if cut[k]:
            continue
        radial = np.array([np.cos((t0 + t1) / 2), 0.0, np.sin((t0 + t1) / 2)])
        for j in range(ODEON_ROWS):
            r0, r1 = inner + j * SEAT_DEPTH, inner + (j + 1) * SEAT_DEPTH
            y0 = row_top(j - 1) if j else ground - 1.0
            quad(
                m,
                seats,
                (at(r0, t0, y0), at(r0, t1, y0), at(r0, t1, row_top(j)), at(r0, t0, row_top(j))),
                -radial,
                ((0, 0.5), (1, 0.5), (1, 1.0), (0, 1.0)),
            )
            quad(
                m,
                seats,
                (at(r0, t0, row_top(j)), at(r0, t1, row_top(j)), at(r1, t1, row_top(j)), at(r1, t0, row_top(j))),
                UP,
                ((0, 0.0), (1, 0.0), (1, 0.5), (0, 0.5)),
            )
        u0, u1 = t0 * outer / 14.0, t1 * outer / 14.0
        quad(
            m,
            wall,
            (at(outer, t0, ground - 1.5), at(outer, t1, ground - 1.5), at(outer, t1, top + 3.0), at(outer, t0, top + 3.0)),
            radial,
            ((u0, 0), (u1, 0), (u1, 1), (u0, 1)),
        )
        quad(
            m,
            s.marbleblock,
            (
                at(outer - 0.8, t0, top + 3.0),
                at(outer - 0.8, t1, top + 3.0),
                at(outer, t1, top + 3.0),
                at(outer, t0, top + 3.0),
            ),
            UP,
            tile=3.0,
        )
        quad(
            m,
            s.marbleblock,
            (
                at(outer - 0.8, t0, top),
                at(outer - 0.8, t1, top),
                at(outer - 0.8, t1, top + 3.0),
                at(outer - 0.8, t0, top + 3.0),
            ),
            -radial,
            tile=3.0,
        )
        _wall(walls, at(inner, t0, ground - 1.0), at(inner, t1, ground - 1.0), 16.0)
    # Where the seating breaks off (its ends and the road's passage) its stepped faces are walls too.
    for k, t in enumerate(angles):
        before = cut[k - 1] if k > 0 else True
        after = cut[k] if k < segs else True
        if before == after:
            continue
        normal = np.array([-np.sin(t), 0.0, np.cos(t)]) * (1.0 if after else -1.0)
        _wall(walls, at(inner, t, ground - 1.0), at(outer, t, ground - 1.0), 16.0)
        for j in range(ODEON_ROWS):
            r0, r1 = inner + j * SEAT_DEPTH, inner + (j + 1) * SEAT_DEPTH
            quad(
                m,
                s.marbleblock,
                (at(r0, t, ground - 1.5), at(r1, t, ground - 1.5), at(r1, t, row_top(j)), at(r0, t, row_top(j))),
                normal,
                tile=3.0,
            )
        quad(
            m,
            s.marbleblock,
            (at(outer - 0.8, t, top), at(outer, t, top), at(outer, t, top + 3.0), at(outer - 0.8, t, top + 3.0)),
            normal,
            tile=3.0,
        )
    return outer


def _passage_arch(s: Slots, road, centre, ground: float, outer: float) -> None:
    """The arch over the road's passage at the top of the seating, carrying the walkway across, on two piers."""
    m = s.mesh
    sp = road.spline
    cx, cz = centre
    probe = np.array([[cx + np.cos(np.radians(52.0)) * (outer - 4.0), cz + np.sin(np.radians(52.0)) * (outer - 4.0)]])
    d = float(sp.nearest(probe)[0][0])
    c = sp.point(d)
    c[1] = 0.0
    pb = Basis(c, sp.tangent(d))
    half = float(road.barrier_at(d)) + 2.5
    top = ground + 1.6 + ODEON_ROWS * SEAT_RISE
    spring, rise = top - 9.0, 6.0
    for k in range(12):
        t0, t1 = np.pi * k / 12, np.pi * (k + 1) / 12
        tm = (t0 + t1) / 2
        pts = [
            pb.at(a, -np.cos(t) * half, spring + np.sin(t) * rise) for a, t in ((-3.0, t0), (3.0, t0), (3.0, t1), (-3.0, t1))
        ]
        quad(m, s.ceiling, pts, -(pb.r * -np.cos(tm) + UP * np.sin(tm)), tile=3.0)
    cuboid(
        m,
        {"side": s.get("OdeonWall"), "top": s.marbleblock},
        pb,
        -3.0,
        3.0,
        -half - 1.5,
        half + 1.5,
        spring + rise,
        top + 3.0,
        tile=3.0,
    )
    for side in (-1.0, 1.0):
        b0, b1 = sorted((side * half, side * (half + 1.5)))
        cuboid(m, {"side": s.marbleblock}, pb, -3.0, 3.0, b0, b1, ground - 1.0, spring + rise, tile=3.0)


def _wall(walls: MeshData, a, b, height: float) -> None:
    """Wall collision from a to b, seen from both sides."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    up = UP * height
    walls.flat_quad(0, (a, a + up, b + up, b), ((0, 0),) * 4)
    walls.flat_quad(0, (b, b + up, a + up, a), ((0, 0),) * 4)


def kiln(s: Slots, b: Basis) -> None:
    """Domed brick kiln with an open, firelit mouth facing the cart tracks."""
    clay, black = s.get("Clay"), s.get("Glaze")
    prism(s.mesh, clay, b.o, 6.6, 6.6, -4, 6, 16, 5)
    prism(s.mesh, black, b.o, 6.8, 6.8, 6, 6.6, 16)
    prism(s.mesh, clay, b.o, 6.8, 5.3, 6.6, 9.8, 16, 5)
    prism(s.mesh, clay, b.o, 5.3, 2.2, 9.8, 11.2, 16, 4)
    prism(s.mesh, black, b.o, 2.2, 1.8, 11.2, 14.8)
    prism(s.mesh, clay, b.o, 2.3, 2.3, 14.8, 15.6, cap=True)
    for slot, depth, width, height in ((black, 7, 3.4, 5.6), (s.get("Lantern"), 7.1, 2.7, 4.7)):
        cuboid(s.mesh, {"side": slot, "top": slot}, b, 5.4, depth, -width, width, -1, height)
    for offset in (-2, -1, 0, 1, 2):
        s.mesh.box(black, b.at(7.2, offset, 2.3), b.f * 0.12, b.r * 0.12, UP * 2.5)


def kiln_cart(s: Slots) -> None:
    """A two-handled black-figure jar on a four-wheel timber trolley."""
    clay, black, gold = s.get("Clay"), s.get("Glaze"), s.get("Gold")
    s.mesh.box(s.door, (0, 1.15, 0), (2.8, 0, 0), (0, 0.34, 0), (0, 0, 2.3))
    for sign in (-1, 1):
        for x in (-1.9, 1.9):
            _side_prism(s.mesh, black, (x, 0.65, sign * 1.6), (0, 0, 1), 0.65, 0.28, 8)
        s.mesh.box(gold, (0, 1.16, sign * 2.31), (2.7, 0, 0), (0, 0.12, 0), (0, 0, 0.03))
        s.mesh.box(black, (sign * 2.1, 5, 0), (0.19, 0, 0), (0, 0.95, 0), (0, 0, 0.23))
        s.mesh.box(black, (sign * 1.5, 5.85, 0), (0.7, 0, 0), (0, 0.18, 0), (0, 0, 0.23))
    h, r = 1.49, 1.1
    for top, radius, slot in (
        (1.8, 0.82, black), (3.3, 1.8, clay), (3.55, 1.92, gold),
        (4.45, 2, black), (4.68, 1.97, gold), (5.36, 0.92, clay),
        (6.2, 0.92, black), (6.54, 1.36, clay), (6.85, 1.36, black),
    ):
        prism(s.mesh, slot, (0, 0, 0), r, radius, h, top, 12, cap=top == 6.85)
        h, r = top, radius


def prize_pad(s: Slots, b: Basis, side: int) -> None:
    """Repeat the pad's gold diamond above its lane so drivers can aim from the far turn."""
    post = b.at(0, side * 10)
    prism(s.mesh, s.marbleblock, post, 1, 0.72, -2, 11)
    prism(s.mesh, s.get("Gold"), post, 1.15, 1.15, 10.7, 11.6, cap=True)
    s.mesh.box(s.get("Glaze"), b.at(0, side * 4.5, 10), b.f * 0.42, b.r * 5.5, UP * 0.45)
    for name, radius, depth in (("Glaze", 2.2, 0.56), ("Gold", 1.6, 0.65)):
        s.mesh.box(s.get(name), b.at(0, 0, 9.5), b.f * depth, (b.r + UP) * radius, (b.r - UP) * radius)
    for slot, length, width, h in ((s.get("Gold"), 6.5, 4, 0.045), (s.get("Glaze"), 6, 3.5, 0.07)):
        quad(s.mesh, slot, [b.at(x * length, y * width, h) for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1))], UP)
    for sign in (-1, 1):
        for offset in (4.2, 5.2):
            a = sign * offset
            quad(s.mesh, s.marbleblock, [b.at(a + x, y, 0.09) for x, y in ((0, 3), (0, -3), (0.5, -3), (0.5, 3))], UP)
    quad(s.mesh, s.get("Gold"), [b.at(x, y, 0.09) for x, y in ((3.7, 0), (0, 3), (-3.7, 0), (0, -3))], UP)


def stadium(
    s: Slots,
    terrain,
    centre,
    axis_x: float,
    open_z: float,
    ground: float,
    inner: float = 43.0,
    rows: int = 20,
    depth: float = 2.0,
    rise_row: float = 1.0,
) -> None:
    """The Panathenaic Stadium's marble tiers in a horseshoe round the arena: straight along both sides from the open
    end in the south, round the curved end (sphendone) in the north, with a colonnade along the top and the two
    pillars of its gate at the open end."""
    m = s.mesh
    seats = s.get("Seats")
    cx, cz = centre
    segs = 20
    # The path round the horseshoe as (point on the centre line of the arena, outward direction).
    path = [(np.array([axis_x, 0.0, open_z]), np.array([1.0, 0.0, 0.0]))]
    for z in np.linspace(open_z, cz, 6)[1:]:
        path.append((np.array([axis_x, 0.0, z]), np.array([1.0, 0.0, 0.0])))
    for k in range(1, segs):
        t = np.pi * k / segs
        path.append((np.array([cx, 0.0, cz]), np.array([np.cos(t), 0.0, np.sin(t)])))
    for z in np.linspace(cz, open_z, 6):
        path.append((np.array([axis_x, 0.0, z]), np.array([-1.0, 0.0, 0.0])))
    outer = inner + rows * depth
    top = ground + 1.4 + rows * rise_row

    def at(k: int, r: float, y: float) -> np.ndarray:
        c, d = path[k]
        return c + d * r + UP * y

    for k in range(len(path) - 1):
        n0, n1 = path[k][1], path[k + 1][1]
        radial = (n0 + n1) / np.linalg.norm(n0 + n1)
        su = float(np.linalg.norm(at(k + 1, inner, 0) - at(k, inner, 0))) / 3.0
        for j in range(rows):
            r0, r1 = inner + j * depth, inner + (j + 1) * depth
            y0, y1 = ground + 1.4 + j * rise_row, ground + 1.4 + (j + 1) * rise_row
            quad(
                m,
                seats,
                (
                    at(k, r0, y0 if j else ground - 1.0),
                    at(k + 1, r0, y0 if j else ground - 1.0),
                    at(k + 1, r0, y1),
                    at(k, r0, y1),
                ),
                -radial,
                ((0, 0.5), (su, 0.5), (su, 1.0), (0, 1.0)) if j else None,
                tile=3.0,
            )
            quad(
                m,
                seats,
                (at(k, r0, y1), at(k + 1, r0, y1), at(k + 1, r1, y1), at(k, r1, y1)),
                UP,
                ((0, 0.0), (su, 0.0), (su, 0.5), (0, 0.5)),
            )
        quad(
            m,
            s.marbleblock,
            (at(k, outer, ground - 2.0), at(k + 1, outer, ground - 2.0), at(k + 1, outer, top + 4.5), at(k, outer, top + 4.5)),
            radial,
            tile=3.0,
        )
        quad(
            m,
            s.marbleblock,
            (
                at(k, outer - 6.0, top + 4.5),
                at(k + 1, outer - 6.0, top + 4.5),
                at(k + 1, outer, top + 4.5),
                at(k, outer, top + 4.5),
            ),
            UP,
            tile=3.0,
        )
        quad(
            m,
            s.ceiling,
            (
                at(k, outer - 6.0, top + 4.0),
                at(k + 1, outer - 6.0, top + 4.0),
                at(k + 1, outer, top + 4.0),
                at(k, outer, top + 4.0),
            ),
            -UP,
            tile=3.0,
        )
        quad(
            m,
            s.frieze,
            (
                at(k, outer - 6.0, top + 3.0),
                at(k + 1, outer - 6.0, top + 3.0),
                at(k + 1, outer - 6.0, top + 4.5),
                at(k, outer - 6.0, top + 4.5),
            ),
            -radial,
            ((0, 0), (su * 2.0, 0), (su * 2.0, 1), (0, 1)),
        )
    # Columns along the top of the tiers, carrying the roof of the gallery.
    for k in range(0, len(path), 2):
        column(s, at(k, outer - 5.0, top), 4.0, 0.35, "ionic", facing=path[k][1])
    # The ends of the tiers at the open end, and the gate's pillars.
    for k, sign in ((0, 1.0), (len(path) - 1, -1.0)):
        normal = np.array([0.0, 0.0, -1.0])
        for j in range(rows):
            r0, r1 = inner + j * depth, inner + (j + 1) * depth
            y1 = ground + 1.4 + (j + 1) * rise_row
            quad(
                m,
                s.marbleblock,
                (at(k, r0, ground - 2.0), at(k, r1, ground - 2.0), at(k, r1, y1), at(k, r0, y1)),
                normal,
                tile=3.0,
            )
        quad(
            m,
            s.marbleblock,
            (at(k, outer - 6.0, top), at(k, outer, top), at(k, outer, top + 4.5), at(k, outer - 6.0, top + 4.5)),
            normal,
            tile=3.0,
        )
        pillar = at(k, inner + 1.8, 0.0)
        b = Basis(pillar, (0.0, 0.0, 1.0))
        cuboid(m, {"side": s.marbleblock, "top": s.marbleblock}, b, -2.2, 2.2, -1.6, 1.6, ground - 1.5, ground + 12.0, tile=3.0)
        prism(m, s.column, pillar, 1.0, 0.9, ground + 12.0, ground + 13.5, 8, v_tile=3.0, cap=True)


def spina(s: Slots, b: Basis, length: float, ground: float) -> None:
    """The low marble kerb of the stadium's spine with a herm at each end."""
    cuboid(
        s.mesh,
        {"side": s.marbleblock, "top": s.get("Plinth")},
        b,
        -length / 2,
        length / 2,
        -3.0,
        3.0,
        ground - 1.0,
        ground + 0.7,
        tile=3.0,
    )
    for a in (-length / 2 - 2.0, length / 2 + 2.0):
        herm(s, b.at(a, 0, ground), b.f)


def herm(s: Slots, foot, facing) -> None:
    """A herm: a square pillar with a bearded head on top."""
    b = Basis(foot, facing)
    cuboid(s.mesh, {"side": s.marbleblock, "top": s.marbleblock}, b, -0.7, 0.7, -0.7, 0.7, -0.8, 4.2, tile=2.0)
    prism(s.mesh, s.column, np.asarray(foot, float), 0.55, 0.5, 4.2, 5.4, 8, v_tile=2.0, cap=True)


def arch(s: Slots, road, d: float, ground: float) -> float:
    """Hadrian's Arch across the road: piers either side, a round arch over the road with its vault, an attic storey
    above with Corinthian columns framing three openings and a pediment over the middle one. Returns its depth."""
    m = s.mesh
    sp = road.spline
    c = sp.point(d)
    c[1] = 0.0
    b = Basis(c, sp.tangent(d))
    half = float(road.barrier_at(d)) + 0.6
    depth, pier, spring, rise = 7.0, 8.0, 12.0, half
    for side in (-1.0, 1.0):
        cuboid(
            m,
            {"side": s.marbleblock, "top": s.marbleblock},
            b,
            -depth / 2,
            depth / 2,
            side * half,
            side * (half + pier),
            ground - 1.5,
            ground + spring + rise + 4.0,
            tile=3.0,
        )
        for a in (-depth / 2 - 0.9, depth / 2 + 0.9):
            column(s, b.at(a, side * (half + pier * 0.55), ground), spring + rise - 1.0, 0.8, "corinthian", facing=b.f)
    angles = np.linspace(0.0, np.pi, 15)
    for k in range(len(angles) - 1):
        t0, t1 = angles[k], angles[k + 1]
        p = [b.at(a, -np.cos(t) * half, ground + spring + np.sin(t) * rise) for a in (-depth / 2, depth / 2) for t in (t0, t1)]
        tm = (t0 + t1) / 2
        quad(m, s.ceiling, (p[0], p[1], p[3], p[2]), -(b.r * -np.cos(tm) + UP * np.sin(tm)), tile=3.0)
        for a, sign in ((-depth / 2, -1.0), (depth / 2, 1.0)):
            y_top = ground + spring + rise + 4.0
            quad(
                m,
                s.marbleblock,
                (
                    b.at(a, -np.cos(t0) * half, ground + spring + np.sin(t0) * rise),
                    b.at(a, -np.cos(t1) * half, ground + spring + np.sin(t1) * rise),
                    b.at(a, -np.cos(t1) * half, y_top),
                    b.at(a, -np.cos(t0) * half, y_top),
                ),
                b.f * sign,
                tile=3.0,
            )
    for side in (-1.0, 1.0):
        quad(
            m,
            s.marbleblock,
            (
                b.at(-depth / 2, side * half, ground - 0.5),
                b.at(depth / 2, side * half, ground - 0.5),
                b.at(depth / 2, side * half, ground + spring),
                b.at(-depth / 2, side * half, ground + spring),
            ),
            -b.r * side,
            tile=3.0,
        )
    base = ground + spring + rise + 4.0
    cuboid(
        m,
        {"side": s.frieze, "top": s.marbleblock},
        b,
        -depth / 2 - 0.6,
        depth / 2 + 0.6,
        -half - pier - 0.6,
        half + pier + 0.6,
        base,
        base + 2.4,
        tile=3.0,
    )
    attic = b
    wide = half + pier
    cuboid(
        m,
        {"side": s.marbleblock, "top": s.marbleblock},
        attic,
        -depth / 2 + 1.2,
        depth / 2 - 1.2,
        -wide * 0.7,
        wide * 0.7,
        base + 2.4,
        base + 12.0,
        tile=3.0,
    )
    for lat in (-wide * 0.62, -wide * 0.22, wide * 0.22, wide * 0.62):
        for a in (-depth / 2 - 0.2, depth / 2 + 0.2):
            column(s, b.at(a, lat, base + 2.4), 9.6, 0.55, "corinthian", facing=b.f)
    entablature(s, b.moved(0, 0), depth + 1.6, wide * 0.5, base + 12.0, 3.0)
    cuboid(
        m,
        {"side": s.marbleblock, "top": s.marbleblock},
        attic,
        -depth / 2 - 0.6,
        depth / 2 + 0.6,
        -wide * 0.72,
        wide * 0.72,
        base + 12.0,
        base + 13.4,
        tile=3.0,
    )
    return depth


def zeus_columns(s: Slots, road, d0: float, d1: float, ground: float, spacing: float = 10.0) -> list:
    """The giant Corinthian columns of the Temple of Olympian Zeus in two rows either side of the road on their
    platform, the outer rows' columns joined by pieces of architrave, and a gap where some have fallen. Returns the
    spots of the fallen columns."""
    m = s.mesh
    sp = road.spline
    barrier = float(road.barrier_at((d0 + d1) / 2))
    rows = (barrier + 4.0, barrier + 12.0)
    height, radius = 26.0, 1.35
    fallen = []
    for k, d in enumerate(np.arange(d0, d1, spacing)):
        for side in (-1.0, 1.0):
            for row, off in enumerate(rows):
                if side < 0 and row == 0 and k % 3 == 1:
                    fallen.append(sp.point(d) + sp.right(d) * side * off)
                    continue
                q = sp.point(d) + sp.right(d) * side * off
                q[1] = ground + 1.2
                column(s, q, height, radius, "corinthian", facing=sp.right(d), sides=10)
    for side in (-1.0, 1.0):
        lo, hi = rows[0] - 3.0, rows[1] + 3.0
        _road_band(
            m, s.marbleblock, road, d0 - 4.0, d1 - spacing + 4.0, side * lo, side * hi, lambda d, b: ground + 1.2, UP, 10.0
        )
        for off, facing in ((lo, -side), (hi, side)):
            _ribbon(m, s.marbleblock, road, d0 - 4.0, d1 - spacing + 4.0, side * off, ground - 1.0, ground + 1.2, facing, 10.0)
    # Architrave pieces still lying on the first columns of the outer row on the right.
    for j in range(3):
        da, db = d0 + j * spacing, d0 + (j + 1) * spacing
        q0 = sp.point(da) + sp.right(da) * rows[1]
        q1 = sp.point(db) + sp.right(db) * rows[1]
        b = Basis((q0 + q1) / 2, q1 - q0)
        cuboid(
            m,
            {"side": s.marbleblock, "top": s.marbleblock, "bottom": s.ceiling},
            b,
            -spacing / 2 - 1.6,
            spacing / 2 + 1.6,
            -1.8,
            1.8,
            ground + 1.2 + height,
            ground + 1.2 + height + 2.6,
            tile=3.0,
        )
    return fallen


def fallen_column(s: Slots, terrain, start, direction, drums: int, radius: float) -> None:
    """A column lying in its drums on the ground, each drum a little out of line."""
    direction = np.asarray(direction, float)
    direction = direction / np.linalg.norm(direction)
    p = np.asarray(start, float)
    for k in range(drums):
        c = p + direction * (k * radius * 2.4)
        c[1] = float(terrain.surface(c[[0, 2]][None])[0]) + radius * 0.85
        axis = direction + np.array([np.sin(k * 1.7) * 0.08, 0.0, np.cos(k * 2.3) * 0.08])
        _side_prism(s.mesh, s.column, c, axis, radius, radius * 1.1, sides=10)


def city_wall(s: Slots, terrain, road, d: float, spans: tuple) -> None:
    """The broken stretch of the city wall beside the trench: lines of big ashlar blocks either side of the road,
    stepping down and breaking off towards the gap."""
    m = s.mesh
    sp = road.spline
    c = sp.point(d)
    t = sp.tangent(d)
    across = sp.right(d)
    for side in (-1.0, 1.0):
        for k, (b0, b1, h) in enumerate(spans):
            q = c + across * side * (b0 + b1) / 2
            q[1] = 0.0
            lo = float(terrain.surface(np.array([c + across * side * b0, c + across * side * b1])[:, [0, 2]]).min())
            b = Basis(q, t)
            cuboid(
                m, {"side": s.ashlar, "top": s.ashlar}, b, -2.6, 2.6, -(b1 - b0) / 2, (b1 - b0) / 2, lo - 1.5, lo + h, tile=3.0
            )
            for j in range(int((b1 - b0) / 4.0)):
                if (j + k) % 2:
                    bb = -(b1 - b0) / 2 + j * 4.0 + 2.0
                    cuboid(
                        m, {"side": s.ashlar, "top": s.ashlar}, b, -2.0, 2.0, bb - 1.6, bb + 1.6, lo + h, lo + h + 1.8, tile=3.0
                    )


def lantern_post(mesh: MeshData, mat, foot, g: float) -> np.ndarray:
    """A wooden post with a glowing lantern on its arm. Returns the lantern's centre."""
    foot = np.asarray(foot, float)
    wood, glow = mesh.slot(mat("Wood")), mesh.slot(mat("Lantern"))
    b = Basis(foot, (1.0, 0.0, 0.0))
    cuboid(mesh, {"side": wood, "top": wood}, b, -0.12 * g, 0.12 * g, -0.12 * g, 0.12 * g, -0.4, 3.0 * g, tile=g)
    lamp = foot + UP * 2.6 * g
    cuboid(
        mesh,
        {"side": glow, "top": wood, "bottom": glow},
        Basis(lamp, (1.0, 0.0, 0.0)),
        -0.22 * g,
        0.22 * g,
        -0.22 * g,
        0.22 * g,
        -0.3 * g,
        0.3 * g,
        tile=g,
    )
    return lamp


def hanging_lantern(mesh: MeshData, mat, centre, g: float) -> None:
    """A lantern hanging under a ceiling on its chain."""
    wood, glow = mesh.slot(mat("Wood")), mesh.slot(mat("Lantern"))
    b = Basis(centre, (1.0, 0.0, 0.0))
    cuboid(
        mesh, {"side": glow, "top": wood, "bottom": glow}, b, -0.3 * g, 0.3 * g, -0.3 * g, 0.3 * g, -0.4 * g, 0.4 * g, tile=g
    )
    cuboid(mesh, {"side": wood}, b, -0.04 * g, 0.04 * g, -0.04 * g, 0.04 * g, 0.4 * g, 2.6 * g, tile=g)
