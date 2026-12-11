# myoo-ignore: comments-in-file-header
"""Synthesise the crowd of the Stadium track as a seamless 16 s loop and write it as Ogg Vorbis.

    python3 stadium_crowd.py [out.ogg]

The murmur of a packed stadium swells and falls under 2 big cheers. Over it the fans chant "oh-oh-oh" in a rhythm at
120 beats a minute, clap the 3-3 rhythm in between and a drum booms on the beat, with an air horn blowing twice.
"""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble

SECONDS = 16.0
BEAT = 0.5
VOICES = 36
RNG = np.random.default_rng(91)


def chant_note(length: float, pitch: float) -> np.ndarray:
    """Many voices singing "oh" on one note: detuned buzzy tones, each a little late or early, through the vowel's
    formants, with a soft attack and release."""
    n = samples(length + 0.1)
    t = times(n)
    out = np.zeros(n)
    for _ in range(VOICES):
        f = pitch * RNG.uniform(0.97, 1.03) * (2.0 if RNG.random() < 0.25 else 1.0)
        start = RNG.uniform(0.0, 0.06)
        env = np.clip((t - start) / 0.06, 0, 1) * np.clip((length - t) / 0.12, 0, 1)
        vib = 1 + 0.006 * np.sin(2 * np.pi * RNG.uniform(4, 6) * t + RNG.random() * 6)
        phase = 2 * np.pi * np.cumsum(f * vib) / 44100
        voice = sum(np.sin(k * phase) / k for k in range(1, 9))
        out += voice * env
    vowel = filtered(out, "bandpass", [380, 1100], order=2) + 0.4 * filtered(out, "bandpass", [2200, 3000], order=1)
    return vowel / VOICES


def clap() -> np.ndarray:
    """A crowd's clap: dozens of hands within a few hundredths of a second."""
    n = samples(0.25)
    out = np.zeros(n)
    for _ in range(40):
        hand = filtered(burst(0.03, 180, RNG, attack=0.0003), "bandpass", [900, 4500])
        i = samples(RNG.uniform(0.0, 0.05))
        out[i:i + len(hand)] += hand[: n - i] * RNG.uniform(0.5, 1.0)
    return out / 8


def drum() -> np.ndarray:
    hit = partials(0.6, [(58, 1.0, 7), (92, 0.5, 10), (140, 0.2, 16)])
    hit[: samples(0.08)] += 0.2 * filtered(burst(0.08, 60, RNG), "lowpass", 900)
    return hit


def horn(length: float) -> np.ndarray:
    """An air horn: a bright reedy chord with a hard start."""
    t = times(samples(length))
    env = np.clip(t / 0.03, 0, 1) * np.clip((length - t) / 0.08, 0, 1)
    tone = sum(np.sign(np.sin(2 * np.pi * f * t)) * a for f, a in ((440, 1.0), (554, 0.7), (660, 0.5)))
    return filtered(tone * env, "bandpass", [400, 3500]) * 0.25


def render() -> np.ndarray:
    n = samples(SECONDS)
    loop = np.zeros(n)
    t = np.arange(n) / n
    # 2 cheers swelling out of the murmur.
    swell = 1.0 + 1.3 * np.exp(-((t - 0.3) / 0.05) ** 2) + 1.0 * np.exp(-((t - 0.78) / 0.06) ** 2)
    murmur = band_noise(n, 180, 3200, RNG, tilt=-2.5) * wobble(n, [3, 5, 7, 11, 17, 23], 0.18, RNG)
    roar = band_noise(n, 300, 5500, RNG, tilt=-1.5) * wobble(n, [13, 19, 29], 0.25, RNG)
    loop += 0.14 * murmur * swell ** 0.5 + 0.06 * roar * (swell - 1.0)
    # The chant on the beats of each 4-bar phrase: oh, oh, oh-oh-oh, rest.
    phrase = ((0, 1.0, 220), (2, 1.0, 220), (4, 0.4, 247), (5, 0.4, 247), (6, 0.8, 196))
    for bar in range(0, int(SECONDS / BEAT), 8):
        for beat, length, pitch in phrase:
            place(loop, chant_note(length * BEAT * 1.8, pitch), (bar + beat) * BEAT, 0.5)
        # The 3-3 claps in the phrase's second half.
        for k in (8.0, 8.5, 9.0, 10.0, 10.5, 11.0):
            if bar + k < SECONDS / BEAT:
                place(loop, clap(), (bar + k) * BEAT, 0.6)
    for beat in range(int(SECONDS / BEAT)):
        place(loop, drum(), beat * BEAT, 0.45 if beat % 2 == 0 else 0.25)
    for at, length in ((4.6, 0.9), (12.9, 0.6)):
        place(loop, horn(length), at, 0.5)
    return loop


def main() -> None:
    finish(render(), "Tracks/moretracks_stadium/Audio/sd_crowd.ogg", -20.0)


if __name__ == "__main__":
    main()
