# myoo-ignore: comments-in-file-header
"""Bullfrog calls, field crickets and floating glass lamp chimes."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble


def croak() -> np.ndarray:
    """Two resonant throat pulses just before the leap."""
    audio = np.zeros(samples(.9))
    for at, pitch, duration in ((.02, 107, .28), (.301, 79, .53)):
        t = times(samples(duration))
        u = t / duration
        phase = 2 * np.pi * pitch * t * (1.22 - .22 * u) + .21 * np.sin(102 * t)
        throat = sum(np.sin(k * phase) * gain for k, gain in ((1, .6), (2, .92), (3, .61), (6, .35), (7, .14)))
        place(audio, throat * np.sin(np.pi * u) ** .8 * (.67 + .33 * np.cos(138 * t)), at)
    return audio


def shallows(rng: np.random.Generator) -> np.ndarray:
    """Ripples, surfacing air bubbles and cricket trills in the rushes."""
    n = samples(8)
    audio = band_noise(n, 160, 3100, rng, -2.7) * wobble(n, [1, 3, 5], .16, rng) * .058
    t = times(samples(.12))
    for _ in range(110):
        tone = np.sin(2 * np.pi * t * rng.uniform(340, 1400) * (1 + t * 5.6))
        place(audio, tone * np.exp(-t * 44), rng.uniform(0, 8), rng.uniform(.03, .15))
    for i in range(12):
        splash = filtered(burst(.7, 7, rng, .06), 'bandpass', [380, 2400])
        place(audio, splash, i * .65 + rng.uniform(0, .35), .3)
    for start in (.3, 1.08, 3.6, 4.12, 4.53, 6.7):
        frequency = rng.uniform(3000, 3700)
        chirp = np.sin(2 * np.pi * t * (frequency + 520 * t)) * np.sin(np.pi * t / .12) ** 9
        for i in range(5):
            place(audio, chirp, start + i * .052, .085)
    return audio


def hoist(rng: np.random.Generator) -> np.ndarray:
    """Ratchet on descent and a hollow knock at the bottom of the stroke."""
    audio = np.zeros(samples(1.43))
    for k in range(14):
        tick = partials(.13, [(710-k*19, .45, 54), (1340-k*34, .2, 67)])
        place(audio, tick, .04 + .073*k - .0015*k*k, .38)
    hit = partials(.59, [(83, .91, 13), (168, .52, 23), (370, .26, 22)])
    hit += filtered(burst(.59, 29, rng), 'bandpass', [150, 2100])
    place(audio, hit, .78)
    place(audio, hit, .995, .23)
    return audio


def lamps(rng: np.random.Generator) -> np.ndarray:
    audio = band_noise(samples(10), 80, 710, rng) * .009
    for _ in range(19):
        pitch = rng.choice((523, 659, 784, 880, 1047, 1319))
        chime = partials(2.4, [(pitch, .68, 3), (pitch * 2.67, .24, 6), (pitch * 4.08, .11, 12)])
        at = rng.uniform(0, 10)
        place(audio, chime, at, rng.uniform(.13, .52))
        place(audio, chime, at + .24, .047)
    return audio


if __name__ == '__main__':
    root = 'Tracks/moretracks_firefly_fen/Audio'
    generator = np.random.default_rng(108)
    finish(croak(), f'{root}/ff_croak.ogg', -20)
    finish(hoist(np.random.default_rng(998)), f'{root}/ff_hoist.ogg', -21)
    finish(shallows(generator), f'{root}/ff_shallows.ogg', -25)
    finish(lamps(generator), f'{root}/ff_lamps.ogg', -26)
