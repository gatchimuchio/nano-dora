# SPDX-License-Identifier: Apache-2.0
"""End-to-end proof representatives from every R39 quantitative domain."""
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from test_mmlu_r39q_models import CASES, MODELS_BY_LAW, question, options
from mmlu_pro_proof import find_proof, verify_proof
from specialist_module import SpecialistCalculations

class R39QuantPublic(unittest.TestCase):
    def test_all_fourteen_domain_representatives(self):
        self.assertEqual(len(CASES),56)
        names=tuple(CASES)[::4]
        self.assertEqual(len(names),14)
        for law in names:
            model=MODELS_BY_LAW[law];data,values=CASES[law]
            q=question(model,data,next(iter(model.outputs)));c=options(values[0])
            with self.subTest(law=law):
                p=find_proof(q,c)
                self.assertIsNotNone(p,q)
                self.assertEqual(p.index,0,p)
                self.assertTrue(p.rule.startswith("r39_"+law+"_"),p.rule)
                self.assertTrue(verify_proof(q,c,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
if __name__=="__main__":unittest.main()
