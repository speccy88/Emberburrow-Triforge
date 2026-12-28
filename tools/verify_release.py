"""Verify the published zip against the matching Git tag, without running or extracting it."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
PROOF = ROOT / "docs/validation"
PREFIX = "Emberburrow-Triforge/"
GAME = "Emberburrow-Valbois.tfgame"
MOD = "Valbois-1.0.0.tfmod"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, what):
    if not ok:
        raise ValueError(f"Mismatch: {what}")


def project(path):
    return {p.relative_to(path).as_posix(): p for p in path.rglob("*") if p.is_file()}


def verify(file, compiled=None):
    reference = json.loads((PROOF / "paquets.json").read_text())
    expected = (PROOF / "archive.txt").read_text().split()[0]
    payload = file.read_bytes()
    require(digest(payload) == expected, "SHA-256 of the complete archive")
    notices = {"credits/" + k: v for k, v in project(ROOT / "assets/credits").items()}
    notices["LIRE-MOI.md"] = ROOT / "docs/Installation.md"
    hashes = {k: digest(p.read_bytes()) for k, p in notices.items()}
    hashes.update(reference["archives"])
    with ZipFile(BytesIO(payload)) as z:
        require(
            sorted(z.namelist()) == sorted(PREFIX + k for k in [*hashes, "SHA256SUMS.txt"]), "ZIP members"
        )
        sums = "".join(f"{v}  {k}\n" for k, v in sorted(hashes.items()))
        require(z.read(PREFIX + "SHA256SUMS.txt") == sums.encode(), "internal manifest")
        for name, checksum in hashes.items():
            require(digest(z.read(PREFIX + name)) == checksum, name)
        data = project(ROOT / "data")
        with ZipFile(BytesIO(z.read(PREFIX + GAME))) as game:
            info = json.loads(game.read("game.json").decode("utf-8-sig"))
            require(info["assets"] == 0 and info["files"] == len(data) == reference["files"], "file count")
            require(game.read("data.patch") == b"TFPATCH1" + bytes(4), "empty patch")
            members = ["game.json", "data.patch", *("files/" + k for k in data)]
            require(sorted(game.namelist()) == sorted(members), "game members")
            for name, path in data.items():
                require(game.read("files/" + name) == path.read_bytes(), name)
        with ZipFile(BytesIO(z.read(PREFIX + MOD))) as mod:
            meta = json.loads(mod.read("mod.json").decode("utf-8-sig"))
            require(meta["id"] == reference["mod"] and meta["api"] == reference["api"], "module and API")
            require(sorted(mod.namelist()) == sorted(["mod.json", *meta["files"]]), "mod members")
            for name, checksum in meta["files"].items():
                require(digest(mod.read(name)) == checksum, name)
            binary = mod.read("Valbois.dll")
            require(digest(binary) == reference["code"], "release assembly")
            if compiled is not None:
                require(binary == compiled.read_bytes(), "rebuilt Valbois.dll")
    print(f"OK · {len(data)} game files · empty patch · Valbois {meta['version']} · API {meta['api']}")
    print(f"SHA-256 {expected}")
    return payload


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    parser.add_argument(
        "--compiled", type=Path, help="Also compare a local release build with the packaged DLL"
    )
    args = parser.parse_args()
    verify(args.zip, args.compiled)
