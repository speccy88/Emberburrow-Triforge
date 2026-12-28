"""Record the game one picture and 801 stereo samples per tick, using the 1.0.6 recorder."""

import argparse
import json
import re
import shutil
import subprocess
import wave
from pathlib import Path
from runtime import WORK, ROOT, APP, native
from perf import BOOT


def record_host(label):
    # 1.0.6 on this .NET runtime flushes an already closed stream when ending TF_REC.
    # Change that single close in a private video-only host. Never use it for the tests
    # or the installed game, and never put this third-party assembly in the deliverables.
    source = WORK / "triforge"
    head = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
    assert head == "1fc5ae5f115aa3e73233d30bf5be7b5fe5d00c73"
    w = WORK / "record-host" / label
    base = w / "runtime"
    src = w / "src"
    lib = src / "Triforge.Presentation"
    w.mkdir(parents=True)
    shutil.copytree(APP, base)
    shutil.copytree(source / "src/Triforge.Presentation", lib, ignore=shutil.ignore_patterns("bin", "obj"))
    shutil.copyfile(source / "src/Directory.Build.props", src / "Directory.Build.props")
    f = lib / "Recorder.cs"
    code = f.read_text()
    assert code.count("s_audio.Close();") == 1
    f.write_text(code.replace("s_audio.Close();", "// BinaryWriter.Dispose closes its underlying stream."))
    p = lib / "Triforge.Presentation.csproj"
    refs = "\n".join(
        f'    <Reference Include="{name}" HintPath="{base}/{name}.dll" Private="false"/>'
        for name in ["Triforge.Game", "Triforge.Engine", "MonoGame.Framework"]
    )
    t = p.read_text()
    t = t[: t.index("    <ProjectReference")] + refs + "\n" + t[t.index("  </ItemGroup>") :]
    p.write_text(t)
    subprocess.run(["dotnet", "build", p, "-c", "Release", "-v:q"], cwd=w, timeout=120, check=True)
    shutil.copyfile(lib / "bin/Release/net9.0/Triforge.Presentation.dll", base / "Triforge.Presentation.dll")
    return base


def probe(file):
    info = json.loads(
        subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", file])
    )
    return info["streams"]


def segment(name, begin, end, source, host, *, story="campaign", save=None, hold=None, lang="fr"):
    if not re.fullmatch(r"[a-zA-Z0-9_-]+", name):
        raise ValueError(name)
    root = WORK / "runs" / name
    if hold is None:
        seq = json.loads((ROOT / f"tests/{story}.json").read_text())["hold"]
        hold = ";".join(([BOOT] if not save else []) + [f"{a}-{b}:{c}" for a, b, c in seq if a <= end])
    folder = native(
        name,
        data=source,
        settings={"display": {"showFps": "off"}, "audio": {"volume": 100}},
        boot="",
        hold=hold,
        slot=0 if save else -1,
        previous=save,
        language=lang,
        frames=[end],
        use_mod=True,
        fast=False,
        timeout=max(90, (end - begin) // 5),
        runtime=host,
        extra=[f"--TF_REC={root}/clip.mp4,{begin}"],
    )
    v = probe(folder / "clip.mp4")[0]
    count = end - begin + 1
    with wave.open(str(folder / "clip.wav")) as q:
        assert (
            q.getframerate() == 48060 and q.getnchannels() == 2 and q.getnframes() == 801 * count
        ), q.getparams()
    assert int(v["nb_frames"]) == count and v["r_frame_rate"] == "60/1", v
    log = (folder / "profile/Mods/mods.log").read_text()
    assert "Exception" not in log and "Opening Valbois" in log
    print("Recorded", name, count, "frames", flush=True)
    return folder


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("name")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--host")
    p.add_argument("--begin", type=int, default=30)
    p.add_argument("--end", type=int, default=149)
    options = p.parse_args()
    host = (WORK / "record-host" / options.host / "runtime") if options.host else record_host(options.name)
    segment(options.name, options.begin, options.end, options.data, host)
