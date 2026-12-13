# myoo-ignore: comments-in-file-header
"""Mastering shared by the More Tracks music and sound scripts.

master() brings a stereo or mono array at 44.1 kHz to a target loudness (ITU-R BS.1770 gated loudness) with a
look-ahead limiter that keeps true peaks under -1 dBTP after Vorbis encoding, and returns the Ogg file written with
soundfile (the local ffmpeg has no libvorbis). The limiter wraps around the end of a loop and holds the edge samples
of a song.
"""
import io

import numpy as np
import soundfile as sf
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import lfilter, resample_poly

RATE = 44100
CEILING_DB = -1.0


def samples(seconds: float) -> int:
    return int(round(seconds * RATE))


def k_weighted(x: np.ndarray) -> np.ndarray:
    """ITU-R BS.1770 K-weighting at 44.1 kHz (high shelf, then high pass)."""
    shelf_b = [1.53084123, -2.65097687, 1.16916688]
    shelf_a = [1.0, -1.66364907, 0.71279794]
    hp_b = [1.0, -2.0, 1.0]
    hp_a = [1.0, -1.98916967, 0.98919164]
    return lfilter(hp_b, hp_a, lfilter(shelf_b, shelf_a, x, axis=0), axis=0)


def loudness(x: np.ndarray) -> float:
    """Integrated loudness after ITU-R BS.1770-4: 400 ms blocks, absolute gate at -70 LUFS, relative gate at -10 LU."""
    power = (k_weighted(x) ** 2).sum(axis=1)
    total = np.concatenate([[0.0], np.cumsum(power)])
    block, hop = samples(0.4), samples(0.1)
    starts = np.arange(0, len(power) - block + 1, hop)
    blocks = (total[starts + block] - total[starts]) / block
    blocks = blocks[-0.691 + 10 * np.log10(blocks + 1e-20) > -70]
    relative = -0.691 + 10 * np.log10(blocks.mean()) - 10
    blocks = blocks[-0.691 + 10 * np.log10(blocks) > relative]
    return -0.691 + 10 * np.log10(blocks.mean())


def true_peak(x: np.ndarray) -> float:
    """Peak level in dBTP, from four times oversampling."""
    return 20 * np.log10(np.abs(resample_poly(x, 4, 1, axis=0)).max())


def limit(x: np.ndarray, ceiling_db: float, window: float = 0.01, mode: str = "wrap") -> np.ndarray:
    """Look-ahead limiter: the gain dips smoothly around every sample above the ceiling. mode is how the gain filters
    treat the ends ("wrap" for a loop, "nearest" for a song)."""
    width = samples(window) | 1
    ceiling = 10 ** (ceiling_db / 20)
    need = np.minimum(1.0, ceiling / np.maximum(np.abs(x).max(axis=1), 1e-12))
    gain = uniform_filter1d(minimum_filter1d(need, width, mode=mode), width, mode=mode)
    return x * gain[:, None]


def normalise(x: np.ndarray, target: float, ceiling_db: float, mode: str) -> np.ndarray:
    """Gain to the target loudness, limited under the ceiling, iterating since limiting lowers the loudness."""
    gain = 10 ** ((target - loudness(x)) / 20)
    out = limit(x * gain, ceiling_db, mode=mode)
    for _ in range(8):
        error = target - loudness(out)
        if abs(error) < 0.02:
            break
        gain *= 10 ** (error / 20)
        out = limit(x * gain, ceiling_db, mode=mode)
    return out


def encode(x: np.ndarray) -> bytes:
    buffer = io.BytesIO()
    # Large single writes crash libsndfile's Vorbis extrapolation on long music.
    channels = 1 if x.ndim == 1 else x.shape[1]
    with sf.SoundFile(buffer, mode="w", samplerate=RATE, channels=channels, format="OGG", subtype="VORBIS") as output:
        for start in range(0, len(x), 65536):
            output.write(x[start:start + 65536])
    return buffer.getvalue()


def decode(data: bytes) -> np.ndarray:
    return sf.read(io.BytesIO(data), always_2d=True)[0]


def master(x: np.ndarray, target: float, mode: str = "wrap") -> tuple[bytes, np.ndarray]:
    """The Ogg Vorbis file of x at the target loudness with its true peak under CEILING_DB, and the file decoded. The
    limiter's ceiling drops until the encoded file stays under it."""
    ceiling = CEILING_DB - 0.5
    for _ in range(5):
        data = encode(normalise(x, target, ceiling, mode))
        decoded = decode(data)
        over = true_peak(decoded) - (CEILING_DB - 0.1)
        if over <= 0:
            return data, decoded
        ceiling -= over + 0.1
    raise RuntimeError(f"could not keep the true peak under {CEILING_DB} dBTP")
