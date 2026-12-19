import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_pro_proof import find_proof,verify_proof
class MendelianAudit(unittest.TestCase):
    def test_independent_cross(self):
        q="Assuming independent assortment, in a cross between AaBb and Aabb, what is the probability that offspring will have the genotype Aabb?"
        c=["1/16","1/4","1/2","3/4"]
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p.index,1)
        self.assertTrue(verify_proof(q,c,p))
    def test_ambiguity(self):
        q="In a cross between AaBb and Aabb, what is the probability that offspring will have the genotype Aabb?"
        self.assertIsNone(find_proof(q,["1/16","1/4","1/2","3/4"]))
