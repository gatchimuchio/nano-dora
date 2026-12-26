# SPDX-License-Identifier: Apache-2.0
"""Structural and metamorphic verification on synthetic scientific concepts."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(ROOT))
MODULES=tuple(sorted(path.stem for path in ROOT.glob("mmlu_r30s_*.py")
                     if path.stem!="mmlu_r30s_common"))
GRAPHS=tuple(importlib.import_module(name).G for name in MODULES)

class ScienceR30Knowledge(unittest.TestCase):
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
        self.assertGreaterEqual(count,1500)

    def test_negation_and_absence(self):
        for graph in GRAPHS:
            for c in graph.items[:5]:
                statement=", ".join(group[0] for group in c.criteria)
                self.assertIsNone(graph.infer("Which concept best describes hypothetical claims that are not true: "+statement+"?",(c.name,"random alternative")))
                self.assertIsNone(graph.infer("What is the function of an unspecified hypothetical unknown structure?",(c.name,"random alternative")))
                self.assertIsNone(graph.infer("Which concept is least likely to describe "+statement+"?",(c.name,"random alternative")))

    def test_independent_examples(self):
        cases=[
            ("cell_biology","What is the function of kinesin?",("recycle cellular components","move cargo along microtubules","form coated transport vesicles"),1),
            ("protein_science","Which protein modification is characterized by transfer of acetyl group, acetyltransferase catalysis?",("lipidation","acetylation","phosphorylation"),1),
            ("microbiology","Which microbial oxygen class requires oxygen for growth but grows below atmospheric oxygen level?",("obligate anaerobe","microaerophile","facultative anaerobe"),None),
            ("microbiology","Which microbial oxygen class is characterized by needs oxygen, low oxygen concentration?",("obligate anaerobe","microaerophile","facultative anaerobe"),1),
            ("molecular_methods","Which microscopy method is characterized by spatial pinhole and optical sectioning?",("scanning electron microscopy","confocal microscopy","brightfield microscopy"),1),
            ("evolution_systematics","Which phylogenetic group is characterized by contains common ancestor, all descendants included?",("paraphyletic group","monophyletic group","polyphyletic group"),1),
        ]
        for mod,q,choices,expected in cases:
            with self.subTest(mod=mod,q=q):
                p=importlib.import_module("mmlu_r30s_"+mod).infer(q,choices)
                if expected is None:self.assertIsNone(p)
                else:self.assertEqual(p[0],expected)

if __name__=="__main__":unittest.main()
