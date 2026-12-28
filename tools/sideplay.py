"""Replay specific post-game actions with a release build and a *copy* of a test save."""

import argparse
import json
import re
from pathlib import Path
from runtime import ROOT, WORK, native


def sample(label, file):
    text = (WORK / "runs" / label / "profile/Mods/mods.log").read_text()
    seq = re.findall(r"Pad (\d+)-(\d+):(\d+)", text)
    actions = [tuple(map(int, r)) for r in seq]
    check = re.search(r"CHECK (\d+) ·", text)
    if not check:
        raise ValueError("Scenario did not finish")
    r = {"end": int(check[1]), "hold": actions}
    (ROOT / "tests" / file).write_text(json.dumps(r) + "\n")
    return r


def exercise(label, previous, scenario, data, shots=(), pack=None):
    r = json.loads((ROOT / "tests" / (scenario + ".json")).read_text())
    orig = json.loads((WORK / "runs" / previous / "profile/saves/save0.sav.mods").read_text())["FileData"][
        "MapEvents"
    ]
    seq = r["hold"]
    end = (r["end"] + 119) // 30 * 30
    hold = ";".join(f"{a}-{b}:{c}" for a, b, c in seq + [[end + 15, end + 44, 128]])
    keys = f"{end}-{end+2}:LeftShift,F1;{end+90}-{end+94}:F1;{end+180}-{end+183}:LeftShift,F2"
    args = {} if not pack else dict(project=pack / "after", mods_from=pack / "profile/Mods")
    run = native(
        label,
        data=data,
        boot="",
        use_mod=True,
        previous=previous,
        slot=0,
        fast=True,
        hold=hold,
        keys=keys,
        frames={*shots, end, end + 6, end + 60, end + 90, end + 120, end + 180, end + 210},
        settings={"display": {"showFps": "off"}},
        **args,
    )
    return verify(run, orig, scenario)


def verify(run, orig, scenario):
    a, b = [json.loads((run / f"profile/saves/save{n}.sav.mods").read_text())["FileData"] for n in (0, 1)]
    assert a["MapEvents"] == b["MapEvents"] and a["Triforge"] == b["Triforge"]
    state = b["MapEvents"]
    assert state["S9"] and state["V1"] == 4
    log = (run / "profile/Mods/mods.log").read_text()
    assert "Exception" not in log and (run / "stdout.txt").read_text().count("Loading slot 0") >= 2
    if scenario == "shops":
        assert [state[f"V{n}"] for n in (6, 7, 12, 13, 32, 33, 34, 35, 36, 37, 64)] == [
            orig["V6"] + 1,
            orig["V7"] + 1,
            orig["V12"] + (-30 if orig["V12"] >= 30 else 30),
            orig["V13"] + 12,
            22,
            3,
            4,
            6,
            1,
            5,
            3,
        ]
        assert log.count("Gear ") == 14
        assert "Gear Outfit · 32 · Worn · +0 · 0 · " in log and "Gear Polish · 0 · Worn · +2 · 40" in log
    elif scenario == "echoes":
        assert [state[f"V{n}"] for n in range(23, 27)] == [3, 3, 3, 3]
        assert [state[f"V{n}"] for n in range(76, 80)] == [2, 2, 2, 2]
        assert state["V13"] == orig["V13"] - 3 and state["V18"] == 0
        assert log.count("Found echo") == 4 and log.count("stone 2 · 0/3") >= 1
        for spell in (6, 7, 10):
            assert log.count(f"Cast {spell} ·") == 3
    elif scenario == "refuges":
        assert all(not orig.get(f"S{n}") and state[f"S{n}"] for n in range(690, 694))
        assert all(
            state[f"S{n}"] for n in [*range(680, 688), 700, 701, 704, 705, 708, 709, 710, 712, 713, 714, 715]
        )
        assert not state.get("S733") and state["V18"] == 0
        assert log.count("Together ") == 11
    else:
        raise ValueError(scenario)
    report = dict(
        scenario=scenario,
        switched=state["S9"],
        vaultChange=state.get("V12", 0) - orig.get("V12", 0),
        potions=[state["V6"], state["V7"]],
        arrows=state["V13"],
        echoes=[state.get("V" + str(n), 0) for n in range(23, 27)],
        goldInVault=state.get("V12", 0),
        items=[state.get(f"V{n}", 0) for n in range(32, 80)],
        verified_reload=True,
    )
    if scenario == "refuges":
        report.update(refuges=4, bridges=8, pairs=11, crossings=state["V29"] - orig["V29"])
    (run / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Verified", report)
    return run


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("previous")
    p.add_argument("scenario")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--capture")
    p.add_argument("--pack", type=Path)
    p.add_argument("--shots", type=lambda val: list(map(int, val.split(","))), default=[])
    args = p.parse_args()
    if args.capture:
        sample(args.capture, args.scenario + ".json")
    exercise(args.label, args.previous, args.scenario, args.data, args.shots, args.pack)
