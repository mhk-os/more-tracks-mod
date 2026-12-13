# myoo-ignore: comments-in-file-header
# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.4", "scipy==1.18.1", "soundfile==0.14.0"]
# ///
"""Synthesize The Junction's five-minute, seamless stereo void without samples.

From Source/music, with NumPy, SciPy and soundfile installed:
    python3 junction_ambient.py
    python3 songs.py the_junction
    python3 junction_ambient.py --verify

The inline dependency pins also allow `uv run --script junction_ambient.py`.
The manifest owns the seed and duration. No MIDI, SoundFont, recordings, network,
beat grid or musical scale is used. Synthesis runs at 22.05 kHz, then resamples
with circular padding to the 44.1 kHz / 24-bit lossless delivery format.

Every oscillator closes its phase over the complete loop, noise is periodic,
control curves wrap, and echoes/reverberation cross the boundary. There is no
fade-to-silence or duplicated crossfade passage at the join. Sub bass is centred;
upper air and reflections carry the width so mono playback retains the weight.
"""

import argparse
import json
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import irfft, rfft, rfftfreq
from scipy.signal import butter, resample_poly, sosfilt

from mastering import RATE, k_weighted, loudness, true_peak

HERE = Path(__file__).resolve().parent
SYNTH_RATE = RATE // 2
TAU = 2 * np.pi


def _control(rng: np.random.Generator, length: int, cycles: tuple[int, ...]) -> np.ndarray:
    """Smooth, independently phased movement, periodic only over the whole bed."""
    count = max(32, int(length / SYNTH_RATE * 20))
    phase = np.arange(count + 1, dtype=np.float64) * (TAU / count)
    curve = np.zeros_like(phase)
    for cycle in cycles:
        curve += rng.uniform(0.35, 1.0) * np.sin(phase * cycle + rng.uniform(0, TAU))
    curve /= np.max(np.abs(curve))
    return np.interp(np.arange(length) * (count / length), np.arange(count + 1), curve).astype(np.float32)


def _noise(rng: np.random.Generator, length: int, low: float, high: float) -> np.ndarray:
    """Unit-RMS, rounded-band pink noise with an exactly circular spectrum."""
    frequency = rfftfreq(length, 1 / SYNTH_RATE)
    shape = np.zeros_like(frequency)
    live = frequency > 0
    f = frequency[live]
    shape[live] = 1 / np.sqrt(f) / np.sqrt(1 + (low / f) ** 8) / np.sqrt(1 + (f / high) ** 8)
    spectrum = rng.standard_normal(len(frequency)) + 1j * rng.standard_normal(len(frequency))
    spectrum *= shape
    spectrum[0] = 0
    spectrum[-1] = spectrum[-1].real
    audio = irfft(spectrum, n=length).astype(np.float32)
    audio /= np.sqrt(np.mean(audio * audio))
    return audio


def _oscillator(frequency: np.ndarray, phase: float) -> np.ndarray:
    """Integrate a drifting frequency, correcting less than one cycle per loop."""
    angle = np.cumsum(frequency, dtype=np.float64) / SYNTH_RATE
    correction = (angle[-1] - round(angle[-1])) / len(angle)
    angle -= np.arange(1, len(angle) + 1) * correction
    angle *= TAU
    angle += phase
    np.sin(angle, out=angle)
    return angle.astype(np.float32)


def _wrap_add(bus: np.ndarray, audio: np.ndarray, start: int, pan: float, gain: float) -> None:
    """Place a mono event and its tail on a stereo circular timeline."""
    start %= len(bus)
    first = min(len(audio), len(bus) - start)
    gains = gain * np.sqrt([(1 - pan) / 2, (1 + pan) / 2])
    for channel in range(2):
        bus[start:start + first, channel] += audio[:first] * gains[channel]
        if first < len(audio):
            bus[:len(audio) - first, channel] += audio[first:] * gains[channel]


def _hollow(rng: np.random.Generator, seconds: float, centre: float) -> np.ndarray:
    """A distant, breath-excited cavity: slow arrival, falling inharmonic modes."""
    length = round(seconds * SYNTH_RATE)
    t = np.arange(length) / SYNTH_RATE
    position = t / seconds
    # The cavity swells gently without a nearby percussive attack.
    envelope = np.sin(np.pi * position) ** 2 * np.exp(-2.2 * position)
    body = np.zeros(length, dtype=np.float32)
    for ratio, level in ((1.0, 1.0), (1.413, 0.31), (2.137, 0.12)):
        start = centre * ratio * rng.uniform(0.93, 1.07)
        end = start * rng.uniform(0.63, 0.86)
        phase = TAU * (start * t + (end - start) * t * t / (2 * seconds))
        body += (np.sin(phase + rng.uniform(0, TAU)) * level).astype(np.float32)
    breath = _noise(rng, length, centre * 0.65, centre * 2.5)
    body *= 0.65 + 0.17 * breath
    body += breath * 0.24
    body *= envelope
    body /= np.sqrt(np.mean(body * body))
    return body


def _room(rng: np.random.Generator, send: np.ndarray) -> np.ndarray:
    """Dark, diffuse twenty-second chasm; all tails fold into the next lap."""
    length = round(20 * SYNTH_RATE)
    t = np.arange(length) / SYNTH_RATE
    output = np.empty_like(send)
    filters = butter(2, (105, 2350), btype="bandpass", fs=SYNTH_RATE, output="sos")
    for channel in range(2):
        impulse = rng.standard_normal(length) * np.exp(-t * 0.47)
        impulse *= 1 - np.exp(-t * 3.0)
        impulse = sosfilt(filters, impulse)
        impulse /= np.sqrt(np.sum(impulse * impulse))
        # Irregular cavern returns, not a tempo-synchronised delay.
        for delay, gain in ((0.431, 0.30), (1.173, -0.22), (2.719, 0.16), (4.883, -0.11)):
            impulse[round(delay * SYNTH_RATE)] += gain
        spectrum = rfft(send[:, channel])
        spectrum *= rfft(impulse, n=len(send))
        output[:, channel] = irfft(spectrum, n=len(send))
    return output


def synthesize(seconds: float, seed: int) -> np.ndarray:
    """Return the original circular stereo mix, before delivery mastering."""
    rng = np.random.default_rng(seed)
    length = round(seconds * SYNTH_RATE)
    mix = np.zeros((length, 2), dtype=np.float32)
    send = np.zeros_like(mix)

    # Slow pressure shifts, with no chords or low-end stereo cancellation.
    for centre, drift, level, cycles in (
        (29.3, 5.7, 0.090, (1, 3, 7)),
        (43.8, 8.3, 0.045, (2, 5, 11)),
        (91.7, 13.1, 0.019, (1, 4, 9)),
        (157.1, 20.7, 0.010, (2, 7, 13)),
    ):
        frequency = centre + drift * _control(rng, length, cycles)
        tone = _oscillator(frequency, rng.uniform(0, TAU))
        tone *= level * (0.50 + 0.43 * _control(rng, length, (1, 2, 5)))
        mix[:, 0] += tone
        mix[:, 1] += tone

    # Sparse, featureless air rather than a constant bright noise floor.
    for channel in range(2):
        wind = _noise(rng, length, 115, 1350)
        wind *= 0.009 * (0.53 + 0.46 * _control(rng, length, (1, 3, 8)))
        mix[:, channel] += wind
        send[:, channel] += wind * 0.5

    # An unquantised constellation, including a return whose tail crosses time 0.
    # The order/density is spatial, not an introduction / verse / climax sequence.
    positions = np.array([3.7, 19.2, 38.6, 55.1, 74.4, 93.8, 110.3, 132.7,
                          153.2, 169.9, 192.4, 209.6, 233.3, 253.8, 272.1, 291.4])
    for position in positions * (seconds / 300):
        duration = rng.uniform(4.5, 9.0)
        cavity = _hollow(rng, duration, rng.uniform(64, 172))
        pan = rng.uniform(-0.88, 0.88)
        gain = rng.uniform(0.023, 0.052)
        start = round(position * SYNTH_RATE)
        _wrap_add(mix, cavity, start, pan, gain * 0.15)
        _wrap_add(send, cavity, start, pan, gain)
        for delay, attenuation in ((rng.uniform(2.1, 3.8), 0.38), (rng.uniform(6.7, 9.6), 0.16)):
            _wrap_add(send, cavity, start + round(delay * SYNTH_RATE), -pan, gain * attenuation)

    # Overlapping filtered-noise grains fade in and out at irregular intervals.
    for _ in range(round(seconds * 0.8)):
        duration = rng.uniform(0.12, 0.95)
        low = rng.uniform(180, 680)
        grain = _noise(rng, round(duration * SYNTH_RATE), low, low * rng.uniform(1.7, 3.1))
        grain *= np.hanning(len(grain)) ** 1.5
        start = int(rng.integers(length))
        _wrap_add(send, grain, start, rng.uniform(-1, 1), rng.uniform(0.0015, 0.006))

    # Broad, almost subsonic apertures occasionally expose the depth behind the air.
    for position, centre, duration in ((46.3, 51.3, 19.7), (141.8, 37.1, 27.1), (241.2, 62.7, 23.3)):
        aperture = _hollow(rng, duration, centre)
        _wrap_add(mix, aperture, round(position * seconds / 300 * SYNTH_RATE), 0, 0.024)
        _wrap_add(send, aperture, round(position * seconds / 300 * SYNTH_RATE), -0.25, 0.018)

    mix += _room(rng, send) * 0.9
    # Remove infrasonic/DC content with a circular zero-phase response, not an IIR
    # startup transient. The high roll-off leaves room for gameplay and collapse SFX.
    frequency = rfftfreq(length, 1 / SYNTH_RATE)
    response = np.zeros_like(frequency)
    live = frequency > 0
    response[live] = 1 / np.sqrt(1 + (23 / frequency[live]) ** 8)
    response /= np.sqrt(1 + (frequency / 4100) ** 8)
    for channel in range(2):
        spectrum = rfft(mix[:, channel])
        spectrum *= response
        mix[:, channel] = irfft(spectrum, n=length)
    mix = resample_poly(mix, 2, 1, axis=0, padtype="wrap")
    mix *= 10 ** (-3 / 20) / np.max(np.abs(mix))
    return mix


def _report(path: Path) -> dict:
    audio, rate = sf.read(path, dtype="float32", always_2d=True)
    if rate != RATE or audio.shape[1] != 2:
        raise ValueError(f"Expected {RATE} Hz stereo: {path}")
    rms = np.sqrt(np.einsum("ij,ij->", audio, audio, dtype=np.float64) / audio.size)
    peak = np.max(np.abs(audio))
    power = np.sum(k_weighted(audio) ** 2, axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(power)))
    starts = np.arange(0, len(audio) - 3 * RATE + 1, RATE)
    short = -0.691 + 10 * np.log10((cumulative[starts + 3 * RATE] - cumulative[starts]) / (3 * RATE) + 1e-20)
    absolute = short[short > -70]
    gate = -0.691 + 10 * np.log10(np.mean(10 ** ((absolute + 0.691) / 10))) - 20
    gated = absolute[absolute > gate]
    seam = np.abs(audio[0] - audio[-1]).max()
    edge = np.concatenate((audio[-RATE:], audio[:RATE]))
    step99 = np.percentile(np.abs(np.diff(edge, axis=0)), 99)
    middle = (audio[:, 0] + audio[:, 1]) * 0.5
    side = (audio[:, 0] - audio[:, 1]) * 0.5
    return {
        "file": str(path.relative_to(HERE.parents[1])),
        "seconds": len(audio) / RATE,
        "sample_rate": rate,
        "channels": audio.shape[1],
        "integrated_lufs": round(float(loudness(audio)), 3),
        "true_peak_dbtp": round(float(true_peak(audio)), 3),
        "rms_dbfs": round(float(20 * np.log10(rms)), 3),
        "crest_db": round(float(20 * np.log10(peak / rms)), 3),
        "loudness_range_lu": round(float(np.percentile(gated, 95) - np.percentile(gated, 10)), 3),
        "short_term_min_max_lufs": [round(float(short.min()), 3), round(float(short.max()), 3)],
        "stereo_correlation": round(float(np.corrcoef(audio.T)[0, 1]), 4),
        "side_to_mid_db": round(float(10 * np.log10(np.mean(side * side) / np.mean(middle * middle))), 3),
        "loop_step_dbfs": round(float(20 * np.log10(max(seam, 1e-20))), 3),
        "loop_step_to_local_p99": round(float(seam / max(step99, 1e-20)), 3),
        "dc_dbfs": round(float(20 * np.log10(max(np.max(np.abs(audio.mean(axis=0))), 1e-20))), 3),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--verify", action="store_true", help="measure the lossless source and packaged Ogg; do not render")
    args = parser.parse_args()
    source = HERE / "suno" / "the_junction.flac"
    if args.verify:
        package = HERE.parents[1] / "Packages" / "org.mhkose.mod.moretracks" / "Music" / "moretracks_the_junction_music.ogg"
        print(json.dumps([_report(source), _report(package)], indent=2))
        return
    spec = json.loads((HERE / "suno" / "songs.json").read_text(encoding="utf-8"))["the_junction"]
    audio = synthesize(spec["duration"], spec["seed"])
    sf.write(source, audio, RATE, subtype="PCM_24")
    print(f"Rendered {source}: {len(audio) / RATE:.1f} s, stereo {RATE} Hz / PCM_24, seed {spec['seed']}")


if __name__ == "__main__":
    main()
