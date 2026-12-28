"""Regression tests for the authored project on disk, including negative paths."""

from pathlib import Path
from unittest import TestCase
from event_model import Party
import json
import os

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("VALBOIS_DATA", ROOT / "data"))
BOOK = json.loads((DATA / "zelda3_events.json").read_text())
CAT = json.loads((DATA / "zelda3_database/valbois.json").read_text())
EVENTS = {e["Id"]: e for e in BOOK["Events"]}
COMMON = {e["Id"]: e for e in BOOK["Common"]}


class Progress(TestCase):
    def setUp(self):
        self.p = Party(EVENTS, COMMON)
        self.v = self.p.variables
        self.flags = self.p.switches

    def test_guide_gates_all_three_tracks_and_preserves_supplies(self):
        for k in [20, 21, 22]:
            self.assertIsNone(self.p.action(k))
            self.assertEqual(self.flags, set())
        self.p.action(3, True)  # Buy from Rosalie before meeting Léon
        self.assertEqual(self.v[6], 1)
        self.p.action(9)
        self.assertEqual(self.p.inventory, {5, 8, 9})
        self.assertEqual((self.v[6], self.v[7], self.v[13]), (4, 1, 12))
        self.p.action(9)
        self.assertEqual(self.v[6], 4)
        for k in [20, 21, 22]:
            self.assertIsNone(self.p.action(k))
        self.p.action(1701)
        for k in [20, 21, 22]:
            self.assertEqual(self.p.action(k), (1, 19, 26))
        for d in range(1, 17):
            self.p.action(100 * d + 90)
        self.p.action(190)
        self.assertEqual(self.v[4], 16)
        self.assertEqual(self.p.action(20), (1, 19, 26))
        self.assertEqual(self.p.action(21), (16, 19, 26))
        self.assertEqual(self.p.action(22), (16, 19, 26))
        self.assertEqual(self.p.use(5), (0, 20, 18))
        self.p.action(90)
        self.assertIsNone(self.p.use(5))

    def test_four_return_trips_and_rewards_exactly_once(self):
        self.p.action(9)
        self.p.action(1701)
        for d in range(1, 17):
            a = CAT["areas"][d]
            self.p.action(d * 100 + 90)
            self.assertEqual((self.v[18], self.v[4]), (d, d))
            if a["brake"]:
                for k in (4, 5, 6):
                    self.assertIsNone(self.p.action(d * 100 + k))
                self.p.action(d * 100 + 10)
                self.assertIn(40 + d, self.flags)
                self.p.action(d * 100 + 10)
                self.assertEqual(self.p.lines, [])
            if a["boss"] >= 0:
                for k in (4, 5, 6):
                    self.assertIsNone(self.p.action(d * 100 + k))
                self.flags.add(20 + d)  # Only the native guardian's defeat sets this flag
            for k in (4, 5, 6):
                self.assertIsNone(self.p.action(d * 100 + k))
            self.flags.add((240 if d % 4 == 0 else 280) + d)
            exit_target = (0, 20, 18) if d % 4 == 0 else (d + 1, 19, 26)
            self.assertEqual(self.p.action(d * 100 + 4), exit_target)
            if a["boss"] >= 0:
                self.assertIn(160 + d, self.flags)
            self.assertEqual(self.v[1], d // 4)
            gold = self.p.gold
            for k in (5, 6, 4):
                self.assertEqual(self.p.action(d * 100 + k), exit_target)
                self.assertEqual((self.v[1], self.p.gold), (d // 4, gold))
            if d % 4:
                continue
            self.p.action(90)
            n = d // 4
            self.assertIn(n, self.p.inventory)
            self.assertIn(2 * n, self.flags)
            self.assertNotIn(2 * n + 1, self.flags)
            self.p.action(9)
            self.assertIn(2 * n + 1, self.flags)
            hp = self.p.max_hp
            self.p.action(9)
            self.assertEqual((self.p.gold, self.p.max_hp), (gold + 5 + 20 * n, hp))
            self.assertEqual(self.p.action(d * 100 + 4), (0, 20, 18) if d == 16 else (d + 1, 19, 26))
        self.assertTrue(set(range(1, 10)) <= self.flags)
        self.assertEqual(self.p.inventory, set(range(1, 11)))
        self.assertEqual(self.v[9], 4)
        self.assertEqual(self.p.gear[0], 4)

    def test_sixteen_notes_chests_ore_and_reentry(self):
        self.p.action(9)
        self.p.action(1701)
        for d in range(1, 17):
            self.p.action(100 * d + 90)
            before = self.p.gold
            for _ in range(3):
                for k in [11, 12, 13]:
                    self.p.action(d * 100 + k)
            self.assertEqual((self.v[5], self.v[17]), (d, d))
            self.assertEqual(self.p.gold, before + 11 + 2 * d)
            self.assertEqual(self.v[13], 12 + 4 * d)
            self.assertEqual(self.p.action(100 * d + 1)[0], d - 1)
            self.p.action(90)
            self.assertEqual(self.p.action(21)[0], d)
        self.assertEqual((self.v[6], self.v[7]), (11, 9))

    def test_relic_order_pump_and_watchman(self):
        self.p.action(9)
        self.p.action(715)
        self.assertNotIn(87, self.flags)
        self.p.action(710)
        for q in CAT["tasks"]:
            d = q["index"]
            if d <= 0:
                continue
            whom = 1414 if d == 15 else q["target"] + 1
            self.p.action(whom)
            self.assertNotIn(100 + d, self.flags)
            self.p.action(100 * d + 15)
            self.assertIn(80 + d, self.flags)
            if d == 15:
                self.p.action(414)
                self.assertNotIn(115, self.flags)
            self.p.action(whom)
            self.assertIn(100 + d, self.flags)
            totals = (self.p.gold, self.v[6], self.v[7], self.p.max_hp)
            self.p.action(whom)
            self.assertEqual((self.p.gold, self.v[6], self.v[7], self.p.max_hp), totals)
        self.p.action(1112)
        self.assertEqual(self.v[5], 2)

    def test_villagers_check_real_thresholds(self):
        self.p.action(9)
        for recipient, flag, pre in [(5, 10, 22), (5, 11, 23), (8, 12, 0), (414, 13, 0)]:
            self.v[8] = 11
            self.v[4] = 12
            self.p.action(recipient)
            self.assertNotIn(flag, self.flags)
            if pre:
                self.flags.add(pre)
            self.v[8] = 12
            self.v[4] = 13
            self.p.action(recipient)
            self.assertIn(flag, self.flags)
            snapshot = self.v[6], self.v[14], self.p.gold
            self.p.action(recipient)
            self.assertEqual(snapshot, (self.v[6], self.v[14], self.p.gold))

    def test_ninon_accept_decline_and_full_purse(self):
        self.p.action(9)
        self.p.gold = 30
        for accept, amount in ((False, 30), (True, 0), (False, 0), (True, 30)):
            self.p.action(10, accept)
            self.assertEqual(self.p.gold, amount)
            self.assertEqual(self.p.gold + self.v[12], 30)
        self.p.gold = 931
        self.v[12] = 30
        self.p.action(10, True)
        self.assertEqual((self.p.gold, self.v[12]), (931, 30))
        self.p.gold = 930
        self.p.action(10, True)
        self.assertEqual((self.p.gold, self.v[12]), (960, 0))

    def test_forge_respects_gold_ore_refusal_and_maximum(self):
        self.p.action(9)
        self.p.gold = 1000
        self.p.action(2, True)
        self.assertEqual(self.v[9], 1)
        for level, (gold, ore) in enumerate([(32, 2), (68, 4), (105, 5)], 2):
            self.v[5] = ore
            self.p.gold = gold - 1
            self.p.action(2, True)
            self.assertEqual((self.p.gold, self.v[5]), (gold - 1, ore))
            self.p.gold = gold
            self.p.action(2)
            self.assertEqual((self.p.gold, self.v[5]), (gold, ore))
            self.p.action(2, True)
            self.assertEqual((self.v[9], self.p.gear[0], self.p.gold, self.v[5]), (level, level, 0, 0))
        self.p.gold = 200
        self.v[5] = 20
        self.p.action(2, True)
        self.assertEqual((self.p.gold, self.v[5]), (200, 20))

    def test_healing_thresholds_and_empty_potions(self):
        self.p.action(9)
        for n, cost in enumerate([32, 40, 48, 64], 1):
            self.p.inventory.add(n)
            self.p.hp = 8
            self.p.mana = cost - 1
            self.p.use(n)
            self.assertEqual((self.p.hp, self.p.mana), (8, cost - 1))
            self.p.mana = cost
            self.p.use(n)
            self.assertEqual((self.p.hp, self.p.mana), ([16, 24, 32, 48][n - 1], 0))
        self.p.hp = 8
        self.v[6] = self.v[7] = 0
        self.p.use(8)
        self.p.use(9)
        self.assertEqual((self.p.hp, self.p.mana), (8, 0))
        self.v[6] = self.v[7] = 1
        self.p.use(8)
        self.p.use(9)
        self.assertEqual((self.p.hp, self.p.mana), (32, 80))
        self.p.action(40)
        self.assertEqual((self.p.hp, self.p.mana), (48, 128))

    def test_inverted_chimes_require_the_other_side_then_reset(self):
        for d, ids in [(3, (2050, 2051, 2052)), (13, (3050, 1351, 3052))]:
            first, second, last = ids
            keys = {400 + 10 * d, 401 + 10 * d, 280 + d}
            self.p.action(second)
            self.assertFalse(self.flags & keys)
            self.p.action(first)
            self.assertEqual(self.flags & keys, {400 + 10 * d})
            self.p.action(last)
            self.assertFalse(self.flags & keys)
            for k in ids:
                self.p.action(k)
            self.assertEqual(self.flags & keys, keys)
            for k in reversed(ids):
                self.p.action(k)
            self.assertEqual(self.flags & keys, keys)

    def test_brake_unlocks_the_other_world_and_touch_cannot_shoot(self):
        self.p.action(1950)
        self.assertNotIn(282, self.flags)
        self.p.action(210)
        self.p.action(1950)
        self.assertIn(282, self.flags)
        for rite in CAT["rites"]:
            if rite["action"] < 0:
                continue
            self.flags.add(rite["requires"])
            self.p.action(rite["eventId"])
            self.assertNotIn(rite["flag"], self.flags)
        self.v[13] = 0
        for rack in [2330, 2430, 2830, 3130, 3404, 3704]:
            self.p.action(rack)
            self.assertEqual(self.v[13], 6)
            self.p.action(rack)
            self.assertEqual(self.v[13], 6)
            self.v[13] = 0

    def test_all_graves_once_reverse_order_oswin_four_payouts(self):
        self.p.action(9)
        self.p.action(1701)
        before = self.p.gold
        for n in range(1, 17):
            place = (34 - n) * 100
            self.p.action(place + 90)
            self.assertEqual(self.v[18], 34 - n)
            self.assertEqual(self.v[4], 0)
            for _ in range(2):
                self.p.action(place + 15)
                self.assertEqual(self.v[27], n)
            self.p.action(1702)
            self.p.action(1702)
            self.assertEqual({i for i in self.flags if 221 <= i <= 224}, set(range(221, 221 + n // 4)))
        self.assertEqual(self.p.gold - before, 85)
        self.assertEqual(self.v[13], 36)
        self.assertEqual(self.v[14], 2)
        self.p.action(1701)
        self.assertNotIn(225, self.flags)
        self.flags.add(9)
        self.p.action(1701)
        self.assertNotIn(225, self.flags)
        self.p.action(43)
        self.assertNotIn(644, self.flags)
        self.flags.add(643)
        self.p.action(1701)
        self.assertIn(225, self.flags)
        self.assertNotIn(644, self.flags)
        self.p.action(43)
        self.assertIn(644, self.flags)

    def test_circuit_roads_and_shafts_never_skip_unknown_mine(self):
        for i in range(3):
            self.assertIsNone(self.p.action(60 + i))
        self.p.action(9)
        self.p.action(1701)
        for side in (0, 1):
            for i, d in enumerate([4, 8, 15]):
                site = 34 + side * 4 + i
                self.assertEqual(self.p.action(side * 1700 + 60 + i), (site, 20, 27))
                for index, delta in [(2, -1), (3, 1)]:
                    self.assertEqual(
                        self.p.action(100 * site + index), (34 + side * 4 + (i + delta) % 3, 20, 27)
                    )
                self.assertEqual(self.p.action(site * 100 + 1), (17 * side, 20, 27))
                self.assertIsNone(self.p.action(site * 100 + 11))
                self.flags.add(616 + i)
                self.assertIsNone(self.p.action(site * 100 + 11))
                self.flags.add(120 + d)
                self.assertEqual(self.p.action(site * 100 + 11), (d, 19, 26))
                self.flags.difference_update([120 + d, 616 + i])

    def test_abbey_is_sealed_without_every_offering(self):
        for n in [9, 616, 617, 618]:
            self.assertIsNone(self.p.action(1709))
            self.flags.add(n)
        self.assertEqual(self.p.action(1709), (41, 20, 27))
        self.assertTrue(self.p.lines)
        self.assertEqual(self.p.action(1709), (41, 20, 27))
        self.assertFalse(self.p.lines)
        for n in [640, 641, 642]:
            self.p.action(4109)
            self.assertNotIn(643, self.flags)
            self.flags.add(n)
        self.p.action(4109)
        self.assertIn(643, self.flags)
        self.p.action(4109)
        self.assertFalse(self.p.lines)
        self.p.action(1701)
        self.assertNotIn(225, self.flags)

    def test_offering_is_single_use_and_on_the_opposite_bank(self):
        for i, site in enumerate([34, 39, 36]):
            self.p.action(site * 100 + 10)
            self.assertNotIn(616 + i, self.flags)
            self.flags.update([610 + i, 613 + i])
            where = [50, 56, 52][i]
            self.assertEqual(self.p.action(site * 100 + 10), (where, 20, 28))
            self.assertIsNone(self.p.action(where * 100 + 10))
            self.assertNotIn(616 + i, self.flags)
            self.flags.add(730 + i)
            for _ in range(2):
                self.assertEqual(self.p.action(where * 100 + 10)[0], site)
                self.assertIn(616 + i, self.flags)
                self.assertEqual(self.v[14], i + 1)
                self.assertEqual(self.v[6], 2 * (i + 1))

    def test_refuges_unlock_by_lamp_with_two_persistent_gates(self):
        for i in range(4):
            portal = 1770 + i
            target = 42 + i + (4 if i % 2 else 0)
            self.assertIsNone(self.p.action(portal))
            self.flags.add(3 + 2 * i)
            self.assertEqual(self.p.action(portal), (46 + i, 20, 28))
            gate = 680 + 2 * i
            house = 100 * target + 9
            self.assertIsNone(self.p.action(house))
            self.flags.add(gate + 1)
            self.assertIsNone(self.p.action(house))
            self.assertNotIn(690 + i, self.flags)
            self.flags.add(gate)
            before = self.v[14]
            self.assertEqual(self.p.action(house), (17, 20, 23))
            self.assertIn(690 + i, self.flags)
            self.assertEqual(self.v[14], before + 1)
            self.assertEqual(self.p.action(house), (17, 20, 23))
            self.assertEqual(self.v[14], before + 1)
            self.assertIsNone(self.p.action(1774 + i, True))
            d = 1 + 4 * i
            self.flags.add(120 + d)
            self.assertIsNone(self.p.action(1774 + i, False))
            self.assertEqual(self.p.action(1774 + i, True), (d, 19, 26))

    def test_reflection_has_one_pad_per_side_that_is_clear_in_both(self):
        seen = set()
        for i in range(4):
            a, b = CAT["areas"][42 + i], CAT["areas"][46 + i]

            def symbols(area):
                return {o["flag"]: o for o in area["objects"] if o["kind"] == "pad"}

            day = symbols(a)
            night = symbols(b)
            self.assertEqual(day.keys(), night.keys())
            self.assertFalse(set(day) & seen)
            for key, plate in day.items():
                other = night[key]
                self.assertEqual(plate["fr"], other["fr"])
                self.assertEqual(plate["y"] < 22, other["y"] < 22)
                self.assertNotEqual((plate["x"], plate["y"]), (other["x"], other["y"]))
                for mark in (plate, other):
                    self.assertIsNone(self.p.action(mark["eventId"]))
                    self.assertNotIn(key, self.flags)
                    for area in (a, b):
                        self.assertEqual(area["grid"][mark["y"]][mark["x"]], "0")
            seen.update(day)
        self.assertEqual(len(seen), 11)

    def test_station_never_previews_a_new_depth(self):
        for town in (0, 1700):
            self.assertIsNone(self.p.action(town + 80))
        self.flags.add(3)
        for town, trial in [(0, 53), (1700, 58)]:
            self.assertEqual(self.p.action(town + 80), (trial, 20, 28))
            self.assertIsNone(self.p.action(trial * 100 + 9))
        self.flags.add(733)
        for i in (0, 1):
            where = 54 + 5 * i
            self.assertEqual(self.p.action(1700 * i + 80), (where, 20, 28))
            self.assertEqual(self.p.action((where - 1) * 100 + 9), (where, 20, 28))
            for j in range(8):
                target = 1 + 2 * j + i
                gate = where * 100 + 20 + j
                self.assertIsNone(self.p.action(gate))
                self.flags.add(120 + target)
                self.assertEqual(self.p.action(gate), (target, 19, 26))
                self.assertIn(734, self.flags)

    def test_switchyard_needs_fire_and_three_signals_in_order(self):
        self.p.action(5840)
        self.assertEqual(self.v[217], 0)
        self.p.action(5304)
        self.assertEqual(self.v[216], 3600)
        for num, signal in enumerate([5840, 5341, 5842]):
            self.p.action([5842, 5840, 5341][num])
            self.assertEqual(self.v[217], num)
            self.p.action(signal)
            self.p.action(signal)
            self.assertEqual(self.v[217], num + 1)
        self.p.action(5804)
        self.assertEqual(self.v[217], 0)

    def test_sluices_either_key_first_and_both_wheels(self):
        for first, last in [(5105, 5605), (5605, 5105)]:
            self.flags.clear()
            self.p.action(5104)
            self.assertEqual(self.v[214], 1)
            self.p.action(5604)
            self.assertEqual(self.v[214], 2)
            self.p.action(first)
            self.p.action(first)
            self.assertNotIn(731, self.flags)
            self.p.action(last)
            self.assertTrue({735, 736, 731} <= self.flags)

    def test_optics_reverse_before_victory_and_lock_after(self):
        for i, n in enumerate([5220, 5721, 5722, 5223]):
            self.p.action(n)
            self.assertIn(740 + i, self.flags)
            self.p.action(n)
            self.assertNotIn(740 + i, self.flags)
            self.p.action(n)
        self.flags.add(732)
        for n in [5220, 5721, 5722, 5223]:
            self.p.action(n)
        self.assertTrue(set(range(740, 744)) <= self.flags)
