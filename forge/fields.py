"""Three side routes and a belfry. Two walks through each region, under a shared sky."""

from .world import Place, SOLID, SHALLOWS, ICE, texture, tone
from .art import R
from .reflection import TINTS

FIRST = 34
FIELDS = [
    ("Verger des rubans", "Ribbon Orchard"),
    ("Moulin de l’île", "Island Mill"),
    ("Marais des lucioles", "Firefly Marsh"),
    ("Jardin du matin", "Morning Garden"),
    ("Verger des épines", "Thorn Orchard"),
    ("Moulin des noyés", "Drowned Mill"),
    ("Marais des âmes", "Marsh of Souls"),
    ("Abbaye du dernier glas", "Abbey of the Last Toll"),
]
BEASTS = [
    ("Sonneur des morts", "Death Knell"),
    ("Roi du matin", "Morning King"),
    ("Corbeau pèlerin", "Pilgrim Raven"),
    ("Feu follet", "Lost Wisp"),
    ("Porte-cendres", "Ash Bearer"),
]
CROSS = [12, 27, 20]
OFFER = [(9, 8), (30, 8), (11, 9)]
TREASURES = [
    ("Feuille du souvenir", "Leaf of remembrance"),
    ("Larme du meunier", "Miller’s tear"),
    ("Luciole du sud", "Southern firefly"),
]
REGIONS = [("Terres de Valbois", "Valbois wilds"), ("Marches de Valcendre", "Valcendre marches")]
TRIALS = [
    (
        "Le verger",
        "The orchard",
        "Panneau ouest de la place. Tourne la roue à la lumière. Son reflet abaisse un pont à l’ouest dans les épines. Vise la cible au nord avec l’arc. Entre au pressoir côté soleil.",
        "West sign in the square. Turn the wheel in daylight. It lowers a bridge in the thorn orchard to the west. Shoot the north target with the bow. Enter the press in daylight.",
    ),
    (
        "Le moulin",
        "The mill",
        "Panneau est. Débloque la roue dans le reflet du moulin. Le pont apparaît à l’est dans la lumière. Charge le prisme au bâton. La citerne t’attend au nord, à Valcendre.",
        "East sign. Unjam the wheel in the mill’s reflection. A bridge rises in daylight to the east. Charge the prism with the staff. Reach the northern cistern in Valcendre.",
    ),
    (
        "La dernière luciole",
        "The last firefly",
        "Panneau sud. Éteins le brasier à la lumière avec le givre de l’Arpenteur. Passe au milieu des marais par le reflet. Frappe la cloche à l’épée. Entre dans le fanal au soleil.",
        "South sign. Quench the brazier in daylight with the Surveyor’s frost shard. Cross the middle of the marsh in shadow. Strike the bell with your blade. Enter the beacon in daylight.",
    ),
    (
        "Le dernier glas",
        "The last toll",
        "À l’abbaye, quand le Sonneur s’entoure d’or, traverse. Vise la cible ouest à l’arc, puis le prisme est au bâton, enfin le brasier central au givre. Reviens après chaque tir.",
        "At the abbey, cross when the bell ringer glows gold. Use the bow on the west target, the staff on the east prism, then frost on the central brazier. Cross back after each shot.",
    ),
]
STAGES = [
    [(0, 29, 22, "valve", -1), (1, 25, 8, "target", 6)],
    [(1, 10, 23, "valve", -1), (0, 17, 9, "prism", 7)],
    [(0, 12, 22, "brazier", 10), (1, 29, 8, "knell", 0)],
]


def site(i, mourning):
    return FIRST + i + 4 * int(mourning)


def rites():
    from .twilight import DEVICES

    for i, path in enumerate(STAGES):
        for j, (night, x, y, sprite, action) in enumerate(path):
            yield dict(
                index=j,
                depth=i + 17,
                shadow=bool(night),
                eventId=site(i, night) * 100 + 50 + j,
                x=x,
                y=y,
                sprite=sprite,
                action=action,
                requires=610 + i if j else 0,
                flag=610 + 3 * j + i,
                fr=DEVICES[sprite][0],
                en=DEVICES[sprite][1],
            )

    # Each seal is exposed in the reflection of the arena during that act.
    for i, (x, y, prop, tool) in enumerate(
        ((14, 16, "target", 6), (26, 16, "prism", 7), (20, 19, "brazier", 10))
    ):
        night = i == 1
        yield dict(
            index=i,
            depth=20,
            shadow=night,
            eventId=site(3, night) * 100 + 50 + i,
            x=x,
            y=y,
            sprite=prop,
            action=tool,
            requires=652 + i,
            flag=655 + i,
            fr=DEVICES[prop][0],
            en=DEVICES[prop][1],
        )


def field(art, i, shade, seed):
    m = Place(art, 0, seed + 1803 + 2731 * i + 179 * shade)
    m.d = site(i, shade)
    m.zone = i
    m.name = FIELDS[m.d - FIRST][0]
    m.folder = 11 if shade else 10
    m.music = ([25, 27, 24, 28] if shade else [2, 17, 20, 1])[i]
    rng = m.rng
    m.block(0, 0, m.w, 3)
    m.block(0, 32, m.w, 3)
    m.block(0, 0, 2, 35)
    m.block(39, 0, 2, 35)
    m.rect(18, 5, 5, 27, "p")
    for y in [8, 23]:
        m.rect(3, y - 1, 35, 3, "p")
    m.rect(13, 20, 15, 8, "p")
    m.rect(5, 18, 3, 7, "p")
    m.rect(33, 18, 3, 7, "p")
    if i < 3:
        c = CROSS[i]
        m.rect(c - 2, 7, 5, 17, "p")
        for x in range(2, 39):
            if i == 1 and 30 < x < 36:
                m.rect(x, 17, 1, 1, "s", SHALLOWS)
            if i == 2 and 4 < x < 17:
                m.rect(x, 17, 1, 2, "s", ICE if shade else SHALLOWS)
        m.rect(0, 13, 41, 4, "r", SOLID)
        if i == 1:
            m.rect(19, 3, 4, 4, "r", SOLID)
            m.rect(11, 27, 3, 5, "r", SOLID)
            m.rect(27, 27, 3, 5, "r", SOLID)
        if i == 2:
            for a, b, r in [(3, 4, 6), (31, 4, 5), (2, 26, 5), (33, 26, 6), (13, 28, 3), (25, 28, 3)]:
                m.rect(a, b, r, 3, "r", SOLID)
    else:
        m.rect(11, 7, 19, 18, "p")
        for x in [2, 31]:
            m.rect(x, 9, 8, 13, "r", SOLID)
            m.rect(x + 1, 10, 6, 11, "g")
        for x in [11, 27]:
            m.rect(x, 10, 3, 11, "b")
        # One causeway per aspect. Each bank has a one-shot spring for the duel.
        m.rect(31 if shade else 9, 17, 1, 3, "p")
    meadow = art.full("meadow").resize((180, 172), R)
    stone = art.full("fieldstone").resize((117, 96), R)
    if shade:
        field = TINTS[i]
        path = [
            ((62, 32, 56), (148, 105, 119)),
            ((30, 40, 65), (105, 132, 160)),
            ((50, 36, 73), (129, 106, 152)),
            ((47, 35, 54), (131, 95, 117)),
        ][i]
    else:
        field = [
            ((52, 60, 35), (205, 184, 70)),
            ((20, 60, 40), (133, 192, 100)),
            ((13, 41, 62), (82, 153, 99)),
            ((29, 63, 57), (189, 206, 93)),
        ][i]
        path = [
            ((132, 64, 42), (237, 169, 93)),
            ((103, 80, 51), (217, 180, 124)),
            ((72, 68, 76), (168, 153, 110)),
            ((145, 105, 70), (247, 217, 176)),
        ][i]
    m.ground = texture(tone(meadow, *field, 169, 32), m.size)
    m.blend(tone(stone, *path, 180, 9), "pb", 6, "#4b3241" if shade else "#877144")
    m.blend(tone(m.water(1), (42, 38, 89), (124, 65, 128), 163) if shade else m.water(), "r", 2, "#1b1126")
    m.blend(tone(m.water(2 if shade else 1), (27, 94, 110), (137, 205, 230), 167), "s", 3)
    m.banks(shade)
    for n in range(138):
        x, y = rng.randint(2, 38), rng.randint(3, 31)
        if m.climate[y, x] == "g":
            if not shade:
                m.stamp("wildflower", rng.randrange(8), x + 0.35 - rng.random() * 0.7, y, 1.7, 1.25, False)
            elif rng.randrange(3) == 0:
                m.stamp("mineGear", 7, x, y, 0.85, 0.7, False)

    def tree(x, y, w=4.5, block=False):
        if i == 0 and rng.random() < 0.7:
            s, k = "lisiere", 5 if shade else 1
        elif shade:
            s, k = "valcendre", 2
        else:
            s, k = "orchard", rng.randrange(4)
        m.stamp(s, k, x, y, w, w + 1.3, True, int(block), 158, x > 20)

    for x in range(1, 42, 3):
        tree(x, 2 + rng.random() * 0.8)
        tree(x, 36 + rng.random() * 0.6)
    for y in [6, 10, 20, 24, 31]:
        for x in [0, 40]:
            tree(x, y)
    if i < 3:
        centers = [
            [(8, 6, 1), (20, 6, 1), (32, 6, 1), (8, 28, 1), (32, 28, 1)],
            [(8, 7, 0), (32, 6, 0), (6, 28, 2), (35, 28, 0)],
            [(14, 6, 2), (26, 6, 2), (7, 21, 1), (34, 22, 2)],
        ][i]
        for x, y, n in centers:
            m.stamp("lisiere", n + (4 if shade else 0), x, y, 6.3, 6.6, True, 2, 188)
            m.light(x, y - 0.5, 60, 2 if shade else 0)
        for x, y in [(5, 11), (35, 11), (5, 18), (35, 19), (16, 28), (24, 28)]:
            if abs(x - c) > 2 and m.types[y, x] == 0:
                tree(x, y, 3.7, True)
        for x, y in [(c - 3, 12), (c + 3, 12), (c - 3, 18), (c + 3, 18)]:
            m.stamp("valcendre" if shade else "grove", 5 if shade else 4, x, y, 1.2, 2.25, True, 1, 132)
            m.light(x, y - 1, 40, 1 if shade else 0)
        a, b = OFFER[i]
        m.stamp("lisiere", 11 if shade else 10, a, b, 3.25, 3.5, False, 0, 176)
        m.light(a, b - 0.7, 60, 2 if shade else 0)
        # A five-tile movable deck covers the four rows of open water between its abutments.
        old = m.ground
        m.ground = old.copy()
        m.bridge(c - 2, 12, 5, 6)
        deck = m.ground.crop(((c - 2) * 16, 12 * 16, (c + 3) * 16, 18 * 16))
        deck.save(art.db / f"world/deck{m.d}.png")
        m.ground = old
    else:
        m.stamp("lisiere", 7 if shade else 3, 20, 7, 9, 9, True, 4, 199)
        for x in [8, 32]:
            m.stamp("lisiere", 11 if shade else 10, x, 14, 5.1, 5.1, True, 2, 175)
        m.light(20, 7, 72, 3 if shade else 0)
        for x in (12, 28):
            for y in (9, 15, 21, 26):
                m.stamp("valcendre" if shade else "lisiere", 6 if shade else 9, x, y, 2.3, 3.4, True, 1, 166)
                m.light(x, y, 58, 3 if shade else 0)
    return m


def catalog(b, d, m):
    i = (d - FIRST) % 4
    shadow = d >= 38
    fr, en = FIELDS[d - FIRST]
    b.maps.append(
        dict(
            index=d,
            fr=fr,
            en=en,
            zoneFr=REGIONS[int(shadow)][0],
            zoneEn=REGIONS[int(shadow)][1],
            width=m.w,
            height=m.h,
            zone=i + 1,
            lights=m.lights,
            objects=[],
            spawns=[],
            grid=[],
            bend=0,
            brake=0,
            boss=(30 if shadow else 31) if i == 3 else -1,
            deck=(CROSS[i] if i != 3 else 0),
        )
    )


def roads(b):
    from .story import op, pg, var, sw, on, enough, snd, transfer

    def say(fr, en):
        return b.line(-1, fr, en)

    for n, label in [
        (640, "Sonneur · premier glas"),
        (641, "Sonneur · lumière"),
        (642, "Sonneur · dernière cendre"),
        (643, "Grelot d’argent"),
        (644, "Miette · épilogue"),
        (645, "En route vers le beffroi"),
        (646, "Renfort · abbaye"),
        (647, "Renfort · jardin"),
        (648, "Renfort · dernier glas"),
        (649, "Épilogue vu"),
    ]:
        b.flags[n] = label
    for i in range(3):
        b.flags[610 + i] = "Passerelle · " + FIELDS[i][0]
        b.flags[613 + i] = "Offrande libérée · " + FIELDS[i][0]
        b.flags[616 + i] = TREASURES[i][0]
    for side in (0, 1):
        town = side * 17
        for i, (x, y) in enumerate(((5, 21), (35, 21), (20, 30))):
            j = site(i, side)
            fr, en = FIELDS[j - FIRST]
            b.ev(
                town,
                60 + i,
                (x, y),
                fr,
                [
                    pg(
                        on(
                            220,
                            [transfer(j, (20, 27))],
                            say(
                                "Le chemin est fermé. Léon connaît le secret du miroir.",
                                "Road closed. Ask Léon about the mirror.",
                            ),
                        )
                    )
                ],
                "road",
                "road",
                i,
                solid=True,
                en=en,
            )
        for i in range(4):
            j = site(i, side)
            region = FIELDS[j - FIRST]
            b.flags[630 + j - FIRST] = "Visite · " + region[0]
            b.ev(j, 90, (0, 0), "Arrivée", [pg([var(18, j), sw(630 + j - FIRST)], trigger="Enter")])
            name = "Valcendre" if side else "Valbois"
            b.ev(j, 1, (20, 30), name, [pg([transfer(town, (20, 27))])], "road", "road", solid=True, en=name)
            if i == 3:
                b.flags[650 + side] = "Source · " + region[0]
                b.ev(
                    j,
                    15,
                    (34 if side else 6, 16),
                    "Bénédiction",
                    [pg([sw(650 + side), op("fullheal"), snd(0x20B)]), pg([], 650 + side)],
                    "spring",
                    "heart",
                    flag=650 + side,
                    solid=True,
                    en="Blessing",
                    opened="empty",
                )
                if not side:
                    b.ev(
                        j,
                        4,
                        (16, 20),
                        "Râtelier",
                        [
                            pg(
                                enough(
                                    13,
                                    6,
                                    say("Six flèches suffiront.", "Six arrows should do."),
                                    [var(13, 6), snd(0x20B)],
                                )
                            )
                        ],
                        "quiver",
                        "arrow",
                        solid=True,
                        en="Arrow rack",
                    )
                b.maps[j]["spawns"].append(
                    dict(foe=30 if side else 31, x=20, y=12, hp=63 if side else 75, variant=2)
                )
                if side:
                    reunion = say(
                        "Sous le battant de bronze, un grelot d’argent. Un nom minuscule y est gravé. Miette.",
                        "Beneath the bronze clapper, a tiny silver bell. A name is etched on it. Miette.",
                    )
                    reunion += say(
                        "Le jour peut enfin se lever à Valcendre. Rapporte le grelot à Miette, sur la place en ruines. Oswin aura besoin des seize noms.",
                        "Day can finally break over Valcendre. Return the bell to Miette in the ruined square. Oswin will need all sixteen names.",
                    )
                    b.ev(
                        j,
                        9,
                        (20, 8),
                        "Grelot d’argent",
                        [
                            pg(
                                say(
                                    "Le battant reste prisonnier des ombres.",
                                    "The clapper is bound by shadows.",
                                )
                            ),
                            pg([sw(643), snd(0x20B), op("fullheal"), *reunion], 642),
                            pg([op("fullheal"), snd(0x20B)], 643),
                        ],
                        "gift",
                        "daybell",
                        flag=643,
                        solid=True,
                        en="Silver bell",
                        opened="awake",
                    )
                continue
            # The two side signs let the player do the circuit in either direction, in either world.
            for k, next_region in enumerate(((i + 2) % 3, (i + 1) % 3)):
                target = site(next_region, side)
                fr, en = FIELDS[target - FIRST]
                b.ev(
                    j,
                    k + 2,
                    (4 if k == 0 else 36, 24),
                    fr,
                    [pg([transfer(target, (20, 27))])],
                    "road",
                    "road",
                    solid=True,
                    en=en,
                )
            if not side and i == 0:
                b.ev(
                    j,
                    4,
                    (23, 26),
                    "Râtelier",
                    [
                        pg(
                            enough(
                                13,
                                6,
                                say("Six flèches suffiront.", "Six arrows should do."),
                                [var(13, 6), snd(0x20B)],
                            )
                        )
                    ],
                    "quiver",
                    "arrow",
                    solid=True,
                    en="Arrow rack",
                )
            if side == (i == 1):
                from . import works

                entrance = works.site(i, side)
                fr, en = works.NAMES[entrance - works.FIRST]
                b.ev(
                    j,
                    10,
                    OFFER[i],
                    fr,
                    [pg(say(*TRIALS[i][2:])), pg([transfer(entrance, (20, 28))], 613 + i)],
                    "workshop",
                    ["press", "sluice", "lightbox"][i],
                    i,
                    613 + i,
                    True,
                    en=en,
                )
            d = [4, 8, 15][i]
            b.ev(
                j,
                11,
                (20, 9),
                "Puits · " + str(d),
                [
                    pg(say("Le raccourci attend son offrande.", "Claim the offering to open this shortcut.")),
                    pg(
                        on(
                            120 + d,
                            [transfer(d, (19, 26))],
                            say("Découvre d’abord cet étage.", "Find that landing first."),
                        ),
                        616 + i,
                    ),
                ],
                "road",
                "road",
                solid=True,
                en="Shaft · " + str(d),
            )
            for k, (x, y) in enumerate([(9, 24), (25, 24), (14, 10), (31, 9)]):
                if b.places[j].types[y, x] == 1 or (x, y) == OFFER[i]:
                    continue
                kind = 32 + (k + i) % 3 if side else [0, 3, 4, 2, 9, 6, 11, 10, 7][i * 3 + k % 3]
                b.maps[j]["spawns"].append(dict(foe=kind, x=x, y=y, hp=5 + i * 3 + side, variant=(i + k) % 3))
    for r in rites():
        d = r["eventId"] // 100
        i = r["depth"] - 17
        if i == 3:
            b.flags[r["requires"]] = f"Armure du Sonneur · {r['index']+1}"
            b.flags[r["flag"]] = f"Accord du Sonneur · {r['index']+1}"
        actions = say(*TRIALS[i][2:])
        if r["action"] == -1:
            actions = [
                sw(r["flag"]),
                snd(0x225),
                *say(
                    "De l’autre côté du miroir, un pont vient de se déplier. Cherche les deux lampadaires sur la berge.",
                    "A bridge just unfolded on the other side of the mirror. Look for two lampposts on the bank.",
                ),
            ]
        b.ev(
            d,
            50 + r["index"],
            (r["x"], r["y"]),
            r["fr"],
            [pg(actions), pg([], r["flag"])],
            "device",
            r["sprite"],
            r["index"],
            r["flag"],
            True,
            en=r["en"],
            opened="awake",
        )
    enter = [transfer(41, (20, 27))]
    welcome = say(
        "Derrière cette porte, le Sonneur vole les voix des disparus. Son ombre et son reflet se relaient. Quand tu ne le vois plus, traverse avec D.",
        "The bell ringer steals the voices of the lost. His shadow and reflection take turns. When he vanishes, follow him with D.",
    )
    welcome += say(
        "Quand un cercle d’or le protège, traverse. Brise son sort en tirant sur la pierre qui brille. Son jardin abrite un râtelier et une source à l’ouest.",
        "When a golden ring protects him, cross. Break the spell by shooting the glowing stone. His garden has an arrow rack and a spring to the west.",
    )
    entry = on(645, enter, [*welcome, sw(645), op("fullheal"), *enter])
    for n in [618, 617, 616, 9]:
        entry = on(
            n,
            entry,
            say(
                "L’abbaye s’ouvrira après les quatre feux et trois offrandes. Suis les panneaux du verger, du moulin et du marais.",
                "The abbey needs four flames and three offerings. Follow the signs to the orchard, mill and marsh.",
            ),
        )
    b.ev(
        17,
        9,
        (20, 9),
        "Abbaye du dernier glas",
        [pg(entry)],
        "abbey",
        "daybell",
        solid=True,
        en="Abbey of the Last Toll",
    )
