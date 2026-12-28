"""Start a disposable editor test that also has Valbois's graphics, HUD and combat."""

import argparse
import base64
import json
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = Path("/Applications/Triforge.app/Contents/Resources/Triforge")


def location(world, floor, x=None, y=None):
    field = next(m for m in world["Maps"] if m["Id"] == floor + 1)
    if x is None and y is None:
        x, y = (20, 24) if floor in (0, 17) else (20, 28) if floor >= 34 else (19, 26)
    if x is None or y is None or not (0 <= x < field["Width"] and 0 <= y < field["Height"]):
        raise ValueError("Choisis une case à l’intérieur de la carte.")
    ident = struct.unpack_from("<H", base64.b64decode(field["Own"]), 2 * (field["Width"] * y + x))[0]
    types = next(t["Types"] for t in world["Tilesets"] if t["Id"] == field["Tileset"])
    if not 1 <= ident <= len(types) or types[ident - 1] not in [0, 4, 9, 12, 14]:
        raise ValueError("La case ne convient pas au départ du chaton.")
    return f"m:{floor+1:X}:{x}:{y}:0", field["Name"]


def prepare(temp, game, profile, language):
    clone = temp / "game"
    clone.mkdir()
    for name in (
        "zelda3_assets.dat",
        "zelda3_assets.tables",
        "zelda3_database.json",
        "zelda3_events.json",
        "zelda3_world.json",
    ):
        shutil.copyfile(game / name, clone / name)
    for name in ("zelda3_database", "zelda3_tilesets"):
        shutil.copytree(game / name, clone / name)
    staging = temp / "profile"
    shutil.copytree(
        profile / "Mods/Valbois", staging / "Mods/Valbois", ignore=shutil.ignore_patterns("settings.json")
    )
    shutil.copyfile(profile / "settings.json", staging / "settings.json")
    (staging / "valbois.txt").write_text(language + "\n")
    return clone, staging


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("floor", nargs="?", type=int, choices=range(60))
    p.add_argument("x", nargs="?", type=int)
    p.add_argument("y", nargs="?", type=int)
    p.add_argument("--language", choices=("fr", "en"), default="fr")
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    key = (ROOT / "local-project-id.txt").read_text().strip()
    if not re.fullmatch(r"[A-F0-9]{40}", key):
        p.error("Identifiant absent")
    home = Path.home() / "Library/Application Support/Triforge"
    game = home / "LauncherData/roms" / key
    profile = home / "Profiles/emberburrow-quatre-lanternes"
    world = json.loads((game / "zelda3_world.json").read_text())
    if args.check:
        for level in range(60):
            print(location(world, level))
        return
    if args.floor is None:
        print("Tes modifications enregistrées seront copiées sur le SSD pour un essai sans sauvegarde.")
        for entry in sorted(world["Maps"], key=lambda m: m["Id"]):
            print("  %2d   %s" % (entry["Id"] - 1, entry["Name"]))
        value = input("Carte de départ [0]  ").strip() or "0"
        if not value.isdigit() or not 0 <= int(value) <= 59:
            p.error("Carte de 0 à 59")
        args.floor = int(value)
    start, title = location(world, args.floor, args.x, args.y)
    loc = ROOT / ".work/previews"
    loc.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=loc, prefix="essai-") as d:
        clone, staging = prepare(Path(d), game, profile, args.language)
        subprocess.run(
            [
                APP / "Triforge",
                "--profile",
                staging,
                "--assets",
                clone / "zelda3_assets.dat",
                "--TF_TESTHERE=" + start,
                "--TF_TESTNAME=" + title,
            ],
            cwd=d,
            check=True,
        )


if __name__ == "__main__":
    main()
