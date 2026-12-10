# myoo-ignore: comments-in-file-header
"""Synthesise the toy factory of the North Pole as a seamless 12 s loop and write it as Ogg Vorbis.

    python3 north_pole_factory.py [out.ogg]

A low hum of motors and the rattle of conveyor rollers fill the hall. Over them toy hammers knock in a lively rhythm,
pneumatic valves hiss now and then, a wrapping machine clatters in short bursts and a little bell rings twice in the
loop, the bell of a finished present.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

SECONDS = 12.0
ROLLER = 0.125       # a roller joint passes this often (s)
HAMMER_BEAT = 0.375  # the toy hammers knock on a grid of this beat (s)
RNG = np.random.default_rng(1224)


def hum(n: int) -> np.ndarray:
    """Motors at 50 Hz mains with their harmonics, beating slowly against each other."""
    t = times(n)
    out = np.zeros(n)
    for f, a in ((50.0, 1.0), (100.0, 0.6), (150.0, 0.3), (200.0, 0.18), (300.0, 0.08)):
        out += a * np.sin(2 * np.pi * f * t + RNG.uniform(0, 2 * np.pi))
    return out * wobble(n, [1, 2, 3], 0.15, RNG)


def roller_tick() -> np.ndarray:
    return partials(0.05, [(RNG.uniform(900, 1300), 0.5, 140), (RNG.uniform(2400, 3200), 0.3, 200)]) + 0.2 * filtered(
        burst(0.05, 400, RNG), "highpass", 2000)


def hammer() -> np.ndarray:
    """A small wooden mallet on a toy: a hollow knock with a short woody ring."""
    pitch = RNG.uniform(0.85, 1.2)
    return partials(0.15, [(420 * pitch, 1.0, 40), (980 * pitch, 0.5, 60), (1730 * pitch, 0.25, 90)]) + 0.4 * filtered(
        burst(0.15, 160, RNG), "bandpass", [600, 3000])


def hiss() -> np.ndarray:
    length = RNG.uniform(0.4, 0.8)
    t = times(samples(length))
    shape = np.minimum(1.0, t / 0.01) * np.exp(-t * 4.5)
    return filtered(RNG.standard_normal(len(t)), "bandpass", [2500, 9000]) * shape


def clatter() -> np.ndarray:
    """A wrapping machine's quick run of clacks."""
    out = np.zeros(samples(0.6))
    for k in range(8):
        click = partials(0.06, [(RNG.uniform(1500, 2300), 0.6, 120)]) + 0.4 * filtered(burst(0.06, 300, RNG), "highpass", 1500)
        i = samples(k * 0.07)
        out[i:i + len(click)] += click[:len(out) - i]
    return out


def bell() -> np.ndarray:
    """A small handbell, its inharmonic partials ringing out."""
    f = 1568.0
    return partials(2.0, [(f, 1.0, 2.2), (f * 2.0, 0.5, 3.0), (f * 2.76, 0.35, 4.0), (f * 5.4, 0.2, 6.0)])


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = 0.09 * hum(n)
    loop += 0.05 * band_noise(n, 60, 900, RNG, tilt=-3) * wobble(n, [2, 3, 5], 0.2, RNG)
    for k in range(int(round(SECONDS / ROLLER))):
        place(loop, roller_tick(), k * ROLLER + RNG.normal(0, 0.003), 0.05 * (1.3 if k % 4 == 0 else 1.0))
    pattern = (1, 0, 1, 1, 0, 1, 0, 0)
    for k in range(int(round(SECONDS / HAMMER_BEAT))):
        if pattern[k % len(pattern)] and RNG.random() < 0.85:
            place(loop, hammer(), k * HAMMER_BEAT + RNG.normal(0, 0.006), 0.22 * RNG.uniform(0.7, 1.1))
    for at in (1.3, 4.6, 7.9, 10.4):
        place(loop, hiss(), at + RNG.uniform(-0.2, 0.2), 0.05)
    for at in (2.7, 6.1, 9.2):
        place(loop, clatter(), at, 0.16)
    for at in (3.4, 9.95):
        place(loop, bell(), at, 0.07)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_north_pole/Audio/np_factory.ogg", -22.0)


if __name__ == "__main__":
    main()
