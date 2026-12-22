# myoo-ignore: comments-in-file-header
"""Masters the track music of the mod from the lossless mixes in suno/.

    python3 songs.py [track ...]

suno/songs.json identifies the Suno takes by clip id. The script reads each
lossless source (suno/<track>.flac), takes the loop between the 2 times in "cut"
(seconds, from loop_points.py) and resamples it to 44.1 kHz when necessary. The
last "crossfade" seconds blend into the music before the cut, so the end runs
into the start. Music/moretracks_<track>_music.ogg defaults to -16 LUFS.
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
CROSSFADE = 0.02


def looped(x: np.ndarray, rate: int, cut: list[float], seconds: float) -> np.ndarray:
    """The part of x between the 2 times of cut, its last seconds blended with what precedes the first."""
    start, end = (int(round(t * rate)) for t in cut)
    n = int(round(seconds * rate))
    if not n <= start < end <= len(x):
        raise ValueError(f"cut {cut} with a {seconds} s crossfade does not fit a song of {len(x) / rate:.2f} s")
    out = x[start:end].copy()
    angle = np.linspace(0.0, np.pi / 2, n)[:, None]
    # Matching audio adds up at equal gain, unrelated textures at equal power.
    a, b = out[-n:], x[start - n:start]
    alike = max(0.0, float((a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum() + 1e-12)))
    rise = alike * np.sin(angle) ** 2 + (1 - alike) * np.sin(angle)
    fall = alike * np.cos(angle) ** 2 + (1 - alike) * np.cos(angle)
    out[-n:] = a * fall + b * rise
    return out


def song(track: str, spec: dict) -> None:
    x, rate = sf.read(HERE / "suno" / f"{track}.flac", always_2d=True)
    x = looped(x, rate, spec["cut"], spec.get("crossfade", CROSSFADE))
    if rate != RATE:
        common = np.gcd(RATE, rate)
        # Resampled with a second of the loop on both sides, so the filter sees the join as it plays.
        around = np.concatenate([x[-rate:], x, x[:rate]])
        x = resample_poly(around, RATE // common, rate // common, axis=0)[RATE:-RATE]
    data, decoded = master(x, spec.get("target_lufs", TARGET_LUFS))
    out = MUSIC_DIR / f"moretracks_{track}_music.ogg"
    out.write_bytes(data)
    print(f"{track}: {len(decoded) / RATE:.2f} s, {loudness(decoded):.2f} LUFS, true peak {true_peak(decoded):.2f} dBTP")


def main() -> None:
    songs = json.loads((HERE / "suno" / "songs.json").read_text(encoding="utf-8"))
    for track in sys.argv[1:] or songs:
        song(track, songs[track])


if __name__ == "__main__":
    main()
