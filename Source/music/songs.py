# myoo-ignore: comments-in-file-header
"""Masters the track music of the mod from the Suno songs in suno/.

    python3 songs.py [track ...]

suno/songs.json lists each track's song, an instrumental that Suno made from the style and negative style there (the
clip id names the take, duration the length asked for). The script reads its lossless source (suno/<track>.flac) and
resamples it to 44.1 kHz. It trims the silence at both ends, fades out the last fade_out seconds where the take stops
abruptly and writes Music/moretracks_<track>_music.ogg at -16 LUFS like the music of the other mods.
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
    common = np.gcd(RATE, rate)
    x = resample_poly(x, RATE // common, rate // common, axis=0)
    data, decoded = master(faded(trimmed(x), spec["fade_out"]), TARGET_LUFS, mode="nearest")
    out = MUSIC_DIR / f"moretracks_{track}_music.ogg"
    out.write_bytes(data)
    print(f"{track}: {len(decoded) / RATE:.2f} s, {loudness(decoded):.2f} LUFS, true peak {true_peak(decoded):.2f} dBTP")


def main() -> None:
    songs = json.loads((HERE / "suno" / "songs.json").read_text())
    for track in sys.argv[1:] or songs:
        song(track, songs[track])


if __name__ == "__main__":
    main()
