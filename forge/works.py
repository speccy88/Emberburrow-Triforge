"""Paired workshops and the Last Express. All exits and quest payouts are GD events."""

from .art import R, cell
from .world import Place, SOLID, texture, tone
from . import fields
from PIL import ImageDraw, Image
import math

FIRST = 50
REGIONS = [("Ateliers de Valbois", "Valbois workshops"), ("Ateliers de Valcendre", "Valcendre workshops")]
NAMES = [
    ("Pressoir des rubans", "Ribbon Press"),
    ("Chambre des écluses", "Sluice Chamber"),
    ("Fanal du marais", "Marsh Beacon"),
    ("Ligne du levant", "Sunrise Line"),
    ("Gare des lanternes", "Lamplight Station"),
    ("Cellier des ronces", "Briar Cellar"),
    ("Citerne des noyés", "Drowned Cistern"),
    ("Crypte aux prismes", "Prism Crypt"),
    ("Convoi nocturne", "Night Train"),
    ("Quai des ombres", "Shadow Platform"),
]
TRIALS = [
    (
        "Une pomme pour deux",
        "A shared apple",
        "Approche le wagon et pousse-le avec X. Les rails dorés vont de gauche à droite au soleil. Les bleus montent et descendent dans les cendres. Rejoins le pressoir en haut à droite.",
        "Stand beside the cart and push it with X. Golden rails run left and right in daylight. Blue rails run up and down in the ashes. Reach the press at the top right.",
    ),
    (
        "Les clés du meunier",
        "The miller’s keys",
        "Chaque roue ouvre un pont dans le reflet et ferme le précédent. Les deux îles cachent chacune une clé sur la rive opposée. Reviens au sud entre les deux trajets.",
        "Each wheel opens a bridge in the reflection and retracts the previous one. Each island hides a key on the opposite shore. Return south before seeking the next key.",
    ),
    (
        "La course du rayon",
        "Path of light",
        "X fait pivoter une glace. Dirige le rayon vers le nord au premier coude. Les cercles le transmettent entre les rives. Dans la crypte, renvoie-le à droite puis vers le bas.",
        "X rotates a mirror. Turn the first ray north. Circles carry the beam across worlds. In the crypt, send it right and then down.",
    ),
    (
        "Le dernier convoi",
        "The last train",
        "Prends la braise à la pendule. Passe au feu de l’ouest à Valcendre, à celui de l’est à Valbois puis au nord-ouest dans les cendres. Le miroir te rend la gare au nord.",
        "Take the ember from the clock. Light the west signal in Valcendre, the east in Valbois and the northwest in ashes. Cross to find the station in the north.",
    ),
    (
        "Le billet de Lio",
        "Lio’s ticket",
        "À Valbois, le quai s’arrête aux étages impairs. Les pairs se trouvent à Valcendre. Seuls les paliers déjà découverts t’accueillent. La cloche ramène sur la place.",
        "The platform in Valbois stops at odd floors. Even stops are in Valcendre. Only previously visited landings accept your ticket. Ring the bell to get back to the square.",
    ),
]
# Coordinates of stops, sixteenth-pixel tiles. A turn always needs the other shore.
RAIL = ["11111", "10000", "11100", "00111", "11101"]
BEACONS = [(0, 16, 23), (1, 16, 12), (1, 28, 12), (0, 28, 23)]
PASSAGES = [(16, 16), (28, 18)]
SIGNALS = [(1, 9, 24), (0, 31, 16), (1, 9, 8)]
# Span order agrees with the live bridge masks in Workshops.cs.
LOCKS = [[(20, 9)], [(11, 21), (29, 21), (11, 12), (29, 12)], [(20, 9)], [], []]
WORLD_ART = {
    "press": ("rouages", 2, 35),
    "sluice": ("rouages", 4, 33),
    "lightbox": ("rouages", 10, 33),
    "wagon": ("rouages", 0, 33),
    "ghostwagon": ("rouages", 1, 33),
    "wheelBlue": ("rouages", 4, 31),
    "wheelGold": ("rouages", 5, 31),
    "keyBlue": ("rouages", 6, 26),
    "keyGold": ("rouages", 7, 26),
    "emitter": ("rouages", 8, 30),
    "mirrorbase": ("rouages", 9, 27),
    "receiver": ("rouages", 10, 34),
    "gong": ("rouages", 11, 30),
    "wait": ("cheminots", 5, 35),
    "ready": ("cheminots", 4, 35),
    "clock": ("cheminots", 7, 29),
    "engine": ("cheminots", 10, 36),
    "ticket": ("cheminots", 11, 31),
    "track": ("cheminots", 8, 43),
    "trackNight": ("cheminots", 9, 43),
    "platform": ("cheminots", 6, 38),
}


def site(i, dark):
    return FIRST + 5 * int(dark) + i


def sprites(art):
    for key, (atlas, num, size) in WORLD_ART.items():
        cell(art.sprite(atlas, num, size, size), 48, 48).save(art.db / f"world/{key}.png")
    for i, (atlas, n) in enumerate(
        [("rouages", 0), ("rouages", 6), ("rouages", 10), ("cheminots", 7), ("cheminots", 11)]
    ):
        cell(art.sprite(atlas, n, 78, 78), 80, 80, 1).save(art.db / f"items/works{i}.png")


def catalog(b, d, m):
    i = (d - FIRST) % 5
    fr, en = NAMES[d - FIRST]
    z = REGIONS[int(d >= 55)]
    b.maps.append(
        dict(
            index=d,
            fr=fr,
            en=en,
            zoneFr=z[0],
            zoneEn=z[1],
            width=m.w,
            height=m.h,
            zone=m.zone + 1,
            lights=m.lights,
            objects=[],
            spawns=[],
            grid=[],
            bend=0,
            brake=0,
            boss=-1,
            spans=LOCKS[i],
        )
    )


def track(m, dark):
    layer = Image.new("RGBA", m.size, (0, 0, 0, 0))
    p = ImageDraw.Draw(layer)
    marks = []
    for j, row in enumerate(RAIL):
        for i, k in enumerate(row):
            if k != "1":
                continue
            x = (14 + i * 3) * 16 + 8
            y = (12 + j * 3) * 16 + 8
            marks.append((x, y))
            for vertical in [0, 1]:
                if vertical and (j == 4 or RAIL[j + 1][i] != "1"):
                    continue
                if not vertical and (i == 4 or row[i + 1] != "1"):
                    continue

                def pt(a, b):
                    return (x + a, y + b) if vertical else (x + b, y + a)

                opacity = 255 if vertical == dark else 95
                for u in range(6, 47, 7):
                    p.line([pt(-9, u), pt(9, u)], (48, 24, 36, opacity), 4)
                    p.line([pt(-8, u + 1), pt(8, u + 1)], (145, 85, 54, opacity), 2)
                for u in (-6, 6):
                    p.line([pt(u, 0), pt(u, 48)], (29, 18, 41, opacity), 4)
                    p.line(
                        [pt(u, 0), pt(u, 48)],
                        (64, 215, 228, opacity) if vertical else (244, 188, 76, opacity),
                        2,
                    )
                    p.line([pt(u - 1, 0), pt(u - 1, 48)], (245, 232, 175, opacity))
    for x, y in marks:
        for r, fill in [
            (9, "#241930"),
            (7, "#a66a37"),
            (6, "#614243"),
            (4, "#281e33"),
            (2, "#9fd6da" if dark else "#f6cc7b"),
        ]:
            p.ellipse((x - r, y - r, x + r, y + r), fill)
    m.ground.alpha_composite(layer)
    # Engrave the goal in the stones south of the press.
    x, y = 26 * 16 + 8, 12 * 16 + 8
    p = ImageDraw.Draw(m.ground)
    for r, color in [(15, "#361526"), (14, "#ffb433"), (12, "#f8e197")]:
        p.ellipse((x - r, y - r, x + r, y + r), outline=color)
    for j in range(6):
        a = j * math.pi / 3
        u, v = x + int(14 * math.cos(a)), y + int(14 * math.sin(a))
        p.ellipse((u - 2, v - 2, u + 2, v + 2), "#ffef9c", "#502336")
    m.light(26, 12, 43, 0)


def room(art, i, dark, seed):
    m = Place(art, 0, seed + 118175 + i * 1709 + int(dark) * 331)
    m.d = site(i, dark)
    m.name = NAMES[m.d - FIRST][0]
    m.folder = 15 if dark else 14
    m.zone = (0, 1, 2, 3, 0)[i]
    m.music = ([24, 26, 27, 28, 24] if dark else [18, 17, 20, 22, 1])[i]
    z, rng = m.zone, m.rng
    m.rect(0, 0, 41, 35, "#", SOLID)
    for y in range(4, 32):
        trim = max(0, 7 - y, y - 28)
        m.rect(3 + trim, y, 35 - 2 * trim, 1, ".")
    if i in (0, 2):
        m.rect(0, 9, 41, 2, "~", SOLID)
        if i == 0:
            m.rect(10, 11, 21, 17, "b")
            m.rect(5, 15, 3, 6, "~", SOLID)
            m.rect(33, 15, 3, 6, "~", SOLID)
        else:
            for x, y, w, h in [(5, 12, 5, 6), (20, 14, 4, 5), (32, 14, 4, 4), (9, 26, 5, 4), (26, 27, 5, 3)]:
                m.rect(x, y, w, h, "~", SOLID)
            for x, y in PASSAGES:
                m.rect(x - 1, y - 1, 3, 3, "q")
    elif i == 1:
        m.rect(0, 12, 41, 2, "~", SOLID)
        m.rect(0, 21, 41, 2, "~", SOLID)
        m.rect(18, 12, 5, 11, "~", SOLID)
        for x in [11, 29]:
            m.rect(x - 2, 14, 5, 7, "b")
    elif i == 3:
        # Signal lights form an S. Each crossing exists on just one bank.
        for y in [12, 20]:
            m.rect(0, y, 41, 2, "~", SOLID)
        if dark:
            m.rect(8, 19, 3, 4, "b")
        else:
            m.rect(30, 11, 3, 4, "b")
        for x, y in [(17, 15), (26, 25), (13, 6), (29, 6)]:
            m.rect(x, y, 5, 3, "#", SOLID)
    else:
        for x in (8, 16, 24, 32):
            m.rect(x - 2, 6, 5, 21, "b")
        m.rect(3, 14, 35, 4, ".")
        m.rect(3, 23, 35, 4, ".")
    if dark:
        stone = [
            ((30, 22, 40), (106, 66, 81)),
            ((26, 41, 65), (96, 128, 156)),
            ((31, 22, 53), (121, 89, 171)),
            ((36, 26, 42), (135, 73, 79)),
        ][z]
        wood = ((54, 36, 48), (114, 73, 84))
        rock = ((11, 14, 28), (60, 58, 86))
    else:
        stone = [
            ((76, 38, 37), (171, 127, 88)),
            ((43, 69, 79), (132, 162, 165)),
            ((35, 53, 81), (108, 156, 153)),
            ((43, 48, 52), (167, 126, 80)),
        ][z]
        wood = ((74, 34, 29), (183, 124, 75))
        rock = ((27, 17, 29), (98, 78, 80))
    m.ground = texture(tone(art.full("fieldstone").resize((129, 137), R), *rock, 141), m.size)
    slab = art.full("floorStone").resize((207, 178), R)
    m.blend(tone(slab, *stone, 128), ".q", 3, "#150e25")
    m.blend(tone(art.full("floorWood").resize((151, 187), R), *wood, 149), "b", 1, "#271527")
    m.blend(m.water(2 if dark else 1 if i == 0 else z), "~", 3, "#1c1231")
    m.blend(tone(slab, (50, 28, 61), (186, 116, 188), 139), "q", 2, "#d1b574")
    if i in (0, 1, 2):
        floor = m.ground
        for j, (x, y) in enumerate(LOCKS[i]):
            m.ground = floor.copy()
            m.bridge(x - 1, y, 3, 2)
            m.ground.crop(((x - 1) * 16, y * 16, (x + 2) * 16, (y + 2) * 16)).save(
                art.db / f"world/link{m.d}-{j}.png"
            )
            m.ground = floor
            for sx in (x - 2, x + 2):
                m.stamp("valcendre" if dark else "grove", 5 if dark else 4, sx, y, 1.05, 1.85, True, 0, 105)
                m.light(sx, y - 0.55, 38, 1 if dark else 0)
    if i == 0:
        track(m, dark)
        m.stamp("rouages", 2 + int(dark), 26, 7, 5.8, 5.8, True, 2, 218)
        m.stamp("profondeurs", 0, 14, 7, 5, 5, True, 2, 186)
    if i == 1:
        for x in [6, 34]:
            m.stamp("mausolees" if dark else "profondeurs", 5 if dark else 1, x, 8, 5, 5, True, 2, 181)
            m.light(x, 7, 68, 1)
        m.stamp("profondeurs", 9, 20, 20, 5.45, 6, True, 0, 193)
        for x in [6, 34]:
            m.stamp("profondeurs", 5, x, 19, 3.8, 4.51, True, 2, 185)
    if i == 2:
        for x, y in [(6, 16), (34, 17), (11, 29), (28, 29)]:
            m.stamp("valcendre" if dark else "profondeurs", 2 if dark else 6, x, y, 3.2, 4.1, True, 0, 161)
            m.light(x, y - 0.7, 55, 2)
        for x in [12, 28]:
            m.stamp("mausolees", 10 if dark else 2, x, 7, 4.45, 5.85, True, 2, 176)
    if i == 3:
        m.bridge(8 if dark else 30, 19 if dark else 11, 3, 4)
        for x, y in [(19, 17), (28, 27), (15, 8), (31, 8)]:
            m.stamp("cheminots", 3 if dark else 2, x, y, 4.4, 4.6, True, 0, 189)
            m.rails(x, y + 1, y + 3, 10)
    if i == 4:
        for x in (8, 16, 24, 32):
            m.rails(x, 7, 26, 11)
        m.stamp("cheminots", int(dark), 20, 7, 7.1, 7.4, True, 3, 200)
        for x in (8, 32):
            m.stamp("cheminots", 2 + int(dark), x, 7, 5, 5.42, True, 2, 196, x > 20)
        for x in [13, 27]:
            m.stamp("cheminots", 6, x, 29, 3.2, 3.7, True, 2, 179)
    # Buttresses and points of light at the edges leave the entire puzzle surface readable.
    for x in (2, 38):
        for y in (7, 14, 21, 28):
            m.stamp(
                "valcendre" if dark else "mineGear", 8 if dark else 3, x, y, 2.22, 3.21, True, 0, 170, x > 20
            )
            m.light(x, y - 1, 67, 1 if dark else 0)
    for x in [8, 14, 20, 26, 32]:
        if i == 4 and x in (8, 20, 32):
            continue
        if i == 0 and x in (14, 26):
            continue
        m.stamp(
            "mausolees" if dark else "profondeurs",
            z if dark else z + 4 * rng.randrange(3),
            x,
            3,
            3.45,
            3.82,
            True,
            0,
            171,
        )
    for x in [6, 10, 30, 34]:
        if i in (2, 4):
            continue
        m.stamp("valcendre" if dark else "caches", 6 if dark else 8, x, 30, 1.8, 2.5, True, 1, 159)
    for x, y in [(16, 30), (24, 30), (18, 6), (22, 6)]:
        if i == 4 and y == 6:
            continue
        m.stamp("valcendre" if dark else "grove", 5 if dark else 4, x, y, 1.3, 2.5, True, 1, 164)
        m.light(x, y - 0.7, 57, 1 if dark else 0)
    return m


def register(b):
    from .story import pg, op, var, sw, inc, on, cond, snd, transfer

    def say(fr, en):
        return b.line(-1, fr, en)

    for j, name in enumerate(NAMES):
        n = FIRST + j
        i = j % 5
        dark = j >= 5
        b.flags[720 + j] = "Visite · " + name[0]
        b.ev(n, 90, (0, 0), "Arrivée", [pg([var(18, n), sw(720 + j)], trigger="Enter")])
        if i < 3:
            dest = fields.site(i, i == 1)
            x, y = fields.OFFER[i]
            back = (x, y + 1)
            label = fields.FIELDS[dest - fields.FIRST]
        else:
            dest = 17 * int(dark)
            back = (22, 11)
            label = ("Valcendre", "Valcendre") if dark else ("Valbois", "Valbois")
        b.ev(
            n, 1, (20, 30), label[0], [pg([transfer(dest, back, 2)])], "road", "road", solid=True, en=label[1]
        )
        b.flags[730 + i] = TRIALS[i][0]
        if i <= 2:
            b.ev(
                n,
                2,
                (18, 28),
                "Plan",
                [pg(say(*TRIALS[i][2:]))],
                "tablet",
                "tablet",
                solid=True,
                en="Instructions",
            )
        if i < 3 and dark == (i == 1):
            fr, en = fields.TREASURES[i]
            d = [4, 8, 15][i]
            intro = say(
                f"{fr} ! Un puits au nord rejoint désormais l’étage {d} si tu l’as déjà visité.",
                f"{en}! A shaft to the north now leads to floor {d} if you have been there before.",
            )
            reward = [
                sw(616 + i),
                snd(0x20B),
                inc(14),
                inc(6, 2),
                op("fullheal"),
                *intro,
                transfer(dest, back, 2),
            ]
            b.ev(
                n,
                10,
                (20, 6),
                fr,
                [
                    pg(say(*TRIALS[i][2:])),
                    pg(reward, 730 + i, s2=613 + i),
                    pg([op("fullheal"), transfer(dest, back, 2)], 616 + i),
                ],
                "offering",
                ["leaf", "tear", "firefly"][i],
                i,
                616 + i,
                True,
                en=en,
                opened="awake",
            )
        if i == 0:
            b.ev(
                n,
                4,
                (30, 26),
                "Ramener le wagon",
                [pg([var(211, 0), var(212, 0), snd(0x225)]), pg([], 730)],
                "reset",
                "gong",
                flag=730,
                solid=True,
                en="Reset cart",
                opened="awake",
            )
        if i == 1:
            turn = int(dark) + 1
            b.ev(
                n,
                4,
                (29 if dark else 11, 26),
                "Roue de l’est" if dark else "Roue de l’ouest",
                [pg([var(214, turn), snd(0x225)]), pg([], 731)],
                "wheel",
                "wheelGold" if dark else "wheelBlue",
                turn,
                731,
                True,
                en="East wheel" if dark else "West wheel",
                opened="awake",
            )
            f = 735 + int(dark)
            b.flags[f] = "Clé du soleil" if dark else "Clé de la pluie"
            b.ev(
                n,
                5,
                (29 if dark else 11, 16),
                b.flags[f],
                [pg([sw(f), snd(0x20B), *on(1471 - f, [sw(731)])]), pg([], f)],
                "waterkey",
                "keyGold" if dark else "keyBlue",
                int(dark),
                f,
                True,
                en="Sun key" if dark else "Rain key",
                opened="awake",
            )
        if i == 2:
            for k, (side, x, y) in enumerate(BEACONS):
                if bool(side) != dark:
                    continue
                f = 740 + k
                b.flags[f] = f"Inclinaison du miroir {k+1}"
                b.ev(
                    n,
                    20 + k,
                    (x, y),
                    "Pivoter la glace",
                    [pg([*on(f, [sw(f, 0)], [sw(f)]), snd(0x225)]), pg([], 732)],
                    "lens",
                    "mirrorbase",
                    k,
                    f,
                    True,
                    en="Turn mirror",
                )
            for k, pt in enumerate(PASSAGES):
                b.ev(
                    n,
                    30 + k,
                    pt,
                    "Puits de lumière",
                    [
                        pg(
                            say(
                                "Le rayon qui entre ici poursuit sa course dans le reflet.",
                                "A beam entering here continues along the opposite shore.",
                            )
                        )
                    ],
                    "raygate",
                    "ritual",
                    k,
                    solid=True,
                    en="Light well",
                )
            if not dark:
                for k, x in enumerate((7, 34)):
                    b.ev(
                        n,
                        12 + k,
                        (x, 23),
                        "Récepteur" if k else "Source",
                        [pg(say(*TRIALS[2][2:]))],
                        "focus",
                        "receiver" if k else "emitter",
                        k,
                        732,
                        True,
                        en="Receiver" if k else "Source",
                    )
        if i == 3:
            b.ev(
                17 * int(dark),
                80,
                (22, 10),
                "Le dernier convoi",
                [
                    pg(
                        say(
                            "Le train a besoin du feu de cuivre. Rapporte d’abord une lanterne à Léon.",
                            "This train needs the copper flame. Bring Léon one lantern first.",
                        )
                    ),
                    pg([transfer(n, (20, 28))], 3),
                    pg([transfer(site(4, dark), (20, 28))], 733),
                ],
                "line",
                "wait",
                flag=733,
                solid=True,
                en="The last train",
                opened="ready",
            )
            b.ev(
                n,
                4,
                (20, 26),
                "Prendre la braise",
                [pg([*say(*TRIALS[3][2:]), var(217, 0), var(216, 3600), snd(0x20B)])],
                "clock",
                "clock",
                solid=True,
                en="Take the ember",
            )
            for k, (side, x, y) in enumerate(SIGNALS):
                if bool(side) != dark:
                    continue
                do = cond(
                    (1, 216, 3, 0),
                    cond((1, 217, 0, k), [inc(217), snd(0x225)], [snd(0x105)]),
                    say(
                        "La braise attend dans la pendule au sud. Tu as une minute pour allumer les trois feux.",
                        "Collect an ember at the southern clock. Light all three signals within a minute.",
                    ),
                )
                b.ev(
                    n,
                    40 + k,
                    (x, y),
                    f"Signal {k+1}",
                    [pg(do)],
                    "signal",
                    "wait",
                    k,
                    solid=True,
                    en=f"Signal {k+1}",
                )
            b.ev(
                n,
                9,
                (20, 6),
                "Entrer en gare",
                [pg(say(*TRIALS[3][2:])), pg([transfer(site(4, dark), (20, 28))], 733)],
                "line",
                "trackNight" if dark else "track",
                flag=733,
                solid=True,
                en="Enter station",
                opened="ready",
            )
        if i == 4:
            b.ev(
                n,
                4,
                (18, 28),
                "Horaires",
                [pg(say(*TRIALS[4][2:]))],
                "tablet",
                "tablet",
                solid=True,
                en="Timetable",
            )
            b.ev(
                n,
                5,
                (22, 28),
                "Rejouer le convoi",
                [pg([transfer(site(3, dark), (20, 28))])],
                "line",
                "clock",
                solid=True,
                en="Run the train again",
            )
            for k in range(8):
                d = 1 + k * 2 + int(dark)
                x = [8, 16, 24, 32][k % 4]
                y = 12 + 9 * (k // 4)
                b.ev(
                    n,
                    20 + k,
                    (x, y),
                    f"Étage {d} · " + b.maps[d]["fr"],
                    [
                        pg(
                            say(
                                "Aucun train. Descends d’abord à cet étage par la mine.",
                                "No service yet. Reach that floor through the mine first.",
                            )
                        ),
                        pg([sw(734), snd(0x225), transfer(d, (19, 26))], 120 + d, s2=733),
                    ],
                    "stop",
                    "wait",
                    d,
                    120 + d,
                    True,
                    en=f"Floor {d} · " + b.maps[d]["en"],
                    opened="platform",
                )
    b.flags[737] = "Braise intacte · trente secondes"
