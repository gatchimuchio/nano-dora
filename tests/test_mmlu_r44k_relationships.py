# SPDX-License-Identifier: Apache-2.0
"""Synthetic feature/relationship checks only; no evaluation population access."""
import dataclasses
import json
from pathlib import Path
import sys
import unittest
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_r44k_catalog import SOURCES
from mmlu_r44k_relationships import Graph, catalog, graph, infer

class R44Knowledge(unittest.TestCase):
    def check(self, q, choices, expected):
        a = infer(q, choices)
        self.assertIsNotNone(a, q)
        self.assertEqual(a[0], expected, (q, choices, a))
        self.assertEqual(infer(q, tuple(reversed(choices))),
                         (len(choices)-1-expected, *a[1:]))
        trace = json.loads(a[2])
        self.assertIn(trace["domain"], SOURCES)
        self.assertEqual(trace["source_reference"], SOURCES[trace["domain"]][1])
        self.assertTrue(a[1].startswith("r44_knowledge_"))
        return a

    def test_inventory_and_relations(self):
        rows = catalog()
        self.assertEqual(len(rows), 196)
        self.assertEqual(set(Counter(r.domain for r in rows).values()), {14})
        self.assertEqual(sum(len(r.facts) for r in rows), 392)
        for r in rows:
            for role, value in r.facts:
                with self.subTest(subject=r.ident, role=role):
                    choices = ("unrelated synthetic item", value, "invented distractor")
                    self.check(f"What is the {role} of {r.name}?", choices, 1)

    def test_complete_definition_both_directions(self):
        for r in catalog():
            with self.subTest(subject=r.ident):
                desc = "; ".join(g[0] for g in r.features)
                self.check("Which concept describes " + desc + "?",
                           ("unknown synthetic process", r.name, "unrelated concept"), 1)
                self.check("What best describes " + r.name + "?",
                           ("unknown synthetic description", desc, "unrelated description"), 1)

    def test_category_graph_all_records(self):
        for r in catalog():
            with self.subTest(subject=r.ident):
                self.check("Which of the following is an example of " + r.category + "?",
                           ("unknown synthetic entity", r.name, "unrelated entity"), 1)

    def test_inverse_and_conjunction(self):
        for r in catalog():
            for role, value in r.facts:
                if graph().sources(role, value) == {r.ident}:
                    with self.subTest(subject=r.ident, role=role):
                        self.check(f"Which concept has the {role} of {value}?",
                                   (r.name, "invented distractor"), 0)
            (ra, va), (rb, vb) = r.facts
            if graph().sources(ra, va) & graph().sources(rb, vb) == {r.ident}:
                with self.subTest(subject=r.ident, conjunction=True):
                    self.check(f"Which concept has the {ra} of {va} and the {rb} of {vb}?",
                               ("unrelated synthetic item", r.name), 1)

    def test_aliases_and_scope(self):
        self.check("What is the function of an SA node?",
                   ("initiate normal heartbeat rhythm","delay atrioventricular conduction"),0)
        self.check("Which concept is an example of a data structure?",
                   ("red black tree", "Bayes theorem"),0)
        self.check("Which statement about electric dipole moment is correct?",
                   ("The unit of magnetic susceptibility is coulomb meter.",
                    "The unit of electric dipole moment is coulomb meter."),1)
        self.check("What does a strain gauge do?",("measure strain","measure velocity"),0)
        self.check("Which concept targets CD8 positive T cells?",
                   ("MHC class II", "MHC class I"),1)

    def test_all_incomplete_definitions_abstain(self):
        for r in catalog():
            with self.subTest(subject=r.ident):
                self.assertIsNone(infer("Which concept describes "+r.features[0][0]+"?",
                                        (r.name,"unknown synthetic concept")))

    def test_refusal_and_competing_data(self):
        bad = (
            ("What is the function of an unknown concept?",("measure strain","measure velocity")),
            ("What is the function of strain gauge?",("measure strain","measure strain")),
            ("What is not the function of strain gauge?",("measure strain","measure velocity")),
            ("Which concept has the target of marriage eligibility?",("exogamy","endogamy")),
            ("Which of these is a type of speciation mechanism?",("allopatric speciation","sympatric speciation")),
            ("Which term has the unit of pascal?",("normal stress","shear stress")),
            ("Which is a data structure?",("red black tree","unknown")),
            ("Which of the following is an example of data structure?",("red black tree","Bloom filter")),
            ("Which of the following is an example of data structure?",("disjoint set union","union find")),
            ("What is the target of strain gauge in an unknown medical procedure?",("mechanical deformation","velocity")),
            ("Which concept describes not electrical resistance changes as sensing element is deformed; calibrated resistance change indicates strain?",("strain gauge","unrelated concept")),
            ("Which concept describes the first unrelated subject electrical resistance changes as sensing element is deformed; another subject calibrated resistance change indicates strain?",("strain gauge","unrelated concept")),
            ("Which concept describes electrical resistance changes as sensing element is deformed; electrical resistance changes as sensing element is deformed?",("strain gauge","unrelated concept")),
            ("Which statement about electric dipole moment is correct?",("The unit of electric dipole moment is second.","The unit of strain gauge is coulomb meter.")),
            ("What is the opposite of unknown subject?",("measure strain","unrelated entity")),
        )
        for q, choices in bad:
            with self.subTest(q=q, choices=choices):
                self.assertIsNone(infer(q, choices))
        self.assertIsNone(infer("What is the function of strain gauge?",("measure strain","measure velocity"),numeric_only=True))
        self.assertIsNone(infer("x", ("a",)))
        self.assertIsNone(infer(None, ("a","b")))
        self.assertIsNone(infer("x"*1801, ("a","b")))
        self.assertIsNone(infer("x", ("a", 7)))

    def test_conflicted_relation_and_alias(self):
        r = next(r for r in catalog() if r.ident == "strain gauge")
        conflicting = dataclasses.replace(r, facts=(("function","measure strain"),("function","measure speed")))
        g = Graph((conflicting,))
        self.assertIsNone(g.value("strain gauge","function"))
        self.assertEqual(g.sources("function","measure strain"),set())
        other = dataclasses.replace(r, ident="invented second subject", aliases=("strain gauge",))
        with self.assertRaisesRegex(ValueError,"ambiguous alias"):
            Graph((r,other))

if __name__ == "__main__":
    unittest.main()
