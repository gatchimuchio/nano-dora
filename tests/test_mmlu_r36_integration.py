# SPDX-License-Identifier: Apache-2.0
"""All R36 cross-domain synthetic cases use the established proof API."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from test_mmlu_r36n import CASES
class R36Integration(unittest.TestCase):
    def test_natural_cross_domain(self):
        for name,q,c in CASES:
            with self.subTest(name=name,q=q):
                p=find_proof(q,c);self.assertIsNotNone(p,q);self.assertEqual(p.index,0,p);self.assertIn("r36",p.rule)
                self.assertTrue(verify_proof(q,c,p));self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_registry_identity(self):
        from collections import defaultdict
        from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
        from mmlu_r30_graphs import GRAPHS_R30
        from mmlu_r31_graphs import GRAPHS_R31
        from mmlu_r32_graphs import GRAPHS_R32
        from mmlu_r33_graphs import GRAPHS_R33
        from mmlu_r34_graphs import GRAPHS_R34
        from mmlu_r35_graphs import GRAPHS_R35
        from mmlu_r36_graphs import GRAPHS_R36
        from mmlu_r30n_kb import term
        names=set();aliases=defaultdict(set)
        def observe(gs,check):
            for g in gs:
                for kind,cs in (("concept",g.items),("entity",getattr(g,"entities",()))):
                    for c in cs:
                        n=term(c.name)
                        if check:self.assertNotIn((kind,n),names,(g.domain,n))
                        names.add((kind,n))
                        for a in (c.name,*c.aliases):
                            a=term(a)
                            if check:self.assertTrue(not aliases[a] or aliases[a]=={n},(g.domain,a,n,aliases[a]))
                            aliases[a].add(n)
        observe((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31,*GRAPHS_R32,*GRAPHS_R33,*GRAPHS_R34,*GRAPHS_R35),False)
        observe(GRAPHS_R36,True)
if __name__=="__main__":unittest.main()
