# myoo-ignore: comments-in-file-header
"""Synthesise kart wheels rolling over wooden bridge planks as a seamless 3 s loop and write it as Ogg Vorbis.

    python3 wood_rumble.py [out.ogg]

The loop is a TrackSurface surfaceSound, so the game sets its volume from the kart speed. Fourteen planks a second pass
under the kart. Each plank answers the front wheels with a hollow knock in its own slightly different pitch and the rear
wheels a moment later with a softer one, and now and then a loose plank rattles twice. A low boomy rumble of the
bridge deck runs underneath.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, wobble

SECONDS = 3.0
PLANKS_PER_SECOND = 14
REAR_DELAY = 0.024
LOOSE_EVERY = 9
RNG = np.random.default_rng(31)


def knock(detune: float) -> np.ndarray:
    """Hollow knock of a plank, low wooden modes with a dull click on top."""
    body = partials(0.2, [(150 * detune, 1.0, 24), (248 * detune, 0.7, 32), (405 * detune, 0.45, 44),
                          (640 * detune, 0.28, 60), (980 * detune, 0.15, 85)])
    click = filtered(burst(0.2, 380, RNG), "bandpass", [400, 2200])
    return body + 0.9 * click


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = np.zeros(n)
    count = int(round(SECONDS * PLANKS_PER_SECOND))
    spacing = SECONDS / count
    for k in range(count):
        at = k * spacing + RNG.normal(0, 0.003)
        detune = RNG.uniform(0.9, 1.1)
        gain = 0.3 * RNG.uniform(0.75, 1.15)
        place(loop, knock(detune), at, gain)
        place(loop, knock(detune), at + REAR_DELAY, 0.55 * gain)
        if k % LOOSE_EVERY == 4:
            place(loop, knock(detune * 1.15), at + 0.045, 0.6 * gain)
    loop += 0.16 * band_noise(n, 35, 220, RNG) * wobble(n, [2, 3, 5], 0.12, RNG)
    loop += 0.05 * band_noise(n, 90, 170, RNG)
    loop += 0.012 * band_noise(n, 1500, 6000, RNG)
    return loop


def main() -> None:
    finish(render(), "Tracks/Shared/Audio/mt_wood_rumble.ogg", -20.0)


if __name__ == "__main__":
    main()
