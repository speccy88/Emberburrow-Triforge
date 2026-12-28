"""Exercise the map preview command with the same isolated setup as an installed launcher profile."""

import argparse
import json
import re

from preview import location, prepare
from runtime import WORK, RUNTIME, invoke, capture
from highlights import preview


def staged(label, rehearsal, index):
    if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", s) for s in [label, rehearsal]):
        raise ValueError("Invalid test name")
    installed = WORK / "launcher" / rehearsal / "store"
    folder = WORK / "runs" / label
    folder.mkdir(parents=True)
    game, profile = prepare(folder, installed / "game", installed / "profile")
    assert not (profile / "saves").exists()
    files = json.loads((game / "zelda3_world.json").read_text())
    for i in range(60):
        location(files, i)
    raw = folder / "raw"
    raw.mkdir()
    start = index is None
    frames = "100;815;1049" if start else "820;945"
    args = [
        RUNTIME / "Triforge",
        "--profile",
        profile,
        "--assets",
        game / "zelda3_assets.dat",
        "--VALBOIS_LANGUAGE=fr",
        "--TF_FAST=1",
        "--TF_NOAUDIO=1",
        "--TF_NOTOASTS=1",
        f"--TF_SHOT=-1,{frames},{raw}",
    ]
    if start:
        args.append("--TF_HOLD=" + preview(1048))
    else:
        spec, title = location(files, index)
        args.extend(["--TF_TESTHERE=" + spec, "--TF_TESTNAME=" + title])
    invoke(args, folder, 90)
    shots = capture(folder)
    assert len(shots) == len(frames.split(";")) and all(tuple(c["size"]) == (1280, 720) for c in shots)
    log = (profile / "Mods/mods.log").read_text()
    assert "Loaded 60 maps" in log and not re.search(r"Exception|\[error\]|Missing cue", log, re.I)
    if start:
        assert "Mirror 0 → 17" in log and "Area 17 · Valcendre" in log
    else:
        assert f"Area {index} · " in log
    result = {
        "starts": 60,
        "fromTitle": start,
        "destination": index if index is not None else 17,
        "shots": len(shots),
    }
    (folder / "verified.json").write_text(json.dumps(result, indent=2) + "\n")
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("rehearsal")
    parser.add_argument("--index", type=int, choices=range(60))
    options = parser.parse_args()
    staged(options.label, options.rehearsal, options.index)
