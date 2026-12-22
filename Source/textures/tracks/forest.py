# myoo-ignore: comments-in-file-header
"""Timber, end grain, rushing water and enamel trail signs for Forest."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

import texlib as tx

BLENDS = ('fr_moss', 'fr_gravel')


def signs() -> np.ndarray:
    """Six route badges; a switchback arrow is mirrored in the UVs for the other direction."""
    pine, gold, cream, rust = '#123e37', '#ffbc37', '#fff4bd', '#942f19'
    sheet = Image.new('RGB', (1024, 768), pine)
    font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Rockwell.ttc', 84, index=2)
    for i, caption in enumerate(('', '', '', 'LOGS!', 'JUMP!', '')):
        plate = Image.new('RGB', (512, 256), pine)
        ink = ImageDraw.Draw(plate)
        bg = (pine, pine, '#036499', rust, rust, pine)[i]
        ink.rounded_rectangle((7, 7, 504, 248), 28, fill=bg, outline=gold, width=11)
        for x in (34, 478):
            for y in (35, 221):
                ink.ellipse((x - 6, y - 6, x + 6, y + 6), fill=cream)
        if caption:
            ink.text((256, 171), caption, font=font, anchor='mm', fill=cream,
                     stroke_width=5, stroke_fill='#382218')
        if i == 0:
            ink.ellipse((173, 32, 339, 198), gold)
            ink.polygon([(110, 183), (217, 67), (260, 117), (300, 75), (411, 183)], cream)
            ink.polygon([(110, 183), (190, 105), (215, 136), (234, 117), (260, 153), (300, 110),
                         (315, 124), (331, 110), (411, 183)], '#4c9863')
            for x, height in ((93, 4), (154, 3), (358, 3), (419, 4)):
                ink.rectangle((x-8, 172, x+8, 213), gold)
                for level in range(height):
                    y = 187 - 36*level
                    ink.polygon([(x, y-44), (x+47, y+11), (x-47, y+11)], '#98cc51', pine, 6)
            ink.polygon([(256, 164), (324, 218), (177, 218)], gold)
        elif i in (1, 2):
            ink.polygon([(90, 138), (275, 81), (248, 40), (417, 48), (342, 159), (316, 123), (119, 184)], gold)
            if i == 1:
                ink.line([(209, 211), (280, 161), (319, 201), (366, 174), (422, 211)], cream, 14)
            else:
                for x in range(91, 410, 80):
                    ink.arc((x, 165, x+80, 212), 0, 180, cream, 12)
                plate = plate.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        elif i == 3:
            for x in (184, 256, 328):
                for r, col in ((34, cream), (27, '#603711'), (20, gold), (10, rust)):
                    ink.ellipse((x - r, 72 - r, x + r, 72 + r), fill=col)
        elif i == 4:
            ink.polygon([(144, 106), (209, 63), (209, 106)], fill=cream)
            ink.polygon([(303, 106), (303, 63), (368, 106)], fill=cream)
            ink.arc((186, 36, 326, 202), 211, 329, fill=gold, width=10)
        else:
            for x in (76, 207):
                ink.polygon([(x, 43), (x + 95, 43), (x + 209, 128), (x + 95, 213),
                             (x, 213), (x + 113, 128)], fill=gold)
        sheet.paste(plate, (i % 2 * 512, i // 2 * 256))
    return np.asarray(sheet)


def endgrain() -> np.ndarray:
    """Off-centre annual rings and radial splits on a fresh cut."""
    z, x = np.mgrid[-1:1:256j, -1:1:256j]
    angle = np.arctan2(z, x)
    r = np.hypot(x - 0.06, z + 0.08) + 0.025 * np.sin(angle * 3) + 0.009 * np.cos(angle * 9)
    light = 0.98 - 0.36 * (0.5 + 0.5 * np.cos(51 * r + 0.7 * np.sin(r * 17))) ** 5
    light -= 0.42 * (np.hypot(x, z) > 0.92)
    for a in (0.4, 2.8, -1.32):
        light *= np.where(np.abs(angle - a - 0.014 * np.cos(r * 20)) < 0.043 * np.clip(r - 0.37, 0, 1), 0.4, 1)
    return light[..., None] * [251, 191, 108]


def current() -> np.ndarray:
    """Long foam trails broken up into flecks. UVs follow the stream down the sluices."""
    rng = np.random.default_rng(216)
    streaks = gaussian_filter(rng.normal(size=(512, 512)), (27, 4), mode='wrap')
    froth = gaussian_filter(rng.normal(size=(512, 512)), (8, 2), mode='wrap')
    peaks = np.clip(streaks / streaks.std() * 0.24 + froth / froth.std() * 0.09 + 0.31, 0, 1)
    peaks = np.where(peaks > 0.64, 1, peaks * 0.72)
    return [21, 124, 157] + peaks[..., None] * [205, 124, 98]


def make(img, bands: Path, out: Path) -> None:
    tx.skies(img('tex_fr_sky'), out, 'fr_sky', ('rain',))
    for name in ('bark', 'canopy', 'moss', 'cliff'):
        tile = tx.crossfade_tile(tx.load(img('tex_fr_' + name), 512))
        tx.save(tile, out / f'fr_{name}.jpg')
    loam = tx.crossfade_tile(tx.load(img('tex_fr_loam'), 512))
    stone = tx.crossfade_tile(tx.load(img('tex_fr_cliff'), 512))
    gravel = tx.tone(loam, 0.51, 0.09) * 0.78 + stone * 0.22
    tx.save(gravel, out / 'fr_gravel.jpg')
    cedar = tx.crossfade_tile(tx.load(img('tex_fr_cedar'), 512), 0.09)
    bark = tx.crossfade_tile(tx.load(img('tex_fr_bark'), 512))
    alpha = tx.blob_alpha(512, 512, 19)
    for name, tile in (('loam', loam), ('shingle', gravel), ('heart', 0.6 * bark + 0.4 * cedar),
                       ('planks', cedar.transpose(1, 0, 2))):
        tx.save(np.dstack((tile, alpha)), out / f'fr_{name}.png')
    tx.save(endgrain(), out / 'fr_rings.jpg')
    tx.save(signs(), out / 'fr_badges.jpg')
    tx.save(current(), out / 'fr_current.jpg')
    tx.save(np.full((32, 32, 3), 249, dtype=np.uint8), out / 'fr_enamel.jpg')
    tree = tx.fit(tx.alpha_crop(img('tex_fr_tree')), 256, 768)
    atlas = Image.new('RGBA', (768, 768))
    for i, tint in enumerate(((1, 1, 1), (0.86, 0.96, 1), (1, 0.94, 0.73))):
        pixels = np.asarray(tree) * (*tint, 1)
        if i == 1:
            pixels = pixels[:, ::-1]
        atlas.paste(Image.fromarray(pixels.astype(np.uint8)), (256 * i, 0))
    tx.cutout(atlas, out / 'fr_cut_sequoias.png')
    for plant in ('fern', 'oak'):
        tx.cutout(tx.fit(tx.alpha_crop(img('tex_fr_' + plant)), 512, 384), out / f'fr_cut_{plant}.png')
