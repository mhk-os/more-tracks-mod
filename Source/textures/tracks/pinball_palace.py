# myoo-ignore: comments-in-file-header
"""Screen-printed lacquer, chaser lamps and backglass for Pinball Palace."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import texlib as tx

FONT = Path('/System/Library/Fonts/Supplemental/Phosphate.ttc')


def _star(draw, x, y, radius, colour):
    pts = [(x + np.sin(i * np.pi / 5) * radius * (0.46 if i % 2 else 1),
            y - np.cos(i * np.pi / 5) * radius * (0.46 if i % 2 else 1)) for i in range(10)]
    draw.polygon(pts, colour)


def _display(text: str, score: bool) -> np.ndarray:
    panel = Image.new('RGB', (1536, 384), '#210d40')
    pen = ImageDraw.Draw(panel)
    pen.rounded_rectangle((10, 10, 1525, 373), 70, '#241145' if score else '#9c175c', '#ffbd39', 17)
    pen.rounded_rectangle((42, 42, 1493, 341), 47, '#190d32' if score else '#3f187b', '#fc577a', 8)
    for i in range(24):
        for y in (28, 355):
            x = 89 + i * 59
            pen.ellipse((x - 10, y - 10, x + 10, y + 10), '#fffbab' if i % 2 else '#fff8ed')
    for x in (136, 1400):
        _star(pen, x, 191, 82, '#ff5464')
        _star(pen, x, 185, 66, '#fff272')
    if score:
        tx.seven_segment(pen, (768, 192), text, 193, '#ffdc51', '#55203d')
    else:
        font = ImageFont.truetype(FONT, 246, index=1)
        length = font.getlength(text)
        if length > 1020:
            font = font.font_variant(size=int(246 * 1020 / length))
        for y, ink, border, width in ((208, '#f4496d', '#210d40', 19), (188, '#ff9b25', '#b11d3b', 10),
                                      (178, '#17619b', '#30bdd7', 4)):
            pen.text((768, y), text, ink, font, anchor='mm', stroke_width=width, stroke_fill=border)
        # Fine coloured inlay down the middle of the back-painted block lettering.
        pen.text((768, 178), text, '#fff8d2', ImageFont.truetype(FONT, font.size, index=0), anchor='mm')
    return np.asarray(panel)


def make(img, bands, out: Path) -> None:
    grain = tx.crossfade_tile(tx.load(img('tex_jx_brass'), 512)).mean(2)
    grain = np.clip((grain - grain.mean()) / 245, -.25, .16)
    y, x = np.indices(grain.shape) / 512
    for name, colour, trim in (('chute', '#37689e', '#51efe1'), ('fan', '#593f88', '#f958ad'),
                                ('rail', '#285479', '#55ccee'), ('return', '#403572', '#ff9345'),
                                ('pot', '#963776', '#ffbe3d'), ('alley', '#316e85', '#66ffca')):
        board = Image.new('RGB', (512, 512), colour)
        pen = ImageDraw.Draw(board)
        for side in (-1, 1):
            for k, width, ink in ((1, 15, '#1e193c'), (20, 9, trim), (29, 3, '#fff6bf')):
                u = 256 + side * (256 - k)
                pen.line((u, 0, u, 512), ink, width)
            for v in range(32, 512, 64):
                u = 256 + side * 199
                pen.ellipse((u-7, v-7, u+7, v+7), '#262450')
                pen.ellipse((u-4, v-5, u+4, v+3), trim)
            for v in (84, 340):
                pen.line((256+side*175, v+68, 256+side*125, v+18, 256+side*98, v+18), trim, 4)
        _star(pen, 256, 256, 88, trim)
        _star(pen, 256, 256, 78, colour)
        _star(pen, 256, 256, 26, trim)
        lit = np.asarray(board) * (1 + grain * .45 - .35 * (x * 2 - 1) ** 6)[..., None]
        tx.save(np.dstack((lit, tx.blob_alpha(512, 512, 16))), out / f'pp_{name}.png')
    glow = 1 - np.hypot((x * 4 % 1) - .5, (y * 4 % 1) - .5)
    tx.save((.75 + grain + .45 * glow)[..., None] * (53, 38, 90), out / 'pp_field.jpg')
    tx.save((.95 + grain * .5)[..., None] * (255, 255, 255), out / 'pp_enamel.jpg')
    stripe = np.where(((x + y) * 3 % 1 < .5)[..., None], (255, 157, 36), (195, 32, 93))
    tx.save(stripe * (1 + grain)[..., None], out / 'pp_stripe.jpg')
    for name, text in [('title', 'PLAY BALL!'), ('score', '1 250 000'), ('bonus', '5X BONUS'), ('extra', 'EXTRA BALL')]:
        tx.save(_display(text, name == 'score'), out / f'pp_{name}.jpg')
    tx.skies(img('tex_pp_sky'), out, 'pp_sky', ('rain',))
