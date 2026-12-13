# myoo-ignore: comments-in-file-header
"""Description of a track: layout, ground, look and the decoration hook. Each track in tracks/ subclasses Track.

Units are metres in Unity's frame (x east, y up, z north). Material names are the track's prefix and a suffix
("TV_Grass"); the Unity materials carry the same names.
"""
from dataclasses import dataclass

import numpy as np


# Collision physics as (the game's SurfaceKind, lateral friction, roll friction, offroad). Track.surface_physics maps
# each road surface to one of these and Track.runoff_physics picks the one of the run-off. A shoulder is slow loose
# ground the computer drivers still count as road, so they may swerve onto it out of a train's way.
PHYSICS = {
    "Road": ("Road", 1.0, 1.0, False),
    "Wood": ("Road", 1.0, 1.0, False),
    "Dirt": ("Dirt", 0.85, 0.9, False),
    "Sand": ("Sand", 0.8, 0.85, False),
    "Snow": ("Snow", 0.62, 0.78, False),
    "Ice": ("Ice", 0.35, 0.55, False),
    "Ford": ("Water", 0.45, 0.45, True),
    "Grass": ("Grass", 0.2, 0.2, True),
    "DeepSand": ("Sand", 0.5, 0.5, True),
    "DeepSnow": ("Snow", 0.3, 0.35, True),
    "Shoulder": ("Sand", 0.6, 0.6, False),
}
# Dust the tyres throw up on each physics as (colour with opacity, puffs a second while rolling, more at speed). The
# ones without an entry stay clean. Track.dust_colours tints them to the track's own ground.
DUST = {
    "Dirt": ((0.62, 0.5, 0.36, 1.0), 6.0, 30.0),
    "Sand": ((0.9, 0.8, 0.6, 1.0), 8.0, 32.0),
    "Snow": ((0.95, 0.97, 1.0, 1.0), 8.0, 32.0),
    "Ice": ((0.92, 0.96, 1.0, 0.6), 2.0, 16.0),
    "Grass": ((0.46, 0.42, 0.3, 0.8), 6.0, 24.0),
    "DeepSand": ((0.88, 0.76, 0.54, 1.0), 16.0, 40.0),
    "DeepSnow": ((0.96, 0.98, 1.0, 1.0), 16.0, 40.0),
    "Shoulder": ((0.88, 0.76, 0.54, 1.0), 14.0, 36.0),
}
# Loops played while driving on a physics, louder with speed (asset paths in the pack).
SOUNDS = {"Wood": "Tracks/Shared/Audio/mt_wood_rumble.ogg"}


@dataclass
class RoadSpec:
    name: str
    points: list            # control points (x, y, z), y is the road height
    half: float             # half width of the drivable surface
    runoff: float           # run-off beyond the surface up to the barrier
    zone: str = "country"   # zone where no zone of the track applies
    route: str = ""         # route name in the scene ("Route 1 (farm)"), shortcuts only
    widths: tuple = ()      # half width at each control point, where it varies along the road


@dataclass
class WaterSpec:
    name: str
    points: list            # centre line (x, y, z), y ignored unless sloped
    half: float             # half width of the water surface
    bank: float             # width of the sloping banks beyond it
    bed: float              # height of the bed
    level: float            # height of the water surface
    material: str = "Water"  # empty for a dry gully, dug in without a water surface
    closed: bool = False
    sloped: bool = False    # bed and level measured from the centre line's y, for a river running downhill
    ford: bool = False      # roads cross it through the water (a "ford" zone) instead of on a bridge


@dataclass
class JumpSpec:
    """A gap in a road with a kicker rising to the lip on each side, so it is jumped in either direction. The road
    crosses a gorge there (a WaterSpec), whose fall zone catches the karts that come up short. With a fall the road
    beyond the gap lies lower, for a jump off a ledge onto the road below."""
    road: str
    at: tuple               # (x, z) on the road, the middle of the gap
    gap: float = 8.0        # length of the gap along the road
    lip: float = 1.4        # how far the road rises to each lip
    ramp: float = 12.0      # length of each kicker
    drop: float | None = 0.0  # height of the fall zone at the bottom of the gorge, None for no fall zone
    width: float = 70.0     # length of the fall zone across the road
    fall: float = 0.0       # how much lower the road beyond the gap lies than the road before it
    lip_far: float | None = None  # lip of the kicker beyond the gap where it differs (0 for a flat landing)
    ramp_zone: str = "ramp"


@dataclass
class CoverSpec:
    """A roofed stretch of road from start to end (points near the road): a barn, a mine tunnel, an avalanche gallery
    or a rock arch."""
    road: str
    start: tuple
    end: tuple
    style: str
    side: float = 1.0       # side a gallery's back wall stands on (+1 right of the driving direction)
    height: float = 4.6     # clear height above the road
    material: str = "Rock"  # rock of an arch or of the vault over a mine tunnel


@dataclass
class RailSpec:
    """A closed railway loop the train runs round. Where it runs on a road its rails lie in the road, elsewhere on a
    ballast bed the ground is levelled to. An entry ("road", name, from (x, z), to (x, z)) among the points puts the
    road's own centre line there, so the rails follow that stretch of road exactly."""
    points: list              # control points (x, y, z), y is the height of the rails, or road stretches
    speed: float = 13.0       # metres per second in the game
    reverse: bool = False     # the train runs against the order of the control points
    trains: int = 1           # trains running round the loop, evenly spaced
    start: float = 0.0        # distance along the loop of the first train's engine when the race starts


class Track:
    """Defaults shared by every track. Subclasses set the layout and override the hooks below."""

    name = ""                         # folder and scene suffix ("tulip_valley")
    title = ""
    prefix = ""                       # material and model prefix ("TV")
    terrain_min = (-380.0, -320.0)
    terrain_size = (760.0, 660.0)
    cell = 6.0
    # The models and the layout are written at this fraction of the metres the layout is designed in, so a lap is
    # shorter and the land goes by faster.
    scale = 0.5
    # Roads, barriers, buildings, props, plants and their textures are built this many times larger in the layout's
    # metres, so the scale leaves them at 0.8 of their designed size, the size of the original games' tracks.
    size = 1.6
    centre = (0.0, 25.0)              # centre of the sky dome and the mountain ring (x, z)
    sky_radius = 760.0
    terrain_below_road = 0.2
    road_blend = 30.0                 # metres beyond the barrier over which the levelled corridor meets the land
    roads: tuple = ()                 # RoadSpec, the first is the closed main loop, the others shortcuts
    finish_at = (0.0, 0.0)
    zones: tuple = ()                 # (road name, from (x, z), to (x, z), zone)
    surfaces = {"country": "Road", "bridge": "Road"}
    surface_tiles: dict = {}          # metres per texture tile of the surfaces mapped onto the ground
    surface_across = {"Road": 14.0}   # surfaces whose texture spans the road's width, with metres per tile along it
    surface_physics: dict = {}        # surface -> key of PHYSICS, "Road" where missing ("Wood" for the planks)
    runoff_physics = "Grass"
    runoff_zone_physics: dict = {}    # zone -> key of PHYSICS of its run-off where it differs from runoff_physics
    dust_colours: dict = {}           # key of PHYSICS -> colour of its dust (r, g, b, opacity) where it differs
    fade_surfaces = ("Road", "Cobble", "Dirt")  # surfaces with a fading decal, the first ones laid over the others
    soft_edges: tuple = ()            # surfaces whose edges fray into the run-off
    barrier_styles = {"country": "fence", "bridge": "wall"}
    runoff_zones = {"bridge": 0.9}    # run-off of zones that differ from their road's
    # Zones without barriers, each with the distance from the road's centre line beyond which the ground resets karts.
    open_zones: dict = {}
    # Zones whose road lies flush in the ground, the ground's own surface (its material and physics) being the road
    # there. The ground is levelled to the road's height, no road surface, run-off or skirt is drawn and the track's
    # ground() lays its material along them. The road's collision stays, so it joins the road around it without a step.
    flush_zones: tuple = ()
    # Zones the road runs on a deck in, with slabs under it and piers to the ground. They are the bridges, the kickers
    # of the jumps unless those are solid ground, and walkways on stilts. The ground under the stilt zones keeps its
    # own height and resets a kart that falls onto it outside the other roads.
    deck_zones = ("bridge", "ramp")
    stilt_zones: tuple = ()
    open_deck_zones: tuple = ()       # glass spans need side beams but no opaque floor below them
    line_widths: dict = {}            # zone -> width of the racing line there where it differs from the road's
    ground_physics: dict = {}         # ground material -> key of PHYSICS where it differs from the run-off's
    wade_depth = 1.6                  # water deeper than this over the ground resets the karts, shallower is fordable
    # Holes through the ground as (x, z, radius), with dark water in them and a reset floor under it, for karts that
    # stray off the road to fall into. Each keeps clear of the terrain tiles' edges (96 m apart from terrain_min).
    ground_holes: tuple = ()
    curb_zones = ("country",)
    shoulder_zones = ("country",)
    gutter_zones: tuple = ()
    tinted_surfaces: tuple = ()       # surfaces that get vertex colour variation
    bridge_piers = "stone"            # piers under the bridge decks, "stone", "wood" or "" for none
    gantry_post = "Kerb"              # material of the start gantry's posts
    waters: tuple = ()
    jumps: tuple = ()                 # JumpSpec
    covers: tuple = ()                # CoverSpec
    rail: RailSpec | None = None
    rail_surfaces: tuple = ()         # road surfaces that show a railway's bed, with the rails laid on them
    sea: dict | None = None           # open water to the horizon, with keys "level" and "material"
    ground_materials = ("Grass",)
    # Ground materials whose texture is projected in world space on every face they cover (terrain, mountains,
    # run-off), with the size of a texture tile in the layout's design metres like ground_uv. Steep slopes and cliffs
    # keep the texture's proportions instead of stretching it.
    ground_tiles: dict = {}
    ground_fades: tuple = ()          # ground materials that blend over the others where they meet, the first ones on top
    runoff_material = "Grass"
    runoff_surfaces: dict = {}        # zone -> material of its run-off where it differs from runoff_material
    # Backdrop ring with the keys "peak" (low, high) of its main range, "hills" (low, high) of the green foothills in
    # front, "snow" (height of the snow line), the materials "foot", "rock" and "snow_mat", and optionally "forest"
    # (material, card aspect, tree line, card heights (low, high)), "houses" (prop names scattered on the foothills) and
    # "falls" ((direction in degrees, width), ...) for waterfalls down its faces.
    mountains: dict | None = None
    unity: dict = {}                  # lighting and fog of the scene, read by the scene assembly

    def mat(self, suffix: str) -> str:
        return f"{self.prefix}_{suffix}"

    def open_ground(self, xz: np.ndarray) -> np.ndarray | float:
        """Signed distance to extra driveable ground, negative inside the shoreline or clearing."""
        return np.inf

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """Ground height before the roads are levelled in and the water dug out."""
        return np.zeros(len(xz))

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Vertex colour of the ground (multiplied with its texture)."""
        return np.ones((len(xz), 3))

    def ground(self, world, centres: np.ndarray, heights: np.ndarray, normals: np.ndarray) -> np.ndarray:
        """Index into ground_materials for each terrain cell."""
        return np.zeros(len(centres), int)

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        return p[0] / 10.0, p[2] / 10.0

    def mountain_ridge(self, angle: float, ridge: float) -> float:
        """Height of the mountain ring's ridge towards angle (radians, 0 = +z, clockwise from above)."""
        return ridge

    def backdrop_hills(self, angle: float) -> float:
        """How much of the green foothills stand in front of the mountain ring towards angle (0 to 1)."""
        return 1.0

    def decorate(self, ctx) -> None:
        """Places the props, foliage and extra meshes of the track into ctx (see build.Context)."""


def road_field(spline, xz: np.ndarray, step: float = 12.0) -> np.ndarray:
    """Smooth height field through a road's heights (inverse distance weighting of samples along it), for land that
    rises and falls with the road."""
    pts = spline.point(np.arange(0.0, spline.length, step))
    out = np.empty(len(xz))
    for k in range(0, len(xz), 4096):
        q = xz[k:k + 4096]
        w = 1.0 / (((q[:, None, 0] - pts[None, :, 0]) ** 2 + (q[:, None, 1] - pts[None, :, 2]) ** 2) + 400.0) ** 1.5
        out[k:k + 4096] = (w * pts[None, :, 1]).sum(1) / w.sum(1)
    return out


def side_uv(p: np.ndarray, n: np.ndarray, size: float) -> tuple:
    """Planar UV of a steep face (rock), projected along the horizontal axes in proportion to how much the face looks
    along each, so neighbouring vertices facing different ways never tear the texture apart."""
    wx, wz = n[0] ** 2, n[2] ** 2
    if wx + wz < 1e-6:
        return p[0] / size, p[2] / size
    return (p[2] * wx + p[0] * wz) / (wx + wz) / size, p[1] / size


def rock_uv(p: np.ndarray, n: np.ndarray, size: float) -> tuple:
    """UV of rock that runs from cliffs (side_uv, layers level) to flat ground (projected from above) as the face
    tilts, without a seam where it changes over."""
    s = float(smooth((np.hypot(n[0], n[2]) - 0.3) / 0.4))
    u, v = side_uv(p, n, size)
    return u * s + p[0] / size * (1 - s), v * s + p[2] / size * (1 - s)


def smooth(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)
