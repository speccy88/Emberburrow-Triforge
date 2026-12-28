"""Release only the two checked Triforge packages, installation guide, notices and checksums."""

import argparse
import hashlib
import json
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from bundle import GAME, MOD, ROOT, WORK, VERSION, digest
from install import inspection

NAME = "Emberburrow-Triforge"
CREDITS = {
    "CREDITS.txt",
    "Valbois.md",
    "Emberburrow.txt",
    "Le-fil-de-cuivre.md",
    "audio-sources.json",
    "eczar-OFL.txt",
    "nunito-OFL.txt",
}


def release(label, out):
    if not re.fullmatch("[a-zA-Z0-9_-]+", label):
        raise ValueError(label)
    base = WORK / "bundles" / label
    inspection(base, ROOT / "data")
    if (
        not (base / "launcher-stage.txt").is_file()
        or "launcher OK" not in (base / "launcher-stage.txt").read_text()
    ):
        raise RuntimeError("Test an isolated launcher installation first")
    source = ROOT / "assets/credits"
    assert CREDITS == {p.name for p in source.iterdir()}
    wanted = {key: base / "package" / key for key in (GAME, MOD)}
    wanted["LIRE-MOI.md"] = ROOT / "docs/Installation.md"
    wanted.update({f"credits/{name}": source / name for name in sorted(CREDITS)})
    assert all(p.is_file() and not p.is_symlink() for p in wanted.values())
    assert out.is_relative_to(ROOT / "dist")
    archive = out / f"{NAME}-v{VERSION}.zip"
    checked = out / "SHA256SUMS.txt"
    dist = out / NAME
    if any(p.exists() for p in [archive, checked, dist]):
        raise FileExistsError("A release exists. Use a fresh --out directory for another build.")
    out.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=out) as d:
        build = Path(d)
        tree = build / NAME
        tree.mkdir()
        sums = {}
        for key, path in wanted.items():
            new = tree / key
            new.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, new)
            sums[key] = digest(new)
            assert sums[key] == digest(path)
        files = json.loads((base / "verified.json").read_text())["archives"]
        assert files == {k: sums[k] for k in (GAME, MOD)}
        manifest = tree / "SHA256SUMS.txt"
        manifest.write_text("".join(f"{v}  {k}\n" for k, v in sorted(sums.items())))
        sums[manifest.name] = digest(manifest)
        with zipfile.ZipFile(build / archive.name, "x", compression=zipfile.ZIP_DEFLATED) as z:
            for path in sorted(sums):
                zi = zipfile.ZipInfo(f"{NAME}/{path}", (2026, 12, 28, 0, 0, 0))
                zi.external_attr = 0o100644 << 16
                zi.compress_type = zipfile.ZIP_STORED if path in (GAME, MOD) else zipfile.ZIP_DEFLATED
                z.writestr(zi, (tree / path).read_bytes())
        with zipfile.ZipFile(build / archive.name) as z:
            assert z.testzip() is None
            assert sorted(z.namelist()) == sorted(f"{NAME}/{name}" for name in sums)
            for name, h in sums.items():
                assert hashlib.sha256(z.read(f"{NAME}/{name}")).hexdigest() == h
        tree.rename(dist)
        (build / archive.name).rename(archive)
        checked.write_text(f"{digest(archive)}  {archive.name}\n")
    print(archive, archive.stat().st_size, "bytes")
    print(checked.read_text().strip())
    return archive


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("--out", type=Path, default=ROOT / "dist")
    opts = p.parse_args()
    release(opts.label, opts.out.resolve())
