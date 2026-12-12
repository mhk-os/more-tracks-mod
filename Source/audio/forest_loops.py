# myoo-ignore: comments-in-file-header
"""Forest's waterwheel, rolling timber, bubbling rapids and woodpecker calls."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble


def brook(rng: np.random.Generator) -> np.ndarray:
    n = samples(6)
    audio = band_noise(n, 105, 3200, rng, -2.7) * wobble(n, [1, 3, 5], 0.13, rng) * 0.17
    audio += band_noise(n, 1300, 7900, rng) * wobble(n, [2, 5, 11], 0.21, rng) * 0.05
    for _ in range(220):
        t = times(samples(0.13))
        bubble = np.sin(2 * np.pi * t * rng.uniform(320, 1360) * (1 + 4 * t)) * np.exp(-t * 44)
        place(audio, bubble, rng.uniform(0, 6), rng.uniform(0.03, 0.21))
    return audio


def knock(rng: np.random.Generator) -> np.ndarray:
    low = partials(0.55, [(94, 0.66, 14), (186, 0.3, 19), (283, 0.3, 36), (531, 0.16, 25)])
    return low + filtered(burst(0.55, 37, rng), 'bandpass', [95, 1620])


def wheel(rng: np.random.Generator) -> np.ndarray:
    n = samples(9)
    audio = 0.04 * band_noise(n, 80, 570, rng) * wobble(n, [2, 4], 0.31, rng)
    for i in range(16):
        arrive = i * 9 / 16
        place(audio, knock(rng), arrive, 0.54 + 0.18 * (i % 2))
        splash = filtered(burst(1.05, 5.2, rng, 0.076), 'bandpass', [350, 4800])
        place(audio, splash, arrive + 0.042, 0.51)
    return audio


def timber(rng: np.random.Generator, period: float, carriage: bool) -> np.ndarray:
    """Two rolling strokes per cycle. The boles knock against the stops at either end."""
    n = samples(period)
    t = times(n)
    speed = np.abs(np.sin(2 * np.pi * t / period))
    audio = band_noise(n, 62, 380, rng, -3.1) * (speed * 0.22 + 0.015)
    for i in (0, 1):
        turn = i * period / 2
        place(audio, knock(rng), turn)
        place(audio, knock(rng), turn + 0.071, 0.38)
        for k in range(1, 10):
            at = turn + period * np.arccos(1 - k / 5) / (2 * np.pi)
            place(audio, knock(rng), at, rng.uniform(0.21, 0.56))
    if carriage:
        rasp = band_noise(n, 850, 3600, rng, -1.7)
        audio += speed * 0.07 * rasp * (1 + 0.44 * np.sin(2 * np.pi * 26 * t))
    return audio


def creak(rng: np.random.Generator) -> np.ndarray:
    """The oak bends twice per swing."""
    n = samples(3.6)
    audio = band_noise(n, 240, 1780, rng, -4) * 0.017
    for at in (0.9, 2.7):
        for i in range(15):
            ping = partials(0.24, [(372 - 11 * i, 0.64, 34), (743 - 21 * i, 0.28, 43)])
            place(audio, ping, at - 0.29 + 0.023 * i + 0.0012 * i ** 2, np.sin(i * np.pi / 15))
    return audio


def woods(rng: np.random.Generator) -> np.ndarray:
    n = samples(8)
    audio = band_noise(n, 250, 1900, rng, -4) * wobble(n, [1, 3], 0.2, rng) * 0.027
    for i in range(10):
        at = 1.91 + 0.067 * i + i ** 2 * 0.002
        tap = partials(0.21, [(550, 0.72, 68), (879, 0.42, 48), (2410, 0.56, 90)])
        place(audio, tap, at, 1 - i * 0.06)
        place(audio, tap, at + 0.29, 0.12)
    for at, pitch in ((0.3, 1610), (0.66, 2050), (4.38, 1330), (4.8, 1770), (5.45, 1960)):
        t = times(samples(0.32))
        whistle = np.sin(2 * np.pi * (pitch * t + 720 * t ** 2) + 1.7 * np.sin(91 * t))
        place(audio, whistle * np.sin(np.pi * t / 0.32) ** 2, at, 0.145)
    return audio


if __name__ == '__main__':
    directory = 'Tracks/moretracks_forest/Audio'
    generator = np.random.default_rng(265)
    finish(brook(generator), f'{directory}/fr_brook.ogg', -24)
    finish(wheel(generator), f'{directory}/fr_wheel.ogg', -22)
    finish(timber(generator, 4.5, True), f'{directory}/fr_carriage.ogg', -22)
    finish(timber(generator, 5.6, False), f'{directory}/fr_roll.ogg', -21)
    finish(woods(generator), f'{directory}/fr_woods.ogg', -25)
    finish(creak(generator), f'{directory}/fr_creak.ogg', -25)
