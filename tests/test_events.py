"""Regression tests for the authored project on disk, including negative paths."""
from pathlib import Path
from unittest import TestCase
from event_model import Party
import json, os

ROOT=Path(__file__).resolve().parents[1]
DATA=Path(os.environ.get("VALBOIS_DATA",ROOT/"data"))
BOOK=json.loads((DATA/'zelda3_events.json').read_text())
CAT=json.loads((DATA/'zelda3_database/valbois.json').read_text())
EVENTS={e['Id']:e for e in BOOK['Events']}
COMMON={e['Id']:e for e in BOOK['Common']}

class Progress(TestCase):
    def setUp(self):
        self.p=Party(EVENTS,COMMON)
        self.v=self.p.variables
        self.flags=self.p.switches

    def test_guide_gates_all_three_tracks_and_preserves_supplies(self):
        for k in [20,21,22]:
            self.assertIsNone(self.p.action(k))
            self.assertEqual(self.flags,set())
        self.p.action(3,True) # Buy from Rosalie before meeting Léon
        self.assertEqual(self.v[6],1)
        self.p.action(9)
        self.assertEqual(self.p.inventory,{5,8,9})
        self.assertEqual((self.v[6],self.v[7],self.v[13]),(4,1,12))
        self.p.action(9)
        self.assertEqual(self.v[6],4)
        for k in [20,21,22]:self.assertIsNone(self.p.action(k))
        self.p.action(1701)
        for k in [20,21,22]:self.assertEqual(self.p.action(k),(1,19,26))
        for d in range(1,17):self.p.action(100*d+90)
        self.p.action(190)
        self.assertEqual(self.v[4],16)
        self.assertEqual(self.p.action(20),(1,19,26))
        self.assertEqual(self.p.action(21),(16,19,26))
        self.assertEqual(self.p.action(22),(16,19,26))
        self.assertEqual(self.p.use(5),(0,20,18))
        self.p.action(90)
        self.assertIsNone(self.p.use(5))

    def test_four_return_trips_and_rewards_exactly_once(self):
        self.p.action(9)
        self.p.action(1701)
        for d in range(1,17):
            a=CAT['areas'][d]
            self.p.action(d*100+90)
            self.assertEqual((self.v[18],self.v[4]),(d,d))
            if a['brake']:
                for k in (4,5,6):
                    self.assertIsNone(self.p.action(d*100+k))
                self.p.action(d*100+10)
                self.assertIn(40+d,self.flags)
                self.p.action(d*100+10)
                self.assertEqual(self.p.lines,[])
            if a['boss']>=0:
                for k in (4,5,6):
                    self.assertIsNone(self.p.action(d*100+k))
                self.flags.add(20+d) # Only the native guardian's defeat sets this flag
            for k in (4,5,6): self.assertIsNone(self.p.action(d*100+k))
            self.flags.add((240 if d%4==0 else 280)+d)
            exit_target=(0,20,18) if d%4==0 else (d+1,19,26)
            self.assertEqual(self.p.action(d*100+4),exit_target)
            if a['boss']>=0:self.assertIn(160+d,self.flags)
            self.assertEqual(self.v[1],d//4)
            gold=self.p.gold
            for k in (5,6,4):
                self.assertEqual(self.p.action(d*100+k),exit_target)
                self.assertEqual((self.v[1],self.p.gold),(d//4,gold))
            if d%4:continue
            self.p.action(90)
            n=d//4
            self.assertIn(n,self.p.inventory)
            self.assertIn(2*n,self.flags)
            self.assertNotIn(2*n+1,self.flags)
            self.p.action(9)
            self.assertIn(2*n+1,self.flags)
            hp=self.p.max_hp
            self.p.action(9)
            self.assertEqual((self.p.gold,self.p.max_hp),(gold+5+20*n,hp))
            self.assertEqual(self.p.action(d*100+4), (0,20,18) if d==16 else (d+1,19,26))
        self.assertTrue(set(range(1,10))<=self.flags)
        self.assertEqual(self.p.inventory,set(range(1,11)))
        self.assertEqual(self.v[9],4)
        self.assertEqual(self.p.gear[0],4)

    def test_sixteen_notes_chests_ore_and_reentry(self):
        self.p.action(9)
        self.p.action(1701)
        for d in range(1,17):
            self.p.action(100*d+90)
            before=self.p.gold
            for _ in range(3):
                for k in [11,12,13]: self.p.action(d*100+k)
            self.assertEqual((self.v[5],self.v[17]),(d,d))
            self.assertEqual(self.p.gold,before+11+2*d)
            self.assertEqual(self.v[13],12+4*d)
            self.assertEqual(self.p.action(100*d+1)[0],d-1)
            self.p.action(90)
            self.assertEqual(self.p.action(21)[0],d)
        self.assertEqual((self.v[6],self.v[7]),(11,9))

    def test_relic_order_pump_and_watchman(self):
        self.p.action(9)
        self.p.action(715)
        self.assertNotIn(87,self.flags)
        self.p.action(710)
        for q in CAT['tasks']:
            d=q['index']
            if d<=0:continue
            whom=1414 if d==15 else q['target']+1
            self.p.action(whom)
            self.assertNotIn(100+d,self.flags)
            self.p.action(100*d+15)
            self.assertIn(80+d,self.flags)
            if d==15:
                self.p.action(414)
                self.assertNotIn(115,self.flags)
            self.p.action(whom)
            self.assertIn(100+d,self.flags)
            totals=(self.p.gold,self.v[6],self.v[7],self.p.max_hp)
            self.p.action(whom)
            self.assertEqual((self.p.gold,self.v[6],self.v[7],self.p.max_hp),totals)
        self.p.action(1112)
        self.assertEqual(self.v[5],2)

    def test_villagers_check_real_thresholds(self):
        self.p.action(9)
        for recipient,flag,pre in [(5,10,22),(5,11,23),(8,12,0),(414,13,0)]:
            self.v[8]=11
            self.v[4]=12
            self.p.action(recipient)
            self.assertNotIn(flag,self.flags)
            if pre:self.flags.add(pre)
            self.v[8]=12
            self.v[4]=13
            self.p.action(recipient)
            self.assertIn(flag,self.flags)
            snapshot=self.v[6],self.v[14],self.p.gold
            self.p.action(recipient)
            self.assertEqual(snapshot,(self.v[6],self.v[14],self.p.gold))

    def test_ninon_accept_decline_and_full_purse(self):
        self.p.action(9)
        self.p.gold=30
        for accept,amount in ((False,30),(True,0),(False,0),(True,30)):
            self.p.action(10,accept)
            self.assertEqual(self.p.gold,amount)
            self.assertEqual(self.p.gold+self.v[12],30)
        self.p.gold=931;self.v[12]=30
        self.p.action(10,True)
        self.assertEqual((self.p.gold,self.v[12]),(931,30))
        self.p.gold=930
        self.p.action(10,True)
        self.assertEqual((self.p.gold,self.v[12]),(960,0))

    def test_forge_respects_gold_ore_refusal_and_maximum(self):
        self.p.action(9)
        self.p.gold=1000
        self.p.action(2,True)
        self.assertEqual(self.v[9],1)
        for level,(gold,ore) in enumerate([(32,2),(68,4),(105,5)],2):
            self.v[5]=ore;self.p.gold=gold-1
            self.p.action(2,True)
            self.assertEqual((self.p.gold,self.v[5]),(gold-1,ore))
            self.p.gold=gold
            self.p.action(2)
            self.assertEqual((self.p.gold,self.v[5]),(gold,ore))
            self.p.action(2,True)
            self.assertEqual((self.v[9],self.p.gear[0],self.p.gold,self.v[5]),(level,level,0,0))
        self.p.gold=200;self.v[5]=20
        self.p.action(2,True)
        self.assertEqual((self.p.gold,self.v[5]),(200,20))

    def test_healing_thresholds_and_empty_potions(self):
        self.p.action(9)
        for n,cost in enumerate([32,40,48,64],1):
            self.p.inventory.add(n)
            self.p.hp=8;self.p.mana=cost-1
            self.p.use(n)
            self.assertEqual((self.p.hp,self.p.mana),(8,cost-1))
            self.p.mana=cost
            self.p.use(n)
            self.assertEqual((self.p.hp,self.p.mana),([16,24,32,48][n-1],0))
        self.p.hp=8
        self.v[6]=self.v[7]=0
        self.p.use(8);self.p.use(9)
        self.assertEqual((self.p.hp,self.p.mana),(8,0))
        self.v[6]=self.v[7]=1
        self.p.use(8);self.p.use(9)
        self.assertEqual((self.p.hp,self.p.mana),(32,80))
        self.p.action(40)
        self.assertEqual((self.p.hp,self.p.mana),(48,128))
