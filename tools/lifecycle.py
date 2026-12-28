"""Exercise stock file menus and interrupted interactions on disposable SSD profiles."""

import argparse
import json
import re
from pathlib import Path
from runtime import ROOT, native

BOOT = "150-154:8;300-303:8;450-454:8;600-604:8"


def first(stop):
    record = json.loads((ROOT / "tests/campaign.json").read_text())
    return ";".join([BOOT, *[f"{a}-{min(b,stop)}:{btn}" for a, b, btn in record["hold"] if a <= stop]])


def files(path, slot):
    return json.loads((path / f"profile/saves/save{slot}.sav.mods").read_text())["FileData"]


def check(path, **stats):
    log = (path / "profile/Mods/mods.log").read_text()
    assert not re.search("Exception|not read|invalid|not found", log, re.I)
    report = dict(result="ok", **stats)
    (path / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print(path.name, report, flush=True)


def run(label, data, steps):
    def play(tag, frames, **opts):
        return native(
            label + "-" + tag,
            data=data,
            use_mod=True,
            fast=True,
            frames=frames,
            timeout=145,
            settings={"display": {"showFps": "off"}},
            **opts,
        )

    if "chest" in steps:
        # A native state is saved while an open chest's dialogue is still active.
        # Restore it and try the very same chest another time.
        r = play(
            "chest",
            [1508, 1522, 1560, 1580, 1710, 1770, 1800],
            boot="",
            hold=first(1502)
            + ";1525-1527:256;1595-1597:256;1620-1623:256;1660-1662:256;1680-1682:256;1730-1755:128",
            keys="1508-1511:LeftShift,F1;1560-1563:F1;1710-1712:LeftShift,F2;1770-1772:LeftShift,F3",
        )
        a, b, c = [files(r, i)["MapEvents"] for i in (0, 1, 2)]
        assert a["V2"] > 0 and b["V2"] == 0 and c["V2"] == 0
        assert a["S61"] and a["S181"] and a["S220"]
        for k in ["V6", "V13", "V32", "S61", "V17", "S181"]:
            assert a[k] == b[k] == c[k]
        assert b["V6"] == 4 and b["V13"] == 16 and b["V32"] == 2 and b["V17"] == 1
        check(r, firstDialogue=a["V2"], afterDialogue=b["V2"], chest=True, potions=b["V6"], arrows=b["V13"])
    if "quit" in steps:
        r = play(
            "quit",
            [1570, 1620, 1710, 1750, 1800, 1900, 2010, 2190],
            boot="",
            hold=first(1517),
            keys="1570-1572:LeftShift,F1;1620-1624:LeftControl,Q;1800-1802:Enter;2010-2012:LeftShift,F2",
        )
        a, b = [files(r, i) for i in (0, 1)]
        stored = json.loads((r / "profile/saves/mods/MapEvents/file1.json").read_text())
        assert a["Triforge"]["World"] == "data.m2" and b["Triforge"]["World"] == "data.m1"
        for k in ("S1", "S220", "V6", "V13", "V32", "S61", "S181", "V4"):
            assert a["MapEvents"][k] == stored[k] == b["MapEvents"][k]
        assert stored["V29"] == b["MapEvents"]["V29"] == 2
        check(r, file=1, fromWorld="data.m2", toWorld="data.m1", crossings=2)
    if "cold" in steps:
        r = play(
            "cold",
            [12, 90, 240, 335, 360, 385, 460, 515],
            boot="",
            slot=0,
            previous=label + "-quit",
            hold="80-165:128;230-258:16;315-317:4;335-352:128;372-374:4",
            keys="240-242:LeftShift,F3;460-462:LeftShift,F4",
        )
        a, b, c = [files(r, i) for i in [0, 2, 3]]
        assert a["Triforge"]["World"] == b["Triforge"]["World"] == "data.m2"
        assert c["Triforge"]["World"] == "data.m19"
        for k in ["S61", "V32", "V13", "V17", "V6", "S220"]:
            assert a["MapEvents"][k] == b["MapEvents"][k] == c["MapEvents"][k]
        assert c["MapEvents"]["V29"] == 3
        lines = (r / "profile/Mods/mods.log").read_text()
        assert "restored True" in lines and "Mirror blocked 1 · 17,22" in lines
        check(r, restored=True, blocked=[17, 22], crossings=3, mirror="data.m19")
    if "death" in steps:
        r = play(
            "death",
            [952, 1510, 2200, 2270, 2600, 2900, 3320],
            boot="m:11:19:10:0",
            hold="2240-2243:256;2750-2830:16",
            keys="2900-2903:LeftShift,F1",
        )
        s = files(r, 0)
        assert s["Triforge"]["World"] == "data.m1" and s["MapEvents"]["V4"] == 16
        assert re.search(r"(?m)^\d+ 12 ", (r / "trace.txt").read_text())
        check(r, setup="testhere", fromWorld="data.m17", respawn="data.m1")
    if "copy" in steps:
        r = play(
            "copy",
            [100, 270, 346, 498, 548, 600, 732, 807, 857, 980],
            boot="",
            hold="150-154:8;220-223:8;300-304:8;385-388:32;400-402:32;415-418:32;440-443:256;480-483:256;515-518:256;555-559:16;570-574:256;625-630:32;640-642:32;660-663:32;680-683:32;710-713:8;744-747:32;778-781:256;820-823:256;870-873:8",
        )
        check(r, review="Use the captures to check the native confirmation and cancellation screens.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--steps", nargs="+", default=["chest", "quit", "cold", "death", "copy"])
    args = p.parse_args()
    run(args.label, args.data, args.steps)
