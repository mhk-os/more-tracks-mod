# myoo-ignore: comments-in-file-header
"""Textures of To Moon and Back: the city's glossy roads with neon edge lines, the paving, towers and walls, the Moon's
regolith, rock and road, the sky above the lunar plain, the portal frame and its swirling
film, neon, hologram signs, shop fronts, glass and steel, the skyline cut-out and the city sky.

    python3 Source/textures/process_textures.py <mod project root> moon_and_back
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import texlib as tx

BLENDS = ("mb_regolith",)
EARTH_U = 0.75  # where the Earth stands across the space panorama
EARTH = (0.1665, 0.459, 0.2015)  # the Earth's centre in the source image (fractions of width and height), its radius in heights
# The panorama spans 360 degrees round and 90 up, so at the Earth's height (about 48 degrees) a texel covers 0.75 times
# as much sky across as up. The Earth is narrowed to that much of its height to look round on the dome.
RNG = np.random.default_rng(2026)
CYAN, PINK, AMBER = np.array([70, 235, 255], np.float32), np.array([255, 80, 200], np.float32), np.array([255, 200, 90], np.float32)


def make(img, bands, out: Path) -> None:
    city_road(img, out)
    moon(img, out)
    city(img, out)
    space(img, out)
    glow(out)
    tx.skies(img("tex_mb_sky"), out, "mb_sky", ("rain",))


def _lines(a: np.ndarray, colour: np.ndarray, spans, glow_px: float) -> np.ndarray:
    """Glowing lines along v at the u spans (fractions of the width), with a soft halo round each."""
    w = a.shape[1]
    u = (np.arange(w) + 0.5) / w
    out = a.copy()
    for lo, hi in spans:
        inside = np.clip(np.minimum(u - lo, hi - u) * w / 1.5, 0, 1)
        halo = np.exp(-np.maximum(np.maximum(lo - u, u - hi), 0) * w / glow_px)
        out = out + (colour - out) * (0.45 * halo)[None, :, None]
        out = out * (1 - inside[None, :, None]) + (colour * 0.4 + 255 * 0.6) * inside[None, :, None]
    return out


def _dashes(a: np.ndarray, colour: np.ndarray, centre: float, width: float, period: int) -> np.ndarray:
    h, w, _ = a.shape
    u = (np.arange(w) + 0.5) / w
    across = np.clip((width / 2 - np.abs(u - centre)) * w / 1.5, 0, 1)
    along = ((np.arange(h) % period) < period * 0.55).astype(np.float32)
    m = (along[:, None] * across[None, :])[..., None]
    return a * (1 - m) + colour * m


def city_road(img, out: Path) -> None:
    """The boulevard's dark glossy road with cyan neon edges and white dashes, the skyway's paler deck road with pink
    edges, the arcade's dark tiles and the park's pale paving."""
    base = tx.crossfade_tile(tx.load(img("tex_mb_road"), 512))
    road = _dashes(_lines(base, CYAN, ((0.03, 0.055), (0.945, 0.97)), 10.0), np.array([235, 240, 245], np.float32), 0.5, 0.025, 128)
    tx.save(np.dstack([road, tx.blob_alpha(512, 512, 22)]), out / "mb_road.png")
    sky = tx.tone(base, 0.8, 0.22)
    sky = _dashes(_lines(sky, PINK, ((0.03, 0.055), (0.945, 0.97)), 10.0), np.array([245, 240, 250], np.float32), 0.5, 0.025, 128)
    tx.save(sky, out / "mb_deckroad.jpg")
    plaza = tx.crossfade_tile(tx.load(img("tex_mb_plaza"), 512))
    arcade = plaza * np.array([0.32, 0.26, 0.42], np.float32) + np.array([14, 8, 26], np.float32)
    shine = ndimage.gaussian_filter(RNG.random((512, 512)), 24, mode="wrap")
    shine = (shine - shine.min()) / np.ptp(shine)
    arcade = arcade + (PINK * 0.3) * (shine ** 3)[..., None] + (CYAN * 0.2) * ((1 - shine) ** 4)[..., None]
    tx.save(np.dstack([arcade, tx.blob_alpha(512, 512, 18)]), out / "mb_arcadefloor.png")
    park = tx.tone(plaza * np.array([1.0, 0.97, 0.9], np.float32), 0.7, 0.05)
    tx.save(np.dstack([park, tx.blob_alpha(512, 512, 18)]), out / "mb_parkpath.png")


def moon(img, out: Path) -> None:
    """Regolith (the ground and, smoothed and lighter, the road across), moon rock, the landing pad's panels and the
    hazard stripes round the launch pads."""
    regolith = tx.crossfade_tile(tx.load(img("tex_mb_regolith"), 1024))
    tx.save(regolith, out / "mb_regolith.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("tex_mb_moonrock"), 1024)), out / "mb_moonrock.jpg")
    track = tx.vertical_tile(tx.tone(tx.load(img("tex_mb_regolith"), 512), 0.6, 0.12))
    track = ndimage.gaussian_filter(track, (1.5, 1.5, 0))
    # Dashed white edge markings like a landing strip's, so the road stands out from the regolith round it.
    marks = np.array([236, 238, 242], np.float32)
    track = _dashes(_dashes(track, marks, 0.05, 0.022, 96), marks, 0.95, 0.022, 96)
    tx.save(np.dstack([track, tx.blob_alpha(512, 512, 14)]), out / "mb_moonroad.png")
    panels = tx.crossfade_tile(tx.load(img("tex_mb_panels"), 512))
    tx.save(tx.tone(panels * np.array([0.72, 0.74, 0.78], np.float32), 0.6, 0.0), out / "mb_pad.jpg")
    y, x = np.mgrid[0:64, 0:256]
    stripe = np.where(((x + y) // 32) % 2 == 0, 1.0, 0.0)[..., None]
    tx.save(np.array([250, 200, 40], np.float32) * stripe + np.array([30, 30, 34], np.float32) * (1 - stripe), out / "mb_stripe.jpg")


def city(img, out: Path) -> None:
    """Tower facades, white wall panels, the paving, kerbs, the neon guard rail, glass, steel, shop fronts and the
    skyline cut-out."""
    tx.save(tx.crossfade_tile(tx.load(img("tex_mb_facade"), 1024)), out / "mb_facade.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("tex_mb_panels"), 512)), out / "mb_panels.jpg")
    tx.save(tx.tone(tx.crossfade_tile(tx.load(img("tex_mb_plaza"), 1024)), 0.85, 0.0) * 0.92, out / "mb_plaza.jpg")
    kerb = np.zeros((256, 64, 3), np.float32)
    for i in range(4):
        kerb[i * 64:(i + 1) * 64] = (40, 200, 235) if i % 2 == 0 else (240, 244, 248)
    kerb *= (0.92 + 0.08 * RNG.random(kerb.shape[:2]))[..., None]
    tx.save(kerb, out / "mb_kerb.jpg")
    steel = _brushed(256, (176, 184, 194))
    tx.save(steel, out / "mb_steel.jpg")
    rail = steel.copy()
    v = (np.arange(256) + 0.5) / 256
    band = np.clip((0.08 - np.abs(v - 0.5)) * 256 / 3, 0, 1)[:, None, None]
    tx.save(rail * (1 - band) + (CYAN * 0.5 + 127) * band, out / "mb_rail.jpg")
    glass = np.zeros((256, 256, 3), np.float32) + (150, 215, 235)
    glass += ndimage.gaussian_filter(RNG.random((256, 256)), 20, mode="wrap")[..., None] * 60 - 30
    frame = (np.minimum(np.arange(256) % 128, 127 - np.arange(256) % 128) < 3)
    glass[frame, :] = (210, 225, 235)
    glass[:, frame] = (210, 225, 235)
    tx.save(glass, out / "mb_glass.jpg")
    tx.save(_shops(), out / "mb_shop.jpg")
    tx.save(_ticker(), out / "mb_ticker.jpg")
    skyline = tx.alpha_crop(img("cut_mb_skyline"))
    skyline[..., 3] = np.where(skyline[..., 3] > 150, 255, 0)
    tx.cutout(tx.fit(tx.strip_tile(skyline), 2048, 512), out / "mb_cut_skyline.png")


def _brushed(size: int, colour) -> np.ndarray:
    streaks = ndimage.gaussian_filter(RNG.random((size, size)), (0.6, 18), mode="wrap")
    streaks = (streaks - streaks.mean()) / streaks.std()
    return np.array(colour, np.float32) * (1 + 0.06 * streaks)[..., None]


def _label(draw, x, y, text, width, size, colour, *, ticker=False) -> None:
    """Heavy italic shop logos and upright, narrow departure-board type on the moving ribbon."""
    if ticker:
        font = ImageFont.truetype("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf", size)
    else:
        font = ImageFont.truetype("/System/Library/Fonts/Avenir Next Condensed.ttc", size, index=9)
    length = font.getlength(text)
    if length > width:
        font = font.font_variant(size=int(size * width / length))
    l, t, r, b = font.getbbox(text)
    draw.text((x-(l+r)/2, y-(t+b)/2), text, font=font, fill=colour)


def _display(d, left, colour, index) -> None:
    for shelf in (164, 200):
        for k in range(4):
            px = left + 4 + k * 16
            h = 12 + (k * 5 + index * 3 + shelf) % 16
            d.rounded_rectangle((px, shelf - h, px + 11, shelf), 3, fill=colour if k % 2 else "#fff3c0")
        d.rectangle((left, shelf, left + 67, shelf + 6), fill="#1e375c")


def _shops() -> np.ndarray:
    """Four shop bays with recessed doors, lit shelves, striped awnings and reflections on the glass."""
    image = Image.new("RGB", (1024, 256), (29, 34, 60))
    d = ImageDraw.Draw(image)
    shops = (("COMET", "#ff6094"), ("FUEL", "#31ebf4"), ("JET CAFE", "#ffb446"), ("DISCO", "#b48aff"))
    for i, (name, colour) in enumerate(shops):
        x = i * 256
        d.rectangle((x + 4, 0, x + 251, 255), fill="#475277")
        d.rounded_rectangle((x + 10, 4, x + 246, 66), 15, fill="#192441", outline=colour, width=4)
        _label(d, x + 128, 34, name, 199, 52, "#fffad7")
        d.rectangle((x + 15, 72, x + 240, 240), fill="#142049")
        for j in range(3):
            left = x + 21 + j * 73
            d.rectangle((left, 84, left + 67, 229), fill="#346ba0")
            d.rectangle((left, 95, left + 67, 137), fill="#5b97c7")
            if j == 1:
                d.rectangle((left + 4, 109, left + 63, 233), outline="#dbe9f8", width=4)
                d.rectangle((left + 31, 110, left + 36, 235), fill="#17334c")
                d.rectangle((left + 24, 166, left + 42, 181), fill="#fff3ac")
            else:
                _display(d, left, colour, i)
            d.polygon([(left + 4, 155), (left + 49, 90), (left + 63, 90), (left + 4, 179)], fill="#8bd3e1")
        for j in range(12):
            px = x + 8 + j * 20
            d.rounded_rectangle((px, 71, px + 19, 98), 6, fill=colour if j % 2 else "#f9dec3")
        d.rectangle((x + 12, 240, x + 243, 244), fill=colour)
    return np.asarray(image)


def _star(d, x, y, radius, colour) -> None:
    r = radius
    d.polygon([(x, y - r), (x + r / 4, y - r / 4), (x + r, y), (x + r / 4, y + r / 4),
               (x, y + r), (x - r / 4, y + r / 4), (x - r, y), (x - r / 4, y - r / 4)], fill=colour)


def _lit(image) -> np.ndarray:
    """Keep the brightest parts sharp under a soft bloom. Dim every fifth row like an LED panel."""
    pixels = np.asarray(image, dtype=np.float32)
    pixels += ndimage.gaussian_filter(np.maximum(pixels - 88, 0), (6, 6, 0), mode="wrap") * 0.62
    pixels[::5] *= 0.81
    return pixels


def _ticker() -> np.ndarray:
    """Two looping text ribbons, runway lights and a diagonal glint share one scrolling additive texture."""
    image = Image.new("RGB", (2048, 512))
    d = ImageDraw.Draw(image)
    for y, messages, colour in ((78, ("NEXT FLIGHT  21:00", "NOW BOARDING"), "#39e7ff"),
                                (237, ("COMET CLUB", "JET CAFE", "NOVA NIGHTS"), "#ff5aaf")):
        w = image.width / len(messages)
        for k, message in enumerate(messages):
            x = w * (k + 0.5)
            _label(d, x, y, message, w - 143, 116, "#fff6be" if k % 2 else colour, ticker=True)
            for side in (-1, 1):
                d.line((x - w * 0.41, y + side * 56, x + w * 0.41, y + side * 56), fill=colour, width=4)
            _star(d, x - w / 2 + 47, y, 35, "#ffe077")
    for x in range(0, 2048, 256):
        for k, colour in enumerate(("#3774ca", "#5cbdf2", "#9dfff3")):
            start = x + 32 + k * 56
            d.line([(start + 30, 342), (start, 368), (start + 30, 394)], fill=colour, width=15, joint="curve")
    # Soft vertical bars. A skew in the poster UVs sends them diagonally across the painted panels.
    for x in (94, 750, 1410):
        for dx in range(-88, 89):
            intensity = int(89 * np.exp(-(dx / 37) ** 2))
            d.line((x + dx, 432, x + dx, 501), fill=(intensity // 2, intensity, intensity))
        d.line((x + 55, 432, x + 55, 501), fill="#45757a", width=9)
    return _lit(image)


def space(img, out: Path) -> None:
    """The lunar sky from horizon to zenith, and the portal frames' riveted plates.

    Earth stands due south, ahead of karts descending the solar ridge.
    The seam is cross-faded with a copy shifted by half the width, which shows the Earth's side of it only in the
    middle of the texture, where the copy is not used."""
    with Image.open(img("tex_mb_space")) as im:
        stretch = 2048 / im.width / (1024 / im.height)
        a = np.asarray(im.convert("RGB").resize((2048, 1024), Image.LANCZOS), dtype=np.float32)
    a = _round_earth(a, stretch)
    w = a.shape[1]
    a = np.roll(a, int(w * (EARTH_U - EARTH[0])), axis=1)
    rolled = np.roll(a, w // 2, axis=1)
    t = tx.smooth(np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / (w // 8), 0, 1))[None, :, None]
    a = a * t + rolled * (1 - t)
    # The space sky glows (emission 1) and is seen close up, so its blacks lift a little towards a deep navy.
    a = a * 0.91 + np.array([4, 6, 16], np.float32)
    # Tiny stars, uniform per solid angle. Fade the pole to one colour to remove the pinwheel at zenith.
    stars = np.random.default_rng(42)
    x = stars.integers(0, w, 1850)
    y = (np.arccos(stars.random(len(x))) * (2 * a.shape[0] / np.pi)).astype(int)
    outside = np.hypot((x / w - EARTH_U) * 3.46, y / a.shape[0] - 2 / 3) > 0.1
    a[y[outside], x[outside]] += stars.uniform(48, 232, (int(outside.sum()), 1))
    a[:72] = a[:72] * np.linspace(0, 1, 72)[:, None, None] + np.array([6, 9, 20]) * np.linspace(1, 0, 72)[:, None, None]
    tx.save(a, out / "mb_space.jpg")
    size = 512
    plates = np.zeros((size, size, 3), np.float32) + (54, 60, 74)
    plates *= (0.9 + 0.1 * ndimage.gaussian_filter(RNG.random((size, size)), 3, mode="wrap"))[..., None]
    y, x = np.mgrid[0:size, 0:size]
    seams = ((x % 128) < 3) | ((y % 64) < 3)
    plates[seams] *= 0.55
    windows = ((y % 64) > 26) & ((y % 64) < 38) & ((x % 16) < 9)
    lit = ndimage.zoom(RNG.random((size // 64, size // 16)), (64, 16), order=0) < 0.55
    plates[windows & lit] = (255, 214, 140)
    plates[windows & ~lit] = (30, 36, 52)
    band = (y % 256) < 4
    plates[band] = CYAN * 0.9
    tx.save(plates, out / "mb_hull.jpg")


def _round_earth(a: np.ndarray, stretch: float) -> np.ndarray:
    """The panorama with a perspective-correct Earth, the stars of the same rows further along behind it.
    stretch is how much wider than tall the resizing made the source's texels."""
    h, w, _ = a.shape
    cx, cy, ry = int(EARTH[0] * w), int(EARTH[1] * h), int(EARTH[2] * h)
    rx = int(ry * stretch)
    x0, x1, y0, y1 = cx - rx - 8, cx + rx + 8, cy - ry - 8, cy + ry + 8
    disc = a[y0:y1, x0:x1].copy()
    out = a.copy()
    yy, xx = np.mgrid[y0:y1, x0:x1]
    old = np.clip((1.0 - np.hypot((xx - cx) / (rx + 6), (yy - cy) / (ry + 6))) * ry / 12.0, 0, 1)[..., None]
    out[y0:y1, x0:x1] = a[y0:y1, x0 + w // 2:x1 + w // 2] * old + a[y0:y1, x0:x1] * (1 - old)
    # A distant Earth spans 16 degrees. Longitude narrows with latitude, so a circular crop on the
    # source is not circular in the panorama. Project the disc onto the tangent plane at its centre.
    radius = np.radians(8.0)
    lat = np.radians(30.0)
    cy = round(h * (1 - 2 * lat / np.pi))
    yy, xx = np.mgrid[cy - 110:cy + 110, cx - 72:cx + 72]
    elevation = (1 - yy / h) * (np.pi / 2)
    azimuth = (xx - cx) * (2 * np.pi / w)
    east = np.cos(elevation) * np.sin(azimuth) / np.sin(radius)
    north = (np.sin(elevation) * np.cos(lat) - np.cos(elevation) * np.cos(azimuth) * np.sin(lat)) / np.sin(radius)
    mask = tx.smooth(np.clip((1.02 - np.hypot(east, north)) * 20, 0, 1))[..., None]
    coords = [ry + 8 - north * ry, rx + 8 + east * rx]
    small = np.stack([ndimage.map_coordinates(channel, coords, order=1, mode="nearest") for channel in disc.transpose(2, 0, 1)], axis=2)
    out[yy, xx] += mask * (small - out[yy, xx])
    return out


def glow(out: Path) -> None:
    """The neon tubes, the portal's swirl and the city's illustrated light boxes."""
    v = np.linspace(-1, 1, 64)
    core = np.exp(-(v / 0.45) ** 2)[:, None, None]
    tx.save(np.broadcast_to(80 + 175 * core, (64, 128, 3)).copy(), out / "mb_neon.jpg")
    h, w = 256, 1024
    u = np.arange(w)[None, :] / w
    r = np.arange(h)[:, None] / (h - 1)
    swirl = 0.0
    for k, (cycles, phase, twist) in enumerate(((5, 0.3, 3.0), (9, 1.7, -2.0), (14, 2.9, 5.0))):
        swirl = swirl + np.sin(2 * np.pi * (cycles * u + twist * r) + phase) / (k + 1)
    swirl = 0.5 + 0.5 * swirl / 1.8
    sparkle = ndimage.gaussian_filter((RNG.random((h, w)) > 0.995).astype(np.float32), 1.2, mode="wrap") * 6
    edge = np.clip((r - 0.75) / 0.25, 0, 1)
    centre = np.exp(-(r / 0.25) ** 2)
    level = 0.25 + 0.55 * swirl ** 2 + 0.5 * edge + 0.5 * centre + sparkle
    colour = CYAN * (1 - r[..., None] * 0.5) + np.array([150, 90, 255], np.float32) * (r[..., None] * 0.5)
    tx.save(np.clip(colour * level[..., None] * 0.75, 0, 255), out / "mb_portal.jpg")
    tx.save(_holo(), out / "mb_holo.jpg")


def _holo() -> np.ndarray:
    """Four square light boxes. The glint moves independently of the illustration and lettering."""
    image = Image.new("RGB", (2048, 512), "#101332")
    campaigns = (("LUNAR", "DAY TRIPS", "#45e6fa", "#204391"), ("BLAST", "OFF!", "#ff527d", "#74245c"),
                 ("AIR TAXI", "24 H", "#ffbb40", "#4d3485"), ("COMET", "CLUB", "#b28aff", "#2d3787"))
    for k, (title, line, neon, shadow) in enumerate(campaigns):
        panel = Image.new("RGB", (512, 512), "#101332")
        d = ImageDraw.Draw(panel)
        d.rounded_rectangle((16, 16, 495, 495), 57, fill=shadow, outline=neon, width=10)
        d.rounded_rectangle((33, 33, 478, 478), 42, fill="#141442", outline="#ffedbf", width=3)
        d.ellipse((111, 54, 401, 344), fill=shadow)
        for y in range(192, 324, 21):
            d.rectangle((81, y, 430, y + (y - 176) // 13), fill="#141442")
        for x, y, r in ((82, 162, 18), (130, 80, 11), (366, 69, 14), (430, 206, 12), (119, 234, 8)):
            _star(d, x, y, r, "#fff6c1")
        if k == 0:
            # Crescent-shaped shading round a cratered, sunlit moon.
            d.ellipse((152, 72, 368, 288), fill="#478aca", outline=neon, width=7)
            d.ellipse((157, 76, 336, 266), fill="#fff3be")
            for x, y, r in ((204, 139, 22), (266, 209, 31), (208, 209, 12), (300, 127, 11)):
                d.ellipse((x - r, y - r, x + r, y + r), fill="#bc875e")
                d.ellipse((x - r + 4, y - r + 6, x + r, y + r + 1), fill="#ebbb72")
            d.arc((90, 130, 423, 248), 345, 189, fill=neon, width=10)
            _star(d, 353, 233, 25, "#fffad7")
        elif k == 1:
            d.polygon([(209, 190), (119, 173), (174, 145), (252, 144), (284, 185),
                       (282, 244), (238, 290), (239, 218)], fill=neon)
            d.polygon([(198, 201), (149, 281), (229, 232)], fill="#ff8031")
            d.polygon([(206, 200), (177, 251), (230, 219)], fill="#fff28a")
            d.polygon([(182, 191), (238, 117), (300, 84), (369, 64), (346, 138),
                       (306, 193), (241, 238)], fill="#fff0d9")
            d.polygon([(300, 84), (369, 64), (346, 138)], fill=neon)
            d.ellipse((241, 114, 302, 175), fill="#46ddff", outline=shadow, width=10)
            d.ellipse((257, 124, 273, 141), fill="white")
            d.line((208, 220, 256, 169), fill=neon, width=16)
        elif k == 2:
            d.rounded_rectangle((220, 96, 284, 132), 9, fill="#fff3b7")
            d.polygon([(119, 196), (185, 122), (306, 122), (366, 196)], fill=neon)
            d.polygon([(153, 193), (193, 137), (235, 137), (235, 193)], fill="#184574")
            d.polygon([(249, 137), (299, 137), (342, 193), (249, 193)], fill="#62d8fb")
            d.rounded_rectangle((90, 182, 418, 254), 29, fill=neon, outline="#fff3b3", width=8)
            for j in range(16):
                x, y = 157 + j * 13, 201 + (j % 2) * 13
                d.rectangle((x, y, x + 12, y + 12), fill="#34122f")
            d.ellipse((366, 195, 404, 231), fill="#fffece")
            for x in (127, 314):
                d.rounded_rectangle((x, 250, x + 61, 269), 9, fill="#47efff")
                d.line((x + 6, 281, x + 55, 281), fill="#579ee8", width=5)
        else:
            d.polygon([(97, 255), (283, 88), (384, 160), (151, 290), (225, 203)], fill="#fd52ae")
            d.polygon([(96, 296), (253, 159), (290, 212)], fill="#ffbf58")
            d.ellipse((237, 72, 400, 235), fill=neon, outline="#fff3c7", width=9)
            d.arc((181, 111, 448, 205), 352, 185, fill="#47eafa", width=13)
            _star(d, 299, 121, 34, "#fff9ee")
        _label(d, 256, 355, title, 390, 112, "#fff9dc")
        _label(d, 256, 435, line, 318, 65, neon)
        image.paste(panel, (k * 512, 0))
    return _lit(image)
