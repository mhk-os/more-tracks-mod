# myoo-ignore: comments-in-file-header
"""Turn the Meshy GLBs into game-ready FBX props for Unity (run inside Blender).

    blender -b --factory-startup -P optimize_props.py -- <props.json> <glb dir> <mod project root> [prop ...]

Per prop: join the meshes, scale to the real height, put the origin at the bottom centre and export an FBX without
materials (the Unity side makes MHK/Lit materials) plus the base colour texture as a JPEG at the budgeted size. A prop
over its triangle budget is decimated, cleaned of degenerate and inside-out faces, unwrapped afresh and gets
the original model's colour baked onto the new UVs, because the Meshy UV atlas does not survive the collapse of edges
across its seams. A prop within budget keeps its own UVs and texture. A prop's "repairs" in props.json mend faces
the model got wrong before anything else (see repair()).
Props go to the Models and Textures folders of their track ("track" in props.json, Tulip Valley without one), named
by their stem: the prop's name, or "tv_" and the name for Tulip Valley's own props.
Writes report.json next to props.json with the triangle counts before and after and the size of each prop. Prop
names after the mod root limit the run to those props and update their entries in the existing report.json.
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform


def triangles(obj: bpy.types.Object) -> int:
    obj.data.calc_loop_triangles()
    return len(obj.data.loop_triangles)


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def select_only(active: bpy.types.Object, *others: bpy.types.Object) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for o in (active, *others):
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def import_joined(glb: Path) -> bpy.types.Object:
    bpy.ops.import_scene.gltf(filepath=str(glb))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    select_only(meshes[0], *meshes[1:])
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    obj.parent = None
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o, do_unlink=True)
    return obj


def decimate(obj: bpy.types.Object, budget: int) -> None:
    mod = obj.modifiers.new("Decimate", "DECIMATE")
    mod.decimate_type = "COLLAPSE"
    mod.ratio = budget / triangles(obj)
    mod.use_collapse_triangulate = True
    select_only(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def weld(obj: bpy.types.Object, size: float) -> None:
    """Merge the vertices that glTF split at UV seams and other borders between parts that touch."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-6)
    bm.to_mesh(obj.data)
    bm.free()


def remesh(obj: bpy.types.Object, size: float) -> None:
    """Rebuild `obj` as one closed voxel surface, which drops the hidden insides of overlapping parts."""
    mod = obj.modifiers.new("Remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = size / 200
    select_only(obj)
    bpy.ops.object.modifier_apply(modifier=mod.name)


def drop_hidden(obj: bpy.types.Object, size: float) -> None:
    """Weld `obj` and delete the faces that none of the LOOKS directions sees, the hidden insides of overlapping
    parts, so the decimation spends their triangles on the visible surface."""
    weld(obj, size)
    tree = surface_tree(obj.data)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    hidden = []
    for f in bm.faces:
        centre = f.calc_center_median()
        if not visible(tree, [centre, *(centre.lerp(v.co, 0.6) for v in f.verts)], size):
            hidden.append(f)
    bmesh.ops.delete(bm, geom=hidden, context="FACES")
    bm.to_mesh(obj.data)
    bm.free()


def surface_samples(mesh: bpy.types.Mesh, count: int, rng: np.random.Generator) -> list[Vector]:
    """`count` points spread evenly over the surface of `mesh`."""
    corners = triangle_corners(mesh)
    area = np.linalg.norm(np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]), axis=1)
    picked = corners[rng.choice(len(corners), count, p=area / area.sum())]
    r = np.sqrt(rng.random(count))
    s = rng.random(count)
    weights = np.stack([1 - r, r * (1 - s), r * s], axis=1)
    return [Vector(p) for p in (picked * weights[:, :, None]).sum(1).tolist()]


LOOKS = [Vector(d).normalized() for d in ((0, 0, 1), (1, 0, 0.3), (-1, 0, 0.3), (0, 1, 0.3), (0, -1, 0.3),
                                          (0.7, 0.7, -0.4), (-0.7, -0.7, -0.4), (0.7, -0.7, -0.4), (-0.7, 0.7, -0.4))]


def visible(tree: BVHTree, points: list[Vector], size: float) -> list[Vector]:
    """The `points` on the surface in `tree` that see the open sky in at least one of the LOOKS directions."""
    return [p for p in points if any(tree.ray_cast(p + d * size * 1e-3, d)[0] is None for d in LOOKS)]


def bounds(mesh: bpy.types.Mesh) -> np.ndarray:
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    return np.concatenate([co.min(0), co.max(0)])


def diagonal(obj: bpy.types.Object) -> float:
    box = bounds(obj.data)
    return float(np.linalg.norm(box[3:] - box[:3]))


def deviation(source: bpy.types.Mesh, source_tree: BVHTree, mesh: bpy.types.Mesh, size: float) -> float:
    """Percentage of surface where `mesh` and `source` disagree, the worse of both ways, so holes in `mesh` count as
    well as parts that stick out of `source`. Two surfaces disagree at a point when they lie more than 1% of `size`
    apart or face away from each other there, which also catches holes in thin parts that show the inside. Only the
    visible part of `source` counts, the insides of overlapping parts may go. A mesh whose bounding box shrank or grew
    by more than 5% of `size` (it would come out at another scale) does not count at all."""
    limit = size * 0.01
    if np.abs(bounds(mesh) - bounds(source)).max() > limit * 5:
        return math.inf
    rng = np.random.default_rng(1)
    tree = surface_tree(mesh)

    def off(points: list[Vector], here: BVHTree, there: BVHTree) -> float:
        bad = 0
        for p in points:
            _, normal, _, _ = here.find_nearest(p)
            _, other, _, dist = there.find_nearest(p)
            bad += dist > limit or normal.dot(other) < 0
        return bad / len(points)

    shown = visible(source_tree, surface_samples(source, 5000, rng), size)
    return max(off(shown, source_tree, tree), off(surface_samples(mesh, 5000, rng), tree, source_tree)) * 100


def surface_hit(tree: BVHTree, p: Vector, n: Vector, reach: float) -> tuple[Vector, int] | None:
    """The closest point of the surface in `tree` straight out or in from `p` along `n`, within `reach`, where the
    surface faces the same way as `n`, with its triangle index."""
    best, best_dist = None, math.inf
    for d in (n, -n):
        loc, normal, index, dist = tree.ray_cast(p - d * reach * 0.002, d, reach)
        if loc is not None and dist < best_dist and normal.dot(n) > 0:
            best, best_dist = (loc, index), dist
    return best


def clean(obj: bpy.types.Object, source: BVHTree, size: float) -> tuple[int, int]:
    """Drop degenerate faces and loose parts, pull vertices that strayed off the original surface back onto it and
    turn faces that ended up inside out.

    Returns how many vertices were pulled back and how many faces were turned.
    """
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.dissolve_degenerate(bm, dist=size * 1e-5, edges=bm.edges[:])
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    pulled = 0
    for v in bm.verts:
        hit, _, _, dist = source.find_nearest(v.co)
        if hit is not None and dist > size * 0.01:
            v.co = hit
            pulled += 1
    bm.normal_update()
    reach = size * 0.05
    flipped = [f for f in bm.faces if surface_hit(source, f.calc_center_median(), f.normal, reach) is None
               and surface_hit(source, f.calc_center_median(), -f.normal, reach) is not None]
    bmesh.ops.reverse_faces(bm, faces=flipped)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    return pulled, len(flipped)


def shade(obj: bpy.types.Object) -> None:
    """Replace the imported custom normals, which do not fit the decimated surface, with smooth-by-angle shading."""
    select_only(obj)
    if obj.data.has_custom_normals:
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50))


def unwrap(obj: bpy.types.Object, size: int) -> None:
    """Give `obj` a single fresh UV layer of non-overlapping islands with a few texels between them."""
    while obj.data.uv_layers:
        obj.data.uv_layers.remove(obj.data.uv_layers[0])
    obj.data.uv_layers.new(name="UVMap")
    select_only(obj)
    margin = 4 / size
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), margin_method="FRACTION", island_margin=margin,
                             area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(rotate=True, margin_method="FRACTION", margin=margin, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")


def base_color_image(obj: bpy.types.Object) -> bpy.types.Image | None:
    for slot in obj.material_slots:
        tree = slot.material.node_tree if slot.material else None
        for node in tree.nodes if tree else []:
            if node.type == "TEX_IMAGE" and node.image and any(l.to_socket.name == "Base Color" for l in node.outputs[0].links):
                return node.image
    return None


def triangle_corners(mesh: bpy.types.Mesh) -> np.ndarray:
    """Corner positions (n, 3, 3) of the triangles of `mesh`, in the order of `mesh.loop_triangles`."""
    mesh.calc_loop_triangles()
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get("co", co)
    verts = np.empty(len(mesh.loop_triangles) * 3, np.int32)
    mesh.loop_triangles.foreach_get("vertices", verts)
    return co.reshape(-1, 3)[verts.reshape(-1, 3)]


def triangle_arrays(mesh: bpy.types.Mesh) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Corner positions (n, 3, 3), corner UVs of the active layer (n, 3, 2) and normals (n, 3) of the triangles of
    `mesh`."""
    corners = triangle_corners(mesh)
    count = len(corners)
    loops = np.empty(count * 3, np.int32)
    mesh.loop_triangles.foreach_get("loops", loops)
    normals = np.empty(count * 3, np.float32)
    mesh.loop_triangles.foreach_get("normal", normals)
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers.active.data.foreach_get("uv", uv)
    return corners, uv.reshape(-1, 2)[loops].reshape(-1, 3, 2), normals.reshape(-1, 3)


def surface_tree(mesh: bpy.types.Mesh) -> BVHTree:
    """BVH over the triangles of `mesh`, indexed like `mesh.loop_triangles`."""
    corners = triangle_corners(mesh).reshape(-1, 3)
    return BVHTree.FromPolygons(corners.tolist(), np.arange(len(corners)).reshape(-1, 3).tolist(), all_triangles=True)


def barycentric(p: np.ndarray, tri: np.ndarray) -> np.ndarray:
    """Barycentric weights (n, 3) of points `p` (n, d) in triangles `tri` (n, 3, d), clamped into the triangle."""
    v0, v1, v2 = tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0], p - tri[:, 0]
    d00, d01, d11 = (v0 * v0).sum(1), (v0 * v1).sum(1), (v1 * v1).sum(1)
    d20, d21 = (v2 * v0).sum(1), (v2 * v1).sum(1)
    den = d00 * d11 - d01 * d01
    den[den == 0] = 1
    v = (d11 * d20 - d01 * d21) / den
    w = (d00 * d21 - d01 * d20) / den
    weights = np.clip(np.stack([1 - v - w, v, w], axis=1), 0, None)
    return weights / np.maximum(weights.sum(1, keepdims=True), 1e-12)


def rasterise(uv: np.ndarray, res: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Texels of a `res` square image whose centres fall in the UV triangles `uv` (n, 3, 2).

    Returns the texel indices, the triangle of each texel and its barycentric weights there.
    """
    pixels, tris, weights = [], [], []
    px = uv * res
    for t, tri in enumerate(px):
        a, b, c = tri
        area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(area) < 1e-9:
            continue
        (lo_x, lo_y), (hi_x, hi_y) = tri.min(0), tri.max(0)
        xs = np.arange(max(int(lo_x - 0.5), 0), min(int(hi_x + 0.5), res - 1) + 1)
        ys = np.arange(max(int(lo_y - 0.5), 0), min(int(hi_y + 0.5), res - 1) + 1)
        gx, gy = np.meshgrid(xs, ys)
        gx, gy = gx.ravel(), gy.ravel()
        cx, cy = gx + 0.5, gy + 0.5
        w1 = ((cx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (cy - a[1])) / area
        w2 = ((b[0] - a[0]) * (cy - a[1]) - (cx - a[0]) * (b[1] - a[1])) / area
        w0 = 1 - w1 - w2
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue
        pixels.append(gy[inside] * res + gx[inside])
        tris.append(np.full(inside.sum(), t, np.int64))
        weights.append(np.stack([w0[inside], w1[inside], w2[inside]], axis=1))
    return np.concatenate(pixels), np.concatenate(tris), np.concatenate(weights)


def source_pixels(img: bpy.types.Image, res: int) -> np.ndarray:
    """The stored (sRGB) RGB values of `img` as an (h, w, 3) array, box-filtered down to `res` when larger."""
    if img.size[0] > res:
        img = img.copy()
        img.scale(res, res)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    return px.reshape(h, w, 4)[:, :, :3]


def sample(pixels: np.ndarray, uv: np.ndarray) -> np.ndarray:
    """Bilinear lookup of `pixels` at `uv` (n, 2), repeating outside the unit square."""
    h, w = pixels.shape[:2]
    x = (uv[:, 0] % 1) * w - 0.5
    y = (uv[:, 1] % 1) * h - 0.5
    x0, y0 = np.floor(x), np.floor(y)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    x0, y0 = x0.astype(np.int64) % w, y0.astype(np.int64) % h
    x1, y1 = (x0 + 1) % w, (y0 + 1) % h
    top = pixels[y0, x0] * (1 - fx) + pixels[y0, x1] * fx
    bottom = pixels[y1, x0] * (1 - fx) + pixels[y1, x1] * fx
    return top * (1 - fy) + bottom * fy


def dilate(rgb: np.ndarray, filled: np.ndarray, steps: int) -> None:
    """Grow the filled texels of `rgb` outwards by `steps` texels and give the rest their mean colour."""
    for _ in range(steps):
        if filled.all():
            break
        acc = np.zeros_like(rgb)
        cnt = np.zeros(filled.shape, np.float32)
        for axis, shift in ((0, 1), (0, -1), (1, 1), (1, -1)):
            acc += np.roll(rgb * filled[:, :, None], shift, axis)
            cnt += np.roll(filled, shift, axis)
        grow = ~filled & (cnt > 0)
        rgb[grow] = acc[grow] / cnt[grow][:, None]
        filled |= grow
    rgb[~filled] = rgb[filled].mean(0)


def transfer(source: bpy.types.Object, tree: BVHTree, target: bpy.types.Object, size: int,
             extent: float) -> bpy.types.Image:
    """Copy the base colour of `source` onto the UVs of `target` at twice `size`, then halve it.

    Each texel takes the colour of the closest front-facing source surface along its normal, looking both outwards
    and inwards, so details that stand out of or sink into the decimated surface land on the right spot. A texel
    without such a hit takes the colour of the nearest source point.
    """
    res = size * 2
    src_corners, src_uv, _ = triangle_arrays(source.data)
    pixels = source_pixels(base_color_image(source), res)
    corners, uv, normals = triangle_arrays(target.data)
    texels, tris, weights = rasterise(uv, res)
    points = (corners[tris] * weights[:, :, None]).sum(1).tolist()
    dirs = normals[tris].tolist()
    reach = extent * 0.05
    hit_at = np.empty((len(texels), 3), np.float32)
    hit_tri = np.empty(len(texels), np.int64)
    for i, (p, n) in enumerate(zip(points, dirs)):
        p = Vector(p)
        best = surface_hit(tree, p, Vector(n), reach)
        if best is None:
            loc, _, index, _ = tree.find_nearest(p)
            best = (loc, index)
        hit_at[i] = best[0]
        hit_tri[i] = best[1]
    bary = barycentric(hit_at, src_corners[hit_tri])
    colour = sample(pixels, (src_uv[hit_tri] * bary[:, :, None]).sum(1))
    rgb = np.zeros((res * res, 3), np.float32)
    filled = np.zeros(res * res, bool)
    rgb[texels] = colour
    filled[texels] = True
    rgb, filled = rgb.reshape(res, res, 3), filled.reshape(res, res)
    dilate(rgb, filled, 32)
    rgb = rgb.reshape(size, 2, size, 2, 3).mean((1, 3))
    image = bpy.data.images.new(f"{target.name}_baked", size, size, alpha=False)
    image.pixels.foreach_set(np.concatenate([rgb, np.ones((size, size, 1), np.float32)], axis=2).ravel())
    return image


def save_jpeg(img: bpy.types.Image, out: Path, size: int) -> None:
    if tuple(img.size) != (size, size):
        img.scale(size, size)
    img.file_format = "JPEG"
    img.save(filepath=str(out), quality=88, save_copy=True)


REPAIR_TOLERANCE = 0.03  # metres between a repair's corner and the model's vertex it names


def repair(obj: bpy.types.Object, fixes: dict, place: Matrix) -> None:
    """Mends faces a Meshy model got wrong, from the prop's "repairs" in props.json, with corners in metres in the
    placed frame (as the exported FBX has them). Each "drop" triangle is removed. Each "fill" triangle is added on
    vertices the model has, facing like the face beside it that shares 2 of its corners and using its material. Its
    UVs either carry that face's mapping on across the shared edge ("extend") or turn it about the shared edge's middle
    ("mirror"). Mirroring keeps a regular pattern such as bricks where the texture holds nothing beyond the face."""
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    at = {v: place @ v.co for v in bm.verts}

    def near(v: bmesh.types.BMVert, p: Vector) -> bool:
        return (at[v] - p).length < REPAIR_TOLERANCE

    for tri in fixes.get("drop", []):
        corners = [Vector(p) for p in tri]
        doomed = [f for f in bm.faces if len(f.verts) == 3 and all(any(near(v, p) for v in f.verts) for p in corners)]
        if not doomed:
            raise RuntimeError(f"no face at {tri} to drop")
        bmesh.ops.delete(bm, geom=doomed, context="FACES_ONLY")
    for fill in fixes.get("fill", []):
        corners = [Vector(p) for p in fill["corners"]]
        normal = (corners[1] - corners[0]).cross(corners[2] - corners[0]).normalized()
        beside = [f for f in bm.faces if sum(any(near(v, p) for v in f.verts) for p in corners) == 2
                  and abs(f.normal.dot(normal)) > 0.98]
        if not beside:
            raise RuntimeError(f"no face beside {fill['corners']}")
        # The largest such face, since slivers along the same edge map their texture poorly.
        side = max(beside, key=lambda f: f.calc_area())
        loops = list(side.loops)
        shared = [next((l.vert for l in loops if near(l.vert, p)), None) for p in corners]
        verts = [v if v is not None else next(w for w in bm.verts if near(w, p)) for v, p in zip(shared, corners)]
        if normal.dot(side.normal) < 0:
            verts.reverse()
            corners.reverse()
            shared.reverse()
        face = bm.faces.new(verts)
        face.material_index = side.material_index
        face.smooth = side.smooth
        a, b, c = (at[l.vert] for l in loops)
        ua, ub, uc = (l[uv].uv.to_3d() for l in loops)
        middle = sum((p for p, v in zip(corners, shared) if v is not None), Vector()) / 2
        for loop, p in zip(face.loops, corners):
            q = 2 * middle - p if fill["uv"] == "mirror" else p
            loop[uv].uv = barycentric_transform(q, a, b, c, ua, ub, uc).to_2d()
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def placement(mesh: bpy.types.Mesh, height: float) -> Matrix:
    """The uniform scale to `height` (Blender Z) that puts the bottom centre of the bounding box of `mesh` at the
    origin."""
    box = bounds(mesh)
    lo, hi = box[:3], box[3:]
    s = height / float(hi[2] - lo[2])
    centre = Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))
    return Matrix.Diagonal((s, s, s, 1.0)) @ Matrix.Translation(centre)


def stem_of(name: str, entry: dict) -> str:
    return name if "track" in entry else f"tv_{name}"


def export_fbx(obj: bpy.types.Object, out: Path) -> None:
    obj.data.materials.clear()
    select_only(obj)
    bpy.ops.export_scene.fbx(filepath=str(out), use_selection=True, apply_unit_scale=True,
                             apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, mesh_smooth_type="FACE", use_mesh_modifiers=True,
                             add_leaf_bones=False, path_mode="STRIP", embed_textures=False)


def axle_tip(mesh: bpy.types.Mesh, place: Matrix) -> list[float]:
    """Unity-frame position of the windmill's axle tip, the cap vertices farthest from the tower's axis, once `mesh`
    is moved by `place`."""
    pts = [place @ v.co for v in mesh.vertices]
    top = max(p.z for p in pts)
    cap = [p for p in pts if p.z > top * 0.8]
    end = max(cap, key=lambda p: p.x ** 2 + p.y ** 2)
    radius = (end.x ** 2 + end.y ** 2) ** 0.5
    tip = [p for p in cap if p.x * end.x + p.y * end.y > radius * (radius - 0.3)]
    x = sum(p.x for p in tip) / len(tip)
    y = sum(p.y for p in tip) / len(tip)
    z = sum(p.z for p in tip) / len(tip)
    return [-x, z, -y]


PREPARATIONS = {"welded": weld, "split": lambda obj, size: None, "remeshed": remesh,
                "hidden faces dropped": drop_hidden}
HIDDEN_TEST_LIMIT = 200_000


def optimise(obj: bpy.types.Object, budget: int, size: int, texture: Path) -> bpy.types.Object:
    """Decimate a copy of `obj` to `budget` triangles and bake the look of `obj` into a fresh texture saved at
    `texture`. Returns the copy and removes `obj`.

    Meshy models collapse differently depending on how they are prepared. Welding keeps parts closed. The glTF
    splits keep sharp borders. A voxel remesh or dropping the hidden faces spends no triangles on the insides of
    overlapping blobs. Each preparation is decimated and the one closest to the original surface is kept.
    """
    if base_color_image(obj) is None:
        raise RuntimeError(f"no base colour texture for {texture.stem}")
    extent = diagonal(obj)
    tree = surface_tree(obj.data)
    best, best_score = None, math.inf
    for label, prepare in PREPARATIONS.items():
        if prepare is drop_hidden and triangles(obj) > HIDDEN_TEST_LIMIT:
            # A ray test per face takes too long on meshes this big.
            continue
        candidate = obj.copy()
        candidate.data = obj.data.copy()
        bpy.context.scene.collection.objects.link(candidate)
        prepare(candidate, extent)
        decimate(candidate, budget)
        pulled, flipped = clean(candidate, tree, extent)
        score = deviation(obj.data, tree, candidate.data, extent)
        print(f"CANDIDATE {texture.stem} {label}: {pulled} stray vertices pulled back, {flipped} inside-out faces "
              f"turned, {score:.2f}% off the original surface")
        if best is None or score < best_score:
            if best is not None:
                bpy.data.objects.remove(best)
            best, best_score = candidate, score
        else:
            bpy.data.objects.remove(candidate)
    shade(best)
    unwrap(best, size)
    save_jpeg(transfer(obj, tree, best, size, extent), texture, size)
    bpy.data.objects.remove(obj)
    return best


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    spec_path, glb_dir, root = Path(args[0]), Path(args[1]), Path(args[2])
    with spec_path.open(encoding="utf-8") as f:
        spec = json.load(f)
    only = set(args[3:])
    report_path = spec_path.with_name("report.json")
    report = {}
    if only and report_path.exists():
        with report_path.open(encoding="utf-8") as f:
            report = json.load(f)
    for name, p in spec.items():
        if only and name not in only:
            continue
        folder = root / "Packages/org.mhkose.mod.moretracks/Tracks" / f"moretracks_{p.get('track', 'tulip_valley')}"
        (folder / "Models").mkdir(parents=True, exist_ok=True)
        (folder / "Textures").mkdir(parents=True, exist_ok=True)
        stem = stem_of(name, p)
        texture = folder / "Textures" / f"{stem}.jpg"
        clear_scene()
        obj = import_joined(glb_dir / f"{p.get('source', name)}.glb")
        # Scale and origin come from the original model, since a decimated copy can be a few centimetres short at a tip.
        place = placement(obj.data, p["height"])
        if "repairs" in p:
            repair(obj, p["repairs"], place)
        hub = axle_tip(obj.data, place) if name == "windmill" else None
        before = triangles(obj)
        if before > p["triangles"]:
            obj = optimise(obj, p["triangles"], p["texture"], texture)
        else:
            img = base_color_image(obj)
            if img is None:
                print(f"no base colour texture for {stem}")
            else:
                save_jpeg(img.copy(), texture, p["texture"])
        obj.name = name
        obj.data.name = name
        obj.data.transform(place)
        obj.data.update()
        after = triangles(obj)
        xs, ys, zs = zip(*(tuple(v.co) for v in obj.data.vertices))
        dims = (max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs))
        # In Unity's frame the size is (x, z, y) of Blender's dimensions.
        report[name] = {"before": before, "after": after, "size": [dims[0], dims[2], dims[1]], "stem": stem,
                        "track": p.get("track", "tulip_valley")}
        if hub is not None:
            report[name]["hub"] = hub
        export_fbx(obj, folder / "Models" / f"{stem}.fbx")
        print(f"PROP {name}: {before} -> {after} triangles")
    with report_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=1)


main()
