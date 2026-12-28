"""Verify a new project in the real Avalonia editor, using a disposable staged copy."""

from runtime import WORK, ROOT, stage, invoke
from pathlib import Path
import sys
import re
import subprocess
import json
from PIL import Image


def readback(label, data, mutation=False):
    assert re.fullmatch(r"[A-Za-z0-9_-]+", label)
    out = WORK / "editor" / label
    out.mkdir(parents=True)
    (out / ".disposable").touch()
    if mutation:
        (out / ".mutation").touch()
    stage(out / "base", data)
    (out / "base/rom.json").write_text(
        json.dumps(
            dict(name="Emberburrow test", language="us", sha1="TEST", builder=20, label="USA", edited=True)
        )
    )
    subprocess.run(
        ["dotnet", "build", ROOT / "tests/Editor/Editor.csproj", "-c", "Release", "-v:q"],
        check=True,
        timeout=120,
    )
    invoke(["dotnet", WORK / "check-editor/ReadBack.dll", out], out, 220)
    for i in range(1, 61):
        for k in ["lower", "upper"]:
            with Image.open(out / f"{k}-{i}.png") as png:
                assert png.width >= 39 * 16 and png.height >= 33 * 16 and png.convert("RGBA").getbbox()
    for i in [1, 5, 8, 13, 17, 18, 21, 25, 31, 34, 35, 42, 43, 50, 51, 52, 53, 57, 59, 60]:
        assert (out / f"editor-{i}.png").stat().st_size > 12000
    print((out / "stdout.txt").read_text()[-310:])


if __name__ == "__main__":
    readback(sys.argv[1], Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "data", "--mutation" in sys.argv)
