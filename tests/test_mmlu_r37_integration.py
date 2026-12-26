# SPDX-License-Identifier: Apache-2.0
"""Independent public proof representatives and exact knowledge identity regression."""
from pathlib import Path
import sys,unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/"benchmarks/mmlu-pro"),str(ROOT/"benchmarks/core-support")]
from mmlu_pro_proof import find_proof,verify_proof
from specialist_module import SpecialistCalculations
from test_mmlu_r37n import CASES
class R37Integration(unittest.TestCase):
    def test_public_representatives(self):
        # Select one independently constructed test per newly implemented formal family.
        for i in (0,9,16,25,35,43,50,52,55,63,73):
            name,q,c=CASES[i]
            with self.subTest(name=name):
                p=find_proof(q,c)
                self.assertIsNotNone(p,q);self.assertEqual(p.index,0,p);self.assertIn("r37",p.rule)
                self.assertTrue(verify_proof(q,c,p));self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
    def test_public_alias_representatives(self):
        from mmlu_r37_graphs import GRAPHS_R37
        for alias in ("__get__","row_number()","locksupport.park()"):
            rows=[(g,c) for g in GRAPHS_R37 for c in g.items if alias in c.aliases]
            self.assertEqual(len(rows),1,alias)
            g,c=rows[0]
            q="Which concept is characterized by "+"; ".join(a[0] for a in c.criteria)+"?"
            choices=(alias,"unrelated synthetic alternative")
            p=find_proof(q,choices)
            self.assertIsNotNone(p);self.assertEqual(p.index,0);self.assertTrue(p.rule.startswith(g.domain));self.assertTrue(verify_proof(q,choices,p))
            self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
    def test_registry_identity(self):
        from collections import defaultdict
        from mmlu_ontology_registry import GRAPHS,NEW_GRAPHS
        import importlib
        from mmlu_r37_graphs import GRAPHS_R37
        from mmlu_r30n_kb import term
        previous=(*GRAPHS,*NEW_GRAPHS,*(g for r in range(30,37) for g in getattr(importlib.import_module(f"mmlu_r{r}_graphs"),f"GRAPHS_R{r}")))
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
        observe(previous,False);observe(GRAPHS_R37,True)
    def test_graph_routing(self):
        from mmlu_r37_graphs import GRAPHS_R37,GRAPH_READERS
        from mmlu_r37_graph_router import selected_graph_readers
        for g,f in zip(GRAPHS_R37,GRAPH_READERS):
            for c in (*g.items,*getattr(g,"entities",())):
                for x in (c.name,*c.aliases):
                    self.assertIn(f,selected_graph_readers("What is "+x+"?",("unknown a","unknown b")))
                    self.assertIn(f,selected_graph_readers("Which answer applies?",(x,"unknown b")))
    def test_scientific_standard_aliases(self):
        from mmlu_r37_graphs import GRAPHS_R37
        from mmlu_r37_graph_router import selected_graph_readers
        for g in GRAPHS_R37:
            if not g.domain.endswith("_r37"):continue
            for c in g.items:
                stmt="; ".join(x[0] for x in c.criteria)
                for alias in c.aliases:
                    q="Which concept is characterized by "+stmt+"?"
                    a=(alias,"unrelated synthetically constructed response")
                    p=g.infer(q,a)
                    self.assertIsNotNone(p,(g.domain,c.name,alias));self.assertEqual(p[0],0)
                    self.assertIsNone(g.infer(q,(alias,c.name,"unrelated test")))
                    p=g.infer("What is "+alias+"?",(stmt,"unrelated response"))
                    self.assertIsNotNone(p,(g.domain,c.name,alias));self.assertEqual(p[0],0)
                    self.assertIn(g.infer,selected_graph_readers(q,a))
    def test_index_semantics(self):
        from mmlu_r37n_indexed_view import IndexedView
        from mmlu_r32n_kb import View
        from mmlu_r36h_auction_mechanisms import G as g1
        from mmlu_r36s_quant_graph_inference_theorems import G as g2
        base=View((g1,g2));new=IndexedView((g1,g2))
        for (n,r),vs in base.facts.items():
            for v in vs:self.assertEqual(base.subjects(r,v),new.subjects(r,v))
        for vals in base.parents.values():
            for v in vals:self.assertEqual(base.step(v,"category",True),new.step(v,"category",True))
        for n,rs in base.concepts.items():
            for _,c in rs:
                d="; ".join(a[0] for a in c.criteria)
                choices=(n,)
                self.assertEqual(set(base.diagnostic(d,choices)),set(new.diagnostic(d,choices)))
if __name__=="__main__":unittest.main()
