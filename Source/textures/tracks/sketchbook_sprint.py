# myoo-ignore: comments-in-file-header
"""Drawn stationery, die-cut mascots and the bristled strokes of Sketchbook Sprint."""
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

import texlib as tx

BLENDS = ('sk_paper', 'sk_ivory')
FONT = '/System/Library/Fonts/MarkerFelt.ttc'
INK = '#24204c'
PAINTS = ('#f64a63', '#ff922e', '#ffd63c', '#2bc18a', '#23a8d7', '#6768db', '#bb4bd4')


def _star(x, y, r, rays=5, depth=.49):
    return [(x+sin(k*tau/(2*rays))*r*(depth if k%2 else 1), y-cos(k*tau/(2*rays))*r*(depth if k%2 else 1))
            for k in range(2*rays)]


def title() -> np.ndarray:
    """Outlined pop lettering, a crayon underline and spiral holes along the top."""
    im = Image.new('RGB', (2048, 400), '#fff3d4')
    d = ImageDraw.Draw(im)
    for i in range(6):
        d.line((0, 60+i*60, 2048, 60+i*60), '#8acfdc', 3)
    for i in range(28):
        x = i*74+22
        d.ellipse((x, 7, x+32, 39), INK)
        d.rounded_rectangle((x+10, -16, x+26, 27), 8, '#bcbbe1', INK, 3)
    for i, x in enumerate((101, 1947)):
        d.polygon(_star(x, 199, 99), INK)
        d.polygon(_star(x, 199, 80), '#ffca20')
        d.ellipse((x-19, 179, x-6, 202), INK)
        d.ellipse((x+6, 179, x+19, 202), INK)
        d.arc((x-18, 192, x+18, 220), 12, 168, INK, 6)
    font = ImageFont.truetype(FONT, 196, index=1)
    for x, word, colour in ((501, 'Ready,', PAINTS[0]), (994, 'Set,', PAINTS[4]), (1505, 'Draw!', PAINTS[2])):
        for y, paint, width, border in ((207, INK, 17, INK), (193, colour, 16, INK), (189, colour, 5, 'white')):
            d.text((x, y), word, paint, font, anchor='mm', stroke_width=width, stroke_fill=border)
    for i in range(7):
        x = 170+i*243
        for k in range(4):
            d.line((x+7*k, 342+k*8, x+247+7*k, 332+k*8), PAINTS[i], 11)
    # PC Low uploads the half-size mip. Its dimensions must still fit whole 4-pixel DXT blocks.
    return np.asarray(im.resize((1536, 304), Image.Resampling.LANCZOS))


def doodles() -> Image.Image:
    """Three paper fans: star, winking sun and a paint drop. Give each a cut white outline."""
    im = Image.new('RGBA', (1536, 512))
    d = ImageDraw.Draw(im)
    for i in range(3):
        x = 256+i*512
        d.rounded_rectangle((x-103, 375, x+103, 512), 22, '#fff3cf', INK, 11)
        for r, col in ((245, '#fff9e2'), (226, INK), (200, ('#ffcb31', '#f77538', '#30ccc6')[i])):
            if i == 2:
                d.polygon(((x, 247-r), (x-.67*r, 264), (x+.67*r, 264)), col)
                d.ellipse((x-.72*r, 270-.62*r, x+.72*r, 270+.8*r), col)
            else:
                d.polygon(_star(x, 252, r, 5 if i == 0 else 11, .65 if i == 0 else .78), col)
        if i == 1:
            d.ellipse((x-126, 124, x+126, 376), '#ffce47')
        for sign in (-1, 1):
            cx = x+sign*48
            if i == 1 and sign < 0:
                d.arc((cx-26, 214, cx+24, 256), 180, 355, INK, 13)
            else:
                d.ellipse((cx-19, 205, cx+17, 263), INK)
                d.ellipse((cx-9, 209, cx+2, 225), 'white')
            cx = x+sign*81
            d.ellipse((cx-23, 268, cx+23, 289), '#fa6e73')
        d.chord((x-46, 247, x+46, 324), 0, 180, INK)
        d.chord((x-26, 291, x+26, 316), 0, 180, '#ef637e')
    return im.resize((1152, 384), Image.Resampling.LANCZOS)


def _stroke(rng, brush: bool) -> Image.Image:
    im = Image.new('RGBA', (256, 512))
    d = ImageDraw.Draw(im)
    for i in range(220):
        x = int(rng.integers(10, 245))
        a, b = int(rng.integers(14, 89)), int(rng.integers(411, 496))
        value = int(rng.integers(178, 252))
        if brush:
            d.line((x-4, a, x+5, 151, x-1, 352, x+2, b), (value, value, value), 7)
        else:
            for _ in range(20):
                y = int(rng.integers(a, b))
                d.line((x-4, y-3, x+3, y+5), (value, value, value), 4)
    if brush:
        for x, y, r in ((38, 40, 14), (218, 462, 13), (147, 30, 7), (207, 18, 11), (75, 491, 11)):
            d.ellipse((x-r, y-r, x+r, y+r), '#dedede')
        for x in (20, 77, 201):
            d.arc((x, 43, x+26, 370), 140, 218, 'white', 5)
    return im


def _dash() -> Image.Image:
    im = Image.new('RGBA', (384, 512))
    d = ImageDraw.Draw(im)
    for y in (22, 168, 314):
        for s, col in ((0, INK), (15, '#f35418'), (27, '#ffec37')):
            d.polygon(((12+s, y+85), (194, y+s/2), (372-s, y+85), (372-s, y+178-s),
                       (194, y+99-s/2), (12+s, y+178-s)), col)
    return im


def _ruled(grid: bool) -> np.ndarray:
    im = Image.new('RGB', (512, 512), '#e6f4f0' if grid else '#fff3d4')
    d = ImageDraw.Draw(im)
    for y in range(0, 512, 32 if grid else 64):
        d.line((0, y, 512, y), '#8fbcd4', 2)
        if grid:
            d.line((y, 0, y, 512), '#8fbcd4', 2)
    d.line((54, 0, 54, 512), '#f97c6d', 4)
    if not grid:
        for x, y, ink in ((22, 42, '#df5c66'), (482, 263, '#4081be'), (26, 348, '#5199b2')):
            d.polygon(_star(x, y, 22), ink)
        d.line([(489+11*sin(y/12), y) for y in range(26, 213)], '#6b6dac', 4)
        d.arc((453, 335, 501, 382), 0, 340, '#d5717c', 4)
        d.arc((455, 339, 505, 388), 88, 330, '#d5717c', 3)
    return np.asarray(im, float)


def _ruler(wood: np.ndarray) -> np.ndarray:
    im = Image.new('RGB', (512, 512), '#fbd151')
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype(FONT, 35, index=1)
    for i in range(32):
        length = 61 if not i%8 else 36 if not i%4 else 19
        y = 16*i+8
        for x, end in ((0, length), (511, 511-length)):
            d.line((x, y, end, y), INK, 4 if not i%4 else 2)
        if not i%8:
            d.text((89, y+21), str(4-i//8), INK, font, anchor='mm')
    return np.asarray(im) * (.79 + .29*wood.mean(2, keepdims=True)/210)


def make(img, bands: Path, out: Path) -> None:
    rng = np.random.default_rng(1974)
    oak = tx.crossfade_tile(tx.load(img('tex_fr_cedar'), 512))
    # Use the tooth of painted enamel for the props without inheriting the source image's colours.
    tooth = tx.crossfade_tile(tx.load(img('tex_ck_frost'), 512)).mean(2, keepdims=True)
    grain = rng.normal(0, 3, (512, 512, 1)) + (tooth-tooth.mean())*.23
    tx.save(grain*1.35+(242, 242, 242), out/'sk_gouache.jpg')
    tx.save(oak, out/'sk_oak.jpg')
    tx.save(_ruled(True)+grain, out/'sk_graph.jpg')
    tx.save(_ruler(oak)+grain, out/'sk_ruler.jpg')
    tx.save(title(), out/'sk_title.jpg')
    tx.save(grain+(190, 220, 228), out/'sk_ivory.jpg')
    paper = _ruled(False)
    tx.save(paper+grain, out/'sk_paper.jpg')
    tx.cutout(doodles(), out/'sk_cut_doodle.png')
    tx.cutout(_stroke(rng, True), out/'sk_cut_smear.png')
    tx.cutout(_stroke(rng, False), out/'sk_cut_dust.png')
    tx.cutout(_dash(), out/'sk_cut_dash.png')
    y, x = np.indices((512, 512))
    pigment = np.array([(239, 64, 86), (249, 146, 44), (255, 215, 72), (46, 199, 144),
                        (57, 178, 232), (87, 107, 223), (171, 82, 214), (255, 120, 166)])
    u = (x%64 - 31.5)/32
    light = .98 - .51*u**8 - .1*u + .14*np.exp(-((u+.42)/.14)**2)
    barrels = pigment[x//64]*light[..., None]
    barrels[(y < 7) | (y > 503)] *= .51
    barrels[(y > 26) & (y < 35)] = (248, 219, 97)
    tx.save(barrels+grain, out/'sk_barrels.jpg')
    tx.save(np.rot90(barrels+grain), out/'sk_stripes.jpg')
    lines = (.92 + .084*np.cos(y*tau/9) - .16*(y%16 == 0))[..., None]
    tx.save((253, 229, 197)*lines+grain, out/'sk_pages.jpg')
    flutes = (.87 + .11*np.cos(x*tau/32) - .09*np.cos(x*tau/16))[..., None]
    tx.save((231, 154, 87)*flutes+grain, out/'sk_corrugated.jpg')
    card = (218, 161, 98) + grain*1.4
    card[(x < 19) | (x > 493)] *= .62
    card[((x < 12) | (x > 500)) & (y%42 < 24)] = (248, 239, 210)
    tx.save(card, out/'sk_card.jpg')
    slate = (54, 104, 111) + grain*1.1 + 98*gaussian_filter(grain, (3, 35, 0), mode='wrap')/24
    tx.save(slate, out/'sk_chalk.jpg')
    for edge in (31, 481):
        line = abs(x-edge+2*np.sin(tau*y/128)) < 3
        slate[line] += 115
    fabric = (1+.046*np.sin(tau*x/6)+.06*np.cos(tau*y/8))[..., None]
    ribbon = fabric*(225, 40, 70)
    ribbon[((x < 36) | (x > 476)) & (y%32 < 23)] = (255, 215, 109)
    for name, tile in (('page', paper+grain), ('slate', slate), ('ribbon', ribbon+grain)):
        tx.save(np.dstack((tile, tx.blob_alpha(512, 512, 18))), out/f'sk_{name}.png')
    tx.skies(img('tex_sk_sky'), out, 'sk_sky', ('rain',))
