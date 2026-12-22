# myoo-ignore: comments-in-file-header
"""Thunderhead Aero Club: painted flight decks, balloon silk and the winged lightning badge."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

import texlib as tx
import thunderhead_wind


NAVY = '#1b3457'
IVORY = '#fff6cc'
GOLD = '#ffba2d'
RED = '#e83d26'


def _paint(image: Image.Image, grain: np.ndarray) -> np.ndarray:
    return np.asarray(image, dtype=np.float32) * (1 + grain[..., None])


def _badge(out: Path) -> None:
    image = Image.new('RGB', (1024, 192), NAVY)
    pen = ImageDraw.Draw(image)
    pen.rounded_rectangle((5, 5, 1018, 186), 30, '#2379ad', GOLD, 8)
    pen.rounded_rectangle((16, 16, 1007, 175), 24, '#19456a', IVORY, 3)
    # The pair of winged lightning bolts stays readable from the far side of the rigging.
    for x, direction in ((108, -1), (916, 1)):
        for k in range(3):
            end = x + (73 - k * 12) * direction
            y = 52 + k * 28
            pen.polygon([(x, y), (end, y), (end - 11 * direction, y + 21), (x, y + 21)], IVORY)
        pen.ellipse((x - 37, 59, x + 37, 133), RED, GOLD, 5)
        pen.polygon([(x - 3, 32), (x + 29, 32), (x + 3, 84), (x + 27, 84),
                     (x - 18, 163), (x - 7, 105), (x - 30, 105)], GOLD, NAVY, 2)
    # Head-on biplane, with the sun behind the cockpit and three contrails on either wing.
    pen.ellipse((436, 21, 588, 173), GOLD)
    for side in (-1, 1):
        for k, colour in enumerate((IVORY, GOLD, RED)):
            x, y = 512 + side * (340 - k*27), 48 + k*36
            pen.polygon([(x, y), (x - side*83, y), (x - side*68, y+19), (x + side*8, y+19)], colour)
        for x in (126, 181):
            pen.line((512 + side*x, 60, 512 + side*(x-13), 126), IVORY, 9)
        pen.line((512 + side*27, 119, 512 + side*60, 153), NAVY, 10)
        pen.rounded_rectangle((512 + side*60 - 9, 136, 512 + side*60 + 9, 165), 7, NAVY)
    for y, w in ((56, 233), (120, 197)):
        pen.rounded_rectangle((512-w, y-13, 512+w, y+13), 12, RED, NAVY, 4)
        pen.line((523-w, y-6, 501+w, y-6), IVORY, 4)
    pen.ellipse((466, 54, 558, 146), RED, NAVY, 6)
    pen.ellipse((480, 68, 544, 132), NAVY, GOLD, 5)
    pen.line((458, 150, 566, 47), IVORY, 14)
    pen.ellipse((495, 83, 529, 117), GOLD, RED, 5)
    tx.save(np.asarray(image), out / 'th_badge.jpg')


def _panels(grain: np.ndarray) -> Image.Image:
    image = Image.new('RGB', (512, 512), '#77a5b7')
    pen = ImageDraw.Draw(image)
    for x in (0, 256):
        for y in (0, 256):
            pen.rectangle((x, y, x + 255, y + 255), '#507589')
            pen.rounded_rectangle((x + 3, y + 3, x + 252, y + 252), 10, '#8eb8c7', '#b4d2d7', 4)
            for i in (17, 238):
                for j in (17, 238):
                    pen.ellipse((x+i-6, y+j-5, x+i+6, y+j+7), '#486d7d')
                    pen.ellipse((x+i-5, y+j-6, x+i+5, y+j+3), '#cfdae1')
    return Image.fromarray(np.clip(_paint(image, grain), 0, 255).astype(np.uint8))


def make(img, bands: Path, out: Path) -> None:
    """Use tileable brush grain under large-scale markings, with alpha for the road transitions."""
    rng = np.random.default_rng(907)
    rough = tx.crossfade_tile(tx.load(img('tex_sd_asphalt'), 512)).mean(2)
    grain = (rough - rough.mean()) / 255 + gaussian_filter(rng.normal(size=rough.shape), (1, 13), mode='wrap') * .35
    grain = np.clip(grain, -.21, .19)
    tx.save(225 * (1 + grain[..., None]) * np.ones(3), out / 'th_paint.jpg')
    panel = _panels(grain)
    tx.save(np.asarray(panel), out / 'th_plate.jpg')
    tile = Image.new('RGB', (512, 512), '#455e79')
    pen = ImageDraw.Draw(tile)
    for x in (14, 485):
        pen.rectangle((x, 0, x + 13, 511), IVORY)
    pen.rectangle((249, 62, 263, 350), IVORY)
    for y in (48, 285):
        for x in (0, 470):
            pen.rectangle((x, y, x + 41, y + 22), GOLD)
    surfaces = {'runway': _paint(tile, grain)}

    plank = tx.crossfade_tile(tx.load(img('tex_dg_planks'), 512))
    tile = Image.fromarray(np.clip(plank * [1.2, 1.13, 1.08], 0, 255).astype(np.uint8))
    pen = ImageDraw.Draw(tile)
    for x in (13, 456):
        pen.rectangle((x, 0, x + 42, 511), NAVY)
        for y in range(-64, 512, 64):
            pen.polygon([(x, y), (x+42, y+20), (x+42, y+52), (x, y+32)], GOLD)
    surfaces['hangar'] = _paint(tile, grain)

    tile = Image.new('RGB', (512, 512), '#f5cb77')
    pen = ImageDraw.Draw(tile)
    for x in range(0, 512, 64):
        pen.line((x, 0, x, 511), '#bd894e', 4)
        pen.line((x+3, 0, x+3, 511), IVORY, 2)
        for y in range(0, 512, 16):
            pen.line((x+9, y, x+9, y+9), '#ae7540', 2)
    for x in (22, 474):
        pen.rectangle((x, 0, x+16, 511), RED)
    surfaces['silk'] = _paint(tile, grain)

    tile = panel.copy()
    pen = ImageDraw.Draw(tile)
    for x in (0, 448):
        for y in range(0, 512, 64):
            pen.rectangle((x, y, x+63, y+63), RED if y % 128 else IVORY)
    for y in (24, 280):
        pen.polygon([(166, y+75), (256, y), (346, y+75), (256, y+38)], IVORY)
    surfaces['wing'] = _paint(tile, grain)
    for name, pixels in surfaces.items():
        tx.save(np.dstack((pixels, tx.blob_alpha(512, 512, 15))), out / f'th_{name}.png')

    thunderhead_wind.make(out)
    _badge(out)
    tx.skies(img('tex_th_sky'), out, 'th_sky', ('rain',))
