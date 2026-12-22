# myoo-ignore: comments-in-file-header
"""Carved stone, inlaid roads, pictograms and the painted procession of the sun."""
import numpy as np
from PIL import Image, ImageDraw

import texlib as tx

BLENDS = ('sp_moss',)
INK = (33, 25, 45)
SUN = (255, 195, 43)
CREAM = (255, 235, 164)
RUST = (172, 49, 26)
JADE = (28, 206, 194)


def _fret(draw, y: int, colour, base, size: int = 64) -> None:
    for i in range(512 // size):
        x = i * size
        unit = size / 8
        draw.rectangle((x, y, x + size, y + size), fill=base)
        corners = [(0, 7), (2, 7), (2, 5), (4, 5), (4, 2), (7, 2), (7, 6), (6, 6), (6, 4)]
        draw.line([(x + u * unit, y + v * unit) for u, v in corners], fill=colour, width=int(unit))
        draw.rectangle([x, y, x + unit * 2, y + unit * 2], fill=colour)


def _fresco() -> Image.Image:
    im = Image.new('RGB', (512, 512), RUST)
    draw = ImageDraw.Draw(im)
    for y in (0, 448):
        _fret(draw, y, SUN, INK)
    # Plumed heads in profile, red plaster peeking through their jade mosaic.
    for i in range(2):
        x = 33 + i * 256
        for k in range(6):
            bx = x + 24 * k
            draw.polygon(((x + 71, 240), (bx - 41, 126 - k * 7), (bx - 18, 98 - k * 6), (bx + 6, 133),
                          (x + 124, 234)), fill=JADE if k % 2 else CREAM, outline=INK, width=8)
        draw.polygon(((x, 201), (x + 155, 201), (x + 155, 265), (x + 194, 299), (x + 147, 308),
                      (x + 143, 369), (x + 94, 363), (x + 94, 418), (x - 6, 418), (x + 20, 302)),
                     fill=SUN, outline=INK, width=10)
        draw.rectangle((x - 10, 178, x + 171, 235), fill=JADE, outline=INK, width=8)
        draw.ellipse((x - 22, 242, x + 70, 337), fill=JADE, outline=INK, width=9)
        draw.ellipse((x + 5, 270, x + 42, 309), fill=CREAM, outline=INK, width=7)
        draw.line([(x + 76, 254), (x + 132, 254), (x + 121, 272), (x + 99, 272)], fill=INK, width=12)
        draw.line([(x + 114, 335), (x + 156, 335)], fill=INK, width=10)
        for k in range(4):
            draw.rectangle((x + 8 + 37 * k, 193, x + 27 + 37 * k, 218), fill=CREAM)
    return im


def _road(base, stripe, dark, *, stepped: bool = False) -> np.ndarray:
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(im)
    for y in range(0, 512, 128):
        if stepped:
            draw.rectangle((0, y, 511, y + 7), fill=dark)
            draw.rectangle((0, y + 8, 511, y + 11), fill=stripe)
        for x in (29, 482):
            draw.rectangle((x - 18, y, x + 18, y + 127), fill=dark)
            for k in (-19, 19):
                draw.line((x + k, y, x + k, y + 128), fill=stripe, width=4)
            draw.line(((x, y), (x, y + 33), (x - 11, y + 33), (x - 11, y + 63), (x + 9, y + 63),
                       (x + 9, y + 51), (x, y + 51)), fill=stripe, width=5)
            draw.polygon(((x, y + 76), (x + 12, y + 96), (x, y + 116), (x - 12, y + 96)), fill=stripe)
    return np.asarray(im) * (0.77 + np.asarray(base).mean(axis=2, keepdims=True) / 535)


def _sign(name: str) -> Image.Image:
    im = Image.new('RGB', (256, 256), INK)
    d = ImageDraw.Draw(im)
    colour = JADE if name == 'pool' else SUN
    d.rectangle((6, 6, 249, 249), outline=colour, width=9)
    if name in ('left', 'right', 'pool'):
        d.polygon(((38, 89), (127, 89), (127, 44), (224, 128), (127, 212), (127, 167), (38, 167)), fill=colour)
        if name == 'left':
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    if name == 'sluice':
        d.polygon(((128, 28), (206, 102), (161, 102), (161, 133), (95, 133), (95, 102), (50, 102)), fill=colour)
        for i in range(3):
            d.rectangle((77 - 13 * i, 144 + 26 * i, 179 + i * 13, 158 + 26 * i), fill=colour)
    if name == 'jump':
        d.polygon(((33, 211), (33, 187), (118, 131), (118, 211)), fill=SUN)
        d.rectangle((181, 163, 219, 211), fill=SUN)
        d.arc((35, 67, 220, 244), 200, 320, fill=CREAM, width=16)
        d.polygon(((170, 114), (213, 78), (213, 138)), fill=CREAM)
    if name == 'claw':
        d.rectangle((99, 23, 157, 69), fill=CREAM)
        d.polygon(((38, 81), (99, 60), (157, 60), (218, 81), (214, 159), (153, 215),
                   (174, 123), (128, 106), (82, 123), (103, 215), (42, 159)), fill=SUN)
        d.polygon(((102, 158), (154, 158), (128, 201)), fill=(255, 69, 38))
    if name == 'swing':
        d.line((128, 27, 159, 126), fill=CREAM, width=19)
        d.ellipse((112, 90, 211, 189), fill=SUN)
        d.ellipse((140, 118, 183, 162), fill=RUST)
        d.arc((40, -60, 262, 222), 69, 151, fill=CREAM, width=13)
        d.polygon(((26, 127), (85, 142), (46, 183)), fill=CREAM)
    return im


def _pad(target: bool) -> Image.Image:
    im = Image.new('RGBA', (256, 256))
    d = ImageDraw.Draw(im)
    if target:
        for r in (83, 113):
            d.ellipse((128 - r, 128 - r, 128 + r, 128 + r), outline=(251, 77, 32), width=12)
        for x in (20, 236):
            for y in (20, 236):
                d.line(((x, y), (x * 0.6 + 51, y * 0.6 + 51)), fill=CREAM, width=14)
    else:
        d.rounded_rectangle((3, 3, 252, 252), 22, fill=(0, 101, 108), outline=SUN, width=11)
        for y in (24, 94, 164):
            d.polygon(((35, y + 34), (128, y), (221, y + 34), (221, y + 65), (128, y + 32), (35, y + 65)),
                      fill=CREAM if y != 94 else JADE)
    return im


def _lintel(stela: Image.Image) -> Image.Image:
    im = Image.new('RGB', (1024, 128), (12, 63, 68))
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 1019, 123), outline=SUN, width=6)
    # Twin gold guardians and the winged sun, in the same stonework as the murals.
    scorpion = stela.resize((100, 100), Image.Resampling.LANCZOS)
    for side in (-1, 1):
        im.paste(scorpion, (462 + side * 345, 14), scorpion)
        for i, colour in enumerate((CREAM, SUN, JADE)):
            y = 25 + i * 27
            end = 277 - 36 * i
            d.polygon([(512 + side * x, y + v) for x, v in ((24, 0), (end, 0), (end - 30, 19), (24, 19))], colour)
    for r, colour in ((52, INK), (47, SUN), (36, RUST), (26, SUN), (16, CREAM)):
        d.ellipse((512-r, 64-r, 512+r, 64+r), colour)
    for x in (51, 973):
        for r, colour in ((33, SUN), (19, RUST), (10, JADE)):
            d.polygon(((x - r, 64), (x, 64 - r), (x + r, 64), (x, 64 + r)), fill=colour)
    return im


def make(img, bands, out) -> None:
    tx.skies(img('tex_sp_sky'), out, 'sp_sky')
    for name in ('palm', 'fern', 'stela'):
        source = tx.alpha_crop(img('tex_sp_' + name))
        source[..., 3] = np.clip(source[..., 3] * 1.65, 0, 255)
        card = tx.fit(source, 512, 512, pad=True)
        tx.cutout(card, out / f'sp_cut_{name}.png')
        if name == 'stela':
            tx.save(np.asarray(_lintel(card)), out / 'sp_name.jpg')
    for name in ('ashlar', 'floor', 'rock', 'relief', 'moss', 'gold'):
        tile = tx.load(img('tex_sp_' + name), 512)
        if name in ('relief', 'gold'):
            tile = tx.mirror_tile(tile)
        else:
            tile = tx.crossfade_tile(tile)
        if name == 'ashlar':
            ashlar = tile
            continue
        if name == 'floor':
            floor = tx.tone(tile, 0.85, 0.16)
        tx.save(tile, out / f'sp_{name}.jpg')
    tx.save(np.asarray(_fresco()) * (0.72 + ashlar.mean(axis=2, keepdims=True) / 575), out / 'sp_fresco.jpg')
    tx.save(np.dstack([ashlar, tx.blob_alpha(512, 512, 23)]), out / 'sp_ashlar.png')
    for name, base, stripe, dark in (('steps', ashlar, CREAM, RUST), ('obsidian', floor, SUN, INK),
                                     ('jade', ashlar * [0.42, 1.04, 1.65], JADE, INK),
                                     ('ochre', ashlar * [1.13, 0.65, 0.62], CREAM, RUST),
                                     ('royal', floor * [1.13, 0.83, 1.24], SUN, RUST)):
        road = _road(base, stripe, dark, stepped=name == 'steps')
        tx.save(np.dstack([road, tx.blob_alpha(512, 512, 20)]), out / f'sp_{name}.png')
    for name in ('left', 'right', 'pool', 'sluice', 'jump', 'claw', 'swing'):
        tx.save(np.asarray(_sign(name)), out / f'sp_sign_{name}.jpg')
    for name in ('boost', 'target'):
        tx.cutout(_pad(name == 'target'), out / f'sp_cut_{name}.png')
    rng = np.random.default_rng(411)
    y, x = np.indices((256, 256))
    fibre = rng.uniform(0.65, 1.03, (1, 256)) + 0.07 * np.cos((y + x / 4) * np.pi / 8)
    tx.save(fibre[..., None] * [242, 172, 68], out / 'sp_thatch.jpg')
    tx.save(np.full((32, 32, 3), 250), out / 'sp_light.jpg')
