# myoo-ignore: comments-in-file-header
"""Synthesise the running steam locomotive of Dusty Gulch as a seamless 8 s loop and write it as Ogg Vorbis.

    python3 dusty_gulch_train.py [out.ogg]

The drivers turn once a second and every turn gives four exhaust chuffs with a strong first beat. The wheels pass a
rail joint every two seconds, each axle with its own clack, the locomotive pair first and the tender and coach after.
Under them a low rumble and a thin steam hiss that swells a little with each chuff, plus a rod clank once a turn.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

SECONDS = 8.0
TURN = 1.0
CHUFFS_PER_TURN = 4
ACCENTS = (1.0, 0.62, 0.82, 0.58)
JOINT_EVERY = 2.0
AXLES = ((0.0, 1.0), (0.17, 0.9), (0.52, 0.7), (0.69, 0.65), (1.08, 0.5), (1.25, 0.45))
RNG = np.random.default_rng(11)


def chuff() -> np.ndarray:
    """One exhaust beat, a band of noise with a slightly random centre over a soft low puff."""
    centre = RNG.uniform(700, 1100)
    t = times(samples(0.32))
    envelope = np.minimum(1.0, t / 0.012) * np.exp(-t * 16)
    noise = RNG.standard_normal(len(t))
    blast = filtered(noise, "bandpass", [centre * 0.35, centre * 2.6]) * envelope
    puff = filtered(noise, "lowpass", 220) * np.minimum(1.0, t / 0.02) * np.exp(-t * 11)
    return blast + 2.2 * puff


def clack() -> np.ndarray:
    """Wheel striking a rail joint, a ringing steel click over a dull thud."""
    detune = RNG.uniform(0.94, 1.06)
    ring = partials(0.18, [(640 * detune, 1.0, 45), (1230 * detune, 0.6, 60), (2350 * detune, 0.4, 85),
                           (3900 * detune, 0.25, 120)])
    thud = partials(0.18, [(85, 1.4, 28)])
    click = filtered(burst(0.18, 300, RNG), "highpass", 1800)
    return ring + thud + 0.8 * click


def rod_clank() -> np.ndarray:
    return partials(0.12, [(1450, 0.6, 70), (2180, 0.4, 90), (3320, 0.25, 110)]) + 0.3 * filtered(
        burst(0.12, 250, RNG), "bandpass", [1500, 5000])


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = np.zeros(n)
    beat = TURN / CHUFFS_PER_TURN
    chuff_count = int(round(SECONDS / beat))
    for k in range(chuff_count):
        at = k * beat + RNG.normal(0, 0.004)
        place(loop, chuff(), at, 0.34 * ACCENTS[k % CHUFFS_PER_TURN] * RNG.uniform(0.92, 1.08))
    for k in range(int(round(SECONDS / TURN))):
        place(loop, rod_clank(), k * TURN + 0.4, 0.05)
    for k in range(int(round(SECONDS / JOINT_EVERY))):
        for offset, gain in AXLES:
            place(loop, clack(), k * JOINT_EVERY + 0.3 + offset, 0.11 * gain)
    t = np.arange(n) / n
    pulse = 1 + 0.35 * np.cos(2 * np.pi * chuff_count * t) + 0.15 * np.cos(2 * np.pi * chuff_count / 4 * t)
    loop += 0.03 * band_noise(n, 2500, 9000, RNG) * pulse * wobble(n, [3, 5], 0.1, RNG)
    loop += 0.09 * band_noise(n, 30, 180, RNG) * wobble(n, [1, 2, 3], 0.15, RNG)
    loop += 0.025 * band_noise(n, 300, 1500, RNG, tilt=-3)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_dusty_gulch/Audio/dg_train_loop.ogg", -20.0)


if __name__ == "__main__":
    main()
