# myoo-ignore: comments-in-file-header
"""Mend the Meshy saguaro before optimize_props.py, keeping its painted ribs and original UVs.

    blender -b --factory-startup --python-exit-code 1 -P Source/blender/trackgen/tracks/dusty_cactus.py
"""
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

MODELS = Path(__file__).resolve().parents[3] / "meshy/models"


def repair() -> None:
    """Remove overlapping scraps and close the split in the trunk at the rear left rib."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(MODELS / "dg_cactus.glb"))
    obj = next(o for o in bpy.context.selected_objects if o.type == "MESH")
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    bmesh.ops.remove_doubles(mesh, verts=mesh.verts[:], dist=0.0001)
    # The trunk and both arms are intact beneath a torn second sleeve around the foot and a wedge over the elbow.
    unseen = set(mesh.verts)
    scraps = []
    while unseen:
        shell = [unseen.pop()]
        for v in shell:
            for edge in v.link_edges:
                other = edge.other_vert(v)
                if other in unseen:
                    unseen.remove(other)
                    shell.append(other)
        if len(shell) in (3, 6, 23):
            scraps.extend(shell)
    bmesh.ops.delete(mesh, geom=scraps, context="VERTS")
    # One corner of the split triangle points back up the stem instead of down at the soil.
    tip = next(v for v in mesh.verts if (v.co - Vector((-0.087, 0.052, -0.165))).length < 0.002)
    root = next(v for v in mesh.verts if (v.co - Vector((-0.041, 0.064, -0.5))).length < 0.002)
    bmesh.ops.weld_verts(mesh, targetmap={tip: root})
    if any(max(v.co.z for v in e.verts) > -0.49 for e in mesh.edges if e.is_boundary):
        raise ValueError("Cactus still has an opening above the ground")
    mesh.normal_update()
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()
    bpy.ops.export_scene.gltf(filepath=str(MODELS / "dg_cactus_repaired.glb"), export_format="GLB")


if __name__ == "__main__":
    repair()
