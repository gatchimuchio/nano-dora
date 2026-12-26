# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic knowledge checks; no benchmark questions."""
import importlib
from pathlib import Path
import sys
import unittest
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(PRO))
from mmlu_concept_graph import _match
GRAPHS=tuple(importlib.import_module(p.stem).G for p in sorted(PRO.glob("mmlu_r32h_*.py")))
class HumanExpansionTests(unittest.TestCase):
    def test_concept_directions(self):
        count=0
        for g in GRAPHS:
            for c in g.items:
                for k in (0,-1):
                    text="; ".join(v[k] for v in c.criteria)
                    self.assertIsNotNone(_match(text,c),(g.domain,c.name,text))
                    p=g.infer("Which concept best describes "+text+"?",[c.name,"unrelated answer"])
                    self.assertIsNotNone(p,(g.domain,c.name,text))
                    self.assertEqual(p[0],0)
                    r=g.infer("Which concept best describes "+text+"?",["unrelated answer",c.name])
                    self.assertEqual(r[0],1)
                    self.assertEqual(p[1:],r[1:])
                    if "false" not in c.name.split():
                        d=g.infer("What is "+c.name+"?",["unrelated answer",text])
                        self.assertIsNotNone(d,(g.domain,c.name))
                        self.assertEqual(d[0],1)
                    count+=1
        self.assertGreater(count,260)
    def test_entity_relations(self):
        forms={"year":"What is the year of {}?","location":"Where is {} located?",
            "creator":"Who wrote {}?","genre":"What is the genre of {}?",
            "language":"In which language was {} written?",
            "start_year":"What is the starting year of {}?",
            "end_year":"What is the ending year of {}?",
            "family":"What is the language family of {}?","capital":"What is the capital of {}?","seat":"What is the seat of {}?","domain":"What is the subject of {}?","origin":"What is the place of origin of {}?",
            "effect":"What is the consequence of {}?","era":"What is the historical period of {}?"}
        count=0
        for g in GRAPHS:
            for e in g.entities:
                for relation,values in e.facts:
                    if relation not in forms:continue
                    for value in values:
                        q=forms[relation].format(e.name)
                        p=g.infer(q,["unrelated answer",value])
                        self.assertIsNotNone(p,(g.domain,q,relation,value))
                        self.assertEqual(p[0],1)
                        self.assertEqual(g.infer(q,[value,"unrelated answer"])[0],0)
                        count+=1
        self.assertGreater(count,650)
    def test_abstention(self):
        for g in GRAPHS:
            self.assertIsNone(g.infer("Who wrote Unknown Synthetic Work 2718?",["A","B"]))
            self.assertIsNone(g.infer("Which concept is incorrect?",["A","B"]))
            if not g.items:continue
            c=g.items[0];text="; ".join(v[0] for v in c.criteria)
            self.assertIsNone(g.infer("Which concept best describes "+text+"?",[c.name,c.name]))
            self.assertIsNone(g.infer("Which concept best describes "+text+"?",["unrelated","irrelevant"]))
if __name__=="__main__":unittest.main()
