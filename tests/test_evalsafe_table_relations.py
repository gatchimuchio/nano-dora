import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/decision-index"))
from modules.evalsafe.table_relations import resolve
from modules.evidence import Evidence

class TableRelationsTest(unittest.TestCase):
    body="Station | Output | Hours\n--- | --- | ---\nAlpha | 7 units | 5 h\nBeta | 9 units | 3 h"
    def test_extremum(self):
        q="Which station has the highest output?"
        c=("Alpha: Alpha","Beta: Beta")
        p=resolve(q,c,self.body,"choice")
        self.assertEqual(p.index,1)
        self.assertEqual(resolve(q,c[::-1],self.body,"choice"),Evidence(0,p.rule,p.facts))
        self.assertIsNone(resolve(q,c,self.body.replace("9 units","7 units"),"choice"))
        self.assertIsNone(resolve(q,c,self.body.replace("9 units","9 kg"),"choice"))
    def test_threshold(self):
        q="The hours for Alpha is at least 5 h."
        c=("False: False","True: True")
        self.assertEqual(resolve(q,c,self.body,"noul").index,1)
        self.assertEqual(resolve(q,c,self.body.replace("5 h","4 h"),"noul").index,0)
        self.assertIsNone(resolve(q,c,self.body+"\nAlpha | 8 units | 6 h","noul"))
