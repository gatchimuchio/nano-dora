# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic knowledge checks; no benchmark questions."""
import importlib
from pathlib import Path
import sys
import unittest
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path[:0]=[str(PRO),str(PRO.parent/"core-support")]
from mmlu_concept_graph import _match
from mmlu_r32n_kb import kb as prior_kb
GRAPHS=tuple(importlib.import_module(p.stem).G for p in sorted(PRO.glob("mmlu_r33h_*.py")))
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
        self.assertGreater(count,100)
    def test_entity_relations(self):
        forms={"year":"What is the year of {}?","location":"Where is {} located?",
            "creator":"Who is the creator of {}?","genre":"What is the genre of {}?",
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
                        self.assertIsNone(g.infer(q,[value,value]))
                        count+=1
        self.assertGreater(count,2000)
    def test_public_representatives(self):
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        forms={"creator":"Who is the creator of {}?","capital":"What is the capital of {}?","seat":"What is the seat of {}?","year":"What is the year of {}?","location":"Where is {} located?","domain":"What is the subject of {}?"}
        for g in GRAPHS:
            with self.subTest(domain=g.domain):
                if g.items:
                    x=g.items[0]
                    q="Which concept is characterized by "+"; ".join(c[0] for c in x.criteria)+"?"
                    choices=("unrelated answer",x.name,"irrelevant alternative")
                else:
                    x=g.entities[0]
                    rel,values=next((r,v) for r,v in x.facts if r in forms)
                    q=forms[rel].format(x.name)
                    choices=("unrelated answer",values[0],"irrelevant alternative")
                p=find_proof(q,choices)
                self.assertIsNotNone(p,(q,choices))
                self.assertEqual(p.index,1)
                self.assertTrue(p.rule.startswith(g.domain+"_"),p.rule)
                self.assertTrue(verify_proof(q,choices,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
    def test_registration_identity(self):
        prior=prior_kb(); seen=set(prior.aliases)|set(prior.nodes)
        for g in GRAPHS:
            for x in (*g.items,*g.entities):
                self.assertTrue(set((x.name,*x.aliases)).isdisjoint(seen),(g.domain,x.name))
                seen.update((x.name,*x.aliases))
        self.assertGreaterEqual(len(GRAPHS),20)
        self.assertGreaterEqual(sum(len(g.items)+len(g.entities) for g in GRAPHS),1500)
    def test_abstention(self):
        for g in GRAPHS:
            self.assertIsNone(g.infer("Who wrote Unknown Synthetic Work 2718?",["A","B"]))
            self.assertIsNone(g.infer("Which concept is incorrect?",["A","B"]))
            if not g.items:continue
            c=g.items[0];text="; ".join(v[0] for v in c.criteria)
            self.assertIsNone(g.infer("Which concept best describes "+text+"?",[c.name,c.name]))
            self.assertIsNone(g.infer("Which concept best describes "+text+"?",["unrelated","irrelevant"]))
if __name__=="__main__":unittest.main()
