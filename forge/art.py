"""Sprite and sound bank import for the original Valbois artwork."""

from pathlib import Path
from functools import lru_cache
import json
import shutil
import subprocess
import wave
from .equipment import ICONS
import numpy as np
from PIL import Image, ImageOps, ImageEnhance

R = Image.Resampling.LANCZOS
HERE = Path(__file__).resolve().parents[1]
SOURCES = HERE / "assets/original"


def write(p, data):
    p.parent.mkdir(exist_ok=True, parents=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def fit(im, w, h):
    return ImageOps.contain(im, (int(w), int(h)), R)


def canvas(size):
    return Image.new("RGBA", size)


def cell(im, w, h, base=-1):
    t = canvas((w, h))
    t.alpha_composite(im, ((w - im.width) // 2, h - im.height if base < 0 else base))
    return t


def strip(frames):
    w, h = frames[0].size
    out = canvas((w * len(frames), h))
    for i, t in enumerate(frames):
        assert t.size == (w, h)
        out.alpha_composite(t, (w * i, 0))
    return out


def better(im):
    return ImageEnhance.Sharpness(im).enhance(1.32)


def sheet_cells(path, cols, rows):
    # Generated gutters can be asymmetric. Split along their true transparent runs.
    im = Image.open(path).convert("RGBA")
    a = np.array(im.getchannel("A"))

    def lines(axis, count):
        m = (a > 80).sum(axis=axis)
        res = [0]
        for n in range(1, count):
            center = round(n * len(m) / count)
            span = len(m) // count // 4
            places = np.where(m[center - span : center + span] == 0)[0] + center - span
            if not len(places):
                raise ValueError(f"No clear gutter in {path} near {center}")
            res.append(round(np.median(places)))
        return res + [len(m)]

    xx, yy = lines(0, cols), lines(1, rows)
    for y in range(rows):
        for x in range(cols):
            tile = im.crop((xx[x], yy[y], xx[x + 1], yy[y + 1]))
            bounds = tile.getchannel("A").point(lambda a: 255 if a > 39 else 0).getbbox()
            assert bounds
            yield tile.crop(bounds)


class Art:
    def __init__(self, src, out):
        self.src, self.out = src, out
        self.hd = src / "classic/mirror/hd"
        self.boxes = json.loads((self.hd / "sheets.json").read_text())
        self.db = out / "zelda3_database"
        for d in ("characters", "system", "music", "items", "sounds", "world", "portraits"):
            (self.db / d).mkdir(exist_ok=True, parents=True)
        self.new = {
            k: list(sheet_cells(SOURCES / (k + ".png"), w, h))
            for k, w, h in [
                ("rouages", 4, 3),
                ("cheminots", 4, 3),
                ("profondeurs", 4, 3),
                ("mausolees", 4, 3),
                ("sanctuaires", 4, 3),
                ("veilleursdujour", 4, 3),
                ("nocturnes", 4, 3),
                ("aube", 4, 3),
                ("lisiere", 4, 3),
                ("valcendre", 4, 3),
                ("veilleurs", 4, 3),
                ("faille", 4, 3),
                ("arsenal", 4, 3),
                ("lio", 4, 3),
                ("valbois", 2, 2),
                ("chaton", 4, 3),
                ("lanternes", 2, 2),
                ("portes", 4, 2),
                ("gardiens-alpha", 4, 2),
            ]
        }
        self.looks = {}

    @lru_cache(maxsize=128)
    def full(self, atlas):
        return Image.open(self.hd / (atlas + ".webp")).convert("RGBA")

    @lru_cache(maxsize=512)
    def src_art(self, name, i):
        if name in self.new:
            return self.new[name][i]
        x, y, w, h = self.boxes[name][i]
        t = self.full(name).crop((x, y, x + w, y + h))
        return t.crop(t.getbbox())

    @lru_cache(maxsize=1024)
    def sprite(self, name, i, w, h, mirror=False):
        t = better(fit(self.src_art(name, i), w, h))
        return ImageOps.mirror(t) if mirror else t

    def title(self):
        # Keep the important details inside the narrow title safe area.
        logo = fit(Image.open(self.src / "art/logo.webp").convert("RGBA"), (596), (185))
        im = ImageOps.fit(Image.open(self.src / "art/hamlet.webp").convert("RGBA"), (960, 540), method=R)
        im.alpha_composite(logo, ((960 - logo.width) // 2, 24))
        im.save(self.db / "system/title.png")
        for k in ("portrait", "hamlet", "kitten", "logo"):
            t = Image.open(self.src / ("art/" + k + ".webp")).convert("RGBA")
            fit(t, 1100 if k != "portrait" else 168, 820).save(self.db / f"system/{k}.png")
        for k in ("Town", "Mine", "Water", "Crystal", "Forge"):
            fit(self.full("chapter" + k), 768, 512).save(self.db / f"system/{k}.png")

    def player(self):
        poses = []
        for i in range(12):
            row, col = divmod(i, 4)
            t = self.sprite("chaton", i, 36, 32 if col in (0, 3) else 31)
            poses.append(cell(t, 40, 36))
        strip(poses).save(self.db / "characters/hero.png")
        # Sword hilt is at bottom left in the source. Each frame pivots around it.
        for level in range(4):
            sword = self.sprite("arsenal", level, 24, 24)
            frames = []
            for angle in range(0, 360, 15):
                im = canvas((64, 64))
                im.alpha_composite(sword, (28, 36 - sword.height))
                frames.append(im.rotate(45 - angle, resample=Image.Resampling.BICUBIC, center=(32, 32)))
            strip(frames).save(self.db / f"characters/blade{level+1}.png")
            cell(self.sprite("arsenal", level, 48, 48), 48, 48).save(self.db / f"items/blade{level+1}.png")
        cell(self.sprite("arsenal", 5, 13, 13), 16, 16, 1).save(self.db / "characters/paw.png")
        for name, n in [("shaft", 4), ("flame", 8), ("tide", 9), ("ice", 10), ("curse", 11)]:
            sprite = self.sprite("arsenal", n, 20 if n == 4 else 17, 12)
            im = cell(sprite, 32, 32, (32 - sprite.height) // 2)
            strip([im.rotate(-a, resample=Image.Resampling.BICUBIC) for a in range(0, 360, 15)]).save(
                self.db / f"characters/{name}.png"
            )
        for key, idx in [("map", 7), ("bell", 6)]:
            cell(self.sprite("arsenal", idx, 72, 72), 76, 76).save(self.db / f"items/{key}-76.png")
        for n, (sheet, idx) in enumerate(
            [
                ("arsenal", 0),
                ("arsenal", 5),
                ("gear", 10),
                ("loot", 4),
                ("loot", 0),
                ("loot", 1),
                ("mineGear", 9),
                ("loot", 8),
                ("loot", 14),
                ("loot", 13),
                ("loot", 10),
                ("mineProps", 13),
                ("loot", 9),
                ("charms", 4),
            ]
        ):
            cell(self.sprite(sheet, idx, 46, 46), 48, 48).save(self.db / f"items/hud{n}.png")
        for i in range(4):
            for sz in (16, 32, 80):
                name = f"lamp{i+1}" + ("" if sz == 16 else f"-{sz}")
                cell(self.sprite("lanternes", i, sz, sz), sz, sz).save(self.db / f"items/{name}.png")

    def actor(self, key, label, sources, num, w, h):
        frames = []
        for a, i, scale in sources:
            t = self.sprite(a, i, w - 2, round((h - 2) * scale))
            frames.append(cell(t, w, h))
        pic = "characters/" + key + ".png"
        strip(frames).save(self.db / pic)
        cycles = [
            ("idle", [0, 1], [31, 13]),
            ("walk", [0, 1, 0, 1], [7, 6, 7, 6]),
            ("attack", [2, 2, 1], [4, 4, 8]),
            ("north", [3, 3], [10, 10]),
        ]
        self.looks[f"0x{num:02X}"] = dict(
            name=label,
            look=dict(
                picture=pic,
                frameWidth=w,
                frameHeight=h,
                originX=w // 2 - 8,
                originY=h - 16,
                animations=[dict(name=k, frames=f, times=t) for k, f, t in cycles],
                shows={
                    f"{a}:{d}": ("north" if d == 3 else name)
                    for a, name in enumerate(("idle", "walk", "attack"))
                    for d in range(4)
                },
                otherwise="idle",
            ),
        )

    def actors(self, npcs, foes):
        for i, name in enumerate(npcs):
            poses = (
                [("lio", j, 1) for j in range(4)]
                if i == 12
                else [("locals", i, t) for t in (1, 0.96, 0.91, 1)]
            )
            self.actor("local" + str(i), name, poses, 0x10 + i, 36, 36)
            cell(self.sprite(poses[0][0], poses[0][1], 132, 142), 144, 144).save(
                self.db / f"portraits/{i}.png"
            )
        for i, (fr, en, idx) in enumerate(foes):
            group = ["monster", "strikeClean", "rearA"] if idx < 16 else ["monsterClean", "strikeB", "rearB"]
            j = idx % 16
            size = 52 if i >= 16 else 32
            frames = [(group[0], j, 1), (group[0], j, 0.92), (group[1], j, 1), (group[2], j, 1)]
            if i in (18, 20, 22, 25):
                k = (18, 20, 22, 25).index(i)
                frames = [("gardiens-alpha", n, h) for n, h in [(k, 1), (k, 0.94), (k + 4, 1), (k, 1)]]
            self.actor("foe" + str(i), fr, frames, 0x40 + i, size, size)
        from .reflection import SPIRITS

        for j, (fr, en) in enumerate(SPIRITS):
            self.actor(
                "foe" + str(26 + j),
                fr,
                [("veilleurs", j + offset, height) for offset, height in [(0, 1), (0, 0.95), (4, 1), (8, 1)]],
                0x40 + 26 + j,
                52,
                52,
            )
        for j, name in enumerate(["Miette", "Oswin"]):
            self.actor(
                "local" + str(13 + j),
                name,
                [("faille", 4 + 2 * j + n, 1) for n in [0, 1, 1, 0]],
                0x1D + j,
                36,
                36,
            )
            cell(self.sprite("faille", 4 + j * 2, 132, 142), 144, 144).save(self.db / f"portraits/{13+j}.png")
        from .refuges import sprites

        sprites(self)
        from .fields import BEASTS

        for j, (label, en) in enumerate(BEASTS):
            if j == 1:
                frames = [("aube", k, 1) for k in [4, 4, 5, 6]]
            else:
                k = 3 if j == 0 else j - 2
                frames = [("nocturnes", k + off, sz) for off, sz in [(0, 1), (0, 0.94), (4, 1), (8, 1)]]
            n = 52 if j < 2 else 32
            self.actor("foe" + str(30 + j), label, frames, 0x40 + 30 + j, n, n)
        self.actor("awakened", "Miette · matin", [("aube", k, 1) for k in range(4)], 0x1F, 36, 36)
        cell(self.sprite("aube", 0, 132, 142), 144, 144).save(self.db / "portraits/15.png")

    def objects(self, relics):
        for j, key in enumerate(["leaf", "tear", "firefly", "daybell"]):
            cell(self.sprite("aube", 8 + j, 78, 78), 80, 80, 1).save(self.db / f"items/{key}.png")
            cell(self.sprite("aube", 8 + j, 24, 24), 48, 48).save(self.db / f"world/{key}.png")
        cell(self.sprite("lisiere", 8, 34, 37), 48, 48).save(self.db / "world/road.png")
        for key, n in [
            ("mirror", 0),
            ("ritual", 1),
            ("awake", 2),
            ("knell", 3),
            ("valve", 8),
            ("target", 9),
            ("prism", 10),
            ("brazier", 11),
            ("grave", 4),
        ]:
            source = "valcendre" if key == "grave" else "faille"
            cell(self.sprite(source, n, 72, 72), 76, 76).save(self.db / f"items/{key}-76.png")
            cell(self.sprite(source, n, 28, 32), 48, 48).save(self.db / f"world/{key}.png")
        kinds = {
            "chest": ("caches", 4),
            "open": ("caches", 7),
            "brake": ("mineProps", 13),
            "pulled": ("mineProps", 14),
            "ore": ("mineGear", 9),
            "herb": ("wildflower", 2),
            "coin": ("loot", 4),
            "heart": ("loot", 0),
            "well": ("props", 7),
            "tablet": ("mineProps", 4),
            "shop": ("mineProps", 5),
            "closed": ("mineGear", 4),
            "gem": ("loot", 10),
            "relay": ("mineProps", 15),
            "return": ("arsenal", 6),
            "bell": ("loot", 1),
            "spent": ("mineProps", 15),
            "rock": ("mineGear", 7),
            "empty": ("caches", 7),
            "scroll": ("loot", 8),
            "arrow": ("loot", 14),
            "staff": ("loot", 13),
            **{f"relic{d}": r[3] for d, r in relics.items()},
        }
        for k, (s, i) in kinds.items():
            size = {
                "closed": 45,
                "well": 40,
                "return": 41,
                "tablet": 32,
                "rock": 16,
                "empty": 15,
                "spent": 18,
                "coin": 14,
                "heart": 14,
                "ore": 23,
            }.get(k, 27)
            cell(self.sprite(s, i, size, size), 48, 48).save(self.db / f"world/{k}.png")
        for k in ("return", "arrow", "staff", "bell", "heart", "scroll"):
            s, i = kinds[k]
            cell(self.sprite(s, i, 16, 16), 16, 16).save(self.db / f"items/{k}.png")
        for j, (sheet, idx) in enumerate(
            [*ICONS, ("loot", 8), ("gear", 8), ("gear", 9), ("gear", 10), ("charms", 6), ("loot", 7)]
        ):
            cell(self.sprite(sheet, idx, 78, 78), 80, 80, 1).save(self.db / f"items/gear{j}.png")
            cell(self.sprite(sheet, idx, 19, 19), 48, 48).save(self.db / f"world/gear{j}.png")
        for j, idx in enumerate([3, 10, 7, 11]):
            cell(self.sprite("sigils", idx, 24, 24), 32, 32, 4).save(self.db / f"world/echo{j}.png")
            cell(self.sprite("sigils", idx, 64, 64), 64, 64).save(self.db / f"items/echo{j}.png")
        for d, r in relics.items():
            cell(self.sprite(*r[3], 16, 16), 16, 16).save(self.db / f"items/relic{d}.png")
        for i in range(4):
            cell(self.sprite("lanternes", i, 27, 32), 48, 48).save(self.db / f"world/lamp{i+1}.png")

    def audio(self):
        orig = self.src / "audio/valbois"
        for k in ("valbois", "galeries", "ouverture", "aqueducs", "geodes", "creuset", "gardiens"):
            shutil.copyfile(orig / (k + ".mp3"), self.db / f"music/{k}.mp3")
        from .score import nocturne

        nocturne(self.db / "music/valcendre.mp3")
        cues = json.loads((orig / "foley.json").read_text())

        def decode(path):
            return np.frombuffer(
                subprocess.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-i",
                        str(path),
                        "-ac",
                        "1",
                        "-ar",
                        str(cues["hz"]),
                        "-f",
                        "f32le",
                        "pipe:1",
                    ]
                ),
                dtype="<f4",
            )

        def wav(name, d, peak=0.63):
            a = np.array(d, dtype=np.float32)
            a *= peak / max(0.03, float(np.max(np.abs(a))))
            n = min(len(a) // 6, 185)
            a[:n] *= np.linspace(0, 1, n)
            a[-n:] *= np.linspace(1, 0, n)
            with wave.open(str(self.db / f"sounds/{name}.wav"), "w") as out:
                out.setparams((1, 2, cues["hz"], 0, "NONE", ""))
                out.writeframes(np.rint(a * 32766).astype("<i2").tobytes())

        bank = decode(orig / "foley.mp3")
        assert abs(len(bank) - cues["length"]) <= 1152
        for name, choices in cues["cues"].items():
            for i, (start, length) in enumerate(choices):
                wav(name + ("" if i == 0 else str(i)), bank[start : start + length])
        originals = {
            k: decode(HERE / f"assets/sound/{k}.wav")
            for k in [
                "cristal",
                "miaou",
                "lueur",
                "miroir",
                "cendres",
                "glas",
                "essieu",
                "vapeur",
                "ecluse",
                "prisme",
            ]
        }
        for name, w in originals.items():
            wav(name, w)
        # A flint clicks first, followed by a soft chime.
        click = originals["lueur"]
        ring = originals["cristal"]
        offset = round(cues["hz"] * 0.38)
        combined = np.zeros(max(len(click), offset + len(ring)))
        combined[: len(click)] = click * 0.65 / np.max(np.abs(click))
        combined[offset : offset + len(ring)] += ring / np.max(np.abs(ring))
        wav("lantern", combined)
        groups = {
            "blade": [0x101, 0x102, 0x103, 0x104, 0x107, 0x109, 0x20D, 0x206, 0x223],
            "parry": [0x105, 0x106, 0x108, 0x10A, 0x232],
            "hit": [0x10B, 0x10C, 0x126, 0x127, 0x208, 0x21C, 0x221],
            "spell": [
                0x10D,
                0x10E,
                0x10F,
                0x113,
                0x114,
                0x115,
                0x12C,
                0x133,
                0x137,
                0x201,
                0x219,
                0x226,
                0x228,
                0x229,
                0x22A,
            ],
            "wood": [0x116, 0x117, 0x118, 0x119, 0x121, 0x122, 0x123],
            "lever": [0x225, 0x215, 0x216],
            "grass": [0x11A, 0x11B, 0x11C, 0x124, 0x125, 0x128],
            "barrel": [0x11E, 0x11F, 0x203],
            "coin": [0x20A, 0x214, 0x22F],
            "gem": [0x20B, 0x20F, 0x21A, 0x21B, 0x222, 0x22D, 0x22E],
            "coffer": [0x20E],
            "flask": [0x20D, 0x12D],
            "open": [0x210, 0x211],
            "close": [0x212],
            "tap": [0x129, 0x12B, 0x13C, 0x20C, 0x220, 0x224],
            "drop": [0x209, 0x230, 0x22B],
        }
        sounds = {f"0x{bus*256+n:03X}": "sounds/cloth.wav" for bus in (1, 2) for n in range(1, 64)}
        for group, codes in groups.items():
            for i, code in enumerate(codes):
                alt = i % len(cues["cues"][group])
                sounds[f"0x{code:03X}"] = f'sounds/{group}{alt or ""}.wav'
        levels = {
            k: (0 if k in ("0x20C", "0x129") else 12 if k == "0x12B" else 38 if k[:3] == "0x1" else 46)
            for k in sounds
        }
        pick = {
            1: "ouverture",
            2: "valbois",
            11: "ouverture",
            17: "aqueducs",
            18: "galeries",
            20: "geodes",
            21: "gardiens",
            22: "creuset",
            24: "valcendre",
            25: "creuset",
            26: "galeries",
            27: "aqueducs",
            28: "valcendre",
        }
        # Cover startup, file select, incidental stingers, defeat and unplanned engine track requests.
        tracks = {
            str(k): dict(
                file="music/" + pick.get(k, "valbois") + ".mp3",
                volume=43 if k in (24, 28) else 32 if 24 <= k <= 28 else 52,
            )
            for k in range(1, 35)
        }
        return dict(music=tracks, sounds=sounds, soundVolumes=levels)
