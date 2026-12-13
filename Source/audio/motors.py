"""Cable ratchet at the Alpine sawmill and the electric whirr of the relay rovers."""
import numpy as np

from sfx import band_noise, finish, partials, place, samples, times


def winch() -> np.ndarray:
    rng = np.random.default_rng(413)
    t = times(samples(6))
    load = 0.55 + 0.4 * np.cos(2 * np.pi * t / 6)
    motor = 0.12 * np.sin(2 * np.pi * 86 * t + 5 * load)
    loop = (motor + 0.08 * band_noise(len(t), 172, 630, rng)) * load
    tooth = partials(0.15, [(174, 0.33, 37), (494, 0.2, 48), (1810, 0.14, 58)])
    for i in range(48):
        place(loop, tooth, i / 8, 1 if i % 4 == 0 else rng.uniform(0.3, 0.6))
    return loop


def rover() -> np.ndarray:
    t = times(samples(4))
    gear = 2 * np.pi * 115 * t + 7 * np.sin(np.pi * t)
    tyres = band_noise(len(t), 66, 340, np.random.default_rng(281))
    return 0.33 * tyres + 0.22 * np.sin(gear) + 0.14 * np.sin(3 * gear) + 0.07 * np.cos(5 * gear)


if __name__ == "__main__":
    finish(winch(), "Tracks/moretracks_alpine_pass/Audio/al_winch.ogg", -22)
    finish(rover(), "Tracks/moretracks_moon_and_back/Audio/mb_drive.ogg", -22)
