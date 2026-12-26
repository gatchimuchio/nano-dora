# SPDX-License-Identifier: Apache-2.0
"""Structural and metamorphic verification on synthetic scientific concepts."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(ROOT))
MODULES=tuple(sorted(path.stem for path in ROOT.glob("mmlu_r36s_*.py")
                     if path.stem!="mmlu_r36s_common" and not path.stem.startswith("mmlu_r36s_quant_")))
GRAPHS=tuple(importlib.import_module(name).G for name in MODULES)

class ScienceR36Knowledge(unittest.TestCase):
    def test_declarations_and_forward_reverse(self):
        names={}
        count=0
        for graph in GRAPHS:
            for concept in graph.items:
                with self.subTest(graph=graph.domain,concept=concept.name):
                    self.assertNotIn(concept.name,names)
                    names[concept.name]=graph.domain
                    self.assertTrue(concept.parents)
                    self.assertTrue(concept.relations)
                    self.assertEqual(graph.resolve(concept.name),concept.name)
                    for alias in concept.aliases:
                        self.assertEqual(graph.resolve(alias),concept.name)
                    for idx in (0,-1):
                        statement=", ".join(group[idx] for group in concept.criteria)
                        q="Which concept best describes "+statement+"?"
                        choices=("entirely unrelated placeholder",concept.name)
                        p=graph.infer(q,choices)
                        self.assertIsNotNone(p)
                        self.assertEqual(p[0],1)
                        swapped=graph.infer(q,choices[::-1])
                        self.assertEqual(swapped[0],0)
                        self.assertEqual(p[1:],swapped[1:])
                        self.assertIsNone(graph.infer(q,(concept.name,concept.name)))
                        definition=graph.infer("What is "+concept.name+"?",(statement,"unknown placeholder"))
                        self.assertIsNotNone(definition)
                        self.assertEqual(definition[0],0)
                        count+=5
                    for relation,target in concept.relations:
                        # Relation predicates may be multiple-valued; either
                        # exactly one matching choice, or explicit ambiguity.
                        if relation in {"function","location","source","product","effect","cause","component","target","input","characteristic","direction","carrier","stimulus","opposite","unit"}:
                            q="What is the "+relation+" of "+concept.name+"?"
                            p=graph.infer(q,("undefined placeholder",target))
                            self.assertIsNotNone(p)
                            self.assertEqual(p[0],1)
                            count+=2
        self.assertGreaterEqual(count,1800)
        self.assertGreaterEqual(len(names),1146)
        self.assertGreaterEqual(len(GRAPHS),52)

    def test_global_names(self):
        from mmlu_r35n_kb import kb
        from mmlu_r30n_kb import term
        used=set(kb().nodes)|set(kb().aliases)
        for graph in GRAPHS:
            for c in graph.items:
                for name in (c.name,*c.aliases):
                    n=term(name)
                    self.assertNotIn(n,used,(graph.domain,c.name,name))
                    used.add(n)

    def test_negation_and_absence(self):
        for graph in GRAPHS:
            for c in graph.items[:5]:
                statement=", ".join(group[0] for group in c.criteria)
                self.assertIsNone(graph.infer("Which concept best describes hypothetical claims that are not true: "+statement+"?",(c.name,"random alternative")))
                self.assertIsNone(graph.infer("What is the function of an unspecified hypothetical unknown structure?",(c.name,"random alternative")))
                self.assertIsNone(graph.infer("Which concept is least likely to describe "+statement+"?",(c.name,"random alternative")))

    def test_public_proof_representatives(self):
        sys.path.insert(0,str(ROOT.parent/"core-support"))
        from mmlu_pro_proof import find_proof,verify_proof
        from specialist_module import SpecialistCalculations
        for graph in GRAPHS:
            with self.subTest(graph=graph.domain):
                concept=graph.items[0]
                statement="; ".join(group[0] for group in concept.criteria)
                q="Which concept is characterized by "+statement+"?"
                c=("unrelated placeholder",concept.name)
                p=find_proof(q,c)
                self.assertIsNotNone(p,(graph.domain,q))
                self.assertEqual(p.index,1,(q,p))
                self.assertTrue(verify_proof(q,c,p),(q,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,c)),1)
                self.assertTrue(p.rule.startswith(graph.domain),(q,p.rule))

if __name__=="__main__":unittest.main()
