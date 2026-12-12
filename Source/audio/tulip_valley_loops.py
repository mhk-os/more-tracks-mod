# myoo-ignore: comments-in-file-header
"""The paddles scooping water out of the millpond and the tractors on their delivery round."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble


def paddles(rng: np.random.Generator) -> np.ndarray:
    """A wooden clunk and spray for each of the 12 paddles in an 8 second turn."""
    n = samples(8)
    loop = .06 * band_noise(n, 160, 3400, rng, -2) * wobble(n, [1, 3, 5], .15, rng)
    for i in range(12):
        at = i * 8 / 12
        place(loop, partials(.42, [(106, .36, 16), (247, .18, 19), (381, .1, 34)]), at)
        spray = burst(1.3, 3.8, rng, .075)
        place(loop, filtered(spray, 'bandpass', [480, 7100]), at + .07, rng.uniform(.26, .43))
        for _ in range(11):
            place(loop, partials(.14, [(rng.uniform(400, 1800), .1, 41)]), at + rng.uniform(.1, .53))
    return loop


def tractor(rng: np.random.Generator) -> np.ndarray:
    """Low, uneven two-cylinder exhaust beats with a little tappet chatter."""
    n = samples(4)
    phase = 2 * np.pi * 24 * times(n)
    loop = np.sin(phase * 3) * .14 + np.sin(phase * 7) * .05
    loop += .023 * band_noise(n, 90, 800, rng)
    for i in range(96):
        at = i / 24 + (.006 if i % 2 else 0)
        beat = partials(.18, [(80, .46, 31), (135, .23, 45), (287, .16, 50)])
        beat += filtered(burst(.18, 82, rng), 'bandpass', [120, 1200])
        place(loop, beat, at, .62 if i % 2 else 1)
        place(loop, filtered(burst(.04, 135, rng), 'bandpass', [1800, 5700]), at + .019, .13)
    return loop * wobble(n, [2, 5], .1, rng)


if __name__ == '__main__':
    folder = 'Tracks/moretracks_tulip_valley/Audio'
    finish(paddles(np.random.default_rng(42)), f'{folder}/tv_paddles.ogg', -22)
    finish(tractor(np.random.default_rng(21)), f'{folder}/tv_tractor.ogg', -21)
