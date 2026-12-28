"""Pause a release campaign, then resume real workshop and abbey saves without editing them."""

import json
from pathlib import Path
import sys
from runtime import ROOT, native

TAPE = json.loads((ROOT / "tests/campaign.json").read_text())
M = TAPE["markers"]
CUTS = [
    M["clock"] + 253,
    M["station"] + 7,
    M["cart"] + 21,
    M["weir"] + 3,
    M["beam"] + 49,
    M["goldShield"] + 7,
    M["signal"] + 29,
]
START = [(150, 154, 8), (300, 303, 8), (450, 454, 8), (600, 604, 8)]


def state(path, n):
    data = json.loads((path / f"profile/saves/save{n}.sav.mods").read_text())["FileData"]
    return data["Triforge"]["World"], data["MapEvents"]


def play(label, data, inputs, keyframes, photos=(), source=None, n=-1):
    keys = ";".join(f"{t}-{t+2}:{k}" for t, k in keyframes)
    hold = ";".join(f"{a}-{b}:{c}" for a, b, c in inputs)
    path = native(
        label,
        data=data,
        boot="",
        previous=source,
        slot=n,
        fast=True,
        use_mod=True,
        timeout=200,
        settings={"display": {"showFps": "off"}},
        hold=hold,
        keys=keys,
        frames={*photos, *[t for t, k in keyframes]},
    )
    if source:
        assert f"Loading slot {n}" in (path / "stdout.txt").read_text()
    return path


def record(label, data):
    prefix = [(a, min(b, CUTS[5] + 2), c) for a, b, c in TAPE["hold"] if a <= CUTS[5] + 2]
    path = play(
        label,
        data,
        START + prefix,
        [(t, "LeftShift,F" + str(k + 1)) for k, t in enumerate(CUTS)],
        [max(CUTS) + 12],
    )
    for i, t in enumerate(CUTS):
        world, s = state(path, i)
        print(i, t, world, summary(s))
    return path


def summary(s):
    return {
        k: v
        for k, v in s.items()
        if v
        and k[1:].isdigit()
        and (
            k[0] == "V"
            and (211 <= int(k[1:]) <= 218 or k in ["V4", "V2", "V14"])
            or k[0] == "S"
            and (730 <= int(k[1:]) < 750 or 640 <= int(k[1:]) < 660)
        )
    }


NAMES = ["clock", "station", "cart", "sluice", "prism", "abbey"]


def resume(label, data, i):
    # The engine takes the quick state just before the next simulation tick.
    t = CUTS[i]
    dest = [CUTS[6], 10040, M["cartDone"] + 36, M["weirDone"] + 28, M["beamDone"] + 30, M["lastChime"] + 295][
        i
    ]
    delta = 3690 if i == 0 else 0
    actions = [
        (max(a, t + 1) - t + delta, min(b, dest) - t + delta, c)
        for a, b, c in TAPE["hold"]
        if a <= dest and b > t
    ]
    end = dest - t + delta
    keys = [(end, "LeftShift,F8")]
    photos = [15, end + 10]
    if i == 0:
        # Let the clock expire. Rewind and run exactly the inputs that made the record.
        keys = [(3600, "LeftShift,F8"), (3690, "F1"), (end, "LeftShift,F9")]
        photos = [10, 3450, 3790, end + 20]
    elif i == 1:
        # Try unvisited platform six, restore while its message is open, then a single X on four.
        actions = [(12, 97, 128), (99, 103, 16), (104, 105, 128), (110, 110, 256), (326, 326, 256)]
        keys = [(140, "LeftShift,F8"), (265, "F2"), (420, "LeftShift,F9")]
        photos = [10, 96, 156, 301, 460]
    path = play(label + "-" + NAMES[i], data, actions, keys, photos, label, i)
    return verify(path, i)


def verify(path, i):
    origin, old = state(path, i)
    world, s = state(path, 8 if i < 2 else 7)
    log = (path / "profile/Mods/mods.log").read_text()
    assert s["V4"] == old["V4"]
    extra = {}
    if i == 0:
        _, loss = state(path, 7)
        assert old["V217"] == 1 and 0 < old["V216"] < 3600
        assert not any(loss.get(k) for k in ("V216", "V217", "S733", "S737", "V218"))
        assert "Express expired" in log and s["S733"] and s["S737"] and s["V217"] == 3
        assert s["V14"] == old.get("V14", 0) + 1
        best = state(path, 6)[1]
        assert s["V218"] == best["V218"] and s["V29"] == best["V29"]
        extra.update(expired=True, originalTicks=best["V218"], resumedTicks=s["V218"])
    elif i == 1:
        here, denied = state(path, 7)
        assert here == origin == "data.m60" and denied["V2"] > 0 and denied["V4"] == 4
        assert not denied.get("S734") and not denied.get("S126")
        assert world == "data.m5" and s["S734"] and not s.get("V2")
        extra.update(unvisited=6, declined=True, visited=4, onePress=True)
    elif i == 2:
        assert (old["V211"], old["V212"]) == (2, 1)
        assert world == "data.m51" and (s["V211"], s["V212"]) == (4, 4)
        assert s["S730"] and log.count("Cart ") == 9
        extra.update(pushes=9)
    elif i == 3:
        assert old["V214"] == 1 and not old.get("S735")
        assert s["V214"] == 2 and s["S735"] and s["S736"] and s["S731"] and world == "data.m57"
        assert "Weir 56 · 6 · keys True True" in log
        extra.update(keys=2)
    elif i == 4:
        assert old["S740"] and not old.get("S741")
        assert s["S732"] and all(s[f"S{n}"] for n in range(740, 744))
        assert "Ray 52 · 15 · 7 segments · 3 · True" in log
        extra.update(segments=7, wells=2)
    elif i == 5:
        assert old["S654"] and not old.get("S657")
        assert s["S657"] and s["S642"] and s["S643"]
        assert "Chime 3 · 10 · 37" in log and "Belfry 3 · 41" in log
        assert "boss True · restored True" in log
        extra.update(phase=3, restoredBoss=True)
    result = dict(scenario=NAMES[i], start=origin, end=world, passed=True, **extra)
    print(result, flush=True)
    (path / "verified.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    label = sys.argv[1]
    data = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data"
    scenarios = sys.argv[3:]
    if not scenarios:
        folder = record(label, data)
        results = [resume(label, data, i) for i in range(len(NAMES))]
        (folder / "verified.json").write_text(json.dumps(results, indent=2) + "\n")
    else:
        for name in scenarios:
            resume(label, data, NAMES.index(name))
