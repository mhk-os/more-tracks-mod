# myoo-ignore: comments-in-file-header
"""Four looping mono cues: rolling pin, the two halves of the oven rhythm and simmering fudge."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times


def rolling(rng) -> np.ndarray:
    """The pin reverses on every second beat. Its six raised seams tap as they roll over the board."""
    n = samples(4)
    t = times(n)
    axis = 12 * np.cos(t * np.pi / 2)
    speed = np.abs(np.sin(t * np.pi / 2))
    out = speed * (0.12 * band_noise(n, 78, 273, rng) + 0.06 * band_noise(n, 450, 1600, rng))
    taps = np.diff(np.floor(axis * 6 / (2 * np.pi * 3.35)))
    for i in np.flatnonzero(taps):
        sound = partials(0.18, [(172, 0.68, 23), (379, 0.58, 34), (922, 0.33, 59)])
        place(out, sound, t[i], speed[i])
    for at in (0, 2):
        place(out, partials(0.62, [(386, 0.41, 12), (555, 0.23, 8), (970, 0.2, 19)]), at)
    return out


def stamp(rng) -> np.ndarray:
    """Rack clicks before the cutter lands at 1.28 s. A bell rings on the return stroke."""
    n = samples(3.6)
    out = 0.026 * band_noise(n, 132, 515, rng)
    for beat in (0.78, 0.91, 1.01, 1.09, 1.16, 1.21):
        place(out, partials(0.14, [(540, 0.22, 36), (862, 0.28, 48)]), beat)
    t = times(samples(0.64))
    slug = 1.5 * np.sin(2 * np.pi * (110 * t - 56 * t ** 2)) * np.exp(-t * 13)
    place(out, slug + filtered(burst(0.64, 34, rng), "lowpass", 2100), 1.28)
    place(out, partials(0.8, [(201, 0.72, 17), (446, 0.43, 13), (1435, 0.24, 15)]), 1.28)
    place(out, filtered(burst(0.73, 4, rng, attack=0.07), "bandpass", [630, 4140]), 1.72, 0.28)
    place(out, partials(1.11, [(790, 0.17, 7), (1594, 0.097, 8), (2872, 0.055, 9)]), 2.43)
    return out


def simmer(rng) -> np.ndarray:
    n = samples(6)
    out = 0.06 * band_noise(n, 74, 780, rng, -3)
    for _ in range(125):
        t = times(samples(rng.uniform(0.09, 0.28)))
        pitch = rng.uniform(100, 435)
        bubble = np.sin(2 * np.pi * pitch * (t + 3 * t ** 2)) * np.sin(np.pi * t / t[-1]) ** 4
        place(out, bubble, rng.uniform(0, 6), rng.uniform(0.022, 0.174))
    return out


if __name__ == "__main__":
    random = np.random.default_rng(815)
    strike = stamp(random)
    for name, cue, level in (("stamp", strike, -18), ("echo", np.roll(strike, samples(1.8)), -18),
                             ("roll", rolling(random), -19), ("simmer", simmer(random), -22)):
        finish(cue, f"Tracks/moretracks_cakelandia/Audio/ck_{name}.ogg", level)
