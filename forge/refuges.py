"""Four two-sided sanctuaries, driven by the player's position and the mirror itself."""

from .art import R, cell
from .world import Place, SOLID, SHALLOWS, ICE, texture, tone

FIRST = 42
REGIONS = [("Refuges de Valbois", "Valbois refuges"), ("Refuges de Valcendre", "Valcendre refuges")]
NAMES = [
    ("Volière des aulnes", "Alder Aviary"),
    ("Phare des marées", "Tide Lighthouse"),
    ("Serre de lierre", "Ivy Glasshouse"),
    ("Observatoire", "Observatory"),
    ("Volière de fer", "Iron Aviary"),
    ("Phare des naufragés", "Wreckers’ Light"),
    ("Serre des ronces", "Briar House"),
    ("Tour de l’éclipse", "Eclipse Tower"),
]
RESIDENTS = [
    (
        "Plume",
        "Oiselière",
        "Bird keeper",
        "Aile de feu",
        "Fiery wing",
        "La dernière mésange a refusé de partir sans moi. Prends cette aile. Charge ton épée en gardant Z enfoncé. Ta vrille porte plus loin.",
        "The last chickadee refused to leave me. Take this wing. Hold Z to charge your sword. Your spin will reach farther.",
    ),
    (
        "Alizé",
        "Gardien du phare",
        "Lightkeeper",
        "Nacre",
        "Shell",
        "J’ai vu ma propre lanterne me faire signe dans la brume. Garde cette nacre. Face au danger, repose ton épée pour renvoyer les tirs avec ton bouclier.",
        "I watched my own light beckon through the fog. Keep this shell. Face incoming shots and lower your sword to reflect them with your shield.",
    ),
    (
        "Sauge",
        "Jardinière",
        "Gardener",
        "Rose de rosée",
        "Dew rose",
        "C’est la seule rose qui a poussé sans soleil. Glisse-la dans ton sac. Chaque cœur ramassé te rendra aussi du mana.",
        "Only this rose could grow without sunshine. Tuck it in your bag. Every heart you pick up will restore some magic too.",
    ),
    (
        "Orion",
        "Astronome",
        "Astronomer",
        "Étoile polaire",
        "North Star",
        "Les étoiles n’ont pas bougé. C’est la tour qui tournait ! Ton étoile arrêtera le premier tir ou le premier sort de zone à chaque nouvel étage.",
        "The stars never moved. The tower did! Your star blocks the first shot or area spell each time you change floors.",
    ),
]
TRIALS = [
    (
        "Une patte sur chaque rive",
        "A paw on each bank",
        "Au nord-ouest de la place de Valcendre, entre dans la volière. Presse D sur une patte. Ton reflet la garde tant que tu restes sur cette rive. Marche sur l’autre patte. Puis réunis les deux lunes.",
        "Enter the aviary northwest of the Valcendre square. Press D on a paw. Your reflection holds it as long as you stay on this side. Step on the other paw. Then pair the two moons.",
    ),
    (
        "L’amer",
        "The beacon",
        "Au nord-est de la place de Valcendre, le phare t’attend. Quitte le soleil par D et marche jusqu’au second soleil sans retraverser. Plus haut, suis les empreintes de part et d’autre des brisants.",
        "Find the lighthouse northeast of the Valcendre square. Leave a sun with D and walk to the other sun without crossing back. Higher up, follow the pawprints on opposite shores.",
    ),
    (
        "Un jardin pour deux",
        "A garden for two",
        "Au sud-ouest de Valcendre, les deux lunes de la serre ouvrent le premier pont. Plus au nord, réunis les deux soleils puis les deux pattes, dans l’ordre de ton choix. Chaque paire reste allumée.",
        "In southwest Valcendre, the two greenhouse moons open the first bridge. Pair both suns and both paws farther north, in either order. Each completed pair stays lit.",
    ),
    (
        "La course des astres",
        "The celestial dance",
        "Au sud-est de Valcendre, associe les lunes puis les soleils avec le miroir. Après le premier pont, retrouve la patte et le soleil. S permet de comparer les deux chemins avant de traverser.",
        "In southeast Valcendre, pair the moons and suns with the mirror. Beyond the first bridge, find the paw and sun again. Use S to compare both routes before crossing.",
    ),
]
EMBLEMS = [("Patte", "Paw"), ("Patte", "Paw"), ("Lune", "Moon"), ("Soleil", "Sun")]
# Each pair has one day plate and one night plate. The player may begin on either.
# (terrace, emblem, day, night) -- a paw changes from gold to blue in the dark.
PAIRS = [
    [(0, 0, (15, 26), (25, 26)), (1, 2, (10, 16), (29, 15))],
    [(0, 3, (31, 27), (9, 25)), (1, 0, (7, 14), (33, 17))],
    [(0, 2, (8, 28), (29, 26)), (1, 0, (9, 14), (32, 17)), (1, 3, (32, 14), (9, 17))],
    [
        (0, 2, (31, 24), (8, 29)),
        (0, 3, (8, 24), (31, 29)),
        (1, 0, (15, 17), (26, 14)),
        (1, 3, (26, 17), (15, 14)),
    ],
]
CROSSINGS = [(20, 28), (10, 30), (29, 11), (20, 20)]
ENTRIES = [(7, 18), (33, 18), (13, 28), (27, 28)]
FRIENDS = [(9, 18), (31, 18), (15, 28), (25, 28)]


def site(i, dark):
    return FIRST + 4 * int(dark) + i


def sprites(art):
    for j, (name, *_) in enumerate(RESIDENTS):
        atlas = "veilleursdujour"
        art.actor(f"local{16+j}", name, [(atlas, j + off, 1) for off in (0, 4, 4, 0)], 32 + j, 36, 36)
        cell(art.sprite(atlas, j, 132, 142), 144, 144).save(art.db / f"portraits/{16+j}.png")
        cell(art.sprite(atlas, j + 8, 78, 78), 80, 80, 1).save(art.db / f"items/charm{j}.png")
        cell(art.sprite("sanctuaires", 8 + j, 29, 29), 48, 48, 15).save(art.db / f"world/sole{j}.png")
        for k in (j, j + 4):
            cell(art.sprite("sanctuaires", k, 46, 46), 48, 48).save(art.db / f"world/haven{k}.png")
            cell(art.sprite("sanctuaires", k, 132, 124), 144, 128).save(art.db / f"world/house{k}.png")
    # A small, recognizable silhouette of our own hero marks the occupied plate.
    hero = art.sprite("chaton", 0, 31, 27)
    silhouette = tone(hero, (33, 91, 137), (145, 254, 246), 218, 5)
    silhouette.putalpha(hero.getchannel("A"))
    cell(silhouette, 32, 32, 2).save(art.db / "world/double.png")


def catalog(b, d, m):
    i = (d - FIRST) % 4
    shadow = int(d >= FIRST + 4)
    fr, en = NAMES[d - FIRST]
    b.maps.append(
        dict(
            index=d,
            fr=fr,
            en=en,
            zoneFr=REGIONS[shadow][0],
            zoneEn=REGIONS[shadow][1],
            width=m.w,
            height=m.h,
            zone=i + 1,
            lights=m.lights,
            objects=[],
            spawns=[],
            grid=[],
            bend=0,
            brake=0,
            boss=-1,
            bridges=list(CROSSINGS[i]),
        )
    )


def garden(art, i, dark, seed):
    m = Place(art, 0, seed + 8197 + 311 * i + 2777 * dark)
    m.d = site(i, dark)
    m.zone = i
    m.name = NAMES[m.d - FIRST][0]
    m.folder = 13 if dark else 12
    m.music = ([24, 26, 27, 28] if dark else [2, 17, 20, 1])[i]
    rnd = m.rng
    # Two separate broken causeways remain solid water in WorldBook.
    # The mod opens only complete pairs, after testing the counterpart underfoot.
    m.block(0, 0, 41, 4)
    m.block(0, 32, 41, 3)
    m.block(0, 0, 3, 35)
    m.block(38, 0, 3, 35)
    m.rect(3, 4, 35, 6, "g")
    m.rect(9, 6, 23, 3, "p")
    m.rect(17, 24, 7, 8, "p")
    for y in (15, 25):
        m.rect(5, y - 1, 31, 4, "p")
    for x, y in zip(CROSSINGS[i], (20, 10)):
        m.rect(x - 1, y - 5, 3, 11, "p")
    # Raised islands, quays, vines and ice change route between the two versions.
    banks = [
        [(6, 23, 5, 2), (29, 28, 5, 2), (16, 12, 4, 5), (23, 16, 3, 4)],
        [(13, 22, 4, 6), (24, 25, 4, 6), (15, 15, 5, 5), (22, 12, 4, 5)],
        [(12, 25, 4, 6), (24, 22, 3, 6), (14, 12, 3, 5), (24, 15, 3, 5)],
        [(13, 22, 3, 6), (24, 25, 4, 7), (10, 15, 3, 5), (28, 12, 3, 5), (18, 14, 5, 3)],
    ][i]
    for x, y, w, h in banks:
        if dark:
            x = 41 - x - w
        m.rect(x, y, w, h, "r", SOLID)
    for x in range(3, 38):
        if i in (1, 3):
            for y in [28, 13] if dark else [24, 18]:
                if not m.types[y, x]:
                    m.rect(x, y, 1, 1, "s", ICE if i == 3 else SHALLOWS)
    for row, kind, light, night in PAIRS[i]:
        for x, y in (light, night):
            m.rect(x - 1, y - 1, 3, 3, "p")
    m.rect(0, 20, 41, 2, "r", SOLID)
    m.rect(0, 10, 41, 2, "r", SOLID)
    for x, y in zip(CROSSINGS[i], (20, 10)):
        # Keep the two ends clear. The central crossing alone spans the full width.
        for yy in [y - 1, y + 2]:
            m.rect(x - 1, yy, 3, 1, "p")
    greens = [
        ((27, 75, 34), (154, 203, 71)),
        ((35, 111, 98), (222, 218, 119)),
        ((22, 67, 64), (82, 176, 106)),
        ((30, 50, 83), (142, 143, 206)),
    ]
    stones = [
        ((109, 63, 44), (255, 191, 109)),
        ((118, 86, 64), (245, 213, 137)),
        ((75, 100, 64), (237, 215, 135)),
        ((53, 64, 101), (187, 168, 236)),
    ]
    gloom = [
        ((32, 22, 41), (106, 62, 111)),
        ((25, 48, 61), (94, 107, 132)),
        ((38, 38, 51), (98, 113, 107)),
        ((22, 13, 46), (116, 82, 152)),
    ]
    slate = [
        ((49, 30, 57), (139, 90, 115)),
        ((38, 54, 85), (114, 146, 157)),
        ((39, 51, 46), (136, 135, 104)),
        ((44, 23, 72), (150, 93, 169)),
    ]
    m.ground = texture(
        tone(art.full("meadow").resize((175, 139), R), *(gloom if dark else greens)[i], 170, 21), m.size
    )
    m.blend(
        tone(art.full("fieldstone").resize((122, 106), R), *(slate if dark else stones)[i], 176, 9),
        "p",
        4,
        "#2e2942" if dark else "#77523e",
    )
    current = m.water([0, 1, 0, 2][i])
    m.blend(tone(current, (23, 14, 44), (122, 48 + 18 * i, 131), 145) if dark else current, "r", 2, "#171629")
    m.blend(tone(m.water(1), (53, 111, 136), (154, 200, 243), 159), "s", 2)
    m.banks(dark)
    for _ in range(129):
        x, y = rnd.randint(3, 37), rnd.randint(4, 31)
        if m.climate[y, x] != "g":
            continue
        if not dark:
            m.stamp("wildflower", rnd.randrange(8), x, y, 1.6, 1.3, False)
        elif rnd.random() < 0.3:
            m.stamp("mineGear", 7, x, y, 0.85, 0.74, False)
    for x in range(0, 42, 3):
        for y in [3.4, 36.6]:
            if 15 < x < 25 and y < 5:
                continue
            m.stamp(
                "valcendre" if dark else ("lisiere" if i == 0 else "orchard"),
                2 if dark else (1 if i == 0 else rnd.randrange(4)),
                x,
                y,
                4.5,
                5.4,
                True,
                0,
                124,
                x > 20,
            )
    for y in [7, 14, 19, 25, 30]:
        for x in [1, 39]:
            m.stamp(
                "valcendre" if dark else "orchard",
                2 if dark else rnd.randrange(4),
                x,
                y,
                4,
                5,
                True,
                0,
                114,
                x > 20,
            )
    for j, (x, y) in enumerate(zip(CROSSINGS[i], (20, 10))):
        for a in (x - 2, x + 2):
            for b in (y - 1, y + 2):
                m.stamp("valcendre" if dark else "grove", 5 if dark else 4, a, b, 1.2, 2.2, True, 0, 138)
                m.light(a, b - 1, 36, 1 if dark else 0)
        base = m.ground
        m.ground = base.copy()
        m.bridge(x - 1, y - 1, 3, 4)
        m.ground.crop(((x - 1) * 16, (y - 1) * 16, (x + 2) * 16, (y + 3) * 16)).save(
            art.db / f"world/span{m.d}-{j}.png"
        )
        m.ground = base
    # Draw the building at runtime, in front of a permanent blocked foundation.
    m.block(17, 3, 7, 4)
    m.light(20, 6, 89, 1 if dark else 0)
    for x in (6, 34):
        m.stamp("lisiere", 11 if dark else 10, x, 7, 3.4, 4.1, True, 1, 165, x > 20)
        m.light(x, 7, 53, 2 if dark else 0)
    return m


def register(b):
    from .story import pg, op, sw, snd, on, transfer, var, inc

    for i, (name, role, job, gift, engift, thanks, english) in enumerate(RESIDENTS):
        prize = 690 + i
        b.flags[prize] = f"{name} · {gift}"
        district = i * 4 + 1
        fr, en = NAMES[i]

        def speak(f, e):
            return b.line(16 + i, f, e)

        def note(f, e):
            return b.line(-1, f, e)

        locked = note(
            f"Une empreinte est gravée dans la pierre. Rapporte la lanterne de l’étage {4*i+4} à Léon.",
            f"A pawprint in the stone. Return the floor {4*i+4} lantern to Léon.",
        )
        # The front door lives in Valcendre. After a rescue the house comes to life there too.
        b.ev(
            17,
            70 + i,
            ENTRIES[i],
            fr,
            [pg(locked), pg([transfer(site(i, 1), (20, 28))], 3 + 2 * i)],
            "refuge",
            f"haven{i+4}",
            i,
            prize,
            True,
            en=en,
            opened=f"haven{i}",
        )
        offer = b.ask(
            16 + i,
            f"Mon passage souterrain est ouvert. Veux-tu rejoindre l’étage {district} de la mine ?",
            f"My tunnel is open. Travel to floor {district} of the mine?",
            on(
                district + 120,
                [transfer(district, (19, 26))],
                note(
                    "Découvre le palier avant de prendre le tunnel.",
                    "Visit the landing before using this tunnel.",
                ),
            ),
        )
        # Invisible characters have no collision or interaction until their return.
        empty = dict(Trigger="Action", Priority="Below", Through=True, Commands=[])
        b.ev(
            17,
            74 + i,
            FRIENDS[i],
            name,
            [empty, pg(offer, prize)],
            "npc",
            f"local{16+i}",
            16 + i,
            prize,
            False,
        )
        for k in (0, 1):
            home = site(i, k)
            visit = 660 + i + k * 4
            b.flags[visit] = "Visite · " + NAMES[i + 4 * k][0]
            intro = note(
                "Sur une dalle, appuie sur D. Ton reflet y reste ! Marche sur le même symbole de l’autre côté. Pour recommencer, retraverse le miroir.",
                "Press D on a tile to leave your reflection there! Step on the matching symbol in the other world. Cross again to start over.",
            )
            arrival = [var(18, home)]
            if k:
                arrival += on(visit, [], intro)
            b.ev(home, 90, (0, 0), "Arrivée", [pg(arrival + [sw(visit)], trigger="Enter")])
            b.ev(
                home,
                1,
                (20, 30),
                "Valcendre",
                [pg([transfer(17, (20, 23))])],
                "road",
                "road",
                solid=True,
                en="Valcendre",
            )
            for j, (band, sym, day, night) in enumerate(PAIRS[i]):
                flag = 700 + 4 * i + j
                tile = k if sym == 0 else sym
                b.flags[flag] = f"{fr} · Paire {j+1}"
                start = EMBLEMS[tile]
                b.ev(
                    home,
                    50 + j,
                    night if k else day,
                    start[0],
                    [dict(Trigger="Action", Priority="Below", Through=True, Commands=[])],
                    "pad",
                    f"sole{tile}",
                    tile,
                    flag,
                    False,
                    en=start[1],
                )
            gate = 680 + 2 * i
            b.flags[gate] = fr + " · Pont sud"
            b.flags[gate + 1] = fr + " · Pont nord"
            # On one side a building has a missing resident. The other side holds the kitten.
            if k == i % 2:
                commands = [sw(prize), inc(14), op("fullheal"), snd(0x20B)]
                commands += speak(thanks, english)
                commands += speak(
                    f"{gift} ! Tu obtiens aussi un point de talent. Retrouve-moi à Valcendre, devant ma porte. Je connais un passage pour l’étage {district}.",
                    f"{engift}! You also gain one skill point. Meet me at my door in Valcendre. I know a shortcut to floor {district}.",
                )
                commands += [transfer(17, (20, 23))]
                voice = speak("Les deux ponts doivent être en place.", "Raise both bridges first.")
                b.ev(
                    home,
                    9,
                    (20, 7),
                    name,
                    [pg(voice), pg(on(gate, commands, voice), gate + 1), pg([transfer(17, (20, 23))], prize)],
                    "npc",
                    f"local{16+i}",
                    16 + i,
                    prize,
                    True,
                )
            else:
                b.ev(
                    home,
                    9,
                    (20, 7),
                    fr,
                    [
                        pg(
                            note(
                                f"La porte ne cède pas. D pour trouver {name} de l’autre côté.",
                                f"The door is stuck. Press D to find {name} in the other world.",
                            )
                        ),
                        pg([transfer(17, (20, 23))], prize),
                    ],
                    "threshold",
                    "road",
                    i,
                    prize,
                    True,
                    en=en,
                )
