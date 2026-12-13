# myoo-ignore: comments-in-file-header
# /// script
# requires-python = ">=3.13"
# dependencies = ["numpy==2.5.4", "scipy==1.18.1", "soundfile==0.14.0"]
# ///
"""Render Orbital Overdrive, the instrumental loop for To Moon and Back.

From Source/music: python3 moon_eurobeat.py && python3 songs.py moon_and_back
All parts, including the drum kit, are synthesized here. The score uses MIDI
pitches (zero for a rest) and durations in sixteenths. Each row is one bar.
"""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.fft import irfft, rfft
from scipy.signal import butter, sosfilt

from mastering import RATE, samples

HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "suno" / "songs.json").read_text(encoding="utf-8"))["moon_and_back"]
STEP = 60 / SPEC["bpm"] / 4
TAU = 2 * np.pi

# Bass root, then close inversions for the offbeat stabs and the lunar strings.
CHORDS = {
    "F#m": (30, 57, 61, 66), "A": (33, 57, 61, 64), "Bm": (35, 59, 62, 66),
    "C#m": (37, 56, 61, 64), "D": (38, 57, 62, 66), "E": (40, 59, 64, 68),
    "sus": (37, 56, 61, 66), "C#7": (37, 59, 65, 68),
}

# Three short launches and a long answer, then a climb to the high C sharp.
LAUNCH = (3, 1, 2, 2, 3, 1, 2, 2)
HOOK = (
    ("F#m", LAUNCH, (73, 78, 78, 76, 78, 81, 80, 76)),
    ("D", LAUNCH, (69, 74, 74, 73, 74, 78, 76, 73)),
    ("A", (4, 2, 1, 1, 3, 1, 2, 2), (73, 69, 71, 73, 76, 73, 81, 80)),
    ("E", (6, 1, 1, 2, 2, 2, 2), (76, 0, 71, 76, 78, 80, 76)),
    ("D", LAUNCH, (74, 78, 78, 76, 78, 81, 80, 78)),
    ("E", LAUNCH, (76, 80, 80, 78, 80, 83, 81, 80)),
    ("F#m", (5, 1, 2, 3, 1, 2, 2), (85, 83, 81, 80, 81, 78, 76)),
    ("C#7", (3, 1, 2, 2, 4, 1, 1, 1, 1), (77, 78, 80, 77, 73, 68, 71, 73, 77)),
)
CITY = (
    ("F#m", (2, 3, 1, 2, 4, 2, 2), (0, 66, 68, 69, 73, 0, 69)),
    ("C#m", (2, 3, 1, 2, 6, 2), (68, 0, 64, 68, 71, 68)),
    ("D", (2, 3, 1, 2, 4, 2, 2), (0, 66, 68, 69, 74, 0, 73)),
    ("E", (3, 1, 2, 2, 4, 4), (71, 73, 76, 71, 68, 0)),
    ("F#m", (2, 3, 1, 2, 4, 2, 2), (0, 66, 68, 69, 73, 76, 78)),
    ("C#m", (4, 2, 2, 5, 1, 2), (80, 76, 73, 71, 73, 68)),
    ("D", (3, 1, 2, 2, 3, 1, 4), (69, 71, 74, 78, 76, 74, 73)),
    ("E", (2, 2, 2, 2, 4, 2, 2), (71, 68, 71, 76, 80, 0, 76)),
)
LIFT = (
    ("D", (6, 2, 3, 1, 2, 2), (78, 74, 69, 71, 73, 74)),
    ("E", (6, 2, 3, 1, 2, 2), (76, 71, 68, 69, 71, 76)),
    ("C#m", (3, 1, 2, 2, 4, 4), (73, 76, 80, 81, 80, 76)),
    ("F#m", (8, 2, 2, 2, 2), (78, 0, 73, 76, 78)),
    ("Bm", (4, 2, 2, 6, 2), (83, 81, 80, 78, 76)),
    ("D", (4, 2, 2, 6, 2), (81, 80, 78, 74, 76)),
    ("sus", (4, 2, 2, 4, 4), (78, 80, 78, 73, 78)),
    ("C#7", (6, 2, 2, 1, 1, 4), (77, 80, 83, 81, 80, 0)),
)
ORBIT = (
    ("D", (3, 1, 4, 8), (85, 86, 85, 81)),
    ("A", (6, 2, 4, 4), (80, 76, 73, 0)),
    ("E", (3, 1, 4, 8), (83, 85, 83, 80)),
    ("F#m", (6, 2, 4, 4), (81, 78, 73, 0)),
    ("D", (3, 1, 4, 4, 2, 2), (85, 86, 85, 81, 78, 81)),
    ("Bm", (3, 1, 4, 4, 2, 2), (83, 85, 83, 78, 74, 78)),
    ("sus", (4, 4, 4, 4), (73, 78, 80, 83)),
    ("C#7", (6, 2, 4, 4), (85, 83, 80, 77)),
)
SECTIONS = (HOOK, CITY, LIFT, HOOK, ORBIT, HOOK)


def _saw(phase: np.ndarray, rolloff: np.ndarray) -> np.ndarray:
    # Sum sin(n*phase) * rolloff**n / n analytically. Rolling off the upper
    # partials here lets the filter close on each note without aliasing a ramp.
    return np.arctan2(rolloff * np.sin(phase), 1 - rolloff * np.cos(phase))


@lru_cache(maxsize=256)
def _note(voice: str, pitch: int, steps: int) -> np.ndarray:
    hz = 440 * 2 ** ((pitch - 69) / 12)
    hold = STEP * steps * (0.8 if steps <= 2 else 0.95)
    attack, release = {"bass": (.002, .025), "bell": (.002, .32), "pad": (.09, .3),
                       "stab": (.004, .05), "lead": (.003, .06)}[voice]
    t = np.arange(samples(hold + release)) / RATE
    envelope = np.minimum(t / attack, 1) * np.clip(1 - (t - hold) / release, 0, 1) ** 2
    phase = TAU * hz * t
    if voice == "bass":
        edge = _saw(phase, np.exp(-hz / (280 + 1500 * np.exp(-33 * t))))
        tone = np.tanh(.94 * np.sin(phase) + .58 * edge + .22 * np.sin(phase * 2))
    elif voice == "bell":
        tone = np.sin(phase + 2.2 * np.exp(-19 * t) * np.sin(phase * 3.005)) * np.exp(-4.4 * t)
    else:
        if voice == "lead":
            # Scoop up into the brass attack. Vibrato only comes in on held notes.
            phase += TAU * hz * .0014 * np.exp(-85 * t)
            phase += .46 * np.sin(TAU * 5.7 * t) * np.clip((t - .12) * 7, 0, 1)
            cutoff = 2400 + 2400 * np.exp(-18 * t)
            envelope *= .76 + .24 * np.exp(-12 * t)
        elif voice == "stab":
            cutoff = 750 + 3300 * np.exp(-25 * t)
            envelope *= np.exp(-6 * t)
        else:
            cutoff = 820 + 410 * np.sin(TAU * t * .6)
        rolloff = np.exp(-hz / cutoff)
        centre = _saw(phase, rolloff)
        if voice == "lead":
            centre += .32 * _saw(phase * 2, rolloff ** 2)
        tone = np.empty((len(t), 2))
        for channel, side in enumerate((-1, 1)):
            wide = _saw(phase * (1 + side * .004), rolloff)
            wide += _saw(phase * (1 - side * .008) + side * 1.7, rolloff)
            tone[:, channel] = np.tanh(.64 * centre + .42 * wide)
        return (tone * envelope[:, None]).astype(np.float32)
    return (tone * envelope).astype(np.float32)[:, None]


def _kit(rng: np.random.Generator) -> dict[str, np.ndarray]:
    """One pitched kick, snare and staggered clap, plus filtered metal and air."""
    def noise(t: np.ndarray, low: int, high: int) -> np.ndarray:
        bands = butter(2, (low, high), btype="bandpass", output="sos", fs=RATE)
        return sosfilt(bands, rng.standard_normal(len(t)))

    t = np.arange(samples(.35)) / RATE
    phase = TAU * (48 * t - 2.3 * np.exp(-49 * t) - .55 * np.exp(-400 * t))
    kick = np.tanh(2.4 * np.sin(phase) * np.exp(-15 * t)) + noise(t, 2300, 8500) * np.exp(-440 * t)
    snare = .78 * np.sin(TAU * (185 * t - 1.4 * np.exp(-86 * t))) * np.exp(-25 * t)
    clap = sum(np.where(t >= hit, np.exp(-125 * (t - hit)), 0) for hit in (0, .009, .019))
    snare += noise(t, 920, 9800) * (.58 * np.exp(-15 * t) + .63 * clap)
    metal = noise(t, 6500, 15800)
    kit = {"kick": kick, "snare": snare, "hat": metal * np.exp(-77 * t), "open": metal * np.exp(-17 * t)}
    for key, wave in kit.items():
        wave *= np.minimum(1, t * 2800) * np.minimum(1, (t[-1] - t) * 150)
        kit[key] = wave.astype(np.float32)[:, None]
    t = np.arange(samples(16 * STEP)) / RATE
    spray = np.column_stack([noise(t, 2400, 14300) for _ in range(2)])
    kit["crash"] = (spray * (np.exp(-4 * t) * np.minimum(1, t * 500))[:, None]).astype(np.float32)
    rise = np.sin(.5 * np.pi * t / t[-1]) ** 5 * np.minimum(1, (t[-1] - t) * 125)
    kit["rush"] = (spray * rise[:, None]).astype(np.float32)
    return kit


def _arrange(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    kit = _kit(rng)
    length = samples(STEP * 16 * sum(map(len, SECTIONS)))
    # Keep one bar of spill, folded back before the circular room and delay.
    rhythm = np.zeros((length + samples(STEP * 16), 2), dtype=np.float32)
    lead = np.zeros_like(rhythm)
    keys = np.zeros_like(rhythm)
    duck = np.ones(len(rhythm), dtype=np.float32)
    t = np.arange(samples(STEP * 3)) / RATE
    pump = 1 - .58 * np.exp(-t / .06) * np.minimum(1, t / .004)

    def play(bus: np.ndarray, at: int, wave: np.ndarray, gain: float, pan: float = 0) -> None:
        start = samples((bar * 16 + at) * STEP)
        bus[start:start + len(wave)] += wave * (gain * np.sqrt([1 - pan, 1 + pan])).astype(np.float32)

    def groove(root: int, triad: list[int], floating: bool, build: bool) -> None:
        if row == 0:
            play(rhythm, 0, kit["crash"], .12)
        if row == 7:
            play(rhythm, 0, kit["rush"], .09 if build else .05)
        for i in range(3 if build else 4):
            beat = i * 4
            if not floating or (i == 0 and row >= 2):
                play(rhythm, beat, kit["kick"], .85)
                start = samples((bar * 16 + beat) * STEP)
                duck[start:start + len(pump)] = pump
            if i in ((2,) if floating else (1, 3)):
                play(rhythm, beat, kit["snare"], .49 if floating else .66)
            if floating:
                play(rhythm, beat + 2, kit["hat"], .086, .5)
                continue
            play(rhythm, beat, kit["hat"], .09, -.35)
            play(rhythm, beat + 2, kit["open"], .155, .25)
            if i % 2 or section == 5:
                play(rhythm, beat + 3, kit["hat"], .07, -.5)
            # The low root, high octave and short answering fifth leave
            # the attack of every kick uncovered.
            play(keys, beat + 1, _note("bass", root, 1), .44)
            play(keys, beat + 2, _note("bass", root + 12, 1), .36)
            play(keys, beat + 3, _note("bass", root + (7 if i == 3 else 0), 1), .39)
            if phrase is not CITY or i % 2:
                for pitch in triad:
                    play(keys, beat + 2, _note("stab", pitch, 2), .145)

    bar = 0
    for section, phrase in enumerate(SECTIONS):
        for row, (chord, durations, notes) in enumerate(phrase):
            root, *triad = CHORDS[chord]
            floating = phrase is ORBIT and row < 6
            build = phrase in (ORBIT, LIFT) and row == 7
            groove(root, triad, floating, build)
            if row in (3, 7) and not floating:
                for i in range(8 if build else 3):
                    play(rhythm, (8 if build else 13) + i, kit["snare"], .17 + i * .046, .1 * (i - 3))
            if phrase in (ORBIT, LIFT) or section == 5:
                for pitch in triad:
                    play(keys, 0, _note("pad", pitch, 16), .105 if floating else .069)
            if floating:
                play(keys, 0, _note("bass", root, 16), .25)
            if phrase in (CITY, ORBIT) or section == 5:
                for i, degree in enumerate((0, 2, 1, 2, 0, 1, 2, 1)):
                    play(keys, i * 2, _note("bell", triad[degree] + 12, 1), .075, .58 * (-1) ** i)

            at = 0
            for pitch, duration in zip(notes, durations, strict=True):
                if not pitch:
                    at += duration
                    continue
                if floating:
                    play(lead, at, _note("bell", pitch, duration), .43)
                else:
                    play(lead, at, _note("lead", pitch, duration), .45 if at % 4 == 0 else .39)
                if section == 5 or (section == 3 and row >= 4):
                    # Thirds below in F sharp minor. Raise E to E sharp on the dominant.
                    major = pitch % 12 in (1, 5, 6) or (pitch % 12 == 8 and chord != "C#7")
                    third = 4 if major else 3
                    play(lead, at, _note("lead", pitch - third, duration), .17, -.32)
                at += duration
            bar += 1

    for bus in (rhythm, keys, lead):
        bus[:len(bus) - length] += bus[length:]
    keys[:length] *= duck[:length, None]
    return rhythm[:length], keys[:length], lead[:length]


def _mix() -> np.ndarray:
    rng = np.random.default_rng(SPEC["seed"])
    mix, keys, lead = _arrange(rng)
    length = len(mix)
    mix += keys
    mix += lead
    for steps, level, echo in ((3, .155, lead[:, ::-1]), (6, .07, lead)):
        delay = samples(steps * STEP)
        mix[delay:] += level * echo[:-delay]
        mix[:delay] += level * echo[-delay:]
    t = np.arange(samples(.95)) / RATE
    band = butter(2, (430, 6800), btype="bandpass", output="sos", fs=RATE)
    for channel in range(2):
        room = sosfilt(band, rng.standard_normal(len(t)) * np.exp(-7 * t) * (t > .021))
        room /= np.linalg.norm(room)
        send = .13 * lead[:, channel] + .06 * keys[:, channel]
        mix[:, channel] += irfft(rfft(send) * rfft(room.astype(np.float32), n=length), n=length)
    np.tanh(mix, out=mix)
    mix *= .9 / np.max(np.abs(mix))
    return mix


if __name__ == "__main__":
    audio = _mix()
    source = HERE / "suno" / "moon_and_back.flac"
    sf.write(source, audio, RATE, subtype="PCM_24")
    print(f"Rendered {source}: {len(audio) / RATE:.2f} s, stereo {RATE} Hz / PCM_24, {SPEC['bpm']} BPM")
