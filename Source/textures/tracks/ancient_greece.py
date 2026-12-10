# myoo-ignore: comments-in-file-header
"""Textures of Ancient Greece: the ground, limestone and paving from the Meshy concept images, the road surfaces with
their fading alpha, and painted architecture drawn here (fluted column marble, the frieze of triglyphs and metopes,
the pediment's sculptures, the Odeon's arched facade, the Stoa's shop wall, coffered ceilings, seat rows, whitewash,
vine rows and the lantern glow), the cut-outs and the skies."""

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import texlib as tx

BLENDS = ("ag_ground", "ag_plaza")
RNG = np.random.default_rng(11)
MARBLE = (238, 230, 214)
BLUE = (46, 92, 168)
RED = (176, 58, 40)
GOLD = (222, 176, 72)


def make(img, bands, out) -> None:
    marble = tx.crossfade_tile(tx.load(img("tex_ag_marble"), 512))
    flags = tx.crossfade_tile(tx.load(img("tex_ag_flagstones"), 512))
    limestone = tx.crossfade_tile(tx.load(img("tex_ag_limestone"), 1024))
    ground = tx.crossfade_tile(tx.load(img("tex_ag_ground"), 1024))
    tx.save(ground, out / "ag_ground.jpg")
    tx.save(tx.tone(limestone, 0.85, 0.02), out / "ag_limestone.jpg")
    tx.save(tx.tone(flags, 0.9, 0.04), out / "ag_plaza.jpg")
    tx.save(marble, out / "ag_marble.jpg")
    tx.save(tx.crossfade_tile(tx.load(img("tex_ag_roof"), 512)), out / "ag_roof.jpg")
    tx.save(np.dstack([flags, tx.stone_alpha(flags)]), out / "ag_flagstones.png")
    floor = tx.tone(marble, 0.8, 0.06)
    tx.save(np.dstack([floor, tx.stone_alpha(floor)]), out / "ag_marblefloor.png")
    path = tx.tone(tx.vertical_tile(tx.load(img("tex_ag_limestone"), 512)), 0.7, 0.1)
    tx.save(np.dstack([path, tx.blob_alpha(512, 512, 14)]), out / "ag_path.png")
    grove = tx.vertical_tile(tx.load(img("tex_ag_ground"), 512))
    tx.save(np.dstack([tx.tone(grove, 0.9, -0.04), tx.blob_alpha(512, 512, 14)]), out / "ag_grovepath.png")
    tx.save(np.dstack([sand(), tx.blob_alpha(512, 512, 14)]), out / "ag_stadiumsand.png")
    tx.save(column(marble), out / "ag_column.jpg")
    tx.save(frieze(), out / "ag_frieze.jpg")
    tx.save(pediment(), out / "ag_pediment.jpg")
    tx.save(facade(), out / "ag_odeonwall.jpg")
    tx.save(shops(), out / "ag_stoawall.jpg")
    tx.save(coffers(), out / "ag_ceiling.jpg")
    tx.save(seats(marble), out / "ag_seats.jpg")
    band = tx.alpha_crop(img("cut_ag_grove"))
    # The left third of the generated band came out washed out and is left away. Its soft alpha is made firmer, so the
    # alpha test keeps whole crowns, and the faint haze round the trees is cropped off.
    band = band[:, int(band.shape[1] * 0.35) :].copy()
    band[..., 3] = np.clip((band[..., 3] - 40.0) * 2.0, 0, 255)
    ys, xs = np.nonzero(band[..., 3] > 120)
    band = band[ys.min() : ys.max() + 1, xs.min() : xs.max() + 1]
    # The trees are small in the image. Scaled up to the packed band's height they fill their thirds of it.
    scale = 600.0 / band.shape[0]
    band = np.asarray(
        Image.fromarray(band.astype(np.uint8), "RGBA").resize(
            (int(band.shape[1] * scale), int(band.shape[0] * scale)), Image.LANCZOS
        ),
        dtype=np.float32,
    )
    tx.save(whitewash(), out / "ag_whitewash.jpg")
    tx.save(lantern(), out / "ag_lantern.jpg")
    tx.cutout(vines(), out / "ag_cut_vines.png")
    tx.cutout(tx.fit(tx.alpha_crop(img("cut_ag_scrub")), 512, 512, pad=True), out / "ag_cut_scrub.png")
    image, aspect = tx.band_clumps(band)
    tx.cutout(image, out / "ag_cut_grove.png")
    print(f"band ag_cut_grove: clump aspect {aspect:.2f}")
    tx.skies(img("tex_ag_sky"), out, "ag_sky")


def _noise(h: int, w: int, blob: float) -> np.ndarray:
    """Tileable smooth noise from -1 to 1."""
    f = np.fft.fft2(RNG.random((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij")
    n = np.real(np.fft.ifft2(f * np.exp(-(kx**2 + ky**2) * (np.pi * blob) ** 2)))
    return n / max(float(np.abs(n).max()), 1e-9)


def sand(size: int = 512) -> np.ndarray:
    """The stadium's running track: raked ochre sand with soft lighter and darker drifts and fine grain, laid across the
    road (tiling along v)."""
    base = np.array([214, 158, 104], np.float32)
    n = 0.06 * _noise(size, size, 18) + 0.04 * _noise(size, size, 4) + 0.05 * (RNG.random((size, size)) - 0.5)
    rake = 0.025 * np.sin(np.arange(size) / size * 2 * np.pi * 24)[None, :]
    return np.clip(base * (1 + n + rake)[..., None], 0, 255)


def column(marble: np.ndarray, size: int = 256) -> np.ndarray:
    """Marble with vertical flutes, 4 to the texture's width, each a soft shaded hollow between sharp ridges."""
    m = np.asarray(Image.fromarray(marble.astype(np.uint8)).resize((size, size), Image.LANCZOS), dtype=np.float32)
    u = (np.arange(size) + 0.5) / size * 4 % 1.0
    shade = 0.78 + 0.22 * np.sin(u * np.pi) ** 0.6
    ridge = np.exp(-(((u - 0.0) / 0.03) ** 2)) + np.exp(-(((u - 1.0) / 0.03) ** 2))
    return np.clip(m * shade[None, :, None] * 1.04 + ridge[None, :, None] * 26, 0, 255)


def frieze(w: int = 512, h: int = 256) -> np.ndarray:
    """One unit of a painted Doric frieze: a blue triglyph with its grooves and a red metope with a white figure in
    relief, over a band of the architrave's taenia and guttae and under a blue-and-gold meander strip."""
    im = Image.new("RGB", (w, h), MARBLE)
    d = ImageDraw.Draw(im)
    band = int(h * 0.16)
    meander(d, 0, 0, w, band, BLUE, GOLD)
    tri_w = int(w * 0.34)
    d.rectangle([0, band, tri_w, h - band], fill=BLUE)
    for k in (1, 2):
        x = tri_w * k // 3
        d.rectangle([x - 9, band + 6, x + 9, h - band - 6], fill=(28, 56, 112))
    d.rectangle([tri_w, band, w, h - band], fill=RED)
    cx, cy = (tri_w + w) // 2, (band + h - band) // 2
    _figure(d, cx, cy, int((h - 2 * band) * 0.42), (246, 240, 228))
    d.rectangle([0, h - band, w, h], fill=(226, 218, 200))
    for x in range(12, tri_w, 22):
        d.ellipse([x - 5, h - band + 6, x + 5, h - band + 16], fill=(200, 190, 170))
    return np.asarray(im.filter(ImageFilter.SMOOTH), dtype=np.float32)


def _figure(d: ImageDraw.ImageDraw, cx: int, cy: int, s: int, colour, armed: bool = True) -> None:
    """A figure in relief: head, body and legs in stride, armed with crested helmet, spear and round shield."""
    d.ellipse([cx - s * 0.16, cy - s * 0.95, cx + s * 0.16, cy - s * 0.62], fill=colour)
    d.polygon(
        [
            (cx - s * 0.22, cy - s * 0.6),
            (cx + s * 0.22, cy - s * 0.6),
            (cx + s * 0.3, cy + s * 0.2),
            (cx - s * 0.3, cy + s * 0.2),
        ],
        fill=colour,
    )
    d.polygon(
        [
            (cx - s * 0.25, cy + s * 0.15),
            (cx - s * 0.05, cy + s * 0.2),
            (cx - s * 0.45, cy + s * 0.95),
            (cx - s * 0.62, cy + s * 0.9),
        ],
        fill=colour,
    )
    d.polygon(
        [
            (cx + s * 0.05, cy + s * 0.2),
            (cx + s * 0.25, cy + s * 0.15),
            (cx + s * 0.6, cy + s * 0.92),
            (cx + s * 0.42, cy + s * 0.96),
        ],
        fill=colour,
    )
    if not armed:
        d.polygon(
            [
                (cx - s * 0.22, cy - s * 0.5),
                (cx - s * 0.6, cy - s * 0.15),
                (cx - s * 0.52, cy - s * 0.05),
                (cx - s * 0.2, cy - s * 0.3),
            ],
            fill=colour,
        )
        return
    d.polygon([(cx - s * 0.05, cy - s * 1.0), (cx + s * 0.35, cy - s * 1.05), (cx + s * 0.1, cy - s * 0.85)], fill=GOLD)
    d.line([(cx + s * 0.55, cy - s * 1.0), (cx + s * 0.2, cy + s * 0.95)], fill=GOLD, width=max(2, s // 14))
    d.ellipse(
        [cx - s * 0.75, cy - s * 0.55, cx - s * 0.15, cy + s * 0.05], fill=GOLD, outline=(150, 110, 40), width=max(2, s // 20)
    )


def meander(d: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, line, ground) -> None:
    """A Greek key band between the corners, its key repeating along x."""
    d.rectangle([x0, y0, x1, y1], fill=ground)
    h = y1 - y0
    step = h
    t = max(2, h // 7)
    for x in range(x0, x1, step):
        pts = [
            (x, y1 - t),
            (x, y0 + t),
            (x + step * 0.75, y0 + t),
            (x + step * 0.75, y1 - 2 * t),
            (x + step * 0.35, y1 - 2 * t),
            (x + step * 0.35, y0 + 3 * t),
        ]
        d.line(pts, fill=line, width=t)
        d.line([(x, y1 - t), (x + step, y1 - t)], fill=line, width=t)


def pediment(w: int = 1024, h: int = 512) -> np.ndarray:
    """The pediment's tympanum: a blue field with a procession of white figures, the tallest in the middle, under a
    red and gold border along the raking edges (UV (0, 0) and (1, 0) the bottom corners, (0.5, 1) the apex)."""
    im = Image.new("RGB", (w, h), BLUE)
    d = ImageDraw.Draw(im)
    for k in range(9):
        u = (k + 0.5) / 9
        room = 1.0 - abs(u - 0.5) * 2
        s = int(h * 0.42 * (0.35 + 0.65 * room))
        _figure(d, int(u * w), h - 1 - int(s * 0.98), s, (246, 240, 228), armed=k == 4)
    d.rectangle([0, h - 18, w, h], fill=(226, 218, 200))
    img = np.asarray(im, dtype=np.float32).copy()
    # A border along the triangle's sloping sides, so it frames the figures whatever part of the image the UVs take.
    yy, xx = np.mgrid[0:h, 0:w]
    v = 1.0 - yy / h
    edge = v - (1.0 - np.abs(xx / w - 0.5) * 2)
    border = (edge > -0.06) & (edge < 0.0)
    img[border] = RED
    img[(edge > -0.085) & (edge <= -0.06)] = GOLD
    return img


def facade(w: int = 1024, h: int = 1024) -> np.ndarray:
    """The Odeon's stage building: 3 storeys of round-arched openings in warm stone blocks, dark inside, with
    cornices between the storeys. The image is 14 m wide and 30 m tall in the model."""
    stone = np.array([206, 176, 136], np.float32)
    n = 0.05 * _noise(h, w, 30) + 0.03 * (RNG.random((h, w)) - 0.5)
    img = stone * (1 + n)[..., None]
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 34):
        d.line([(0, y), (w, y)], fill=(170, 140, 104), width=2)
        off = 0 if (y // 34) % 2 else 48
        for x in range(off, w, 96):
            d.line([(x, y), (x, y + 34)], fill=(170, 140, 104), width=2)
    storeys = ((0.03, 0.33), (0.37, 0.64), (0.68, 0.92))
    for k, (v0, v1) in enumerate(storeys):
        top, bottom = int(h * (1 - v1)), int(h * (1 - v0))
        width = int(w * 0.32)
        x = (w - width) // 2
        d.rectangle([x, top + width // 2, x + width, bottom], fill=(52, 38, 32))
        d.pieslice([x, top, x + width, top + width], 180, 360, fill=(52, 38, 32))
        d.arc([x - 14, top - 14, x + width + 14, top + width + 14], 180, 360, fill=(236, 220, 190), width=14)
        d.rectangle([0, bottom - 4, w, bottom + 18], fill=(232, 218, 192))
    d.rectangle([0, 0, w, int(h * 0.05)], fill=(232, 218, 192))
    return np.asarray(im, dtype=np.float32)


def shops(w: int = 1024, h: int = 768) -> np.ndarray:
    """The Stoa's back wall: ochre plaster over a marble dado, a shop door in the middle of each bay with a red frame
    and a painted sign, and a frieze strip at the top. 14 m wide, the ground floor's height tall."""
    im = Image.new("RGB", (w, h), (226, 176, 104))
    d = ImageDraw.Draw(im)
    d.rectangle([0, int(h * 0.82), w, h], fill=MARBLE)
    d.rectangle([0, 0, w, int(h * 0.08)], fill=RED)
    meander(d, 0, int(h * 0.08), w, int(h * 0.15), (240, 230, 210), RED)
    x0, x1 = int(w * 0.34), int(w * 0.66)
    d.rectangle([x0 - 22, int(h * 0.3) - 22, x1 + 22, h], fill=RED)
    d.rectangle([x0, int(h * 0.3), x1, h], fill=(86, 52, 34))
    for k in range(1, 4):
        x = x0 + (x1 - x0) * k // 4
        d.line([(x, int(h * 0.3)), (x, h)], fill=(60, 36, 24), width=6)
    d.rectangle([int(w * 0.38), int(h * 0.19), int(w * 0.62), int(h * 0.26)], fill=BLUE)
    for x in range(int(w * 0.4), int(w * 0.6), 34):
        d.rectangle([x, int(h * 0.205), x + 18, int(h * 0.245)], fill=GOLD)
    for x in (int(w * 0.12), int(w * 0.88)):
        d.ellipse([x - 40, int(h * 0.45), x + 40, int(h * 0.62)], fill=(198, 104, 54))
        d.rectangle([x - 18, int(h * 0.38), x + 18, int(h * 0.47)], fill=(198, 104, 54))
    a = np.asarray(im, dtype=np.float32)
    return a * (1 + 0.04 * _noise(h, w, 20))[..., None]


def coffers(size: int = 256) -> np.ndarray:
    """A coffered ceiling: square sunken panels, blue with a gold star, in a marble grid, 2 by 2 to the texture."""
    im = Image.new("RGB", (size, size), MARBLE)
    d = ImageDraw.Draw(im)
    cell = size // 2
    for i in range(2):
        for j in range(2):
            x, y = i * cell, j * cell
            d.rectangle([x + 12, y + 12, x + cell - 12, y + cell - 12], fill=(206, 196, 178))
            d.rectangle([x + 22, y + 22, x + cell - 22, y + cell - 22], fill=BLUE)
            cx, cy, r = x + cell / 2, y + cell / 2, cell * 0.2
            pts = [
                (cx + np.cos(a) * (r if k % 2 == 0 else r * 0.45), cy + np.sin(a) * (r if k % 2 == 0 else r * 0.45))
                for k, a in enumerate(np.linspace(-np.pi / 2, 1.5 * np.pi, 16, endpoint=False))
            ]
            d.polygon(pts, fill=GOLD)
    return np.asarray(im, dtype=np.float32)


def seats(marble: np.ndarray, size: int = 512) -> np.ndarray:
    """A row of seats: the upper half the worn top of the seat (light), the lower half its front (a little darker,
    with the shadow under the seat's lip)."""
    m = np.asarray(Image.fromarray(marble.astype(np.uint8)).resize((size, size), Image.LANCZOS), dtype=np.float32)
    v = 1.0 - (np.arange(size) + 0.5) / size
    shade = np.where(v > 0.5, 1.06, 0.84 - 0.18 * np.exp(-(((1.0 - v) - 0.5) ** 2) / 0.002))
    shade = np.where(v <= 0.5, 0.86 - 0.22 * np.exp(-((v - 0.5) ** 2) / 0.0015), shade)
    return np.clip(m * shade[:, None, None], 0, 255)


def whitewash(size: int = 512) -> np.ndarray:
    """Whitewashed plaster in many coats, faintly blue-white with soft patches, for the walls along the roads."""
    base = np.array([240, 240, 236], np.float32)
    n = 0.035 * _noise(size, size, 22) + 0.02 * _noise(size, size, 5) + 0.015 * (RNG.random((size, size)) - 0.5)
    img = base * (1 + n)[..., None]
    img[..., 2] *= 1.01
    v = (np.arange(size) + 0.5) / size
    img *= (1 - 0.12 * np.exp(-(((v - 1.0) / 0.06) ** 2)))[:, None, None]
    return np.clip(img, 0, 255)


def lantern(size: int = 64) -> np.ndarray:
    """The warm glow of a lantern's panes behind a dark frame."""
    yy, xx = np.mgrid[0:size, 0:size] / (size - 1)
    glow = np.exp(-(((xx - 0.5) / 0.32) ** 2 + ((yy - 0.5) / 0.38) ** 2))
    img = np.array([255, 196, 104], np.float32) * (0.55 + 0.45 * glow)[..., None]
    frame = (xx < 0.08) | (xx > 0.92) | (yy < 0.08) | (yy > 0.92) | (np.abs(xx - 0.5) < 0.03)
    img[frame] = (60, 40, 26)
    return img


def vines(w: int = 1024, h: int = 256) -> Image.Image:
    """A vine row for cut-out cards: wooden posts and wire under a dense hedge of leaves with purple bunches of grapes,
    tiling along u."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for x in range(64, w, 256):
        d.rectangle([x - 6, int(h * 0.15), x + 6, h], fill=(110, 78, 46, 255))
    d.line([(0, int(h * 0.42)), (w, int(h * 0.42))], fill=(90, 90, 90, 255), width=3)
    greens = ((70, 120, 40), (92, 146, 52), (118, 166, 62), (60, 104, 36))
    for _ in range(900):
        x = RNG.uniform(0, w)
        y = RNG.uniform(h * 0.12, h * 0.72) + 10 * np.sin(x / w * 2 * np.pi * 4)
        r = RNG.uniform(10, 22)
        c = greens[int(RNG.integers(len(greens)))]
        for dx in (-w, 0, w):
            d.ellipse([x + dx - r, y - r * 0.8, x + dx + r, y + r * 0.8], fill=(*c, 255))
    for _ in range(46):
        x = RNG.uniform(0, w)
        y = RNG.uniform(h * 0.5, h * 0.72)
        for k in range(9):
            gx, gy = x + (k % 3 - 1) * 7, y + (k // 3) * 8 + abs(k % 3 - 1) * 2
            for dx in (-w, 0, w):
                d.ellipse([gx + dx - 6, gy - 6, gx + dx + 6, gy + 6], fill=(96, 40, 104, 255))
    for _ in range(300):
        x, y = RNG.uniform(0, w), RNG.uniform(h * 0.12, h * 0.72)
        d.ellipse([x - 4, y - 3, x + 4, y + 3], fill=(150, 196, 84, 255))
    return im
