# myoo-ignore: comments-in-file-header
"""Paint the lettering, station clock and siding of the Dusty Gulch railroad."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import texlib as tx
from process_textures import dusty_gulch


def _signs(boards: np.ndarray) -> np.ndarray:
    cream, gold, ink = '#fff1be', '#f0b74a', '#411f17'
    atlas = Image.new('RGB', (1024, 512), ink)
    draw = ImageDraw.Draw(atlas)
    fonts = Path('/System/Library/Fonts/Supplemental')
    slab = ImageFont.truetype(fonts / 'SuperClarendon.ttc', 108, index=6)
    engraved = ImageFont.truetype(fonts / 'Copperplate.ttc', 54, index=2)
    for i, (name, paint) in enumerate((('ALL ABOARD!', '#0b5757'), ('MIND THE HORNS', '#982c17'),
                                       ('GOLD OR BUST!', '#293445'), ('TICKETS', '#0b5757'))):
        y = 128 * i
        width = 512 if i == 3 else 1024
        draw.rectangle((4, y + 4, width - 5, y + 123), fill=paint, outline=gold, width=5)
        draw.rectangle((13, y + 13, width - 14, y + 114), outline=cream, width=2)
        for x in (51, width - 51):
            draw.regular_polygon((x, y + 64, 24), 4, fill=gold, outline=ink)
            draw.ellipse((x - 6, y + 58, x + 6, y + 70), fill=ink)
        mask = Image.new('L', (1400, 128))
        ImageDraw.Draw(mask).text((16, 8), name, font=slab, anchor='lt', fill=255)
        letters = mask.crop(mask.getbbox()).resize((width - 164, 77), Image.Resampling.LANCZOS)
        atlas.paste(ink, (86, y + 31, width - 78, y + 108), letters)
        atlas.paste(cream, (82, y + 25, width - 82, y + 102), letters)
    draw.ellipse((516, 388, 636, 508), fill=cream, outline=gold, width=5)
    for angle in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        x, y = 576 + 46 * np.sin(angle), 448 + 46 * np.cos(angle)
        draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=ink)
    draw.line(((554, 433), (576, 448), (602, 424)), fill=ink, width=8)
    draw.ellipse((570, 442, 582, 454), fill='#b62814')
    # Diagonal red and ivory stripes on the warning paddles.
    draw.rectangle((640, 384, 767, 511), fill=cream)
    for x in (640, 704):
        draw.polygon(((x, 511), (x + 32, 384), (x + 63, 384), (x + 31, 511)), fill='#d23216')
    for y, name, colour in ((384, 'HOTEL', '#4d2849'), (448, 'BANK', '#1d4152')):
        draw.rectangle((770, y + 2, 1021, y + 61), fill=colour, outline=gold, width=3)
        draw.text((896, y + 32), name, anchor='mm', fill=cream, font=engraved)
    return np.asarray(atlas) * (0.78 + np.tile(boards, (1, 2, 1)) * 0.22 / 255)


def make(img, bands: Path, out: Path) -> None:
    """Use the original Grand Tour surfaces and weather skies alongside the new painted timbers."""
    dusty_gulch(img, out)
    boards = tx.load(img('tex_dg_planks'), 512)
    grain = np.minimum(255, boards.mean(axis=2, keepdims=True) * 1.2 + 112)
    tx.save(np.repeat(grain, 3, axis=2), out / 'dg_siding.jpg')
    tx.save(_signs(grain), out / 'dg_signs.jpg')
