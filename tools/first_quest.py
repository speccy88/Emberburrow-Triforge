"""Regression for the restored 0.1 two-map quest, with no auto-accept/auto-reward."""

from runtime import ROOT, WORK, native
import json
import sys
import shutil


def make_slice():
    source = WORK / "slice"
    source.mkdir(exist_ok=True, parents=True)
    if (WORK / "rollback/original/data").exists():
        shutil.copytree(WORK / "rollback/original/data", source, dirs_exist_ok=True)
    else:
        import subprocess
        import tarfile
        import io

        data = subprocess.check_output(["git", "archive", "valbois-0.1:data"], cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(data)) as archive:
            archive.extractall(source, filter="data")
    path = source / "zelda3_events.json"
    book = json.loads(path.read_text())
    book["Events"] = [e for e in book["Events"] if e["Id"] not in (8, 9)]
    # The guard must initiate and close the quest in person. Stay on either side of the aisle.
    path.write_text(json.dumps(book, indent=2) + "\n")
    return source


if __name__ == "__main__":
    buttons = [
        (950, 967, 16),
        (1218, 1410, 16),
        (1480, 1620, 16),
        (1810, 1950, 32),
        (2020, 2165, 32),
        (2500, 2530, 128),
    ]
    for start, end in [(973, 1220), (1640, 1770), (2200, 2250)]:
        buttons.extend((t, t + 5, 256) for t in range(start, end, 24))
    hold = ";".join(f"{a}-{b}:{c}" for a, b, c in sorted(buttons))
    result = native(
        sys.argv[1],
        data=make_slice(),
        fast="--fast" in sys.argv,
        keys="2470-2474:LeftShift,F1;2560-2563:F1;2650-2654:LeftShift,F2",
        hold=hold,
        frames=[
            940,
            970,
            1035,
            1090,
            1160,
            1220,
            1400,
            1520,
            1624,
            1650,
            1760,
            1900,
            2020,
            2180,
            2228,
            2250,
            2330,
            2440,
            2470,
            2480,
            2540,
            2560,
            2610,
            2650,
            2690,
        ],
    )
    states = []
    for i in (0, 1):
        data = json.loads((result / f"profile/saves/save{i}.sav.mods").read_text())["FileData"]
        events, hero = data["MapEvents"], data["Triforge"]
        assert all(events.get(f"S{n}") for n in (1, 2, 3)) and events["V1"] == 1
        assert hero["ModItems.Owned"] == ["Project.Own1"] and hero["ModItems.Equipped"] == "Project.Own1"
        assert hero["World"] == "data.m1" and set(hero["Worlds.Visited"]) == {"data.m1", "data.m2"}
        states.append((hero, events))
    assert states[0] == states[1]
    assert "*** Loading slot 0" in (result / "stdout.txt").read_text()
    trace = {
        int(n): [m, int(x), int(y)]
        for n, m, _, _, x, y in (row.split() for row in (result / "trace.txt").read_text().splitlines())
    }
    assert (
        trace[2460][0] == "09" and trace[2550][1] > trace[2460][1] + 24 and trace[2610] == trace[2460]
    ), trace[2460]
    log = (result / "profile/testhere.log").read_text()
    assert any("rupees 25 " in line for line in log.splitlines() if "story at frame 2610" in line)
    print("PASS guide, lantern, guide, +25, save, step away, load and second save")
