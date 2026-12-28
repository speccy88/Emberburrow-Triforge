"""Native excerpts from Valbois, Valcendre, their paired workshops and encounters."""

from film import ROOT, WORK, BOOT, segment, probe
from pathlib import Path
import argparse
import json
import subprocess


# A sequence can stop pressing buttons to linger on a line or menu.
def preview(upto, tail=""):
    seq = json.loads((ROOT / "tests/campaign.json").read_text())["hold"]
    return ";".join(
        [BOOT] + [f"{a}-{min(upto,b)}:{c}" for a, b, c in seq if a <= upto] + ([tail] if tail else [])
    )


def shots(postgame):
    # The inputs trace an actual playthrough. Pausing the input lets us read a
    # line, see Miette or select a piece of gear. Each range ends inclusively.
    return [
        ("title", 289, 456, dict(hold="")),
        ("village", 788, 1217, dict(hold=preview(965))),
        ("mirror", 988, 1227, dict(hold=preview(1058))),
        ("lift", 1136, 1371, {}),
        ("gear", 1402, 1563, dict(hold=preview(1390, "1410-1411:1024;1492-1494:256"))),
        ("timber", 1683, 1990, {}),
        ("crusher", 3338, 3553, {}),
        ("night", 7738, 8055, {}),
        ("express", 8536, 8985, {}),
        ("bow", 13513, 13832, {}),
        ("echo", 6620, 6865, dict(story="echoes", save=postgame)),
        ("cart", 44966, 45385, {}),
        ("prisms", 50094, 50633, {}),
        ("reflection", 51666, 51983, {}),
        ("dragon", 42659, 42958, {}),
        ("chime", 61260, 61577, {}),
        ("copper", 8058, 8369, dict(hold=preview(8148))),
    ]


def clips(label, host, data, postgame, only=()):
    for name, start, end, args in shots(postgame):
        if only and name not in only:
            continue
        segment(label + "-" + name, start, end, data, host, **args)


def movie(label, out):
    inputs = []
    videos = []
    audio = []
    total = 0
    for i, (name, start, end, _) in enumerate(shots("")):
        path = WORK / "runs" / (label + "-" + name)
        clip = path / "clip.mp4"
        frames = end - start + 1
        assert int(probe(clip)[0]["nb_frames"]) == frames
        inputs.extend(["-i", str(clip), "-i", str(path / "clip.wav")])
        total += frames
        videos.append(f"[{2*i}:v]setpts=PTS-STARTPTS[v{i}]")
        fade = 0.48 if name == "copper" else 0.095
        audio.append(
            f"[{2*i+1}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.065,afade=t=out:st={frames/60-fade}:d={fade}[a{i}]"
        )
    streams = "".join(f"[v{i}][a{i}]" for i in range(len(videos)))
    last = streams + f"concat=n={len(videos)}:v=1:a=1[m][a];[m]scale=1280:720:flags=lanczos,setsar=1[v]"
    filters = ";".join(videos + audio + [last])
    out.parent.mkdir(exist_ok=True, parents=True)
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            *inputs,
            "-filter_complex",
            filters,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-c:v",
            "libx264",
            "-threads",
            "4",
            "-crf",
            "17",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=Emberburrow · Les quatre lanternes",
            out,
        ],
        check=True,
        timeout=360,
    )
    v, a = probe(out)
    assert int(v["nb_frames"]) == total and abs(float(a["duration"]) - total / 60) < 0.025
    print(out, total, "frames", total / 60, "seconds")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("label")
    p.add_argument("--data", type=Path, default=ROOT / "data")
    p.add_argument("--host")
    p.add_argument("--postgame")
    p.add_argument("--join", type=Path)
    p.add_argument("--only", nargs="*")
    args = p.parse_args()
    if args.join:
        movie(args.label, args.join)
    else:
        clips(args.label, WORK / "record-host" / args.host / "runtime", args.data, args.postgame, args.only)
