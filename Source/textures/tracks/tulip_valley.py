# myoo-ignore: comments-in-file-header
"""Paint the polder's sign boards, enamelled timber and the wet planks of the mill run."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import texlib as tx
from process_textures import tulip_valley

INK, TEAL, CREAM, VERMILION = '#102f49', '#098589', '#fff0bd', '#de3835'
OCHRE, NAVY, JADE, GOLD = '#d68832', '#245486', '#44ab6c', '#ffc533'


def _tulip(draw: ImageDraw.ImageDraw, x: int, y: int) -> None:
    def shape(colour: str, *points: tuple[int, int]) -> None:
        draw.polygon([(x + dx, y + dy) for dx, dy in points], colour)

    shape(TEAL, (-8, 84), (-10, 4), (8, 7), (6, 48), (35, 18), (75, 4), (49, 56), (17, 74))
    shape(JADE, (-7, 85), (-40, 59), (-71, 16), (-35, 26), (4, 68), (27, 38), (52, 23), (36, 57))
    shape('#963343', (-59, -79), (-29, -59), (1, -92), (30, -57), (62, -77), (56, -17), (31, 12), (-8, 19), (-46, 2))
    shape(VERMILION, (-59, -79), (-29, -59), (1, -92), (30, -57), (62, -77), (47, -19), (11, 6), (-23, 1), (-44, -15))
    shape('#ff7553', (-47, -62), (-23, -44), (-2, -13), (-32, -27))
    shape('#ffb776', (-16, -58), (0, -80), (20, -54), (4, -39))


def _marquee(draw: ImageDraw.ImageDraw) -> None:
    draw.rectangle((0, 0, 1024, 255), INK)
    draw.rounded_rectangle((12, 12, 1011, 243), 30, TEAL, CREAM, 9)
    draw.rounded_rectangle((25, 28, 998, 227), 34, NAVY, GOLD, 5)
    for x in (123, 901):
        draw.ellipse((x - 90, 34, x + 90, 222), CREAM, INK, 6)
        _tulip(draw, x, 128)
    # A mill at sunset between two banks of striped flower beds.
    draw.ellipse((428, 40, 596, 208), GOLD)
    for side in (-1, 1):
        for i, colour in enumerate((JADE, VERMILION, GOLD, CREAM)):
            start = 512 + side * (55 + i * 15)
            end = 512 + side * (56 + i * 56)
            draw.polygon([(start, 155), (start + side * 11, 155), (end + side * 48, 213), (end, 213)], colour)
        for x, y in ((169, 79), (235, 113)):
            cx = 512 + side * x
            draw.line([(cx - 30, y), (cx, y + 13), (cx + 30, y)], CREAM, 9)
    draw.polygon([(456, 206), (478, 102), (546, 102), (568, 206)], CREAM, INK, 6)
    draw.polygon([(455, 106), (512, 58), (569, 106)], VERMILION, INK, 6)
    draw.rounded_rectangle((500, 156, 524, 206), 9, INK)
    for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        draw.polygon([(512 + u*dx - v*dy, 120 + u*dy + v*dx)
                      for u, v in ((0, 0), (76, -62), (82, -34), (16, 3))], TEAL, INK, 5)
    draw.ellipse((495, 103, 529, 137), VERMILION, INK, 5)


def _paintwork() -> np.ndarray:
    image = Image.new('RGB', (1024, 512), CREAM)
    draw = ImageDraw.Draw(image)
    _marquee(draw)
    # The lower tiles hold the warning sign, cheese wheel, tulip and joinery colours.
    for x, ground in ((0, GOLD), (256, TEAL), (512, CREAM)):
        draw.rectangle((x, 256, x + 255, 511), INK)
        draw.rounded_rectangle((x + 10, 266, x + 245, 501), 24, ground, VERMILION if not x else CREAM, 10)
    draw.polygon([(48, 406), (48, 365), (127, 357), (137, 306), (193, 306), (203, 398), (130, 411)], INK)
    draw.rectangle((147, 320, 181, 357), CREAM)
    draw.rectangle((78, 325, 91, 371), INK)
    draw.rectangle((44, 377, 119, 398), VERMILION)
    for x, r in ((75, 31), (168, 50)):
        draw.ellipse((x - r, 415 - r, x + r, 415 + r), INK, GOLD, 5)
        draw.ellipse((x - r // 3, 415 - r // 3, x + r // 3, 415 + r // 3), CREAM)
    draw.rounded_rectangle((292, 353, 476, 448), 35, '#a8232d', INK, 5)
    draw.ellipse((292, 309, 476, 395), VERMILION, INK, 6)
    draw.polygon([(390, 350), (464, 377), (406, 395), (407, 439), (391, 404)], OCHRE)
    draw.polygon([(390, 350), (464, 377), (464, 426), (390, 402)], GOLD)
    for x, y, r in ((406, 373, 6), (442, 389, 10), (417, 398, 5)):
        draw.ellipse((x - r, y - r, x + r, y + r), OCHRE)
    draw.arc((307, 324, 427, 379), 177, 285, '#ff9972', 7)
    _tulip(draw, 640, 384)
    for i, colour in enumerate((INK, TEAL, CREAM, VERMILION, OCHRE, NAVY, JADE, GOLD)):
        x, y = 768 + i % 4 * 64, 256 + i // 4 * 128
        draw.rectangle((x, y, x + 63, y + 127), colour)
        draw.line((x, y + 5, x + 63, y + 5), CREAM, 3)
        draw.line((x, y + 122, x + 63, y + 122), INK, 5)
    grain = tx.wood(512).mean(axis=2)
    grain = np.tile(grain / grain.mean(), (1, 2))
    return np.asarray(image) * (0.72 + 0.28 * grain[..., None])


def _deck() -> np.ndarray:
    """Transverse oak with staggered joints, coach bolts and painted edges."""
    rng = np.random.default_rng(59)
    grain = tx.wood(512).mean(axis=2)
    grain /= grain.mean()
    image = Image.new('RGB', (512, 512))
    draw = ImageDraw.Draw(image)
    for y in range(0, 512, 32):
        joint = int(rng.integers(140, 370))
        for left, right in ((0, joint), (joint, 512)):
            colour = tuple(int(c) for c in np.array([185, 125, 73]) * rng.uniform(.87, 1.06))
            draw.rectangle((left, y, right, y + 31), colour, '#70442f', 1)
            draw.line((left + 1, y + 2, right - 2, y + 2), '#f3bb76', 2)
            for x in (left + 8, right - 8):
                draw.ellipse((x - 3, y + 13, x + 3, y + 19), INK, '#f5cb91')
        for x in (20, 466):
            draw.rectangle((x, y + 1, x + 25, y + 30), CREAM if y % 64 else VERMILION)
    return np.asarray(image) * (0.48 + 0.52 * grain[..., None])


def make(img, bands: Path, out: Path) -> None:
    """Keep the polder grasses, flowers and skies alongside the painted set pieces."""
    tulip_valley(img, out)
    tx.save(_paintwork(), out / 'tv_enamel.jpg')
    tx.save(_deck(), out / 'tv_lockdeck.jpg')
