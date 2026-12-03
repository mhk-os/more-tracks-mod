# myoo-ignore: comments-in-file-header
"""Synthesise the steam whistle of the Dusty Gulch train as a one-shot of about two seconds and write it as Ogg Vorbis.

    python3 dusty_gulch_whistle.py [out.ogg]

A chime whistle sounds three pipes tuned to E flat, F sharp and B flat for the hooting minor chord of American
locomotives. Each pipe slides up into tune as the steam pressure builds, carries some breath noise around its pitch
and sags a little as the valve closes. A burst of hiss opens the blast and a short open-air tail follows it.
"""
import numpy as np
from scipy.signal import fftconvolve

from sfx import RATE, band_noise, filtered, finish, samples, times

SECONDS = 2.3
BLAST = 1.45
PIPES = ((311.1, 1.0), (370.0, 0.85), (466.2, 0.7))
HARMONICS = (1.0, 0.45, 0.2, 0.1, 0.05)
RNG = np.random.default_rng(23)


def valve(t: np.ndarray, attack: float, release: float) -> np.ndarray:
    """Valve opening over attack and closing over release, ending at BLAST."""
    opening = np.clip(t / attack, 0, 1) ** 1.5
    closing = np.clip((BLAST - t) / release, 0, 1) ** 2
    return opening * closing


def pipe(f: float, t: np.ndarray) -> np.ndarray:
    n = len(t)
    rise = -2.0 * np.exp(-t / 0.06)
    sag = -0.6 * np.clip((t - (BLAST - 0.25)) / 0.25, 0, 1)
    jitter = 0.06 * band_noise(n, 1, 12, RNG)
    pitch = f * 2 ** ((rise + sag + jitter) / 12)
    phase = 2 * np.pi * np.cumsum(pitch) / RATE
    tone = sum(a * np.sin(k * phase + RNG.random() * 2 * np.pi) for k, a in enumerate(HARMONICS, 1))
    breath = filtered(RNG.standard_normal(n), "bandpass", [f * 0.85, f * 1.2], order=2)
    breath /= np.sqrt(np.mean(breath ** 2))
    flutter = 1 + 0.04 * band_noise(n, 2, 20, RNG)
    return (tone + 0.18 * breath) * flutter * valve(t, 0.09, 0.22)


def render() -> np.ndarray:
    n = samples(SECONDS)
    t = times(n)
    whistle = sum(gain * pipe(f, t) for f, gain in PIPES)
    hiss = band_noise(n, 1800, 9000, RNG) * (0.35 * np.exp(-t / 0.12) + 0.06) * valve(t, 0.02, 0.15)
    dry = whistle + hiss
    m = samples(1.1)
    tail = filtered(RNG.standard_normal(m), "lowpass", 3500) * np.exp(-times(m) * 5.5)
    tail[:samples(0.03)] = 0
    tail[samples(0.32):samples(0.36)] += 0.25 * RNG.standard_normal(samples(0.36) - samples(0.32))
    tail /= np.sqrt((tail ** 2).sum())
    out = dry + 0.35 * fftconvolve(dry, tail)[:n]
    fade = samples(0.15)
    out[-fade:] *= np.linspace(1, 0, fade) ** 2
    out[:samples(0.002)] *= np.linspace(0, 1, samples(0.002))
    return out


def main() -> None:
    finish(render(), "Tracks/moretracks_dusty_gulch/Audio/dg_train_whistle.ogg", -16.0)


if __name__ == "__main__":
    main()
