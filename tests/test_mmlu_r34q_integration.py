# SPDX-License-Identifier: Apache-2.0
"""Independent R34 quantitative fixtures exercise the public proof path and reject competing solvers."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations

WAVES=("first","second","third","fourth","fifth")
def cases(waves=WAVES):
    out={}
    for suffix in waves:
        group=importlib.import_module("test_mmlu_r34q_"+suffix).CASES
        if set(group)&set(out):raise AssertionError("duplicate model fixture identity")
        out.update(group)
    return out

class R34QuantAudit(unittest.TestCase):
    def check_public(self,wave):
        for name,cs in cases((wave,)).items():
            with self.subTest(name=name):
                q,c=cs[0]
                p=find_proof(q,c)
                self.assertIsNotNone(p,(name,q))
                self.assertEqual(p.index,0,(name,p))
                self.assertTrue(p.rule.startswith("r34_"+name+"_"),(name,p))
                self.assertTrue(verify_proof(q,c,p),(name,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_public_first(self):self.check_public("first")
    def test_public_second(self):self.check_public("second")
    def test_public_third(self):self.check_public("third")
    def test_public_fourth(self):self.check_public("fourth")
    def test_public_fifth(self):self.check_public("fifth")
    def test_all_models_cross_conflicts(self):
        data=cases()
        solvers={n:importlib.import_module("mmlu_r34q_"+n).infer for n in data}
        for owner,cs in data.items():
            for q,c in cs:
                with self.subTest(owner=owner,q=q):
                    self.assertEqual([(n,r[0]) for n,f in solvers.items() if (r:=f(q,c)) is not None],[(owner,0)])
if __name__=="__main__":unittest.main()
