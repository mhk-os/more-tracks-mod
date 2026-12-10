# myoo-ignore: comments-in-file-header
"""Synthesise one gift-wrapping stomper of the North Pole as a seamless 3.2 s loop and write it as Ogg Vorbis.

    python3 north_pole_stomp.py [out.ogg]

The loop is one stomp cycle of the press (north_pole_factory.PERIOD). The raised press idles with a quiet motor whine,
drops with a short whoosh, lands on the belt with a heavy thump and a steel clang, and rises again on a long hiss of
air. Its timing follows the press head's keys: the drop at 1.4 s, the landing at 1.65 s, the rise from 2.3 s.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

SECONDS = 3.2
DROP, LAND, RISE = 1.4, 1.65, 2.3
RNG = np.random.default_rng(1206)


def whoosh(length: float) -> np.ndarray:
    t = times(samples(length))
    shape = np.sin(np.pi * t / length) ** 2 * (t / length)
    return filtered(RNG.standard_normal(len(t)), "bandpass", [300, 2500]) * shape


def thump() -> np.ndarray:
    """The press landing: a deep thud, a click of the impact and the frame ringing."""
    t = times(samples(0.9))
    sweep = np.sin(2 * np.pi * (70 * t - 18 * t * t)) * np.exp(-t * 9)
    click = filtered(burst(0.9, 90, RNG, attack=0.0003), "lowpass", 3000)
    ring = partials(0.9, [(310, 0.35, 7), (742, 0.25, 9), (1270, 0.18, 12), (2190, 0.1, 16)])
    return 1.3 * sweep + 0.5 * click + ring


def air(length: float) -> np.ndarray:
    t = times(samples(length))
    shape = np.minimum(1.0, t / 0.03) * np.exp(-t * 2.2)
    return filtered(RNG.standard_normal(len(t)), "bandpass", [1800, 8000]) * shape


def render() -> np.ndarray:
    n = samples(SECONDS)
    t = times(n)
    loop = 0.025 * np.sin(2 * np.pi * 120 * t) * wobble(n, [1, 2], 0.2, RNG)
    loop += 0.015 * band_noise(n, 80, 600, RNG)
    place(loop, whoosh(LAND - DROP + 0.05), DROP, 0.16)
    place(loop, thump(), LAND, 0.55)
    place(loop, air(SECONDS - RISE), RISE, 0.09)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_north_pole/Audio/np_stomp.ogg", -18.0)


if __name__ == "__main__":
    main()
