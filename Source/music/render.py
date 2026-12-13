# myoo-ignore: comments-in-file-header
"""Render the original multi-track MIDI scores to loopable 24-bit FLAC before running songs.py.

    python3 render.py /path/to/GeneralUser-GS.sf2 alpine_pass stadium

Uses GeneralUser GS 2.0.3 by S. Christian Collins (https://www.schristiancollins.com/generaluser),
tinysoundfont 0.3.7, mido, NumPy, SciPy and soundfile. Each score has a tempo track marking the
loop length, then one part per track. CC7 sets the relative mix level, CC10 the pan, CC91 the
room send and CC93 the dotted-eighth delay send. The release tails wrap into the next lap.
"""
import sys
from pathlib import Path

import mido
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt
from tinysoundfont import Synth

from mastering import RATE, samples

HERE = Path(__file__).resolve().parent


def part(synth: Synth, bank: int, track: mido.MidiTrack, tick: float, length: int) -> tuple[np.ndarray, dict]:
    audio = np.zeros((length, 2), dtype=np.float32)
    buffer = memoryview(audio).cast("B")
    pos = ticks = 0
    controls = {}
    for event in track:
        ticks += event.time
        end = samples(ticks * tick)
        if end > pos:
            synth.generate_simple(end - pos, buffer[pos * 8:end * 8])
            pos = end
        if event.type == "program_change":
            synth.program_select(event.channel, bank, 0, event.program, is_drums=event.channel == 9)
        elif event.type == "control_change":
            controls[event.control] = event.value
        elif event.type == "note_on":
            synth.noteon(event.channel, event.note, event.velocity)
        elif event.type == "note_off":
            synth.noteoff(event.channel, event.note)
    synth.generate_simple(length - pos, buffer[pos * 8:])
    synth.sounds_off()
    # Match the strong beats of each instrument before applying the score's mix, not its silent bars.
    power = np.mean(audio[:length // 2205 * 2205].reshape(-1, 2205, 2) ** 2, axis=(1, 2))
    level = np.sqrt(np.percentile(power[power > power.max() * 0.001], 90))
    pan = (controls[10] - 64) / 64
    audio *= np.sqrt([1 - pan, 1 + pan]) * (controls[7] / 100) ** 2 / level
    return audio, controls


def room() -> np.ndarray:
    """Decorrelated stereo reflections, rolling off the lows so the bass stays clear."""
    rng = np.random.default_rng(42)
    t = np.arange(samples(0.95)) / RATE
    impulse = rng.standard_normal((len(t), 2)) * (np.exp(-7.5 * t) * (t > 0.018))[:, None]
    impulse = sosfilt(butter(2, (320, 7200), btype="bandpass", fs=RATE, output="sos"), impulse, axis=0)
    return (impulse / np.linalg.norm(impulse, axis=0)).astype(np.float32)


def render(synth: Synth, bank: int, name: str) -> None:
    score = mido.MidiFile(HERE / "scores" / f"{name}.mid")
    clock, *tracks = score.tracks
    beat = next(e.tempo for e in clock if e.type == "set_tempo") / 1e6
    tick = beat / score.ticks_per_beat
    end = samples(sum(e.time for e in clock) * tick)
    dry = np.zeros((end + samples(3), 2), dtype=np.float32)
    send = np.zeros_like(dry)
    delay = samples(0.75 * beat)
    for track in tracks:
        audio, controls = part(synth, bank, track, tick, len(dry))
        dry += audio
        send += audio * (controls[91] / 450)
        if controls[93]:
            dry[delay:] += audio[:-delay, ::-1] * (controls[93] / 400)
    dry += fftconvolve(send, room(), axes=0)[:len(dry)]
    mix = sosfilt(butter(2, 32, btype="highpass", fs=RATE, output="sos"), dry, axis=0)
    tail = mix[end:]
    mix = mix[:end]
    mix[:len(tail)] += tail
    mix *= 0.90 / np.max(np.abs(mix))
    sf.write(HERE / "suno" / f"{name}.flac", mix, RATE, subtype="PCM_24")


def main() -> None:
    soundfont, *names = sys.argv[1:]
    synth = Synth(samplerate=RATE)
    bank = synth.sfload(soundfont)
    for name in names:
        render(synth, bank, name)


if __name__ == "__main__":
    main()
