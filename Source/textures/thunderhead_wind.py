# myoo-ignore: comments-in-file-header
"""Translucent streamers blown along Thunderhead's gust ribbons, with +V downwind."""
from pathlib import Path

import numpy as np

import texlib as tx


def make(out: Path) -> None:
    """Paint tapered white crests with a soft turquoise wake and clear space between gusts."""
    y, x = np.ogrid[:512, :128]
    u = (x + .5) / 128
    v = 1 - (y + .5) / 512
    core = np.zeros((512, 128))
    mist = np.zeros_like(core)
    for start, length, offset, radius, bend in ((.09, .64, .48, .096, .09), (.32, .35, .76, .039, .05),
                                                (.63, .28, .22, .051, -.08), (.86, .19, .57, .042, -.04)):
        t = np.minimum((v - start) % 1 / length, 1)
        arc = u - offset - bend * np.sin(t * np.pi * 1.5)
        taper = t**2 * (1 - t)**.5 * 3.49
        width = radius * taper + .004
        np.maximum(core, taper * np.exp(-(arc / width)**2), out=core)
        np.maximum(mist, taper * np.exp(-(arc / (2.1 * width))**2), out=mist)
    rgb = [84, 220, 245] + core[..., None] * [171, 35, 10]
    tx.save(np.dstack((rgb, 182 * core + 69 * mist)), out / 'th_gust.png')
