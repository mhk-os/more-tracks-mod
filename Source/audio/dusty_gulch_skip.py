# myoo-ignore: comments-in-file-header
"""A mine skip's iron wheels rattling over rail joints and the crossing bell beside it."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples


def render() -> np.ndarray:
    """Mix the two axles and the beats between the bell's nearly matching partials."""
    rng = np.random.default_rng(42)
    loop = np.zeros(samples(6))
    roll = band_noise(samples(2.5), 130, 580, rng)
    fade = np.linspace(0, 1, samples(0.06))
    roll[:len(fade)] *= fade
    roll[-len(fade):] *= fade[::-1]
    place(loop, roll, 0, 0.045)
    bell = partials(1.7, [(685, 0.46, 3.8), (689, 0.38, 4), (1757, 0.29, 6), (2830, 0.18, 12)])
    knock = partials(0.12, [(156, 0.8, 24), (532, 0.55, 42), (2083, 0.3, 61)])
    for i in range(8):
        if i % 2 == 0:
            place(loop, bell, i / 3)
        for offset in (0, 0.13):
            grit = filtered(burst(0.12, 88, rng), "highpass", 950)
            place(loop, knock + grit * 0.5, i / 3 + offset, rng.uniform(0.33, 0.58))
    return loop


if __name__ == "__main__":
    finish(render(), "Tracks/moretracks_dusty_gulch/Audio/dg_skip.ogg", -22)
