from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_chemical_balance import infer,balance,formula
from mmlu_pro_proof import find_proof,verify_proof

class ChemicalBalanceTests(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(formula("Ca(OH)2"),{"Ca":1,"O":2,"H":2})
        self.assertIsNone(formula("Ca(OH"))
        self.assertIsNone(balance("H2 + O2 -> H2O + H2O2"))
        self.assertIsNone(balance("NaCl -> Na2SO4"))
    def test_primitive_vector(self):
        # Purely symbolic conservation, not an experimental recipe.
        q="Balance the following equation: CaCO3 -> CaO + CO2"
        c=("2, 2, 2","1, 1, 1","1, 2, 1")
        self.assertEqual(infer(q,c)[0],1)
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertTrue(verify_proof(q,c,p))
        self.assertIsNone(infer(q,c+("1 1 1",)))
        self.assertEqual(balance("Fe2O3 + CO -> Fe + CO2")[1],(1,3,2,3))
