# myoo-ignore: comments-in-file-header
"""Render the tree bands of the distant forests and the single-tree cards from the Meshy tree models (run inside
Blender).

    blender -b --factory-startup -P render_bands.py -- <glb dir> <out dir>

Each band is a row of trees seen from the side on a transparent background, 3072 x 768 pixels, made of 3 groups with
clear gaps between them (process_textures.py packs the groups into the band texture). Each card set is 3 single trees
side by side, 2048 x 1024 pixels, packed the same way into an atlas of 3 trees.
"""
import math
import random
import sys
from pathlib import Path

import bpy

# Band name -> (models with their relative sizes, trees per group).
BANDS = {
    "al_pines": ((("al_pine", 1.0), ("al_pine", 0.75), ("al_pine", 1.2)), 9),
    "cc_jungle": ((("cc_palm", 1.0), ("cc_palm", 0.85), ("cc_palm", 1.15), ("tree_round", 0.6), ("bush", 0.35)), 9),
}
# Card set name -> the 3 trees as (model, relative size, turn in degrees).
CARDS = {
    "al_pine_cards": (("al_pine", 1.0, 0.0), ("al_pine", 0.92, 120.0), ("al_pine", 1.08, 240.0)),
}


def load(glb: Path) -> bpy.types.Object:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in new:
        o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.hide_render = True
    return obj


def height_of(obj: bpy.types.Object) -> tuple[float, float, float]:
    zs = [v.co.z for v in obj.data.vertices]
    xs = [v.co.x for v in obj.data.vertices]
    return min(zs), max(zs) - min(zs), max(xs) - min(xs)


def row(models: dict, kinds: tuple, per_group: int, rng: random.Random) -> float:
    """Places linked copies in 3 groups along x. Returns the total width."""
    x = 0.0
    for group in range(3):
        for _ in range(per_group):
            name, rel = rng.choice(kinds)
            src = models[name]
            z0, h, w = height_of(src)
            s = rel * rng.uniform(0.85, 1.15) * 10.0 / h
            copy = src.copy()
            copy.hide_render = False
            bpy.context.scene.collection.objects.link(copy)
            copy.scale = (s, s, s)
            copy.rotation_euler = (0, 0, rng.uniform(0, 2 * math.pi))
            x += w * s * 0.3
            copy.location = (x, rng.uniform(-3, 3), -z0 * s)
            x += w * s * 0.3
        x += 9.0 if group < 2 else 0.0
    return x


def render(name: str, width: float, out: Path) -> None:
    shoot(name, width * 1.04, (width / 2, width / 8 * 0.52), (3072, 768), out)


def shoot(name: str, ortho: float, centre: tuple, size: tuple, out: Path) -> None:
    """Renders out/<name>.png with an orthographic camera looking along +y at centre (x, z), ortho metres wide."""
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new(name)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = ortho
    cam = bpy.data.objects.new(name, cam_data)
    scene.collection.objects.link(cam)
    cam.location = (centre[0], -60.0, centre[1])
    cam.rotation_euler = (math.radians(90), 0, 0)
    scene.camera = cam
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.filepath = str(out / f"{name}.png")
    bpy.ops.render.render(write_still=True)


def setup() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    scene.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("World")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    scene.world = world
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 2.2
    sun_obj = bpy.data.objects.new("Sun", sun)
    sun_obj.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(sun_obj)


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    glbs, out = Path(args[0]), Path(args[1])
    out.mkdir(parents=True, exist_ok=True)
    for name, (kinds, per_group) in BANDS.items():
        setup()
        models = {k: load(glbs / f"{k}.glb") for k, _ in kinds}
        width = row(models, kinds, per_group, random.Random(name))
        render(name, width, out)
        print(f"BAND {name}: {width:.0f} m")
    for name, trees in CARDS.items():
        setup()
        models = {k: load(glbs / f"{k}.glb") for k, *_ in trees}
        cards(name, models, trees, out)


def cards(name: str, models: dict, trees: tuple, out: Path) -> None:
    """Three single trees 12 m apart, each 10 m tall times its relative size, seen from the side."""
    for k, (model, rel, turn) in enumerate(trees):
        src = models[model]
        z0, h, _ = height_of(src)
        s = rel * 10.0 / h
        copy = src.copy()
        copy.hide_render = False
        bpy.context.scene.collection.objects.link(copy)
        copy.scale = (s, s, s)
        copy.rotation_euler = (0, 0, math.radians(turn))
        copy.location = (k * 12.0, 0.0, -z0 * s)
    shoot(name, 36.0, (12.0, 8.6), (2048, 1024), out)
    print(f"CARDS {name}")


main()
