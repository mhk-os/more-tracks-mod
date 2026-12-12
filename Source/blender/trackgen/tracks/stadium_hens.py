# myoo-ignore: comments-in-file-header
"""Cup final hens. A rigid dress carries the collision; the other parts pivot independently."""
from math import cos, pi, sin

import numpy as np

from ..meshdata import MeshData

WHITE = (1, 0.96, 0.84)
CREAM = (1, 0.78, 0.43)
HONEY = (0.92, 0.42, 0.075)
BILL = (1, 0.32, 0.012)
COMB = (0.85, 0.018, 0.04)
INK = (0.017, 0.009, 0.036)
KITS = {"Red": (0.94, 0.018, 0.03), "Blue": (0.018, 0.14, 1), "Ref": INK}


def _oval(mesh: MeshData, centre: tuple, radii: tuple, colour: tuple, sides: int = 6, rings: int = 3) -> None:
    """Ellipsoid with smooth normals and single pole vertices."""
    bottom = mesh.vertex(np.add(centre, (0, -radii[1], 0)), (0, -1, 0), col=colour)
    top = mesh.vertex(np.add(centre, (0, radii[1], 0)), (0, 1, 0), col=colour)
    for j in range(1, rings):
        lat = pi * (j / rings - 0.5)
        start = len(mesh.v)
        for i in range(sides):
            a = 2 * pi * i / sides
            d = np.array([sin(a) * cos(lat), sin(lat), cos(a) * cos(lat)])
            n = d / radii
            mesh.vertex(centre + radii * d, n / np.linalg.norm(n), col=colour)
        for i in range(sides):
            a, b = start + i, start + (i + 1) % sides
            if j == 1:
                mesh.tri(0, bottom, b, a)
            else:
                mesh.quad(0, a - sides, b - sides, b, a)
            if j == rings - 1:
                mesh.tri(0, a, b, top)


def _dress(mesh: MeshData, colour: tuple) -> None:
    # The two extreme rings average 0.925, the original player's collider centre.
    trim = WHITE if colour != INK else (1, 0.8, 0.02)
    bands = ((0.445, 0.46, 0.49, 0.45, colour), (0.49, 0.45, 0.54, 0.43, trim),
             (0.54, 0.43, 0.82, 0.29, colour), (0.82, 0.29, 0.88, 0.30, trim),
             (0.88, 0.30, 1.08, 0.34, colour), (1.08, 0.34, 1.19, 0.25, trim),
             (1.19, 0.25, 1.405, 0.17, CREAM))
    for lo, r, hi, s, tint in bands:
        start = len(mesh.v)
        for i in range(16):
            a = i * pi / 8
            n = np.array([sin(a), (r - s) / (hi - lo), cos(a)])
            n /= np.linalg.norm(n)
            for y, radius in ((lo, r), (hi, s)):
                if y < 0.8 and i % 2:
                    radius *= 0.91
                mesh.vertex((radius * sin(a), y, radius * cos(a)), n, col=tint)
        for i in range(16):
            a, b = start + i * 2, start + (i + 1) % 16 * 2
            mesh.quad(0, a, b, b + 1, a + 1)
    _oval(mesh, (0, 0.55, 0), (0.37, 0.1, 0.37), INK)
    _oval(mesh, (0, 0.995, 0.325), (0.085, 0.09, 0.032), trim)


def _head(mesh: MeshData) -> None:
    _oval(mesh, (0, 0, 0), (0.354, 0.31, 0.319), CREAM, 10, 6)
    for side in (-1, 1):
        _oval(mesh, (side * 0.154, 0.058, 0.226), (0.154, 0.176, 0.127), WHITE, 8, 4)
        _oval(mesh, (side * 0.134, 0.052, 0.334), (0.065, 0.097, 0.045), INK, 6, 4)
        _oval(mesh, (side * 0.134 - 0.014, 0.086, 0.37), (0.024, 0.026, 0.016), WHITE, 5)
        _oval(mesh, (side * 0.256, -0.084, 0.19), (0.086, 0.053, 0.052), HONEY)
    _oval(mesh, (0, -0.205, 0.244), (0.089, 0.135, 0.077), COMB)
    _oval(mesh, (0, -0.125, 0.347), (0.144, 0.059, 0.149), HONEY)
    _oval(mesh, (0, -0.073, 0.356), (0.179, 0.066, 0.177), BILL, 8, 4)
    for z, h in ((-0.18, 0.295), (0, 0.357), (0.15, 0.309)):
        _oval(mesh, (0, h, z), (0.075, 0.129, 0.108), COMB, 6, 4)


def _wing(mesh: MeshData) -> None:
    _oval(mesh, (0, -0.167, 0), (0.124, 0.263, 0.181), HONEY, 8, 4)
    for z in (-0.11, 0, 0.11):
        _oval(mesh, (0, -0.348, z), (0.08, 0.217 - abs(z) * 0.58, 0.087), CREAM)


def _boot(mesh: MeshData) -> None:
    _oval(mesh, (0, -0.202, 0), (0.085, 0.306, 0.085), BILL, 6, 4)
    _oval(mesh, (0, -0.35, 0), (0.096, 0.148, 0.096), WHITE)
    _oval(mesh, (0, -0.464, 0.055), (0.128, 0.096, 0.198), INK, 8, 4)
    _oval(mesh, (0, -0.422, 0.12), (0.113, 0.065, 0.054), WHITE)


def models(ctx, size: str, scale: float) -> None:
    """FBX model movers use the mesh's own scale, unlike prefab movers."""
    def part(label: str) -> MeshData:
        mesh = MeshData(size + label, [ctx.world.track.mat("CarPaint")])
        ctx.models.setdefault("sd_movers", []).append(mesh)
        return mesh

    for kit, colour in KITS.items():
        if kit != "Ref" or size == "Match":
            mesh = part(kit)
            _dress(mesh, colour)
            mesh.v = np.asarray(mesh.v) * scale
    for label, draw in (("Head", _head), ("Wing", _wing), ("Boot", _boot)):
        mesh = part(label)
        draw(mesh)
        mesh.v = np.asarray(mesh.v) * scale
