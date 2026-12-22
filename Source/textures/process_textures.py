# myoo-ignore: comments-in-file-header
"""Make the textures of the tracks from the Meshy concept images and the rendered tree bands.

    python3 Source/textures/process_textures.py <mod project root> [shared | <track> ...]

Without names it makes the shared textures and those of every track. Shared textures go to Tracks/Shared/Textures
(mt_*), each track's own to its Textures folder. The tracks of the Grand Tour Cup are made by the functions below, the
newer ones by their own module in tracks/. Opaque textures are JPEG, cut-outs and the surfaces that fade into others
(alpha per cobble or blob) PNG. Prints the width/height of one clump of each tree band texture, which the track's
tree_bands call uses as its aspect.
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import cave_snow
import flipbooks
import texlib as tx

TULIP_COLOURS = {"red": None, "yellow": 0.13, "pink": 0.93, "orange": 0.06, "purple": 0.78}


def shared(img, out: Path) -> None:
    asphalt = tx.road(tx.crossfade_tile(tx.load(img("tex_asphalt"), 512)))
    tx.save(np.dstack([asphalt, tx.blob_alpha(512, 512, 22)]), out / "mt_road.png")
    cobble = tx.crossfade_tile(tx.load(img("tex_cobble2"), 512))
    tx.save(np.dstack([cobble, tx.stone_alpha(cobble)]), out / "mt_cobble.png")
    dirt = tx.crossfade_tile(tx.load(img("tex_dirt"), 512))
    tx.save(np.dstack([dirt, tx.blob_alpha(512, 512, 14)]), out / "mt_dirt.png")
    for name, src, size in (("mt_rock", "alpine_rock", 1024), ("mt_snow", "tex_snow", 512), ("mt_water", "tex_water2", 512),
                            ("mt_meadow", "tex_al_meadow", 1024), ("mt_gravel", "tex_gravel", 512), ("mt_hedge", "tex_hedge2", 512)):
        tx.save(tx.crossfade_tile(tx.load(img(src), size)), out / f"{name}.jpg")
    tx.cutout(tx.waterfall(tx.vertical_tile(tx.load(img("waterfall"), 512))), out / "mt_waterfall.png")
    tx.save(tx.mirror_tile(tx.load(img("tex_brick"), 512)), out / "mt_brick.jpg")
    tx.save(tx.curb(), out / "mt_curb.jpg")
    tx.save(tx.checker(), out / "mt_checker.png")
    tx.save(tx.checker(22, 2), out / "mt_banner.png")
    tx.save(tx.wood(), out / "mt_wood.jpg")
    tx.save(tx.rail(), out / "mt_rail.jpg")
    tx.save(tx.rope(), out / "mt_rope.jpg")
    tx.save(tx.holo_block(), out / "mt_holo_block.png")
    tx.cutout(tx.fit(tx.alpha_crop(img("cut_tuft")), 512, 512, pad=True), out / "mt_cut_tuft.png")
    tx.cutout(tx.fit(tx.alpha_crop(img("cut_reeds")), 384, 512, pad=True), out / "mt_cut_reeds.png")
    for name in ("dry", "clover", "mud"):
        tx.cutout(tx.fit(tx.alpha_crop(img(f"cut_patch_{name}")), 512, 512), out / f"mt_patch_{name}.png")


def band(src: np.ndarray, out: Path) -> None:
    image, aspect = tx.band_clumps(src)
    tx.cutout(image, out)
    print(f"band {out.name}: clump aspect {aspect:.2f}")


def road_surface(src: Path, out: Path, blob: float = 14.0) -> None:
    """A surface laid across the road's width (ruts along v), tiling along it, with blob alpha for its fading decals."""
    a = tx.vertical_tile(tx.load(src, 512))
    tx.save(np.dstack([a, tx.blob_alpha(512, 512, blob)]), out)


def tulip_valley(img, out: Path) -> None:
    tx.save(tx.crossfade_tile(tx.load(img("tv_roof"), 512)), out / "tv_roof.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("tv_barnwall"), 512)), out / "tv_barnwall.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("tex_grass2"), 1024)), out / "tv_grass.jpg")
    tulips = tx.mirror_tile(tx.load(img("tex_tulipfield"), 512))
    row = tx.fit(tx.strip_tile(tx.alpha_crop(img("cut_tulips"))), 1024, 256)
    for name, hue in TULIP_COLOURS.items():
        tx.save(tx.hue_shift(tulips, hue, hue in (0.13, 0.06)), out / f"tv_tulipfield_{name}.jpg")
        a = np.asarray(row, dtype=np.float32)
        rgba = np.dstack([tx.hue_shift(a[..., :3], hue, hue in (0.13, 0.06)), a[..., 3:]])
        tx.cutout(Image.fromarray(rgba.astype(np.uint8), "RGBA"), out / f"tv_cut_tulips_{name}.png")
    band(tx.alpha_crop(img("cut_treeline")), out / "tv_cut_treeline.png")
    tx.save(tx.sail(), out / "tv_sail.jpg")
    tx.skies(img("tex_sky"), out, "tv_sky")


def alpine_pass(img, bands: Path, out: Path) -> None:
    band(tx.alpha_crop(bands / "al_pines.png"), out / "al_cut_pines.png")
    band(tx.alpha_crop(bands / "al_pine_cards.png"), out / "al_cut_pine.png")
    snow = tx.vertical_tile(tx.load(img("al_snowroad"), 512))
    alpha = tx.blob_alpha(512, 512, 14)
    tx.save(np.dstack([snow, alpha]), out / "al_snowroad.png")
    tx.save(tx.tone(tx.crossfade_tile(tx.load(img("al_ice"), 1024)), 0.55, 0.18), out / "al_ice.jpg")
    tx.save(tx.tone(tx.crossfade_tile(tx.load(img("al_caveice"), 1024)), 0.6, 0.22), out / "al_caveice.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("al_gallery"), 512)), out / "al_gallery.jpg")
    tx.skies(img("tex_al_sky"), out, "al_sky", ("snow",))
    ice = tx.crossfade_tile(tx.load(img("al_ice"), 512))
    tx.save(np.dstack([cave_snow.glacier(snow, ice), alpha]), out / "al_glaciersnow.png")


def dusty_gulch(img, out: Path) -> None:
    tx.save(tx.crossfade_tile(tx.load(img("tex_dg_sand"), 1024)), out / "dg_sand.jpg")
    # 4 boards across the deck with their gaps on the quarter lines and the edges, so the image tiles along v as it is.
    tx.save(tx.load(img("tex_dg_planks"), 512), out / "dg_planks.jpg")
    tx.save(tx.tone(tx.load(img("canyon_cliff"), 1024), 0.9, 0.0), out / "dg_canyon.jpg")
    tx.save(tx.tone(tx.load(img("canyon_top"), 1024), 0.95, 0.0) * 0.86, out / "dg_canyon_top.jpg")
    road_surface(img("dg_trail"), out / "dg_trail.png")
    dirt = tx.crossfade_tile(tx.load(img("tex_dg_dirt"), 512))
    tx.save(np.dstack([dirt, tx.blob_alpha(512, 512, 14)]), out / "dg_dirt.png")
    tx.cutout(tx.fit(tx.alpha_crop(img("cut_dg_scrub")), 512, 512, pad=True), out / "dg_cut_scrub.png")
    tx.save(tx.vertical_tile(tx.load(img("dg_railbed"), 512)), out / "dg_railbed.jpg")
    tx.save(railroad(tx.load(img("dg_railbed"), 512), tx.load(img("dg_trail"), 512)), out / "dg_railroad.jpg")
    tx.skies(img("tex_dg_sky"), out, "dg_sky", ("sandstorm",))


def coconut_cove(img, bands: Path, out: Path) -> None:
    tx.save(tx.crossfade_tile(tx.load(img("tex_cc_sand"), 1024)), out / "cc_sand.jpg")
    road_surface(img("cc_sandtrack"), out / "cc_sandtrack.png")
    road_surface(img("cc_junglepath"), out / "cc_junglepath.png")
    band(tx.alpha_crop(bands / "cc_jungle.png"), out / "cc_cut_jungle.png")
    tx.cutout(tx.fit(tx.alpha_crop(img("cut_cc_grass")), 512, 512, pad=True), out / "cc_cut_grass.png")
    tx.save(tx.crossfade_tile(tx.load(img("cc_bark"), 512)), out / "cc_bark.jpg")
    tx.skies(img("tex_cc_sky"), out, "cc_sky")


def railroad(bed: np.ndarray, trail: np.ndarray, share: float = 0.6) -> np.ndarray:
    """The bed a railroad's karts drive on, across its width: the sleepers on ballast in the middle share of it,
    squeezed from the railway's bed, and packed trail on both sides blending into them. Tiles along v like the bed."""
    h, w, _ = bed.shape
    edge = int(w * (1 - share) / 2)
    middle = w - 2 * edge
    sleepers = np.asarray(Image.fromarray(bed.astype(np.uint8)).resize((middle, h), Image.LANCZOS), dtype=np.float32)
    # The trail keeps about its texel size, a quarter of it tiled down each side.
    strip = tx.vertical_tile(trail[: h // 4, : w // 4])
    sides = np.asarray(Image.fromarray(strip.astype(np.uint8)).resize((edge, h // 4), Image.LANCZOS), dtype=np.float32)
    sides = np.concatenate([sides] * 4, axis=0)[:h]
    out = np.concatenate([sides, sleepers, sides[:, ::-1]], axis=1)[:, :w]
    feather = 14
    for k in range(feather):
        t = (k + 1) / (feather + 1)
        for col in (edge + k, edge + middle - 1 - k):
            out[:, col] = out[:, col] * t + sides[:, -1] * (1 - t)
    return out


# Ground textures that blend over their neighbours (Track.ground_fades), each with a cut-out copy.
BLENDS = ("Shared/Textures/mt_snow", "Shared/Textures/mt_meadow",
          "moretracks_tulip_valley/Textures/tv_grass", "moretracks_dusty_gulch/Textures/dg_sand",
          "moretracks_dusty_gulch/Textures/dg_canyon_top", "moretracks_coconut_cove/Textures/cc_sand")


def blends(tracks: Path, stems) -> None:
    """A copy of each blending ground texture with large blobs of alpha (0.5 to 1), the ground's fading cut-out."""
    for stem in stems:
        src = tracks / f"{stem}.jpg"
        tx.save(np.dstack([tx.load(src, 512), tx.blob_alpha(512, 512, 34)]), src.with_name(f"{src.stem}_blend.png"))


def track_modules() -> dict:
    """The texture module of each newer track (tracks/<track>.py): make(img, bands, out) writes its textures, BLENDS
    names its blending ground textures like the list above."""
    out = {}
    for path in sorted((Path(__file__).resolve().parent / "tracks").glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"track_textures_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out[path.stem] = module
    return out


def main() -> None:
    root = Path(sys.argv[1])
    only = set(sys.argv[2:])
    images = root / "Source/meshy/images"
    generated = root / "Source/textures/generated"
    bands = root / "Source/textures/bands"
    tracks = root / "Packages/org.mhkose.mod.moretracks/Tracks"

    def img(name: str) -> Path:
        """An image made with an image model (Source/textures/generated) or a Meshy concept image."""
        made = generated / f"{name}.png"
        return made if made.exists() else images / name / "image_0.png"

    def wanted(name: str) -> bool:
        return not only or name in only

    Image.MAX_IMAGE_PIXELS = None
    stems = []
    if wanted("shared"):
        shared(img, tracks / "Shared/Textures")
        stems += [s for s in BLENDS if s.startswith("Shared/")]
    makers = {
        "tulip_valley": lambda out: tulip_valley(img, out),
        "alpine_pass": lambda out: alpine_pass(img, bands, out),
        "dusty_gulch": lambda out: dusty_gulch(img, out),
        "coconut_cove": lambda out: coconut_cove(img, bands, out),
    }
    modules = track_modules()
    for name, module in modules.items():
        makers[name] = lambda out, m=module: m.make(img, bands, out)
    for name, make in makers.items():
        if not wanted(name):
            continue
        out = tracks / f"moretracks_{name}/Textures"
        out.mkdir(parents=True, exist_ok=True)
        make(out)
        flipbooks.make(tracks, name)
        own = [s for s in BLENDS if s.startswith(f"moretracks_{name}/")]
        stems += own + [f"moretracks_{name}/Textures/{b}" for b in getattr(modules.get(name), "BLENDS", ())]
    blends(tracks, stems)


if __name__ == "__main__":
    main()
