# myoo-ignore: comments-in-file-header
"""Jingle of the bells on a North Pole post sleigh, 4 strides per loop."""
import numpy as np

from sfx import burst, filtered, finish, partials, place, samples


def render() -> np.ndarray:
    """Strike a loose cluster of detuned bells on each stride and again on the rebound."""
    rng = np.random.default_rng(1224)
    loop = np.zeros(samples(1.6))
    for stride in range(4):
        for delay, gain in ((0.0, 1.0), (0.17, 0.45)):
            for pitch in (1230, 1600, 2150):
                f = pitch * rng.uniform(0.98, 1.02)
                chime = partials(0.55, [(f, 0.36, 16), (f * 1.04, 0.22, 24), (f * 1.84, 0.16, 20), (f * 2.73, 0.1, 38)])
                chime += 0.24 * filtered(burst(0.55, 102, rng), "bandpass", [2300, 7800])
                place(loop, chime, stride * 0.4 + delay + rng.uniform(0, 0.045), gain * rng.uniform(0.6, 1))
    return loop


if __name__ == "__main__":
    finish(render(), "Tracks/moretracks_north_pole/Audio/np_bells.ogg", -22.0)
