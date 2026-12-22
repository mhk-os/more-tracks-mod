# myoo-ignore: comments-in-file-header
"""Thunderhead: a radial engine, wind in the stays and a clanking cargo lift."""
import numpy as np

import sfx


OUT = 'Tracks/moretracks_thunderhead/Audio/th_'


def main() -> None:
    rng = np.random.default_rng(4118)
    n = sfx.samples(6)
    t = sfx.times(n)
    tau = 2 * np.pi
    phase = tau * 31 * t + .75 * np.sin(t * np.pi) + .17 * np.sin(t * tau * 3)
    motor = sum(weight * np.sin(phase * tooth) for tooth, weight in
                ((2, .75), (4.5, 1), (6.5, .15), (9, .4), (13.5, .28), (18, .07)))
    motor += sfx.band_noise(n, 78, 960, rng, -2) * (.36 + .23 * np.sin(phase * 2))
    sfx.finish(motor * sfx.wobble(n, [3, 5, 17], .12, rng), OUT + 'radial.ogg', -20)

    swell = sfx.wobble(n, [1, 2, 4], .28, rng)
    tone = np.sin(tau * 389 * t + 24 * np.cos(tau * t / 3))
    air = swell * (sfx.band_noise(n, 100, 1450, rng, -3) + .14 * swell * tone)
    air += sfx.band_noise(n, 900, 4500, rng) * sfx.wobble(n, [4, 7, 11], .36, rng) * .17
    sfx.finish(air, OUT + 'gust.ogg', -23)

    gear = sfx.band_noise(n, 85, 440, rng) * .08 + .19 * np.sin(phase * 3)
    for i in range(24):
        strike = sfx.partials(.6, [(270, .6, 14), (716, .32, 18), (1822, .17, 15)])
        strike += sfx.filtered(sfx.burst(.6, 32, rng), 'bandpass', [180, 4000])
        sfx.place(gear, strike, i / 4, .44 if i % 4 else 1)
    sfx.finish(gear, OUT + 'lift.ogg', -22)


if __name__ == '__main__':
    main()
