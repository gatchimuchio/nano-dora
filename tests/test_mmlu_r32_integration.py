# SPDX-License-Identifier: Apache-2.0
"""Independent R32 synthetic questions reach the unchanged proof API."""
import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks"/"mmlu-pro"),str(ROOT/"benchmarks"/"core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from mmlu_r32_graphs import GRAPHS_R32
from test_mmlu_r32n import CASES
class R32Integration(unittest.TestCase):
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
        observe((*GRAPHS,*NEW_GRAPHS,*GRAPHS_R30,*GRAPHS_R31),False)
        observe(GRAPHS_R32,True)
    def test_every_graph(self):
        for g in GRAPHS_R32:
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
                if case is None:
                    for e in getattr(g,"entities",()):
                        for role,fmt in (("location","Where is {} located?"),("creator","Who wrote {}?"),("year","What is the year of {}?"),("genre","What is the genre of {}?")):
                            values=dict(e.facts).get(role,())
                            if len(values)!=1:continue
                            q=fmt.format(e.name);c=("unrelated answer",values[0])
                            p=g.infer(q,c)
                            if p is not None and p[0]==1:case=(q,c,1);break
                        if case is not None:break
                self.assertIsNotNone(case,g.domain)
                self.accept(*case)
if __name__=="__main__":unittest.main()
