#!/usr/bin/env python3
"""Compile a project from original Emberburrow art, audio and the Valbois scripts."""

import argparse
import os
import shutil
from pathlib import Path
from forge.art import Art, write
from forge.lore import FOES, NAMES, RELICS
from forge.world import ZONES, START, mine, village
from forge.story import Book
from forge import reflection as twin, fields, refuges, works

ROOT = Path(__file__).resolve().parent
SOURCE = Path.home() / "Documents/ChatGPT/Ember/emberburrow/.sites-checkout/public"


def build(out, src, seed):
    print("Preparing", out, "seed", seed, flush=True)
    out.mkdir(parents=True, exist_ok=True)
    art = Art(src, out)
    art.title()
    art.player()
    art.actors(NAMES, FOES)
    art.objects(RELICS)
    works.sprites(art)
    audio = art.audio()
    shutil.copytree(
        ROOT / "assets/credits", out / "zelda3_database/credits", ignore=shutil.ignore_patterns(".DS_Store")
    )
    maps = [village(art, seed)] + [mine(art, i, seed) for i in range(1, 17)]
    for d in twin.GORGES:
        twin.sever(maps[d])
    maps += [twin.nighttown(art, seed)] + [twin.cloister(art, i, seed) for i in range(1, 17)]
    maps += [fields.field(art, i, side, seed) for side in (0, 1) for i in range(4)]
    maps += [refuges.garden(art, i, side, seed) for side in (0, 1) for i in range(4)]
    maps += [works.room(art, i, side, seed) for side in (0, 1) for i in range(5)]
    book, meta, items = Book(maps, seed).write()
    scenes, sets = zip(*(r.serialize() for r in maps))
    world = dict(
        Version=1,
        Kind="Empty",
        Name="Emberburrow · Les quatre lanternes",
        Folders=[
            dict(Id=i, Name=s, Parent=0)
            for i, s in enumerate(
                ZONES + twin.ZONES + [f[0] for f in fields.REGIONS + refuges.REGIONS + works.REGIONS], 1
            )
        ],
        Maps=scenes,
        Start=dict(Map=1, X=START[0], Y=START[1]),
        Tilesets=sets,
        NextMapId=len(maps) + 1,
        NextFolderId=16,
    )
    db = dict(
        sprites=art.looks,
        effects={},
        system=dict(title="picture", titlePicture="system/title.png"),
        **audio,
        ownItems=items,
        link=dict(beamFrom=0),
        start=dict(progress=1, hearts=6, magic=128, rupees=15, equipment=dict(Sword=1)),
    )
    for n, obj in [("world", world), ("events", book), ("database", db)]:
        write(out / ("zelda3_" + n + ".json"), obj)
    write(out / "zelda3_database/valbois.json", {**meta, "seed": seed})
    print(
        len(scenes),
        "maps,",
        len(book["Events"]),
        "events,",
        len(meta["lines"]) - 1,
        "lines,",
        sum(len(t["Types"]) for t in sets),
        "tiles",
        flush=True,
    )
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / ".work/rebuilt")
    p.add_argument("--src", type=Path, default=Path(os.environ.get("EMBER_SOURCE", SOURCE)))
    p.add_argument("--seed", type=int, default=4105)
    args = p.parse_args()
    dst = args.out.resolve()
    if not dst.is_relative_to(ROOT) or dst == ROOT or dst == ROOT / "data":
        p.error("Choose a fresh staging path below this repository. data/ is the reviewed project.")
    if dst.exists() and any(dst.iterdir()):
        p.error("Use a new empty folder so editor changes are preserved.")
    build(dst, args.src, args.seed)
