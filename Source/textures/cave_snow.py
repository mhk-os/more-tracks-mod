# myoo-ignore: comments-in-file-header
"""Packed snow with seams of glacial ice or snow crystals under the surface."""
import numpy as np
from PIL import Image, ImageDraw

import texlib as tx


def glacier(snow: np.ndarray, ice: np.ndarray) -> np.ndarray:
    """Fracture lines break through the wind-scoured snow towards the walls."""
    h, w = snow.shape[:2]
    y, x = np.mgrid[:h, :w]
    phase = y * (2 * np.pi / h)
    scour = np.abs(2 * x / w - 1) + 0.19 * np.sin(phase * 3 + x / 43) + 0.14 * np.cos(phase * 7 - x / 31)
    reveal = tx.smooth(np.clip((scour - 0.1) * 1.4 + (ice[..., 0] - 140) / 170, 0, 1))[..., None]
    tile = snow * (1 - reveal) + ice * [0.52, 0.89, 1.04] * reveal
    paint = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(paint)
    for seam in (((0, 92), (65, 138), (132, 133), (187, 184), (245, 196), (297, 241)),
                 ((132, 133), (146, 98), (187, 76)), ((65, 138), (47, 166), (57, 198)),
                 ((512, 419), (410, 395), (364, 350), (258, 334), (196, 297), (146, 290)),
                 ((364, 350), (374, 292), (345, 251)), ((410, 395), (356, 420), (316, 416)),
                 ((512, 77), (421, 115), (399, 156)), ((0, 377), (91, 405), (125, 448))):
        for i, (a, b) in enumerate(zip(seam, seam[1:])):
            width = 2 * (len(seam) - i)
            draw.line((a, b), (244, 255, 255, 214), width=width + 4)
            draw.line((a, b), (21, 97, 159, 181), width=width)
            draw.line((a, b), (76, 222, 255, 210), width=width // 2)
    return _inlay(tile, paint)


def polar(snow: np.ndarray, ice: np.ndarray) -> np.ndarray:
    """Six-armed frost rosettes in the coloured ribbons of the polar lights."""
    h, w = snow.shape[:2]
    y, x = np.mgrid[:h, :w]
    phase = y * (2 * np.pi / h)
    ribbon = np.sin(phase + x / 60 + 0.65 * np.cos(phase * 2))
    tint = np.stack([0.75 + 0.2 * ribbon, 0.84 - 0.15 * ribbon, np.ones_like(ribbon)], -1)
    tile = (snow * 0.63 + ice * 0.37) * tint
    paint = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(paint)
    for x, y, radius in ((104, 120, 66), (380, 211, 85), (226, 383, 56), (64, 330, 32), (439, 448, 38), (263, 65, 24)):
        for width, colour in ((0.21, (46, 99, 174, 177)), (0.105, (250, 255, 255, 245))):
            for i in range(6):
                angle = i * np.pi / 3 + x / 123
                dx, dy = radius * np.cos(angle), radius * np.sin(angle) * 0.7
                pen = max(2, round(width * radius))
                draw.line((x, y, x + dx, y + dy), colour, pen)
                for side in (-1, 1):
                    draw.line((x + dx * 0.48, y + dy * 0.48, x + dx * 0.74 - side * dy * 0.4,
                               y + dy * 0.74 + side * dx * 0.196), colour, pen)
    return _inlay(tile, paint)


def _inlay(tile: np.ndarray, paint: Image.Image) -> np.ndarray:
    ink = np.asarray(paint)
    opacity = ink[..., 3:] / 255
    return tile * (1 - opacity) + ink[..., :3] * opacity
