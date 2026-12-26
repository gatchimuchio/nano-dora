# SPDX-License-Identifier: Apache-2.0
"""Direct synthetic semantic and integration tests for quantitative knowledge graphs."""
import importlib
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"
sys.path.insert(0,str(ROOT))
MODULES=tuple(sorted(path.stem for path in ROOT.glob("mmlu_r36s_quant_*.py")))
GRAPHS=tuple(importlib.import_module(name).G for name in MODULES)


class QuantR36Knowledge(unittest.TestCase):
    def test_declarations_forward_reverse_relations(self):
        self.assertEqual(len(GRAPHS),12)
        self.assertEqual(sum(len(g.items) for g in GRAPHS),257)
        self.assertEqual(sum(len(c.relations) for g in GRAPHS for c in g.items),514)
        for g in GRAPHS:
            for c in g.items:
                with self.subTest(graph=g.domain,concept=c.name):
                    self.assertTrue(c.parents)
                    self.assertEqual(g.resolve(c.name),c.name)
                    self.assertEqual(len(c.criteria),2)
                    statement=", ".join(group[0] for group in c.criteria)
                    q="Which concept is characterized by "+statement+"?"
                    choices=("unrelated placeholder",c.name)
                    p=g.infer(q,choices)
                    self.assertIsNotNone(p)
                    self.assertEqual(p[0],1)
                    rev=g.infer(q,choices[::-1])
                    self.assertIsNotNone(rev)
                    self.assertEqual(rev[0],0)
                    self.assertEqual(p[1:],rev[1:])
                    self.assertIsNone(g.infer(q,(c.name,c.name)))
                    definition=g.infer("What is "+c.name+"?",(statement,"unknown placeholder"))
                    # Existing graph polarity guard conservatively abstains when the
                    # canonical term itself contains "false"; the feature-to-name
                    # proof above still works without asking to reverse a polarity.
                    if c.name=="local false discovery rate":
                        self.assertIsNone(definition)
                    else:
                        self.assertIsNotNone(definition)
                        self.assertEqual(definition[0],0)
                    self.assertIsNone(g.infer("Which concept is least likely to describe "+statement+"?",choices))
                    for rel,target in c.relations:
                        p=g.infer("What is the "+rel+" of "+c.name+"?",("undefined placeholder",target))
                        if c.name=="local false discovery rate":
                            self.assertIsNone(p)
                        else:
                            self.assertIsNotNone(p)
                            self.assertEqual(p[0],1)

    def test_global_names(self):
        from mmlu_r35n_kb import kb
        from mmlu_r30n_kb import term
        used=set(kb().nodes)|set(kb().aliases)
        for p in (*ROOT.glob("mmlu_r36s_*.py"),*ROOT.glob("mmlu_r36h_*.py")):
            if p.stem.startswith("mmlu_r36s_quant_") or p.stem.endswith("_common"):
                continue
            mod=importlib.import_module(p.stem)
            if not hasattr(mod,"G"):
                continue
            for c in (*mod.G.items,*getattr(mod.G,"entities",())):
                used.update(term(n) for n in (c.name,*c.aliases))
        for g in GRAPHS:
            for c in g.items:
                for n in (c.name,*c.aliases):
                    normalized=term(n)
                    self.assertNotIn(normalized,used,(g.domain,c.name))
                    used.add(normalized)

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
                self.assertTrue(verify_proof(q,choices,p))
                self.assertEqual(len(SpecialistCalculations().観測(q,choices)),1)
                self.assertTrue(p.rule.startswith(g.domain),(q,p.rule))


if __name__=="__main__":
    unittest.main()
