# myoo-ignore: comments-in-file-header
"""Synthesise the cicadas in the olive grove of Ancient Greece as a seamless 10 s loop and write it as Ogg Vorbis.

    python3 ancient_greece_cicadas.py [out.ogg]

A steady far chorus of buzzing from the trees all round, and over it a few nearby cicadas, each singing a phrase of
some seconds that swells in, buzzes in fast pulses at its own pitch and pulse rate, and stops.
"""

import numpy as np

from sfx import band_noise, finish, place, samples, times, wobble

SECONDS = 10.0
SINGERS = 7
RNG = np.random.default_rng(29)


def whole(rate: float) -> float:
    """The rate nearest to rate that fits a whole number of cycles into the loop, so the loop has no seam."""
    return max(1.0, round(rate * SECONDS)) / SECONDS


def phrase() -> np.ndarray:
    """One cicada's song: a narrow band of buzzing noise chopped into fast pulses, swelling in and stopping short."""
    length = RNG.uniform(2.0, 4.5)
    n = samples(length)
    t = times(n)
    centre = RNG.uniform(4200, 6800)
    buzz = band_noise(n, centre * 0.85, centre * 1.15, RNG)
    pulse = 0.5 + 0.5 * np.sin(2 * np.pi * RNG.uniform(90, 180) * t)
    shape = np.minimum(1.0, t / RNG.uniform(0.5, 1.2)) * np.minimum(1.0, (length - t) / 0.08)
    return buzz * pulse**3 * shape


def render() -> np.ndarray:
    n = samples(SECONDS)
    t = times(n)
    loop = np.zeros(n)
    chorus = band_noise(n, 3800, 7500, RNG) * (0.6 + 0.4 * np.sin(2 * np.pi * whole(140.0) * t) ** 2)
    loop += 0.05 * chorus * wobble(n, [1, 2, 3], 0.25, RNG)
    for _ in range(SINGERS):
        place(loop, phrase(), RNG.uniform(0, SECONDS), 0.16 * RNG.uniform(0.5, 1.0))
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_ancient_greece/Audio/ag_cicadas.ogg", -24.0)


if __name__ == "__main__":
    main()
