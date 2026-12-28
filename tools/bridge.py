"""Rewind two actual mirror puzzles using four independent native save slots."""

from runtime import native, ROOT
from pathlib import Path
import json
import sys


def run(label, data, trial):
    tape = json.loads((ROOT / "tests/campaign.json").read_text())
    delta, cut, tail, keys, photos = trial(tape)
    actions = [(a, min(b, cut), c) for a, b, c in tape["hold"] if a <= cut]
    actions += tail
    boot = "150-154:8;300-303:8;450-454:8;600-604:8"
    times = {delta + f: command for f, command in keys}
    path = native(
        label,
        boot="",
        use_mod=True,
        fast=True,
        data=data,
        timeout=195,
        settings={"display": {"showFps": "off"}},
        frames=set(times) | {delta + f for f in photos},
        keys=";".join(f"{t}-{t+2}:{k}" for t, k in times.items()),
        hold=";".join([boot] + [f"{a}-{b}:{c}" for a, b, c in actions]),
    )
    docs = [json.loads((path / f"profile/saves/save{n}.sav.mods").read_text())["FileData"] for n in range(4)]
    table = {
        int(t): [int(x), int(y)]
        for t, _, _, _, x, y in (row.split() for row in (path / "trace.txt").read_text().splitlines())
    }
    assert not any(x in (path / "profile/Mods/mods.log").read_text() for x in ["Exception", "[error]"])
    return path, docs, table, delta


def wheel(tape):
    t = tape["markers"]["wheel"]
    stop = t + 318
    # Rewind to the wheel and repeat the walk and crossing, without pressing X.
    tail = [(a + 480, min(b, stop) + 480, c) for a, b, c in tape["hold"] if t <= a <= stop and c != 256]
    keys = [
        (-2, "LeftShift,F1"),
        (283, "LeftShift,F2"),
        (478, "F1"),
        (809, "LeftShift,F3"),
        (880, "F2"),
        (1009, "LeftShift,F4"),
    ]
    return t, stop, tail, keys, [13, 189, 250, 317, 515, 671, 769, 929, 1043]


def reflection(tape):
    t = tape["markers"]["firstPair"]
    stop = t + 89
    # Move a few steps off the pad and cross back: this must cancel the first imprint.
    # Rewind to the active imprint. A walk to the second pad must now open the bridge.
    assert tape["markers"]["firstBridge"] == t + 158
    actions = [(t + 106, t + 106, 4), (t + 330, t + 407, 64)]
    keys = [
        (89, "LeftShift,F1"),
        (177, "LeftShift,F2"),
        (329, "F1"),
        (430, "LeftShift,F3"),
        (529, "F1"),
        (600, "LeftShift,F4"),
    ]
    return t, stop, actions, keys, [78, 155, 360, 398, 511, 568, 656]


def verify_wheel(label, data):
    path, docs, trace, t = run(label, data, wheel)
    early = (t + 320) // 30 * 30
    late = early + 480
    positions = {n: trace[n] for n in [early - 30, early, late, late + 30]}
    result = dict(
        positions=positions,
        states=[(d["Triforge"]["World"], d["MapEvents"].get("S610", False)) for d in docs],
    )
    print("Bridge states", result)
    assert result["states"] == [
        ("data.m35", False),
        ("data.m39", True),
        ("data.m39", False),
        ("data.m39", True),
    ]
    assert trace[early][1] < 230 and trace[late][1] == trace[late + 30][1] >= 256
    assert docs[1]["MapEvents"] == docs[3]["MapEvents"]
    (path / "bridge.json").write_text(json.dumps(result, indent=2) + "\n")


def verify_reflection(label, data):
    path, docs, trace, t = run(label, data, reflection)

    def info(d):
        s = d["MapEvents"]
        return (
            d["Triforge"]["World"],
            s.get("V200", 0),
            s.get("V201", 0),
            s.get("S700", False),
            s.get("S680", False),
        )

    states = [info(d) for d in docs]
    print("Two pawprints", states)
    original = ("data.m43", 700, 47, False, False)
    assert states == [original, ("data.m47", 0, 0, False, False), ("data.m43", 0, 0, True, True), original]
    assert docs[0]["MapEvents"] == docs[3]["MapEvents"]
    (path / "pads.json").write_text(
        json.dumps(dict(firstCrossing=t, states=states, verified=True), indent=2) + "\n"
    )


if __name__ == "__main__":
    data = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data"
    if len(sys.argv) < 4 or "wheel" in sys.argv:
        verify_wheel(sys.argv[1], data)
    if len(sys.argv) < 4 or "pads" in sys.argv:
        verify_reflection(sys.argv[1] + "-paw", data)
