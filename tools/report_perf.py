"""Reconcile the on-screen FPS readings with separately timed HUD calls."""

import json
import sys
import subprocess
import statistics
from runtime import WORK


def summarize(label, readings=None):
    root = WORK / "runs" / label
    p = json.loads((root / "metrics.json").read_text())
    frames = list(map(int, p["counters"]))
    thumbs = [root / f"fps-{frame}.png" for frame in frames]
    # The first four pictures show a replaced title/file selector with no FPS value.
    subprocess.run(
        [
            "magick",
            "montage",
            "-font",
            "/System/Library/Fonts/Supplemental/Arial.ttf",
            *thumbs,
            "-tile",
            "5x",
            "-geometry",
            "+1+1",
            "-background",
            "black",
            root / "counters.png",
        ],
        check=True,
    )
    if readings is not None:
        values = [int(n) if n != "-" else None for n in readings.split(",")]
        assert len(values) == len(frames)
        p["counters"] = dict(zip(frames, values))
        warm = [v for n, v in p["counters"].items() if v and n >= 1350]
        p["counter_warm"] = dict(
            first=1350, n=len(warm), minimum=min(warm), median=statistics.median(warm), maximum=max(warm)
        )
    for label, rows in [
        ("all", p.get("hud_intervals", [])),
        ("no_shot", [row for row in p.get("hud_intervals", []) if not row["capture"]]),
    ]:
        rates = [r["hz"] for r in rows if r["start"] >= 1350]
        if rates:
            p["hud_" + label] = dict(
                n=len(rates),
                minimum=min(rates),
                median=round(statistics.median(rates), 2),
                maximum=max(rates),
            )
    (root / "reviewed.json").write_text(json.dumps(p, indent=2) + "\n")
    print({k: v for k, v in p.items() if k not in ("hud_intervals", "counters")})


if __name__ == "__main__":
    summarize(*sys.argv[1:])
