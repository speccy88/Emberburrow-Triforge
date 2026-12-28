"""Seeded inventory, one stable slot per source. Types follow Emberburrow's shops."""

import random
from .story_names import TYPES, MARKS

# Player-facing icons use the same atlases as the inventory in the village.
ICONS = (("gear", 12), ("gear", 11), ("loot", 5), ("loot", 14), ("loot", 13))
SEALS = [
    (1, 7, 7, 0, "Écho du cuivre", "Copper echo"),
    (6, 31, 7, 6, "Écho des sources", "Wellspring echo"),
    (10, 31, 7, 7, "Écho du quartz", "Quartz echo"),
    (16, 7, 7, 10, "Écho de la braise", "Ember echo"),
]


def equipment(seed):
    result = []

    def add(kind, grade, depth, origin, mark, hidden=False):
        fr, en = TYPES[kind]
        j = len(result)
        result.append(
            dict(
                index=j,
                variable=j + 32,
                fr=fr + " " + mark[0],
                en=mark[1] + " " + en,
                kind=kind,
                grade=grade,
                depth=depth,
                origin=origin,
                hidden=hidden,
                price=24 + depth * 4 + grade * 24 + kind,
                bonus=1 + (depth >= 8) + (grade >= 2) + (grade == 3),
            )
        )

    # Chests and the first regular creature defeated on each landing have separate loot.
    for d in range(1, 17):
        rng = random.Random(seed + 403 * d)
        k = [0, 1, 2, 3, 1, 0, 2, 4, 1, 3, 4, 2, 0, 4, 3, 1][d - 1]
        r = min(3, int(d > 5) + int(d > 11) + rng.randrange(2))
        add(k, r, d, "chest", MARKS[d], d % 3 == 2)
    for d in range(1, 17):
        rng = random.Random(seed + 404 * d)
        k = rng.choice([i for i in range(3 if d < 5 else 4 if d < 9 else 5) if i != result[d - 1]["kind"]])
        add(k, min(3, rng.randrange(2) + int(d >= 7) + int(d > 14)), d, "drop", MARKS[d], d % 3 == 0)
    for act, kinds in enumerate([(0, 1, 2), (3, 1, 0), (2, 3, 4), (4, 0, 1)]):
        for k in kinds:
            add(k, 1 + int(act > 1), act * 4, "shop", MARKS[17 + act])
    for j, (depth, _, _, _, fr, en) in enumerate(SEALS):
        add([2, 3, 4, 0][j], 3, depth, "echo", MARKS[21 + j])
    assert len(result) == 48
    return result
