# myoo-ignore: comments-in-file-header
"""Image helpers for process_textures.py: tiling, alpha masks for cut-outs and surface fades, skies and the small
procedural textures."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

RNG = np.random.default_rng(7)
JPEG_QUALITY = 88


def load(path: Path, size: int) -> np.ndarray:
    with Image.open(path) as im:
        return np.asarray(im.convert("RGB").resize((size, size), Image.LANCZOS), dtype=np.float32)


def save(a: np.ndarray, path: Path) -> None:
    """Writes a texture: JPEG for 3 channels (smaller loose files), PNG for 4 or for paths ending in .png."""
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".jpg":
        img.save(path, quality=JPEG_QUALITY, optimize=True)
    else:
        img.save(path, optimize=True)
    print("wrote", path.name, a.shape[1], "x", a.shape[0])


def cutout(im: Image.Image, path: Path) -> None:
    """Writes a cut-out as a palette PNG with alpha (a quarter of the RGBA size; the alpha test hides the banding)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    im.convert("RGBA").quantize(256, method=Image.Quantize.FASTOCTREE).save(path, optimize=True)
    print("wrote", path.name, im.width, "x", im.height)


def seven_segment(draw: ImageDraw.ImageDraw, centre: tuple[int, int], value: str, height: int,
                  lit: str, unlit: str) -> None:
    """Paint a bank of bevelled LED digits, with narrow cells for the clock colon and digit grouping."""
    segments = ("abcdef", "bc", "abdeg", "abcdg", "bcfg", "acdfg", "acdefg", "abc", "abcdefg", "abcdfg")
    step = height * .71
    x = centre[0] - step * sum(.42 if c in " :" else 1 for c in value) / 2
    y = centre[1]
    # The six outer segments run clockwise from the top. The seventh crosses the middle.
    for char in value:
        if char in " :":
            if char == ":":
                for cy in (y - height * .16, y + height * .16):
                    draw.circle((x + step * .21, cy), height * .063, lit)
            x += step * .42
            continue
        for key, u, v, vertical in (("a", 0, -.44, False), ("b", .22, -.22, True), ("c", .22, .22, True),
                                    ("d", 0, .44, False), ("e", -.22, .22, True), ("f", -.22, -.22, True),
                                    ("g", 0, 0, False)):
            cx, cy = x + step / 2 + u * height, y + v * height
            pts = [(cx + height * (b if vertical else a), cy + height * (a if vertical else b))
                   for a, b in ((-.205, 0), (-.145, -.06), (.145, -.06), (.205, 0), (.145, .06), (-.145, .06))]
            draw.polygon(pts, lit if key in segments[int(char)] else unlit)
        x += step


def smooth(t: np.ndarray) -> np.ndarray:
    return t * t * (3 - 2 * t)


def ramp(n: int, border: float) -> np.ndarray:
    """0 at both ends of n samples, 1 from `border` (fraction of n) inwards."""
    t = np.minimum(np.arange(n), np.arange(n)[::-1]) / (n * border)
    return np.clip(t, 0, 1)


def crossfade_tile(a: np.ndarray, border: float = 0.25) -> np.ndarray:
    """Tileable texture: the original in the middle, a half-offset copy (whose edges wrap) towards the edges."""
    h, w, _ = a.shape
    shifted = np.roll(a, (h // 2, w // 2), axis=(0, 1))
    m = smooth(np.outer(ramp(h, border), ramp(w, border)))[..., None]
    return a * m + shifted * (1 - m)


def mirror_tile(a: np.ndarray) -> np.ndarray:
    """Tileable patterned texture: 2x2 mirrored copies scaled back to the size."""
    top = np.concatenate([a, a[:, ::-1]], axis=1)
    big = np.concatenate([top, top[::-1]], axis=0)
    h, w, _ = a.shape
    return np.asarray(Image.fromarray(big.astype(np.uint8)).resize((w, h), Image.LANCZOS), dtype=np.float32)


def road(asphalt: np.ndarray) -> np.ndarray:
    """Asphalt with painted white edge lines (u across the road, v along it)."""
    a = asphalt.copy()
    h, w, _ = a.shape
    u = (np.arange(w) + 0.5) / w
    for lo, hi in ((0.035, 0.07), (0.93, 0.965)):
        edge = np.clip(np.minimum(u - lo, hi - u) * w / 1.5, 0, 1)
        paint = (edge[None, :] * (0.82 + 0.18 * RNG.random((h, w))))[..., None]
        a = a * (1 - paint) + np.array([236, 236, 228], np.float32) * paint
    return a


def blob_alpha(h: int, w: int, blob_px: float) -> np.ndarray:
    """Tileable blobs as alpha from 0.5 to 1, evenly spread, so a vertex alpha ramp from 1 to 0.5 thins them out."""
    f = np.fft.fft2(RNG.random((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij")
    noise = np.real(np.fft.ifft2(f * np.exp(-(kx ** 2 + ky ** 2) * (np.pi * blob_px) ** 2)))
    rank = noise.ravel().argsort().argsort().reshape(h, w) / (h * w)
    return (0.5 + 0.5 * rank) * 255


def stone_alpha(rgb: np.ndarray) -> np.ndarray:
    """Alpha per cobble: a random value from 0.55 to 1 per stone, 0.5 in the joints, so a fade drops whole stones."""
    lum = ndimage.gaussian_filter(rgb.mean(-1), 1.2, mode="wrap")
    joints = lum < np.percentile(lum, 26)
    h, w = joints.shape
    labels, n = ndimage.label(np.tile(~joints, (3, 3)))
    centres = np.array(ndimage.center_of_mass(np.ones_like(labels), labels, range(1, n + 1)))
    # Copies of a stone across the tile edge share their centre modulo the tile, so they get the same value.
    cy, cx = np.round(centres[:, 0]).astype(int) % h, np.round(centres[:, 1]).astype(int) % w
    value = np.concatenate([[0.0], (np.sin(cy * 12.9898 + cx * 78.233) * 43758.5453) % 1.0])
    centre = labels[h:2 * h, w:2 * w]
    return np.where(joints, 0.5, 0.55 + 0.45 * value[centre]) * 255


def hue_shift(a: np.ndarray, target: float | None, brighten: bool = False) -> np.ndarray:
    """Recolour the red blossoms to `target` hue (0-1), leaving the green leaves."""
    if target is None:
        return a
    hsv = np.asarray(Image.fromarray(a.astype(np.uint8)).convert("HSV"), dtype=np.float32)
    hue = hsv[..., 0] / 255.0
    red = ((hue < 0.08) | (hue > 0.9)) & (hsv[..., 1] > 90)
    hsv[..., 0] = np.where(red, target * 255.0, hsv[..., 0])
    if brighten:
        hsv[..., 2] = np.where(red, np.minimum(hsv[..., 2] * 1.25 + 20, 255), hsv[..., 2])
    return np.asarray(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB"), dtype=np.float32)


def alpha_crop(path: Path) -> np.ndarray:
    """RGBA pixels of a background-removed image cropped to its opaque part."""
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGBA"), dtype=np.float32)
    ys, xs = np.nonzero(a[..., 3] > 24)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def strip_tile(a: np.ndarray, overlap: float = 0.14) -> np.ndarray:
    """Horizontally tileable strip: the tail is blended over the head, keeping the more opaque of the two."""
    h, w, _ = a.shape
    ov = int(w * overlap)
    out = a[:, :w - ov].copy()
    head, tail = a[:, :ov], a[:, w - ov:]
    t = (np.arange(ov) / (ov - 1))[None, :, None]
    out[:, :ov, :3] = tail[..., :3] * (1 - t) + head[..., :3] * t
    out[:, :ov, 3:] = np.maximum(tail[..., 3:] * (1 - t), head[..., 3:] * t) * 1.15
    return np.clip(out, 0, 255)


def fit(a: np.ndarray, w: int, h: int, pad: bool = False) -> Image.Image:
    """RGBA image of w x h; with pad the cut-out keeps its aspect, standing on the bottom edge."""
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    if not pad:
        return im.resize((w, h), Image.LANCZOS)
    im.thumbnail((w, h), Image.LANCZOS)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.paste(im, ((w - im.width) // 2, h - im.height))
    return canvas


def band_clumps(a: np.ndarray, width: int = 2048) -> tuple[Image.Image, float]:
    """Packs a band of trees into 3 groups side by side, each cut where the band is thinnest and standing on the
    bottom edge of its third with clear space around it. Returns the image and the width/height of one third."""
    cover = ndimage.uniform_filter1d((a[..., 3] > 40).mean(0), 9)
    w = a.shape[1]

    def gap(lo: float, hi: float) -> int:
        i0, i1 = int(w * lo), int(w * hi)
        return i0 + int(np.argmin(cover[i0:i1]))

    cuts = [gap(0.0, 0.05), gap(0.25, 0.42), gap(0.58, 0.75), gap(0.95, 1.0) + 1]
    segments = [a[:, cuts[k]:cuts[k + 1]] for k in range(3)]
    slot = width // 3
    aspect = float(np.mean([s.shape[1] / s.shape[0] for s in segments]))
    height = int(round(slot / aspect / 16) * 16)
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for k, seg in enumerate(segments):
        im = Image.fromarray(seg.astype(np.uint8), "RGBA")
        im.thumbnail((slot - 12, height), Image.LANCZOS)
        canvas.paste(im, (k * slot + (slot - im.width) // 2, height - im.height))
    return canvas, slot / height


def sky(src: Path) -> np.ndarray:
    """Sky band 1024x512 (zenith at the top), cross-faded at the left/right edges so it wraps around the dome."""
    with Image.open(src) as im:
        a = np.asarray(im.convert("RGB").resize((1024, 512), Image.LANCZOS), dtype=np.float32)
    w = a.shape[1]
    rolled = np.roll(a, w // 2, axis=1)
    t = smooth(np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w // 6), 0, 1))[None, :, None]
    return a * t + rolled * (1 - t)


def cloudiness(day: np.ndarray) -> np.ndarray:
    """0 for clear sky, 1 for white cloud, from how far a texel is from the sky's blue."""
    r, g, b = day[..., 0], day[..., 1], day[..., 2]
    return np.clip((np.minimum(r, g) - 0.55 * b) / (0.45 * 255), 0, 1)[..., None]


def night_sky(day: np.ndarray) -> np.ndarray:
    """Night version of the day sky, at twice the day's size so the stars stay fine points on the dome: a navy
    gradient, the clouds as dim blue-grey shapes and stars above them. Most stars are faint single texels, a few are
    brighter, none are blurred, so the dome's filtering keeps each to a small soft point."""
    h, w = day.shape[0] * 2, day.shape[1] * 2
    day = np.asarray(Image.fromarray(np.clip(day, 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), dtype=np.float32)
    v = np.linspace(0, 1, h)[:, None, None]
    base = np.array([10, 14, 34], np.float32) * (1 - v) + np.array([42, 52, 86], np.float32) * v
    c = cloudiness(day)
    a = base * (1 - c) + np.array([58, 66, 98], np.float32) * c
    stars = (RNG.random((h, w)) > 0.9993) & (np.arange(h)[:, None] < h * 0.45) & (c[..., 0] < 0.2)
    glow = 0.25 + 0.75 * RNG.random(int(stars.sum())) ** 4
    a[stars] = a[stars] * (1 - glow[:, None]) + np.array([235, 238, 255], np.float32) * glow[:, None]
    return a


def rain_sky(day: np.ndarray, light: float) -> np.ndarray:
    """Overcast version with dark grey clouds on a pale grey sky, darker towards the zenith, with faint rain streaks."""
    h, w, _ = day.shape
    v = np.linspace(0, 1, h)[:, None, None]
    base = np.array([168, 172, 178], np.float32) * (1 - v) + np.array([118, 122, 130], np.float32) * v
    c = cloudiness(day)
    a = (base * (1 - c) + np.array([92, 96, 104], np.float32) * c) * light
    streaks = np.asarray(Image.fromarray((RNG.random((h // 4, w)) * 255).astype(np.uint8)).resize((w, h), Image.BILINEAR),
                         dtype=np.float32)[..., None]
    return a * (0.93 + 0.07 * streaks / 255)


def snow_sky(day: np.ndarray, light: float) -> np.ndarray:
    """Snowy overcast: the clouds as soft white shapes on a pale blue-grey sky. The falling snow is the race's snowfall,
    painted flakes would stand still on the dome as big white dots."""
    h, w, _ = day.shape
    v = np.linspace(0, 1, h)[:, None, None]
    base = np.array([214, 220, 230], np.float32) * (1 - v) + np.array([186, 194, 208], np.float32) * v
    c = cloudiness(day)
    return (base * (1 - c) + np.array([232, 234, 240], np.float32) * c) * light


def sandstorm_sky(day: np.ndarray, light: float) -> np.ndarray:
    """Sandstorm: an ochre haze where the clouds show only as lighter swirls, streaked by blowing dust."""
    h, w, _ = day.shape
    v = np.linspace(0, 1, h)[:, None, None]
    base = np.array([204, 160, 104], np.float32) * (1 - v) + np.array([170, 122, 74], np.float32) * v
    c = cloudiness(day) * 0.5
    a = (base * (1 - c) + np.array([222, 186, 132], np.float32) * c) * light
    streaks = np.asarray(Image.fromarray((RNG.random((h // 2, w // 16)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC),
                         dtype=np.float32)[..., None]
    return a * (0.9 + 0.2 * streaks / 255)


def skies(src: Path, folder: Path, name: str, weathers: tuple = ("rain",)) -> None:
    """The day sky, its night variant and those of the track's weathers (rain, snow, sandstorm), where
    CoreVariantSetup looks for them (Textures/Sky)."""
    day = sky(src)
    save(day, folder / f"{name}.jpg")
    save(night_sky(day), folder / "Sky" / f"{name}_night.png")
    looks = {"rain": (rain_sky, (1, 1, 1)), "snow": (snow_sky, (0.8, 0.85, 1.1)), "sandstorm": (sandstorm_sky, (1, 1, 1))}
    for kind in weathers:
        make, night = looks[kind]
        save(make(day, 1.0), folder / "Sky" / f"{name}_{kind}_day.png")
        save(make(day, 0.32) * np.array(night), folder / "Sky" / f"{name}_{kind}_night.png")


def holo_block(w: int = 512, h: int = 256) -> np.ndarray:
    """Holographic road-closed sign (RGBA): a translucent red panel with a glowing frame, a band of red and white
    diagonal stripes and a no-entry disc in the middle, with faint scan lines."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rgb = np.zeros((h, w, 3), np.float32) + (235, 60, 40)
    alpha = np.full((h, w), 0.38, np.float32)
    band = (y > h * 0.3) & (y < h * 0.7)
    white = band & (((x + y) // 36) % 2 == 0)
    rgb[band] = (225, 35, 30)
    rgb[white] = (250, 248, 240)
    alpha[band] = 0.82
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    frame = np.clip(1.0 - (edge - 6.0) / 10.0, 0, 1)
    rgb = rgb * (1 - frame[..., None]) + np.array([255, 170, 80], np.float32) * frame[..., None]
    alpha = np.maximum(alpha, frame * 0.95)
    r = np.hypot(x - w / 2, y - h / 2)
    disc = np.clip(1.0 - (r - h * 0.34) / 3.0, 0, 1)
    ring = disc * np.clip((r - h * 0.27) / 3.0, 0, 1)
    bar = disc * (np.abs(y - h / 2) < h * 0.07) * (np.abs(x - w / 2) < h * 0.22)
    rgb = rgb * (1 - disc[..., None]) + np.array([210, 20, 20], np.float32) * disc[..., None]
    rgb = rgb * (1 - ring[..., None]) + np.array([255, 245, 235], np.float32) * ring[..., None]
    rgb = rgb * (1 - bar[..., None]) + np.array([255, 255, 255], np.float32) * bar[..., None]
    alpha = np.maximum(alpha, disc * 0.95)
    alpha *= np.where(y.astype(int) % 4 == 0, 0.7, 1.0)
    return np.dstack([rgb, alpha * 255])


def curb() -> np.ndarray:
    """Red and white kerb blocks along v."""
    a = np.zeros((256, 64, 3), np.float32)
    for i in range(4):
        a[i * 64:(i + 1) * 64] = (205, 30, 30) if i % 2 == 0 else (240, 240, 235)
    a *= (0.9 + 0.1 * RNG.random(a.shape[:2]))[..., None]
    a[:, :4] *= 0.75
    return a


def checker(cells_u: int = 8, cells_v: int = 2, px: int = 32) -> np.ndarray:
    a = np.zeros((cells_v * px, cells_u * px, 3), np.float32)
    for j in range(cells_v):
        for i in range(cells_u):
            a[j * px:(j + 1) * px, i * px:(i + 1) * px] = 245 if (i + j) % 2 == 0 else 20
    return a


def wood(size: int = 256) -> np.ndarray:
    """Painted brown planks along u (fences, sails, start gantry)."""
    v = np.arange(size)[:, None]
    grain = np.sin(v * 0.35 + 6 * np.sin(np.arange(size)[None, :] * 0.02)) * 10
    blobs = Image.fromarray((RNG.random((size // 8, size // 8)) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC)
    noise = np.asarray(blobs, dtype=np.float32) / 255 * 30 - 15
    a = np.array([128, 82, 46], np.float32) + (grain + noise)[..., None]
    a[np.repeat(v % 64 < 3, size, axis=1)] *= 0.6
    return a


def rail(size: int = 256) -> np.ndarray:
    """Galvanised guard rail along u: grey metal with two pressed ridges and a little rust."""
    v = np.linspace(0, 1, size)[:, None]
    ridges = 1.0 - 0.18 * (np.abs(np.sin(v * np.pi * 2)) ** 3)
    a = np.array([176, 182, 186], np.float32) * ridges[..., None] * (0.94 + 0.06 * RNG.random((size, size)))[..., None]
    rust = ndimage.gaussian_filter(RNG.random((size, size)), 6, mode="wrap") > 0.53
    a[rust] = a[rust] * 0.7 + np.array([150, 90, 50]) * 0.3
    return a


def rope(size: int = 128) -> np.ndarray:
    """Twisted hemp rope along u."""
    u = np.arange(size)[None, :]
    v = np.arange(size // 4)[:, None]
    twist = 0.85 + 0.15 * np.sin((u + v * 2.0) * 0.4)
    return np.array([196, 170, 120], np.float32) * twist[..., None]


def sail(size: int = 256) -> np.ndarray:
    """Windmill sail: weathered white canvas inside a wooden lattice."""
    a = np.zeros((size, size // 2, 3), np.float32)
    a[:, :] = (236, 230, 214)
    a *= (0.92 + 0.08 * RNG.random(a.shape[:2]))[..., None]
    w = a.shape[1]
    bars = np.zeros(a.shape[:2], bool)
    bars[:, :6] = True
    bars[:, w - 6:] = True
    bars[np.arange(size) % 32 < 4, :] = True
    a[bars] = (110, 70, 40)
    return a


def vertical_tile(a: np.ndarray, border: float = 0.2) -> np.ndarray:
    """Tileable along v only: blends a copy shifted by half the height in towards the top and bottom edges, so a
    texture laid across a road keeps its ruts and edges where they are."""
    h = a.shape[0]
    shifted = np.roll(a, h // 2, axis=0)
    m = smooth(ramp(h, border))[:, None, None]
    return a * m + shifted * (1 - m)


def waterfall(a: np.ndarray) -> Image.Image:
    """Falling water with ragged sides: alpha cut in from both edges along u by a noisy margin, tiling along v."""
    h, w, _ = a.shape
    v = np.arange(h)
    margin = 0.07 + 0.05 * np.sin(v / h * 2 * np.pi * 3) + 0.03 * np.sin(v / h * 2 * np.pi * 11 + 1.0)
    u = (np.arange(w) + 0.5) / w
    inside = (u[None, :] > margin[:, None]) & (u[None, :] < 1 - margin[:, None])
    return Image.fromarray(np.dstack([np.clip(a, 0, 255), inside * 255]).astype(np.uint8), "RGBA")


def tone(a: np.ndarray, saturation: float, lift: float) -> np.ndarray:
    """Scales the saturation around the grey value and lifts the brightness towards white by the fraction lift."""
    grey = a.mean(-1, keepdims=True)
    out = grey + (a - grey) * saturation
    return out + (255 - out) * lift
