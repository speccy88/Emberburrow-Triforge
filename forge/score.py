"""Prepare the original Sound recording for a clean, gapless in-game loop."""

from pathlib import Path
import subprocess
import wave
import numpy as np


def nocturne(path):
    with wave.open(str(Path(__file__).resolve().parents[1] / "assets/sound/valcendre.wav")) as w:
        assert w.getparams()[:4] == (2, 2, 48000, 48000 * 76)
        f = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float64) / 32768
    # Preserve the middle flute phrases. Overlap the two near-stationary string beds
    # in both channels, at the same sample. The seam is now inside a continuous bow.
    n = 7 * f
    a = (1 - np.cos(np.linspace(0, np.pi, n))) * 0.5
    loop = raw[12 * f : 68 * f].copy()
    loop[-n:] = np.sqrt(1 - a[:, None]) * loop[-n:] + np.sqrt(a[:, None]) * raw[5 * f : 12 * f]
    # A quiet performance with a wide dynamic range. Level it in broad phrases to
    # keep spells audible over the loud passage and the opening audible under wind.
    rms = (loop.reshape(-1, f // 10, 2) ** 2).mean((1, 2))
    weights = np.hanning(71)
    rms = np.sqrt(np.convolve(np.pad(rms, (35, 35), mode="wrap"), weights / weights.sum(), "valid"))
    gain = (np.median(rms) / rms) ** 0.60
    t = (np.arange(len(loop)) + 0.5) / (f / 10) - 0.5
    loop *= np.interp(t, np.arange(len(gain)), gain, period=len(gain))[:, None]
    loop *= min(0.615 / np.max(np.abs(loop)), 10 ** (-21.4 / 20) / np.sqrt(np.mean(loop**2)))
    assert np.max(np.abs(loop[0] - loop[-1])) < 0.02
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-nostdin",
            "-n",
            "-f",
            "f32le",
            "-ar",
            str(f),
            "-ac",
            "2",
            "-i",
            "pipe:",
            "-af",
            "aresample=44100",
            "-codec:a",
            "libmp3lame",
            "-b:a",
            "192k",
            "-map_metadata",
            "-1",
            "-metadata",
            "title=Valcendre · Ceux qui veillent",
            "-metadata",
            "artist=Emberburrow",
            str(path),
        ],
        input=loop.astype("<f4").tobytes(),
        check=True,
    )
