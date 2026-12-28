"""Small executable specification of the EventBook instructions used by Valbois.

The model rejects unknown operands/commands. It checks the authored JSON and is
independent of forge.story. Combat, native timing, saves and drawing are tested
separately in the real ARM64 executable.
"""

from collections import defaultdict
from dataclasses import dataclass, field


@dataclass
class Party:
    events: dict
    common: dict
    gold: int = 15
    mana: int = 128
    hp: int = 48
    max_hp: int = 48
    variables: dict = field(default_factory=lambda: defaultdict(int))
    switches: set = field(default_factory=set)
    inventory: set = field(default_factory=set)
    gear: list = field(default_factory=lambda: [1, 0, 0])
    jump: tuple | None = None
    lines: list = field(default_factory=list)

    def action(self, eid, yes=False):
        e = self.events[eid]
        p = next(
            p
            for p in reversed(e["Pages"])
            if all(p.get(k) in self.switches or not p.get(k) for k in ["Switch1", "Switch2"])
        )
        self.apply(p["Commands"], yes)
        return self.jump

    def use(self, item):
        assert item in self.inventory
        self.apply(self.common[item]["Commands"], False)
        return self.jump

    def test(self, args):
        tag, k, *flags = args
        if tag == 0:
            return (k in self.switches) == bool(flags[0])
        if tag == 1:
            comp, rhs = flags
            v = self.variables[k]
            return (v == rhs, v >= rhs, v <= rhs, v > rhs, v < rhs, v != rhs)[comp]
        if tag == 4:
            return self.gold >= k
        if tag == 18:
            return self.gear[k] + int(k == 2) >= flags[0]
        if tag == 19 and k == 3:
            return self.mana >= flags[0]
        raise AssertionError(args)

    def apply(self, program, yes):
        v = self.variables
        self.jump = None
        self.lines = []
        cond = []
        for op in program:
            c = op["Op"]
            n = op.get("N", [])
            if c == "if":
                cond.append(self.test(n) if all(cond) else False)
                continue
            if c == "else":
                cond[-1] = not cond[-1]
                continue
            if c == "end":
                cond.pop()
                continue
            if not all(cond):
                continue
            if c == "exit":
                return
            if c == "variable":
                k, z, mode, operand, value, aux = n
                assert z == k and operand == aux == 0 and 0 <= mode <= 2
                v[k] = (value, v[k] + value, v[k] - value)[mode]
            elif c == "switch":
                a, b, state = n
                assert a == b and state in (0, 1)
                (self.switches.add if state else self.switches.discard)(a)
            elif c == "rupees":
                self.gold += n[0]
            elif c == "magic":
                self.mana = min(128, max(0, self.mana + n[0]))
            elif c == "hearts":
                self.hp = min(self.max_hp, self.hp + n[0])
            elif c == "fullheal":
                self.mana = 128
                self.hp = self.max_hp
            elif c == "maxhearts":
                self.max_hp += 8 * n[0]
            elif c == "text":
                self.lines.append(v[2])
            elif c == "waitkey":
                v[n[0]] = 5 if yes else 6
            elif c == "ownitem":
                assert n[1] == 1
                self.inventory.add(n[0])
            elif c == "equip":
                self.gear[n[0]] = n[1]
            elif c == "transfer":
                assert n[0] == 3 and self.jump is None
                self.jump = tuple([n[1] - 1, *n[2:4]])
            elif c not in ("selfswitch", "sound"):
                raise AssertionError(op)
            assert self.gold >= 0 and all(k >= 0 for k in self.variables.values())
        assert not cond and v[2] == 0
