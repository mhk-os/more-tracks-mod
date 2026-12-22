# myoo-ignore: comments-in-file-header
"""Finds where a song at a constant tempo can loop.

    python3 loop_points.py <track> <downbeat seconds ...>

Fits an even bar grid to the downbeats, then compares the seconds around every bar with the same stretch a whole
number of 4-bar phrases later. Both ends of a cut then move to the drum hits. Prints the best cuts as [start, end] in seconds, for "cut" in suno/songs.json, each with
its likeness (1 is identical), how well the drums on both sides line up and the level right after the start against the whole song.
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt, stft

HERE = Path(__file__).resolve().parent
HOP = 512
WINDOW_SECONDS = 3.0
MIN_SECONDS = 50.0
PHRASE_BARS = 4
# A cut comes this long before the bar, so the kick keeps its attack.
LEAD_SECONDS = 0.004
REACH_SECONDS = 0.06
ONSET_RATE = 1000


def bar_grid(downbeats: np.ndarray) -> tuple[float, float, float]:
    """First bar, bar length and median error, in seconds, of the even grid closest to the downbeats."""
    bar = float(np.median(np.diff(downbeats)))
    first = float(downbeats[0])
    keep = np.ones(len(downbeats), dtype=bool)
    for _ in range(5):
        number = np.round((downbeats - first) / bar)
        bar, first = (float(v) for v in np.polyfit(number[keep], downbeats[keep], 1))
        error = np.abs(downbeats - first - np.round((downbeats - first) / bar) * bar)
        keep = error <= max(0.02, 2 * float(np.median(error)))
    return first, bar, float(np.median(error))


def features(mono: np.ndarray, rate: int) -> np.ndarray:
    """Unit log spectra in 48 bands, one row per hop."""
    freqs, _, z = stft(mono, rate, nperseg=2048, noverlap=2048 - HOP)
    edges = np.geomspace(50, 14000, 49)
    bands = np.stack([np.abs(z[(freqs >= lo) & (freqs < max(hi, lo + freqs[1]))]).mean(axis=0)
                      for lo, hi in zip(edges[:-1], edges[1:])], axis=1)
    logs = np.log(bands + 1e-4)
    logs -= logs.mean(axis=0)
    return logs / (np.linalg.norm(logs, axis=1, keepdims=True) + 1e-9)


def onsets(mono: np.ndarray, rate: int) -> np.ndarray:
    """Rises of the level at ONSET_RATE, for the lows and the highs together."""
    step = rate // ONSET_RATE
    total = np.zeros(len(mono) // step - 1)
    for band in (butter(4, 150, "lowpass", fs=rate, output="sos"), butter(4, 5000, "highpass", fs=rate, output="sos")):
        y = sosfilt(band, mono)[:len(mono) // step * step].reshape(-1, step)
        level = np.convolve(np.sqrt((y ** 2).mean(axis=1)), np.ones(5) / 5, mode="same")
        rise = np.maximum(0.0, np.diff(level))
        total += rise / (rise.std() + 1e-9)
    return total


def on_the_hits(hits: np.ndarray, start: float, end: float, bar: float) -> tuple[float, float, float]:
    """The cut with its start on the nearest beat of the drums and its end where the drums line up with the start's,
    and how well they do (1 is identical)."""
    reach = int(REACH_SECONDS * ONSET_RATE)
    beats = np.arange(8) * bar / 4
    a, b = start + LEAD_SECONDS, end + LEAD_SECONDS

    def pulse(shift: int) -> float:
        at = np.round((a + beats) * ONSET_RATE).astype(int) + shift
        return float(sum(hits[max(0, i - 3):i + 4].sum() for i in at))

    a += max(range(-reach, reach + 1), key=pulse) / ONSET_RATE
    length = int(2 * bar * ONSET_RATE)
    i, j = round(a * ONSET_RATE), round(b * ONSET_RATE)
    i = max(0, i)
    reference = hits[i:i + length]
    best, shift = -1.0, 0
    for s in range(-2 * reach, 2 * reach + 1):
        other = hits[j + s:j + s + length]
        if len(other) == length:
            alike = float(reference @ other / (np.linalg.norm(reference) * np.linalg.norm(other) + 1e-9))
            if alike > best:
                best, shift = alike, s
    return a - LEAD_SECONDS, (j + shift) / ONSET_RATE - LEAD_SECONDS, best


def cuts(mono: np.ndarray, rate: int, first: float, bar: float) -> list[tuple[float, float, float, float]]:
    """(likeness, start, end, level in dB) of every cut, best first."""
    f = features(mono, rate)
    half = int(WINDOW_SECONDS * rate / HOP)
    loudness = np.sqrt((mono ** 2).mean())
    found = []
    for i in range(int((len(mono) / rate - first) / bar)):
        start = first + i * bar - LEAD_SECONDS
        if start < 0.05:
            continue
        for bars in range(PHRASE_BARS, 400, PHRASE_BARS):
            end = start + bars * bar
            a, b = round(start * rate / HOP), round(end * rate / HOP)
            if b + half > len(f):
                break
            if end - start < MIN_SECONDS:
                continue
            before = min(half, a)
            likeness = float((f[a - before:a + half] * f[b - before:b + half]).sum(axis=1).mean())
            opening = mono[int(start * rate):int((start + 2 * bar) * rate)]
            found.append((likeness, start, end, 20 * float(np.log10(np.sqrt((opening ** 2).mean()) / loudness))))
    return sorted(found, reverse=True)


def main() -> None:
    track = sys.argv[1]
    x, rate = sf.read(HERE / "suno" / f"{track}.flac", always_2d=True)
    first, bar, error = bar_grid(np.array([float(a) for a in sys.argv[2:]]))
    print(f"{track}: {240 / bar:.2f} bpm in 4/4, downbeats within {error * 1000:.0f} ms of the grid")
    mono = x.mean(axis=1)
    hits = onsets(mono, rate)
    for likeness, start, end, level in cuts(mono, rate, first, bar)[:8]:
        start, end, drums = on_the_hits(hits, start, end, bar)
        if drums < 0:
            continue
        print(f"{track}  [{start:.4f}, {end:.4f}]  {(end - start) / bar:.2f} bars  {end - start:.1f} s  "
              f"likeness {likeness:.2f}  drums {drums:.2f}  opening {level:+.1f} dB")


if __name__ == "__main__":
    main()
