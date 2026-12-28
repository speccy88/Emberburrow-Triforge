"""Play both versions of the bilingual sentence edited by tests/Editor. Staged projects only."""

import argparse
import json
import re

from runtime import WORK, native
from highlights import preview


def edited(label, source):
    if not re.fullmatch("[a-zA-Z0-9_-]+", source):
        raise ValueError("Expected a test folder name, not a path")
    folder = WORK / "editor" / source
    assert (folder / ".mutation").is_file() and folder.resolve().is_relative_to(WORK / "editor")
    assert "isolated changed tile" in (folder / "stdout.txt").read_text()
    for lang in ("fr", "en"):
        run = native(
            f"{label}-{lang}",
            project=folder / "base",
            boot="",
            language=lang,
            frames=[828, 959, 982, 1010],
            hold=preview(960),
            use_mod=True,
            fast=True,
            settings={"display": {"showFps": "off"}},
        )
        log = (run / "profile/Mods/mods.log").read_text()
        grid = re.search(r"Editor collision · site 0 · (\d+) changes", log)
        assert grid and int(grid[1]) == 3 and "Editor text · line 53" in log
        assert "Line 53 · frame 954" in log
        result = dict(language=lang, changes=int(grid[1]), line=53, frame=954, screenshot="rgb/shot_982.png")
        print(result)
        (run / "editor.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("source")
    args = p.parse_args()
    edited(args.label, args.source)
