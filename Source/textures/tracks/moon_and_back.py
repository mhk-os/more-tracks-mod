# myoo-ignore: comments-in-file-header
"""Textures of To Moon and Back: the city's glossy roads with neon edge lines, the paving, towers and walls, the Moon's
regolith, rock and road, the dome's two faces (the space sky inside and the arcology outside), the portal's swirling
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
EARTH_ASPECT = 0.75
RNG = np.random.default_rng(2026)
CYAN, PINK, AMBER = np.array([70, 235, 255], np.float32), np.array([255, 80, 200], np.float32), np.array([255, 200, 90], np.float32)


def make(img, bands, out: Path) -> None:
    city_road(img, out)
    moon(img, out)
    city(img, out)
    dome(img, out)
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
    skyline = tx.alpha_crop(img("cut_mb_skyline"))
    skyline[..., 3] = np.where(skyline[..., 3] > 150, 255, 0)
    tx.cutout(tx.fit(tx.strip_tile(skyline), 2048, 512), out / "mb_cut_skyline.png")


def _brushed(size: int, colour) -> np.ndarray:
    streaks = ndimage.gaussian_filter(RNG.random((size, size)), (0.6, 18), mode="wrap")
    streaks = (streaks - streaks.mean()) / streaks.std()
    return np.array(colour, np.float32) * (1 + 0.06 * streaks)[..., None]


def _shops(w: int = 1024, h: int = 256) -> np.ndarray:
    """A row of 4 shop fronts with lit windows, glowing displays and coloured awnings, tiling along u."""
    a = np.zeros((h, w, 3), np.float32) + (58, 60, 76)
    colours = (PINK, CYAN, AMBER, np.array([140, 255, 120], np.float32))
    for k in range(4):
        x0, x1 = k * w // 4 + 10, (k + 1) * w // 4 - 10
        a[int(h * 0.12):int(h * 0.62), x0:x1] = (200, 222, 236)
        glow = ndimage.gaussian_filter(RNG.random((int(h * 0.5), x1 - x0)), 6)
        a[int(h * 0.12):int(h * 0.62), x0:x1] += (colours[k] * 0.35)[None, None, :] * (glow > glow.mean())[..., None]
        a[int(h * 0.66):int(h * 0.8), x0:x1] = colours[(k + 1) % 4] * 0.9
        a[int(h * 0.62):int(h * 0.66), x0:x1] = (240, 240, 250)
        door = (x0 + x1) // 2
        a[int(h * 0.12):int(h * 0.62), door - 18:door + 18] = (40, 44, 60)
    a[: int(h * 0.12)] = (34, 36, 48)
    a[int(h * 0.8):] = (220, 226, 236)
    return a


def dome(img, out: Path) -> None:
    """The space sky of the dome's inner shell, a panorama from the horizon (bottom) to the zenith (top), and the outer
    shell's dark metal plates with rows of lit windows.

    The Earth moves to three quarters of the width, south in the dome, ahead of the karts coming down its east side.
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
    a = a * 1.1 + np.array([6, 8, 20], np.float32)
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
    """The panorama with the Earth narrowed to EARTH_ASPECT, the stars of the same rows further along behind it.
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
    nw = int((x1 - x0) * EARTH_ASPECT * ry / rx)
    small = np.asarray(Image.fromarray(disc.astype(np.uint8)).resize((nw, y1 - y0), Image.LANCZOS), dtype=np.float32)
    yy, xx = np.mgrid[0:y1 - y0, 0:nw]
    r = np.hypot((xx - nw / 2) / (nw / 2 - 8), (yy - (y1 - y0) / 2) / (ry))
    mask = np.clip((1.0 - r) * ry / 3.0, 0, 1)[..., None]
    nx0 = cx - nw // 2
    out[y0:y1, nx0:nx0 + nw] = small * mask + out[y0:y1, nx0:nx0 + nw] * (1 - mask)
    return out


def glow(out: Path) -> None:
    """The neon tubes' white-hot core with a soft edge (tinted per material), the portal's swirl, and the hologram
    signs on black for the additive material."""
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


def _holo(w: int = 2048, h: int = 512) -> np.ndarray:
    """4 hologram signs side by side on black: the Moon, a rocket, a kart and the portal, each with a word, a glowing
    frame and scan lines."""
    im = Image.new("RGB", (w, h), (0, 0, 0))
    d = ImageDraw.Draw(im)
    font = ImageFont.load_default(size=86)
    cell = w // 4
    looks = ((CYAN, "MOON"), (PINK, "LAUNCH"), (AMBER, "RACE"), (np.array([150, 120, 255]), "PORTAL"))
    for k, (colour, word) in enumerate(looks):
        c = tuple(int(v) for v in colour)
        x0 = k * cell
        d.rounded_rectangle((x0 + 18, 18, x0 + cell - 18, h - 18), 30, outline=c, width=10)
        cx, cy = x0 + cell // 2, int(h * 0.38)
        if k == 0:
            d.ellipse((cx - 90, cy - 90, cx + 90, cy + 90), outline=c, width=10)
            for ox, oy, rr in ((-30, -20, 22), (35, 30, 16), (10, -55, 12)):
                d.ellipse((cx + ox - rr, cy + oy - rr, cx + ox + rr, cy + oy + rr), outline=c, width=6)
        elif k == 1:
            d.polygon(((cx, cy - 110), (cx + 40, cy - 30), (cx + 40, cy + 60), (cx - 40, cy + 60), (cx - 40, cy - 30)), outline=c, width=10)
            d.polygon(((cx - 40, cy + 20), (cx - 80, cy + 90), (cx - 40, cy + 70)), fill=c)
            d.polygon(((cx + 40, cy + 20), (cx + 80, cy + 90), (cx + 40, cy + 70)), fill=c)
        elif k == 2:
            d.rounded_rectangle((cx - 110, cy - 20, cx + 110, cy + 40), 20, outline=c, width=10)
            for ox in (-70, 70):
                d.ellipse((cx + ox - 30, cy + 20, cx + ox + 30, cy + 80), fill=c)
            d.line((cx - 40, cy - 20, cx - 10, cy - 70, cx + 40, cy - 70), fill=c, width=10)
        else:
            for rr in (100, 70, 40):
                d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=8)
        tw = d.textlength(word, font=font)
        d.text((cx - tw / 2, int(h * 0.68)), word, fill=c, font=font)
    a = np.asarray(im, dtype=np.float32)
    a = a + ndimage.gaussian_filter(a, (8, 8, 0)) * 0.8
    a *= np.where(np.arange(h) % 6 < 2, 0.65, 1.0)[:, None, None]
    return np.clip(a, 0, 255)
