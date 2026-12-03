# myoo-ignore: comments-in-file-header
"""Synthesise the beach campfire of Coconut Cove as a seamless 6 s crackle loop and write it as Ogg Vorbis.

    python3 coconut_cove_campfire.py [out.ogg]

A soft low roar of the flames flickers in strength. Over it fall tiny dry crackles at random moments, now and then in
quick clusters, a few louder pops of splitting wood and two short whistles of hissing sap.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

SECONDS = 6.0
CRACKLES_PER_SECOND = 11
CLUSTERS = 7
POPS = 5
HISSES = 2
RNG = np.random.default_rng(47)


def crackle() -> np.ndarray:
    """Tiny dry click, a millisecond or so of bright noise."""
    length = RNG.uniform(0.002, 0.008)
    low = RNG.uniform(1200, 3500)
    return filtered(burst(length + 0.01, 1 / length, RNG, attack=0.0002), "highpass", low)


def pop() -> np.ndarray:
    """Louder split of a log with a short woody ring under the snap."""
    snap = filtered(burst(0.06, 160, RNG, attack=0.0002), "highpass", 700)
    ring = partials(0.06, [(RNG.uniform(900, 1800), 0.5, 90), (RNG.uniform(2200, 3600), 0.3, 130)])
    thud = partials(0.06, [(RNG.uniform(140, 220), 0.6, 60)])
    return snap + ring + thud


def sap_hiss() -> np.ndarray:
    length = RNG.uniform(0.3, 0.55)
    t = times(samples(length))
    shape = np.sin(np.pi * t / length) ** 2
    return filtered(RNG.standard_normal(len(t)), "bandpass", [3000, 7500]) * shape


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = np.zeros(n)
    roar = band_noise(n, 40, 600, RNG, tilt=-4) * wobble(n, [2, 3, 5, 7, 11, 13], 0.25, RNG)
    loop += 0.12 * np.clip(roar, -6, 6)
    loop += 0.012 * band_noise(n, 1500, 6000, RNG) * wobble(n, [5, 9, 17], 0.3, RNG)
    for _ in range(RNG.poisson(CRACKLES_PER_SECOND * SECONDS)):
        place(loop, crackle(), RNG.uniform(0, SECONDS), 0.18 * RNG.lognormal(0, 0.6))
    for _ in range(CLUSTERS):
        start = RNG.uniform(0, SECONDS)
        for _ in range(RNG.integers(4, 11)):
            place(loop, crackle(), start + RNG.uniform(0, 0.09), 0.22 * RNG.lognormal(0, 0.5))
    for _ in range(POPS):
        place(loop, pop(), RNG.uniform(0, SECONDS), 0.35 * RNG.uniform(0.7, 1.2))
    for _ in range(HISSES):
        place(loop, sap_hiss(), RNG.uniform(0, SECONDS), 0.035)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_coconut_cove/Audio/cc_campfire.ogg", -20.0)


if __name__ == "__main__":
    main()
