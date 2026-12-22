# myoo-ignore: comments-in-file-header
"""Pinball Palace: pop coils, steel on the cabinet, spring release and bonus countdown."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times


def chimes() -> np.ndarray:
    out = np.zeros(samples(5.6))
    for i, note in enumerate((0, 4, 7, 12, 7, 12, 16, 19, 24)):
        f = 392 * 2 ** (note / 12)
        tone = partials(1.6, [(f, 1, 5), (f * 2.71, .25, 12), (f * 1.006, .55, 7)])
        place(out, tone, i * .155 + (i // 4) * .19)
        place(out, tone, i * .155 + (i // 4) * .19 + .27, .16)
    return out


def winding(rng: np.random.Generator) -> np.ndarray:
    out = np.zeros(samples(4.2))
    for k in range(12):
        place(out, partials(.2, [(312, .4, 26), (965, .33, 38)]), .15 * k, .4 + k / 23)
    t = times(samples(1.8))
    twang = np.sin(2 * np.pi * (147 * t + 21 * t**2) + 2.8 * np.sin(72 * t)) * np.exp(-3.2 * t)
    place(out, twang, 2.25)
    place(out, filtered(burst(.45, 28, rng), 'lowpass', 2400), 2.25)
    return out


def rolling(rng: np.random.Generator) -> np.ndarray:
    n = samples(4.8)
    out = band_noise(n, 78, 458, rng, -2) * np.abs(np.sin(times(n) * np.pi / 2.4)) * .24
    for t in (0, 2.4):
        place(out, partials(1.1, [(182, .95, 16), (737, .45, 7), (1694, .3, 10)]), t)
    return out


if __name__ == '__main__':
    rng = np.random.default_rng(907)
    coil = partials(.8, [(106, 1, 17), (275, .7, 22), (542, .5, 12), (1460, .35, 18)])
    coil += filtered(burst(.8, 41, rng), 'bandpass', [277, 3374]) * .72
    for name, cue in [('chimes', chimes()), ('coil', coil), ('spring', winding(rng)), ('roll', rolling(rng))]:
        finish(cue, f'Tracks/moretracks_pinball_palace/Audio/pp_{name}.ogg', -19)
