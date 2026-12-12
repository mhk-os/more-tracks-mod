"""Timber wheel clacks and a short ceramic ring at each stop of the kiln trolley."""

import numpy as np

from sfx import burst, filtered, finish, partials, place, samples


def render() -> np.ndarray:
    """Match the two strokes and unequal pauses of the potters' yard carts."""
    rng = np.random.default_rng(42)
    loop = np.zeros(samples(5.8))
    ring = partials(0.55, [(676, 0.21, 12), (1136, 0.1, 15), (1883, 0.06, 21)])
    for start in (0.8, 3.8):
        for i in range(16):
            clack = filtered(burst(0.12, 39, rng), "bandpass", [120, 1100])
            place(loop, clack, start + i / 8, rng.uniform(0.45, 1))
        place(loop, ring, start + 2)
    return loop


if __name__ == "__main__":
    finish(render(), "Tracks/moretracks_ancient_greece/Audio/ag_cart.ogg", -21.0)
