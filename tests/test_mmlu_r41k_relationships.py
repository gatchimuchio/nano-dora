# SPDX-License-Identifier: Apache-2.0
"""R41 independent roles, definitions, reversal, and ambiguity tests."""
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_r41k_relationships import RECORDS, knowledge, infer
from mmlu_r40k_natural import infer as prior, knowledge as previous


class TestR41Knowledge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=knowledge()

    def test_independent_record_inventory(self):
        self.assertEqual(len(RECORDS),140)
        self.assertEqual(len({d for d,c in RECORDS}),14)
        self.assertEqual(len({c.name for d,c in RECORDS}),140)
        for d,c in RECORDS:
            with self.subTest(concept=c.name):
                n=self.g.known(c.name)
                self.assertIsNotNone(n)
                self.assertIn((d,c.criteria),self.g.features[n])
                wording="; ".join(x[0] for x in c.criteria)
                self.assertTrue(self.g.diagnose(wording,n))
                for r,v in c.relations:
                    self.assertTrue(self.g.holds(n,r,v),(n,r,v))
                for p in c.parents:
                    self.assertTrue(self.g.path(n,p))

    def test_forward_proofs_and_choice_reversal(self):
        reachable=0
        new=0
        for d,c in RECORDS:
            role,fact=c.relations[0]
            q=f"What is the {role} of {c.name}?"
            options=["unrelated invented observation",fact]
            w=infer(q,options)
            if w is None:
                continue  # unrecognized role grammar is not a false positive
            with self.subTest(concept=c.name):
                self.assertEqual(w[0],1)
                self.assertEqual(infer(q,options[::-1])[0],0)
                self.assertIsNone(infer(q,[fact,fact]))
                reachable+=1
                if prior(q,options) is None:
                    new+=1
        self.assertGreaterEqual(reachable,125)
        self.assertGreaterEqual(new,100)

    def test_complete_definition_proofs_and_ambiguity(self):
        reached=0
        for d,c in RECORDS:
            q="Which term is characterized by "+"; ".join(x[0] for x in c.criteria)+"?"
            options=["unrelated invented concept",c.name]
            witness=infer(q,options)
            if witness is None:
                continue
            with self.subTest(concept=c.name):
                self.assertEqual(witness[0],1)
                self.assertEqual(infer(q,options[::-1])[0],0)
                self.assertIsNone(infer(q,[c.name,c.name]))
                reached+=1
        self.assertGreaterEqual(reached,120)

    def test_scope_boundaries(self):
        self.assertIsNone(infer("What is the function of a nonexistent fictional regulator?",
                                ["a fictional mechanism","another fictional mechanism"]))
        self.assertIsNone(infer("What is the location of anatomical dead space?",
                                ["conducting airways","conducting airways"]))

if __name__=="__main__":
    unittest.main()
