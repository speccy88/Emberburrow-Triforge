"""Tile geography for Valbois. WorldBook data, no base-game art."""

import base64
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from .art import R, canvas

# Physical tiles are written in LE. A layer's art can change without changing its walkability.
SOLID, FLOOR, ICE, SPIKE, SHALLOWS = 1, 0, 14, 13, 9
SIZE = 16
HUBS = [(7, 7), (19, 7), (31, 7), (7, 16), (19, 16), (31, 16), (7, 25), (19, 25), (31, 25)]
ZONES = ["Galeries de bois", "Aqueducs", "Cavernes de cristal", "Fonderie profonde"]
SCENES = [
    "Valbois",
    "Puits abandonné",
    "Atelier du Fracasseur",
    "Salle des automates",
    "Grand treuil",
    "Écluses",
    "Station de pompage",
    "Canal oublié",
    "Réservoir",
    "Champignonnière",
    "Forge de quartz",
    "Géodes",
    "Faille de cristal",
    "Armurerie",
    "Hauts fourneaux",
    "Conseil des braises",
    "Cœur de la mine",
]
EN = [
    "Valbois",
    "Abandoned Shaft",
    "Crusher’s Workshop",
    "Hall of Clockworks",
    "Great Winch",
    "Sluice Gates",
    "Pumping Station",
    "Forgotten Canal",
    "Reservoir",
    "Mushroom Farm",
    "Quartz Forge",
    "Geodes",
    "Crystal Rift",
    "Armory",
    "Blast Furnaces",
    "Ember Council",
    "Heart of the Mine",
]
START = (20, 24)
MINE = (20, 8)
ARRIVE = (20, 11)
UP = (19, 29)
DOWN = (19, 4)
LAND = (19, 26)
BACK = (19, 7)


def encode(numbers, bits=16):
    return base64.b64encode(np.asarray(numbers, dtype="<u" + str(bits // 8)).tobytes()).decode("ascii")


def tone(im, dark, bright, cap=180, low=0):
    a = np.asarray(im.convert("L"), np.float32)
    t = np.clip((a - low) / (cap - low), 0, 1)[:, :, None]
    return Image.fromarray((np.array(dark) * (1 - t) + np.array(bright) * t).astype("uint8")).convert("RGBA")


def texture(im, size):
    surf = canvas(size)
    for y in range(0, size[1], im.height):
        for x in range(0, size[0], im.width):
            surf.alpha_composite(im, (x, y))
    return surf


def shade(im, x, y, r, amount, color=(24, 15, 37), sy=1.0):
    # Small, local falloff used for pools of lamp light and contact shadows.
    w, h = round(r), round(r * sy)
    v, u = np.ogrid[-h : h + 1, -w : w + 1]
    a = np.maximum(0, 1 - (u / w) ** 2 - (v / h) ** 2) ** 2
    c = Image.new("RGBA", (w * 2 + 1, h * 2 + 1), color)
    c.putalpha(Image.fromarray((a * amount).astype("uint8")))
    im.alpha_composite(c, (int(x) - w, int(y) - h))


class Place:
    def __init__(self, art, floor, seed):
        self.art, self.d = art, floor
        self.w, self.h = (41, 35) if not floor else (39, 33)
        self.zone = (floor - 1) // 4
        self.size = (self.w * 16, self.h * 16)
        self.upper = canvas(self.size)
        self.climate = np.full((self.h, self.w), "g" if not floor else "#", dtype="U1")
        self.types = np.full((self.h, self.w), 0 if not floor else SOLID, dtype="B")
        self.rng = random.Random(seed + floor * 68041)
        self.seed = seed + floor * 68041
        self.lights = []
        self.ground = None
        self.rooms = []

    def rect(self, x, y, w, h, t, kind=FLOOR):
        assert 0 <= x <= x + w <= self.w and 0 <= y <= y + h <= self.h
        if t:
            self.climate[y : y + h, x : x + w] = t
        self.types[y : y + h, x : x + w] = kind

    def block(self, x, y, w=1, h=1):
        self.rect(x, y, w, h, None, SOLID)

    def stamp(self, s, i, x, y, w, h, upper=True, block=0, shadow=0, flip=False):
        im = self.art.sprite(s, i, round(w * 16), round(h * 16), flip)
        px, py = round((x + 0.5) * 16), round((y + 1) * 16)
        if shadow:
            shade(self.ground, px, py - 4, im.width * 0.7, shadow, sy=0.34)
        (self.upper if upper else self.ground).alpha_composite(im, (px - im.width // 2, py - im.height))
        if block:
            n = max(1, round(w * 0.67))
            self.block(round(x - (n - 1) / 2), round(y) - block + 1, n, block)

    def light(self, x, y, r=38, col=0):
        self.lights.append([round(x * 16 + 8), round(y * 16 + 8), round(r), col])
        shade(
            self.ground,
            x * 16 + 8,
            y * 16 + 8,
            r,
            74,
            [(255, 173, 60), (23, 222, 244), (212, 116, 255), (255, 86, 20)][col],
        )

    def water(self, style=0):
        # Pixelated ripples in the palette of the corresponding Emberburrow chapter.
        w, h = 256, 192
        v, u = np.mgrid[:h, :w]
        noise = np.random.default_rng(self.seed).random((h, w))
        lum = (
            75
            + 32 * np.sin(2 * math.pi * (v / 13 + np.cos(2 * math.pi * u / 128)))
            + 16 * np.sin(2 * math.pi * (v / 8 + u / 32))
            + noise * 26
        )
        lum += (
            (np.sin(2 * math.pi * (v / 6 + 0.7 * np.sin(2 * math.pi * u / 64))) > 0.94)
            * (np.sin(2 * math.pi * (u / 32 + v / 24)) > 0.4)
            * 112
        )
        im = Image.fromarray(np.uint8(np.clip(lum, 0, 255)))
        colors = [
            ((13, 75, 91), (112, 222, 206)),
            ((14, 51, 67), (67, 174, 185)),
            ((32, 25, 63), (103, 148, 241)),
            ((94, 19, 30), (255, 146, 32)),
        ]
        return tone(im, *colors[style], 245)

    def blend(self, layer, chars, radius=0, fringe=None):
        m = np.isin(self.climate, list(chars))
        if not np.any(m):
            return
        raw = Image.fromarray((m * 255).astype("uint8")).resize(self.size, Image.Resampling.NEAREST)
        if radius:
            # Broken, rounded seams between a path and the bank of plants on either side.
            rng = np.random.default_rng(self.seed + ord(chars[0]))
            h, w = self.size[1], self.size[0]
            n = rng.normal(0, 14, (h // 4, w // 4))
            detail = rng.normal(0, 10, (h, w))
            noise = np.repeat(np.repeat(n, 4, axis=0), 4, axis=1) + detail
            edge = np.array(raw.filter(ImageFilter.GaussianBlur(radius)), float)
            value = edge + noise * np.clip(np.minimum(edge, 255 - edge) / 60, 0, 1)
            raw = Image.fromarray(np.uint8(np.clip((value - 105) * 7, 0, 255)))
            if fringe:
                rim = Image.fromarray(np.uint8(np.clip((value - 63) * 6, 0, 245)))
                self.ground.paste(fringe, (0, 0, *self.size), rim)
        if isinstance(layer, tuple):
            self.ground.paste(layer, (0, 0, *self.size), raw)
        else:
            self.ground.paste(texture(layer, self.size), (0, 0), raw)

    def banks(self, night):
        """Seat exposed banks in the turf. Keep every bridge and sign clear."""
        r = random.Random(self.seed + 1849)
        occupied = set()
        for y in range(3, self.h - 3):
            for x in range(2, self.w - 2):
                if self.climate[y, x] != "r":
                    continue
                if r.random() < 0.17:
                    continue
                north, south = self.climate[y - 1, x] != "r", self.climate[y + 1, x] != "r"
                west, east = self.climate[y, x - 1] != "r", self.climate[y, x + 1] != "r"
                if not any([north, south, west, east]):
                    continue
                u, v = x * 16 + 8, y * 16 + 8
                if north:
                    v -= 8
                elif south:
                    v += 8
                elif west:
                    u -= 8
                elif east:
                    u += 8
                u += r.randint(-4, 4)
                v += r.randint(-2, 2)
                if any((u // 9 + a, v // 9 + b) in occupied for a, b in [(0, 0), (1, 0), (-1, 0), (0, 1)]):
                    continue
                occupied.add((u // 9, v // 9))
                size = r.randint(8, 18)
                index = r.choice(
                    [0, 1, 2, 3, 4, 5, 6, 7] if night else [1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 15]
                )
                sprite = self.art.sprite("shallows", index, size, size, r.random() < 0.5)
                if night:
                    stone = tone(sprite, (27, 19, 37), (150, 119, 160), 170)
                    stone.putalpha(sprite.getchannel("A"))
                    sprite = stone
                shade(self.ground, u, v, size * 0.56, 154, (13, 14, 27), 0.38)
                self.ground.alpha_composite(sprite, (u - sprite.width // 2, v - sprite.height + 2))
                if west or east:
                    continue
                if r.random() < 0.31:
                    x2 = u + r.randint(-7, 7)
                    y2 = v + (6 if north else -6)
                    fleck = ImageDraw.Draw(self.ground)
                    fleck.line((x2, y2, x2 + 3, y2), "#79678b" if night else "#85d1cc")
                    fleck.point((x2 - 2, y2 + 1), "#d3bcda" if night else "#cbe7dc")

    def rails(self, x, y1, y2, w=7):
        draw = ImageDraw.Draw(self.ground)
        cx = x * 16 + 8
        for y in range(y1 * 16, y2 * 16, 9):
            draw.rectangle((cx - w - 4, y, cx + w + 4, y + 3), fill="#462822")
            draw.line((cx - w - 3, y, cx + w + 3, y), fill="#ad8054")
        for px in [cx - w, cx + w]:
            for dx, col in [(-1, "#301e28"), (0, "#c49768"), (1, "#69595b"), (2, "#251b22")]:
                draw.line((px + dx, y1 * 16, px + dx, y2 * 16), col)

    def bridge(self, x, y, w, h):
        ground = self.ground
        wood = texture(self.art.full("floorWood").resize((216, 155), R), (16 * w, 16 * h))
        ground.alpha_composite(wood, (x * 16, y * 16))
        d = ImageDraw.Draw(ground)
        for edge in [x * 16, (x + w) * 16 - 5]:
            for dx, c in enumerate(["#321e1c", "#a5713c", "#e0ae5c", "#815335", "#422932"]):
                d.line((edge + dx, y * 16 - 3, edge + dx, (y + h) * 16 + 1), c)
            for step in range(y * 16 - 3, (y + h) * 16 + 2, 16):
                d.ellipse((edge - 2, step - 2, edge + 6, step + 6), fill="#8c5735", outline="#362121")
                d.ellipse((edge - 1, step - 2, edge + 5, step + 3), fill="#e3aa5b", outline="#673d2b")

    def serialize(self):
        pics = []
        types = []
        ids = {}

        def tile(im, t):
            key = im.tobytes(), int(t)
            if key not in ids:
                ids[key] = len(pics)
                pics.append(im)
                types.append(int(t))
            return ids[key]

        lower = []
        top = []
        for y in range(self.h):
            for x in range(self.w):
                rect = (16 * x, 16 * y, 16 * x + 16, 16 * y + 16)
                low = self.ground.crop(rect)
                assert low.getchannel("A").getextrema() == (255, 255), (
                    x,
                    y,
                    low.getchannel("A").getextrema(),
                )
                lower.append(tile(low, self.types[y, x]) + 1)
                up = self.upper.crop(rect)
                top.append(65537 + tile(up, 0) if up.getbbox() else 0)
        assert len(pics) < 65535
        cols = 32
        atlas = canvas((cols * 16, math.ceil(len(pics) / cols) * 16))
        for i, p in enumerate(pics):
            atlas.paste(p, (i % cols * 16, i // cols * 16))
        # An original miniature of the same layers for the field map and atlas.
        # Live collision and bridge state are drawn separately by the game.
        overview = self.ground.copy()
        if 42 <= self.d < 50:
            home = self.art.sprite("sanctuaires", self.d - 42, 132, 124)
            overview.alpha_composite(home, (328 - home.width // 2, 112 - home.height))
        overview.alpha_composite(self.upper)
        overview.resize((self.w * 8, self.h * 8), R).save(self.art.db / f"system/survey{self.d}.png")
        rel = f"zelda3_tilesets/{self.d+1}.png"
        path = self.art.out / rel
        path.parent.mkdir(exist_ok=True)
        atlas.save(path)
        mid = self.d + 1
        name = self.name if hasattr(self, "name") else SCENES[self.d]
        music = self.music if hasattr(self, "music") else 2 if not self.d else [18, 17, 20, 22][self.zone]
        return dict(
            Id=mid,
            Name=name,
            Folder=getattr(self, "folder", self.zone + 1),
            Width=self.w,
            Height=self.h,
            Look=44 if not self.d else 67,
            Music=music,
            Tileset=mid,
            Tiles=encode([0] * len(lower)),
            Own=encode(lower),
            Upper=encode(top, 32),
        ), dict(Id=mid, Name=name, Picture=rel, Types=types)


def village(art, seed):
    v = Place(art, 0, seed)
    rng = v.rng
    v.rect(18, 7, 5, 25, "p")
    v.rect(4, 19, 33, 4, "p")
    v.rect(15, 18, 11, 8, "p")
    v.rect(5, 10, 31, 2, "p")
    for x in [6, 32]:
        v.rect(x, 11, 3, 10, "p")
        v.rect(x + 3 if x == 6 else x - 3, 21, 3, 10, "p")
    v.rect(9, 29, 23, 2, "p")
    v.rect(12, 28, 5, 3, "p")
    v.rect(24, 28, 5, 3, "p")
    for x in range(v.w):
        y = 13 + round(math.sin(x * 0.59) * 0.7)
        v.rect(x, y, 1, 3, "w", SOLID)
    for x, w in ((6, 3), (18, 5), (32, 3)):
        v.rect(x, 12, w, 5, "b")
    v.block(0, 0, v.w, 3)
    v.block(0, v.h - 2, v.w, 2)
    v.block(0, 0, 2, v.h)
    v.block(v.w - 2, 0, 2, v.h)
    v.ground = texture(
        tone(art.full("meadow").resize((218, 218), R), (8, 53, 55), (172, 194, 77), 155, 46), v.size
    )
    v.blend(
        tone(art.full("fieldstone").resize((104, 71), R), (145, 90, 45), (231, 184, 112), 170),
        "p",
        8,
        "#786133",
    )
    v.blend(v.water(), "w", 4, "#644735")
    for x, w in [(6, 3), (18, 5), (32, 3)]:
        v.bridge(x, 12, w, 5)
    for x in range(41):
        if v.climate[13, x] == "b":
            continue
        if x % 2 == 0:
            y = next(j for j in range(11, 18) if v.climate[j, x] == "w")
            v.stamp("shallows", rng.choice([2, 3, 5, 6, 10, 11, 12]), x, y - 0.15, 1.4, 1.1, False)
            v.stamp("shallows", rng.choice([0, 2, 4, 6, 8, 9, 13]), x, y + 3.25, 1.5, 1.4, False)
    for _ in range(190):
        x, y = rng.randrange(2, 39), rng.randrange(3, 33)
        if v.climate[y, x] == "g":
            v.stamp(
                "wildflower",
                rng.choice([0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 13]),
                x + rng.random() - 0.5,
                y + rng.random() - 0.5,
                1.5,
                0.96,
                False,
            )
    for x in range(1, 42, 2):
        v.stamp("orchard", rng.choice([0, 1, 2, 3]), x, 2 + rng.random() * 0.8, 4.6, 5.1, shadow=176)
    for y in range(4, 34, 3):
        for x in [0, 40]:
            if 12 <= y <= 16:
                continue
            v.stamp("orchard", rng.choice([0, 1, 2, 3]), x, y, 4.6, 5.4, shadow=185)
    for x, y, w, i in ((7, 9, 7, 1), (20, 8, 7, 0), (33, 9, 7, 2), (6, 28, 7, 3)):
        v.stamp("valbois", i, x, y, w, 7, shadow=205)
        v.block(x - 3, y - 5, 7, 6)
        v.light(x, y - 0.7, 52, 0)
    v.rect(19, 8, 3, 1, "p", FLOOR)
    v.rails(20, 9, 12)
    v.stamp("grove", 0, 34, 28, 6.7, 6.7, shadow=188)
    v.block(32, 24, 5, 5)
    v.stamp("orchard", 4, 25, 20, 3.5, 4, block=2, shadow=190)
    for x, y, i in [
        (3, 9, 1),
        (11, 8, 2),
        (14, 7, 0),
        (26, 8, 3),
        (29, 6, 1),
        (37, 10, 2),
        (3, 20, 2),
        (13, 26, 0),
        (27, 26, 3),
        (37, 21, 1),
        (3, 31, 1),
        (36, 31, 3),
    ]:
        v.stamp("orchard", i, x, y, 4.5, 5.5, True, 1, 173)
    for x, y in [
        (16, 11),
        (24, 11),
        (17, 17),
        (23, 17),
        (13, 22),
        (27, 22),
        (17, 27),
        (23, 27),
        (11, 31),
        (29, 31),
    ]:
        v.stamp("grove", 4, x, y, 1.45, 2.5, True, 1, 182)
        v.light(x, y - 1, 32)
    for x, y in [
        (15, 20),
        (29, 18),
        (4, 10),
        (30, 10),
        (9, 27),
        (31, 29),
        (22, 31),
        (12, 11),
        (13, 17),
        (26, 11),
    ]:
        v.stamp("grove", 5, x, y, 1.5, 1.6, True, 1, 158)
    v.stamp("orchard", 5, 13, 10, 2.9, 2.6, True, 1, 174)
    v.stamp("mineGear", 2, 27, 10, 2.4, 2.1, True, 1, 168)
    for x in range(0, 42, 2):
        v.stamp("orchard", rng.choice([0, 1, 3]), x, 36.7 + rng.random(), 4.2, 4, shadow=120)
    # A lit stand for each of the four flames, just south of the guide.
    for x in [15, 17, 23, 25]:
        v.stamp("grove", 3, x, 25, 1.6, 1.7, True, 1, 140)
    return v


# Every landing has a navigable branching floor plan. In some galleries a cave-in
# forces travel around a side. The central room remains accessible from both sides.
BENDS = {3: -1, 5: 1, 7: -1, 9: 1, 11: -1, 13: 1, 14: -1, 15: 1}
LOCKS = {2: 0, 5: 1, 7: 1, 9: 0, 11: 1, 13: 0, 15: 0, 16: 1}
BOSSES = {2: 16, 3: 17, 4: 18, 6: 19, 8: 20, 10: 21, 12: 22, 13: 23, 15: 24, 16: 25}


def mine(art, d, seed):
    m = Place(art, d, seed)
    rng, z = m.rng, m.zone
    from . import plans

    if d == 1:
        # The first landing is a generous, rounded gallery around the wooden bridge.
        for i, (x, y) in enumerate(HUBS):
            a, b = (rng.randint(4, 5), rng.randint(3, 4))
            if i in (7, 4):
                a, b = 5, 4
            m.rooms.append((x, y, a, b))
            for row in range(-b, b + 1):
                pad = max(0, abs(row) + 1 - b)
                m.rect(x - a + pad, y + row, 2 * (a - pad) + 1, 1, ".")
        for i, j in (
            (0, 3),
            (2, 5),
            (3, 4),
            (4, 5),
            (4, 1),
            (6, 7),
            (7, 8),
            (1, 0),
            (1, 2),
            (3, 6),
            (5, 8),
            (4, 7),
        ):
            ax, ay = HUBS[i]
            bx, by = HUBS[j]
            margin = rng.choice([1, 1, 2]) if i != 4 else 2
            if ax == bx:
                m.rect(ax - margin, min(ay, by), margin * 2 + 1, abs(ay - by) + 1, "b")
            else:
                m.rect(min(ax, bx), ay - margin, abs(bx - ax) + 1, 2 * margin + 1, "b")
    else:
        plans.spans(m, d)
    # The walkable bridge is the only crossing here, regardless of biome.
    m.rect(17, 3, 5, 7, ".")
    m.rect(17, 24, 5, 6, ".")
    for x, y in ((19, 4), (19, 29)):
        if y == 4:
            m.block(x - 2, y - 2, 5, 2)
        if y == 4:
            m.block(x - 2, y)
            m.block(x + 2, y)
        if y == 29:
            m.block(x - 2, 30, 5, 2)
    if d == 1:
        m.rect(12, 20, 15, 2, "~", SOLID)
        m.rect(17, 19, 5, 4, "b")
    if z == 3:
        for x, y in [(15, 16), (23, 16), (6, 8), (32, 24), (16, 25), (22, 25)]:
            if m.types[y, x] == 0:
                m.rect(x, y, 1, 1, "!", SPIKE)
    dark, light = [
        ((28, 18, 29), (109, 74, 54)),
        ((10, 24, 40), (39, 96, 110)),
        ((22, 13, 45), (89, 59, 137)),
        ((26, 16, 37), (114, 49, 42)),
    ][z]
    stone = art.full("fieldstone").resize((120, 80), R)
    m.ground = texture(tone(stone, dark, light, 168, 27), m.size)
    # Recessed edging and a stone fascia along the north end of every walkable chamber.
    for y in range(m.h - 1):
        for x in range(m.w):
            if m.climate[y, x] != "#":
                continue
            if m.climate[y + 1, x] not in "#~":
                shade(m.ground, x * 16 + 8, y * 16 + 10, 22, 156, (10, 8, 25))
            elif (x + y) % 2 == 0 and rng.random() < 0.8:
                a = art.sprite("granite", rng.randrange(9), 38, 32)
                tinted = tone(a, dark, light, 168, 12)
                tinted.putalpha(a.getchannel("A"))
                m.ground.alpha_composite(tinted, (x * 16 - 4, y * 16 - 8))
    low, high = [
        ((73, 45, 42), (169, 121, 77)),
        ((41, 61, 71), (134, 168, 162)),
        ((61, 47, 84), (147, 130, 178)),
        ((64, 45, 54), (156, 102, 76)),
    ][z]
    floor = tone(art.full("floorStone").resize((205, 220), R), low, high, 114, 10)
    m.blend(floor, ".bs!i", 3, "#231928")
    m.blend(
        tone(art.full("floorWood").resize((176, 152), R), (77, 38, 32), (182, 129, 70), 115),
        "b",
        1,
        "#311e1e",
    )
    m.blend(m.water(z or 1), "~", 3, "#381e25" if z == 3 else "#141629")
    m.blend(tone(floor, (26, 99, 116), (110, 188, 199), 171), "s", 2)
    m.blend(tone(floor, (54, 108, 159), (178, 219, 245), 152), "i", 1)
    for y, x in zip(*np.where(m.climate == "!")):
        m.stamp("mineGear", 9, int(x), int(y), 1, 1, False)
        m.light(int(x), int(y), 19, 3)
    if d == 1:
        m.bridge(17, 19, 5, 4)
        m.rails(19, 10, 19)
    else:
        plans.inlay(m, d, False)
    # Elevation is visual. The dark base of each wall is impassable.
    for y in range(1, m.h - 1):
        for x in range(1, m.w - 1):
            if m.climate[y, x] != "#" or m.climate[y + 1, x] in "#~":
                continue
            t = tone(art.full("fieldstone").crop((0, 0, 220, 248)).resize((24, 18), R), dark, light, 156)
            m.ground.alpha_composite(t, (x * 16 - 2, y * 16 - 4))
            if rng.random() < 0.16 and abs(x - 19) > 3:
                m.stamp(
                    ["mineGear", "grove", "mineGear", "mineGear"][z],
                    [7, 2, 8, 9][z],
                    x,
                    y,
                    1.7,
                    1.9,
                    True,
                    0,
                    105,
                )
    for i, (x, y, a, b) in enumerate(m.rooms):
        for sign in (-1, 1):
            sx, sy = x + sign * (a - 1), y - b + 1
            if m.types[sy, sx] != FLOOR or i == 7 or abs(sx - 19) <= 2:
                continue
            group = [
                ("mineGear", [2, 3, 7]),
                ("mineProps", [3, 10, 12]),
                ("mineGear", [8, 11, 11]),
                ("mineGear", [6, 9, 10]),
            ][z]
            m.stamp(group[0], rng.choice(group[1]), sx, sy, 1.95, 2.2, True, 1, 177, sign == 1)
            m.light(sx, sy - 0.4, 39, z)
    plans.dress(m, d, False)
    m.stamp("portes", z + 4, 19, 4, 4.25, 4.25, False, 0, 180)
    m.stamp("portes", z, 19, 31, 4.7, 4.7, False, 0, 186)
    for x, y in ((19, 5), (19, 28)):
        m.light(x, y, 47, z)
    # The entrance is painted toward the player. It has a three-tile interaction mouth.
    for x in (17, 21):
        m.block(x, 28, 1, 3)
    return m
