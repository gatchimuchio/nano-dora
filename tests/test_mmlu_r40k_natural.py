# SPDX-License-Identifier: Apache-2.0
"""Independent natural language, full knowledge inventory and metamorphic tests."""
from pathlib import Path
import sys
import unittest

PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path[:0]=[str(PRO),str(PRO.parent/"core-support")]
from mmlu_r40k_natural import knowledge,infer,_identity
from mmlu_r40k_supplement import RECORDS

class NaturalKnowledgeR40(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.g=knowledge()

    def proof(self,q,choices,i):
        p=infer(q,choices,store=self.g)
        self.assertIsNotNone(p,(q,choices))
        self.assertEqual(p[0],i,(q,p))
        rev=infer(q,choices[::-1],store=self.g)
        self.assertIsNotNone(rev,(q,choices))
        self.assertEqual(rev[0],len(choices)-i-1)
        self.assertEqual(p[1:],rev[1:])

    def test_inventory_and_every_supplement_witness(self):
        self.assertEqual(len(RECORDS),370)
        self.assertEqual(len({d for d,c in RECORDS}),14)
        for d,c in RECORDS:
            with self.subTest(domain=d,concept=c.name):
                n=self.g.known(c.name)
                self.assertIsNotNone(n)
                self.assertIn((d,c.criteria),self.g.features[n])
                text="; ".join(group[0] for group in c.criteria)
                self.assertTrue(self.g.diagnose(text,n),(n,text))
                for r,v in c.relations:self.assertTrue(self.g.holds(n,r,v),(n,r,v))
                for p in c.parents:self.assertTrue(self.g.path(n,p),(n,p))
        self.assertGreater(len(self.g.nodes),22038)

    def test_natural_relation_and_author_questions(self):
        rows=[
            ("What does pulmonary surfactant do?",("destroy skeletal tissue","reduce alveolar surface tension"),1),
            ("Who wrote Pride and Prejudice?",("Charles Dickens","Jane Austen"),1),
            ("Which hormone targets renal collecting duct?",("aldo unknown hormone","antidiuretic hormone"),1),
            ("What is the primary function of queue data structure?",("manage arrival order","manage nested access order"),0),
            ("What is the function of Dijkstra shortest path?",("find source shortest paths","maintain blood pressure"),0),
            ("Which process produces ATP and is located in photosynthetic thylakoid membrane?",("photophosphorylation","substrate level phosphorylation"),0),
        ]
        for q,c,i in rows:
            with self.subTest(q=q):self.proof(q,c,i)

    def test_truth_and_pair_direction(self):
        self.proof("Which statement about pulmonary surfactant is correct?",
                   ("It is responsible for reduce alveolar surface tension","It is secreted by skeletal muscles"),0)
        self.proof("Which statement about pulmonary surfactant is false?",
                   ("The function of pulmonary surfactant is not reduce alveolar surface tension","It is secreted by skeletal muscles"),0)
        self.proof("Which pair is correctly matched with respect to concept and its function?",
                   ("pulmonary surfactant - reduce alveolar surface tension","insulin - increase glucose output"),0)

    def test_complete_definition_diagnosis_and_spelling(self):
        self.proof("Which term is characterized by stimulus added following behaviour and future frequency of behavior increases?",
                   ("negative punishment","negative reinforcement","positive reinforcement"),2)
        self.proof("What is the definition of positive reinforcement?",
                   ("stimulus added following behaviour; future frequency of behaviour increases","a motor neuron innervating a muscle fiber"),0)
        self.assertEqual(_identity("Jean-Paul Sartre"),_identity("Jean Paul Sartre"))
        self.assertNotEqual(_identity("-12"),_identity("12"))
        self.assertNotEqual(_identity("2.5"),_identity("25"))

    def test_abstention(self):
        cases=[
            ("Which term is characterized by stimulus added following behavior?",("positive reinforcement","negative reinforcement")),
            ("Which term is characterized by stimulus not added following behavior and future frequency of behavior increases?",("positive reinforcement","negative reinforcement")),
            ("Which statement about pulmonary surfactant is false?",("It is secreted by skeletal muscles","It is produced by hair follicles")),
            ("What does pulmonary surfactant do?",("reduce alveolar surface tension","reduce alveolar surface tension")),
            ("Which hormone targets the moon?",("insulin","aldosterone")),
            ("What is the primary function of a nonexistent fictional item?",("manage arrival order","manage nested access order")),
            ("Which pair is correctly matched with respect to concept and its function?",("reduce alveolar surface tension - pulmonary surfactant","insulin - produce hair")),
        ]
        for q,c in cases:
            with self.subTest(q=q):self.assertIsNone(infer(q,c,store=self.g))

if __name__=="__main__":unittest.main()
