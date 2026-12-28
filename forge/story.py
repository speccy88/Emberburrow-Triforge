"""Build Triforge events. Branches, transfers and inventory live in the editor's EventBook."""

import random
import textwrap
import unicodedata
from . import twilight as tw, reflection as dark, fields, refuges, works
from .equipment import equipment, SEALS
from .world import BOSSES, LOCKS, BENDS, DOWN, UP, BACK, LAND, ARRIVE, MINE, SCENES, EN
from .lore import NAMES, ROLES, FOES, PRIZES, STORIES, POOLS, LAMPS, LOCALS, BIOMES, AREAS, RELICS


def op(code, *args):
    cmd = dict(Op=code)
    if args:
        cmd["N"] = list(args)
    return cmd


def sw(n, on=1):
    return op("switch", n, n, on)


def var(n, v):
    return op("variable", n, n, 0, 0, v, 0)


def inc(n, v=1):
    return op("variable", n, n, 1 if v >= 0 else 2, 0, abs(v), 0)


def snd(i):
    return op("sound", i)


def gold(n):
    return op("rupees", n)


def item(n):
    return op("ownitem", n, 1)


def transfer(d, pos, face=1):
    return op("transfer", 3, d + 1, *pos, face, 1)


def cond(test, yes, no=None):
    return [op("if", *test), *yes, *([op("else"), *no] if no else []), op("end")]


def on(s, yes, no=None):
    return cond((0, s, 1), yes, no)


def enough(v, k, yes, no=None):
    return cond((1, v, 1, k), yes, no)


def pg(cmds, s=0, trigger="Action", s2=0):
    a = dict(Trigger=trigger, Commands=cmds)
    if s:
        a.update(Switch1=s)
    if s2:
        a.update(Switch2=s2)
    if trigger == "Touch":
        a.update(Through=True, Priority="Below")
    return a


def touch(cmds, s=0, s2=0):
    return pg(cmds, s, "Touch", s2)


def fallback(s):
    raw = (
        unicodedata.normalize("NFKD", s.replace("’", "'").replace("œ", "oe"))
        .encode("ascii", "ignore")
        .decode()
    )
    lines = textwrap.wrap(raw, 22)[:3]
    return "".join(("" if i == 0 else f"[{i+1}]") + line for i, line in enumerate(lines))


class Book:
    def __init__(self, places, seed):
        self.gear = equipment(seed)
        self.places = places
        self.events = []
        self.lines = [dict(speaker=-1, fr="", en="", choice=False)]
        self.common = []
        self.maps = []
        self.items = []
        self.tasks = []
        self.flags = {
            1: "Mission de Léon",
            10: "Rails dégagés · Basile",
            11: "Couronne · Basile",
            12: "Potager · Aline",
            13: "Plans · Raoul",
            14: "Cloche de rappel",
            15: "Sort de Maëlle",
            16: "Blanche · provisions",
            17: "Coffre de Ninon",
            18: "Repos de Lio",
            19: "Victoire lue",
        }
        for i, (fr, en) in enumerate(LAMPS, 1):
            self.flags[i * 2] = fr + " en poche"
            self.flags[i * 2 + 1] = fr + " à Valbois"
        for d, m in enumerate(places):
            if d >= works.FIRST:
                works.catalog(self, d, m)
                continue
            if d >= refuges.FIRST:
                refuges.catalog(self, d, m)
                continue
            if d >= fields.FIRST:
                fields.catalog(self, d, m)
                continue
            if d >= 17:
                depth = d - 17
                z = 0 if depth == 0 else m.zone + 1
                self.maps.append(
                    dict(
                        index=d,
                        fr=dark.NAMES[depth],
                        en=dark.TITLES[depth],
                        zoneFr=dark.ZONES[z],
                        zoneEn=dark.REGIONS[z],
                        width=m.w,
                        height=m.h,
                        zone=z,
                        lights=m.lights,
                        objects=[],
                        spawns=[],
                        grid=[],
                        bend=0,
                        brake=0,
                        boss=-1,
                    )
                )
                continue
            z = 0 if d == 0 else m.zone + 1
            self.maps.append(
                dict(
                    index=d,
                    fr=SCENES[d],
                    en=EN[d],
                    zoneFr=BIOMES[z],
                    zoneEn=AREAS[z],
                    width=m.w,
                    height=m.h,
                    zone=z,
                    lights=m.lights,
                    objects=[],
                    spawns=[],
                    grid=[],
                    bend=BENDS.get(d, 0),
                    brake=(1 + LOCKS[d] if d in LOCKS else 0),
                    boss=BOSSES.get(d, -1),
                )
            )
            if d:
                for base, tag in [
                    (20, "Gardien"),
                    (40, "Frein"),
                    (60, "Coffre"),
                    (80, "Relique"),
                    (100, "Remise"),
                    (120, "Palier"),
                    (140, "Filon"),
                    (160, "Récompense"),
                    (180, "Carnet"),
                    (200, "Renfort"),
                ]:
                    self.flags[base + d] = f"{tag} · {d} · {SCENES[d]}"
        self.inventory()
        self.town()
        for d in range(1, 17):
            self.mine(d, seed)
        tw.add_campaign(self, seed)
        fields.roads(self)
        refuges.register(self)
        works.register(self)
        self.journal()
        for m, entry in zip(places, self.maps):
            entry["ripples"] = [
                y * m.w + x
                for y in range(1, m.h - 1)
                for x in range(1, m.w - 1)
                if m.climate[y, x] in "~rw" and m.types[y, x] == 1 and (x * 11 + y * 7) % 3 != 1
            ]
            entry["grid"] = ["".join(format(int(n), "X") for n in row) for row in m.types]

    def write(self):
        vars = [
            "Lanternes",
            "Réplique",
            "Réponse",
            "Palier le plus bas",
            "Minerai",
            "Potions de vie",
            "Potions de mana",
            "Créatures repoussées",
            "Lame forgée",
            "Rang",
            "Expérience",
            "Dépôt",
            "Flèches",
            "Points de talent",
            "Style de combat",
            "Langue",
            "Récits lus",
            "Étage actuel",
            "Chevalier",
            "Projectile",
            "Éclaireuse",
            "Arcaniste",
        ]
        vars.extend([f"Accord · {fr}" for _, _, _, _, fr, _ in SEALS])
        vars.extend(
            ["Noms du registre", "Tirs du carquois", "Traversées", "Rive", "Étage des groupes de combat"]
        )
        found = {"drop": "Trouvaille", "shop": "Boutique", "chest": "Coffre", "echo": "Écho"}
        vars.extend([f"{found[g['origin']]} · {g['fr']}" for g in self.gear])
        vars.extend([""] * (99 - len(vars)))
        vars.extend(["Santé · " + m["fr"] for m in self.maps[:50]])
        vars.extend([""] * (149 - len(vars)))
        vars.extend(["Ennemis repoussés · " + m["fr"] for m in self.maps[:50]])
        assert len(vars) == 199
        vars.extend(["Empreinte · Paire", "Empreinte · Rive", "Étoile · Palier protégé"])
        vars.extend([""] * (210 - len(vars)))
        vars.extend(
            [
                "Wagon · abscisse",
                "Wagon · rangée",
                "Réserve",
                "Vannes · pont actif",
                "Réserve",
                "Convoi · braise",
                "Convoi · signaux",
                "Convoi · meilleur temps",
            ]
        )
        eventbook = dict(
            Version=1,
            Switches=[self.flags.get(i, "") for i in range(1, max(self.flags) + 1)],
            Variables=vars,
            Events=sorted(self.events, key=lambda e: e["Id"]),
            Common=self.common,
            NextEventId=max(e["Id"] for e in self.events) + 1,
            NextCommonId=1 + max(c["Id"] for c in self.common),
        )
        people = [dict(name=n, fr=r[0], en=r[1]) for n, r in zip(NAMES, ROLES)]
        people.extend(
            [
                dict(name="Miette", fr="Voix du puits", en="Voice in the well"),
                dict(name="Oswin", fr="Scribe des disparus", en="Scribe of the lost"),
            ]
        )
        people.append(dict(name="Miette", fr="Amie de Lio", en="Lio’s friend"))
        people.extend(dict(name=name, fr=role, en=role_en) for name, role, role_en, *_ in refuges.RESIDENTS)
        foes = [dict(fr=f, en=e) for f, e, _ in FOES] + [
            dict(fr=f, en=e) for f, e in dark.SPIRITS + fields.BEASTS
        ]
        prizes = [dict(index=d, fr=p[0], en=p[1]) for d, p in PRIZES.items()]
        echoes = [
            dict(index=i, depth=d, x=x, y=y, kind=k, fr=f, en=e) for i, (d, x, y, k, f, e) in enumerate(SEALS)
        ]
        rites = [stage for d in tw.RITES for stage in tw.steps(d)] + list(fields.rites())
        trials = [
            dict(index=i, fr=f, en=e, hintFr=h, hintEn=a)
            for i, (f, e, h, a) in enumerate(tw.TRIALS + fields.TRIALS + refuges.TRIALS + works.TRIALS)
        ]
        souls = [dict(index=i, name=n, fr=f, en=e) for i, (n, f, e) in enumerate(tw.MEMORIES, 1)]
        meta = dict(
            version=4,
            rail=works.RAIL,
            rites=rites,
            trials=trials,
            souls=souls,
            gear=self.gear,
            echoes=echoes,
            people=people,
            foes=foes,
            prizes=prizes,
            notes=[dict(fr=fr, en=en) for fr, en in STORIES],
            areas=self.maps,
            lines=self.lines,
            items=self.items,
            tasks=self.tasks,
        )
        dbitems = [
            dict(id=i["id"], name=i["fr"], does="common", icon=i["icon"], common=i["id"], magic=0)
            for i in self.items
        ]
        return eventbook, meta, dbitems

    def line(self, i, fr, en, choice=False):
        j = len(self.lines)
        self.lines.append(dict(speaker=i, fr=fr, en=en, choice=choice, fallback=fallback(fr)))
        # A localized panel in the mod waits for A. Plain text still works in an unmodded preview.
        a = [var(2, j), dict(Op="text", T=fallback(fr))]
        if choice:
            a.append(op("waitkey", 3, 0))
        return a + [var(2, 0)]

    def ask(self, i, fr, en, yes, no=None):
        return self.line(i, fr, en, True) + cond((1, 3, 0, 5), yes, no)

    def ev(
        self,
        d,
        k,
        pos,
        name,
        pages,
        kind="",
        sprite="",
        index=0,
        flag=0,
        solid=False,
        fr="",
        en="",
        opened="",
    ):
        eid = d * 100 + k
        x, y = pos
        m = self.places[d]
        self.events.append(dict(Id=eid, Map=f"map:{d+1:X}", X=x, Y=y, Name=name, Pages=pages))
        if solid:
            assert m.types[y, x] != 1, (d, k, x, y, name)
            m.block(x, y)
        if kind:
            self.maps[d]["objects"].append(
                dict(
                    eventId=eid,
                    kind=kind,
                    sprite=sprite,
                    index=index,
                    flag=flag,
                    solid=solid,
                    x=x,
                    y=y,
                    fr=fr or name,
                    en=en or fr or name,
                    opened=opened,
                )
            )

    def inventory(self):
        def add(n, fr, en, icon, desc, about, cmds):
            self.items.append(dict(id=n, fr=fr, en=en, icon=f"items/{icon}.png", desc=desc, about=about))
            self.common.append(dict(Id=n, Name=fr, Trigger="Call", Commands=cmds))

        for n, (fr, en) in enumerate(LAMPS, 1):
            actions = [
                [op("hearts", 8), snd(0x20B)],
                [op("hearts", 16), snd(0x20B)],
                [op("hearts", 24), snd(0x20B)],
                [op("fullheal"), snd(0x20B)],
            ]
            cost = [32, 40, 48, 64][n - 1]
            desc = ["Rend un cœur", "Rend deux cœurs", "Rend trois cœurs", "Rétablit tous les cœurs"][n - 1]
            about = ["Heals one heart", "Heals two hearts", "Heals three hearts", "Restores all hearts"][
                n - 1
            ]
            cast = actions[n - 1] if n != 4 else [op("hearts", 160), snd(0x20B)]
            add(
                n,
                fr,
                en,
                f"lamp{n}",
                f"{desc} · {cost} mana",
                f"{about} · {cost} mana",
                cond((19, 3, cost), [*cast, op("magic", -cost)], [snd(0x105)]),
            )
        add(
            5,
            "Rappel",
            "Return",
            "return",
            "Retourner à Valbois",
            "Return to Valbois",
            enough(
                18,
                1,
                [snd(0x225), transfer(0, (20, 18), 2)],
                self.line(-1, "Tu es déjà à Valbois.", "You’re already in Valbois."),
            ),
        )
        add(
            6,
            "Arc du treuil",
            "Winch bow",
            "arrow",
            "Tir à distance · 1 flèche",
            "Ranged attack · 1 arrow",
            [var(20, 6)],
        )
        add(
            7,
            "Bâton des profondeurs",
            "Deep staff",
            "staff",
            "Orbe de source · 12 mana",
            "Spring orb · 12 mana",
            [var(20, 7)],
        )
        add(
            8,
            "Potion de vie",
            "Health potion",
            "heart",
            "Rend trois cœurs",
            "Heals three hearts",
            enough(
                6,
                1,
                [inc(6, -1), op("hearts", 24), snd(0x12D)],
                self.line(
                    -1, "Rosalie vend des potions au sud-ouest.", "Rosalie sells potions in the southwest."
                ),
            ),
        )
        add(
            9,
            "Potion de mana",
            "Mana potion",
            "bell",
            "Rend 80 points de mana",
            "Restores 80 mana",
            enough(
                7,
                1,
                [inc(7, -1), op("magic", 80), snd(0x12D)],
                self.line(-1, "Va voir Maëlle au sud-est de Valbois.", "See Maëlle in southeast Valbois."),
            ),
        )
        add(
            10,
            "Éclat de givre",
            "Frost shard",
            "scroll",
            "Fige la cible · 16 mana",
            "Freezes a foe · 16 mana",
            [var(20, 10)],
        )

    def shop(self, i, price, fr, en, goods):
        return self.ask(
            i,
            fr + f" · {price} pièces ?",
            en + f" · {price} coins?",
            cond(
                (4, price),
                [gold(-price), *goods, snd(0x20A)],
                self.line(i, "Reviens avec un peu plus d’or.", "Come back with a little more gold."),
            ),
        )

    def guide(self):
        def talk(fr, en):
            return self.line(8, fr, en)

        intro = talk(
            "Lio, notre apprenti, n’est pas remonté. Quatre lanternes guidaient les équipes jusqu’au puits. Elles se sont toutes éteintes.",
            "Our apprentice Lio is still down there. Four lanterns once guided the crews back to the well. Every flame has gone out.",
        )
        intro += talk(
            "Prends le miroir. Ici, presse D pour voir Valcendre. Parle à Miette sur la place, puis reviens avec D. Tu trouveras la première flamme à l’étage 4.",
            "Take this mirror. Press D here to see Valcendre. Speak to Miette in the square, then come back with D. The first flame is on floor 4.",
        )
        intro += [
            sw(1),
            sw(14),
            item(5),
            item(8),
            item(9),
            inc(6, 3),
            inc(7, 1),
            var(9, 1),
            var(10, 1),
            inc(13, 12),
            snd(0x20B),
        ]
        pages = [pg(intro), pg(talk(*STORIES[1]), 1)]
        thanks = [
            (
                "La première équipe peut rentrer ! Voici 25 pièces. Les écluses sont ouvertes, descends jusqu’au réservoir de l’étage 8.",
                "The first crew can come home! Here are 25 coins. The sluices are open. Head down to the reservoir on floor 8.",
            ),
            (
                "L’eau fait tourner le moulin. Ces 45 pièces sont pour toi. Suis les reflets bleus jusqu’au colosse, à l’étage 12.",
                "Water is turning the mill. Take these 45 coins. Follow the blue glints down to the colossus on floor 12.",
            ),
            (
                "La lumière traverse la montagne ! Garde ces 65 pièces. Le dragon veille sur la dernière flamme, tout au fond de l’étage 16.",
                "Light shines through the mountain! Keep these 65 coins. The dragon guards the last flame at the bottom of floor 16.",
            ),
            (
                "Les quatre lanternes brillent. Regarde près du puits… Lio est là ! Cette fois, on est tous rentrés.",
                "All four lanterns are burning. Look by the well… It’s Lio! This time, everyone made it home.",
            ),
        ]
        again = [
            (
                "Le treuil du nord te ramène au dernier palier. La Reine des spores veille sur la source, à l’étage 8.",
                "The north lift goes to your last landing. The Spore Queen watches over the spring on floor 8.",
            ),
            (
                "Au douzième étage, écoute le bruit du quartz. C’est là que le colosse garde la troisième lanterne.",
                "Listen for the sound of quartz on floor 12. That’s where the colossus guards our third lantern.",
            ),
            (
                "À l’étage 16, écarte-toi quand le dragon inspire. Garde une potion sous la patte.",
                "On floor 16, step aside when the dragon breathes in. Keep a potion handy.",
            ),
            (
                "Lio a promis de t’apprendre à lire ses plans. Les galeries te restent ouvertes, petit chef.",
                "Lio promised to teach you how to read his plans. The tunnels are always open to you, little chief.",
            ),
        ]
        shelters = [
            (
                "Cette lumière a aussi ouvert la volière de Plume, au nord-ouest de Valcendre. Elle connaît une vrille qui porte loin.",
                "Your light also opened Plume’s aviary in northwest Valcendre. She knows a spin that reaches far.",
            ),
            (
                "Tu vois le phare au nord-est de Valcendre ? Alizé y attend du secours. Il savait renvoyer une flèche avec un bouclier.",
                "See the lighthouse in northeast Valcendre? Alizé is stranded there. He used to deflect arrows with his shield.",
            ),
            (
                "Une rose a fleuri devant la serre, au sud-ouest de Valcendre. Sauge faisait des miracles avec ses plantes. Va la chercher.",
                "A rose just bloomed by the glasshouse in southwest Valcendre. Sauge worked wonders with her plants. Go find her.",
            ),
            (
                "De l’autre côté, Orion est encore seul dans sa tour, au sud-est de la place. Sa bonne étoile pourrait bien te protéger.",
                "Across the mirror, Orion is still alone in his tower southeast of the square. His lucky star could protect you.",
            ),
        ]
        for i, (story, hint) in enumerate(zip(thanks, again), 1):
            reward = [gold(5 + 20 * i), sw(2 * i + 1), op("maxhearts", 1), op("fullheal"), snd(0x20B)]
            pages.extend(
                [pg([*talk(*story), *talk(*shelters[i - 1]), *reward], i * 2), pg(talk(*hint), i * 2 + 1)]
            )
        return pages

    def deliver(self, i, d, prize):
        r = RELICS[d]
        speech = self.line(
            i,
            f"Merci pour ton aide ! Je te donne ceci. {r[9]}.",
            f"Thank you for helping! This is for you. {r[10]}.",
        )
        return on(80 + d, cond((0, 100 + d, 0), [*speech, *prize, sw(100 + d), snd(0x20B), op("exit")]))

    def once(self, i, check, n, fr, en, prize):
        return cond(check, cond((0, n, 0), [*self.line(i, fr, en), *prize, sw(n), snd(0x20B), op("exit")]))

    def talk(self, i, loc=0):
        if i == 8:
            return self.guide()

        def t(fr, en):
            return self.line(i, fr, en)

        def hint(d):
            return t(*RELICS[d][7:9])

        def sale(p, fr, en, goods):
            return self.shop(i, p, fr, en, goods)

        reward = {
            2: [inc(6, 3)],
            4: [gold(75)],
            5: cond((18, 2, 2), [], [op("equip", 2, 1)]),
            6: [op("magic", 128)],
            7: [gold(60), inc(7, 2)],
            9: [op("maxhearts", 1), op("fullheal")],
            10: [],
            15: [op("maxhearts", 1), op("fullheal")],
        }
        seq = []
        for d, r in RELICS.items():
            if r[2] == i and (i != 10 or loc == 14):
                seq += self.deliver(i, d, reward[d])
        if i == 0:
            seq += on(
                106,
                t(
                    "Lio a laissé un feuillet dans chaque galerie. Les seize réunis racontent son voyage.",
                    "Lio left a page in each gallery. All sixteen together tell the story of his journey.",
                ),
                hint(6),
            )
        if i == 1:
            seq += on(
                105,
                on(
                    110,
                    t(
                        "Avec le pic du fondeur, chaque filon donne deux minerais.",
                        "With the smelter’s pick, each vein yields two ore.",
                    ),
                    hint(10),
                ),
                hint(5),
            )

            def upgrade(n, p, k):
                ok = sale(
                    p,
                    f"Forger la lame {n} contre {k} minerais",
                    f"Forge blade {n} for {k} ore",
                    [inc(5, -k), op("equip", 0, n), var(9, n)],
                )
                return enough(
                    5,
                    k,
                    ok,
                    t(
                        f"Pour la lame {n}, il me faut {k} minerais et {p} pièces. Cherche les filons orange.",
                        f"Blade {n} takes {k} ore and {p} coins. Look for orange veins.",
                    ),
                )

            seq += enough(
                9,
                4,
                t(
                    "Même le feu du creuset ne pourrait améliorer cette lame.",
                    "Even crucible fire can’t improve this blade.",
                ),
                enough(9, 3, upgrade(4, 105, 5), enough(9, 2, upgrade(3, 68, 4), upgrade(2, 32, 2))),
            )
        if i == 2:
            seq += [op("fullheal")]
            seq += on(
                102,
                t(
                    "Ma tisane de menthe a fait son travail. Te voilà sur pattes !",
                    "The mint tea did its job. Back on your paws!",
                ),
                hint(2),
            )
            seq += on(
                12,
                sale(6, "Potion de vie", "Health potion", [inc(6)]),
                sale(8, "Potion de vie", "Health potion", [inc(6)]),
            )
        if i == 3:
            seq += on(
                109,
                t(
                    "Un bâton consomme du mana à chaque tir. Une potion te rendra tes forces.",
                    "A staff uses mana with every shot. A potion will restore your strength.",
                ),
                hint(9),
            )
            seq += on(
                15,
                sale(10, "Potion de mana", "Mana potion", [inc(7)]),
                sale(48, "Apprendre Éclat de givre", "Learn Frost Shard", [item(10), sw(15)]),
            )
        if i == 4:
            seq += self.once(
                i,
                (0, 22, 1),
                10,
                "La farine est arrivée ! Prends 55 pièces et une potion. Le Roi à ressort bloque encore le monte-charge de l’étage 3.",
                "The flour is here! Take 55 coins and a potion. The Clockwork King is still blocking the lift on floor 3.",
                [gold(55), inc(6)],
            )
            seq += self.once(
                i,
                (0, 23, 1),
                11,
                "Quel silence ! J’ai entendu un merle sur le toit. Cet anneau du mécanicien t’aidera à retrouver ton mana.",
                "So quiet! I heard a blackbird on the roof. This mechanic’s ring will help you recover mana.",
                [op("magic", 128)],
            )
            seq += on(
                104,
                t(
                    "L’enseigne est revenue et le pain est tout chaud.",
                    "The sign is back and the bread is warm.",
                ),
                hint(4),
            )
            seq += sale(
                5, "Une nuit et une potion de vie", "One night and a health potion", [op("fullheal"), inc(6)]
            )
        if i == 5:
            seq += on(107, t(*STORIES[3]), hint(7))
        if i == 6:
            seq += sale(9, "Douze flèches pour l’arc", "Twelve arrows for the bow", [inc(13, 12)])
            seq += cond(
                (18, 1, 1), [], sale(30, "Bouclier patte d’or", "Golden paw shield", [op("equip", 1, 1)])
            )
        if i == 7:
            seq += self.once(
                i,
                (1, 8, 1, 12),
                12,
                "Les quatre raccords ! Le potager est sauvé. Prends deux potions, Rosalie te fera un rabais.",
                "All four fittings! The garden is saved. Take two potions and a discount at Rosalie’s.",
                [inc(6, 2)],
            )
            seq += on(
                12,
                t(
                    "La première menthe est pour Rosalie, la deuxième pour toi.",
                    "The first mint leaves are for Rosalie. The next ones are yours.",
                ),
                t(
                    "Retrouve mes quatre raccords de cuivre. Chaque fois que tu repousses trois créatures, tu en récupères un.",
                    "Help me find four copper fittings. You’ll get one for every three creatures you drive off.",
                ),
            )
        if i == 9:
            seq += enough(
                12,
                30,
                self.ask(
                    i,
                    "Tu as des économies ici. Retirer une bourse de 30 pièces ?",
                    "Your savings are here. Withdraw 30 coins?",
                    cond(
                        (4, 931),
                        t(
                            "Garde de la place dans ta bourse. Au-delà de 960 pièces, je mets 300 pièces au dépôt.",
                            "Leave room in your purse. Above 960 coins, I move 300 to the vault.",
                        ),
                        [inc(12, -30), gold(30), snd(0x20A)],
                    ),
                ),
                sale(30, "Déposer une bourse à l’abri", "Put a purse in safekeeping", [inc(12, 30)]),
            )
        if i == 10:
            seq += self.once(
                i,
                (1, 4, 1, 13),
                13,
                "Tu as repéré les quatre paliers ! Prends ce point d’entraînement.",
                "You mapped all four landings! Take this training point.",
                [inc(14)],
            )
            if loc == 14:
                seq += on(
                    115,
                    t(
                        "La fiole éclaire même les galeries du fond. Merci, camarade.",
                        "Your vial lights even the deepest galleries. Thanks, friend.",
                    ),
                    hint(15),
                )
            else:
                seq += t(
                    "Mon plan du monte-charge a pris l’eau. Explore les quatre secteurs et montre-moi tes notes ici ou à l’étage 14.",
                    "My lift plan got soaked. Visit all four areas and show me your notes here or on floor 14.",
                )
        if i == 11:
            seq += self.once(
                i,
                (0, 1, 1),
                16,
                "Garde cette potion de mana dans ton sac. Moi, je vais dessiner les lanternes.",
                "Keep this mana potion in your bag. I’ll draw the lanterns while you’re away.",
                [inc(7)],
            )
            seq += on(
                9,
                t(
                    "Quatre lanternes ! Mon dessin est enfin terminé.",
                    "Four lanterns! My drawing is finally finished.",
                ),
                t(
                    "À ton retour, je colorierai une autre lanterne sur mon dessin.",
                    "I’ll color in another lantern when you get back.",
                ),
            )
        return [pg(seq)]

    def town(self):
        for i, pos in LOCALS.items():
            self.ev(0, i + 1, pos, NAMES[i], self.talk(i), "npc", "local" + str(i), i, solid=True)
        # Lio left his map here. On the last return he appears next to the well.
        letter = self.line(
            -2,
            "« Si je tarde, suis les rails. J’ai laissé une page de mon carnet près de chaque palier. »  Lio",
            "“If I’m late, follow the rails. I left a page of my notebook by every landing.”  Lio",
        )
        greeting = self.line(
            12,
            "J’ai coupé la chauffe ! Ton coup de cloche m’a montré la sortie. Léon t’attend sur la place.",
            "I shut down the furnace! I heard your bell and found my way out. Léon is waiting in the square.",
        )
        found = self.line(
            12,
            "Mes seize pages ! Tu vois les petites croix ? Au printemps, on plantera des tournesols tout le long du chemin.",
            "All sixteen pages! See those tiny crosses? Come spring, we’ll line the path with sunflowers.",
        )
        missing = self.line(
            12,
            "Il manque des pages à mon carnet. Si tu retournes dans la mine, cherche les pupitres près des escaliers.",
            "A few of my pages are missing. If you go back underground, look for the writing stands by the stairs.",
        )
        self.ev(
            0,
            13,
            (23, 22),
            "Lio",
            [pg(letter), pg(greeting, 8), pg(enough(17, 16, found, missing), 9)],
            "npc",
            "local12",
            12,
            8,
            True,
        )
        self.ev(0, 90, (0, 0), "Place du puits", [pg([var(18, 0)], trigger="Enter")])
        for k, dx in enumerate([-1, 0, 1]):
            # The left rail always returns to floor one. The central and right rails serve the deepest reached floor.
            p = [
                touch(
                    self.line(
                        -1,
                        "Léon t’attend sur la place, au sud du pont.",
                        "Léon is waiting in the square south of the bridge.",
                    )
                )
            ]
            for d in range(1, 2 if dx < 0 else 17):
                p.append(
                    touch(
                        on(
                            220,
                            [transfer(d, LAND)],
                            self.line(
                                -1,
                                "Le grelot est muet. Presse D et parle à Miette sur la place de Valcendre.",
                                "The bell is silent. Press D and talk to Miette in the square in Valcendre.",
                            ),
                        ),
                        1,
                        0 if d == 1 else 120 + d,
                    )
                )
            self.ev(0, 20 + k, (MINE[0] + dx, MINE[1]), "Mine · " + str(k + 1), p, "gate", index=dx)
        for j, x in enumerate([15, 17, 23, 25], 1):
            fr, en = LAMPS[j - 1]
            self.ev(
                0,
                30 + j,
                (x, 25),
                "Lanterne · " + fr,
                [
                    pg(
                        self.line(
                            -1,
                            f"Le socle attend sa flamme à l’étage {4*j}.",
                            f"The flame for this stand awaits on floor {4*j}.",
                        )
                    ),
                    pg([op("fullheal"), snd(0x20B)], 2 * j + 1),
                ],
                "stand",
                f"lamp{j}",
                j,
                2 * j + 1,
                fr=fr,
                en=en,
            )
        self.ev(
            0,
            40,
            (25, 20),
            "Puits de Valbois",
            [
                pg(
                    [
                        op("fullheal"),
                        snd(0x20B),
                        *self.line(
                            -1,
                            "Un peu d’eau fraîche. Tes forces et ton mana sont revenus.",
                            "A sip of cool water. Your health and mana are restored.",
                        ),
                    ]
                )
            ],
            "well",
            en="Valbois well",
        )
        self.ev(
            0,
            41,
            (18, 10),
            "Horaires du treuil",
            [
                pg(
                    self.line(
                        -1,
                        "Rail gauche, premier étage. Au milieu et à droite, dernier palier atteint. La cloche de rappel te ramène ici.",
                        "Left rail for floor 1. Center and right rails for your deepest landing. Ring the return bell to get back here.",
                    )
                )
            ],
            "tablet",
            "tablet",
            solid=True,
            en="Lift schedule",
        )
        self.ev(
            0,
            42,
            (22, 19),
            "Carnet du mineur",
            [
                pg(
                    self.line(
                        -1,
                        "X pour parler ou ouvrir. Z pour frapper. Entrée pour le sac. A pour utiliser un objet. J pour le journal et L pour la langue.",
                        "X to talk or open. Z to swing. Enter for the bag. A to use an item. J for the journal and L to switch languages.",
                    )
                )
            ],
            "tablet",
            "tablet",
            solid=True,
            en="Miner’s guide",
        )

    def mine(self, d, seed):
        m = self.maps[d]
        rng = random.Random(seed + 1009 * d)

        def ev(k, pos, name, pages, kind="", sprite="", **kwargs):
            self.ev(d, k, pos, name, pages, kind, sprite, **kwargs)

        def seen(flag, reward, notification=None):
            # Commit every one-shot payout before a dialog can suspend the runner.
            return [pg(reward + [sw(flag), op("selfswitch", 0, 1)] + (notification or [])), pg([], flag)]

        ev(
            90,
            (0, 0),
            "Arrivée",
            [pg([var(18, d), sw(120 + d), *cond((1, 4, 4, d), [var(4, d)])], trigger="Enter")],
        )
        for k in range(3):
            ev(
                1 + k,
                (UP[0] + k - 1, UP[1]),
                "Remonter",
                [touch([transfer(d - 1, ARRIVE if d == 1 else BACK, 2)])],
                "up",
            )
        if d in LOCKS:
            pos = (7 if LOCKS[d] == 0 else 31, 16)
            ev(
                10,
                pos,
                "Frein du treuil",
                seen(
                    40 + d,
                    [
                        snd(0x225),
                        *self.line(
                            -1,
                            "Le frein est levé. La serrure du nord se libère.",
                            "Brake released. The north lock is free.",
                        ),
                    ],
                ),
                "brake",
                "brake",
                flag=40 + d,
                solid=True,
                en="Lift brake",
                opened="pulled",
            )
        g = self.gear[d - 1]
        what = "Objet à identifier" if g["hidden"] else g["fr"]
        title = "Unidentified find" if g["hidden"] else g["en"]
        ev(
            11,
            (7, 25) if d % 2 else (31, 25),
            "Coffre",
            seen(
                60 + d,
                [
                    var(g["variable"], 1 if g["hidden"] else 2),
                    gold(11 + d * 2),
                    inc(6 if d % 2 else 7),
                    inc(13, 4),
                    snd(0x20E),
                ],
                self.line(
                    -1,
                    f"{what} (E) · {11+d*2} pièces, quatre flèches et une potion de "
                    + ("vie." if d % 2 else "mana."),
                    f"{title} (E) · {11+d*2} coins, four arrows and a "
                    + ("health potion." if d % 2 else "mana potion."),
                ),
            ),
            "chest",
            "chest",
            flag=60 + d,
            solid=True,
            en="Chest",
            opened="open",
        )
        rock = (31 if d % 2 else 7, 24 if d != 5 else 23)
        ev(
            12,
            rock,
            "Filon de minerai",
            seen(140 + d, [snd(0x214), *on(110, [inc(5, 2)], [inc(5)])]),
            "ore",
            "ore",
            flag=140 + d,
            solid=True,
            en="Ore vein",
        )
        ev(
            13,
            (16, 26),
            "Carnet de Lio",
            [pg([*self.line(-2, *STORIES[d - 1]), *cond((0, 180 + d, 0), [inc(17), sw(180 + d)])])],
            "tablet",
            "tablet",
            solid=True,
            en="Lio’s notebook",
        )
        if d in (4, 14):
            ev(14, (22, 26), "Raoul", self.talk(10, d), "npc", "local10", index=10, solid=True)
        if d in RELICS:
            f, e, receiver, _, xy, *_ = RELICS[d]
            goal = NAMES[receiver] + (" · 14" if d == 15 else "")
            grab = [snd(0x20B), *self.line(-1, f"{f} ! Va voir {goal}.", f"{e}! Bring it to {goal}.")]
            if d == 7:
                grab = [
                    *on(
                        47,
                        grab,
                        [
                            *self.line(
                                -1,
                                "La grille est bloquée. Tire le frein juste au sud.",
                                "The grate is stuck. Release the brake to the south.",
                            ),
                            op("exit"),
                        ],
                    )
                ]
            ev(15, xy, f, seen(80 + d, grab), "relic", f"relic{d}", index=d, flag=80 + d, solid=True, en=e)
        self.doors(d)
        # Spawn within the room, not on doorways or any interaction cells.
        for j, (x, y) in enumerate([(19, 17), (7, 13), (30, 18), (9, 7), (29, 7), (12, 25), (26, 25)]):
            if j > min(3 + (d - 1) // 4, 6):
                break
            if j == 5 and d in (12, 16):
                continue
            if self.places[d].types[y, x] == 1:
                continue
            i = POOLS[d - 1][rng.randrange(len(POOLS[d - 1]))]
            if d == 1 and j == 0:
                i = 0
            m["spawns"].append(
                dict(foe=i, x=x, y=y, hp=2 + (d - 1) // 4 * 2 + (i in [6, 10, 14]) * 2, variant=(j + d) % 3)
            )
        if d in BOSSES:
            m["spawns"].append(
                dict(
                    foe=BOSSES[d],
                    x=19,
                    y=8,
                    hp={2: 12, 3: 15, 4: 23, 6: 28, 8: 38, 10: 42, 12: 56, 13: 54, 15: 62, 16: 98}[d],
                    variant=(d + 1) % 3,
                )
            )

    def doors(self, d):
        z = d // 4
        route = []
        if d in LOCKS:
            side = "ouest" if LOCKS[d] == 0 else "est"
            msg = self.line(
                -1,
                f"Le frein est serré. Cherche le levier à l’{side}, à mi-hauteur de la galerie.",
                "Brake engaged. Look halfway down the "
                + ("west" if LOCKS[d] == 0 else "east")
                + " tunnel for a lever.",
            )
            route += cond((0, 40 + d, 0), msg + [op("exit")])
        route += cond((0, tw.seal(d), 0), [*self.line(-1, *tw.TRIALS[d][2:]), op("exit")])
        if d in BOSSES:
            fr, en, _ = FOES[BOSSES[d]]
            route += cond(
                (0, 20 + d, 0),
                [
                    *self.line(
                        -1,
                        fr + " garde le passage. Frappe après sa charge.",
                        en + " guards the way. Strike after the charge.",
                    ),
                    op("exit"),
                ],
            )
            fr, en = PRIZES[d]
            bonus = {
                2: [inc(5)],
                3: [inc(14)],
                4: [item(6), inc(13, 20)],
                6: [op("maxhearts", 1)],
                8: [item(7)],
                10: [inc(5, 3)],
                12: [op("equip", 2, 2)],
                13: [op("maxhearts", 1)],
                15: [item(10), sw(15), op("magic", 128)],
                16: [op("equip", 0, 4), var(9, 4)],
            }
            gift = [gold(6 + d * 2), *bonus[d], op("fullheal"), sw(160 + d), snd(0x20E)]
            if d % 4 == 0:
                lf, le = LAMPS[z - 1]
                gift.extend(
                    [
                        item(z),
                        sw(z * 2),
                        inc(1),
                        *self.line(
                            -3 - z,
                            f"{fr} et lanterne retrouvée ! La cloche te ramène à Valbois. Montre la flamme à Léon, sur la place.",
                            f"{en} and {le.lower()} lantern found! The bell will take you back. Show the flame to Léon in the square.",
                        ),
                    ]
                )
            else:
                gift.extend(self.line(-1, fr + " ! Le passage est libre.", en + "! The way is clear."))
            route += cond((0, 160 + d, 0), gift)
        if d % 4 == 0:
            home = [transfer(0, (20, 18), 2)]
            route += home if d == 16 else on(2 * z + 1, [transfer(d + 1, LAND)], home)
        else:
            route.append(transfer(d + 1, LAND))
        for k in range(3):
            self.ev(
                d,
                4 + k,
                (DOWN[0] + k - 1, DOWN[1]),
                "Passage nord",
                [touch(route)],
                "down",
                index=k,
                en="North exit",
            )

    def journal(self):
        for d, r in RELICS.items():
            self.tasks.append(
                dict(
                    index=d,
                    fr=r[5],
                    en=r[6],
                    goalFr=r[7],
                    goalEn=r[8],
                    rewardFr=r[9],
                    rewardEn=r[10],
                    target=r[2],
                    flag=100 + d,
                    found=80 + d,
                )
            )
        for i, t, f, fr, en, goal, about, gift, prize in [
            (
                10,
                4,
                22,
                "Le Fracasseur",
                "The Crusher",
                "Dégage les rails de l’étage 2.",
                "Clear the rails on floor 2.",
                "55 pièces et une potion",
                "55 coins and a potion",
            ),
            (
                11,
                4,
                23,
                "Le roi des automates",
                "The clockwork king",
                "Bats le Roi à ressort à l’étage 3.",
                "Beat the Clockwork King on floor 3.",
                "Anneau du mécanicien",
                "Mechanic’s ring",
            ),
            (
                12,
                7,
                0,
                "Le potager",
                "The garden",
                "Repousse douze créatures pour retrouver les quatre raccords de cuivre.",
                "Drive away twelve creatures to find four copper fittings.",
                "Deux potions et un rabais",
                "Two potions and a discount",
            ),
            (
                13,
                10,
                133,
                "Le plan du monte-charge",
                "The lift plans",
                "Explore les quatre secteurs et retrouve Raoul à l’étage 4 ou 14.",
                "Explore four areas and meet Raoul on floor 4 or 14.",
                "Un point d’entraînement",
                "One training point",
            ),
        ]:
            self.tasks.append(
                dict(
                    index=0,
                    fr=fr,
                    en=en,
                    goalFr=goal,
                    goalEn=about,
                    rewardFr=gift,
                    rewardEn=prize,
                    target=t,
                    flag=i,
                    found=f,
                )
            )
