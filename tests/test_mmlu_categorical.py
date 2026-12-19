from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_categorical import infer,_models
from mmlu_pro_proof import find_proof,verify_proof

class CategoricalTests(unittest.TestCase):
    def test_all_region_models(self):
        self.assertEqual(_models("aaa",1,True)[1],0)
        self.assertGreater(_models("aaa",2,True)[1],0)
        self.assertGreater(_models("aai",1,True)[1],0)
        self.assertEqual(_models("eae",1,True)[1],0)
        q="Under the Boolean interpretation, which of the following categorical syllogisms is valid?"
        c=("AAA-2","AAA-1","AAI-1","EEE-3")
        self.assertEqual(infer(q,c)[0],1)
        p=find_proof(q,c)
        self.assertIsNotNone(p)
        self.assertTrue(verify_proof(q,c,p))
        self.assertIsNone(infer(q,c+("EAE-1",)))
        self.assertIsNone(infer("Which categorical syllogism is valid?",c))
    def test_single(self):
        self.assertEqual(infer("Assuming no existential import, is AAI-1 valid?",("Yes","No"))[0],1)
