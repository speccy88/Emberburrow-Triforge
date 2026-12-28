"""Exercise the real keyboard bindings and language setting without a gamepad tape."""

from runtime import ROOT, native
from pathlib import Path
import json
import sys


def keys(label, data):
    timeline = [
        (150, 154, "Enter"),
        (300, 303, "Enter"),
        (450, 454, "Enter"),
        (600, 604, "Enter"),
        (930, 952, "Up"),
        (975, 977, "X"),
        (995, 997, "X"),
        (1020, 1022, "X"),
        (1045, 1048, "V"),
        (1070, 1073, "E"),
        (1100, 1103, "Z"),
        (1120, 1122, "J"),
        (1145, 1147, "Left"),
        (1170, 1172, "Z"),
        (1190, 1192, "S"),
        (1220, 1222, "Z"),
        (1240, 1242, "Enter"),
        (1265, 1267, "Z"),
        (1280, 1283, "L"),
        (1300, 1302, "A"),
        (1340, 1342, "Z"),
        (1380, 1383, "LeftShift,F1"),
        (1410, 1435, "Right"),
        (1480, 1482, "F1"),
        (1540, 1543, "LeftShift,F2"),
        (1570, 1573, "H"),
        (1600, 1603, "Right"),
        (1630, 1633, "Right"),
        (1650, 1653, "Z"),
        (1670, 1672, "S"),
        (1695, 1697, "Enter"),
        (1720, 1722, "Down"),
        (1745, 1747, "D"),
        (1770, 1772, "X"),
        (1795, 1797, "Z"),
        (1820, 1822, "D"),
        (1940, 1959, "Up"),
        (1970, 1973, "X"),
        (2000, 2002, "X"),
        (2030, 2032, "X"),
        (2060, 2062, "LeftShift,F3"),
        (2100, 2103, "D"),
        (2200, 2276, "Up"),
        (2300, 2302, "D"),
        (2400, 2403, "F3"),
        (2505, 2508, "LeftShift,F4"),
    ]
    p = native(
        label,
        boot="",
        data=data,
        use_mod=True,
        fast=False,
        timeout=142,
        wav=True,
        keys=";".join(f"{a}-{b}:{key}" for a, b, key in timeline),
        frames=[
            840,
            964,
            988,
            1054,
            1080,
            1156,
            1199,
            1252,
            1293,
            1323,
            1345,
            1380,
            1450,
            1507,
            1540,
            1560,
            1585,
            1615,
            1640,
            1685,
            1705,
            1730,
            1755,
            1780,
            1805,
            1900,
            1983,
            2060,
            2185,
            2295,
            2340,
            2470,
            2505,
            2535,
        ],
        settings={"display": {"showFps": "off"}},
    )
    saves = [json.loads((p / f"profile/saves/save{i}.sav.mods").read_text())["FileData"] for i in [0, 1]]
    for save in saves:
        print("Keyboard", save["MapEvents"], save["Triforge"].get("ModItems.Equipped"))
        assert save["MapEvents"]["S1"] and save["MapEvents"]["V6"] == 2
        assert save["Triforge"]["ModItems.Equipped"] == "Project.Own8"
    assert saves[0]["MapEvents"] == saves[1]["MapEvents"]
    assert json.loads((p / "profile/Mods/Valbois/settings.json").read_text())["english"]
    loaded = [json.loads((p / f"profile/saves/save{i}.sav.mods").read_text())["FileData"] for i in (2, 3)]
    for save in loaded:
        assert save["Triforge"]["World"] == "data.m18"
        assert save["MapEvents"]["S220"] and save["MapEvents"]["V29"] == 1 and save["MapEvents"]["V30"] == 1
    assert loaded[0]["MapEvents"] == loaded[1]["MapEvents"]
    log = (p / "profile/Mods/mods.log").read_text()
    assert "Mirror 0 → 17" in log and "Mirror 17 → 0" in log and "Mirror blocked 0" in log
    report = dict(
        keys="D, L, E, A, J, V, S, H, X, Z, Enter, arrows, Shift+F1..4, F1, F3",
        mirror=True,
        blocked=True,
        restore=loaded[1]["Triforge"]["World"],
        equipped=saves[0]["Triforge"]["ModItems.Equipped"],
        language="en",
    )
    (p / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print("Keyboard · own item, potion, language, mirror and save OK")


if __name__ == "__main__":
    keys(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data")
