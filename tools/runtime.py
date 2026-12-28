"""Staged ARM64 runs. Nothing uses player saves, installed mod folders or a ROM."""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / ".work"
APP = Path("/Applications/Triforge.app/Contents/Resources/Triforge")
HOME = Path.home() / "Library/Application Support/Triforge"
RUNTIME = WORK / "runtime"


def source_data():
    # The original workstation keeps the prototype ID outside Git. A clone
    # can use a separate copy of the shared Emberburrow project in Triforge.
    code = os.environ.get("VALBOIS_PROJECT_ID", "").strip()
    if not code:
        selected = next(
            (f for f in [ROOT / "project-id.txt", ROOT / "local-project-id.txt"] if f.is_file()), None
        )
        if selected is None:
            raise ValueError(
                "Import Emberburrow in Triforge, then set VALBOIS_PROJECT_ID. See docs/Developper.md"
            )
        code = selected.read_text().strip()
    if not re.fullmatch("[A-Fa-f0-9]{40}", code):
        raise ValueError("Expected private project identifier")
    path = HOME / "LauncherData/roms" / code
    meta = json.loads((path / "rom.json").read_text())
    if not (
        meta.get("edited")
        and meta.get("base")
        and meta["base"] != code
        and meta.get("name", "").startswith("Emberburrow")
    ):
        raise ValueError("Choose an imported Emberburrow game, not the player's base data")
    return path


def stage(path, source):
    shutil.copytree(source, path)
    for suffix in ["dat", "tables"]:
        file = "zelda3_assets." + suffix
        assert not (path / file).exists()
        shutil.copy2(source_data() / file, path / file)


def capture(folder):
    stats = []
    for file in sorted((folder / "raw").glob("shot_*.png")):
        out = folder / "rgb" / file.name
        out.parent.mkdir(exist_ok=True)
        # macOS GL backbuffer stores RGB independent of its unused transparency plane.
        subprocess.run(
            [
                "magick",
                str(file),
                "-alpha",
                "off",
                "-define",
                "png:compression-level=1",
                "-define",
                "png:compression-filter=0",
                "PNG24:" + str(out),
            ],
            check=True,
        )
        with Image.open(file) as im, Image.open(out) as vis:
            assert im.convert("RGB").tobytes() == vis.convert("RGB").tobytes()
            alpha = im.convert("RGBA").getchannel("A").histogram()
            stats.append(
                dict(
                    frame=int(file.stem[5:]),
                    size=im.size,
                    transparent=alpha[0],
                    opaque=alpha[255],
                    rgb_sha256=hashlib.sha256(vis.convert("RGB").tobytes()).hexdigest(),
                )
            )
    (folder / "captures.json").write_text(json.dumps(stats, indent=2) + "\n")
    return stats


def invoke(args, folder, timeout, runtime=RUNTIME):
    out = folder / "stdout.txt"
    tic = time.monotonic()
    samples = []
    (folder / "args.json").write_text(json.dumps([str(a) for a in args], indent=2) + "\n")
    with out.open("w") as log:
        proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
            cwd=folder,
            env={**os.environ, "TMPDIR": str(WORK / "tmp")},
        )
        try:
            while proc.poll() is None:
                try:
                    proc.wait(timeout=0.95)
                except subprocess.TimeoutExpired:
                    elapsed = time.monotonic() - tic
                    if elapsed > timeout:
                        raise TimeoutError(f"{folder} after {timeout}s")
                    vals = subprocess.run(
                        ["ps", "-p", str(proc.pid), "-o", "pcpu=,rss="], capture_output=True, text=True
                    ).stdout.split()
                    if len(vals) == 2:
                        samples.append([round(elapsed, 2), float(vals[0].replace(",", ".")), int(vals[1])])
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            (folder / "process.json").write_text(
                json.dumps(
                    dict(
                        exit=proc.returncode,
                        elapsed=time.monotonic() - tic,
                        columns=["seconds", "cpu_percent", "rss_KiB"],
                        samples=samples,
                    ),
                    indent=2,
                )
                + "\n"
            )
            if (runtime / "zelda_debug.log").exists():
                shutil.copy2(runtime / "zelda_debug.log", folder / "engine.log")
    if proc.returncode:
        raise RuntimeError(out.read_text()[-1500:])


def native(
    label,
    *,
    data=ROOT / "data",
    project=None,
    boot="start",
    frames=(1000,),
    keys="",
    hold="",
    fast=False,
    timeout=90,
    slot=-1,
    previous=None,
    use_mod=False,
    audio=False,
    language="fr",
    extra=(),
    interval=30,
    settings=None,
    playtest=False,
    wav=False,
    mods_from=None,
    runtime=None,
):
    if not re.fullmatch("[a-zA-Z0-9_-]+", label):
        raise ValueError(label)
    if runtime is None:
        runtime = RUNTIME
    if not runtime.resolve().is_relative_to(WORK):
        raise ValueError("Test binaries stay in .work")
    if not (runtime / "Triforge").exists():
        shutil.copytree(APP, runtime)
    (WORK / "tmp").mkdir(exist_ok=True, parents=True)
    folder = WORK / "runs" / label
    folder.mkdir(parents=True)
    print("Native", folder, flush=True)
    if project is None:
        project = folder / "base"
        stage(project, data)
    project = Path(project).resolve()
    if not project.is_relative_to(WORK) or not (project / "zelda3_assets.dat").is_file():
        raise ValueError(f"Expected a staged project with local data in .work, got {project}")
    profile = folder / "profile"
    profile.mkdir()
    if previous:
        src = (WORK / "runs" / previous / "profile/saves").resolve()
        assert src.is_relative_to(WORK / "runs")
        shutil.copytree(src, profile / "saves")
    if playtest:
        shutil.copytree(WORK / "testing/Mods", profile / "Mods")
    elif mods_from is not None:
        path = Path(mods_from).resolve()
        assert path.is_relative_to(WORK) and (path / "Valbois/Valbois.dll").is_file()
        shutil.copytree(path / "Valbois", profile / "Mods/Valbois")
    elif use_mod:
        shutil.copytree(ROOT / "dist/Mods/Valbois", profile / "Mods/Valbois")
    config = json.loads((ROOT / "tools/fast.json").read_text())
    config["controls"]["inBackground"] = True
    config["audio"]["volume"] = 8
    if settings:
        for key, content in settings.items():
            config[key].update(content)
    (profile / "settings.json").write_text(json.dumps(config, indent=2))
    (folder / "raw").mkdir()
    frames = sorted(set(frames))
    args = [
        runtime / "Triforge",
        "--assets",
        project / "zelda3_assets.dat",
        "--profile",
        profile,
        "--TF_NOTOASTS=1",
        f"--TF_TRACE={folder}/trace.txt",
        f'--TF_SHOT={slot},{(";".join(map(str,frames)))},{folder}/raw',
        "--TF_KEYS=" + (keys or "0-0:Space"),
    ]
    if language:
        args.append(f"--VALBOIS_LANGUAGE={language}")
    if boot:
        args += [f"--TF_TESTHERE={boot}", f"--TF_TESTSPRITES={interval}", "--TF_TESTNAME=Valbois"]
    if fast:
        args += ["--TF_FAST=1"]
    if not audio:
        args += ["--TF_NOAUDIO=1"]
    if wav:
        args += [f"--TF_AUDIOWAV={folder}/mix.wav"]
    if hold:
        args += ["--TF_HOLD=" + hold]
    invoke(args + list(extra), folder, timeout, runtime)
    shots = capture(folder)
    missing = set(frames).difference(item["frame"] for item in shots)
    if missing:
        issue = (folder / "stdout.txt").read_text(errors="replace")[-640:]
        raise RuntimeError(f"{label} missing frames {sorted(missing)}. {issue}")
    for file in [folder / "stdout.txt", profile / "Mods/mods.log", folder / "engine.log"]:
        if file.exists():
            for line in file.read_text(errors="replace").splitlines():
                if re.search(
                    r"Saving slot|Loading slot|error|crash|Exception|not played|\[World\]|\[Events\]",
                    line,
                    re.I,
                ):
                    print(line[:300])
    if use_mod or playtest:
        log = (profile / "Mods/mods.log").read_text(errors="replace")
        if "[Valbois] loaded:" not in log or re.search(r"Exception|\[error\]", log, re.I):
            raise RuntimeError(f"Mod failed to load or crashed in {folder.name}")
    if (profile / "bug-log.jsonl").exists():
        for line in (profile / "bug-log.jsonl").read_text().splitlines()[-14:]:
            if '"gameFile","mod":"MapEvents"' in line:
                print(line[:500])
    return folder


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("label")
    p.add_argument("--boot", default="start")
    p.add_argument("--frames", type=lambda s: tuple(int(i) for i in s.split(",")), default=(1000,))
    p.add_argument("--keys", default="")
    p.add_argument("--hold", default="")
    p.add_argument("--slot", type=int, default=-1)
    p.add_argument("--previous")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--timeout", type=int, default=90)
    p.add_argument("--fast", action="store_true")
    p.add_argument("--use-mod", action="store_true")
    p.add_argument("--playtest", action="store_true")
    p.add_argument("--audio", action="store_true")
    p.add_argument("--wav", action="store_true")
    p.add_argument("--language", default="fr")
    native(**vars(p.parse_args()))
