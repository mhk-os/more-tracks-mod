# myoo-ignore: comments-in-file-header
"""Paint the birthday cake, floury shortcut and glazed sugar tiles of Cakelandia."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import texlib as tx

BLENDS = ("ck_cream", "ck_crumb")
FONT = Path("/System/Library/Fonts/Supplemental/SignPainter.ttc")


def title(ginger: Image.Image, kart: Image.Image) -> np.ndarray:
    """A bakery advert in piped icing, framed by sugar pearls and two of the cake toppers."""
    im = Image.new("RGB", (1536, 384), "#75143c")
    draw = ImageDraw.Draw(im)
    draw.rounded_rectangle((14, 14, 1522, 370), 84, "#ff5971", "#fff4bf", 17)
    draw.rounded_rectangle((36, 36, 1500, 348), 66, "#ea2762", "#ff9b92", 5)
    for i, x in enumerate(range(98, 1472, 56)):
        for y in (58, 323):
            draw.ellipse((x - 10, y - 10, x + 10, y + 10), ("#ffee81", "#69f4dd", "#ffeef0")[i % 3])
    for x, topper in ((187, ginger), (1349, kart)):
        icon = topper.resize((226, 226), Image.Resampling.LANCZOS)
        im.paste(icon, (x - 113, 78), icon)
    font = ImageFont.truetype(FONT, 223, index=1)
    for y, col, stroke, width in ((187, "#981448", "#981448", 14), (176, "#ffe05c", "#9b1740", 10),
                                  (169, "#fff5cd", "#ffb341", 4)):
        draw.text((768, y), "Fresh Daily!", col, font, anchor="mm", stroke_width=width, stroke_fill=stroke)
    return np.asarray(im.resize((1024, 256), Image.Resampling.LANCZOS))


def taffy() -> np.ndarray:
    """Pastel boiled sweets, staggered like pavers, with a sugar shine on the rounded rim."""
    palette = np.array([(242, 95, 137), (255, 195, 91), (126, 223, 201), (192, 133, 216),
                        (248, 135, 117), (249, 225, 148), (154, 191, 244), (252, 166, 205)])
    y, x = np.indices((512, 512))
    x += 32 * (y // 64 % 2)
    u, v = (x % 64 - 31.5) / 32, (y % 64 - 31.5) / 32
    r = (u ** 6 + v ** 6) ** (1 / 6)
    base = palette[(x // 64 * 3 + y // 64 * 5) % 8]
    glaze = 0.97 - np.maximum(0, r - 0.77) * (1.35 + v * 0.9)
    shine = np.exp(-((r - 0.83) / 0.07) ** 2) * np.maximum(0, -u - v)
    return np.where((r < 0.97)[..., None], base * glaze[..., None] + shine[..., None] * 67, (150, 72, 81))


def swirl() -> np.ndarray:
    """Two interleaved ribbons of sugar, grey in the valleys to take each lollipop's tint."""
    y, x = np.indices((256, 256)) / 128 - 1
    r = np.hypot(x, y)
    angle = 2 * np.arctan2(y, x) + 10 * r
    grooves = np.sin(angle)
    value = 0.79 + 0.19 * abs(grooves) - 0.11 * r + 0.12 * np.cos(angle * 2 - 1)
    return np.where(grooves[..., None] > 0, (255, 253, 213), (213, 106, 151)) * value[..., None]


def flour(rng: np.random.Generator) -> np.ndarray:
    """Kneading board under a veil of powdered sugar, heavier near the board ends."""
    wood = tx.wood(512)
    sugar = ndimage.gaussian_filter(rng.normal(size=(512, 512)), (9, 21), mode="wrap")
    u = np.linspace(-1, 1, 512)
    alpha = np.clip(0.3 + sugar * 12 + u ** 6 * 0.45 + rng.normal(0, 0.07, sugar.shape), 0, 1)
    return wood + (np.array([255, 245, 219]) - wood) * alpha[..., None]


def make(img, bands: Path, out: Path) -> None:
    rng = np.random.default_rng(312)
    tiles = {key: tx.crossfade_tile(tx.load(img(f"tex_ck_{key}"), 512), 0.14)
             for key in ("sponge", "frost", "biscuit", "cocoa")}
    # The diamond grid meets at the mirrored edges. For the peppermint sticks the stripe itself
    # must continue around the cylinder, so repeat one painted red and white pair on a slant.
    tiles["wafer"] = tx.mirror_tile(tx.load(img("tex_ck_wafer"), 512))
    candy = tx.load(img("tex_ck_candy"), 512)
    y, x = np.indices((512, 512))
    ribbon = candy[256, :, 1] < 100
    starts = np.flatnonzero(ribbon[1:] & ~ribbon[:-1]) + 1
    a, b = starts[1:3]
    t = (x - y) * 4 / 512 % 1
    stripe = candy[256, (a + t * (b - a)).astype(int)]
    tx.save(stripe * (0.89 + 0.11 * candy.mean(2)[..., None] / 255), out / "ck_stripe.jpg")
    tx.save(tiles.pop("cocoa"), out / "ck_cocoa.jpg")
    tx.save(tiles["sponge"], out / "ck_crumb.jpg")
    light = (tiles["frost"].mean(2, keepdims=True) - 180) * 0.38
    tx.save(light + (248, 217, 171), out / "ck_cream.jpg")
    tx.save(0.18 * light + (250, 250, 250), out / "ck_sugar.jpg")
    tx.save(swirl(), out / "ck_swirl.jpg")
    tiles.update(taffy=taffy(), flour=flour(rng))
    for name, tile in tiles.items():
        tx.save(np.dstack((tile, tx.blob_alpha(512, 512, 18))), out / f"ck_{name}.png")
    toppers = {name: tx.fit(tx.alpha_crop(img(f"tex_ck_{name}")), 512, 512, pad=True)
               for name in ("pop", "sweet", "ginger")}
    for name, topper in toppers.items():
        tx.cutout(topper, out / f"ck_cut_{name}.png")
    tx.save(title(toppers["ginger"], toppers["pop"]), out / "ck_title.jpg")
    tx.skies(img("tex_ck_sky"), out, "ck_sky", ("rain",))
