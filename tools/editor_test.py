"""Separate headless editor exercises from the official 1.0.6 build."""

from runtime import RUNTIME, WORK, stage, ROOT, invoke
import shutil
import sys
import subprocess


def tests(label):
    root = WORK / "editor" / label
    root.mkdir(parents=True)
    stage(root / "private", ROOT / "data")
    example = WORK / "triforge/src/Triforge.Launcher/Example/zelda3_tilesets/1.png"
    expected = "d7b1e4bedb4d06d79069ed3f411cf356871d9b93"
    assert subprocess.check_output(["git", "hash-object", example], text=True).strip() == expected
    copy = WORK / "Example/zelda3_tilesets/1.png"
    copy.parent.mkdir(exist_ok=True, parents=True)
    shutil.copy2(example, copy)
    for mode in ["paint", "editevents", "scripts", "database", "tools9", "layers"]:
        run = root / mode
        run.mkdir()
        print("Begin", mode, flush=True)
        try:
            invoke(
                [
                    RUNTIME / "Editor/TriforgeEditor",
                    "--selftest",
                    run / "test",
                    "--assets",
                    root / "private/zelda3_assets.dat",
                    "--" + mode,
                ],
                run,
                1800 if mode == "layers" else 300,
            )
        except (RuntimeError, TimeoutError) as err:
            print("ERROR", err, flush=True)
        print((run / "stdout.txt").read_text()[-360:], flush=True)
        for path in (run / "test").glob("*.txt"):
            if path.stat().st_size < 200000 and "cases" not in path.name:
                print(path.name, path.read_text(errors="replace")[-250:], flush=True)


if __name__ == "__main__":
    tests(sys.argv[1])
