"""Register a *new* local project and profile from the verified pair. Never upgrade an existing project in place."""

import argparse
import json
import os
import re
import secrets
import shutil
import subprocess
import zipfile
from datetime import datetime
from pathlib import Path
from runtime import HOME, APP, WORK, ROOT
from bundle import CODE, GAME, MOD, TITLE, DAT, TABLES, authored, files, digest, verify_game

SLUG = "emberburrow-quatre-lanternes"
LOCAL = ROOT / "local-project-id.txt"
PRIVATE = ROOT / "private/lanternes"


def put(p, d):
    with p.open("x") as file:
        json.dump(d, file, ensure_ascii=False, indent=2)
        file.write("\n")


def cover(dest, photo, now):
    # Same still-image format the launcher uses before a profile has its own clips.
    jpg = subprocess.check_output(
        ["magick", photo, "-alpha", "off", "-resize", "960x540!", "-quality", "93", "jpg:-"]
    )
    with zipfile.ZipFile(dest, "x") as z:
        z.writestr(
            "clip.json", json.dumps(dict(scene="title", fps=1, width=960, height=540, pictures=1, at=now))
        )
        z.writestr("000.jpg", jpg)


def check(path, game):
    # Read-only enumeration, with the launcher's model and matching --GAME root.
    tool = ROOT / "tests/Launcher/Launcher.csproj"
    subprocess.run(["dotnet", "build", tool, "-c", "Release", "-v:q"], cwd=ROOT, check=True, timeout=100)
    result = subprocess.check_output(
        ["dotnet", WORK / "check-launcher/LaunchCheck.dll", path, "--GAME=" + str(game)],
        cwd=WORK,
        timeout=50,
        text=True,
    )
    print(result.strip())
    return result


def profile_config():
    s = json.loads((ROOT / "tools/fast.json").read_text())
    s["display"].update(showFps="off", fullscreen=False)
    s["controls"]["inBackground"] = False
    s["audio"].update(volume=65, music=True, soundEffects=True)
    s["system"].update(autosave=False, bugLog=False)
    return s


def inspection(bundle, data):
    info = json.loads((bundle / "verified.json").read_text())
    if info["archives"] != files(bundle / "package"):
        raise ValueError("Package hashes changed")
    md = json.loads((bundle / "metadata.json").read_text())
    auth = authored(data)
    verify_game(bundle / "package" / GAME, auth, md)
    restored = files(bundle / "after")
    assert set(restored) == {*auth, DAT, TABLES}
    assert all(restored[k] == v for k, v in auth.items())
    assert all(restored[k] == digest(bundle / "before" / k) for k in (DAT, TABLES))
    with zipfile.ZipFile(bundle / "package" / MOD) as z:
        mod_files = files(bundle / "profile/Mods/Valbois")
        assert set(mod_files) == set(z.namelist())
        for name in mod_files:
            assert (bundle / "profile/Mods/Valbois" / name).read_bytes() == z.read(name)
    if info["code"] != digest(ROOT / "dist/Mods/Valbois" / CODE):
        raise ValueError("Stale DLL")
    return md


def attach(root, storage, key):
    game = root / "LauncherData/roms" / key
    profile = root / "Profiles" / SLUG
    targets = [(game, storage / "game"), (profile, storage / "profile")]
    for dest, src in targets:
        if os.path.lexists(dest) and not (dest.is_symlink() and dest.resolve() == src.resolve()):
            raise FileExistsError(f"Unrelated path, leaving it untouched: {dest}")
        if not src.is_dir():
            raise FileNotFoundError(src)
    for dest, src in targets:
        if not dest.is_symlink():
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.symlink_to(src, target_is_directory=True)
    return game, profile


def install(bundle, data, photo, stage=None):
    if not __debug__:
        raise RuntimeError("Assertions must be enabled")
    if not bundle.resolve().is_relative_to(WORK / "bundles"):
        raise ValueError("Expected a verified round trip")
    md = inspection(bundle, data)
    if stage:
        if not re.fullmatch("[A-Za-z0-9_-]+", stage):
            raise ValueError(stage)
        sandbox = WORK / "launcher" / stage
        sandbox.mkdir(parents=True)
        root = sandbox / "test-home"
        root.mkdir()
        (root / "Triforge").symlink_to(WORK / "runtime/Triforge")
        ident = sandbox / "id"
        storage = sandbox / "store"
        binary = root
    else:
        root, ident, storage, binary = HOME, LOCAL, PRIVATE, APP
        if data.resolve() != ROOT / "data":
            raise ValueError("The registration uses only reviewed data/")
        if (ident.exists() and not storage.is_dir()) or not (root / "LauncherData/roms").is_dir():
            raise ValueError("Incomplete local setup")
    fresh = not ident.exists()
    if fresh:
        key = secrets.token_hex(20).upper()
        if (
            storage.exists()
            or os.path.lexists(root / "Profiles" / SLUG)
            or os.path.lexists(root / "LauncherData/roms" / key)
        ):
            raise FileExistsError("A profile or project already exists. No replacement.")
        now = datetime.now().astimezone().isoformat()
        storage.mkdir(parents=True)
        game = storage / "game"
        profile = storage / "profile"
        shutil.copytree(bundle / "after", game)
        put(
            game / "rom.json",
            dict(
                sha1=key,
                name=TITLE,
                label=md["romLabel"],
                language=md["language"],
                builder=md["builder"],
                edited=True,
                base=md["rom"],
                added=now,
            ),
        )
        cover(game / "title.tfclip", photo, now)
        shutil.copytree(bundle / "profile/Mods/Valbois", profile / "Mods/Valbois")
        put(
            profile / "profile.json",
            dict(
                name=TITLE,
                notes="Valbois · SSD2TB · X parler · Z épée · A objet · Entrée sac · E équipement · J journal · S carte · D miroir · H aide · L FR/EN · Ctrl + Q sauvegarder",
                rom=key,
            ),
        )
        put(profile / "settings.json", profile_config())
        put(
            storage / "release.json",
            dict(files=files(bundle / "package"), content=files(game), mod=files(profile / "Mods/Valbois")),
        )
        with ident.open("x") as f:
            f.write(key + "\n")
    else:
        key = ident.read_text().strip()
        if not re.fullmatch("[A-F0-9]{40}", key):
            raise ValueError("Missing project id")
        if json.loads((storage / "game/rom.json").read_text())["sha1"] != key:
            raise ValueError("Mismatched local id")
        if json.loads((storage / "profile/profile.json").read_text())["rom"] != key:
            raise ValueError("Profile changed")
        if json.loads((storage / "release.json").read_text())["files"] != files(bundle / "package"):
            raise ValueError("Other version present. Existing installation preserved.")
    game, profile = attach(root, storage, key)
    if fresh:
        original = json.loads((storage / "release.json").read_text())
        assert all(digest(game / k) == v for k, v in original["content"].items())
        assert all(digest(profile / "Mods/Valbois" / k) == v for k, v in original["mod"].items())
    msg = check(root, binary)
    (bundle / ("launcher-stage.txt" if stage else "launcher-installed.txt")).write_text(msg)
    print("Launcher readback OK. Existing profile, preferences and saves unchanged.")
    return game, profile


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--photo", type=Path, required=True)
    dest = parser.add_mutually_exclusive_group(required=True)
    dest.add_argument("--stage", help="unique scratch name under .work/launcher")
    dest.add_argument("--register", action="store_true", help="create the independent local profile")
    a = parser.parse_args()
    install(a.bundle, a.data, a.photo, a.stage)
