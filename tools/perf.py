"""One non-accelerated run at a time. Keep full RGB views and crops of the engine's own counter."""

from runtime import native, ROOT, RUNTIME
from replay import tape
from pathlib import Path
from PIL import Image
from statistics import median
import json
import argparse
import os
import re

BOOT = "150-154:8;300-303:8;450-454:8;600-604:8"
BALANCED = {
    name: True
    for name in [
        "water",
        "waterSurface",
        "waterFoam",
        "reflections",
        "lights",
        "cloudShadows",
        "atmosphere",
        "softShadows",
    ]
}


def benchmark(
    label,
    data,
    record,
    mode="fast",
    end=4770,
    audio=False,
    resolution="auto",
    lines=720,
    vsync=True,
    shots=True,
    fill=False,
    smooth=True,
    profile=False,
):
    config = {
        "display": dict(
            resolution=resolution,
            fillScreen=fill,
            motionSmoothing=smooth,
            renderLines=lines,
            showFps="screen",
            aspectRatio="16:9",
            fpsLimit=60,
            vSync=vsync,
        )
    }
    if not profile:
        config["system"] = {"bugLog": False}
    if mode == "balanced":
        config["effects"] = BALANCED
    capture_frames = [120, 257, 360, 551, 833, 957, 1110, *range(1350, end, 240), end]
    if not shots:
        capture_frames = [833, end]
    sequence = ";".join([BOOT] + [f"{a}-{b}:{c}" for a, b, c in record["hold"] if a <= end])
    os.environ["VALBOIS_PROFILE_RENDER"] = "on"
    timing = RUNTIME / "profile.log"
    start = timing.stat().st_size if profile and timing.exists() else 0
    folder = native(
        label,
        data=data,
        boot="",
        settings=config,
        frames=capture_frames,
        hold=sequence,
        fast=False,
        use_mod=True,
        timeout=max(135, int(end / 25)),
        audio=audio,
        wav=True,
        extra=["--TF_PROFILE=1", "--TF_HITCHMS=38"] if profile else [],
    )
    if profile:
        with timing.open("rb") as raw:
            raw.seek(start)
            (folder / "profile.log").write_bytes(raw.read())
    stats = json.loads((folder / "process.json").read_text())
    # Exclude app startup and title; these are samples of this native process only.
    readings = [(cpu, mem / 1024) for t, cpu, mem in stats["samples"] if t > 18]
    report = dict(
        preset=mode,
        profile=profile,
        fill=fill,
        motionSmoothing=smooth,
        vsync=vsync,
        resolution=resolution,
        renderLines=lines,
        frames=end,
        elapsed=round(stats["elapsed"], 2),
        samples=len(readings),
        cpu_pct=round(median(r[0] for r in readings), 1),
        rss_median_MiB=round(median(r[1] for r in readings), 1),
        rss_peak_MiB=round(max(mem for _, mem in readings), 1),
    )
    log = (folder / "profile/Mods/mods.log").read_text()
    report["bosses"] = [
        line.split("] ")[-1].split(" · ")[0]
        for line in log.splitlines()
        if "boss True" in line and "Defeat" in line
    ]
    report["hud_intervals"] = []
    for a, b, n, micros in re.findall(r"Render (\d+) (\d+) (\d+) (\d+)", log):
        start, stop, count, us = map(int, (a, b, n, micros))
        report["hud_intervals"].append(
            dict(
                start=start,
                end=stop,
                frames=count,
                microseconds=us,
                hz=round(count * 1e6 / us, 2),
                capture=any(start <= t <= stop for t in capture_frames),
            )
        )
    report["counters"] = {}
    for n in capture_frames:
        with Image.open(folder / f"rgb/shot_{n}.png") as im:
            report["output"] = list(im.size)
            crop = im.crop((im.width - 200, 0, im.width, 78))
            crop.save(folder / f"fps-{n}.png")
            report["counters"][n] = None
    (folder / "metrics.json").write_text(json.dumps(report, indent=2) + "\n")
    print({k: v for k, v in report.items() if k not in ["counters", "hud_intervals"]})
    return folder


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("--mode", choices=["fast", "balanced"], default="fast")
    p.add_argument("--end", type=int, default=4770)
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--resolution", default="auto", choices=["auto", "1280x720", "1152x648", "960x540"])
    p.add_argument("--lines", default=720, type=int)
    p.add_argument("--fill", action="store_true")
    p.add_argument("--no-smoothing", action="store_true")
    p.add_argument("--no-vsync", action="store_true")
    p.add_argument("--sparse", action="store_true")
    p.add_argument("--capture")
    p.add_argument("--audio", action="store_true")
    p.add_argument(
        "--profile",
        action="store_true",
        help="Write native timings for diagnosis. Use a separate run for measuring FPS.",
    )
    args = p.parse_args()
    record = tape(args.capture) if args.capture else json.loads((ROOT / "tests/campaign.json").read_text())
    benchmark(
        args.label,
        args.data,
        record,
        args.mode,
        args.end,
        args.audio,
        args.resolution,
        args.lines,
        not args.no_vsync,
        not args.sparse,
        args.fill,
        not args.no_smoothing,
        args.profile,
    )
