"""Verify the two published store packages against the matching Git tag, without running or extracting it."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "docs/validation"
GAME = "Emberburrow-Valbois.tfgame"
MOD = "Valbois-1.0.2.tfmod"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, what):
    if not ok:
        raise ValueError(f"Mismatch: {what}")


def project(path):
    return {p.relative_to(path).as_posix(): p for p in path.rglob("*") if p.is_file()}


def verify(folder, compiled=None):
    reference = json.loads((PROOF / "store-1.0.2.json").read_text())
    hashes = reference["archives"]
    require(set(hashes) == {GAME, MOD}, "package names")
    payload = {name: (folder / name).read_bytes() for name in hashes}
    for name, checksum in hashes.items():
        require(digest(payload[name]) == checksum, name)
    sums = folder / "SHA256SUMS.txt"
    if sums.exists():
        require(sums.read_text() == "".join(f"{v}  {k}\n" for k, v in sorted(hashes.items())), "checksums")
    data = project(ROOT / "data")
    with ZipFile(BytesIO(payload[GAME])) as game:
        info = json.loads(game.read("game.json").decode("utf-8-sig"))
        require(info["assets"] == 0 and info["files"] == len(data) == reference["files"], "file count")
        require(game.read("data.patch") == b"TFPATCH1" + bytes(4), "empty patch")
        members = ["game.json", "data.patch", *("files/" + k for k in data)]
        require(sorted(game.namelist()) == sorted(members), "game members")
        for name, path in data.items():
            require(game.read("files/" + name) == path.read_bytes(), name)
    with ZipFile(BytesIO(payload[MOD])) as mod:
        meta = json.loads(mod.read("mod.json").decode("utf-8-sig"))
        require(meta["id"] == reference["mod"] and meta["api"] == reference["api"], "module and API")
        require(sorted(mod.namelist()) == sorted(["mod.json", *meta["files"]]), "mod members")
        for name, checksum in meta["files"].items():
            require(digest(mod.read(name)) == checksum, name)
        require(
            meta["license"] == "MIT" and mod.read("LICENSE.txt") == (ROOT / "LICENSE").read_bytes(),
            "code license",
        )
        binary = mod.read("Valbois.dll")
        require(digest(binary) == reference["code"], "release assembly")
        if compiled is not None:
            require(binary == compiled.read_bytes(), "rebuilt Valbois.dll")
        require(meta["version"] == "1.0.2" and len(meta["screenshots"]) == 8, "store version and gallery")
        require(mod.read("CREDITS.txt") == (ROOT / "CREDITS.txt").read_bytes(), "credits")
        for shot in (ROOT / "docs/images/store").glob("*.png"):
            require(mod.read("package/screenshots/" + shot.name) == shot.read_bytes(), shot.name)
    print(f"OK · {len(data)} game files · empty patch · Valbois {meta['version']} · API {meta['api']}")
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory with the .tfgame and .tfmod downloads")
    parser.add_argument(
        "--compiled", type=Path, help="Also compare a local release build with the packaged DLL"
    )
    args = parser.parse_args()
    verify(args.folder, args.compiled)
