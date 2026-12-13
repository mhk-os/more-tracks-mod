# myoo-ignore: comments-in-file-header
"""The Junction. Cold fractured rock, dry salt and hot light through the seams."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import texlib as tx

BLENDS = ("jx_shoal",)
SIZE = 512


def _signs() -> np.ndarray:
    labels = ("THE JUNCTION", "SUN COURT", "THE CROSSING", "TIDE REEF", "CLOCKWORK", "HOME")
    colors = ("#e5e3d8", "#ffd099", "#ccacff", "#b6c8ed", "#ffa76d", "#ccacff")
    im = Image.new("RGB", (1024, 224 * len(labels)), "#101018")
    pen = ImageDraw.Draw(im)
    for i, (text, color) in enumerate(zip(labels, colors)):
        y = 224 * i
        pen.rounded_rectangle((8, y + 9, 1015, y + 215), 12, "#252636", color, 6)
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
    sky = tx.sky(src)
    y, x = np.indices(sky.shape[:2], dtype=np.float32)
    # The dome maps sin(elevation) vertically. Work in angular coordinates
    # so the occluding body stays circular above the eastern horizon.
    azimuth = (x / sky.shape[1] - .246) * (2 * np.pi)
    altitude = np.arcsin(1 - 2 * y / sky.shape[0])
    radius = np.hypot(azimuth * .96, altitude - .26)
    corona = np.exp(-np.abs(radius - .152) * 24)
    flare = 1 + .26 * np.sin(17 * np.arctan2(altitude - .26, azimuth))
    day = tx.tone(sky, .24, 0) * (.79, .67, 1.01) + (9, 10, 18)
    day += np.exp(-np.square(altitude / .18))[..., None] * (20, 19, 26)
    day += (corona * flare)[..., None] * (207, 123, 51)
    day[radius < .148] = (6, 6, 12)
    tx.save(day, out / "jx_sky.jpg")
    night = tx.night_sky(day) * .39 + day.repeat(2, 0).repeat(2, 1) * (.49, .46, .61)
    rain = tx.rain_sky(day, .19) + day * (.58, .62, .71)
    tx.save(night, out / "Sky/jx_sky_night.png")
    tx.save(rain, out / "Sky/jx_sky_rain_day.png")
    tx.save(night * .68 + (9, 6, 14), out / "Sky/jx_sky_rain_night.png")


def make(img, bands, out: Path) -> None:
    def tile(name: str) -> np.ndarray:
        return tx.crossfade_tile(tx.load(img(f"tex_jx_{name}"), SIZE))

    _skies(img("tex_jx_sky"), out)
    basalt = tile("basalt")
    road = tx.tone(tile("road"), .21, .06)
    brass = tx.tone(tx.mirror_tile(tx.load(img("tex_jx_brass"), SIZE)), .38, .08)
    ruin = tx.tone(tile("ruin"), .25, 0)
    reef = tx.tone(tile("reef"), .12, 0)
    rift = tx.tone(tile("rift"), .23, .02) * (.95, .76, 1.16)
    tx.save(basalt * 1.15, out / "jx_basalt.jpg")
    tx.save(road, out / "jx_road.jpg")
    tx.save(brass, out / "jx_brass.jpg")
    tx.save(ruin * (.78, .77, .77), out / "jx_ruin.jpg")
    tx.save(rift, out / "jx_rift.jpg")
    tx.save(_signs(), out / "jx_signs.jpg")
    tx.save(_edge(brass, (224, 159, 87), True), out / "jx_tread.jpg")
    tx.save(tx.tone(ruin, .06, .47), out / "jx_enamel.jpg")
    _fade(out, "runway", _edge(road * (.65, .64, .77), (197, 149, 98)))
    # Wind-blown sand lightens the high points. Preserve the geology's
    # irregular cracks across neighbouring pieces of the same slab.
    shale = tx.tone(basalt, .53, 0) * 1.35 + reef * .26
    tx.save(shale * (.96, .91, .86) + ruin * .17, out / "jx_sun.jpg")
    _fade(out, "cinder", shale)
    tx.save(shale * (.76, .83, .91) + road * .26, out / "jx_mosaic.jpg")
    salt = reef * (.56, .57, .61) + shale * .42
    _fade(out, "sand", salt)
    tx.save(salt * .94, out / "jx_shoal.jpg")
    tx.save(shale * (.72, .74, .83), out / "jx_lagoon.jpg")
    y, x = np.mgrid[:SIZE, :SIZE] / SIZE
    ring = np.clip((1 - y) * 1.1, 0, 1) ** 2
    tx.save(rift * ring[..., None], out / "jx_prism.jpg")
    dust = np.sin(np.pi * y) ** 4 * (1 + .65 * np.cos(8 * np.pi * x + 3 * y))
    tx.save(rift * dust[..., None] * .64, out / "jx_mist.jpg")
    band = (y * 3 - abs(x - .5) * 1.8) % 1
    arrow = np.where((band < .5)[..., None], (255, 222, 169), (76, 66, 103))
    tx.save(arrow * (.68 + .32 * np.sin(x * np.pi))[..., None], out / "jx_speed.jpg")
    for name in ("clock", "coral", "jelly"):
        a = tx.alpha_crop(img(f"tex_jx_{name}"))
        a[..., :3] = tx.tone(a[..., :3], .16, .08) * (.88, .91, .99)
        tx.cutout(tx.fit(a, 256 if name == "clock" else 512, 512), out / f"jx_cut_{name}.png")
