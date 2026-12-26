# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic structural and metamorphic R37 science checks."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(ROOT))
MODULES=tuple(sorted(p.stem for p in ROOT.glob("mmlu_r37s_*.py") if not p.stem.startswith("mmlu_r37s_quant_")))
GRAPHS=tuple(importlib.import_module(name).G for name in MODULES)

class ScienceR37Knowledge(unittest.TestCase):
    def test_all_definitions_siblings_and_relations(self):
        from mmlu_concept_graph import _BLOCK
        seen=set()
        for graph in GRAPHS:
            for concept in graph.items:
                with self.subTest(graph=graph.domain,concept=concept.name):
                    self.assertNotIn(concept.name,seen)
                    seen.add(concept.name)
                    self.assertEqual(graph.resolve(concept.name),concept.name)
                    self.assertTrue(concept.parents)
                    self.assertEqual(len(concept.criteria),2)
                    parts=[c[0] for c in concept.criteria]
                    other=tuple(c.name for c in graph.items if c is not concept)
                    statement="; ".join(parts)
                    q="Which concept best describes "+statement+"?"
                    choices=(concept.name,*other)
                    p=graph.infer(q,choices)
                    self.assertIsNotNone(p)
                    self.assertEqual(p[0],0)
                    self.assertEqual(graph.infer(q,choices[::-1])[0],len(choices)-1)
                    self.assertIsNone(graph.infer(q,(concept.name,concept.name)))
                    p=graph.infer("What is "+concept.name+"?",(statement,"unrelated placeholder"))
                    self.assertIsNotNone(p)
                    self.assertEqual(p[0],0)
                    self.assertEqual(len(concept.relations),2)
                    for relation,target in concept.relations:
                        q="What is the "+relation+" of "+concept.name+"?"
                        p=graph.infer(q,("unrelated placeholder",target))
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        self.assertIsNone(graph.infer(q,(target,target)))
                    a,b=parts
                    # Negative guards intentionally abstain on ambiguous scope.
                    q="Which concept has "+a+" and has the function of "+b+"?"
                    p=graph.infer(q,(concept.name,*other))
                    if _BLOCK.search(a+" "+b):
                        self.assertIsNone(p)
                    else:
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],0)
        self.assertGreaterEqual(len(seen),1000)
        self.assertGreaterEqual(len(GRAPHS),65)

    def test_global_names(self):
        from mmlu_r36n_kb import kb
        from mmlu_r30n_kb import term
        used=set(kb().nodes)|set(kb().aliases)
        others=tuple(importlib.import_module(p.stem).G for p in sorted(ROOT.glob("mmlu_r37[hs]_*.py")) if p.stem not in MODULES and not p.stem.endswith("_common"))
        for graph in others:
            for c in (*graph.items,*getattr(graph,"entities",())):
                used.update(term(n) for n in (c.name,*c.aliases))
        for graph in GRAPHS:
            for c in graph.items:
                for name in (c.name,*c.aliases):
                    n=term(name)
                    self.assertNotIn(n,used,(graph.domain,c.name,name))
                    used.add(n)

    def test_negative_scope_and_absence(self):
        for graph in GRAPHS:
            for c in graph.items[:5]:
                with self.subTest(graph=graph.domain,concept=c.name):
                    statement="; ".join(group[0] for group in c.criteria)
                    self.assertIsNone(graph.infer("Which concept is least likely to describe "+statement+"?",(c.name,"unrelated placeholder")))
                    self.assertIsNone(graph.infer("Which concept best describes a proposition that is not true: "+statement+"?",(c.name,"unrelated placeholder")))
                    self.assertIsNone(graph.infer("What is the function of arbitrary unspecified entity?",(c.name,"unrelated placeholder")))

    def test_public_proof_representatives(self):
        sys.path.insert(0,str(ROOT.parent/"core-support"))
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for graph in GRAPHS:
            with self.subTest(graph=graph.domain):
                concept=graph.items[0]
                statement="; ".join(group[0] for group in concept.criteria)
                q="Which concept is characterized by "+statement+"?"
                choices=("unrelated placeholder",concept.name)
                p=find_proof(q,choices)
                self.assertIsNotNone(p,(graph.domain,q))
                self.assertEqual(p.index,1,(graph.domain,q,p))
                self.assertTrue(p.rule.startswith(graph.domain),(graph.domain,q,p.rule))
                self.assertTrue(verify_proof(q,choices,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)

if __name__=="__main__":unittest.main()
