# myoo-ignore: comments-in-file-header
"""Marsh greens, willow fronds, lily leaves, enamel signs and ribbed paper lanterns."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import texlib as tx

BLENDS = ('ff_moss', 'ff_clay')


def willow(tree: bool) -> Image.Image:
    """Layer strokes of sun on drooping willow leaves. The same boughs fringe the tunnel."""
    canvas = Image.new('RGBA', (512, 512))
    pen = ImageDraw.Draw(canvas)
    rng = np.random.default_rng(375)
    if tree:
        for x in (136, 198, 277, 349):
            pen.line([(261, 500), (248, 330), (x, 250), (x, 124)], '#573443', 26)
        pen.polygon([(174, 512), (224, 472), (243, 339), (197, 194), (284, 280), (276, 443), (331, 512)], '#6d4242')
        pen.line([(223, 503), (256, 434), (253, 325), (230, 269)], '#a86449', 11)
    for layer, colors in enumerate((('#133649', '#175357', '#207356'), ('#155459', '#338563', '#5dab55'),
                                    ('#299076', '#8abc4a', '#d2db5e'))):
        for x in range(24, 492, 9):
            arch = ((x - 256) / 232) ** 2 if tree else 0
            y = int(194 * arch + rng.uniform(8, 41) - (0 if tree else 62))
            length = int(rng.uniform(275, 392) - 155 * arch - 86 * layer) if tree else int(rng.uniform(240, 488) - 78 * layer)
            bend = rng.uniform(-12, 12)
            for i in range(0, length, 8):
                u = x + bend * np.sin(i * 0.02) + rng.uniform(-3, 3)
                w = rng.uniform(6, 12) * min(1, (length - i + 12) / 42)
                v = y + i
                pen.polygon([(u, v), (u + w, v + 9), (u + bend / 2, v + 30), (u - w, v + 12)],
                            colors[int(rng.integers(0, 3))])
    return canvas


def leaf() -> Image.Image:
    """Round landing pad with a wedge cut out, pink bud and raised veins."""
    pad = Image.new('RGBA', (512, 512))
    ink = ImageDraw.Draw(pad)
    for inset, color in ((8, '#215957'), (14, '#e1ea67'), (25, '#72b946'), (52, '#46a258'), (142, '#268860')):
        ink.pieslice([inset, inset, 512 - inset, 512 - inset], 21, 357, color)
    for a in np.linspace(.46, 6.14, 14):
        dx, dz = np.cos(a), np.sin(a)
        ink.polygon([(252 - 6 * dz, 253 + 6 * dx), (256 + 228 * dx, 256 + 228 * dz),
                     (260 + 6 * dz, 259 - 6 * dx)], '#a7d85a')
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
        dx, dz = np.cos(a), np.sin(a)
        ink.polygon([(256, 256), (256 + 24 * dx - 13 * dz, 256 + 24 * dz + 13 * dx),
                     (256 + 54 * dx, 256 + 54 * dz), (256 + 24 * dx + 13 * dz, 256 + 24 * dz - 13 * dx)], '#ff8cb0')
    ink.ellipse((239, 239, 273, 273), '#ffe974')
    return pad


def enamel() -> np.ndarray:
    """A firefly over the reeds, frog crossing pictogram, springboard and luminous arrow."""
    sheet = Image.new('RGB', (1024, 512), '#2c1837')
    lemon, cream, navy = '#ffe064', '#fffaca', '#202149'
    for i, ground in enumerate(('#17616b', '#a53847', '#107172', '#215862')):
        plate = Image.new('RGB', (512, 256), navy)
        ink = ImageDraw.Draw(plate)
        ink.rounded_rectangle((7, 7, 504, 248), 45, fill=ground, outline=lemon, width=12)
        if i == 0:
            for side in (-1, 1):
                for x, y in ((174, 75), (206, 129), (142, 158)):
                    cx = 256 + side*x
                    ink.line((cx, y, cx-side*14, 228), '#90cf67', 7)
                    ink.rounded_rectangle((cx-10, y-18, cx+10, y+33), 10, '#ffa544', navy, 4)
                for x, y in ((117, 62), (203, 47), (143, 123)):
                    cx = 256 + side*x
                    ink.polygon([(cx, y-16), (cx+7, y), (cx, y+16), (cx-7, y)], lemon)
            ink.ellipse((138, 108, 274, 222), '#83db65', navy, 6)
            ink.ellipse((151, 119, 257, 211), lemon)
            ink.ellipse((162, 139, 213, 192), cream)
            for box in ((157, 41, 254, 123), (220, 24, 279, 132)):
                ink.ellipse(box, '#abfff6', navy, 6)
            ink.ellipse((218, 98, 302, 184), navy)
            for x in (288, 326):
                ink.line((299, 103, x, 55), navy, 6)
                ink.ellipse((x-8, 47, x+8, 63), lemon)
            ink.ellipse((251, 76, 366, 176), '#ffad3f', navy, 7)
            for x in (293, 331):
                ink.ellipse((x-18, 87, x+16, 136), cream)
                ink.ellipse((x-2, 102, x+16, 127), navy)
            ink.arc((290, 119, 341, 157), 10, 170, navy, 5)
        elif i == 1:
            for x in (194, 318):
                ink.ellipse((x - 43, 36, x + 43, 122), '#92e344')
            ink.ellipse((129, 68, 382, 218), '#92e344')
            for x in (194, 318):
                ink.ellipse((x - 33, 48, x + 33, 114), cream)
                ink.ellipse((x - 16, 59, x + 19, 105), navy)
            ink.arc((169, 91, 343, 186), 12, 168, navy, 9)
            for x in (76, 434):
                ink.polygon([(x-26, 54), (x+24, 47), (x+12, 144), (x-12, 144)], cream)
                ink.ellipse((x-18, 157, x+18, 193), cream)
        elif i == 2:
            ink.polygon([(53, 193), (193, 113), (193, 193)], cream)
            ink.rectangle((318, 156, 454, 194), fill=cream)
            ink.arc((126, 54, 394, 227), 202, 356, lemon, 14)
            ink.polygon([(356, 115), (418, 95), (403, 150)], lemon)
        else:
            for y in (28, 121):
                ink.polygon([(52, y + 61), (256, y), (460, y + 61), (460, y + 106),
                             (256, y + 51), (52, y + 106)], cream if y == 28 else lemon)
        sheet.paste(plate, (512 * (i % 2), 256 * (i // 2)))
    return np.asarray(sheet)


def make(img, bands: Path, out: Path) -> None:
    tx.skies(img('tex_ff_sky'), out, 'ff_sky', ('rain',))
    moss, clay, cedar, bark, leaves = (tx.crossfade_tile(tx.load(img('tex_fr_' + name), 512))
                                       for name in ('moss', 'loam', 'cedar', 'bark', 'canopy'))
    tx.save(tx.tone(moss, .75, .1) * [.81, 1.13, 1.21], out / 'ff_moss.jpg')
    tx.save(tx.tone(clay, .5, .15), out / 'ff_clay.jpg')
    tx.save(tx.tone(bark, .57, .08), out / 'ff_root.jpg')
    tx.save(tx.tone(leaves, .8, .03) * [.52, .87, 1.31], out / 'ff_leaf.jpg')
    alpha = tx.blob_alpha(512, 512, 92)
    for name, tile in (('planks', tx.tone(cedar.transpose(1, 0, 2), .73, .13)),
                       ('silt', tx.tone(clay, .64, .18) * [1.01, .94, .94]),
                       ('peat', tx.tone(.67 * clay + .33 * bark, .65, .05) * [.89, .82, .98])):
        tx.save(np.dstack((tile, alpha)), out / f'ff_{name}.png')
    tx.cutout(willow(True), out / 'ff_willow.png')
    tx.cutout(willow(False), out / 'ff_fronds.png')
    tx.cutout(leaf(), out / 'ff_lily.png')
    tx.save(enamel(), out / 'ff_signs.jpg')
    v, u = np.mgrid[-1:1:128j, -1:1:128j]
    r = np.hypot(u, v)
    glow = np.maximum(0, 1 - r) ** 3 + .8 * np.exp(-110 * r**2)
    tx.save(glow[..., None] * [242, 255, 89], out / 'ff_halo.jpg')
    ribs = (.72 + .28 * np.cos(v * np.pi / 2) - .18 * np.cos(8 * np.pi * v) ** 14
            - .25 * np.cos(np.pi * u / 2 + np.pi / 2) ** 48)
    tx.save(ribs[..., None] * [298, 187, 69], out / 'ff_paper.jpg')
    tx.save(tx.tone(leaves, 0, .87), out / 'ff_paint.jpg')
