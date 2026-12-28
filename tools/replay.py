"""Capture an input tape from a playtest log and feed it back to the uninstrumented mod."""

from pathlib import Path
import hashlib
import json
import re
import argparse
from runtime import WORK, ROOT, native


def tape(label):
    log = (WORK / "runs" / label / "profile/Mods/mods.log").read_text()
    records = re.findall(r"Pad (\d+)-(\d+):(\d+)", log)
    actions = [tuple(map(int, r)) for r in records]
    win = re.search(r"WIN (\d+) · S9=True · lanterns=4 · tasks=(\d+) · pages=(\d+)", log)
    if not win:
        raise ValueError("The controller has not finished")
    end, tasks, pages = map(int, win.groups())
    assert all(0 <= a <= b < end and 0 < c < 4096 for a, b, c in actions)
    assert all(left[1] < right[0] for left, right in zip(actions, actions[1:]))
    keys = {
        "wheel": r"Deck 38 · .*?open True · frame (\d+)",
        "firstPair": r"Double 46 · plate 700 · .*?frame (\d+)",
        "firstBridge": r"Together 42 · 700 · gateway 680=True · frame (\d+)",
        "clock": r"Works 53 · state 0 · frame (\d+)",
        "signal": r"Express \d+ · best \d+ · frame (\d+)",
        "station": r"Works 59 · state 0 · frame (\d+)",
        "cart": r"Cart 55 · 20,21 · frame (\d+)",
        "cartDone": r"Cart 50 · 26,12 · frame (\d+)",
        "weir": r"Weir 51 · 1 · .*?frame (\d+)",
        "weirDone": r"Weir 56 · 6 · .*?frame (\d+)",
        "beam": r"Ray 52 · 1 · .*?frame (\d+)",
        "beamDone": r"Ray 52 · 15 · .*?True · frame (\d+)",
        "goldShield": r"Gilt 3 · .*?frame (\d+)",
        "lastChime": r"Chime 3 · .*?frame (\d+)",
        "abbey": r"Belfry 1 · 41 · frame (\d+)",
    }
    markers = {k: int(m[1]) for k, pattern in keys.items() if (m := re.search(pattern, log))}
    return dict(seed=4105, end=end, tasks=tasks, pages=pages, markers=markers, hold=actions)


def play(
    label,
    data,
    record,
    *,
    fast=True,
    audio=False,
    lang="fr",
    offset=0,
    shots=(),
    until=None,
    timeout=140,
    wav=False,
    settings=None,
    project=None,
    mods_from=None,
    title=False,
):
    t = record
    end = t["end"] + offset
    f = (end + 160) // 30 * 30
    seq = [(a + offset, b + offset, c) for a, b, c in t["hold"]]
    seq.extend([(end + 50, end + 51, 256), (f + 15, f + 44, 128)])
    hold = ";".join(f"{a}-{b}:{c}" for a, b, c in seq if until is None or a <= until)
    if title:
        assert seq[0][0] > 610
        hold = "150-154:8;300-303:8;450-454:8;600-604:8;" + hold
    keys = f"{f}-{f+2}:LeftShift,F1;{f+90}-{f+94}:F1;{f+180}-{f+183}:LeftShift,F2"
    frames = {*shots, end + 20, end + 65, f, f + 5, f + 60, f + 90, f + 120, f + 180, f + 200}
    if until:
        frames = {a for a in frames if a <= until} | {until}
    return native(
        label,
        data=data,
        project=project,
        mods_from=mods_from,
        boot="" if title else "start",
        settings=settings,
        fast=fast,
        use_mod=True,
        keys=keys,
        hold=hold,
        frames=frames,
        audio=audio,
        language=lang,
        timeout=timeout,
        wav=wav,
    )


def inspect(path, record):
    log = (path / "profile/Mods/mods.log").read_text()
    assert not re.search(r"Exception|\[error\]|not read|invalid|not found", log, re.I)
    states = []
    for slot in [0, 1]:
        obj = json.loads((path / f"profile/saves/save{slot}.sav.mods").read_text())
        data = obj["FileData"]
        s, h = data["MapEvents"], data["Triforge"]
        assert h["World"] == "data.m1", h["World"]
        visited = {k for k, rooms in h["Worlds.Visited"].items() if rooms}
        assert visited == {f"data.m{i}" for i in range(1, 61 if record["tasks"] == 12 else 35)}
        assert all(s.get("S" + str(i)) for i in range(1, 10))
        assert s["V1"] == 4 and s["V4"] == 16 and s["V18"] == 0
        assert {f"Project.Own{i}" for i in range(1, 11)} == set(h["ModItems.Owned"])
        assert s.get("V17", 0) == record["pages"]
        tasks = sum(bool(s.get(f"S{i}")) for i in [10, 11, 12, 13, 102, 104, 105, 106, 107, 109, 110, 115])
        assert tasks == record["tasks"]
        assert all(s.get(f"S{n+20}") and s.get(f"S{n+160}") for n in (2, 3, 4, 6, 8, 10, 12, 13, 15, 16))
        assert all(s.get(f"S{n+40}") for n in (2, 5, 7, 9, 11, 13, 15, 16))
        assert s.get("S220") and s["V29"] >= 34 and s["V30"] == 0
        assert all(s.get(f"S{240+n}") for n in (4, 8, 12, 16))
        assert all(s.get(f"S{280+n}") for n in (1, 2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 16))
        assert all(s.get(f"S{320+n}") for n in range(17))
        if record["tasks"] == 12:
            assert all(s.get(f"S{i}") for i in [221, 222, 223, 224, 225, *range(301, 317)])
            assert s["V27"] == 16
            pairs = [700, 701, 704, 705, 708, 709, 710, 712, 713, 714, 715]
            assert all(s.get(f"S{n}") for n in [*range(660, 668), *range(680, 688), *range(690, 694), *pairs])
            assert s["V200"] == s["V201"] == 0
            assert log.count("Together ") == 11 and log.count("Double ") == 11
            assert all(s.get(f"S{n}") for n in range(652, 658))
            assert all(s.get(f"S{n}") for n in [*range(720, 738), 740, 741, 742, 743])
            assert (s["V211"], s["V212"], s["V214"], s["V216"]) == (4, 4, 2, 0)
            assert 0 < s["V218"] <= 1800 and log.count("Express ") == 1
            assert (
                log.count("Cart stop ") == 1 and log.count("Cart 50 · ") == 8 and log.count("Cart 55 · ") == 4
            )
            assert "Weir 56 · 6 · keys True True" in log and "Ray 52 · 15 · 7 segments · 3 · True" in log
            assert log.count("Gilt ") == log.count("Chime ") == 3
            assert all(log.count(f"Belfry {stage} · ") == 1 for stage in range(1, 4))
            assert all(s.get(f"S{i}") for i in [*range(610, 619), *range(630, 638), *range(640, 646), 649])
            assert all(s.get(f"S{n+i}") for n in range(1, 17) for i in (60, 120, 140, 180))
        states.append([s, h])
    assert states[0] == states[1]
    stdout = (path / "stdout.txt").read_text()
    assert "*** Loading slot 0" in stdout
    trace = {
        int(n): (m, int(x), int(y))
        for n, m, _, _, x, y in (r.split() for r in (path / "trace.txt").read_text().splitlines())
    }
    f = (record["end"] + 160) // 30 * 30
    assert trace[f][0] == "09" and trace[f + 60][1] > trace[f][1] + 20 and trace[f + 120] == trace[f], (
        trace[f],
        trace[f + 60],
        trace[f + 120],
    )
    summary = dict(
        workshops=sum(bool(s.get("S" + str(j))) for j in range(730, 733)),
        expressTicks=s.get("V218", 0),
        chimes=log.count("Chime "),
        refuges=sum(bool(s.get(f"S{n}")) for n in range(690, 694)),
        boundPairs=log.count("Together "),
        shelteredHits=log.count("Star · sheltered · "),
        abbey=s.get("S643", False),
        dawn=s.get("S649", False),
        crossings=s["V29"],
        names=s.get("V27", 0),
        miette=s.get("S225", False),
        wards=4,
        tasks=tasks,
        pages=s.get("V17", 0),
        hero=h["World"],
        visited=len(visited),
        lanterns=s["V1"],
        rank=s["V10"],
        kills=s["V8"],
        knight=s["V19"],
        sword=s["V9"],
        itemCount=len(h["ModItems.Owned"]),
        equipped=h["ModItems.Equipped"],
        steps=[trace[f], trace[f + 60], trace[f + 120]],
        trace=hashlib.sha256((path / "trace.txt").read_bytes()).hexdigest(),
    )
    (path / "verified.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("Verified", summary)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("--recording", default="tests/campaign.json")
    parser.add_argument("--capture")
    parser.add_argument("--audio", action="store_true")
    parser.add_argument("--wav", action="store_true")
    parser.add_argument("--title", action="store_true")
    parser.add_argument("--normal", action="store_true")
    parser.add_argument("--hide-counter", action="store_true", help="Hide the FPS counter in screenshots")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--until", type=int)
    parser.add_argument("--lang", default="fr")
    parser.add_argument("--shots", type=lambda x: list(map(int, x.split(","))), default=[])
    args = parser.parse_args()
    r = tape(args.capture) if args.capture else json.loads(Path(args.recording).read_text())
    run = play(
        args.label,
        args.data,
        r,
        title=args.title,
        fast=not args.normal,
        audio=args.audio,
        wav=args.wav,
        offset=args.offset,
        shots=args.shots,
        until=args.until,
        timeout=max(210, r["end"] // (26 if args.normal else 285) + 100),
        lang=args.lang,
        settings={"display": {"showFps": "off"}} if args.hide_counter else None,
    )
    if not args.until:
        inspect(run, r)
