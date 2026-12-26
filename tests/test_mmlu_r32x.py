# SPDX-License-Identifier: Apache-2.0
"""Independent philosophical and historical methodology graph witnesses."""
import importlib,sys,unittest
from pathlib import Path
PRO=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(PRO))
GRAPHS=tuple(importlib.import_module(p.stem).G for p in sorted(PRO.glob("mmlu_r32x_*.py")))
class R32AdditionalKnowledgeTests(unittest.TestCase):
    def test_all_independently_declared_concepts(self):
        for g in GRAPHS:
            for c in g.items:
                for k in (0,-1):
                    with self.subTest(domain=g.domain,concept=c.name,variant=k):
                        text="; ".join(v[k] for v in c.criteria)
                        q="Which concept is characterized by "+text+"?"
                        opts=(c.name,"unrelated answer")
                        p=g.infer(q,opts)
                        self.assertIsNotNone(p);self.assertEqual(p[0],0)
                        self.assertEqual(g.infer(q,opts[::-1])[0],1)
                        self.assertIsNone(g.infer(q,(c.name,c.name)))
                        self.assertEqual(g.infer("What is "+c.name+"?",("unrelated answer",text))[0],1)
if __name__=="__main__":unittest.main()
