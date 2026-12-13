# myoo-ignore: comments-in-file-header
"""One-shot trap sounds aligned to the race clock, and a continuous cascade for the spillway and cistern."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

OUT = 'Tracks/moretracks_scorpion_dungeon/Audio/sp_'


def _echo(sound: np.ndarray) -> np.ndarray:
    hall = sound.copy()
    for delay, gain in ((0.073, 0.27), (0.164, 0.14), (0.237, 0.12), (0.367, 0.07)):
        k = samples(delay)
        hall[k:] += gain * sound[:-k]
    return hall


def _claw(rng: np.random.Generator) -> np.ndarray:
    # Released at 0.65 s. The first strike is at 1.45 s and the rebound at 1.57 s.
    sound = np.zeros(samples(3.0))
    catch = partials(0.39, [(264, 0.31, 14), (680, 0.24, 23), (1790, 0.11, 34)])
    for t in (0.02, 0.12, 0.18):
        place(sound, catch, t)
    t = times(samples(0.69))
    grind = filtered(rng.standard_normal(len(t)), 'bandpass', [180, 1300])
    place(sound, grind * np.sin(np.pi * t / 0.69)**2, 0.17, 0.55)
    crash = partials(1.3, [(61, 1, 6), (119, 0.76, 11), (344, 0.34, 8), (843, 0.17, 11), (1513, 0.16, 13)])
    crash += filtered(burst(1.3, 19, rng), 'lowpass', 4800)
    place(sound, crash, 0.8)
    place(sound, crash, 0.92, 0.41)
    t = times(samples(0.78))
    rasp = band_noise(len(t), 120, 600, rng) * (1 + 0.5 * np.sin(102 * t))
    place(sound, rasp * np.sin(np.pi * t / 0.78)**2, 1.45, 0.13)
    place(sound, catch, 2.16, 0.55)
    return _echo(sound)


def _swing(rng: np.random.Generator) -> np.ndarray:
    # The first and second nadirs are at 1.1 and 3.3 s, measured from the beginning of the cycle.
    sound = np.zeros(samples(3.98))
    for i, t0 in enumerate((0.05, 2.25)):
        t = times(samples(1.24))
        ring = partials(0.8, [(201, 0.44, 9), (377, 0.23, 12), (1161 + i * 20, 0.16, 8)])
        place(sound, ring, t0)
        air = band_noise(len(t), 154, 1610, rng, -2.4)
        hum = np.sin(2 * np.pi * (390 * t - 91 * t**2))
        place(sound, (air + 0.49 * hum) * np.exp(-((t - 0.67) / 0.215)**2), t0, 0.43)
        place(sound, ring, t0 + 1.03, 0.64)
    return _echo(sound)


def _falls(rng: np.random.Generator) -> np.ndarray:
    n = samples(6)
    roar = band_noise(n, 76, 730, rng, -1) * wobble(n, [1, 3, 7], 0.11, rng)
    roar += 0.53 * band_noise(n, 620, 5600, rng, -2) * wobble(n, [3, 5, 13, 17], 0.15, rng)
    for t in rng.uniform(0, 6, 95):
        splash = filtered(burst(0.27, 21, rng, 0.012), 'bandpass', [770, 3500])
        place(roar, splash, t, rng.uniform(0.6, 1.5))
    return roar


if __name__ == '__main__':
    rng = np.random.default_rng(4137)
    for stem, render, target in (('claw', _claw, -18), ('swing', _swing, -19), ('falls', _falls, -23)):
        finish(render(rng), OUT + stem + '.ogg', target)
