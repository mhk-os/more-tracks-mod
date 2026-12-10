# myoo-ignore: comments-in-file-header
"""Synthesise the fire in the bronze braziers of Ancient Greece as a seamless 6 s loop and write it as Ogg Vorbis.

    python3 ancient_greece_brazier.py [out.ogg]

The scene gives every fire of the layout's campfires this sound (<prefix>_campfire.ogg). A brazier burns charcoal and
a few logs in a small bowl, so its roar is quieter and breathier than a bonfire's, with soft ticks of glowing coal,
small crackles and now and then a log settling with a dull knock.
"""

import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, wobble

SECONDS = 6.0
TICKS_PER_SECOND = 7
CRACKLES = 14
KNOCKS = 2
RNG = np.random.default_rng(83)


def tick() -> np.ndarray:
    """A coal ticking as it glows, a short bright click."""
    length = RNG.uniform(0.002, 0.006)
    return filtered(burst(length + 0.01, 1 / length, RNG, attack=0.0002), "highpass", RNG.uniform(2500, 5000))


def crackle() -> np.ndarray:
    """A small crackle of burning wood, a few clicks in quick succession."""
    out = np.zeros(samples(0.08))
    for _ in range(RNG.integers(2, 6)):
        place(out, tick(), RNG.uniform(0, 0.06), RNG.uniform(0.5, 1.0))
    return out


def knock() -> np.ndarray:
    """A log settling in the bronze bowl: a dull thud with a faint metallic ring."""
    thud = partials(0.25, [(RNG.uniform(110, 160), 0.6, 30)])
    ring = partials(0.25, [(RNG.uniform(620, 760), 0.08, 18), (RNG.uniform(1500, 1700), 0.04, 25)])
    out = thud + ring
    hit = filtered(burst(0.05, 120, RNG), "lowpass", 900)
    out[: len(hit)] += 0.3 * hit
    return out


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = np.zeros(n)
    roar = band_noise(n, 60, 900, RNG, tilt=-3) * wobble(n, [3, 4, 7, 11, 13], 0.3, RNG)
    loop += 0.09 * np.clip(roar, -6, 6)
    loop += 0.01 * band_noise(n, 2000, 7000, RNG) * wobble(n, [5, 9, 17], 0.35, RNG)
    for _ in range(RNG.poisson(TICKS_PER_SECOND * SECONDS)):
        place(loop, tick(), RNG.uniform(0, SECONDS), 0.12 * RNG.lognormal(0, 0.5))
    for _ in range(CRACKLES):
        place(loop, crackle(), RNG.uniform(0, SECONDS), 0.2 * RNG.lognormal(0, 0.4))
    for _ in range(KNOCKS):
        place(loop, knock(), RNG.uniform(0, SECONDS), 0.3)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_ancient_greece/Audio/ag_campfire.ogg", -21.0)


if __name__ == "__main__":
    main()
