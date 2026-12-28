"""Floor plans in three-tile spans. Centers align two worlds, walls and walks vary.

Each plan covers x=3..35 and y=3..29. Rows A..I run north to south.
A plus is a gantry, a tilde an uncrossable pool, s a ford, i slick stone.
In a mine, the north and south doorways are cut after the spans.
The first mine keeps the broad wooden bridge that teaches the mirror.
"""

from .world import FLOOR, SOLID, ICE, SHALLOWS
from PIL import Image, ImageDraw
import numpy as np

# The protagonists can enter from both ends. Floor numbers never depend on the random seed.
MINES = {
    2: (
        "..#.....#..",
        "..#.....#..",
        ".+#.....#.+",
        ".+#~+++~#+.",
        "...+...+...",
        "##.+...+.##",
        ".+.~+++~.+.",
        "..+++..++..",
        "....#.#....",
    ),
    3: (
        "###.....###",
        "...+...+...",
        ".#.+++++.#.",
        "##.......##",
        "..+.....+..",
        ".+....#....",
        ".+.#~~~#~~#",
        "..+++..++..",
        "##.......##",
    ),
    4: (
        "..#.....#..",
        "..#.....#..",
        ".##.....##.",
        ".~.+...+.~.",
        "...+...+...",
        "...~+++~...",
        "##~~~~~~~##",
        "..+++..++..",
        ".##.....##.",
    ),
    5: (
        "#..~~.~#...",
        "..+~~.+~~..",
        "...+..+~~+~",
        "~+~~#~+~~+~",
        "s.s.+.+.s.s",
        "....#~..#..",
        "~~~#~~~~~+~",
        "..++...+++.",
        "..##...~~..",
    ),
    6: (
        "~~~.....~~~",
        "..+.....+..",
        "..+.....+..",
        "++~~~~~~~++",
        "s.s.+.+.s.s",
        "~+~.....~+~",
        "~+~~~~~~~+~",
        "...~~..~~..",
        "..+++..++..",
    ),
    7: (
        ".+..#.#..+.",
        "..+++..++..",
        ".s.~...~.s.",
        "..#~~.~~#..",
        "...++..++..",
        ".+..~..~.+.",
        ".+~~~#~~~~~",
        "..+++..+...",
        "....#.#....",
    ),
    8: (
        "~~#.....#~~",
        "..+.....+..",
        "~~~.....~~~",
        "~~~s.+.s~~~",
        "..+~~+~~+..",
        ".s..+.+..s.",
        "~+~~~+~~~+~",
        "..+...+.+..",
        "~~.......~~",
    ),
    9: (
        "#.##...####",
        "......##...",
        "..##..i..i.",
        "....#i##i##",
        ".i...i.i...",
        "#...#...#..",
        "####~~~##..",
        ".......+...",
        "..##...###.",
    ),
    10: (
        ".#.......#.",
        "...~~.~~...",
        ".##.i.i.##.",
        "..i..i..i..",
        "....+.+....",
        "#.#+...+#.#",
        "..#~+++~#..",
        "....+.++...",
        "..##...##..",
    ),
    11: (
        "##......###",
        "....#..i...",
        "##.#ii.##..",
        "...###.###.",
        ".i..i..+...",
        "ii##...#.##",
        ".+###~#####",
        "..+++..++..",
        "###....#...",
    ),
    12: (
        "..#.....#..",
        ".#.......#.",
        "i..~~.~~..i",
        ".~#..i..#~.",
        ".i..i.i..i.",
        "###~...~###",
        "..~~+++~~..",
        ".i....+..i.",
        "....#.#....",
    ),
    13: (
        "#..#...#..#",
        "...#...#...",
        ".+.~+++~.+.",
        ".+.~...~.+.",
        "...+...+...",
        ".#.#.+.#...",
        "~~~~~~~~~+~",
        "..++...+++.",
        "#...+.+...#",
    ),
    14: (
        "..~~...~~..",
        "..++...++..",
        "~~.~...~.~~",
        "##~~~.~~~##",
        "...++..++..",
        ".+.~~.~~.+.",
        "~+~~~~~~~~~",
        "..++...++..",
        "~~.#...#.~~",
    ),
    15: (
        "..+..+..+..",
        "...+...+...",
        "#+~.+.+.~+#",
        ".+~.....~+.",
        "...++..++..",
        "###.#.#.###",
        "~~~~~~++++~",
        "...+...++..",
        "##.......##",
    ),
    16: (
        "##.......##",
        "...+...+...",
        "..~.....~..",
        "+~~++..+~~+",
        "..+.+.+.+..",
        ".~~~+.+~~~.",
        "..~~+++~~..",
        "...+...+...",
        "~~...+...~~",
    ),
}

# Chapels tend to grow around a single tall nave. In the east, ruined galleries
# follow the line of an underground river, with alternate links in the mine.
CRYPTS = {
    1: (
        "#..#...#..#",
        "...........",
        "..##...##..",
        "#.##...##.#",
        "##.......##",
        "#...#.#...#",
        "#..##.##..#",
        "..#.....#..",
        "#.........#",
    ),
    2: (
        ".#..#.##...",
        ".....+#....",
        "#.#+#.##.+.",
        "...+#.#..+.",
        ".#..+.+....",
        "....#.#.#..",
        "~~+~~+~~+~~",
        "...+...+...",
        "##.......##",
    ),
    3: (
        ".#..#.#..#.",
        "..+.....+..",
        "#.#.....#.#",
        "~+~~...~~+~",
        "...........",
        ".#.##.##.#.",
        "..##...##..",
        "....#.#....",
        "..#.....#..",
    ),
    4: (
        "#.#.....#.#",
        "..#.....#..",
        "...+...+...",
        "##.+...+.##",
        "...+...+...",
        ".#+..#..+#.",
        "##.+...+.##",
        "....+.+....",
        "~~..#.#..~~",
    ),
    5: (
        ".#..#.#..#.",
        "..s.....s..",
        "...~~+~~...",
        "~+~~#+#~~+~",
        "...~~.~~...",
        "....+++....",
        "~~+~...~~+~",
        "...s...s...",
        "##..#.#..##",
    ),
    6: (
        "~~~..+..~~~",
        "...+...+...",
        "s~~.....~~s",
        ".+~~~~~~~+.",
        "..+.....+..",
        "~~~s...s~~~",
        "~..#...#..~",
        ".s.+...+.s.",
        "...~~.~~...",
    ),
    7: (
        ".....+.~~~~",
        ".s..+..+...",
        ".+~~~.~~~..",
        ".+~.###.~~~",
        "....+++....",
        "##.~~.~~.##",
        "~~~+~+~+~~~",
        "...+...+...",
        "~~~.....~~~",
    ),
    8: (
        "..~~...~~..",
        ".+.......+.",
        "~~.......~~",
        "~~~~...~~~~",
        "..s..+..s..",
        ".~.~~+~~.~.",
        "..~~~+~~~..",
        "..+...+.+..",
        "##.......##",
    ),
    9: (
        "##.#...#.##",
        "...ii.ii...",
        "...##.##...",
        "#i..#.#..i#",
        ".i.#...#.i.",
        "..+.....+..",
        "###~...~###",
        "...+...+...",
        "##.#...#.##",
    ),
    10: (
        "~~~.....~~~",
        ".+..#.#..+.",
        ".#.#iii#.#.",
        "i#..iii..#i",
        "...+...+...",
        ".#.......#.",
        ".+#~~+~~#+.",
        "...+...+...",
        ".##.....##.",
    ),
    11: (
        "#..##..#..#",
        "..+...i.+..",
        "####.+.##..",
        "~~~##i##~+~",
        "...++..++..",
        "..##i.i.##.",
        "#.###i###.#",
        "...+...+...",
        ".#..#.#..#.",
    ),
    12: (
        "#..#...#..#",
        "..+.....+..",
        "..+.....+..",
        ".#..iii..#.",
        ".i..i.i..i.",
        "~~##...##~~",
        ".+.~+++~.+.",
        "..+.....+..",
        "..~~...~~..",
    ),
    13: (
        ".#.#.+.#...",
        "..+.....+..",
        "##..#+#..##",
        ".+.~#+#~.+.",
        ".........+.",
        "##.##.##.##",
        ".#..#.#..#.",
        "..++...++..",
        "#...+.+...#",
    ),
    14: (
        "##.......##",
        ".+.~.+.~.+.",
        "...~...~...",
        "~~+~.+.~+~~",
        "....+++....",
        ".~~+.#.+~~.",
        ".##.#+#.##.",
        "...+...+...",
        "##.......##",
    ),
    15: (
        ".#..#+#..#.",
        ".+.##.##.+.",
        "...++..++..",
        ".#.#...#.#.",
        "...+...+...",
        "##.##.##..#",
        "~~+~~+~~+~~",
        "...++..++..",
        "##..+.+..##",
    ),
    16: (
        "###.....###",
        "..#.....#..",
        ".+.......+.",
        "~+~.+.+.~+~",
        "...+...+...",
        "#.~~...~~.#",
        ".+~#+++#~+.",
        "...++..++..",
        "~~~.....~~~",
    ),
}


def spans(m, depth, dark=False):
    plan = (CRYPTS if dark else MINES)[depth]
    assert len(plan) == 9
    pieces = {"#": SOLID, "~": SOLID, "i": ICE, "s": SHALLOWS, ".": FLOOR, "+": FLOOR}
    # Mortar in the crypts and timber in the mines give elevated walkways
    # different materials, even across identical water levels.
    mats = {"+": "h" if dark else "b", "s": "w" if dark else "s"}
    for j, row in enumerate(plan):
        assert len(row) == 11, (depth, j, row)
        for i, symbol in enumerate(row):
            m.rect(3 + i * 3, 3 + j * 3, 3, 3, mats.get(symbol, symbol), pieces[symbol])
    # Recess only the outer corner of an exposed 3x3 module. Never erode
    # an approach to a shrine or an archery target.
    for j, row in enumerate(plan):
        for i, symbol in enumerate(row):
            if symbol not in (".", "s", "i") or (i in (1, 5, 9) and j in (1, 4, 7)):
                continue
            for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                x = 4 + i * 3 + dx
                y = 4 + j * 3 + dy
                if m.types[y + dy, x] == SOLID and m.types[y, x + dx] == SOLID:
                    m.rect(x, y, 1, 1, "#", SOLID)
    # A deep fault goes all the way through the *other* map on these floors.
    # Shape the near ends of the bridges into three-tile piers.
    if dark:
        m.rect(17, 24, 5, 4, ".")
        if depth % 4 == 0:
            m.rect(16, 5, 7, 6, ".")
    else:
        if depth in (3, 7, 11, 14):
            for x in {3: [19], 7: [7, 19], 11: [31, 19], 14: [19]}[depth]:
                m.rect(x - 1, 7, 3, 9, ".")
        for x in (7, 31):
            m.rect(x - 1, 24, 3, 3, ".")
        if depth in (6, 10, 16):
            m.rect(28 if depth != 16 else 4, 5, 7, 5, ".")
        if depth == 5:
            m.rect(29, 22, 5, 5, ".")
        if depth == 12:
            m.rect(16, 5, 7, 6, ".")
    m.rect(18, 4, 3, 5, ".")
    if not dark:
        m.rect(17, 22, 5, 7, ".")
        m.rect(15, 24, 9, 4, ".")


def inlay(m, d, dark):
    """A region's material, pattern and light tell the player where they have landed."""
    import math

    z = m.zone
    mark = Image.new("RGBA", m.size, (0, 0, 0, 0))
    p = ImageDraw.Draw(mark)
    ink = (28, 17, 32, 149)
    hue = [(201, 148, 76, 159), (100, 200, 195, 163), (179, 136, 230, 162), (239, 121, 65, 162)][z]
    if dark:
        hue = [(159, 84, 90, 171), (102, 172, 208, 164), (165, 134, 218, 161), (200, 93, 68, 162)][z]
    # Quiet geometric bosses in the paving and edging at submerged stairs.
    for y, x in zip(*np.where(np.isin(m.climate, list(".bhswi")))):
        x = int(x)
        y = int(y)
        u, v = x * 16 + 8, y * 16 + 8
        for nx, ny in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if m.climate[y + ny, x + nx] != "~":
                continue
            a = u + nx * 7
            b = v + ny * 7
            # The face below a raised edge darkens the water. Trestle
            # bridges have vertical braces instead of cut stone blocks.
            if ny == 1:
                wood = m.climate[y, x] == "b"
                for k in range(8):
                    darken = k * 3 + 7 if k < 5 else 72
                    p.line((u - 8, b + 1 + k, u + 7, b + 1 + k), (12, 7, 30, 170 - darken))
                for dx in (-8, 0):
                    height = 3 + (x + y * 5 + dx) % 3
                    p.rectangle((u + dx, b + 1, u + dx + 7, b + height), outline=ink)
                    p.line((u + dx + 1, b + 3, u + dx + 6, b + 3), hue[:3] + (72,))
                if wood:
                    p.line((u - 6, b + 1, u - 6, b + 10), ink, width=3)
                if (x + y) % 3 == 0:
                    p.line((u - 4, b + 9, u + 2, b + 9), hue)
            if nx and m.climate[y, x] == "b":
                p.line((a - 2 * nx, b - 7, a - 2 * nx, b + 8), ink, width=3)
                p.line((a - 2 * nx, b - 7, a - 2 * nx, b + 8), (200, 152, 92, 191))
                p.ellipse((a - 2, b - 8, a + 2, b - 4), fill=(131, 84, 44, 246), outline=ink)
                p.line((a - 1, b - 7, a, b - 7), (237, 192, 115, 255))
            p.line((a - ny * 8, b - nx * 8, a + ny * 8, b + nx * 8), ink, width=3)
            p.line((a - ny * 7, b - nx * 7, a + ny * 7, b + nx * 7), hue, width=1)
            p.point((a, b), "#d8b897")
        if m.climate[y, x] in "bh" and (x + y) % 2 == 0:
            for a, b in [(-5, -5), (5, 5)]:
                p.line((u + a, v + b, u + a + 1, v + b + 1), ink, 2)
                p.point((u + a, v + b), hue)
        # Alternating square cuts along ice and water keep slippery floors legible.
        if m.climate[y, x] == "i":
            if (y + x) % 2:
                p.line((u - 7, v + 4, u - 1, v - 2), (225, 252, 255, 143))
                p.line((u - 2, v + 2, u + 1, v - 1), (225, 252, 255, 154))
            if (3 * x - y) % 5 == 0:
                p.line((u, v - 3, u, v + 3), (255, 255, 255, 159))
                p.line((u - 2, v, u + 2, v), (255, 255, 255, 159))
    # A band of concentric brass, quartz or basalt set into the keeper's floor.
    if (dark and d % 4 == 0) or (not dark and d in (2, 3, 4, 6, 8, 10, 12, 13, 15, 16)):
        cx, cy = 312, 139
        for r in [42, 38, 24, 19]:
            w = round(r * 0.76)
            for dy, col in [(1, ink), (0, hue)]:
                p.ellipse((cx - r, cy - w + dy, cx + r, cy + w + dy), outline=col)
        for j in range(16):
            t = j * math.pi / 8

            def pt(r):
                return cx + round(math.cos(t) * r), cy + round(math.sin(t) * r * 0.76)

            p.line([pt(24), pt(37)], ink, 2)
            p.line([pt(25), pt(37)], hue)
            x, y = pt(38)
            p.polygon([(x - 3, y), (x, y - 3), (x + 3, y), (x, y + 3)], hue, ink)
    m.ground.alpha_composite(mark)
    if dark:
        return
    for x in [19] if z == 0 else [17, 21] if z == 3 else []:
        run = None
        for y in range(10, 25):
            walk = y < 24 and m.climate[y, x] in ".b" and m.climate[y, x + 1] != "~"
            if walk and run is None:
                run = y
            if not walk and run is not None:
                if y - run > 3:
                    m.rails(x, run, y, 5)
                run = None


def dress(m, d, dark):
    """Set large machines and altars into the rock without placing invisible walls."""
    z = m.zone
    atlas = "mausolees" if dark else "profondeurs"
    occupied = set()
    if dark:
        centerpiece = (8 if d % 4 == 3 else 4 if d % 4 == 0 else 0) + z
        m.stamp(atlas, centerpiece, 19, 4, 4.8, 4.85, False, 0, 181)
        m.light(19, 2.5, 69, (3, 1, 2, 3)[z])

    # A shelf must sit against an existing wall. Keep all decoration off
    # paths, air over the waterways and the players' line of fire.
    def shelf(atlas, k, cx, cy, w, h, tint, reach, weight=142, flip=False):
        hw = max(0, int(w * 0.43))
        candidates = []
        for y in range(max(2, cy - reach), min(m.h - 3, cy + reach + 1)):
            for x in range(max(3, cx - reach), min(m.w - 3, cx + reach + 1)):
                if abs(x - 19) <= 3 and y <= 6:
                    continue
                if any(
                    (xx, yy) in occupied
                    for xx in range(x - hw, x + hw + 1)
                    for yy in range(y - round(h) + 1, y + 1)
                ):
                    continue
                base = m.climate[y, x - hw : x + hw + 1]
                if not (np.all(base == "#") or (np.all(base == "~") and (k in (1, 5, 9) or w < 1.5))):
                    continue
                if m.types[y + 1, x] == SOLID:
                    continue
                # Objects embedded in a one-tile wall must not cover a path behind them.
                if h > 2.6 and np.any(m.types[y - 2 : y, x - hw : x + hw + 1] != SOLID):
                    continue
                candidates.append(((x - cx) ** 2 + (y - cy) ** 2, x, y))
        if not candidates:
            return
        _, x, y = min(candidates)
        occupied.update(
            (xx, yy) for xx in range(x - hw - 1, x + hw + 2) for yy in range(y - round(h) + 1, y + 2)
        )
        m.stamp(atlas, k, x, y, w, min(h, y + 0.97), True, 0, weight, flip)
        if tint >= 0:
            m.light(x, y - 0.58, 20 + 8 * h, tint)

    features = [0, 0, 8, 4, 0, 9, 5, 1, 9, 6, 10, 2, 10, 7, 11, 7, 3]
    for i, (x, y) in enumerate(((7, 4), (31, 4), (12, 13), (26, 13), (10, 22), (28, 22))):
        if dark:
            n = ((0, 0, 8, 4, 4, 8) if d % 4 == 0 else (4, 0, 0, 8, 8, 4))[i] + z
        else:
            n = features[d] if i in (0, 3) else z + 4 * ((d + i) % 3)
        height = 4.35 if i < 2 else 3.75 if i < 4 else 3.32
        shelf(atlas, n, x, y, height + 0.1, height, (3, 1, 2, 3)[z] if dark else z, 5, 169, i % 2 == 1)
    style = (("mineGear", 3), ("grove", 4), ("mineProps", 7), ("mineGear", 6))[z]
    for tx in (5, 13, 25, 33):
        for ty in (6, 14, 23):
            if dark:
                shelf("valcendre", 5 if (tx + ty) % 3 else 8, tx, ty, 1.18, 2.16, (1, 1, 2, 3)[z], 4, 126)
            else:
                shelf(*style, tx, ty, 1.45, 2.1, z, 4, 129)
    if not dark and z == 1:
        # The tools that built the aqueduct also span its spillways.
        for x, y, part in [(11, 10, 9), (27, 11, 1), (21, 20, 5), (33, 20, 9)]:
            shelf(atlas, part, x, y, 3.15, 3.3, 1, 4)
    # Caches and candle niches are small enough to fit in the last side recesses.
    for pos, (x, y) in enumerate(((4, 7), (34, 7), (4, 16), (34, 16), (4, 25), (34, 25))):
        if dark:
            shelf("valcendre", (4, 9, 6)[(d + pos) % 3], x, y, 1.9, 2.18, -1, 5)
        else:
            shelf("caches", m.rng.choice([8, 9, 12, 13]), x, y, 1.48, 1.55, -1, 5)
