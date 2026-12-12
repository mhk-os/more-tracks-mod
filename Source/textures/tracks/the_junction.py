# myoo-ignore: comments-in-file-header
"""The Junction: fault stone, inlaid roads, gate halo and the station's destination boards."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import texlib as tx

BLENDS = ("jx_shoal",)
SIZE = 512


def _signs() -> np.ndarray:
    labels = ("THE JUNCTION", "SUN COURT", "THE CROSSING", "TIDE REEF", "CLOCKWORK", "HOME",
              "< BONES     STEPS >", "< BELLS      GEAR >")
    colors = ("#c9ffff", "#ffe363", "#ff768c", "#4fffee", "#70ff88", "#d2a3ff", "#ffcf91", "#91ffdc")
    im = Image.new("RGB", (1024, 1792), "#13152b")
    pen = ImageDraw.Draw(im)
    for i, (text, color) in enumerate(zip(labels, colors)):
        y = 224 * i
        pen.rounded_rectangle((8, y + 9, 1015, y + 215), 32, "#23355b", color, 9)
        for x in (43, 981):
            pen.regular_polygon((x, y + 112, 23), 4, rotation=45, fill=color)
        font_path = "/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf"
        font = ImageFont.truetype(font_path, 148)
        font = ImageFont.truetype(font_path, min(148, int(148 * 862 / font.getlength(text))))
        pen.text((515, y + 117), text, font=font, anchor="mm", fill="#2a1325", stroke_width=9)
        pen.text((512, y + 110), text, font=font, anchor="mm", fill=color, stroke_width=1)
    return np.asarray(im)


def _edge(tile: np.ndarray, color: tuple, hazard: bool = False) -> np.ndarray:
    """Inlay along each edge. On the stamping floor the inlay breaks into black warning teeth."""
    out = tile.copy()
    y, x = np.indices(tile.shape[:2])
    e = np.minimum(x, SIZE - 1 - x)
    out[e < 39] *= .44
    out[(e < 25) & (e > 6)] = color
    out[(e > 32) & (e < 36)] = color
    if hazard:
        out[(e < 29) & ((y + e) % 64 < 32)] = [42, 33, 54]
    return out


def _fade(out: Path, stem: str, tile: np.ndarray) -> None:
    tx.save(np.dstack((tile, tx.blob_alpha(SIZE, SIZE, 31))), out / f"jx_{stem}.png")


def _skies(src: Path, out: Path) -> None:
    # Keep the fissure and the black lower hemisphere even in the rain.
    day = tx.sky(src)
    day = day * .93 + (10, 7, 21)
    tx.save(day, out / "jx_sky.jpg")
    night = tx.night_sky(day) * .53 + day.repeat(2, 0).repeat(2, 1) * (.44, .42, .61)
    rain = tx.rain_sky(day, .23) + day * (.49, .62, .7)
    tx.save(night, out / "Sky/jx_sky_night.png")
    tx.save(rain, out / "Sky/jx_sky_rain_day.png")
    tx.save(night * .68 + (9, 6, 14), out / "Sky/jx_sky_rain_night.png")


def make(img, bands, out: Path) -> None:
    def tile(name: str) -> np.ndarray:
        return tx.crossfade_tile(tx.load(img(f"tex_jx_{name}"), SIZE))

    _skies(img("tex_jx_sky"), out)
    basalt = tile("basalt")
    road = tile("road")
    brass = tx.mirror_tile(tx.load(img("tex_jx_brass"), SIZE))
    ruin = tile("ruin")
    reef = tile("reef")
    rift = tile("rift")
    tx.save(basalt * 1.27, out / "jx_basalt.jpg")
    tx.save(road, out / "jx_road.jpg")
    tx.save(brass, out / "jx_brass.jpg")
    tx.save(ruin * .91, out / "jx_ruin.jpg")
    tx.save(rift, out / "jx_rift.jpg")
    tx.save(_signs(), out / "jx_signs.jpg")
    tx.save(_edge(brass, (249, 216, 92), True), out / "jx_tread.jpg")
    tx.save(_edge(ruin * (.91, .86, .73), (30, 165, 190)), out / "jx_sun.jpg")
    amber = tx.tone(ruin, .1, .47)
    tx.save(amber, out / "jx_enamel.jpg")
    _fade(out, "runway", _edge(road * (.48, .46, .74), (62, 242, 255)))
    _fade(out, "cinder", basalt * 1.18 + road * .32)
    tx.save(_edge(road * (.61, 1.09, 1.15), (193, 252, 216)), out / "jx_mosaic.jpg")
    _fade(out, "sand", tx.tone(reef, .66, .05))
    tx.save(tx.tone(reef, .33, .05) * (.47, .83, 1.05), out / "jx_shoal.jpg")
    tx.save(tx.tone(basalt, .35, .29) * (.34, .87, 1.1), out / "jx_lagoon.jpg")
    y, x = np.mgrid[:SIZE, :SIZE] / SIZE
    ring = np.clip((1 - y) * 1.1, 0, 1) ** 2
    tx.save(rift * ring[..., None], out / "jx_prism.jpg")
    dust = np.sin(np.pi * y) ** 4 * (1 + .65 * np.cos(8 * np.pi * x + 3 * y))
    tx.save(rift * dust[..., None] * .64, out / "jx_mist.jpg")
    wave = .5 + .5 * np.cos(6.283 * (x * 3 + .28 * np.sin(y * 12.566)))
    tx.save(rift * (.23, .4, .4) + wave[..., None] * (4, 32, 54) + (4, 90, 101), out / "jx_current.jpg")
    band = (y * 3 - abs(x - .5) * 1.8) % 1
    arrow = np.where((band < .5)[..., None], (157, 255, 251), (16, 105, 163))
    tx.save(arrow * (.68 + .32 * np.sin(x * np.pi))[..., None], out / "jx_speed.jpg")
    for name in ("clock", "coral", "jelly"):
        a = tx.alpha_crop(img(f"tex_jx_{name}"))
        tx.cutout(tx.fit(a, 256 if name == "clock" else 512, 512), out / f"jx_cut_{name}.png")
