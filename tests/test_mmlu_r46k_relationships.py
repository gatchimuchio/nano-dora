# SPDX-License-Identifier: Apache-2.0
"""All R46 written records tested with artificial positive/negative clauses."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"benchmarks"/"mmlu-pro"))
from mmlu_r44k_relationships import catalog as r44_catalog
from mmlu_r45k_catalog import parse_new as r45_catalog
from mmlu_r45k_relationships import graph as r45_graph
from mmlu_r46k_catalog import parse_new,PARENTS
from mmlu_r46k_relationships import graph,infer

UNKNOWN="unrelated synthetic witness xyz"

def assert_proof(test,p,i,ident,rule):
    test.assertIsNotNone(p,(ident,rule))
    test.assertEqual((p[0],p[1]),(i,"r46_knowledge_"+rule))
    trace=json.loads(p[2])
    test.assertEqual(trace["subject"],ident)
    test.assertTrue(trace["source_reference"].startswith("https://"))
    test.assertIn("per-row review not represented",trace["audit_status"])

class AllNewConcepts(unittest.TestCase):
    pass

def concept_case(r):
    def test(self):
        g=graph()
        self.assertEqual(g.known(r.name),r.ident)
        self.assertEqual(len(r.features),2)
        self.assertEqual(len(r.facts),2)
        self.assertTrue(all(g.known(a)==r.ident for a in r.aliases))
        for role,value in r.facts:
            with self.subTest(part="forward",role=role):
                self.assertEqual(g.value(r.ident,role),(r.ident,g.identity(value)))
                q=f"What is the {role} of {r.name}?"
                assert_proof(self,infer(q,[UNKNOWN,value]),1,r.ident,"forward")
                assert_proof(self,infer(q,[value,UNKNOWN]),0,r.ident,"forward")
                self.assertIsNone(infer(q,[UNKNOWN,"unrecorded literal xyz"]))
                self.assertIsNone(infer(q,[value,value]))
            with self.subTest(part="inverse",role=role):
                p=infer(f"Which concept has {role} of {value}?",[UNKNOWN,r.name])
                candidates=g.sources(role,value)
                self.assertIn(r.ident,candidates)
                if len(candidates)==1:
                    assert_proof(self,p,1,r.ident,"inverse")
                else:
                    self.assertIsNone(p)
        desc=" and ".join(group[0] for group in r.features)
        with self.subTest(part="definition"):
            self.assertEqual(len(g.diagnose(desc)),1)
            assert_proof(self,infer(f"Which concept is defined as {desc}?",
                             [UNKNOWN,r.name]),1,r.ident,"identify")
            assert_proof(self,infer(f"What is {r.name}?",[UNKNOWN,desc]),
                         1,r.ident,"definition")
            self.assertIsNone(infer(f"Which concept is defined as {desc} and unrelated xyz?",
                                   [UNKNOWN,r.name]))
            self.assertIsNone(infer(f"Which concept is defined as {r.features[0][0]}?",
                                   [UNKNOWN,r.name]))
        with self.subTest(part="category"):
            self.assertEqual(g.value(r.ident,"category"),(r.ident,g.identity(r.category)))
            assert_proof(self,infer(f"What is the category of {r.name}?",
                               [UNKNOWN,r.category]),1,r.ident,"forward")
            assert_proof(self,infer(f"Which concept is an example of {r.category}?",
                               [UNKNOWN,r.name]),1,r.ident,"category_path")
        with self.subTest(part="conjunction"):
            (a,x),(b,y)=r.facts
            p=infer(f"Which concept has the {a} of {x} and the {b} of {y}?",
                    [UNKNOWN,r.name])
            candidates=g.sources(a,x)&g.sources(b,y)
            if len(candidates)==1:
                assert_proof(self,p,1,r.ident,"conjunction")
            else:
                self.assertIsNone(p)
        with self.subTest(part="negative"):
            self.assertIsNone(infer(f"What is not the characteristic of {r.name}?",
                                    [r.facts[0][1],UNKNOWN]))
            self.assertIsNone(infer(f"What is {r.name}?",[UNKNOWN,desc],numeric_only=True))
    return test

for i,r in enumerate(parse_new()):
    setattr(AllNewConcepts,f"test_{i:04d}_{re.sub('[^a-z0-9]+','_',r.ident)}",concept_case(r))

class GraphInvariants(unittest.TestCase):
    def test_inventory(self):
        new=parse_new();g=graph()
        self.assertEqual(len(new),1153)
        self.assertEqual(len(g.records),len(r44_catalog())+len(r45_catalog())+1153)
        self.assertEqual(len(PARENTS),210)
        self.assertEqual(len(g.new_edges),210)
        self.assertEqual(sum(len(r.facts) for r in new),2306)
        self.assertEqual(len(Counter(r.domain for r in new)),14)
    def test_identifier_disjointness(self):
        prior={a for r in (*r44_catalog(),*r45_catalog()) for a in (r.ident,*r.aliases)}
        new=[a for r in parse_new() for a in (r.ident,*r.aliases)]
        self.assertFalse(set(new)&prior)
        self.assertEqual(len(new),len(set(new)))
    def test_prior_records_identical(self):
        g=graph()
        for r in (*r44_catalog(),*r45_catalog()):
            self.assertEqual(g.by[r.ident],r)
    def test_prior_edges_preserved(self):
        old=r45_graph()
        g=graph()
        self.assertTrue(all(p in g.parents[c] for c,ps in old.parents.items() for p in ps))
    def test_acyclic_unique_category_delta(self):
        old=r45_graph();g=graph()
        self.assertTrue(all(not g._cyclic(n,frozenset()) for n in g.parents))
        self.assertFalse(any(p in old.parents.get(c,()) for c,p in g.new_edges))
        self.assertFalse(set((r.ident,r.category) for r in parse_new())&g.new_edges)
    def test_old_only_not_relabelled(self):
        for r in (r44_catalog()[0],r45_catalog()[0]):
            role,value=r.facts[0]
            self.assertIsNone(infer(f"What is the {role} of {r.name}?",[UNKNOWN,value]))
    def test_ambiguous_classification(self):
        self.assertIsNone(infer("Which concept is an example of cardiac valve?",
                                    ["mitral valve","tricuspid valve"]))
    def test_new_transitive_classification(self):
        assert_proof(self,infer("Which concept is an example of cardiac structure?",
                                  ["mitral valve",UNKNOWN]),0,"mitral valve","category_path")
    def test_mixed_subject_conjunction(self):
        self.assertIsNone(infer("Which concept has the function of limits systolic backflow into right atrium "
                                "and the location of between left atrium and ventricle?",
                                ["mitral valve","tricuspid valve"]))
    def test_unsupported_question_direction(self):
        self.assertIsNone(infer("Which concept is not an example of cardiac valve?",
                                ["mitral valve","semiconservative replication"]))
    def test_bounded_text_and_choices(self):
        self.assertIsNone(infer("q"*1801,["a","b"]))
        self.assertIsNone(infer("What is a cardiac valve?",["a"]*41))
        self.assertIsNone(infer(None,["a","b"]))
    def test_refuses_partial_witness(self):
        self.assertIsNone(infer("Which concept is defined as genetic information changes?",
                                ["point mutation","frameshift mutation"]))
