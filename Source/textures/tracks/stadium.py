# myoo-ignore: comments-in-file-header
"""Textures of the Stadium track: the road surfaces (city asphalt, the fan mile's tiles, the car park's deck, the
concourse and the red running track with its lanes, the plaza's granite, the training ground's green tartan, the quay's
brick promenade and the fan street's painted road), the pitch with its mowing stripes and markings in one image, the
training lawn, the stands' seats and outer wall, the crowds, the city skyline, the facades of flats, brick houses,
offices and old town houses, shop fronts, roof tiles, quay walls, the advertising boards, the big screen, signs and
banners, bunting and fan fences, the stands' chant, floodlights and lamps, nets, flags, the football, the tram and the
sky. The Meshy images give the asphalt, tiles, concrete, track, crowds, skyline and sky, and shared ones the brick,
flagstones, roof and limestone, the rest is drawn here."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import texlib as tx

RNG = np.random.default_rng(11)
# The pitch texture spans x -162..162 and z -92..92 of the layout round the stadium's centre, the pitch itself
# x -88..88 and z -56..56 (stadium_bowl.PITCH_UV_HALF and PITCH_HALF).
UV_HALF = (162.0, 92.0)
PITCH_HALF = (88.0, 56.0)
WHITE = np.array([246, 246, 240], np.float32)
RED, BLUE = np.array([206, 38, 36], np.float32), np.array([34, 74, 186], np.float32)


def noise(h: int, w: int, blob: float, seed: int = 0) -> np.ndarray:
    """Tileable smooth noise from -1 to 1 with blobs of about blob pixels."""
    rng = np.random.default_rng(seed)
    a = ndimage.gaussian_filter(rng.standard_normal((h, w)), blob, mode="wrap")
    return a / max(np.abs(a).max(), 1e-6)


def grass(h: int, w: int, seed: int = 0) -> np.ndarray:
    """Hand-painted lawn: soft green with lighter and darker blades of noise."""
    base = np.array([82, 150, 62], np.float32)
    n = 0.6 * noise(h, w, 6, seed) + 0.3 * noise(h, w, 1.5, seed + 1) + 0.1 * noise(h, w, 0.6, seed + 2)
    a = base[None, None, :] * (1.0 + 0.16 * n[..., None])
    a[..., 0] += 6 * n
    return a


def font(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype("/System/Library/Fonts/Supplemental/Futura.ttc", size, index=4)


def text(draw: ImageDraw.ImageDraw, xy, s: str, size: int, fill, outline=None, width: int = 0, anchor: str = "mm") -> None:
    draw.text(xy, s, font=font(size), fill=fill, anchor=anchor, stroke_width=width, stroke_fill=outline)


def lines_across(a: np.ndarray, positions, width: float, colour, dash: float = 0.0) -> np.ndarray:
    """Paints lines along v at the u positions (0..1) of a texture laid across a road, dashed along v if dash > 0."""
    h, w, _ = a.shape
    u = (np.arange(w) + 0.5) / w
    out = a.copy()
    for p in positions:
        paint = np.clip((width / 2 - np.abs(u - p)) * w + 0.5, 0, 1)[None, :] * np.ones((h, 1))
        if dash:
            v = np.arange(h)[:, None] / h
            paint *= (v % dash) < dash * 0.55
        paint = (paint * (0.85 + 0.15 * RNG.random((h, w))))[..., None]
        out = out * (1 - paint) + np.asarray(colour, np.float32) * paint
    return out


def with_blobs(a: np.ndarray, blob: float = 18.0) -> np.ndarray:
    return np.dstack([a, tx.blob_alpha(a.shape[0], a.shape[1], blob)])


def pitch() -> np.ndarray:
    """The whole inside of the running track: mowing stripes across the length, the pitch's white markings."""
    w, h = 2048, 1152
    px = w / (2 * UV_HALF[0])
    a = grass(h, w, 3)
    x = (np.arange(w) + 0.5) / px - UV_HALF[0]
    stripe = ((np.floor((x + PITCH_HALF[0]) / (2 * PITCH_HALF[0] / 18)) % 2) * 2 - 1)[None, :]
    a *= (1.0 + 0.07 * stripe)[..., None]
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    lw = max(2, int(round(0.55 * px)))

    def p(xx, zz):
        return ((xx + UV_HALF[0]) * px, (UV_HALF[1] - zz) * px)

    hx, hz = PITCH_HALF
    col = tuple(int(c) for c in WHITE)
    d.rectangle([p(-hx, hz), p(hx, -hz)], outline=col, width=lw)
    d.line([p(0, hz), p(0, -hz)], fill=col, width=lw)
    r = 15.4
    d.ellipse([p(-r, r), p(r, -r)], outline=col, width=lw)
    d.ellipse([p(-0.6, 0.6), p(0.6, -0.6)], fill=col)
    for s in (-1, 1):
        gx = s * hx
        for depth, half in ((27.7, 33.9), (9.2, 15.4)):
            x0, x1 = sorted((gx, gx - s * depth))
            d.rectangle([p(x0, half), p(x1, -half)], outline=col, width=lw)
        spot = gx - s * 18.5
        d.ellipse([p(spot - 0.6, 0.6), p(spot + 0.6, -0.6)], fill=col)
        cx = gx - s * 18.5
        # The arc of the penalty area outside the box.
        box = [p(cx - r, r), p(cx + r, -r)]
        start, end = (-53, 53) if s < 0 else (127, 233)
        d.arc(box, start, end, fill=col, width=lw)
        for cz in (-hz, hz):
            cr = 1.7
            ccx, ccz = gx, cz
            d.arc([p(ccx - cr, ccz + cr), p(ccx + cr, ccz - cr)], 0, 360, fill=col, width=lw)
    out = np.asarray(img, np.float32)
    return out


def track_lanes(src: Path) -> np.ndarray:
    """The red running track across the road's width with white lane lines and edge lines."""
    a = tx.vertical_tile(tx.tone(tx.load(src, 512), 1.05, 0.04))
    return lines_across(a, [0.04, 0.96] + [0.04 + 0.92 * k / 6 for k in range(1, 6)], 0.012, WHITE)


def park_deck(concrete: np.ndarray) -> np.ndarray:
    """The car park's deck across the road: grey concrete, yellow edge lines and a dashed white centre line."""
    a = tx.tone(concrete, 0.6, 0.0) * 0.86
    a = lines_across(a, (0.05, 0.95), 0.035, (236, 196, 40))
    return lines_across(a, (0.5,), 0.02, WHITE, dash=0.5)


def concourse(concrete: np.ndarray) -> np.ndarray:
    """The concourse across the road: light concrete with a band of red and blue at each edge."""
    a = tx.tone(concrete, 0.8, 0.08)
    a = lines_across(a, (0.03, 0.97), 0.03, RED)
    return lines_across(a, (0.075, 0.925), 0.02, BLUE)


def seats() -> np.ndarray:
    """A row of the stands: seats on the tread (upper half of v) in red and blue blocks, the concrete riser below."""
    w, h = 512, 256
    a = np.full((h, w, 3), 176, np.float32) * (0.94 + 0.06 * RNG.random((h, w)))[..., None]
    n = 16
    for k in range(n):
        col = RED if (k // 4) % 2 == 0 else BLUE
        x0 = int(k * w / n + 3)
        x1 = int((k + 1) * w / n - 3)
        a[h // 2 + 20:h // 2 + 96, x0:x1] = col * 0.82
        a[h // 2 + 6:h // 2 + 34, x0:x1] = col
    a[: h // 2] *= 0.82
    return a


def bowl_wall() -> np.ndarray:
    """The stadium's outer wall: pale concrete panels between vertical fins, a red band at the top."""
    w, h = 512, 512
    a = np.full((h, w, 3), 214, np.float32) * (0.95 + 0.05 * noise(h, w, 4, 5)[..., None])
    for x in range(0, w, 128):
        a[:, x:x + 14] *= 0.78
    for y in range(0, h, 256):
        a[y:y + 4] *= 0.85
    a[:44] = RED * (0.95 + 0.05 * RNG.random((44, w)))[..., None]
    return a


def sign() -> Image.Image:
    """A chant and two red and blue supporters' scarves on the outer wall."""
    img = Image.new("RGBA", (2048, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x, colour in ((115, "#ce2624"), (1933, "#224aba")):
        d.rounded_rectangle((x-80, 52, x+80, 204), 12, colour, "white", 9)
        for y in (100, 140):
            d.rectangle((x-73, y, x+73, y+17), "white")
        for u in range(x-72, x+73, 24):
            d.line((u, 199, u, 226), "white", 12)
    text(d, (1024, 132), "GO FOR GOAL!", 239, "white", "#c41e1e", 14)
    return img


def crowd(src: Path) -> Image.Image:
    """A crowd tiling along the stands, cropped to its people."""
    a = tx.alpha_crop(src)
    return tx.fit(tx.strip_tile(a, 0.1), 1024, 576)


def skyline(src: Path) -> tuple[Image.Image, float]:
    """3 pieces of the city skyline side by side, from its painted left part (the image fades out to the right). The
    painting is laid on white and each column is opaque from the top of its silhouette down, so the cut-out is solid."""
    with Image.open(src) as im:
        rgba = np.asarray(im.convert("RGBA"), np.float32)
    rgb = rgba[..., :3] * rgba[..., 3:] / 255 + 255 * (1 - rgba[..., 3:] / 255)
    ink = ndimage.binary_opening((255 - rgb).max(-1) > 40, iterations=1)
    cover = ink.sum(0)
    cols = np.flatnonzero(cover > 40)
    rows = np.flatnonzero(ink[:, cols.min():cols.max() + 1].sum(1) > 4)
    x0, x1, y0, y1 = cols.min(), cols.max() + 1, rows.min(), rows.max() + 1
    ink = ink[y0:y1, x0:x1]
    top = np.where(ink.any(0), ink.argmax(0), ink.shape[0])
    top = ndimage.minimum_filter1d(top, 3)
    alpha = (np.arange(ink.shape[0])[:, None] >= top[None, :]) * 255.0
    a = np.dstack([rgb[y0:y1, x0:x1], alpha])
    w = a.shape[1]
    pieces = [a[:, : w // 3], a[:, w // 3: 2 * w // 3], a[:, 2 * w // 3:][:, ::-1]]
    slot = 1024 // 3
    aspect = (w / 3) / a.shape[0]
    height = int(round((slot - 8) / aspect / 8) * 8)
    canvas = Image.new("RGBA", (1024, height), (0, 0, 0, 0))
    for k, piece in enumerate(pieces):
        im = Image.fromarray(piece.astype(np.uint8), "RGBA").resize((slot - 8, height), Image.LANCZOS)
        canvas.paste(im, (k * slot + 4, 0))
    return canvas, slot / height


def facade() -> np.ndarray:
    """One storey of a block of flats, 2 windows wide: pale plaster (tinted per building), windows with white frames,
    sills and blue-grey glass, some with shutters."""
    w, h = 512, 512
    a = np.full((h, w, 3), 236, np.float32) * (0.94 + 0.06 * noise(h, w, 5, 7)[..., None])
    for k in range(2):
        x0, x1 = 64 + k * 256, 192 + k * 256
        y0, y1 = 120, 400
        a[y0 - 10:y1 + 10, x0 - 10:x1 + 10] = (250, 250, 246)
        glass = np.linspace(1.0, 0.7, y1 - y0)[:, None, None] * np.array([120, 150, 186], np.float32)
        a[y0:y1, x0:x1] = glass
        a[y0:y1, (x0 + x1) // 2 - 4:(x0 + x1) // 2 + 4] = (250, 250, 246)
        a[y0 + 120:y0 + 128, x0:x1] = (250, 250, 246)
        a[y1 + 10:y1 + 26, x0 - 22:x1 + 22] = (190, 182, 170)
        if k == 1:
            a[y0:y1, x0 - 46:x0 - 12] = (120, 150, 96)
            a[y0:y1, x1 + 12:x1 + 46] = (120, 150, 96)
    a[h - 18:] *= 0.86
    return a


def shop_front() -> np.ndarray:
    """A shop on the ground floor: a big window under a striped awning beside a door, the window lit warm."""
    w, h = 512, 512
    a = np.full((h, w, 3), 226, np.float32) * (0.94 + 0.06 * noise(h, w, 5, 8)[..., None])
    a[150:470, 40:360] = np.linspace(1.0, 0.85, 320)[:, None, None] * np.array([255, 226, 150], np.float32)
    for x in range(40, 360, 80):
        a[150:470, x:x + 6] = (60, 60, 64)
    a[150:156, 40:360] = (60, 60, 64)
    a[200:470, 390:480] = (120, 72, 44)
    a[200:206, 390:480] = (60, 40, 30)
    awning = RED if RNG.random() < 0.5 else BLUE
    for x in range(20, 500, 40):
        a[90:150, x:x + 20] = awning
        a[90:150, x + 20:x + 40] = (246, 246, 240)
    a[470:] = (150, 146, 140)
    return a


def rooftop() -> np.ndarray:
    w = 256
    return np.array([128, 124, 120], np.float32) * (0.85 + 0.15 * (0.6 * noise(w, w, 2, 9) + 0.4 * noise(w, w, 0.7, 10)))[..., None]


def membrane() -> np.ndarray:
    """The roof: white membrane panels between grey steel ribs."""
    w = 256
    a = np.full((w, w, 3), 240, np.float32) * (0.96 + 0.04 * noise(w, w, 6, 11)[..., None])
    a[:, :10] = (150, 154, 160)
    a[:10] = (170, 174, 180)
    return a


def ad_boards() -> np.ndarray:
    """Advertising boards round the pitch: panels of bright colours with slogans, one board 12 m long."""
    w, h = 1024, 128
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    panels = (("MHK", (214, 34, 34), (255, 255, 255)), ("KART CUP", (24, 70, 180), (255, 220, 40)),
              ("GO!", (250, 200, 30), (30, 30, 30)), ("KICK OFF", (30, 150, 70), (255, 255, 255)))
    pw = w // len(panels)
    for k, (label, bg, fg) in enumerate(panels):
        d.rectangle([k * pw, 0, (k + 1) * pw, h], fill=bg)
        text(d, (k * pw + pw // 2, h // 2), label, 96 if len(label) < 6 else 55, fg)
        d.rectangle([k * pw, 0, (k + 1) * pw - 1, h - 1], outline=(20, 20, 20), width=3)
    return np.asarray(img, np.float32)


def scoreboard() -> np.ndarray:
    """The big screen: the match score between the red and the blue team and the clock."""
    w, h = 1024, 392
    img = Image.new("RGB", (w, h), (14, 18, 36))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, w - 1, h - 1], outline=(60, 70, 110), width=10)
    d.rectangle([40, 60, 360, 220], fill=tuple(int(c) for c in RED))
    d.rectangle([w - 360, 60, w - 40, 220], fill=tuple(int(c) for c in BLUE))
    text(d, (200, 140), "HOME", 90, (255, 255, 255))
    text(d, (w - 200, 140), "AWAY", 90, (255, 255, 255))
    tx.seven_segment(d, (w // 2, 140), "2:1", 144, "#ffe650", "#422c20")
    tx.seven_segment(d, (w // 2, 300), "89:59", 80, "#78ff8c", "#193a40")
    text(d, (200, 300), "CUP FINAL", 54, (210, 220, 255))
    text(d, (w - 200, 300), "2ND HALF", 54, (210, 220, 255))
    a = np.asarray(img, np.float32)
    a[::4] *= 0.85
    return a


def floodlamp() -> np.ndarray:
    """A bank of floodlights: 4 by 2 glowing lamps in a dark frame."""
    w, h = 256, 128
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = np.full((h, w, 3), 50, np.float32)
    for i in range(4):
        for j in range(2):
            cx, cy = (i + 0.5) * w / 4, (j + 0.5) * h / 2
            r = np.hypot(x - cx, y - cy) / 26.0
            glow = np.clip(1.2 - r, 0, 1)[..., None]
            a = a * (1 - glow) + np.array([255, 250, 228], np.float32) * glow
    return a


def lamp() -> np.ndarray:
    w = 64
    y, x = np.mgrid[0:w, 0:w].astype(np.float32)
    r = np.hypot(x - w / 2, y - w / 2) / (w / 2)
    return np.array([255, 240, 200], np.float32) * (1.0 - 0.15 * r)[..., None]


def net() -> np.ndarray:
    """Netting of white cords on transparent, 2 m a tile."""
    w = 128
    y, x = np.mgrid[0:w, 0:w]
    cords = ((x % 16) < 2) | ((y % 16) < 2)
    rgb = np.full((w, w, 3), 240, np.float32)
    return np.dstack([rgb, np.where(cords, 255, 0)])


def flags() -> np.ndarray:
    """Flags: the red one with a white band in the top left, the blue one in the top right, a yellow corner flag in
    the bottom left and the fan mile's red and white chequer in the bottom right."""
    w = 512
    a = np.zeros((w, w, 3), np.float32)
    a[:256, :256] = RED
    a[96:160, :256] = WHITE
    a[:256, 256:] = BLUE
    a[96:160, 256:] = WHITE
    a[256:, :256] = (250, 210, 30)
    yy, xx = np.mgrid[256:512, 256:512]
    a[256:, 256:] = np.where((((yy // 32) + (xx // 32)) % 2 == 0)[..., None], RED, WHITE)
    return a * (0.92 + 0.08 * noise(w, w, 8, 12)[..., None])


def fan_banner() -> np.ndarray:
    """The banner over the fan mile."""
    w, h = 1024, 128
    img = Image.new("RGB", (w, h), tuple(int(c) for c in RED))
    d = ImageDraw.Draw(img)
    for x in range(0, w, 64):
        d.rectangle([x, 0, x + 31, 14], fill=(255, 255, 255))
        d.rectangle([x + 32, h - 15, x + 63, h], fill=(255, 255, 255))
    text(d, (w // 2, h // 2), "MAKE SOME NOISE!", 98, (255, 240, 80), (120, 10, 10), 4)
    return np.asarray(img, np.float32)


def football() -> np.ndarray:
    """The ball in an equirectangular mapping: the 12 black pentagons and 20 white hexagons of a classic football (a
    truncated icosahedron), with grey seams between them."""
    w, h = 512, 256
    lon = (np.arange(w) + 0.5) / w * 2 * np.pi
    lat = np.pi * ((np.arange(h)[::-1] + 0.5) / h - 0.5)
    lo, la = np.meshgrid(lon, lat)
    n = np.stack([np.cos(la) * np.sin(lo), np.sin(la), np.cos(la) * np.cos(lo)], -1)
    phi = (1 + 5 ** 0.5) / 2
    ico = np.array([(0, 1, phi), (0, -1, phi), (0, 1, -phi), (0, -1, -phi), (1, phi, 0), (-1, phi, 0), (1, -phi, 0),
                    (-1, -phi, 0), (phi, 0, 1), (-phi, 0, 1), (phi, 0, -1), (-phi, 0, -1)], float)
    ico /= np.linalg.norm(ico, axis=1, keepdims=True)
    near = ico @ ico.T > 0.4
    faces = [ico[i] + ico[j] + ico[k] for i in range(12) for j in range(i + 1, 12) for k in range(j + 1, 12)
             if near[i, j] and near[j, k] and near[i, k]]
    hexes = np.array(faces) / np.linalg.norm(faces, axis=1, keepdims=True)
    # The pentagons are the smaller faces, so they lose a little against the hexagons round them.
    scores = np.concatenate([n @ ico.T - 0.035, n @ hexes.T], -1)
    order = np.sort(scores, -1)
    best = scores.argmax(-1)
    a = np.full((h, w, 3), 246, np.float32)
    a[best < 12] = (24, 24, 30)
    a[order[..., -1] - order[..., -2] < 0.008] = (150, 150, 158)
    return a


def tram_livery() -> np.ndarray:
    """The tram's side (v 0 to 0.75): a yellow body with a red skirt and a band of windows, and its end (the top
    quarter, left part): the windscreen and the route number."""
    w, h = 512, 512
    img = Image.new("RGB", (w, h), (246, 196, 36))
    d = ImageDraw.Draw(img)
    side_top = h // 4
    d.rectangle([0, h - 60, w, h], fill=(196, 40, 34))
    for x in range(12, w - 40, 72):
        d.rectangle([x, side_top + 70, x + 56, side_top + 230], fill=(70, 96, 130), outline=(40, 40, 40), width=3)
    d.rectangle([0, side_top + 250, w, side_top + 262], fill=(255, 255, 255))
    d.rectangle([20, 20, 108, 70], fill=(70, 96, 130))
    text(d, (64, 100), "7", 36, (20, 20, 20))
    return np.asarray(img, np.float32)


def plain(value, size: int = 64) -> np.ndarray:
    return np.ones((size, size, 3), np.float32) * np.asarray(value, np.float32) * (0.97 + 0.03 * RNG.random((size, size)))[..., None]


def tunnel_wall(concrete: np.ndarray) -> np.ndarray:
    """The tunnels' walls: concrete with a red and a blue band at a kart's eye height."""
    a = tx.tone(concrete, 0.7, 0.0) * 0.9
    h = a.shape[0]
    a[int(h * 0.62):int(h * 0.68)] = RED
    a[int(h * 0.69):int(h * 0.73)] = BLUE
    return a


def park_lines(concrete: np.ndarray) -> np.ndarray:
    """The car park's floors: concrete with white bay lines."""
    a = tx.tone(concrete, 0.6, 0.0) * 0.88
    h, w, _ = a.shape
    a[:, : 6] = WHITE
    a[:, w // 2 - 3: w // 2 + 3] = WHITE
    return a


def tartan(src: Path) -> np.ndarray:
    """The training ground's path across the road: green tartan with a white line at each edge."""
    a = tx.vertical_tile(tx.load(src, 512))
    grey = a.mean(2, keepdims=True)
    a = grey * np.array([0.7, 1.12, 0.74], np.float32) + np.array([16, 52, 20], np.float32)
    return lines_across(a, (0.035, 0.965), 0.014, WHITE)


def fan_road(asphalt: np.ndarray) -> np.ndarray:
    """The fan street across the road: dark asphalt painted in broad red and blue bands with a white centre line."""
    a = tx.vertical_tile(asphalt) * 0.85
    u = np.linspace(0, 1, a.shape[1], endpoint=False)
    lane = np.where(u < 0.5, 0, 1)
    band = (np.abs(u - 0.25) < 0.17) | (np.abs(u - 0.75) < 0.17)
    paint = np.where(lane[:, None] == 0, RED, BLUE) * (0.75 + 0.25 * noise(*a.shape[:2], 6, 21)[..., None])
    worn = (noise(*a.shape[:2], 3, 22) > -0.55)[..., None] & band[None, :, None]
    a = np.where(worn, paint * (a.mean(2, keepdims=True) / 110.0) ** 0.3, a)
    return lines_across(a, (0.5,), 0.012, WHITE, dash=0.5)


def promenade(pavers: np.ndarray) -> np.ndarray:
    """The quay's promenade: the herringbone brick pavers a little lighter and warmer, 5 m a tile."""
    return tx.tone(pavers * np.array([1.08, 0.98, 0.92], np.float32), 0.9, 0.08)


def granite(src: Path) -> np.ndarray:
    """The trophy plaza's road: big grey granite slabs, 7 m a tile, 4 by 4 with thin joints."""
    a = tx.crossfade_tile(tx.load(src, 512))
    grey = a.mean(2, keepdims=True)
    a = np.repeat(grey, 3, 2) * np.array([0.98, 0.98, 1.0], np.float32) * 0.9 + 26
    w = a.shape[0]
    y, x = np.mgrid[0:w, 0:w]
    a *= (0.94 + 0.06 * noise(w, w, 2, 24))[..., None]
    for k in range(4):
        a[(k * w // 4 + (x // (w // 4)) % 2 * w // 8) % w == y] *= 0.6
    a[:, ::w // 4] *= 0.6
    return a


def facade_brick(brick: np.ndarray) -> np.ndarray:
    """One storey of a brick house, 2 windows wide: red brick, white-framed tall windows with stone lintels and sills."""
    w = 512
    a = np.array(Image.fromarray(np.clip(brick, 0, 255).astype(np.uint8)).resize((w, w)), np.float32)
    for k in range(2):
        x0, x1 = 72 + k * 256, 184 + k * 256
        y0, y1 = 110, 420
        a[y0 - 26:y0 - 6, x0 - 16:x1 + 16] = (214, 204, 184)
        a[y0 - 8:y1 + 8, x0 - 8:x1 + 8] = (244, 244, 238)
        a[y0:y1, x0:x1] = np.linspace(1.0, 0.72, y1 - y0)[:, None, None] * np.array([104, 128, 160], np.float32)
        a[y0:y1, (x0 + x1) // 2 - 4:(x0 + x1) // 2 + 4] = (244, 244, 238)
        a[y0 + 100:y0 + 108, x0:x1] = (244, 244, 238)
        a[y1 + 8:y1 + 24, x0 - 16:x1 + 16] = (214, 204, 184)
    return a


def facade_office(w: int = 512) -> np.ndarray:
    """One storey of an office block, 6 m: a band of tinted glass between white spandrels and slim mullions."""
    a = np.full((w, w, 3), 230, np.float32) * (0.95 + 0.05 * noise(w, w, 4, 25)[..., None])
    y0, y1 = 120, 470
    sky = np.linspace(1.15, 0.7, y1 - y0)[:, None, None] * np.array([96, 140, 168], np.float32)
    a[y0:y1] = sky * (0.92 + 0.08 * noise(y1 - y0, w, 3, 26)[..., None])
    for x in range(0, w, w // 4):
        a[y0:y1, x:x + 10] = (200, 204, 208)
    a[y0:y0 + 6] = (200, 204, 208)
    return a


def facade_old(w: int = 512) -> np.ndarray:
    """One storey of a narrow old town house (tinted in strong colours), 2 windows with green shutters, a cornice."""
    a = np.full((w, w, 3), 240, np.float32) * (0.9 + 0.1 * noise(w, w, 3, 27)[..., None])
    for k in range(2):
        x0, x1 = 120 + k * 200, 192 + k * 200
        y0, y1 = 130, 400
        a[y0 - 14:y1 + 14, x0 - 12:x1 + 12] = (252, 250, 244)
        a[y0:y1, x0:x1] = np.linspace(1.0, 0.7, y1 - y0)[:, None, None] * np.array([70, 90, 110], np.float32)
        a[y0:y1, (x0 + x1) // 2 - 3:(x0 + x1) // 2 + 3] = (252, 250, 244)
        for sx in (x0 - 52, x1 + 16):
            a[y0:y1, sx:sx + 36] = (54, 110, 70)
            a[y0:y1:14, sx:sx + 36] = (40, 84, 54)
    a[:22] = (250, 248, 240)
    a[22:30] *= 0.75
    a[w - 10:] *= 0.8
    return a


def roof_tiles(src: Path) -> np.ndarray:
    """Red clay roof tiles in rows, 6 m a tile."""
    a = tx.crossfade_tile(tx.load(src, 512))
    grey = a.mean(2, keepdims=True)
    a = grey * np.array([1.25, 0.6, 0.45], np.float32) + np.array([30, 6, 0], np.float32)
    a *= (0.97 + 0.03 * np.sin(np.arange(512) / 512 * 2 * np.pi * 16))[:, None, None]
    return a


def quay_wall(src: Path) -> np.ndarray:
    """The quay walls: courses of pale ashlar blocks with a darker wet band at the bottom."""
    a = tx.crossfade_tile(tx.load(src, 512))
    w = 512
    y, x = np.mgrid[0:w, 0:w]
    course = w // 8
    joint = (y % course < 3) | ((x + (y // course % 2) * course) % (2 * course) < 3)
    a = a * 0.75 + 50
    a[joint] *= 0.6
    a *= np.clip(0.55 + y / w * 0.8, 0.55, 1.0)[..., None][::-1]
    return a


def banners() -> np.ndarray:
    """4 giant banners hung down the facades side by side: the red and the blue team's crests, the cup and a
    scarf-waving fan's slogan."""
    w, h = 1024, 1024
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    looks = ((RED, WHITE, "REDS"), (BLUE, WHITE, "BLUES"), ((30, 30, 34), (250, 210, 30), "CUP"), (WHITE, RED, "FINAL"))
    for k, (bg, fg, word) in enumerate(looks):
        x0, x1 = k * 256, (k + 1) * 256
        bg, fg = tuple(int(c) for c in bg), tuple(int(c) for c in fg)
        d.rectangle([x0, 0, x1, h], fill=bg)
        d.rectangle([x0 + 14, 14, x1 - 14, h - 14], outline=fg, width=8)
        cx = (x0 + x1) // 2
        if k < 2:
            d.polygon([(cx-92, 176), (cx+92, 176), (cx+77, 302), (cx, 372), (cx-77, 302)], fg)
            for y in (213, 258):
                d.line([(cx-57, y), (cx, y+41), (cx+57, y)], bg, 23)
        else:
            d.rounded_rectangle((cx-89, 205, cx+89, 272), 25, outline=fg, width=16)
            d.chord((cx-64, 60, cx+64, 302), 0, 180, fg)
            d.rectangle((cx-12, 290, cx+12, 349), fg)
            d.rectangle((cx-58, 342, cx+58, 363), fg)
        for j, ch in enumerate(word):
            text(d, (cx, 470 + j * 110), ch, 100, fg)
    return np.asarray(img, np.float32)


def bunting() -> Image.Image:
    """Pennants on a string, red, white and blue in turn, 3 m a tile (the string at the top)."""
    w, h = 512, 256
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    colours = (tuple(int(c) for c in RED) + (255,), (250, 250, 246, 255), tuple(int(c) for c in BLUE) + (255,), (250, 210, 30, 255))
    n = 8
    for k in range(n):
        x0, x1 = k * w / n + 4, (k + 1) * w / n - 4
        d.polygon([(x0, 10), (x1, 10), ((x0 + x1) / 2, h - 30)], fill=colours[k % 4])
    d.rectangle([0, 4, w, 12], fill=(60, 60, 60, 255))
    return img


def fan_fence() -> Image.Image:
    """A crowd barrier of steel bars, a red and blue team scarf tied over its top rail here and there."""
    w, h = 256, 128
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    steel = (176, 182, 190, 255)
    d.rectangle([0, 6, w, 14], fill=steel)
    d.rectangle([0, h - 22, w, h - 14], fill=steel)
    for x in range(6, w, 14):
        d.rectangle([x, 10, x + 4, h - 16], fill=steel)
    d.rectangle([0, 0, 6, h], fill=steel)
    d.rectangle([w - 6, 0, w, h], fill=steel)
    for k, x in enumerate((40, 150)):
        c = tuple(int(v) for v in (RED, BLUE)[k]) + (255,)
        d.rectangle([x, 4, x + 60, 30], fill=c)
        for j in range(3):
            d.rectangle([x + j * 20, 10, x + j * 20 + 10, 24], fill=(250, 250, 246, 255))
        d.polygon([(x + 4, 30), (x + 22, 30), (x + 16, 90), (x, 86)], fill=c)
    return img


def signs() -> np.ndarray:
    """Cup final poster, trophy display, members' entrance and a practice notice, from top to bottom."""
    w, h = 1024, 1024
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    red, blue = tuple(int(c) for c in RED), tuple(int(c) for c in BLUE)
    d.rectangle([0, 0, w // 2, 256], fill=red)
    d.rectangle([w // 2, 0, w, 256], fill=blue)
    d.polygon([(w // 2 - 60, 0), (w // 2 + 60, 0), (w // 2 + 20, 256), (w // 2 - 100, 256)], fill=(30, 30, 34))
    text(d, (w // 2, 92), "CUP FINAL", 158, (255, 255, 255), (20, 20, 20), 6)
    text(d, (w // 2, 200), "TONIGHT  *  LIVE", 74, (250, 210, 30), (20, 20, 20), 4)
    rows = (("CUP WINNERS", (236, 230, 214), (40, 40, 44)), ("MEMBERS ONLY", (24, 40, 92), (255, 255, 255)),
            ("PRACTICE 4 PM", (34, 110, 50), (255, 255, 255)))
    for k, (word, bg, fg) in enumerate(rows):
        y0 = 256 * (k + 1)
        d.rectangle([0, y0, w, y0 + 256], fill=bg)
        d.rectangle([10, y0 + 10, w - 10, y0 + 246], outline=fg, width=6)
        text(d, (w // 2, y0 + 128), word, 139, fg)
    return np.asarray(img, np.float32)


def tower_window(w: int = 256) -> np.ndarray:
    """The TV tower's pod: a band of warm lit windows between dark frames."""
    a = np.full((w, w, 3), 50, np.float32)
    a[30:w - 30] = np.linspace(1.0, 0.75, w - 60)[:, None, None] * np.array([255, 220, 150], np.float32)
    for x in range(0, w, w // 8):
        a[:, x:x + 8] = 50
    return a


def make(img, bands, out: Path) -> None:
    concrete = tx.crossfade_tile(tx.load(img("tex_sd_concrete"), 512))
    tx.save(concrete, out / "sd_concrete.jpg")
    asphalt = tx.road(tx.crossfade_tile(tx.load(img("tex_sd_asphalt"), 512)))
    tx.save(with_blobs(asphalt), out / "sd_asphalt.png")
    tiles = tx.crossfade_tile(tx.load(img("tex_sd_tiles"), 512))
    mean = tiles.mean((0, 1), keepdims=True)
    tx.save(tx.tone(mean + (tiles - mean) * 0.55, 0.9, 0.06), out / "sd_tiles.jpg")
    warm = tiles * np.array([1.08, 0.86, 0.78], np.float32)
    tx.save(with_blobs(warm, 14.0), out / "sd_plaza.png")
    tx.save(with_blobs(track_lanes(img("tex_sd_track"))), out / "sd_track.png")
    tx.save(tx.crossfade_tile(tx.load(img("tex_sd_track"), 512)), out / "sd_track_apron.jpg")
    tx.save(park_deck(tx.vertical_tile(tx.load(img("tex_sd_concrete"), 512))), out / "sd_parkdeck.jpg")
    tx.save(concourse(tx.vertical_tile(tx.load(img("tex_sd_concrete"), 512))), out / "sd_concourse.jpg")
    tx.save(pitch(), out / "sd_pitch.jpg")
    lawn = grass(512, 512, 4)
    stripe = ((np.arange(512) // 128) % 2 * 2 - 1)[None, :, None]
    tx.save(lawn * (1.0 + 0.06 * stripe), out / "sd_grass.jpg")
    tx.save(seats(), out / "sd_seats.jpg")
    tx.save(bowl_wall(), out / "sd_bowlwall.jpg")
    tx.cutout(sign(), out / "sd_sign.png")
    tx.cutout(crowd(img("cut_sd_crowd_red")), out / "sd_cut_crowd_red.png")
    tx.cutout(crowd(img("cut_sd_crowd_blue")), out / "sd_cut_crowd_blue.png")
    band, aspect = skyline(img("cut_sd_skyline"))
    tx.cutout(band, out / "sd_cut_skyline.png")
    print(f"skyline piece aspect {aspect:.2f}")
    tx.save(facade(), out / "sd_facade.jpg")
    tx.save(shop_front(), out / "sd_shopwindow.jpg")
    tx.save(rooftop(), out / "sd_rooftop.jpg")
    tx.save(membrane(), out / "sd_membrane.jpg")
    tx.save(ad_boards(), out / "sd_adboard.jpg")
    tx.save(scoreboard(), out / "sd_scoreboard.jpg")
    tx.save(floodlamp(), out / "sd_floodlamp.jpg")
    tx.save(lamp(), out / "sd_lamp.jpg")
    tx.save(net(), out / "sd_net.png")
    tx.save(flags(), out / "sd_flags.jpg")
    tx.save(fan_banner(), out / "sd_fanbanner.jpg")
    tx.save(football(), out / "sd_ball.jpg")
    tx.save(tram_livery(), out / "sd_tram.jpg")
    tx.save(plain((232, 232, 228)), out / "sd_paint.jpg")
    tx.save(plain((52, 70, 96)), out / "sd_glass.jpg")
    tx.save(tunnel_wall(concrete), out / "sd_tunnelwall.jpg")
    tx.save(park_lines(concrete), out / "sd_parklines.jpg")
    tx.skies(img("tex_sd_sky"), out, "sd_sky", ("rain",))
    tx.save(with_blobs(tartan(img("tex_sd_track"))), out / "sd_tartan.png")
    tx.save(with_blobs(fan_road(tx.load(img("tex_sd_asphalt"), 512))), out / "sd_fanroad.png")
    tx.save(with_blobs(promenade(tx.mirror_tile(tx.load(img("tex_brick"), 512))), 12.0), out / "sd_promenade.png")
    tx.save(with_blobs(granite(img("tex_ag_flagstones")), 14.0), out / "sd_granite.png")
    tx.save(facade_brick(tx.crossfade_tile(tx.load(img("tex_np_brick"), 512))), out / "sd_facade_brick.jpg")
    tx.save(facade_office(), out / "sd_facade_office.jpg")
    tx.save(facade_old(), out / "sd_facade_old.jpg")
    tx.save(roof_tiles(img("tex_ag_roof")), out / "sd_rooftiles.jpg")
    tx.save(quay_wall(img("tex_ag_limestone")), out / "sd_quaywall.jpg")
    tx.save(banners(), out / "sd_banners.jpg")
    tx.cutout(bunting(), out / "sd_bunting.png")
    tx.cutout(fan_fence(), out / "sd_fanfence.png")
    tx.save(signs(), out / "sd_signs.jpg")
    tx.save(tower_window(), out / "sd_towerwindow.jpg")
