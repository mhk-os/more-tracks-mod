# myoo-ignore: comments-in-file-header
"""Textures of the North Pole (np_*): snow, sea ice, glacier and iceberg ice, the factory's bricks, floor and conveyor
belt, gift wrap, the sleigh runway, and the small painted ones (candy stripes, lit windows, enamelled iron, brass, lamp
glow, the bulbs of the strings of lights), the band of lit pines, and the skies with the northern lights at night.

    python3 Source/textures/process_textures.py <mod project root> north_pole
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import cave_snow
import texlib as tx

BLENDS = ("np_snow",)
RNG = np.random.default_rng(1225)


def make(img, bands: Path, out: Path) -> None:
    snow = tx.crossfade_tile(tx.load(img("tex_np_snow"), 512))
    tx.save(snow, out / "np_snow.jpg")
    ice = tx.crossfade_tile(tx.load(img("tex_np_ice"), 1024))
    tx.save(tx.tone(ice, 0.75, 0.12), out / "np_seaice.jpg")
    tx.save(tx.tone(tx.crossfade_tile(tx.load(img("tex_np_ice"), 512)), 1.05, 0.0) * np.array([0.78, 0.88, 0.98]), out / "np_glacier.jpg")
    tx.save(tx.tone(tx.crossfade_tile(tx.load(img("tex_np_ice"), 512)), 0.5, 0.42), out / "np_iceberg.jpg")
    tx.save(tx.mirror_tile(tx.load(img("tex_np_brick"), 512)), out / "np_brick.jpg")
    # Planks along v, the way the aisle runs, with blob alpha for the floor's fading decals.
    floor = np.rot90(tx.mirror_tile(tx.load(img("tex_np_floor"), 512))).copy()
    tx.save(np.dstack([floor, tx.blob_alpha(512, 512, 14)]), out / "np_floor.png")
    # The same planks without alpha for the hall's floor beside the roads.
    tx.save(floor, out / "np_hallfloor.jpg")
    tx.save(boards(), out / "np_ceiling.jpg")
    tx.save(trim(), out / "np_trim.jpg")
    tx.save(sign(post=False), out / "np_sign.jpg")
    tx.cutout(Image.fromarray(wreath().astype(np.uint8), "RGBA"), out / "np_wreath.png")
    tx.save(tx.vertical_tile(tx.load(img("tex_np_belt"), 512)), out / "np_belt.jpg")
    tx.save(tx.mirror_tile(tx.load(img("tex_np_wrap"), 512)), out / "np_wrap.jpg")
    packed = tx.vertical_tile(tx.load(img("al_snowroad"), 512))
    runway = runway_surface(packed)
    alpha = tx.blob_alpha(512, 512, 14)
    tx.save(np.dstack([runway, alpha]), out / "np_runway.png")
    tx.save(candy(), out / "np_candy.jpg")
    tx.save(window(), out / "np_window.jpg")
    tx.save(enamel(), out / "np_iron.jpg")
    tx.save(brass(), out / "np_brass.jpg")
    tx.save(glow(), out / "np_lampglow.jpg")
    tx.save(bulbs(), out / "np_bulbs.png")
    band = lit_pines(img("cut_np_pines"))
    image, aspect = tx.band_clumps(band)
    tx.cutout(image, out / "np_cut_litpines.png")
    print(f"band np_cut_litpines: clump aspect {aspect:.2f}")
    tx.skies(img("tex_np_sky"), out, "np_sky", ("snow",))
    tx.save(aurora(img("tex_np_sky_night")), out / "Sky" / "np_sky_night.png")
    tx.save(np.dstack([post_road(packed), tx.blob_alpha(512, 512, 14)]), out / "np_postroad.png")
    tx.save(sign(post=True), out / "np_post.jpg")
    tx.cutout(channel_arrows(), out / "np_channel.png")
    frost = cave_snow.polar(packed, tx.crossfade_tile(tx.load(img("tex_np_ice"), 512)))
    tx.save(np.dstack([frost, alpha]), out / "np_frostsnow.png")


def post_road(packed: np.ndarray) -> np.ndarray:
    """Airmail stripes and a winged star stamped into the packed snow."""
    h, w = packed.shape[:2]
    paint = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(paint)
    red, blue, gold = (196, 24, 53), (24, 67, 117), (251, 186, 36)
    for sign_x in (-1, 1):
        for i in range(-1, 12):
            x = w // 2 + sign_x * 205
            y = i * h // 12
            draw.polygon([(x, y), (x, y + 31), (x + 29 * sign_x, y + 47), (x + 29 * sign_x, y + 16)],
                         fill=red if i % 2 else blue)
        for k in range(3):
            x = w // 2 + sign_x * 48
            y = h // 2 + (k - 1) * 16
            tip = x + sign_x * (64 - k * 12)
            draw.polygon([(x, y), (tip, y - 10), (tip - sign_x * 7, y + 3), (x, y + 12)], fill=blue)
    for r, colour in ((50, blue), (43, gold)):
        draw.polygon([(w / 2 + np.sin(i * np.pi / 5) * r * (0.5 if i % 2 else 1),
                       h / 2 - np.cos(i * np.pi / 5) * r * (0.5 if i % 2 else 1)) for i in range(10)], fill=colour)
    ink = np.asarray(paint)
    opacity = (ink[:, :, 3] / 255 * RNG.uniform(0.52, 0.84, (h, w)))[:, :, None]
    return packed * (1 - opacity) + ink[:, :, :3] * opacity


def channel_arrows() -> Image.Image:
    """Warm amber for the coast and turquoise for the seaward route, both edged in midnight blue."""
    image = Image.new("RGBA", (512, 256))
    draw = ImageDraw.Draw(image)
    for x, colour in ((128, (255, 164, 24)), (384, (14, 215, 241))):
        for scale, fill in ((1.0, (16, 44, 80)), (0.83, (255, 251, 227)), (0.69, colour)):
            draw.polygon([(x + scale * u, 128 + scale * v) for u, v in
                          ((-112, -15), (0, -104), (112, -15), (112, 90), (0, 9), (-112, 90))], fill=fill)
    return image


def runway_surface(base: np.ndarray) -> np.ndarray:
    """Packed snow with red and white blocks painted along both edges and a dashed red centre line (u across the
    runway, v along it)."""
    a = base.copy()
    h, w, _ = a.shape
    u = (np.arange(w) + 0.5) / w
    v = (np.arange(h) + 0.5) / h
    blocks = (np.floor(v * 4) % 2 == 0)[:, None]
    for lo, hi in ((0.03, 0.08), (0.92, 0.97)):
        edge = np.clip(np.minimum(u - lo, hi - u) * w / 1.5, 0, 1)[None, :]
        colour = np.where(blocks[..., None], np.array([206, 36, 40], np.float32), np.array([244, 244, 240], np.float32))
        paint = (edge * (0.85 + 0.15 * RNG.random((h, w))))[..., None]
        a = a * (1 - paint) + colour * paint
    dash = (np.abs(u - 0.5) < 0.012)[None, :] & ((v * 2) % 1 < 0.55)[:, None]
    a[dash] = a[dash] * 0.2 + np.array([200, 40, 44]) * 0.8
    return a


def candy(size: int = 256, stripes: int = 3) -> np.ndarray:
    """Red and white diagonal stripes, tiling, with a thin pink edge between them and a soft sheen down the middle."""
    y, x = np.mgrid[0:size, 0:size] / size
    t = ((x + y) * stripes) % 1.0
    red = np.clip(np.minimum(t - 0.08, 0.46 - t) * size / 3.0, 0, 1)
    pink = np.clip(np.minimum(t - 0.0, 0.54 - t) * size / 3.0, 0, 1) - red
    a = np.full((size, size, 3), 246.0, np.float32)
    a = a * (1 - red[..., None]) + np.array([214, 28, 38], np.float32) * red[..., None]
    a = a * (1 - pink[..., None] * 0.6) + np.array([240, 120, 130], np.float32) * pink[..., None] * 0.6
    return a * (0.95 + 0.05 * RNG.random((size, size)))[..., None]


def boards(size: int = 512, count: int = 6) -> np.ndarray:
    """Painted ceiling boards along u, cream with a little grain, dark gaps between them."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32)
    a = np.zeros((size, size, 3), np.float32) + np.array([226, 214, 184], np.float32)
    grain = ndimage.gaussian_filter(RNG.random((size, size)), (0.8, 18), mode="wrap")
    a *= (0.9 + 0.6 * (grain - grain.mean()) * 4)[..., None]
    shade = 0.93 + 0.07 * np.sin(np.floor(y / (size / count)) * 2.3)
    a *= shade[..., None]
    gap = (y % (size / count)) < 4
    a[gap] = (92, 74, 56)
    return a


def trim(size: int = 64) -> np.ndarray:
    """Off-white painted wood for window frames, sills and cornices."""
    a = np.zeros((size, size, 3), np.float32) + np.array([240, 236, 226], np.float32)
    return a * (0.94 + 0.06 * ndimage.gaussian_filter(RNG.random((size, size)), (0.6, 6), mode="wrap"))[..., None]


def sign(*, post: bool) -> np.ndarray:
    """A letter in copperplate script and the elves' hand-lettered maker's mark."""
    w, h = 1024, 256
    paper, gold, green, red = "#fff6da", "#ffcb4d", "#0b7661", "#c41c24"
    im = Image.new("RGB", (w, h), green if post else red)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, w - 1, h - 1), outline=(232, 186, 70), width=18)
    d.rectangle((24, 24, w - 25, h - 25), outline=gold, width=4)
    if post:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/SnellRoundhand.ttc", 116, index=2)
        text = "Dear Santa,"
    else:
        font = ImageFont.truetype("/System/Library/Fonts/Noteworthy.ttc", 106, index=1)
        text = "Made by Elves"
    l, t, r, b = font.getbbox(text)
    xy = ((w-l-r)//2, (h-t-b)//2)
    d.text(xy, text, font=font, fill=paper, stroke_width=5, stroke_fill="#571329")
    for x in (100, w - 100):
        if post:
            d.rounded_rectangle((x-55, 92, x+55, 164), 6, paper, gold, 4)
            d.line([(x-50, 98), (x, 139), (x+50, 98)], green, 6)
            d.ellipse((x-13, 121, x+13, 147), red)
        else:
            for side in (-1, 1):
                cx = x + 17*side
                d.ellipse((cx-19, 71, cx+19, 111), outline=gold, width=9)
            d.rounded_rectangle((x-45, 99, x+45, 183), 6, green, paper, 4)
            d.rectangle((x-9, 94, x+9, 183), gold)
            d.rectangle((x-49, 108, x+49, 123), gold)
    for cx, cy in ((44, 44), (w - 44, 44), (44, h - 44), (w - 44, h - 44)):
        star = [(cx + r * np.sin(a), cy - r * np.cos(a)) for a, r in zip(np.linspace(0, 2 * np.pi, 11)[:-1], [14, 6] * 5)]
        d.polygon(star, fill=(250, 214, 90))
    return np.asarray(im, dtype=np.float32)


def wreath(size: int = 512) -> np.ndarray:
    """A Christmas wreath, cut out: a ring of dark green fir with lighter needles, red berries and a red bow at the
    bottom."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float32) / size - 0.5
    r = np.hypot(x, y)
    a = np.arctan2(y, x)
    edge = 0.025 * np.sin(a * 37) + 0.015 * np.sin(a * 91 + 1.0)
    ring = (r > 0.25 + edge) & (r < 0.45 - edge)
    out = np.zeros((size, size, 4), np.float32)
    needles = ndimage.gaussian_filter(RNG.random((size, size)), 1.2)
    green = np.array([30, 96, 44], np.float32)[None, None] * (0.7 + 1.4 * (needles - needles.mean()) * 8 + 0.3)[..., None]
    out[ring, :3] = np.clip(green[ring], 0, 255)
    out[ring, 3] = 255
    for k in range(26):
        ang = RNG.uniform(0, 2 * np.pi)
        rad = RNG.uniform(0.29, 0.41)
        bx, by = np.cos(ang) * rad, np.sin(ang) * rad
        berry = np.hypot(x - bx, y - by) < 0.018
        out[berry] = (214, 24, 32, 255)
    bow = ((np.abs(x) < 0.16) & (np.abs(y - 0.4) < 0.07) & (np.abs(y - 0.4) > np.abs(x) * 0.4 - 0.01)) | (
        (np.abs(x) < 0.05) & (y > 0.36) & (y < 0.6) & (np.abs(x) < 0.03 + (y - 0.36) * 0.2))
    out[bow] = (222, 30, 40, 255)
    return out


def window(size: int = 256) -> np.ndarray:
    """A lit window of 2 by 3 warm panes in a dark green frame, brighter at the bottom where the lamps stand."""
    y, x = np.mgrid[0:size, 0:size] / size
    a = np.zeros((size, size, 3), np.float32) + np.array([255, 196, 96], np.float32)
    a *= (0.8 + 0.25 * y)[..., None]
    a *= (0.92 + 0.08 * ndimage.gaussian_filter(RNG.random((size, size)), 6))[..., None]
    frame = (x < 0.07) | (x > 0.93) | (y < 0.07) | (y > 0.93) | (np.abs(x - 0.5) < 0.03) | (np.abs(y - 1 / 3) < 0.025) | (np.abs(y - 2 / 3) < 0.025)
    a[frame] = (34, 70, 44)
    return a


def enamel(size: int = 256) -> np.ndarray:
    """Dark green enamelled iron with rivet rows and a few scratches."""
    a = np.zeros((size, size, 3), np.float32) + np.array([46, 84, 62], np.float32)
    a *= (0.9 + 0.12 * ndimage.gaussian_filter(RNG.random((size, size)), 8, mode="wrap"))[..., None]
    y, x = np.mgrid[0:size, 0:size]
    rivets = ((np.hypot((x % 32) - 16, (y % 128) - 8) < 3.0) | (np.hypot((x % 32) - 16, (y % 128) - 120) < 3.0))
    a[rivets] = (120, 150, 128)
    scratches = ndimage.gaussian_filter(RNG.random((size, size)), (0.6, 12), mode="wrap") > 0.515
    a[scratches] = a[scratches] * 0.6 + np.array([150, 160, 150]) * 0.4
    return a


def brass(size: int = 256) -> np.ndarray:
    """Polished brass with soft streaks."""
    a = np.zeros((size, size, 3), np.float32) + np.array([214, 168, 64], np.float32)
    streak = ndimage.gaussian_filter(RNG.random((size, size)), (1.0, 20), mode="wrap")
    return a * (0.82 + 0.5 * (streak - streak.mean()) * 6 + 0.12)[..., None]


def glow(size: int = 64) -> np.ndarray:
    """The glowing glass of a lamp, warm white, brightest in the middle."""
    y, x = np.mgrid[0:size, 0:size] / size
    r = np.hypot(x - 0.5, y - 0.5)
    return np.array([255, 236, 190], np.float32) * (0.85 + 0.15 * (1 - np.clip(r * 2, 0, 1)))[..., None]


def bulbs(w: int = 256, h: int = 64) -> np.ndarray:
    """4 Christmas light bulbs side by side (red, green, blue, gold), each hanging from a short socket, cut out."""
    out = np.zeros((h, w, 4), np.float32)
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    for k, colour in enumerate(((255, 60, 50), (70, 230, 90), (80, 140, 255), (255, 200, 60))):
        cx = (k + 0.5) * w / 4
        bulb = ((x - cx) / (w / 8 * 0.55)) ** 2 + ((y - h * 0.42) / (h * 0.36)) ** 2 < 1.0
        socket = (np.abs(x - cx) < w / 8 * 0.25) & (y > h * 0.74)
        shade = 1.0 - 0.4 * np.clip(np.hypot(x - cx + 4, y - h * 0.32) / (h * 0.4), 0, 1)
        out[bulb, :3] = np.array(colour, np.float32) * shade[bulb, None] + 40
        out[bulb, 3] = 255
        out[socket] = (40, 70, 44, 255)
    return np.clip(out, 0, 255)


def lit_pines(path: Path) -> np.ndarray:
    """The band of lit pines as RGBA. Its background removal took most of the snow on the trees for background, so the
    colours come back from it laid over white and the alpha from the trees' outline."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGBA"), dtype=np.float32)
    alpha = a[..., 3:] / 255
    rgb = a[..., :3] * alpha + 248 * (1 - alpha)
    # Dark snow shadows lifted a little towards a cool white, the warm lights kept.
    rgb = rgb * 0.92 + np.array([10, 16, 24], np.float32)
    shape = ndimage.binary_closing(a[..., 3] > 5, iterations=4)
    shape = ndimage.binary_fill_holes(ndimage.binary_opening(shape, iterations=1))
    mask = ndimage.gaussian_filter(shape.astype(np.float32), 0.8) * 255
    ys, xs = np.nonzero(mask > 24)
    out = np.dstack([rgb, mask])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return out


def aurora(src: Path) -> np.ndarray:
    """The night sky: the painted northern lights at twice the day sky's size, wrapping round the dome, with faint
    single stars where the sky is dark."""
    a = tx.sky(src)
    h, w = a.shape[0] * 2, a.shape[1] * 2
    a = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), dtype=np.float32)
    dark = a.max(-1) < 70
    stars = (RNG.random((h, w)) > 0.9994) & dark & (np.arange(h)[:, None] < h * 0.6)
    shine = 0.3 + 0.7 * RNG.random(int(stars.sum())) ** 4
    a[stars] = a[stars] * (1 - shine[:, None]) + np.array([235, 240, 255], np.float32) * shine[:, None]
    return a
