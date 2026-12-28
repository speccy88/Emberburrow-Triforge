"""Exercise the four refuge gifts from a copy of a completed market run."""

import re
import json
from workcheck import ROOT, state, play
from pathlib import Path
import sys

echo = json.loads((ROOT / "tests/echoes.json").read_text())["hold"]


def gifts(label, data, source, which):
    if which == "spin":
        seq = [(a, b, c) for a, b, c in echo if b < 1150] + [(1195, 1199, 16), (1200, 1276, 17)]
        shots = [1225, 1274, 1283, 1296]
        end = 1320
    elif which == "rose":
        seq = [(a, b, c) for a, b, c in echo if b < 1316]
        for t in (1316, 1349, 1382, 1415):
            seq.extend([(t, t + 1, 18), (t + 2, min(t + 32, 1421), 16)])
        seq.extend((a, b, c) for a, b, c in echo if a >= 1422 and b <= 1552)
        shots = [1340, 1418, 1477, 1499, 1515]
        end = 1565
    elif which == "shield":
        # Keep facing the mushroom sentry instead of following the path up.
        seq = [(a, b, c) for a, b, c in echo if a < 5912] + [
            (5912, 5987, 64),
            (5988, 5989, 16),
            (5990, 5999, 128),
        ]
        shots = [5804, 5818, 6038, 6055, 6063, 6079, 6114]
        end = 6175
    else:
        raise ValueError(which)
    p = play(label + "-" + which, data, seq, [(end, "LeftShift,F9")], shots + [end + 12], source, 0)
    return verify(p, which)


def verify(p, which):
    log = (p / "profile/Mods/mods.log").read_text()
    world, after = state(p, 8)
    old = state(p, 0)[1]
    assert all(old["S" + str(i)] for i in range(690, 694))
    result = dict(test=which, world=world, kills=after["V8"] - old["V8"])
    if which == "spin":
        r = re.search(r"Wing · (\d+) · frame (\d+)", log)
        assert r and 29 < int(r[1]) <= 42 and result["kills"] == 1
        result.update(reach=int(r[1]), ordinaryLimit=29, frame=int(r[2]))
    if which == "rose":
        r = re.search(r"Rose · mana (\d+) · \+24 · frame (\d+)", log)
        assert r and log.count("Cast 10") == 4, log.splitlines()[-10:]
        result.update(manaBefore=int(r[1]) - 24, manaAfter=int(r[1]), frame=int(r[2]))
    if which == "shield":
        star = log.index("Star · sheltered · 9")
        shell = log.index("Shell · reflected")
        assert log.count("Star · sheltered · 9") == 1 and star < shell and "Defeat 9/11" in log[shell:]
        assert after.get("V202") == 1
        result.update(blocked=True, reflected=True, shooterDefeated=True)
    print(result, flush=True)
    (p / "verified.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


if __name__ == "__main__":
    for k in sys.argv[4:] or ["spin", "rose", "shield"]:
        gifts(sys.argv[1], Path(sys.argv[2]), sys.argv[3], k)
