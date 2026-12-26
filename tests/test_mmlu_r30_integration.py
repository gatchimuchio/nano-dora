# SPDX-License-Identifier: Apache-2.0
"""Independent R30 synthetic questions reach the unchanged proof API."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from mmlu_r30_graphs import GRAPHS_R30
from test_mmlu_r30n import CASES
class R30Integration(unittest.TestCase):
    def accept(self,q,c,i):
        p=find_proof(q,c)
        self.assertIsNotNone(p,(q,c))
        self.assertEqual(p.index,i,(q,p))
        self.assertTrue(verify_proof(q,c,p),(q,p))
        self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_natural(self):
        for name,q,c,i in CASES:
            with self.subTest(module=name,q=q):
                if i is None:self.assertIsNone(find_proof(q,c))
                else:self.accept(q,c,i)
    def test_every_graph(self):
        for g in GRAPHS_R30:
            with self.subTest(domain=g.domain):
                case=None
                for item in g.items:
                    distractors=[c.name for c in g.items if c.name!=item.name][:2]
                    if len(distractors)<2:continue
                    c=(distractors[0],item.name,distractors[1])
                    q="Which concept is characterized by "+"; ".join(group[0] for group in item.criteria)+"?"
                    p=g.infer(q,c)
                    if p is not None and p[0]==1:
                        case=(q,c,1);break
                self.assertIsNotNone(case,g.domain)
                self.accept(*case)
if __name__=="__main__":unittest.main()
