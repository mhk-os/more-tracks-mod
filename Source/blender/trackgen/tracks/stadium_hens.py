# myoo-ignore: comments-in-file-header
"""MHK 2's driver in the two Stadium kits. The torso and dress carry the solid box together."""
from copy import copy
from functools import cache
from math import cos, pi, sin
from pathlib import Path

import numpy as np

from ..meshdata import MeshData


# Height, half width, front and back of the dress in the driver's standing pose. The back flares over the tail.
_DRESS = ((0.16, 0.306, 0.292, -0.356), (0.23, 0.270, 0.264, -0.324), (0.36, 0.212, 0.222, -0.287),
          (0.42, 0.201, 0.220, -0.275), (0.47, 0.181, 0.204, -0.269), (0.54, 0.154, 0.180, -0.107),
          (0.596, 0.113, 0.152, -0.002), (0.628, 0.060, 0.143, 0.028))


def _dress(mesh: MeshData, top: int) -> None:
    """Wrap the kit's half of sd_player around the body, with the seam under the left wing."""
    sides = 16
    for row, (y, width, front, back) in enumerate(_DRESS):
        start = len(mesh.v)
        lower, upper = _DRESS[max(0, row - 1)], _DRESS[min(row + 1, len(_DRESS) - 1)]
        for i in range(sides + 1):
            a = (i / sides - 0.25) * 2 * pi
            x, z = sin(a), cos(a)
            fold = 1 - max(0, 0.36 - y) * (i % 2) * 0.36
            depth = (front - back) / 2
            p = (width * x * fold, y, (front + back) / 2 + depth * z * fold)
            slope = (lower[1] - upper[1]) * x * x + (lower[2 if z >= 0 else 3] - upper[2 if z >= 0 else 3]) * z
            n = np.array([x, slope / (upper[0] - lower[0]), z * width / depth])
            v = (y - _DRESS[0][0]) / (_DRESS[-1][0] - _DRESS[0][0])
            uv = ((304 + 192 * i / sides) / 512, 1 - (top + 112 - 96 * v) / 256)
            mesh.vertex(p, n / np.linalg.norm(n), uv)
        if row:
            for i in range(start, start + sides):
                mesh.quad(0, i - sides - 1, i - sides, i + 1, i)


@cache
def rig() -> tuple[dict[str, MeshData], dict[str, np.ndarray]]:
    """Centre each part on its joint and keep the original collider centre, 0.925 above the turf."""
    meshes, pivots = {}, {}
    with np.load(Path(__file__).parents[2] / 'stadium_player.npz') as data:
        for label in ('Red', 'Blue', 'Head', 'WingL', 'WingR', 'FootL', 'FootR'):
            source = 'Body' if label in ('Red', 'Blue') else label
            mesh = MeshData(label, ['SD_Player'])
            for v in data[source]:
                mesh.vertex(v[:3], v[3:6], v[6:])
            for face in data[source + 'Faces']:
                mesh.tri(0, *face)
            if source == 'Body':
                _dress(mesh, 0 if label == 'Red' else 128)
            else:
                pivots[label] = data[source + 'Pivot']
            mesh.v = np.asarray(mesh.v)
            meshes[label] = mesh

    # Unity centres the wall on the renderer bounds, not on the mover's transform.
    body = meshes['Red'].v
    centre = (body.min(axis=0) + body.max(axis=0)) / 2
    floor = min(meshes[foot].v[:, 1].min() for foot in ('FootL', 'FootR'))
    factor = 0.925 / (centre[1] - floor)
    origin = np.array([centre[0], floor, centre[2]])
    for label, mesh in meshes.items():
        mesh.v = (mesh.v - pivots.get(label, origin)) * factor
        if label in pivots:
            pivots[label] = (pivots[label] - origin) * factor
    return meshes, pivots


def models(ctx, size: str, scale: float) -> None:
    """FBX movers carry their own scale. Share each size across the teams, including their keepers."""
    meshes, _ = rig()
    movers = ctx.models.setdefault('sd_movers', [])
    for part in meshes.values():
        mesh = copy(part)
        mesh.name = size + part.name
        mesh.v = part.v * scale
        movers.append(mesh)
