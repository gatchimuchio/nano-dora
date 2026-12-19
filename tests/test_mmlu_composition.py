import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/mmlu-pro"))
from mmlu_composition import infer

class CompositionTests(unittest.TestCase):
    def test_oxoanion(self):
        q="Find the oxidation state of S in SO4^2-"
        c=["+2","+4","+6","-2"]
        self.assertEqual(infer(q,c)[0],2)
        self.assertEqual(infer(q,c[::-1])[0],1)
    def test_hydride(self):
        self.assertEqual(infer("What is the oxidation number of H in NaH?",["0","+1","-1"])[0],2)
    def test_count(self):
        self.assertEqual(infer("How many atoms of O are there in a formula unit of Al2(SO4)3?",["4","7","9","12"])[0],3)
        self.assertEqual(infer("How many total atoms are there in a formula unit of Al2(SO4)3?",["12","17","15"])[0],1)
    def test_exception(self):
        self.assertIsNone(infer("Find the oxidation state of H in H2O2",["1","-1","0"]))
        self.assertIsNone(infer("Find the oxidation state of Fe in Fe3O4",["2","3","8/3"]))
        self.assertIsNone(infer("Find the oxidation state of S in SO4^2-",["6","+6","4"]))
        self.assertIsNone(infer("How many total atoms are there in a molecule of Xx2?",["1","2"]))
