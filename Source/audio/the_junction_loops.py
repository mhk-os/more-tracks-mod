# myoo-ignore: comments-in-file-header
"""Spatial loops of The Junction. Run without arguments to master all six into the track."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

ROOT = "Tracks/moretracks_the_junction/Audio/jx_"


def make() -> None:
    rng = np.random.default_rng(4451)
    n = samples(6)
    t = times(n)
    phase = np.pi * t / 3
    wind = band_noise(n, 84, 635, rng, -2) * wobble(n, [1, 3, 5], .24, rng)
    rush = band_noise(n, 860, 2900, rng, -1) * (.28 + .2 * np.cos(phase))
    finish(wind + rush, ROOT + "surge.ogg", -24)
    # Four moving partials waver against a stationary fifth.
    drone = sum(np.sin(t * np.pi * 2 * h + 1.5 * np.sin(phase * k)) / k
                for k, h in enumerate((110, 165, 221, 442), 1))
    finish(.34 * wind + .24 * rush + drone * (.62 + .22 * np.cos(phase * 2)), ROOT + "portal.ogg", -23)
    air = band_noise(n, 47, 186, rng, -4) * .19
    for _ in range(56):
        u = times(samples(.12))
        ping = np.sin(2 * np.pi * rng.uniform(340, 1400) * (u + u ** 2)) * (1 - np.exp(-u * 540)) * np.exp(-u * 56)
        place(air, ping, rng.uniform(0, 6), rng.uniform(.14, .6))
    finish(air, ROOT + "tide.ogg", -25)
    chime = wind * .032
    for i, freq in enumerate((660, 880, 990, 1320, 880)):
        note = partials(2.4, [(freq, .75, 3), (freq * 2.67, .21, 6), (freq * 4.12, .08, 12)])
        place(chime, note, (0, .52, 1.61, 3.28, 4.69)[i])
    finish(chime, ROOT + "chime.ogg", -24)
    clock = band_noise(samples(4), 120, 420, rng) * .021
    for i in range(8):
        tap = filtered(burst(.09, 92, rng), "bandpass", [550, 3850])
        place(clock, tap, .5 * i)
        place(clock, partials(.1, [(610 + 245 * (i % 2), 1, 47), (2110, .48, 89)]), .5 * i + .012)
    finish(clock, ROOT + "tick.ogg", -23)
    bell = band_noise(samples(3.6), 91, 433, rng) * .035
    place(bell, partials(2.96, [(148, 1, 3), (294, .64, 2), (395, .4, 3), (751, .4, 7), (1230, .24, 5)]), 1.82)
    place(bell, filtered(burst(.37, 27, rng), "lowpass", 1800), 1.82, 3.7)
    place(bell, filtered(burst(.94, 5, rng, .15), "bandpass", [750, 4300]), 2.1, .32)
    finish(bell, ROOT + "bell.ogg", -20)


if __name__ == "__main__":
    make()
