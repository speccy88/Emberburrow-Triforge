"""The two halves of the campaign. Every trial has a persistent, editor-named result."""

from . import reflection as realm

# Step syntax: realm, tile X/Y, device, required action (-1 interact, 0 sword,
# 6 bow, 7 staff, 10 ice). Each relay can be seen before it is powered.
RITES = {
    1: [(1, 19, 15, "ritual", -1)],
    2: [(1, 31, 16, "knell", -1)],
    3: [(1, 7, 16, "knell", -1), (1, 31, 16, "knell", -1), (1, 19, 7, "knell", -1)],
    5: [(1, 7, 16, "valve", -1), (0, 19, 16, "valve", -1)],
    6: [(1, 19, 13, "target", 6)],
    7: [(0, 7, 16, "target", 6), (1, 7, 7, "valve", -1), (0, 21, 7, "target", 6)],
    9: [(1, 31, 16, "prism", 7), (0, 19, 16, "prism", 7)],
    10: [
        (1, 17, 16, "knell", 0),
        (0, 18, 16, "knell", 0),
        (1, 19, 16, "knell", 0),
        (0, 20, 16, "knell", 0),
        (1, 21, 16, "knell", 0),
    ],
    11: [(1, 7, 16, "prism", 7), (0, 19, 15, "target", 6), (1, 31, 7, "prism", 7)],
    13: [(1, 31, 16, "knell", -1), (0, 21, 7, "knell", -1), (1, 7, 16, "knell", -1)],
    14: [(1, 7, 7, "prism", 7), (1, 31, 7, "target", 6), (0, 21, 7, "ritual", -1)],
    15: [(1, 7, 16, "brazier", 7), (1, 31, 16, "brazier", 7), (0, 19, 16, "knell", 0)],
    16: [(1, 19, 15, "brazier", 10)],
}
# The clue is available in full via J. Short prompts on the map guide the player to the correct stratum.
TRIALS = [
    (
        "Le grelot fêlé",
        "The cracked bell",
        "Léon te confie le miroir. Sur la place, appuie sur D. Approche de Miette à Valcendre et parle-lui. Reviens par le miroir et traverse le pont de Valbois.",
        "Léon gives you the mirror. Press D in the square, then talk to Miette in Valcendre. Step back through the mirror and cross the bridge in Valbois.",
    ),
    (
        "Les deux rives",
        "The two banks",
        "Franchis le pont de bois à Valbois. Passe dans la crypte, près du centre. Touche la pierre rouge avec X puis repasse dans la mine.",
        "Cross the wooden bridge in Valbois. Enter the crypt near the middle. Use X on the red stone, then step back into the mine.",
    ),
    (
        "Le contrepoids",
        "Counterweight",
        "Le frein à l’ouest dans la mine libère la cloche à l’est dans le cloître. Fais-la sonner. Le Fracasseur est resté dans la lumière.",
        "The western brake in the mine frees the eastern bell in the cloister. Ring it. The Crusher stayed behind in the light.",
    ),
    (
        "Les matines",
        "Matins",
        "À Valcendre, trois cloches répondent à X. D’abord le couchant, puis le levant. Le dernier son vient du nord, au-delà du gouffre. Une fausse note efface les autres.",
        "Ring three bells with X in Valcendre. Start at sunset, then sunrise. The final chime comes from the north beyond the chasm. A wrong note resets the peal.",
    ),
    (
        "Le chien de garde",
        "Watchdog",
        "Le Gardien du treuil tient un limier à la chaîne. Terrasse le gardien, puis passe de l’autre côté pour affronter Mâchefer. Sa charge laisse une ouverture.",
        "The Winch Keeper has a hound on a chain. Defeat the keeper, then cross over and face Clinker. He is vulnerable after each charge.",
    ),
    (
        "Les vases communicants",
        "Linked cisterns",
        "À Valcendre, la vanne ouest envoie l’eau vers la mine. Ouvre ensuite la vanne centrale de la mine. Cherche le frein du treuil à l’est.",
        "The west valve in Valcendre sends water into the mine. Open the central valve in the mine next. Look for the winch brake to the east.",
    ),
    (
        "La flèche du passeur",
        "Ferryman’s arrow",
        "Rejoins le centre par la mine. Dans la nef, vise la cible isolée sur l’eau depuis le sud. Choisis l’arc dans le sac et tire avec A. Le carquois se remplit au pied du tapis.",
        "Reach the middle through the mine. Shoot north across the water from the nave. Equip the bow in the bag and shoot with A. Refill at the foot of the carpet.",
    ),
    (
        "À contre-courant",
        "Upstream",
        "Vise la cible à l’ouest de la mine. Traverse le gouffre par le bras ouest de la crypte, actionne la vanne puis tire sur la cible au nord de la mine.",
        "Shoot the west target in the mine. Cross the gap in the west aisle of the crypt, turn the valve, then shoot the north target in the mine.",
    ),
    (
        "Le baptistère noyé",
        "Drowned font",
        "Repousse la Reine des spores. Cherche Sœur Ondine dans le baptistère de Valcendre. Ses encensoirs tracent des cercles au sol. Sors-en avant qu’ils se referment.",
        "Defeat the Spore Queen. Seek Sister Undine in the baptistery in Valcendre. Her censers trace circles on the floor. Get out before they close.",
    ),
    (
        "Les miroirs jumeaux",
        "Twin mirrors",
        "Le bâton de la Source envoie une orbe. Vise le prisme à l’est dans la chapelle, puis celui au centre de la mine. Pour revenir au sud, traverse du côté éclairé.",
        "Fire a spring orb with the staff at the eastern prism in the chapel, then at the center one in the mine. Take the sunlit path to return south.",
    ),
    (
        "Le carillon errant",
        "Wandering chime",
        "Au milieu de la nef, une cloche roule vers l’est à chaque coup d’épée. Elle change de rive à chaque choc. Suis-la dans le miroir et frappe cinq fois en tout.",
        "In the middle of the nave, a bell rolls east with each sword hit. It switches worlds on every blow. Follow it through the mirror. Strike it five times in all.",
    ),
    (
        "La lumière brisée",
        "Broken light",
        "Bâton sur le prisme ouest de la crypte, arc sur la cible du centre de la mine. Traverse le transept à l’est. Une orbe dans le prisme nord-est terminera le circuit.",
        "Staff at the west prism in the crypt, bow at the middle target in the mine. Cross the east transept. A final orb in the northeast prism completes the circuit.",
    ),
    (
        "L’armure vide",
        "The hollow suit",
        "Le Colosse retient le Chevalier sans nom de l’autre côté. Une fois libéré, il se protège de face. Contourne son bouclier ou frappe en fin de charge.",
        "The Colossus holds the Nameless Knight on the far side. Once freed, the knight blocks frontal attacks. Get behind the shield or attack after a charge.",
    ),
    (
        "Les vêpres",
        "Vespers",
        "Le soir on inverse les matines. Commence dans les cendres, là où le soleil se lève. La cloche du milieu sonne au nord dans la lumière. Reviens finir au couchant.",
        "Reverse the morning peal at dusk. Begin in ash, where the sun rises. The middle bell rings in the north in daylight. Come back and finish at sunset.",
    ),
    (
        "Les deux pupilles",
        "The two pupils",
        "Dans le four des reliques, franchis le gouffre central. Fais briller le prisme nord-ouest au bâton et perce la cible nord-est à l’arc. Touche la gemme dans la mine.",
        "Cross the chasm in the middle of the kiln. Light the northwest prism with your staff, then shoot the northeast target with your bow. Touch the gem in the mine.",
    ),
    (
        "La trempe",
        "Quenching",
        "Arrose les deux brasiers de la Veillée avec le bâton, d’ouest en est. Dans la mine, frappe la cloche au centre à l’épée. L’Arpenteur possède l’éclat de givre.",
        "Douse the two Vigil braziers with your staff, west to east. Hit the central bell in the mine with your sword. The Surveyor has the frost shard.",
    ),
    (
        "Le dernier veilleur",
        "Last vigil",
        "Bats le dragon. Dans la salle du trône, éteins le brasier central avec l’éclat de givre. Le Roi des suies se réveillera. Rapporte la flamme de la mine à Léon.",
        "Slay the dragon. In the throne room, put out the central brazier with the frost shard. The Soot King will wake. Bring the last flame from the mine to Léon.",
    ),
]
DEVICES = {
    "ritual": ("Pierre de veille", "Vigil stone"),
    "knell": ("Cloche", "Bell"),
    "valve": ("Vanne de dérivation", "Bypass valve"),
    "target": ("Cible de tir", "Archery target"),
    "prism": ("Prisme de source", "Spring prism"),
    "brazier": ("Brasier", "Brazier"),
}
NEEDS = {2: 42, 16: 36}


def seal(d):
    return 240 + d if d % 4 == 0 else 280 + d


def shadow_guard(d):
    return 280 + d if d == 16 else 20 + d


def steps(d):
    rows = RITES.get(d, [])
    for j, (night, x, y, sprite, action) in enumerate(rows):
        yield dict(
            index=j,
            depth=d,
            shadow=bool(night),
            eventId=(17 * night + d) * 100 + 50 + j,
            x=x,
            y=y,
            sprite=sprite,
            action=action,
            requires=NEEDS.get(d, 0) if j == 0 else 400 + d * 10 + j - 1,
            flag=280 + d if j == len(rows) - 1 else 400 + d * 10 + j,
            fr=DEVICES[sprite][0],
            en=DEVICES[sprite][1],
        )


MEMORIES = [
    ("Marin", "Le premier descendait toujours en sifflant.", "The first always went down whistling."),
    ("Maude", "Elle coupait la croûte du pain pour Miette.", "She cut the crusts off Miette’s bread."),
    (
        "Berthe",
        "Elle tirait la corde trois fois quand tout allait bien.",
        "She tugged the rope three times for all clear.",
    ),
    ("Callixte", "Son chien l’a attendu sous le treuil.", "His hound waited under the winch."),
    ("Flore", "Elle dessinait des fleurs sur les tuyaux.", "She painted flowers on the pipes."),
    ("Lazare", "Il savait tendre un arc sans faire de bruit.", "He could draw a bow without making a sound."),
    ("Perrine", "Personne ne remontait le courant aussi vite.", "No one swam upstream so fast."),
    (
        "Ondine",
        "Elle a gardé le baptistère ouvert jusqu’à la dernière barque.",
        "She kept the baptistery open until the last boat left.",
    ),
    ("Jules", "Il cherchait de la lumière dans chaque caillou.", "He sought light in every stone."),
    ("Céleste", "Sa chanson faisait rouler les grelots.", "Her song made the bells dance."),
    ("Iris", "Elle changeait le gris en sept couleurs.", "She turned grey into seven colors."),
    (
        "Alban",
        "Le chevalier a laissé son nom pour tenir la porte.",
        "The knight gave up his name to hold the gate.",
    ),
    (
        "Blaise",
        "Il déposait sa lampe au pied du lit de sa fille.",
        "He left his lamp beside his daughter’s bed.",
    ),
    ("Suzanne", "Elle cachait les brindilles sèches dans son tablier.", "She hid dry kindling in her apron."),
    ("Émile", "Il a trempé la lame dans la neige du toit.", "He quenched the blade in snow from the roof."),
    (
        "Miette",
        "On avait écrit mon nom trop tôt. Quelqu’un m’a entendue.",
        "They wrote my name too soon. Someone heard me.",
    ),
]


def add_campaign(b, seed):
    from .story import op, pg, var, inc, sw, on, enough, snd, gold, cond

    b.flags[220] = "Miette · passage du puits"
    b.flags[225] = "Miette · au matin"

    # The ruined square. The abbey's bell is heard at the lift in the other world.
    def talk(who, f, e):
        return b.line(who, f, e)

    meet = talk(
        13,
        "Tu m’entends ? Je m’appelle Miette. J’ai lancé mon grelot dans ton puits. Il rebondit ici, depuis des années.",
        "Can you hear me? My name is Miette. I dropped my bell into your well. It has been bouncing down here for years.",
    )
    meet += talk(
        13,
        "Le treuil est libre. D pour revenir, puis traverse le pont au nord. Dans la mine, franchis le premier pont avant de revenir ici. Cherche les pierres rouges.",
        "The lift is free. Press D to go back, then take the north bridge. In the mine, cross the first bridge before you return here. Look for the red stones.",
    )
    nexttalk = talk(
        13,
        "À chaque flamme, le puits résonne un peu moins. Oswin, à l’ouest, essaie de retrouver les seize noms de notre équipe.",
        "Each flame quiets the well a little. Oswin, to the west, is trying to find all sixteen names of our crew.",
    )
    farewell = talk(
        13,
        "Lio a posé mon grelot de son côté du miroir. Si je le secoue très fort… Va à Valbois, près du puits. Attends-moi là.",
        "Lio has my bell on his side of the mirror. If I shake it very hard… Go to Valbois, by the well. Wait there for me.",
    )
    b.ev(
        17,
        1,
        (20, 19),
        "Miette",
        [
            pg([*meet, sw(220), snd(0x225)]),
            pg(nexttalk, 220),
            pg(
                on(
                    643,
                    [*farewell, sw(225), op("fullheal"), snd(0x20B)],
                    talk(
                        13,
                        "Je reconnais tous ces noms ! Mais mon grelot est retenu dans l’abbaye au nord. Il faut les offrandes du verger, du moulin et du marais.",
                        "I know all these names! But my bell is in the abbey to the north. Bring the offerings from the orchard, mill and marsh.",
                    ),
                ),
                9,
                s2=224,
            ),
            pg(talk(-1, "Un ruban rouge flotte dans la brise.", "A red ribbon floats on the breeze."), 225),
        ],
        "npc",
        "local13",
        13,
        solid=True,
    )
    oswin = []
    for j in range(4):
        b.flags[221 + j] = f"Oswin · registre {j+1}"
        fr, en = [
            (
                "Marin, Maude, Berthe, Callixte… Quatre noms. Ta lampe repousse mieux les ombres. Tu gagnes un cœur.",
                "Marin, Maude, Berthe, Callixte… Four names. Your lamp now keeps the shadows away. You gain a heart.",
            ),
            (
                "Huit noms. Je t’offre mon vieux carquois. Dans les cryptes, une flèche sur trois te revient.",
                "Eight names. Take my old quiver. In the crypts, every third arrow returns to you.",
            ),
            (
                "Douze noms. Alban ! C’était mon frère. Ce sceau accélère le retour de ton mana.",
                "Twelve names. Alban! He was my brother. This seal quickens your mana recovery.",
            ),
            (
                "Le dernier nom est celui de Miette. Rallume les quatre lanternes, puis parle-lui. Il lui reste une chance de revoir le jour.",
                "Miette’s name is last. Relight all four lanterns, then speak to her. She still has a chance to see daylight.",
            ),
        ][j]
        prize = (
            [op("maxhearts", 1), op("fullheal")],
            [inc(13, 24)],
            [op("magic", 128)],
            [inc(14, 2), gold(85)],
        )[j]
        oswin += enough(
            27,
            4 * (j + 1),
            cond((0, 221 + j, 0), [*talk(14, fr, en), *prize, sw(221 + j), snd(0x20B), op("exit")]),
        )
    oswin += on(
        224,
        talk(
            14,
            "Va retrouver Miette une fois les quatre feux rendus à Léon.",
            "Speak to Miette once all four lights are back with Léon.",
        ),
        talk(
            14,
            "Chaque crypte abrite une stèle. Approche-toi et lis le nom avec X. Reviens me voir tous les quatre noms.",
            "Each crypt holds a gravestone. Stand beside it and read the name with X. Visit me for every four names you find.",
        ),
    )
    b.ev(17, 2, (13, 19), "Oswin", [pg(oswin)], "npc", "local14", 14, solid=True)
    b.ev(
        0,
        43,
        (24, 22),
        "Miette",
        [
            dict(Trigger="Action", Through=True, Priority="Below", Commands=[]),
            pg(
                talk(
                    15,
                    "Le soleil chauffe les pavés… et mes coussinets ! Tu n’imagines pas comme j’avais oublié ça. Merci.",
                    "The sun is warming the cobblestones… and my paws! I almost forgot what that felt like. Thank you.",
                )
                + [sw(644)],
                225,
            ),
        ],
        "npc",
        "awakened",
        15,
        225,
        False,
    )
    b.ev(
        17,
        3,
        (25, 20),
        "Puits des disparus",
        [
            pg(
                [
                    op("fullheal"),
                    snd(0x20B),
                    *talk(
                        -1,
                        "Une voix monte du fond. « Mon nom est gravé à chaque palier, mais ma place est là-haut. »",
                        "A voice rises from the depths. “My name is carved below, but I belong above.”",
                    ),
                ]
            )
        ],
        "well",
        en="Well of the lost",
    )
    for j, x in enumerate((15, 17, 23, 25)):
        b.ev(
            17,
            4 + j,
            (x, 25),
            "Veilleuse",
            [
                pg(talk(-1, "Une pierre attend quatre noms.", "A stone awaits four names.")),
                pg([op("fullheal"), snd(0x20B)], 221 + j),
            ],
            "stand",
            f"lamp{j+1}",
            j + 1,
            221 + j,
            en="Votive lamp",
        )
    for d in range(17):
        site = 17 + d
        flag = 320 + d
        b.flags[flag] = "Visite · " + realm.NAMES[d]
        b.ev(site, 90, (0, 0), "Rive de cendre", [pg([var(18, site), sw(flag)], trigger="Enter")])
        if d == 0:
            continue
        b.flags[300 + d] = "Stèle · " + MEMORIES[d - 1][0]
        nom, fr, en = MEMORIES[d - 1]
        pages = talk(-1, nom + "  ·  " + fr, nom + "  ·  " + en)
        b.ev(
            site,
            15,
            realm.STONES[d],
            "Stèle",
            [pg([sw(300 + d), inc(27), snd(0x20B), *pages]), pg(pages, 300 + d)],
            "stone",
            "grave",
            d,
            300 + d,
            True,
            en="Gravestone",
            opened="awake",
        )
        m = b.maps[site]
        if d % 4 == 0:
            b.flags[240 + d] = "Veilleur · " + realm.SPIRITS[d // 4 - 1][0]
            b.flags[260 + d] = "Renfort du veilleur " + str(d)
            m["boss"] = 25 + d // 4
            m["spawns"].append(dict(foe=m["boss"], hp=[20, 36, 53, 84][d // 4 - 1], x=19, y=8, variant=d % 3))
        if d in RITES:
            for step in steps(d):
                sid = site if step["shadow"] else d
                j = step["index"]
                flag = step["flag"]
                b.flags[flag] = f"{TRIALS[d][0]} · {j+1} · {step['fr']}"
                # Weapons use their actual swept arc or projectile. Interactive parts use the native runner.
                act = step["action"]
                if act < 0:
                    reward = [sw(flag), snd(0x225)]
                    if step["requires"]:
                        if d in (3, 13):
                            wrong = [sw(s["flag"], 0) for s in steps(d)] + [
                                snd(0x105),
                                *talk(
                                    -1,
                                    "Fausse note. Recommence la volée.",
                                    "False note. Start the peal again.",
                                ),
                            ]
                        else:
                            wrong = talk(-1, *TRIALS[d][2:])
                        reward = on(step["requires"], reward, wrong)
                    commands = reward
                else:
                    commands = talk(-1, *TRIALS[d][2:])
                pages = [pg(commands), pg([], flag)]
                b.ev(
                    sid,
                    50 + j,
                    (step["x"], step["y"]),
                    step["fr"],
                    pages,
                    "device",
                    step["sprite"],
                    j,
                    flag,
                    d != 10,
                    en=step["en"],
                    opened="awake",
                )
        # A new encounter pool at each stratum keeps the ruined corridors dangerous.
        import random

        rng = random.Random(seed + 7181 * d)
        for j, (x, y) in enumerate([(10, 17), (28, 17), (8, 8), (30, 8), (10, 25), (28, 25)]):
            if j > 2 + (d - 1) // 4:
                break
            if b.places[site].types[y, x] == 1:
                continue
            foe = rng.choice(
                [(32, 3, 33, 7), (34, 6, 8, 33), (33, 10, 32, 15), (11, 34, 14, 32)][(d - 1) // 4]
            )
            m["spawns"].append(dict(foe=foe, x=x, y=y, hp=3 + 2 * ((d - 1) // 4), variant=j % 3))
        if d in (6, 7, 11, 14):
            b.ev(
                site,
                30,
                (21, 26),
                "Râtelier",
                [
                    pg(
                        enough(
                            13,
                            6,
                            talk(
                                -1,
                                "Ton carquois contient déjà six flèches ou plus.",
                                "Your quiver already holds at least six arrows.",
                            ),
                            [var(13, 6), snd(0x20B)],
                        )
                    )
                ],
                "quiver",
                "arrow",
                solid=True,
                en="Arrow rack",
            )
