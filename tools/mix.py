"""Measure a private --TF_AUDIOWAV recording against the supplied music and sound bank."""

import json
import subprocess
import sys
import wave
import re
from pathlib import Path
import numpy as np

RATE = 4000


def mono(file, sec=None):
    opt = ["-t", str(sec)] if sec else []
    return np.frombuffer(
        subprocess.check_output(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-i",
                str(file),
                *opt,
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-f",
                "f32le",
                "pipe:1",
            ]
        ),
        "<f4",
    )


def pcm(file, start=0, seconds=None):
    with wave.open(str(file)) as w:
        hz = w.getframerate()
        if w.getsampwidth() != 2 or hz != 44100:
            raise ValueError(f"Expected PCM 16-bit 44100 Hz, got {w.getparams()}")
        w.setpos(int(start * hz))
        frames = w.readframes(int(seconds * hz) if seconds else w.getnframes())
        return np.frombuffer(frames, "<i2").reshape(-1, w.getnchannels()).mean(axis=1) / 32768


def check_lanterns(path, source):
    # Preserve the treble of the two new sounds. Correlate the first difference
    # of the actual 44.1 kHz mix near each logged in-game lantern conversation.
    lines = json.loads((source / "valbois.json").read_text())["lines"]
    log = (path / "profile/Mods/mods.log").read_text()
    out = []
    tone = np.diff(pcm(source / "sounds/lantern.wav"))
    for key, f, d in re.findall(r"Line (\d+) · frame (\d+) · floor (\d+)", log):
        if lines[int(key)]["speaker"] > -4:
            continue
        start = max(0, int(f) / 60 - 1)
        x = np.diff(pcm(path / "mix.wav", start, 5))
        if len(x) < len(tone):
            continue
        n = 1 << (len(x) + len(tone)).bit_length()
        cc = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tone, n).conj())[: len(x) - len(tone) + 1]
        i = int(np.argmax(cc))
        strength = float(cc[i] / (tone @ tone))
        best = x[i : i + len(tone)]
        corr = cc[i] / np.sqrt((tone @ tone) * (best @ best))
        out.append(
            dict(
                floor=int(d),
                frame=int(f),
                second=round(start + i / 44100, 4),
                gain=round(strength, 4),
                score=round(float(corr), 4),
            )
        )
    return out


def measure(run):
    path = Path(run)
    wav = path / "mix.wav"
    source = path / "base/zelda3_database"
    with wave.open(str(wav)) as w:
        duration = w.getnframes() / w.getframerate()
        pcm = np.frombuffer(w.readframes(w.getnframes()), "<i2")
        peak = max(int(pcm.max()), -int(pcm.min()))
        clipped = np.count_nonzero((pcm >= 32767) | (pcm <= -32768))
    data = mono(wav)
    size = 1 << (len(data) + RATE * 4).bit_length()
    fft = np.fft.rfft(data, n=size)
    energy = np.insert(np.cumsum(data * data, dtype=np.float64), 0, 0)

    def find(file):
        pattern = mono(file, 2.8)
        n = len(pattern)
        xx = np.dot(pattern, pattern)
        if xx < 1e-6:
            raise ValueError(file)
        score = np.fft.irfft(fft * np.conj(np.fft.rfft(pattern, n=size)))[: len(data) - n + 1]
        scores = score / np.sqrt(xx * np.maximum(0.001, energy[n:] - energy[:-n]))
        peak = int(scores.argmax())
        return dict(
            at_s=round(peak / RATE, 3),
            score=round(float(scores[peak]), 4),
            gain=round(float(score[peak] / xx), 4),
        )

    report = dict(duration_s=round(duration, 2), peak=peak, clipped=int(clipped), music={}, sounds={})
    for file in sorted((source / "music").glob("*.mp3")):
        report["music"][file.stem] = find(file)
    for key in [
        "miroir",
        "cendres",
        "glas",
        "lantern",
        "cristal",
        "miaou",
        "lueur",
        "essieu",
        "vapeur",
        "ecluse",
        "prisme",
        "tap",
        "blade",
        "hit",
        "gem",
        "lever",
        "coffer",
        "cloth",
    ]:
        report["sounds"][key] = find(source / "sounds" / f"{key}.wav")
    report["lantern_events"] = check_lanterns(path, source)
    print(json.dumps(report))
    (path / "mix-metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    measure(sys.argv[1])
