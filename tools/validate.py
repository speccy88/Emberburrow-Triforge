"""Examine the actual files consumed by Triforge, independent of the generator."""

import base64
import json
import sys
import struct
import wave
import subprocess
from pathlib import Path
from collections import deque
from PIL import Image


def load(path):
    return [
        json.loads((path / name).read_text())
        for name in [
            "zelda3_world.json",
            "zelda3_events.json",
            "zelda3_database.json",
            "zelda3_database/valbois.json",
        ]
    ]


def cells(s, n, b):
    data = base64.b64decode(s, validate=True)
    assert len(data) == n * (2 if b == "H" else 4)
    return struct.unpack(f"<{n}{b}", data)


def adjacent(x, y):
    return [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]


def reachable(walkable, start, stops):
    seen = {start}
    queue = deque([start])
    while queue:
        t = queue.popleft()
        if t in stops:
            continue
        for pt in adjacent(*t):
            if pt in walkable and pt not in seen:
                seen.add(pt)
                queue.append(pt)
    return seen


def validate(path):
    path = Path(path).resolve()
    world, book, db, meta = load(path)
    assert world["Kind"] == "Empty" and world["Version"] == book["Version"] == 1 and meta["version"] == 4
    assert world["Start"] == {"Map": 1, "X": 20, "Y": 24}
    maps = {m["Id"]: m for m in world["Maps"]}
    tiles = {s["Id"]: s for s in world["Tilesets"]}
    assert len(world["Maps"]) == len(world["Tilesets"]) == len(meta["areas"]) == 60
    assert set(maps) == set(tiles) == set(range(1, 61))
    assert {m["Folder"] for m in maps.values()} == {0} | {f["Id"] for f in world["Folders"]}
    assert world["NextMapId"] > max(maps)
    assets = path / "zelda3_database"

    def present(s):
        p = (assets / s).resolve()
        assert p.is_relative_to(assets) and p.is_file(), p
        return p

    pngs = list(path.rglob("*.png"))
    for file in pngs:
        with Image.open(file) as im:
            im.verify()
    for key, s in db["sprites"].items():
        a = s["look"]
        with Image.open(present(a["picture"])) as pic:
            w, h = pic.size
        assert w % a["frameWidth"] == h % a["frameHeight"] == 0
        n = w * h // (a["frameWidth"] * a["frameHeight"])
        assert n == 4
        assert {a["otherwise"], *a["shows"].values()} <= {f["name"] for f in a["animations"]}
        for action in a["animations"]:
            assert (
                all(0 <= i < n for i in action["frames"])
                and len(action["frames"]) == len(action["times"])
                and min(action["times"]) > 0
            )
    for k, w, h in [
        ("hero", 480, 36),
        ("paw", 16, 16),
        *((f"blade{i}", 1536, 64) for i in range(1, 5)),
        *((k, 768, 32) for k in ["shaft", "flame", "tide", "ice", "curse"]),
    ]:
        with Image.open(present("characters/" + k + ".png")) as pic:
            assert pic.size == (w, h)
    for k in range(len(meta["people"])):
        present("portraits/%s.png" % k)
    present(db["system"]["titlePicture"])
    for i in db["ownItems"]:
        assert i["common"] in {c["Id"] for c in book["Common"]}
        with Image.open(present(i["icon"])) as im:
            assert im.size == (16, 16)
    assert len(set(s["file"] for s in db["music"].values())) == 8
    for name in set(s["file"] for s in db["music"].values()):
        p = present(name)
        assert (
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "stream=codec_name", "-of", "csv=p=0", str(p)]
            )
            .strip()
            .startswith(b"mp3")
        )
    for k in db["sounds"].values():
        present(k)
    for file in assets.glob("sounds/*.wav"):
        with wave.open(str(file)) as w:
            assert w.getnchannels() == 1 and w.getsampwidth() == 2 and w.getnframes() > 64
    ev = {e["Id"]: e for e in book["Events"]}
    assert len(ev) == len(book["Events"]) and book["NextEventId"] > max(ev)
    graph = {i: set() for i in maps}
    dests = {1: {(20, 24)}}
    for e in [*book["Events"], *book["Common"]]:
        src = int(e["Map"][4:], 16) if "Map" in e else 0
        for pg in e.get("Pages", [e]):
            depth = 0
            for cmd in pg["Commands"]:
                op = cmd["Op"]
                n = cmd.get("N", [])
                if op == "if":
                    depth += 1
                if op == "else":
                    assert depth >= 1
                if op == "end":
                    depth -= 1
                assert depth >= 0
                if op == "switch":
                    assert 1 <= n[0] <= n[1] <= len(book["Switches"])
                if op == "variable":
                    assert 1 <= n[0] <= n[1] <= len(book["Variables"])
                    if n[0] == 2:
                        assert 0 <= n[4] < len(meta["lines"])
                if op == "ownitem":
                    assert n[0] in {i["id"] for i in db["ownItems"]}
                if op == "sound":
                    assert f"0x{n[0]:03X}" in db["sounds"]
                if op == "transfer":
                    kind, target, x, y, face, fade = n
                    assert kind == 3 and target in maps and face in (1, 2) and fade == 1
                    dests.setdefault(target, set()).add((x, y))
                    if src:
                        graph[src].add(target)
                    else:
                        assert target == 1
            assert depth == 0
    problems = []
    total = 0
    grids = {}
    for mid, m in maps.items():
        info = meta["areas"][mid - 1]
        assert mid == info["index"] + 1
        assert str(m["Music"]) in db["music"]
        assert (m["Width"], m["Height"]) == (info["width"], info["height"])
        w, h = m["Width"], m["Height"]
        for lamp in info["lights"]:
            assert len(lamp) == 4 and all(type(v) is int for v in lamp), (mid, lamp)
            x, y, r, c = lamp
            assert 0 <= x < 16 * w and 0 <= y < 16 * h and 0 < r < 192 and c in range(4), (mid, lamp)
        with Image.open(present(f"system/survey{mid-1}.png")) as mini:
            assert mini.size == (8 * w, 8 * h)
        ts = tiles[m["Tileset"]]
        types = ts["Types"]
        total += len(types)
        assert set(types) <= {0, 1, 9, 13, 14}
        with Image.open(path / ts["Picture"]) as pic:
            assert pic.width % 16 == pic.height % 16 == 0 and pic.width * pic.height // 256 >= len(types)
        own, t, up = [cells(m[k], w * h, b) for k, b in [("Own", "H"), ("Tiles", "H"), ("Upper", "I")]]
        assert not any(t) and all(0 < v <= len(types) for v in own)
        assert any(up) and all(v == 0 or 0 < v - 65536 <= len(types) for v in up)
        walk = {(i % w, i // w) for i, k in enumerate(own) if types[k - 1] != 1}
        for i, k in enumerate(own):
            assert int(info["grid"][i // w][i % w], 16) == types[k - 1]
        events = [e for e in ev.values() if e["Map"] == f"map:{mid:X}"]
        assert len(events) == len({(e["X"], e["Y"]) for e in events})
        stops = {(e["X"], e["Y"]) for e in events if e["Pages"][0]["Trigger"] == "Touch"}
        assert stops <= walk and dests.get(mid, set()) <= walk - stops, (
            mid,
            dests.get(mid, set()) - (walk - stops),
        )
        locations = [(pt, "arrival") for pt in dests.get(mid, set())]
        for obj in info["objects"]:
            x, y = obj["x"], obj["y"]
            e = ev[obj["eventId"]]
            assert (x, y, e["Map"]) == (e["X"], e["Y"], f"map:{mid:X}")
            assert 0 <= x < w and 0 <= y < h
            for k in ("sprite", "opened"):
                if obj[k]:
                    present(("characters/" if obj["kind"] == "npc" else "world/") + obj[k] + ".png")
            locations.append(((x, y), e["Name"]))
            if obj["solid"]:
                assert (x, y) not in walk
        for s in info["spawns"]:
            p = (s["x"], s["y"])
            assert p in walk - stops and s["hp"] > 0
            present("characters/foe%d.png" % s["foe"])
            locations.append((p, "spawn"))
        safe = {(x, y) for x, y in walk - stops if info["grid"][y][x] != "D" and y > 1}
        grids[mid] = (safe, stops, locations)
        if 1 < mid <= 17:
            assert mid - 1 in graph[mid]
        if mid < 17:
            assert mid + 1 in graph[mid]
    pairs = 0
    for depth in range(30):
        i = depth + 1 if depth < 17 else depth + (18 if depth < 21 else 22 if depth < 25 else 26)
        j = i + (17 if depth < 17 else 4 if depth < 25 else 5)
        spans = range(3) if 17 <= depth < 20 or 21 <= depth < 25 else [2]
        if 25 <= depth <= 27:
            spans = [0, 1, 3, 2] if depth == 26 else [0, 2]
        for phase in spans:
            walk = {mid: set(grids[mid][0]) for mid in [i, j]}
            for k in (i, j):
                if depth >= 25:
                    for n, (x, y) in enumerate(meta["areas"][k - 1]["spans"]):
                        with Image.open(present(f"world/link{k-1}-{n}.png")) as img:
                            assert img.size == (48, 32)
                        if (
                            phase == 2
                            or (phase == 1 and k == j and n == 0)
                            or (phase == 3 and k == i and n == 1)
                        ):
                            walk[k].update((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (0, 1))
                    continue
                if depth >= 21:
                    for b, bridge in enumerate(meta["areas"][k - 1]["bridges"]):
                        with Image.open(present(f"world/span{k-1}-{b}.png")) as img:
                            assert img.size == (48, 64)
                        if b < phase:
                            walk[k].update(
                                (x, y)
                                for x in range(bridge - 1, bridge + 2)
                                for y in range(19 - b * 10, 23 - b * 10)
                            )
                    continue
                if not 17 <= depth < 20:
                    continue
                deck = meta["areas"][k - 1]["deck"]
                with Image.open(present("world/deck%d.png" % (k - 1))) as img:
                    assert img.size == (80, 96)
                if phase == 2 or phase == 1 and ((k == j) == (depth != 18)):
                    walk[k].update((x, y) for x in range(deck - 2, deck + 3) for y in range(12, 18))
            landing = walk[i] & walk[j]
            assert landing
            if phase == 2:
                pairs += len(landing)
            for entry, start in [(mid, pt) for mid in (i, j) for pt in dests.get(mid, ())]:
                # Returning from a workshop requires the outer puzzle, including its bridge.
                if 17 <= depth < 20 and phase == 0 and start[1] < 17:
                    continue
                visited = {i: set(), j: set()}
                queue = deque([(entry, start)])
                while queue:
                    k, pt = queue.popleft()
                    allowed = walk[k]
                    if pt in visited[k] or pt not in allowed:
                        continue
                    visited[k].add(pt)
                    if pt in landing:
                        queue.append((i + j - k, pt))
                    queue.extend((k, q) for q in adjacent(*pt))
                if 25 <= depth <= 27 and phase != 2:
                    assert all(y >= 11 for k in [i, j] for x, y in visited[k])
                    if depth == 26:
                        assert ((11, 17) in visited[i]) == (phase == 1)
                        assert ((29, 17) in visited[j]) == (phase == 3)
                        assert (11, 27) in visited[i] and (29, 27) in visited[j]
                    elif depth == 25:
                        nodes = {
                            (14 + x * 3, 12 + y * 3)
                            for y, line in enumerate(meta["rail"])
                            for x, c in enumerate(line)
                            if c == "1"
                        }
                        assert (14, 24) in nodes and (26, 12) in nodes
                        for x, y in nodes:
                            assert (x, y) in landing and (x, y) in visited[i]
                            for u, v in adjacent(x, y):
                                dx, dy = u - x, v - y
                                if (x + 3 * dx, y + 3 * dy) in nodes:
                                    assert all((x + dx * q, y + dy * q) in landing for q in (-1, 1, 2))
                    else:
                        for k in (i, j):
                            for pt, name in grids[k][2]:
                                if pt[1] >= 11:
                                    assert any(q in visited[k] for q in adjacent(*pt)), name
                    continue
                if depth == 28:
                    assert (20, 5) not in reachable(walk[entry], start, set())
                if depth >= 21 and phase < 2:
                    assert all(y >= 22 - 10 * phase for k in [i, j] for x, y in visited[k]), (depth, phase)

                    def pads(k):
                        return {
                            o["flag"]: (o["x"], o["y"])
                            for o in meta["areas"][k - 1]["objects"]
                            if o["kind"] == "pad" and (o["y"] < 22) == bool(phase)
                        }

                    for left, right in [(i, j), (j, i)]:
                        src, tgt = pads(left), pads(right)
                        assert src and src.keys() == tgt.keys()
                        for key, pt in src.items():
                            assert pt in visited[left] and pt in landing, (key, left, pt)
                            assert tgt[key] in reachable(walk[right], pt, set()), (key, right, tgt[key])
                    continue
                if phase == 0:
                    assert all(y >= 17 for k in [i, j] for x, y in visited[k])
                    r = next(r for r in meta["rites"] if r["depth"] == depth and r["index"] == 0)
                    assert (r["x"], r["y"] + 1) in visited[j if r["shadow"] else i]
                    continue
                assert landing <= visited[i] and landing <= visited[j], (
                    i,
                    "isolated mirror cells",
                    landing - visited[i],
                )
                for k in (i, j):
                    for point, label in grids[k][2]:
                        if label in ("arrival", "spawn"):
                            ok = point in visited[k]
                        else:
                            ok = any(p in visited[k] for p in adjacent(*point)) or point in visited[k]
                        if label == "Cible de tir" and k == 24:
                            ok = (19, 17) in visited[k] and point == (19, 13)
                        if not ok:
                            problems.append((k, start, point, label))
                    if i - 1 in (3, 7, 11, 14) and start == (19, 26):
                        assert (19, 4) not in reachable(grids[i][0] | grids[i][1], start, grids[i][1])
                for r in meta["rites"]:
                    if r["depth"] != depth:
                        continue
                    k = j if r["shadow"] else i
                    if r["action"] >= 0:
                        dist = 1 if r["action"] == 0 else 4 if i == 7 else 2
                        assert (r["x"], r["y"] + dist) in visited[k], (k, r)
    for i in range(5):
        present(f"items/works{i}.png")
    for key in ["wagon", "ghostwagon"]:
        present("world/" + key + ".png")
    print("5 paired interiors · 6 drawbridges · both sluice routes and all accessible rail edges")
    for i in range(8):
        present(f"world/house{i}.png")
    for i in range(4):
        present(f"items/charm{i}.png")
    present("world/double.png")
    assert len([o for a in meta["areas"] for o in a["objects"] if o["kind"] == "pad"]) == 22
    print("11 pairs of pressure plates · 8 physical crossings · both directions from every entry")
    print(
        f"{pairs} bidirectional mirror positions · no unavoidable spikes · four broken light crossings · three two-way bridge puzzles"
    )
    assert len(meta["trials"]) == 30 and len(meta["souls"]) == 16
    assert len({r["eventId"] for r in meta["rites"]}) == len(meta["rites"])
    for r in meta["rites"]:
        event = ev[r["eventId"]]
        assert (event["X"], event["Y"]) == (r["x"], r["y"])
        assert all(book["Switches"][k - 1] for k in (r["flag"], r["requires"]) if k)
        present("world/" + r["sprite"] + ".png")
    for key in [
        "miaou",
        "cristal",
        "lueur",
        "lantern",
        "miroir",
        "glas",
        "cendres",
        "essieu",
        "vapeur",
        "ecluse",
        "prisme",
        "stream",
        "birds",
        "wind",
        "tap",
        "hit",
        "parry",
        "lever",
        "blade",
        "gem",
        "spell",
    ]:
        present("sounds/" + key + ".wav")
    for k in ["mirror", "knell", "map", "bell"]:
        present("items/" + k + "-76.png")
    assert len(meta["foes"]) == 35 and len(meta["people"]) == 20
    assert len({g["variable"] for g in meta["gear"]}) == len(meta["gear"])
    for g in meta["gear"]:
        assert book["Variables"][g["variable"] - 1].endswith(g["fr"])
        n = (6 + g["grade"]) if g["kind"] == 1 and g["grade"] < 3 else g["kind"]
        present("items/gear%d.png" % n)
        present("world/gear%d.png" % n)
    for line in meta["lines"][1:]:
        assert line["fr"] and line["en"] and line["speaker"] < len(meta["people"])
    assert not problems, problems[:24]
    print(
        f'OK · {len(maps)} maps · {total} tiles · {len(ev)} events · {sum(len(ds) for ds in dests.values())} unique transfer/start destinations · {len(pngs)} PNG · {len(db["sounds"])} sound slots'
    )
    return graph


if __name__ == "__main__":
    validate(sys.argv[1] if len(sys.argv) > 1 else "data")
