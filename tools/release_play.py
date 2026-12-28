"""Install a verified release in isolation and replay the actual downloaded game and DLL."""

import argparse
import json
import shutil
import tempfile
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

from bundle import CODE, DAT, GAME, MOD, TABLES, digest, files, run
from replay import inspect, play
from runtime import APP, ROOT, RUNTIME, WORK, source_data
from verify_release import PREFIX, PROOF, require, verify


def exercise(archive, compiled, language):
    if not __debug__:
        raise RuntimeError("Playback verification needs Python assertions")
    payload = verify(archive, compiled)
    local = source_data()
    work = Path(tempfile.mkdtemp(dir=WORK, prefix="download-"))
    stage, project = work / "input", work / "reconstructed"
    mods = work / "profile/Mods"
    stage.mkdir()
    mods.mkdir(parents=True)
    with ZipFile(BytesIO(payload)) as z:
        (work / GAME).write_bytes(z.read(PREFIX + GAME))
        (mods / MOD).write_bytes(z.read(PREFIX + MOD))
    del payload
    for name in (DAT, TABLES):
        shutil.copyfile(local / name, stage / name)
    info = json.loads((local / "rom.json").read_text())
    md = {"rom": info["base"], "kind": "Empty", "builder": info["builder"]}
    (work / "source.json").write_text(json.dumps(md))
    run(["dotnet", "build", ROOT / "tools/Share/Share.csproj", "-c", "Release", "-v:q"], work, "build.txt")
    run(
        [
            "dotnet",
            WORK / "check-share/Share.dll",
            stage,
            work / GAME,
            project,
            work / "source.json",
            "--install-only",
        ],
        work,
        "share.txt",
    )
    require(files(project) == {**files(ROOT / "data"), **files(stage)}, "restored game and base")
    if not (RUNTIME / "Triforge").exists():
        shutil.copytree(APP, RUNTIME)
    run([RUNTIME / "Triforge", "--profile", work / "profile", "--install-mods"], work, "install.txt")
    require(digest(mods / "Valbois" / CODE) == digest(compiled), "installed module")
    for name in ("share.txt", "install.txt"):
        print((work / name).read_text().strip(), flush=True)
    inputs = json.loads((ROOT / "tests/campaign.json").read_text())
    folder = play(
        work.name,
        ROOT / "data",
        inputs,
        title=True,
        project=project,
        mods_from=mods,
        lang=language,
        shots=(100, 815, 1049, 50424, 51811),
        timeout=370,
        settings={"display": {"showFps": "off"}},
    )
    result = inspect(folder, inputs)
    reference = PROOF / ("aube-fr.json" if language == "fr" else "final-en.json")
    require(
        json.loads((folder / "verified.json").read_text()) == json.loads(reference.read_text()),
        "campaign outcome and full trace",
    )
    print(f"Release playback OK · {language} · {result['visited']} maps · {result['crossings']} crossings")
    print(folder / "verified.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument("compiled", type=Path)
    parser.add_argument("--lang", choices=["fr", "en"], default="fr")
    options = parser.parse_args()
    exercise(options.zip, options.compiled, options.lang)
