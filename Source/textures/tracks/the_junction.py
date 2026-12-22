# myoo-ignore: comments-in-file-header
"""The Junction. Four painted panoramas and the eclipsed sky outside the gates."""
from math import cos, sin, tau
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import texlib as tx

SIZE = 512


def _gear(pen: ImageDraw.ImageDraw, x: int, y: int, colour: str) -> None:
    for i in range(10):
        a = i * tau / 10
        pen.polygon([(x + u*cos(a) - v*sin(a), y + u*sin(a) + v*cos(a))
                     for u, v in ((42, -10), (67, -10), (67, 10), (42, 10))], colour)
    pen.circle((x, y), 53, outline=colour, width=17)
    pen.circle((x, y), 17, colour)


def _chimneys(pen: ImageDraw.ImageDraw, cx: int, side: int, colour: str) -> None:
    for n, y in enumerate((108, 72, 90)):
        x = cx + side*(n-1)*59
        pen.rectangle((x-19, y, x+19, 178), colour)
        pen.rectangle((x-19, y+15, x+19, y+26), "#16152d")
        for dx, dy, r in ((0, 17, 10), (16, 31, 14), (39, 36, 10)):
            pen.circle((x + side*dx, y-dy), r, "#88b442")


def _signs(coral: Image.Image, jelly: Image.Image) -> np.ndarray:
    """Station, four outward gates, last return and intermediate returns, in mesh UV order."""
    colours = ("#f8deb4", "#ffd467", "#c5ff39", "#63ffff", "#ffa76d", "#fff4d8", "#ccacff")
    ink = "#16152d"
    sheet = Image.new("RGB", (1024, 224 * len(colours)), ink)
    for i, colour in enumerate(colours):
        plate = Image.new("RGB", (1024, 224), ink)
        pen = ImageDraw.Draw(plate)
        pen.rounded_rectangle((8, 9, 1015, 215), 24, "#29284a", colour, 7)
        for side in (-1, 1):
            # Paired flashes frame the destination, never pointing off the road.
            for x in (350, 423):
                pen.polygon([(512 + side*(x+u), y) for u, y in
                             ((4, 40), (54, 40), (8, 112), (54, 184), (4, 184), (-42, 112))], colour)
            cx = 512 + side*205
            if i == 1:  # Stepped temples
                for n in range(5):
                    w, y = 93 - n*16, 158 - n*22
                    pen.rectangle((cx-w, y, cx+w, y+17), colour)
                pen.rectangle((cx-26, 42, cx+26, 84), colour)
                pen.rectangle((cx-10, 52, cx+10, 86), ink)
            elif i == 2:
                _chimneys(pen, cx, side, colour)
            elif i == 3:
                plant = coral if side == 1 else coral.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                plate.paste(plant, (cx-85, 30), plant)
                for x, y, r in ((109, 66, 13), (125, 111, 7), (282, 50, 9)):
                    pen.circle((512 + side*x, y), r, outline=colour, width=4)
            elif i == 4:
                _gear(pen, cx, 112, colour)
            elif i == 5:
                for cell in range(24):
                    row, col = divmod(cell, 6)
                    x, y = cx-102 + col*34, 44 + row*34
                    pen.rectangle((x, y, x+33, y+33), colour if (row+col) % 2 else ink)
            else:
                for x, y, r in ((153, 71, 27), (211, 138, 47), (283, 66, 20)):
                    px = 512 + side*x
                    pen.polygon([(px-r, y), (px, y-r), (px+r, y), (px, y+r)], colour)
                    pen.polygon([(px-r, y), (px, y-r), (px, y+r)], "#8464da")

        if i in (0, 1, 6):
            for j in range(16):
                a = j * tau / 16
                pen.line([(512 + cos(a)*r, 112 + sin(a)*r) for r in (74, 91)], colour, 9)
            pen.circle((512, 112), 64, colour)
            if i == 0:
                pen.polygon([(512, 56), (528, 96), (570, 112), (528, 128),
                             (512, 168), (496, 128), (454, 112), (496, 96)], ink)
            elif i == 6:
                pen.circle((519, 106), 57, ink)
        elif i == 2:
            pen.polygon([(482, 39), (542, 39), (542, 83), (601, 184), (423, 184), (482, 83)], ink, colour, 8)
            pen.rectangle((471, 32, 553, 47), colour)
            pen.polygon([(477, 121), (546, 121), (571, 165), (453, 165)], colour)
            for x, y, r in ((509, 99, 10), (525, 72, 7), (525, 141, 13)):
                pen.circle((x, y), r, ink if y > 120 else colour)
        elif i == 3:
            plate.paste(jelly, (420, 20), jelly)
        elif i == 4:
            pen.circle((512, 112), 87, "#fff2bc", colour, 9)
            for j in range(12):
                a = j * tau / 12
                pen.circle((512 + 63*cos(a), 112 + 63*sin(a)), 5, ink)
            pen.line([(478, 89), (512, 112), (556, 77)], ink, 11)
            pen.circle((512, 112), 10, "#de532b")
        else:
            # The station's compass rose inside a roofed arch marks the last return.
            pen.polygon([(411, 103), (512, 30), (613, 103), (577, 103),
                         (577, 183), (447, 183), (447, 103)], colour)
            pen.polygon([(512, 71), (524, 108), (563, 119), (524, 130),
                         (512, 168), (500, 130), (461, 119), (500, 108)], "#8464da")
        sheet.paste(plate, (0, i*224))
    return np.asarray(sheet)


def _edge(tile: np.ndarray, color: tuple, hazard: bool = False) -> np.ndarray:
    """Inlay along each edge. On the stamping floor the inlay breaks into black warning teeth."""
    out = tile.copy()
    y, x = np.indices(tile.shape[:2])
    e = np.minimum(x, SIZE - 1 - x)
    out[e < 39] *= .44
    out[(e < 25) & (e > 6)] = color
    out[(e > 32) & (e < 36)] = color
    if hazard:
        out[(e < 29) & ((y + e) % 64 < 32)] = [42, 33, 54]
    return out


def _fade(out: Path, stem: str, tile: np.ndarray) -> None:
    tx.save(np.dstack((tile, tx.blob_alpha(SIZE, SIZE, 31))), out / f"jx_{stem}.png")


def _skies(src: Path, out: Path) -> None:
    # Keep the fissure and the black lower hemisphere even in the rain.
    sky = tx.sky(src)
    y, x = np.indices(sky.shape[:2], dtype=np.float32)
    # Equirectangular from +Z towards +X. Keep the eclipse over the eastern departure rail.
    azimuth = (x / sky.shape[1] - .246) * tau
    altitude = (.5 - y / sky.shape[0]) * np.pi
    radius = np.hypot(azimuth * .96, altitude - .26)
    corona = np.exp(-np.abs(radius - .152) * 24)
    flare = 1 + .26 * np.sin(17 * np.arctan2(altitude - .26, azimuth))
    day = tx.tone(sky, .24, 0) * (.79, .67, 1.01) + (9, 10, 18)
    day += np.exp(-np.square(altitude / .18))[..., None] * (20, 19, 26)
    day += (corona * flare)[..., None] * (207, 123, 51)
    day[radius < .148] = (6, 6, 12)
    tx.save(day, out / "jx_sky.jpg")
    night = tx.night_sky(day) * .39 + day.repeat(2, 0).repeat(2, 1) * (.49, .46, .61)
    rain = tx.rain_sky(day, .19) + day * (.58, .62, .71)
    tx.save(night, out / "Sky/jx_sky_night.png")
    tx.save(rain, out / "Sky/jx_sky_rain_day.png")
    tx.save(night * .68 + (9, 6, 14), out / "Sky/jx_sky_rain_night.png")


def _hills(sky: np.ndarray, name: str, x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Distant foothills silhouette and seal the panorama below the horizon at steep racing grades."""
    colors = {"sun": ((238, 171, 106), (186, 98, 56)),
              "gear": ((142, 71, 84), (66, 40, 58)),
              "smog": ((112, 132, 49), (49, 64, 32))}
    far, near = colors[name]
    sky[h < .061 + .042 * np.sin(x * 7) + .022 * np.cos(x * 18) + .017 * np.sin(x * 39)] = far
    sky[h < .032 + .017 * np.cos(x * 11) + .024 * np.sin(x * 29)] = near
    sky *= np.clip(1 + h * .65, .43, 1)[..., None]
    return sky


def _panorama(out: Path, name: str, day: np.ndarray) -> None:
    """Retain the silhouette of each skyline through a change in weather or time of day."""
    stem = f"jx_{name}_sky"
    tx.save(day, out / f"{stem}.jpg")
    if name == "reef":
        # No stars or rain penetrate the water.
        tx.save(day * (.21, .39, .58), out / f"Sky/{stem}_night.png")
        return
    night = .57 * tx.night_sky(day) + day.repeat(2, 0).repeat(2, 1) * (.22, .21, .26)
    tx.save(night, out / f"Sky/{stem}_night.png")
    tx.save(.51 * day + tx.rain_sky(day, .34), out / f"Sky/{stem}_rain_day.png")
    tx.save(.73 * night + (6, 8, 12), out / f"Sky/{stem}_rain_night.png")


def _ocean(x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """Wave lenses at the surface, shafts of refracted light and distant shoals of fish."""
    depth = np.clip((h + .13) / 1.65, 0, 1)
    ocean = np.array((3, 32, 89)) + depth[..., None] ** .61 * (35, 182, 146)
    surface = np.sin(h * 28 + 2 * np.sin(x * 13 + h * 5)) + np.cos(x * 27 + h * 3)
    caustic = np.exp(-15 * (surface + .29 * np.sin(x * 42)) ** 2)
    beams = (.5 + .5 * np.sin(12 * x + 2 * h + np.cos(x * 5))) ** 5
    ocean += (beams * np.sqrt(depth) * (1 - depth))[..., None] * (68, 128, 127)
    ocean += (caustic * depth ** 2)[..., None] * (116, 95, 78)
    ocean += (depth ** 8)[..., None] * (105, 47, 21)
    image = Image.fromarray(np.uint8(np.clip(ocean, 0, 255)))
    pen = ImageDraw.Draw(image)
    rng = np.random.default_rng(815)
    for cx, cy in ((130, 206), (480, 183), (860, 159)):
        for _ in range(24):
            u, v = rng.normal((cx, cy), (37, 10))
            s = rng.uniform(.48, 1.16)
            pen.polygon([(u + s * dx, v + s * dy) for dx, dy in
                         ((-6, -2), (-2, 0), (1, -2), (6, 0), (1, 2), (-2, 1), (-6, 3))], (14, 89, 134))
    return np.asarray(image, dtype=np.float32)


def _turret(pen, x, y, ink, layer) -> None:
    pen.rectangle((x - 9, y, x + 9, 266), ink)
    pen.polygon(((x - 15, y), (x, y - 25), (x + 15, y)), ink)
    if layer == 0:
        for j in range(12):
            a = tau * j / 12
            pen.polygon([(x + dx * cos(a) - dy * sin(a), y + dy * cos(a) + dx * sin(a))
                         for dx, dy in ((15, -2), (22, -2), (22, 2), (15, 2))], ink)
        pen.ellipse((x - 18, y - 18, x + 18, y + 18), outline=ink, width=4)
    pen.ellipse((x - 4, y - 3, x + 4, y + 5), (243, 163, 99))


def _industrial(sky: np.ndarray, clock: bool) -> np.ndarray:
    """Draw the silhouettes of remote stills and smoke stacks or the wheels atop clock towers."""
    image = Image.fromarray(np.uint8(np.clip(sky, 0, 255)))
    pen = ImageDraw.Draw(image)
    rng = np.random.default_rng(605)
    for layer in range(2):
        ink = ((157, 84, 86), (86, 45, 70))[layer] if clock else ((113, 139, 43), (55, 74, 36))[layer]
        for x in range(24, 1000, 52):
            y = int(rng.integers(190, 245)) + 6 * layer
            if clock:
                _turret(pen, x, y, ink, layer)
            else:
                pen.polygon([(x + dx, y + dy) for dx, dy in
                             ((-18, 83), (-9, 21), (-14, 0), (14, 0), (9, 21), (18, 83))], ink)
                pen.rectangle((x + 16, y - 12, x + 19, 266), ink)
                pen.rectangle((x + 16, y - 8, x + 19, y - 5), (215, 240, 65))
    return np.asarray(image, dtype=np.float32)


def _world_skies(img, out: Path) -> None:
    y, u = np.indices((512, 1024), dtype=np.float32)
    x, h = u * tau / 1024, (.5 - y / 512) * np.pi
    # Put the horizon of each painted cloud band at the equator, not the south pole.
    def clouds(name):
        return tx.sky(img("tex_" + name + "_sky"))[np.minimum(511, (y * 1.91).astype(int)), u.astype(int)]

    sun = clouds("fr") * (1.12, .98, .86)
    radius = np.hypot((x - 1.4) * .93, h - .37)
    sun += np.exp(-4.5 * radius)[..., None] * (176, 112, 62)
    sun[radius < .094] = (255, 254, 211)
    _panorama(out, "sun", _hills(sun, "sun", x, h))
    smog = tx.tone(clouds("sp"), .2, 0) * (1.16, 1.24, .38) + (22, 36, 13)
    _panorama(out, "smog", _hills(_industrial(smog, False), "smog", x, h))
    _panorama(out, "reef", _ocean(x, h))
    sunset = clouds("dg") * (.96, .55, .55) + (73, 11, 23)
    _panorama(out, "gear", _hills(_industrial(sunset, True), "gear", x, h))


def make(img, bands, out: Path) -> None:
    def tile(name: str) -> np.ndarray:
        return tx.crossfade_tile(tx.load(img(f"tex_jx_{name}"), SIZE))

    _skies(img("tex_jx_sky"), out)
    _world_skies(img, out)
    basalt = tile("basalt")
    road = tx.tone(tile("road"), .21, .06)
    brass = tx.tone(tx.mirror_tile(tx.load(img("tex_jx_brass"), SIZE)), .92, .08)
    ruin = tx.tone(tile("ruin"), .64, .08)
    reef = tile("reef")
    flags = tx.crossfade_tile(tx.load(img("tex_ag_flagstones"), SIZE))
    beach = tx.crossfade_tile(tx.load(img("tex_cc_sand"), SIZE))
    tar = tx.crossfade_tile(tx.load(img("tex_mb_road"), SIZE))
    rift = tx.tone(tile("rift"), .23, .02) * (.95, .76, 1.16)
    tx.save(basalt * 1.15, out / "jx_basalt.jpg")
    tx.save(road, out / "jx_road.jpg")
    tx.save(brass, out / "jx_brass.jpg")
    tx.save(ruin * (1.06, .94, .72), out / "jx_ruin.jpg")
    tx.save(rift, out / "jx_rift.jpg")
    tx.save(_edge(brass, (224, 159, 87), True), out / "jx_tread.jpg")
    tx.save(tx.tone(ruin, .06, .47), out / "jx_enamel.jpg")
    _fade(out, "runway", _edge(road * (.65, .64, .77), (197, 149, 98)))
    _fade(out, "cinder", tx.tone(basalt, .58, 0) * 1.44 + road * .27)
    tx.save(flags * (1.1, 1.02, .87), out / "jx_sun.jpg")
    _fade(out, "dune", beach * (1.02, .88, .69))
    tx.save(beach * (.91, .66, .52), out / "jx_ochre.jpg")
    y, x = np.mgrid[:SIZE, :SIZE] / SIZE
    cells = np.sin(tau * (4 * x + .21 * np.cos(tau * y))) + np.cos(tau * (6 * y + .33 * np.sin(tau * x)))
    light = np.exp(-18 * cells ** 2)[..., None]
    _fade(out, "sand", reef * (.47, .93, 1.39) + light * (46, 67, 87))
    tx.save(beach * (.67, 1, 1.34) + light * (27, 35, 43), out / "jx_shoal.jpg")
    tx.save(reef * (.21, .58, 1.21) + light * (39, 61, 80), out / "jx_lagoon.jpg")
    tx.save(road * (.38, 1.05, 1.34) + light * (31, 51, 53), out / "jx_mosaic.jpg")
    slime = light * (106, 136, 12) + (64, 115, 7)
    tx.save(slime + light ** .15 * (47, 21, 13), out / "jx_sludge.jpg")
    tx.save(basalt * (1.21, 1.31, .49) + slime * .57, out / "jx_sulphur.jpg")
    _fade(out, "silt", beach * (.62, .77, .29) + slime * .22)
    tx.save(_edge(tar * (.91, .94, .71), (191, 224, 36), True), out / "jx_bitumen.jpg")
    grating = road * (.61, .73, .49)
    holes = ((x * 24) % 1 < .5) & ((y * 12) % 1 < .69)
    grating[holes] = slime[holes] * .53
    tx.save(_edge(grating, (202, 240, 61), True), out / "jx_grate.jpg")
    verdigris = tx.tone(brass, .15, .12) * (.48, .92, .88)
    _fade(out, "patina", _edge(verdigris, (223, 158, 77)))
    tx.save(_edge(ruin * (1.03, .86, .65), (121, 61, 32)), out / "jx_ivory.jpg")
    tx.save(brass * (.64, .69, .81), out / "jx_foundry.jpg")
    ring = np.clip((1 - y) * 1.1, 0, 1) ** 2
    tx.save(rift * ring[..., None], out / "jx_prism.jpg")
    dust = np.sin(np.pi * y) ** 4 * (1 + .65 * np.cos(8 * np.pi * x + 3 * y))
    tx.save(rift * dust[..., None] * .64, out / "jx_mist.jpg")
    band = (y * 3 - abs(x - .5) * 1.8) % 1
    arrow = np.where((band < .5)[..., None], (255, 222, 169), (76, 66, 103))
    tx.save(arrow * (.68 + .32 * np.sin(x * np.pi))[..., None], out / "jx_speed.jpg")
    icons = {}
    for name in ("clock", "coral", "jelly"):
        a = tx.alpha_crop(img(f"tex_jx_{name}"))
        a[..., :3] = tx.tone(a[..., :3], .9, .06)
        card = tx.fit(a, 256 if name == "clock" else 512, 512)
        tx.cutout(card, out / f"jx_cut_{name}.png")
        if name != "clock":
            size = 170 if name == "coral" else 184
            icons[name] = card.resize((size, size), Image.Resampling.LANCZOS)
    tx.save(_signs(icons["coral"], icons["jelly"]), out / "jx_signs.jpg")
