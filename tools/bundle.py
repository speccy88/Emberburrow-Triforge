"""Round-trip both official Triforge formats entirely inside a disposable directory."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path
from runtime import APP, ROOT, WORK, RUNTIME, source_data, stage
from validate import validate

TITLE = "Emberburrow - Les quatre lanternes"
GAME = "Emberburrow-Valbois.tfgame"
MOD = "Valbois-1.0.0.tfmod"
CODE = "Valbois.dll"
DAT = "zelda3_assets.dat"
TABLES = "zelda3_assets.tables"
PROJECT = "zelda3_database"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files(root):
    return {str(p.relative_to(root)): digest(p) for p in sorted(root.rglob("*")) if p.is_file()}


def authored(data):
    # Do not share profile info, foreign files or symlinks accidentally saved in the project.
    if not __debug__:
        raise RuntimeError("Packaging needs Python assertions")
    allowed = {".png", ".mp3", ".wav", ".json", ".md", ".txt"}
    for p in data.rglob("*"):
        if p.is_symlink():
            raise ValueError(p)
        if not p.is_file():
            continue
        f = str(p.relative_to(data))
        if p.suffix not in allowed or not re.fullmatch(
            r"zelda3_(world|events|database)\.json|zelda3_tilesets/\d+\.png|zelda3_database/(valbois\.json|"
            r"(characters|items|portraits|system|world)/[\w-]+\.png|sounds/[\w-]+\.wav|"
            r"music/(valbois|galeries|aqueducs|geodes|gardiens|creuset|ouverture|valcendre)\.mp3|credits/[\w.-]+)",
            f,
        ):
            raise ValueError(f"Unexpected project file: {p}")
    if files(data / PROJECT / "credits") != files(ROOT / "assets/credits"):
        raise ValueError("Credits missing")
    validate(data)
    return files(data)


def verify_game(package, auth, metadata):
    with zipfile.ZipFile(package) as archive:
        expected = {"files/" + k: v for k, v in auth.items()}
        assert sorted(archive.namelist()) == sorted(["game.json", "data.patch", *expected])
        assert archive.read("data.patch") == b"TFPATCH1" + bytes(4)
        info = json.loads(archive.read("game.json"))
        assert all(info[k] == v for k, v in metadata.items())
        assert info["assets"] == 0 and info["files"] == len(auth)
        assert all(hashlib.sha256(archive.read(k)).hexdigest() == v for k, v in expected.items())
        return info


def run(args, work, log):
    with (work / log).open("w") as out:
        p = subprocess.run(
            args, cwd=work, stdout=out, stderr=subprocess.STDOUT, timeout=120, stdin=subprocess.DEVNULL
        )
    if p.returncode:
        raise RuntimeError((work / log).read_text()[-2350:])


def bundle(label, data, photo):
    assert re.fullmatch("[a-zA-Z0-9_-]+", label)
    data = data.resolve()
    auth = authored(data)
    w = WORK / "bundles" / label
    w.mkdir(parents=True)
    pack = w / "package"
    pack.mkdir()
    before = w / "before"
    stage(before, data)
    md = json.loads((source_data() / "rom.json").read_text())
    info = dict(
        name=TITLE,
        kind="Empty",
        rom=md["base"],
        romLabel=md["label"],
        language=md["language"],
        builder=md["builder"],
    )
    (w / "metadata.json").write_text(json.dumps(info))
    run(["dotnet", "build", ROOT / "tools/Share/Share.csproj", "-c", "Release", "-v:q"], w, "build.txt")
    run(
        ["dotnet", WORK / "check-share/Share.dll", before, pack / GAME, w / "after", w / "metadata.json"],
        w,
        "share.txt",
    )
    details = verify_game(pack / GAME, auth, info)
    assert files(before) == files(w / "after")
    print((w / "share.txt").read_text().strip(), flush=True)

    if not (RUNTIME / "Triforge").exists():
        shutil.copytree(APP, RUNTIME)
    build = w / "build"
    build.mkdir()
    code = ROOT / "dist/Mods/Valbois" / CODE
    assert digest(code) == digest(
        photo / "profile/Mods/Valbois" / CODE
    ), "Screenshots made with a different mod"
    assert all(
        digest(photo / "base" / p) == d for p, d in auth.items()
    ), "Screenshots made with different maps"
    shutil.copy2(code, build / CODE)
    art = w / "assets"
    shots = art / "screenshots"
    shots.mkdir(parents=True)
    for source, destination in [("logo", "banner"), ("portrait", "icon")]:
        shutil.copy2(data / PROJECT / f"system/{source}.png", art / f"{destination}.png")
    for n, name in ((815, "Valbois"), (1049, "Valcendre"), (50424, "Prismes"), (51811, "Refuge")):
        shutil.copyfile(photo / f"rgb/shot_{n}.png", shots / f"{name}.png")
    (art / "package.json").write_text(
        json.dumps(
            dict(
                license="Projet local Emberburrow · voir les crédits des ressources",
                tags=["quest", "gameplay", "graphics", "audio", "fr", "en"],
                changes="Valbois et Valcendre, 60 cartes reliées par le miroir, seize étages, quatre refuges. Nécessite le projet Emberburrow – Les quatre lanternes. / Requires the matching Emberburrow game.",
            ),
            ensure_ascii=False,
        )
    )
    pp = w / "pack-profile"
    pp.mkdir()
    run(
        [
            RUNTIME / "Triforge",
            "--profile",
            pp,
            "--pack",
            build,
            "--pack-assets",
            art,
            "--pack-out",
            pack / MOD,
            "--pack-report",
            w / "mod-report.json",
        ],
        w,
        "pack.txt",
    )
    with zipfile.ZipFile(pack / MOD) as z:
        manifest = json.loads(z.read("mod.json").decode("utf-8-sig"))
        expected = {"mod.json", CODE, *("package/" + p for p in files(art) if p != "package.json")}
        assert sorted(z.namelist()) == sorted(expected), z.namelist()
        assert z.read(CODE) == code.read_bytes()
        for name in expected - {"mod.json", CODE}:
            assert z.read(name) == (art / name.removeprefix("package/")).read_bytes()
        assert manifest["api"] == "14.5" and manifest["id"] == "Valbois" and manifest["built"]["optimized"]
        assert manifest["version"] == "1.0.0"
    test = w / "profile"
    mods = test / "Mods"
    mods.mkdir(parents=True)
    shutil.copy2(pack / MOD, mods / MOD)
    run([RUNTIME / "Triforge", "--profile", test, "--install-mods"], w, "install.txt")
    assert digest(mods / "Valbois" / CODE) == digest(code)
    report = dict(
        files=len(auth),
        assets=details["assets"],
        ownBytes=details["ownBytes"],
        dataPatch="TFPATCH1 + 0",
        tablesPatch=False,
        mod=manifest["id"],
        api=manifest["api"],
        code=digest(code),
        archives=files(pack),
        reconstructed=True,
        installed=True,
    )
    (w / "verified.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
    return w


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--photos", type=Path, required=True)
    args = parser.parse_args()
    bundle(args.label, args.data, args.photos)
