# SPDX-License-Identifier: Apache-2.0
"""Independent R33 synthetic questions reach the unchanged proof API."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from mmlu_r33_graphs import GRAPHS_R33
from test_mmlu_r33n import CASES
class R33Integration(unittest.TestCase):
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
    def test_registry_identity(self):
        from collections import defaultdict
        from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
        from mmlu_r30_graphs import GRAPHS_R30
        from mmlu_r31_graphs import GRAPHS_R31
        from mmlu_r32_graphs import GRAPHS_R32
        from mmlu_r30n_kb import term
        names=set();aliases=defaultdict(set)
        def observe(gs,check):
            for g in gs:
                for kind,items in (("concept",g.items),("entity",getattr(g,"entities",()))):
                    for c in items:
                        n=term(c.name)
                        if check:self.assertNotIn((kind,n),names,(g.domain,n))
                        names.add((kind,n))
                        for a in (c.name,*c.aliases):
                            a=term(a)
                            if check:self.assertTrue(not aliases[a] or aliases[a]=={n},(g.domain,a,n,aliases[a]))
                            aliases[a].add(n)
        observe((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31,*GRAPHS_R32),False)
        observe(GRAPHS_R33,True)
if __name__=="__main__":unittest.main()
