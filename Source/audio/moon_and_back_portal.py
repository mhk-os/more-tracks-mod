# myoo-ignore: comments-in-file-header
"""Synthesise the hum of the portal rings of To Moon and Back as a seamless 8 s loop and write it as Ogg Vorbis.

    python3 moon_and_back_portal.py [out.ogg]

A deep electric drone swells and ebbs, two detuned voices beating slowly against each other, with a glassy shimmer of
high partials over it and a breathy rush of air through the ring. Every frequency fits a whole number of times into
the loop, so it has no seam.
"""
import numpy as np

from sfx import band_noise, finish, samples, times, wobble

SECONDS = 8.0
RNG = np.random.default_rng(61)


def tone(n: int, cycles: int, phase: float = 0.0) -> np.ndarray:
    """A sine making cycles whole periods over the loop."""
    return np.sin(2 * np.pi * cycles * np.arange(n) / n + phase)


def drone(n: int) -> np.ndarray:
    """The hum, about 55 Hz with its harmonics, and a second voice a quarter of a hertz higher, so the two beat twice
    over the loop."""
    base = round(55.0 * SECONDS)
    out = np.zeros(n)
    for k, gain in ((1, 1.0), (2, 0.55), (3, 0.3), (4, 0.18), (6, 0.08)):
        out += gain * (tone(n, base * k, RNG.uniform(0, 6.3)) + 0.8 * tone(n, base * k + 2 * k, RNG.uniform(0, 6.3)))
    return out * wobble(n, [1, 2, 3], 0.18, RNG)


def shimmer(n: int) -> np.ndarray:
    """Glassy partials high up, each fading in and out on its own slow cycle."""
    out = np.zeros(n)
    for f in (880.0, 1320.0, 1760.0, 2640.0, 3520.0):
        cycles = round(f * RNG.uniform(0.98, 1.02) * SECONDS)
        out += tone(n, cycles) * (0.5 + 0.5 * tone(n, int(RNG.integers(1, 5)), RNG.uniform(0, 6.3))) ** 2
    return out / 5


def render() -> np.ndarray:
    n = samples(SECONDS)
    t = times(n)
    loop = 0.5 * drone(n)
    loop += 0.12 * shimmer(n)
    loop += 0.05 * band_noise(n, 3000, 9000, RNG) * wobble(n, [3, 5, 7], 0.4, RNG)
    rush = band_noise(n, 200, 1800, RNG, tilt=-3) * (0.6 + 0.4 * np.sin(2 * np.pi * t / SECONDS) ** 2)
    loop += 0.1 * rush
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_moon_and_back/Audio/mb_portal.ogg", -20.0)


if __name__ == "__main__":
    main()
