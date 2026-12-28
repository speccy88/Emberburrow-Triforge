"""Match 44.1 kHz native game audio to mechanism activations in a full campaign log."""

import json
import re
import sys
from pathlib import Path

import numpy as np
from mix import pcm

HZ = 44100
TICKS = 60


def events(log):
    # TraceBeam is called both on entry and on rotation. The four lens bits
    # distinguish a change of direction from an identical beam on re-entry.
    def frames(prefix):
        return [int(f) for f in re.findall(prefix + r".*?frame (\d+)", log)]

    angles = [(int(a), int(f)) for a, f in re.findall(r"Ray \d+ · (\d+) · .*?frame (\d+)", log)]
    return {
        "vapeur": frames(r"Express \d+ ·"),
        "essieu": frames(r"Cart \d+ ·"),
        "ecluse": frames(r"Weir \d+ · [12] ·"),
        "prisme": [f for (a, _), (b, f) in zip(angles, angles[1:]) if a != b],
        "cristal": frames(r"Together \d+ · .+?=True"),
        "lueur": frames(r"Together \d+ · .+?=False"),
        "miroir": frames("Mirror 0 → 17 ·"),
    }


def align(mix, template, frame, high):
    # A game frame spans exactly 735 samples. Match the waveform continuously
    # in a one-second window, including the part preceding the action.
    x = pcm(mix, frame / TICKS - 0.35, len(template) / HZ + 1.0)
    if high:
        x = np.diff(x)
        template = np.diff(template)
    n = 1 << (len(x) + len(template)).bit_length()
    cc = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(template, n).conj())[: len(x) - len(template) + 1]
    i = int(cc.argmax())
    snippet = x[i : i + len(template)]
    score = float(cc[i] / np.sqrt((template @ template) * (snippet @ snippet)))
    return dict(frame=frame, delta_ms=round(1000 * (i / HZ - 0.35), 2), score=round(score, 4))


def check(folder):
    cues = events((folder / "profile/Mods/mods.log").read_text())
    assert [len(cues[k]) for k in ("vapeur", "essieu", "ecluse", "prisme", "cristal", "lueur")] == [
        1,
        12,
        2,
        4,
        8,
        3,
    ]
    assert cues["miroir"]
    report = {}
    for name, frames in cues.items():
        template = pcm(folder / f"base/zelda3_database/sounds/{name}.wav")
        rows = [
            align(folder / "mix.wav", template, f, name in ("cristal", "lueur", "prisme")) for f in frames
        ]
        report[name] = rows
        print(
            name,
            len(rows),
            "max abs ms",
            max(abs(t["delta_ms"]) for t in rows),
            "min score",
            min(t["score"] for t in rows),
        )
    (folder / "timing.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


if __name__ == "__main__":
    for case in sys.argv[1:]:
        check(Path(case))
