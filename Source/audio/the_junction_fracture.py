# myoo-ignore: comments-in-file-header
"""A distant tearing sound followed by stone impacts. Both are one-shots."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times

ROOT = "Tracks/moretracks_the_junction/Audio/jx_"


def make():
    rng = np.random.default_rng(59146)
    n = samples(5.5)
    t = times(n)
    crack = filtered(burst(.54, 18, rng), "bandpass", [290, 3300])
    low = band_noise(n, 29, 143, rng, -2.4) * np.exp(-.94 * t) * (1 - np.exp(-14 * t))
    shear = np.sin(np.pi * 2 * (124 * t + 142 * (1 - np.exp(-5 * t))))
    tear = low + shear * .18 * np.exp(-1.35 * t)
    for delay, gain in ((0, 4), (.071, 2), (.312, 2.4), (.9, 1.1), (1.7, .61), (2.31, .3)):
        place(tear, crack, delay, gain)
    finish(tear * np.clip((5.5 - t) * 3, 0, 1), ROOT + "fracture.ogg", -19)

    hit = partials(1.7, [(51, 1.1, 7), (93, .76, 11), (156, .4, 8), (470, .11, 6), (733, .12, 14)])
    hit += filtered(burst(1.7, 8, rng), "lowpass", 940) * 3.8
    for i in range(9):
        grit = filtered(burst(.25, 27, rng), "bandpass", [600, 4400])
        place(hit, grit, .07 + rng.uniform(.0, .66), .63 / (i + 1))
    finish(hit, ROOT + "impact.ogg", -18)


if __name__ == "__main__":
    make()
