# myoo-ignore: comments-in-file-header
"""Extract the Stadium rig and kit atlas from the local MHK 2 driver, without loading either project in Unity.

python3 Source/blender/stadium_player.py ../mhk-os-mhk2-mod   (NumPy, SciPy, Pillow)
The two outputs are checked in. Building the track itself needs only Blender and the More Tracks project.
"""
import argparse
import re
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent
STADIUM = HERE.parents[1] / 'Packages/org.mhkose.mod.moretracks/Tracks/moretracks_stadium'


def _driver(folder: Path) -> tuple:
    """Follow the prefab's skinned mesh reference, not the first mesh (a kart part) in the serialized asset."""
    prefab = (folder / 'moorhuhn.prefab').read_text(encoding='utf-8')
    mesh_id = int(re.search(r'm_Mesh: \{fileID: (-?\d+)', prefab)[1])
    data = (folder / 'moorhuhn_models.asset').read_bytes()
    # Unity 6000.6 serialized file v23: big-endian header, little-endian object directory and payload.
    start, = struct.unpack_from('>Q', data, 32)
    entry = data.index(struct.pack('<q', mesh_id), 0, start)
    offset, length = struct.unpack_from('<QI', data, entry + 8)
    mesh = memoryview(data)[start + offset:start + offset + length]
    if mesh[44:65] != b'moorhuhn_mesh4_driver':
        raise ValueError('Expected the MHK 2 driver mesh')
    # One SubMesh, four empty blend shape vectors, then inverse bind matrices and per-bone bounds.
    submeshes, _, indices, _, _, _, count = struct.unpack_from('<7I', mesh, 68)
    binds, = struct.unpack_from('<I', mesh, 136)
    matrices = np.frombuffer(mesh, '<f4', 16 * binds, 140).reshape(-1, 4, 4)
    cursor = 140 + 64 * binds + 8
    bounds, = struct.unpack_from('<I', mesh, cursor)
    cursor += 4 + 24 * bounds + 12
    size, = struct.unpack_from('<I', mesh, cursor)
    if submeshes != 1 or size != indices * 2:
        raise ValueError('Expected one 16-bit triangle buffer')
    faces = np.frombuffer(mesh, '<u2', indices, cursor + 4).reshape(-1, 3)
    cursor += 4 + size
    vertices, channels = struct.unpack_from('<II', mesh, cursor)
    layout = np.frombuffer(mesh, 'u1', 4 * channels, cursor + 8).reshape(-1, 4)
    # Position and normal, UV0, then skin weights and indices. Streams are 16-byte aligned.
    if vertices != count or layout[layout[:, 3] != 0].tolist() != [
        [0, 0, 0, 3], [0, 12, 0, 3], [1, 0, 0, 4], [2, 0, 0, 4], [2, 16, 10, 4]
    ]:
        raise ValueError('Unexpected driver vertex streams')
    cursor += 12 + channels * 4
    geometry = np.frombuffer(mesh, '<f4', count * 6, cursor).reshape(-1, 6)
    cursor += (24 * count + 15) // 16 * 16
    uv = np.frombuffer(mesh, '<f4', count * 4, cursor).reshape(-1, 4)[:, :2].copy()
    skin = np.frombuffer(mesh, '<f4', count * 8, cursor + count * 16).reshape(-1, 8)
    bone = skin[:, 4:].view('<i4')[np.arange(count), skin[:, :4].argmax(axis=1)]
    # The prefab's frame_0 maps bind-space (-Y, Z, -X) to right, up and forward.
    frame = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], dtype=np.float32)
    joints = np.linalg.inv(matrices)[:, :3, 3] @ frame.T
    return geometry[:, :3] @ frame.T, geometry[:, 3:] @ frame.T, uv, faces, bone, joints


def _stand(p: np.ndarray, n: np.ndarray, hip: np.ndarray, side: int) -> None:
    """Unfold a seated leg about its hip. Blend out the rotation at the ankle to keep the webbed foot flat."""
    turn = Rotation.from_euler('x', 55, degrees=True).as_matrix()
    ankle = np.array([side * 0.14, 0.20, 0.208])
    delta = turn @ (ankle - hip) + hip - ankle
    weight = np.clip((p[:, 2:3] - 0.070) / 0.104, 0, 1)
    # The heel curves back past the ankle. Keep the sole rigid as well as the toes.
    weight[p[:, 1] < 0.175] = 1
    p[:] = ((p - hip) @ turn.T + hip) * (1 - weight) + (p + delta) * weight
    n[:] = n @ turn.T * (1 - weight) + n * weight
    n /= np.linalg.norm(n, axis=1, keepdims=True)


def _parts(folder: Path) -> dict:
    p, n, uv, faces, bone, joints = _driver(folder)
    # Keep each UV island intact. In particular the shoulder seam and neck share skin weights with the body.
    graph = coo_matrix((np.ones(faces.size), (faces.ravel(), faces[:, [1, 2, 0]].ravel())), shape=(len(p), len(p)))
    count, islands = connected_components(graph, directed=False)
    groups = {name: [] for name in ('Body', 'Head', 'WingL', 'WingR', 'FootL', 'FootR')}
    for i in range(count):
        bones = set(bone[islands == i])
        if bones & {21, 22, 25}:
            part = 'Body'
        elif bones & {38, 41}:
            part = 'FootL' if 38 in bones else 'FootR'
        elif bones & {44, 49}:
            part = 'WingL' if 44 in bones else 'WingR'
        else:
            part = 'Head'
        groups[part].append(i)

    # Leave a wrap gutter at both edges of the original sheet. The kits use the other half of the atlas.
    uv[:, 0] = (uv[:, 0] + 1 / 16) / 2
    pivots = {'Head': 4, 'WingL': 30, 'WingR': 34, 'FootL': 23, 'FootR': 26}
    out = {}
    for name, ids in groups.items():
        triangles = faces[np.isin(islands[faces[:, 0]], ids)]
        # Drop the backs of the eyeballs inside the lids and the belly behind the dress.
        if name == 'Head':
            hidden = np.isin(bone[triangles[:, 0]], (5, 17)) & (p[triangles, 2].max(axis=1) < 0.20)
            triangles = triangles[~hidden]
        if name == 'Body':
            heights = p[triangles, 1]
            triangles = triangles[(heights.min(axis=1) < 0.20) | (heights.max(axis=1) > 0.48)]
        indices, remap = np.unique(triangles.ravel(), return_inverse=True)
        vertices, normals = p[indices], n[indices]
        if name != 'Body':
            pivot = joints[pivots[name]]
            if name.startswith('Foot'):
                _stand(vertices, normals, pivot, -1 if name == 'FootL' else 1)
            out[name + 'Pivot'] = pivot
        out[name] = np.column_stack((vertices, normals, uv[indices]))
        out[name + 'Faces'] = remap.reshape(-1, 3).astype(np.uint16)
    return out


def _atlas(sheet: Path) -> Image.Image:
    """The driver's own colours alongside two striped sports dresses with a cup star on each breast."""
    atlas = Image.new('RGB', (512, 256))
    with Image.open(sheet) as image:
        atlas.paste(image, (16, 0))
        atlas.paste(image.crop((240, 0, 256, 256)), (0, 0))
        atlas.paste(image.crop((0, 0, 16, 256)), (272, 0))
    draw = ImageDraw.Draw(atlas)
    for top, colour in ((0, (230, 29, 45)), (128, (24, 93, 229))):
        # UV seam down the side. A dark pleat under each arm and a pair of white stripes along the hem.
        for x in range(288, 512):
            u = (x - 304) / 192
            shade = 0.92 - 0.06 * np.cos(u * 24 * np.pi) - 0.09 * np.cos(u * 4 * np.pi)
            draw.line((x, top, x, top + 127), tuple(round(c * shade) for c in colour))
        for y, width in ((16, 10), (67, 4), (97, 3), (105, 5)):
            draw.line((288, top + y, 511, top + y), (255, 247, 220), width)
        star = []
        for i in range(10):
            angle, r = i * np.pi / 5, 7 if i % 2 == 0 else 3
            star.append((343 + r * np.sin(angle), top + 44 - r * np.cos(angle) * 1.65))
        draw.polygon(star, (255, 227, 86))
    return atlas


def main() -> None:
    """Regenerate the two track-local source assets."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mhk2', type=Path)
    package = parser.parse_args().mhk2 / 'Packages/org.mhkose.mod.mhk2'
    parts = _parts(package / 'Characters/moorhuhn')
    atlas = _atlas(package / 'Shared/Textures/moorhuhn_sheet.png')
    np.savez_compressed(HERE / 'stadium_player.npz', **parts)
    atlas.save(STADIUM / 'Textures/sd_player.jpg', quality=97, subsampling=0)


if __name__ == '__main__':
    main()
