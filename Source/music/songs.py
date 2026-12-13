# myoo-ignore: comments-in-file-header
"""Masters the track music of the mod from the lossless mixes in suno/.

    python3 songs.py [track ...]

suno/songs.json identifies Suno takes by clip id, local MIDI arrangements by score
and tempo, and procedural soundscapes by renderer and seed. The script reads each
lossless source (suno/<track>.flac) and resamples it to 44.1 kHz when necessary.
Songs are trimmed and faded. Circular sources retain every sample and use
wrapping limiter gain. Music/moretracks_<track>_music.ogg defaults to -16 LUFS.
A soundscape can specify a quieter target_lufs in the manifest.
"""
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

from mastering import RATE, loudness, master, true_peak

HERE = Path(__file__).resolve().parent
MUSIC_DIR = HERE.parents[1] / "Packages" / "org.mhkose.mod.moretracks" / "Music"
TARGET_LUFS = -16.0
SILENCE_DB = -60.0


def trimmed(x: np.ndarray) -> np.ndarray:
    """x without the silence before its first and after its last sample above SILENCE_DB."""
    loud = np.flatnonzero(np.abs(x).max(axis=1) > 10 ** (SILENCE_DB / 20))
    return x[loud[0]:loud[-1] + 1]


def faded(x: np.ndarray, seconds: float) -> np.ndarray:
    """x with a raised-cosine fade over its last seconds."""
    n = min(len(x), int(round(seconds * RATE)))
    if n == 0:
        return x
    out = x.copy()
    out[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0.0, np.pi, n)))[:, None]
    return out


def song(track: str, spec: dict) -> None:
    x, rate = sf.read(HERE / "suno" / f"{track}.flac", always_2d=True)
    looping = spec.get("loop", False)
    if rate != RATE:
        common = np.gcd(RATE, rate)
        x = resample_poly(x, RATE // common, rate // common, axis=0, padtype="wrap" if looping else "constant")
    if not looping:
        x = faded(trimmed(x), spec["fade_out"])
    data, decoded = master(x, spec.get("target_lufs", TARGET_LUFS), mode="wrap" if looping else "nearest")
    out = MUSIC_DIR / f"moretracks_{track}_music.ogg"
    out.write_bytes(data)
    print(f"{track}: {len(decoded) / RATE:.2f} s, {loudness(decoded):.2f} LUFS, true peak {true_peak(decoded):.2f} dBTP")


def main() -> None:
    songs = json.loads((HERE / "suno" / "songs.json").read_text(encoding="utf-8"))
    for track in sys.argv[1:] or songs:
        song(track, songs[track])


if __name__ == "__main__":
    main()
