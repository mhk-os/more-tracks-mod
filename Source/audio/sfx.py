# myoo-ignore: comments-in-file-header
"""Helpers shared by the More Tracks sound effect scripts.

Every effect renders as a mono numpy array at 44.1 kHz. A loop lives on a circular buffer, so a sound placed near the
end wraps onto the start, and noise beds are shaped in the spectrum of the whole loop, which makes them periodic. There
is no seam to hide. finish() masters a sound to its target loudness with the music scripts' mastering.py (ITU-R
BS.1770 gated loudness, true peak under -1 dBTP after Vorbis encoding) and writes a mono Ogg file.
"""
import sys
from pathlib import Path

import numpy as np
from scipy.fft import irfft, rfft, rfftfreq
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "music"))
from mastering import RATE, loudness, master, true_peak  # noqa: E402 - needs the path above

PACKAGE = Path(__file__).resolve().parents[2] / "Packages" / "org.mhkose.mod.moretracks"


def samples(seconds: float) -> int:
    return int(round(seconds * RATE))


def times(n: int) -> np.ndarray:
    return np.arange(n) / RATE


def band_noise(n: int, low: float, high: float, rng: np.random.Generator, tilt: float = 0.0) -> np.ndarray:
    """Periodic noise of n samples between low and high Hz at unit RMS, tilted by tilt dB per octave above low."""
    f = np.maximum(rfftfreq(n, 1 / RATE), 1e-3)
    gain = 1 / np.sqrt(1 + (low / f) ** 8) / np.sqrt(1 + (f / high) ** 8)
    gain *= np.maximum(f / low, 1.0) ** (tilt / 6.02)
    gain[0] = 0.0
    out = irfft(rfft(rng.standard_normal(n)) * gain, n)
    return out / np.sqrt(np.mean(out ** 2))


def wobble(n: int, cycles: list[int], depth: float, rng: np.random.Generator) -> np.ndarray:
    """Slow gain curve around 1 made of sines that fit a whole number of times into the loop."""
    t = np.arange(n) / n
    curve = sum(np.sin(2 * np.pi * (c * t + rng.random())) for c in cycles) / np.sqrt(len(cycles) / 2)
    return 1 + depth * curve


def filtered(x: np.ndarray, kind: str, cutoff: float | list[float], order: int = 2) -> np.ndarray:
    """Butterworth filter of a short one-shot (kind is lowpass, highpass or bandpass)."""
    return sosfilt(butter(order, cutoff, kind, fs=RATE, output="sos"), x)


def partials(seconds: float, modes: list[tuple[float, float, float]]) -> np.ndarray:
    """Struck body ringing in its modes, given as (frequency, amplitude, decay per second)."""
    t = times(samples(seconds))
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in modes)


def burst(seconds: float, decay: float, rng: np.random.Generator, attack: float = 0.0005) -> np.ndarray:
    """White noise with a short linear attack and an exponential decay."""
    n = samples(seconds)
    t = times(n)
    return rng.standard_normal(n) * np.minimum(1.0, t / attack) * np.exp(-t * decay)


def place(loop: np.ndarray, sound: np.ndarray, at: float, gain: float = 1.0) -> None:
    """Add a sound at a time in seconds, wrapping whatever runs past the end of the loop back onto its start."""
    n = len(loop)
    sound = sound[:n]
    i = samples(at) % n
    first = min(len(sound), n - i)
    loop[i:i + first] += gain * sound[:first]
    loop[:len(sound) - first] += gain * sound[first:]


def finish(sound: np.ndarray, path: str, target: float) -> None:
    """Master a mono sound and write it as Ogg Vorbis to the path on the command line or to path in the mod package."""
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PACKAGE / path
    data, decoded = master(sound[:, None], target)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)
    print(f"{len(decoded) / RATE:.2f} s, {loudness(decoded):.2f} LUFS, true peak {true_peak(decoded):.2f} dBTP")
    print("wrote", out)
