# SPDX-License-Identifier: Apache-2.0
"""Synthetic source-bound polarity and classification tests."""
import unittest

from nanodora.fact_graph import FactGraph, Proposition, graph_query, parse_facts, proposition
from nanodora.semantic_memory import hypotheses, parse_text
from nanodora.predicate_memory import PredicateGraph


SOURCE = (
    "Quartz tiles are a type of rigid plate. "
    "No flexible sheets are rigid plates. "
    "Foam sheets are a kind of flexible sheet. "
    "Unit alpha belongs to the category of quartz tile. "
    "Unit beta is a foam sheet."
)


class RelationPolarityTests(unittest.TestCase):
    def test_negative_membership_from_explicit_disjointness_and_subtypes(self):
        graph = FactGraph(parse_facts("synthetic", SOURCE))
        question = "Which specimen is not a foam sheet?"
        choices = ("Unit alpha", "Unit beta", "Unit gamma")
        ps = tuple(proposition(question, c) for c in choices)
        self.assertEqual(graph_query(ps), "foam sheet classification")
        yes, no, unknown = [graph.prove(p) for p in ps]
        self.assertTrue(yes.supported)
        self.assertFalse(yes.contradicted)
        self.assertTrue(any(f.relation == "disjoint" for f in yes.supported))
        self.assertTrue(all(f.source == "synthetic" for f in yes.supported))
        self.assertFalse(no.supported)
        self.assertTrue(no.contradicted)
        self.assertFalse(unknown.supported)
        self.assertFalse(unknown.contradicted)

    def test_type_of_is_a_class_relation(self):
        graph = FactGraph(parse_facts("synthetic", SOURCE))
        p = proposition("Which material is a type of rigid plate?", "Quartz tiles")
        self.assertEqual(p, Proposition("quartz tile", "subclass", "rigid plate"))
        self.assertTrue(graph.prove(p).supported)

    def test_explicit_negation_and_inverted_yes_no(self):
        graph = FactGraph(parse_facts("synthetic", "Unit omega is not a solid panel."))
        q = "Is Unit omega not a solid panel?"
        self.assertTrue(graph.prove(proposition(q,"Yes")).supported)
        self.assertTrue(graph.prove(proposition(q,"No")).contradicted)
        self.assertTrue(graph.prove(proposition("Which specimen is not a solid panel?", "Unit omega")).supported)
        self.assertIsNone(proposition("Which specimen is not a type of solid panel?", "Unit omega"))
        self.assertIsNone(proposition("Which specimen is not not a solid panel?", "Unit omega"))
        self.assertIsNone(proposition("Which specimen is least likely to be a solid panel?", "Unit omega"))

    def test_absence_scope_and_contradiction(self):
        p=proposition("Which specimen is not a foam sheet?", "Unit alpha")
        only_pos = "Unit alpha is a quartz tile. Quartz tiles are a type of rigid plate."
        self.assertFalse(FactGraph(parse_facts("r",only_pos)).prove(p).supported)
        self.assertFalse(FactGraph(parse_facts("r", "Suppose the setting is fictional. "+SOURCE)).prove(p).supported)
        conditional = only_pos + " If it rains, no rigid plates are flexible sheets."
        self.assertFalse(FactGraph(parse_facts("r",conditional)).prove(p).supported)
        conflict = FactGraph(parse_facts("r",SOURCE+" Unit alpha is a foam sheet.")).prove(p)
        self.assertTrue(conflict.supported)
        self.assertTrue(conflict.contradicted)
        invalid_path = SOURCE + " Unit alpha is not a quartz tile."
        self.assertFalse(FactGraph(parse_facts("r",invalid_path)).prove(p).supported)

    def test_negative_finite_clause_role_binding(self):
        source="Sensor alpha does not detect copper. Sensor beta does detect copper. Sensor alpha does detect iron."
        graph=PredicateGraph(parse_text("synthetic",source),(),())
        for q,answers in (
            ("Which device does not detect copper?",("Sensor alpha","Sensor beta","Sensor gamma")),
            ("Which material does Sensor alpha not detect?",("copper","iron","tin")),
        ):
            ps=hypotheses(q,answers)
            self.assertEqual(len(ps),3)
            self.assertTrue(all(not p.positive for p in ps))
            yes,no,unknown=[graph.prove(p) for p in ps]
            self.assertTrue(yes.supported)
            self.assertTrue(no.contradicted)
            self.assertFalse(unknown.supported or unknown.contradicted)
        self.assertFalse(hypotheses("Which device does not possibly detect copper?",("Sensor alpha","Sensor beta")))
        self.assertFalse(hypotheses("Which device never detects copper?",("Sensor alpha","Sensor beta")))
        self.assertFalse(hypotheses("Which of the following is not a function of module A?",("flow","pressure")))

    def test_public_api_preserves_candidate_order_independence(self):
        from nanodora import 判断, 支援設定, 文書参照供給器
        from minidora.参照 import 参照記録
        source=参照記録("synthetic","Independent classification",SOURCE,"fixture","independent synthetic source")
        provider=文書参照供給器((source,))
        q="Which specimen is not a foam sheet?"
        for options in (["Unit alpha","Unit beta","Unit gamma"],["Unit gamma","Unit beta","Unit alpha"]):
            result=判断({"問い":q,"候補":options},支援=支援設定(provider))
            self.assertEqual(result["状態"],"COMMIT",result)
            self.assertEqual(result["採用"]["本文"],"Unit alpha")
        unknown=判断({"問い":q,"候補":["Unit gamma","Unit delta"]},支援=支援設定(provider))
        self.assertNotEqual(unknown["状態"],"COMMIT",unknown)


if __name__ == "__main__":
    unittest.main()
