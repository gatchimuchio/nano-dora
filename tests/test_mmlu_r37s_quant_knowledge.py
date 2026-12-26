# SPDX-License-Identifier: Apache-2.0
"""Independent structural and metamorphic tests for mathematical knowledge graphs."""
from pathlib import Path
import importlib,sys,unittest

ROOT=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(ROOT))
MODULES=tuple(sorted(p.stem for p in ROOT.glob("mmlu_r37s_quant_*.py")))
GRAPHS=tuple(importlib.import_module(n).G for n in MODULES)

class QuantR37Knowledge(unittest.TestCase):
    def test_declarations_sibling_discrimination_and_relations(self):
        self.assertEqual(len(GRAPHS),12)
        self.assertEqual(sum(len(g.items) for g in GRAPHS),252)
        self.assertEqual(sum(len(c.relations) for g in GRAPHS for c in g.items),504)
        from mmlu_concept_graph import _BLOCK
        for g in GRAPHS:
            for c in g.items:
                with self.subTest(graph=g.domain,concept=c.name):
                    self.assertTrue(c.parents)
                    self.assertEqual(g.resolve(c.name),c.name)
                    self.assertEqual(len(c.criteria),2)
                    a,b=(group[0] for group in c.criteria)
                    statement=", ".join((a,b))
                    choices=(c.name,*(t.name for t in g.items if t is not c))
                    q="Which concept is characterized by "+statement+"?"
                    p=g.infer(q,choices)
                    self.assertIsNotNone(p)
                    self.assertEqual(p[0],0)
                    self.assertEqual(g.infer(q,choices[::-1])[0],len(choices)-1)
                    self.assertIsNone(g.infer(q,(c.name,c.name)))
                    q="What is "+c.name+"?"
                    p=g.infer(q,(statement,"unrelated placeholder"))
                    self.assertIsNotNone(p)
                    self.assertEqual(p[0],0)
                    self.assertEqual(g.infer(q,("unrelated placeholder",statement))[0],1)
                    self.assertIsNone(g.infer(q,(statement,statement)))
                    for rel,target in c.relations:
                        q="What is the "+rel+" of "+c.name+"?"
                        self.assertEqual(g.infer(q,("unrelated placeholder",target))[0],1)
                        self.assertEqual(g.infer(q,(target,"unrelated placeholder"))[0],0)
                        self.assertIsNone(g.infer(q,(target,target)))
                    q="Which concept has "+a+" and has the function of "+b+"?"
                    p=g.infer(q,choices)
                    if _BLOCK.search(a+" "+b):
                        self.assertIsNone(p)
                    else:
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],0)
    def test_global_names(self):
        from mmlu_r36n_kb import kb
        from mmlu_r30n_kb import term
        used=set(kb().nodes)|set(kb().aliases)
        for p in (*ROOT.glob("mmlu_r37s_*.py"),*ROOT.glob("mmlu_r37h_*.py")):
            if p.stem in MODULES or p.stem.endswith("_common"):continue
            mod=importlib.import_module(p.stem)
            if not hasattr(mod,"G"):continue
            for c in (*mod.G.items,*getattr(mod.G,"entities",())):
                used.update(term(n) for n in (c.name,*c.aliases))
        for g in GRAPHS:
            for c in g.items:
                for n in (c.name,*c.aliases):
                    normalized=term(n)
                    self.assertNotIn(normalized,used,(g.domain,c.name))
                    used.add(normalized)
    def test_negative_and_absence(self):
        for g in GRAPHS:
            for c in g.items:
                statement="; ".join(group[0] for group in c.criteria)
                choices=(c.name,"unrelated placeholder")
                self.assertIsNone(g.infer("Which concept is least likely to describe "+statement+"?",choices))
                self.assertIsNone(g.infer("What is the function of entirely unspecified concept?",choices))
    def test_public_proof_representatives(self):
        sys.path.insert(0,str(ROOT.parent/"core-support"))
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for g in GRAPHS:
            with self.subTest(graph=g.domain):
                c=g.items[0]
                statement="; ".join(group[0] for group in c.criteria)
                q="Which concept is characterized by "+statement+"?"
                choices=("unrelated placeholder",c.name)
                p=find_proof(q,choices)
                self.assertIsNotNone(p)
                self.assertEqual(p.index,1)
                self.assertTrue(p.rule.startswith(g.domain),(p,q))
                self.assertTrue(verify_proof(q,choices,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
if __name__=="__main__":unittest.main()
