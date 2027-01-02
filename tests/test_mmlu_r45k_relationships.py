# SPDX-License-Identifier: Apache-2.0
"""All-record structural/synthetic witness tests; no benchmark materials."""
import json
import re
import sys
from collections import Counter
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"benchmarks"/"mmlu-pro"))
# Standalone staging runs retain R44 as a dependency; integrated runs use the
# single normal source path.
from mmlu_r44k_relationships import catalog as old_catalog, key
from mmlu_r45k_catalog import parse_new, PARENTS, periodic_elements
from mmlu_r45k_relationships import infer, graph

UNKNOWN="unrelated synthetic witness xyz"

def assert_proof(test,p,index,identity,rule=None):
    test.assertIsNotNone(p,(identity,rule))
    test.assertEqual(p[0],index)
    test.assertTrue(p[1].startswith("r45_knowledge_"))
    if rule:
        test.assertEqual(p[1],"r45_knowledge_"+rule)
    trace=json.loads(p[2])
    test.assertEqual(trace["subject"],identity)
    test.assertTrue(trace["source_reference"].startswith("https://"))
    test.assertIn("per-row review not represented",trace["audit_status"])

class OrdinaryRecords(unittest.TestCase):
    pass

def concept_case(record):
    def test(self):
        r=record; g=graph()
        self.assertEqual(g.known(r.name),r.ident)
        for alias in r.aliases:
            self.assertEqual(g.known(alias),r.ident)
        self.assertEqual(len(r.facts),2)
        self.assertEqual(len(r.features),2)
        for role,value in r.facts:
            with self.subTest(part="forward",role=role):
                self.assertEqual(g.value(r.ident,role),(r.ident,g.identity(value)))
                q=f"What is the {role} of {r.name}?"
                assert_proof(self,infer(q,[UNKNOWN,value]),1,r.ident,"forward")
                assert_proof(self,infer(q,[value,UNKNOWN]),0,r.ident,"forward")
                self.assertIsNone(infer(q,[value,value]))
                self.assertIsNone(infer(q,[UNKNOWN,"unrecorded alternative xyz"]))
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
            self.assertIsNone(infer(f"Which concept is defined as {desc} and unknown xyz?",
                                    [UNKNOWN,r.name]))
            p=infer(f"Which concept is defined as {r.features[0][0]}?",[UNKNOWN,r.name])
            self.assertIsNone(p)
        with self.subTest(part="type"):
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

ATOMS=periodic_elements()
ATOM_IDS=frozenset(a[0] for a in ATOMS)
for i,record in enumerate(r for r in parse_new() if r.ident not in ATOM_IDS):
    setattr(OrdinaryRecords,f"test_{i:04d}_{re.sub('[^a-z0-9]+','_',record.ident)}",
            concept_case(record))

class AtomicRecords(unittest.TestCase):
    pass

def atom_case(atom):
    def test(self):
        ident,name,aliases,n,symbol=atom
        d=str(n+1 if n<118 else n-1)
        assert_proof(self,infer(f"What is the atomic number of {name}?",[d,str(n)]),
                     1,ident,"atomic_number")
        assert_proof(self,infer(f"What is the chemical symbol of {name}?",[symbol.lower(),symbol]),
                     1,ident,"atomic_symbol")
        assert_proof(self,infer(f"Which element has atomic number {n}?",[UNKNOWN,name]),
                     1,ident,"atomic_number_inverse")
        assert_proof(self,infer(f"Which element has chemical symbol {symbol}?",[UNKNOWN,name]),
                     1,ident,"atomic_symbol_inverse")
        self.assertIsNone(infer(f"Which element has chemical symbol {symbol.lower()}?",[UNKNOWN,name]))
        self.assertIsNone(infer(f"What is the chemical symbol of {name}?",[symbol,symbol]))
        self.assertIsNone(infer(f"What is the atomic number of {name}?",[str(n),str(n)]))
        for alias in aliases:
            assert_proof(self,infer(f"What is the atomic number of {alias}?",[d,str(n)]),
                         1,ident,"atomic_number")
    return test

for atom in ATOMS:
    setattr(AtomicRecords,f"test_{atom[3]:03d}_{atom[0]}",atom_case(atom))

class GraphInvariants(unittest.TestCase):
    def test_inventory(self):
        g=graph(); new=parse_new()
        self.assertEqual(len(new),1178)
        self.assertEqual(len(g.records),len(old_catalog())+1178)
        self.assertEqual(len(PARENTS),174)
        self.assertEqual(len(ATOM_IDS),118)
        self.assertEqual(sum(len(r.facts) for r in new),2356)
        self.assertEqual(len(Counter(r.domain for r in new)),14)
    def test_alias_disjointness(self):
        old={a for r in old_catalog() for a in (r.ident,*r.aliases)}
        new=[a for r in parse_new() for a in (r.ident,*r.aliases)]
        self.assertEqual(len(set(new)),len(new))
        self.assertFalse(old & set(new))
    def test_no_category_cycles(self):
        g=graph()
        self.assertTrue(all(not g._cyclic(n,frozenset()) for n in g.parents))
    def test_case_sensitive_symbol(self):
        self.assertEqual(infer("What is the chemical symbol of Cobalt?",["CO","Co"])[0],1)
        self.assertIsNone(infer("Which element has chemical symbol CO?",["Cobalt","Carbon"]))
    def test_ambiguous_inverse(self):
        self.assertIsNone(infer("Which concept has characteristic of carboxylic acid derivative connectivity?",
                                ["Ester","Amide"]))
    def test_cross_subject_conjunction(self):
        self.assertIsNone(infer("Which concept has the component of carbonyl bonded to alkoxy oxygen "
                                "and the characteristic of internal carbonyl connectivity?",["Ester","Ketone"]))
    def test_old_only_not_relabelled(self):
        r=old_catalog()[0]; role,value=r.facts[0]
        self.assertIsNone(infer(f"What is the {role} of {r.name}?",[UNKNOWN,value]))
    def test_unbounded_inputs_rejected(self):
        self.assertIsNone(infer("q"*1801,["a","b"]))
        self.assertIsNone(infer("What is the function of mitochondrion?",["a"]*41))
        self.assertIsNone(infer(None,["a","b"]))
    def test_transitive_category_edges(self):
        p=infer("Which concept is an example of machine component?",["spur gear",UNKNOWN])
        assert_proof(self,p,0,"spur gear","category_path")
        self.assertIsNone(infer("Which concept is an example of machine component?",["spur gear","helical gear"]))
    def test_unknown_negative_statement(self):
        self.assertIsNone(infer("Which statement about Ester is incorrect?",
                                ["ester has nitrogen","ester has oxygen"]))
