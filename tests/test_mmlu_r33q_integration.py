# SPDX-License-Identifier: Apache-2.0
"""R33 independent synthetic quantitative cases through the public proof API."""
import importlib
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof

def cases():
    out={}
    for suffix in ("first","second","third","fourth","fifth"):
        out.update(importlib.import_module("test_mmlu_r33q_"+suffix).CASES)
    return out

class R33QuantAudit(unittest.TestCase):
    def test_all_models_public_proof(self):
        for name,cs in cases().items():
            with self.subTest(name=name):
                q,c=cs[0]
                p=find_proof(q,c)
                self.assertIsNotNone(p,(name,q))
                self.assertEqual(p.index,0,(name,p))
                self.assertTrue(verify_proof(q,c,p),(name,p))
    def test_all_models_missing(self):
        for name,cs in cases().items():
            with self.subTest(name=name):
                q,c=cs[0]
                f=importlib.import_module("mmlu_r33q_"+name).infer
                head,tail=q.split(": ",1);body,query=tail.split(". Find ",1)
                fields=body.split(";")
                for i in range(len(fields)):
                    missing=head+": "+";".join(fields[:i]+fields[i+1:])+". Find "+query
                    self.assertIsNone(f(missing,c))
    def test_all_models_cross_conflicts(self):
        data=cases()
        solvers={n:importlib.import_module("mmlu_r33q_"+n).infer for n in data}
        for owner,cs in data.items():
            for q,c in cs:
                with self.subTest(owner=owner,q=q):
                    self.assertEqual([(n,r[0]) for n,f in solvers.items() if (r:=f(q,c)) is not None],[(owner,0)])
if __name__=="__main__":unittest.main()
