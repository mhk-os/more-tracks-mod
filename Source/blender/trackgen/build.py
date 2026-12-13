# myoo-ignore: comments-in-file-header
"""Builds Source/blender/<track>.blend with a track's models, exports them as FBX and writes the scene layout.

    blender -b --factory-startup -P Source/blender/trackgen/build.py -- <mod project root> <track>

<track> names a module in trackgen/tracks. Collections become FBX files in the track's Models folder, named with
the track's prefix: ground (terrain tiles and road chunks with lightmap UVs), details (start gantry, water, road
decals), barriers, foliage (cut-out cards), sky, mountains, collision, and any extra models of the track. The
layout (props, racing line, routes, lighting) goes to Source/blender/<track>_layout.json for the Unity scene.
"""
import importlib
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from trackgen import covers, railway, scenery  # noqa: E402 - path set above
from trackgen.foliage import Foliage  # noqa: E402 - path set above
from trackgen.meshdata import MeshData  # noqa: E402 - path set above
from trackgen.props import Props  # noqa: E402 - path set above
from trackgen.roads import Roads  # noqa: E402 - path set above
from trackgen.terrain import Terrain  # noqa: E402 - path set above
from trackgen.track import smooth  # noqa: E402 - path set above
from trackgen.world import World  # noqa: E402 - path set above

ARGS = sys.argv[sys.argv.index("--") + 1:]
ROOT = Path(ARGS[0]).resolve()
SOURCE = ROOT / "Source/blender"
# Darkening of the ground under props, by prop size class (default for small props).
SHADE = {"large": 0.42, "tree": 0.33, "small": 0.18}
# How dark the ground is deep inside a tunnel of the cover style, the light falling only in through its mouths.
TUNNEL_DARK = {"icecave": 0.5, "mine": 0.55}


@dataclass
class Context:
    """What a track's decorate() fills in, besides the props and foliage."""
    world: World
    terrain: Terrain
    props: Props
    foliage: Foliage
    rng: np.random.Generator
    report: dict
    details: list = field(default_factory=list)   # extra static meshes, exported with the details
    models: dict = field(default_factory=dict)    # extra FBX files: name -> [MeshData]
    layout: dict = field(default_factory=dict)    # extra layout entries for the scene assembly
    shade: dict = field(default_factory=dict)     # prefab -> ground darkening under it
    walls: list = field(default_factory=list)     # extra wall collision (obstacles on the roads)
    collision: dict = field(default_factory=dict)  # surface name -> extra driveable mesh or reset floor


def to_blender(md: MeshData, scale: float) -> bpy.types.Object:
    v = np.array(md.v, float) * scale
    n = np.array(md.n, float)
    # The axis swap below mirrors the mesh, so the clockwise (Unity front face) order is reversed.
    t = np.array(md.tris, int)[:, ::-1]
    me = bpy.data.meshes.new(md.name)
    me.vertices.add(len(v))
    me.vertices.foreach_set("co", np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).ravel())
    me.loops.add(len(t) * 3)
    me.loops.foreach_set("vertex_index", t.ravel())
    me.polygons.add(len(t))
    me.polygons.foreach_set("loop_start", np.arange(0, len(t) * 3, 3))
    me.polygons.foreach_set("material_index", np.array(md.mat, int))
    loops = t.ravel()
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(md.uv, float)[loops].ravel())
    uv2 = np.array(md.uv2, float)
    if np.any(uv2):
        me.uv_layers.new(name="Lightmap").data.foreach_set("uv", uv2[loops].ravel())
    col = np.array(md.col, float)
    if not np.allclose(col, 1.0):
        attr = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        attr.data.foreach_set("color", col[loops].ravel())
    me.update()
    me.validate()
    me.normals_split_custom_set_from_vertices(np.stack([-n[:, 0], -n[:, 2], n[:, 1]], 1).tolist())
    for name in md.materials:
        me.materials.append(bpy.data.materials.get(name) or bpy.data.materials.new(name))
    return bpy.data.objects.new(md.name, me)


def collection(name: str, meshes, scale: float) -> bpy.types.Collection:
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    for md in meshes:
        if len(md):
            md.compact()
            col.objects.link(to_blender(md, scale))
    return col


def export(col: bpy.types.Collection, path: Path) -> None:
    bpy.ops.object.select_all(action="DESELECT")
    for ob in col.objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = col.objects[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF",
                             use_mesh_modifiers=False, add_leaf_bones=False, path_mode="STRIP", colors_type="LINEAR",
                             use_tspace=False)


def colouring(world: World, ctx: Context):
    """Ground vertex colour: the track's tint, darkened under props, along the barriers and inside tunnels."""
    items = [(i["pos"][0], i["pos"][2], i["radius"], ctx.shade.get(i["prefab"], SHADE["small"])) for i in ctx.props.items]
    g = world.track.size
    tunnels = []
    for spec in world.track.covers:
        if spec.style not in TUNNEL_DARK:
            continue
        road = world.road(spec.road)
        ends = sorted(float(road.spline.nearest(np.array(q, float))[0][0]) for q in (spec.start, spec.end))
        xz = road.spline.point(np.linspace(*ends, 40))[:, [0, 2]]
        tunnels.append((road, *ends, TUNNEL_DARK[spec.style], xz.min(0) - 20 * g, xz.max(0) + 20 * g))

    def colour(xz: np.ndarray, h: np.ndarray) -> np.ndarray:
        c = world.track.tint(xz, h)
        shade = np.ones(len(xz))
        for x, z, r, s in items:
            reach = r * 1.7 + 1.0
            near = (np.abs(xz[:, 0] - x) < reach) & (np.abs(xz[:, 1] - z) < reach)
            if near.any():
                d2 = (xz[near, 0] - x) ** 2 + (xz[near, 1] - z) ** 2
                shade[near] *= 1 - s * np.exp(-d2 / (r * r * 1.3 + 1.0))
        shade *= 1 - 0.16 * np.exp(-(world.clearance(xz) / 0.9) ** 2)
        for road, a, b, dark, lo, hi in tunnels:
            near = np.flatnonzero(np.all((xz > lo) & (xz < hi), axis=1))
            if not len(near):
                continue
            d, dist = road.spline.nearest(xz[near])
            # Only the floor, not the mountain over the tunnel.
            inside = (d > a) & (d < b) & (dist < road.half_at(d) + 6 * g) & (h[near] < road.spline.point(d)[:, 1] + 4 * g)
            depth = smooth(np.minimum(d - a, b - d) / (14 * g))
            shade[near] *= np.where(inside, 1 - (1 - dark) * depth, 1.0)
        return c * shade[:, None]

    return colour


def paths(world: World) -> tuple[list, list, list]:
    """Racing line nodes, closer in bends and on the edges of each jump's gap and kickers, and the routes' nodes."""
    s, road = world.main.spline, world.main
    ts, t = [], 0.0
    while t < s.length - 2:
        ts.append(t)
        radius = 1 / max(abs(float(s.curvature(world.finish + t))), 1e-4)
        t += float(np.clip(radius / 6, 4, 9))
    for jump in world.jumps:
        if jump.road is road:
            for d in (jump.a - jump.spec.ramp, jump.a, jump.b, jump.b + jump.spec.ramp):
                ts.append(float((d - world.finish) % s.length))
    ts = np.unique(np.array(ts))
    ts = ts[np.concatenate([[True], np.diff(ts) > 1.5])]
    narrow = {zone: w * world.track.size for zone, w in world.track.line_widths.items()}

    def width(rd, d: float) -> float:
        return narrow.get(rd.zone(d).item(), 2 * float(rd.half_at(d)) + 1)

    nodes = [{"pos": s.point(world.finish + t).tolist(), "width": width(road, world.finish + t), "finish": k == 0}
             for k, t in enumerate(ts)]
    routes = []
    for sc in world.shortcuts:
        count = int(np.ceil(sc.spline.length / 7))
        ds = sc.spline.length * np.arange(count + 1) / count
        routes.append({"name": sc.spec.route, "nodes": [{"pos": sc.spline.point(d).tolist(), "width": width(sc, d)} for d in ds]})
    return nodes, routes, jump_spans(world, nodes, ts)


def closeups(world: World) -> list:
    """Camera spots for checking the surface transitions: before each zone change of the main road and each
    shortcut junction."""
    out = []
    main = world.main
    s = main.spline
    ds = np.arange(0.0, s.length, 2.0)
    zones = main.zone(ds)
    for k in np.flatnonzero(zones[1:] != zones[:-1]):
        d = float(ds[k + 1])
        eye = s.point(d - 12) + np.array([0, 1.8, 0]) + s.right(d - 12) * 2.0
        out.append({"name": f"zone_{zones[k]}_{zones[k + 1]}_{int(d)}", "eye": eye.tolist(), "target": (s.point(d + 6)).tolist()})
    for sc in world.shortcuts:
        for end in (0.0, sc.spline.length):
            j = sc.spline.point(end)
            d = float(s.nearest(j[[0, 2]])[0][0])
            eye = s.point(d - 16) + np.array([0, 2.2, 0])
            out.append({"name": f"junction_{sc.name}_{int(end)}", "eye": eye.tolist(), "target": j.tolist()})
    for k, jump in enumerate(world.jumps):
        js = jump.road.spline
        eye = js.point(jump.a - jump.spec.ramp - 10) + np.array([0, 2.4, 0])
        out.append({"name": f"jump_{k}", "eye": eye.tolist(), "target": js.point(jump.b + 6).tolist()})
        side = js.point(jump.centre) + js.right(jump.centre) * 28 + np.array([0, 6, 0])
        out.append({"name": f"jump_{k}_side", "eye": side.tolist(), "target": js.point(jump.centre).tolist()})
    return out


def keep_clear_of_covers(world: World, props: Props, covers: list) -> None:
    """Marks the ground beside the roofed stretches as taken, so no prop stands in a wall."""
    g = world.track.size
    for spec in covers:
        road = world.road(spec.road)
        s = road.spline
        d0 = float(s.nearest(np.array(spec.start, float))[0][0])
        d1 = float(s.nearest(np.array(spec.end, float))[0][0])
        for d in np.arange(min(d0, d1) - 2.0 * g, max(d0, d1) + 2.0 * g, 2.5 * g):
            for side in (-1.0, 1.0):
                q = s.point(d) + s.right(d) * side * (float(road.barrier_at(d)) + 2.0 * g)
                props.occupied.append((float(q[0]), float(q[2]), 2.5 * g))


def keep_clear_of_rail(world: World, props: Props) -> None:
    """Marks the railway's bed as taken, so no prop stands on the rails."""
    if world.rail is None:
        return
    for d in np.arange(0.0, world.rail.length, 3.0):
        q = world.rail.point(d)
        props.occupied.append((float(q[0]), float(q[2]), 4.0 * world.track.size))


def jump_spans(world: World, nodes: list, ts: np.ndarray) -> list:
    """Use the same 3D chords as TrackPath for box exclusions, even after long climbs or portal links."""
    positions = np.array([n["pos"] for n in nodes])
    length = np.linalg.norm(np.roll(positions, -1, axis=0) - positions, axis=1)
    distance = np.r_[0, np.cumsum(length)]
    horizontal = np.r_[ts, world.main.spline.length]

    def at(d: float) -> float:
        return float(np.interp((d - world.finish) % horizontal[-1], horizontal, distance))

    return [{"from": at(j.a - j.spec.ramp), "to": at(j.b + j.spec.ramp)}
            for j in world.jumps if j.road is world.main]


def terrain_kinds(world: World, terrain: Terrain) -> np.ndarray:
    """The collision of each terrain cell: "Terrain" (feeling like the run-off) inside the barriers, the ground
    material's own physics where the track gives one (Track.ground_physics), "Ford" under shallow water, and "Bounds",
    which resets the karts, beyond the barriers and the open zones' reach and under water deeper than
    Track.wade_depth."""
    t = world.track
    centres = terrain.centres
    depth = world.water_level(centres) - terrain.surface(centres)
    kinds = np.full(len(centres), "Terrain", dtype=object)
    materials = terrain.material.ravel()
    for material, physics in t.ground_physics.items():
        kinds[materials == t.ground_materials.index(material)] = physics
    kinds[depth > 0.05] = "Ford"
    kinds[(world.bound_clearance(centres) > t.cell * 0.25) | (depth > t.wade_depth)] = "Bounds"
    return kinds.reshape(terrain.nx, terrain.nz)


def scale_layout(layout: dict, s: float, size: float) -> None:
    """Brings the layout's positions, widths, distances and speeds to the output scale (Track.scale). Models come out at
    objectScale of their modelled size."""
    def pts(q):
        return [float(v) * s for v in q]

    for item in layout["props"]:
        item["pos"], item["scale"], item["radius"] = pts(item["pos"]), item["scale"] * s, item["radius"] * s
    for node in layout["racingLine"] + [n for r in layout["routes"] for n in r["nodes"]]:
        node["pos"], node["width"] = pts(node["pos"]), node["width"] * s
    layout["gantryPosts"] = [pts(q) for q in layout["gantryPosts"]]
    layout["centre"] = pts(layout["centre"])
    if "itemRows" in layout:
        layout["itemRows"] = pts(layout["itemRows"])
    for c in layout["closeups"]:
        c["eye"], c["target"] = pts(c["eye"]), pts(c["target"])
    for j in layout["jumps"]:
        j["from"], j["to"] = j["from"] * s, j["to"] * s
    unity = dict(layout["unity"])
    if "killHeight" in unity:
        unity["killHeight"] *= s
    # The same haze at the same share of the view as at the designed size.
    unity["fogDensity"] /= s
    layout["unity"] = unity
    if "train" in layout:
        train = layout["train"]
        train["path"] = [pts(q) for q in train["path"]]
        train["length"], train["start"] = train["length"] * s, train["start"] * s
        train["whistles"] = [w * s for w in train["whistles"]]
    if "campfires" in layout:
        layout["campfires"] = [pts(q) for q in layout["campfires"]]
    # Animated objects, zones, sound and effect spots of a track's decorate() have their positions and box sizes in the
    # layout's metres. Their speeds and sound distances are already in the game's (see the README's Unity assembly).
    for m in layout.get("movers", []):
        m["keys"] = [[k[0], *pts(k[1:4]), *k[4:]] for k in m["keys"]]
        m["scale"] = m.get("scale", size) * s
        if "collider" in m:
            m["collider"] = pts(m["collider"])
    for z in layout.get("zones", []):
        z["centre"], z["size"] = pts(z["centre"]), pts(z["size"])
        if "exit" in z:
            z["exit"] = pts(z["exit"])
    regions = layout.get("skyRegions", [])
    if "skyRegion" in layout:
        regions = [layout["skyRegion"], *regions]
    for region in regions:
        region["centre"], region["size"] = pts(region["centre"]), pts(region["size"])
    for item in layout.get("sounds", []) + layout.get("fx", []) + layout.get("bakedLights", []):
        item["pos"] = pts(item["pos"])
    for effect in layout.get("fx", []):
        if "width" in effect:
            effect["width"] *= s
    layout["scale"] = s
    layout["objectScale"] = s * size


def main() -> None:
    track = importlib.import_module(f"trackgen.tracks.{ARGS[1]}").TRACK
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with (SOURCE / "report.json").open(encoding="utf-8") as f:
        report = json.load(f)
    world = World(track)
    terrain = Terrain(world)
    rng = np.random.default_rng(7)
    props = Props(world, terrain, {k: v["size"] for k, v in report.items()}, 20261129)
    ctx = Context(world, terrain, props, Foliage(terrain, rng), rng, report)
    keep_clear_of_covers(world, props, track.covers)
    keep_clear_of_rail(world, props)
    ctx.details += [covers.build(world, terrain, spec, rng) for spec in track.covers]
    if world.rail is not None:
        rail_mesh, ctx.layout["train"] = railway.build(world, terrain)
        ctx.details.append(rail_mesh)
        ctx.models[f"{track.prefix.lower()}_train"] = railway.cars(track)
    track.decorate(ctx)
    colour = colouring(world, ctx)
    print(f"TV props {len(props.items)}")

    roads = Roads(world)
    for surface, mesh in ctx.collision.items():
        roads.col_named(surface).merge(mesh)
    for wall in ctx.walls:
        roads.wall_col.merge(wall)
    groups_of: dict[int, tuple] = {}
    for mesh, i in roads.tinted:
        groups_of.setdefault(id(mesh), (mesh, []))[1].append(i)
    for mesh, idx in groups_of.values():
        v = np.array([mesh.v[i] for i in idx])
        for i, c in zip(idx, colour(v[:, [0, 2]], v[:, 1])):
            mesh.col[i] = (*map(float, c), 1.0)
    tiles = terrain.tiles(colour)
    if terrain.holes:
        hole_mesh, hole_drop, hole_sides = terrain.hole_parts()
        ctx.details.append(hole_mesh)
        roads.col_named("Drop").merge(hole_drop)
        roads.wall_col.merge(hole_sides)
    gantry, posts = scenery.start(world)
    mountains = scenery.mountains(world, terrain, ctx.foliage, ctx.props, rng)

    p = track.prefix.lower()
    models = ROOT / f"Packages/org.mhkose.mod.moretracks/Tracks/moretracks_{track.name}/Models"
    models.mkdir(parents=True, exist_ok=True)
    cols = terrain.collision(terrain_kinds(world, terrain))
    # All playable cells may have their own surface. In that case the road colliders already
    # contain the whole terrain and there is no separate run-off mesh to import.
    terrain_col = cols.pop("Terrain", None)
    for name, mesh in cols.items():
        roads.col_named(name).merge(mesh)
    groups = {
        f"{p}_ground": [*tiles, *roads.chunks],
        f"{p}_details": [gantry, *scenery.waters(world), roads.decals, *ctx.details],
        f"{p}_barriers": [roads.barriers],
        f"{p}_foliage": list(ctx.foliage.meshes.values()),
        f"{p}_sky": [scenery.sky_dome(track)],
        f"{p}_collision": [*roads.cols.values()],
        **({f"{p}_collision_terrain": [terrain_col]} if terrain_col else {}),
        **({f"{p}_mountains": [mountains]} if mountains else {}),
        **ctx.models,
    }
    if not terrain_col:
        (models / f"{p}_collision_terrain.fbx").unlink(missing_ok=True)
    stats = {}
    for name, meshes in groups.items():
        col = collection(name, meshes, track.scale)
        export(col, models / f"{name}.fbx")
        stats[name] = sum(len(m) for m in meshes)
        print(f"TV {name}: {len(col.objects)} objects, {stats[name]} triangles")

    racing, routes, jumps = paths(world)
    layout = {
        "track": track.name, "prefix": track.prefix, "props": props.items, "racingLine": racing, "routes": routes,
        "gantryPosts": [q.tolist() for q in posts], "gantryForward": world.main.spline.tangent(world.finish).tolist(),
        "centre": list(track.centre), "title": track.title, "unity": track.unity, "triangles": stats,
        "collision": roads.physics(), "closeups": closeups(world), "jumps": jumps, **ctx.layout,
        "worldTextures": {track.mat(m): tile * track.size * track.scale for m, tile in track.ground_tiles.items()},
    }
    scale_layout(layout, track.scale, track.size)
    with (SOURCE / f"{track.name}_layout.json").open("w", encoding="utf-8") as f:
        json.dump(layout, f, indent=1)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / f"{track.name}.blend"))
    print("TV done")


main()
