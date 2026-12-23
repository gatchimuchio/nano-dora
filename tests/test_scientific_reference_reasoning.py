# SPDX-License-Identifier: Apache-2.0
import unittest
from unittest.mock import patch
from collections import Counter
from minidora.参照 import 参照記録, 参照取得診断
from nanodora.reference_reasoning import prove_reference_relations
from nanodora import 判断

def reference(text, id="ref", **kw):
    return 参照記録(id, kw.pop("title", "Synthetic independent reference"), text,
                  kw.pop("origin", "synthetic source"), "test", **kw)

class ScientificReferenceReasoning(unittest.TestCase):
    q = "Which object is a conductor?"
    choices = ("Ceramic", "Copper", "Cotton", "Glass")
    refs = (reference("Copper is a metal. All metals are conductors."),)

    def test_relation_transitivity_and_reordering(self):
        p = prove_reference_relations(self.q, self.choices, self.refs)
        self.assertEqual(p.conclusion, "Copper")
        self.assertEqual(p.index, 1)
        self.assertTrue(all("synthetic source" in t for t in p.trace))
        r = prove_reference_relations(self.q, self.choices[::-1], self.refs)
        self.assertEqual(r.index, 2)
        self.assertEqual(r.trace, p.trace)

    def test_direct_and_derived_evidence_are_distinct(self):
        direct = prove_reference_relations(
            "Which valve controls flow?", ("Valve A", "Valve B"),
            (reference("Valve B controls flow."),))
        self.assertIsNotNone(direct)
        self.assertTrue(direct.direct)
        derived = prove_reference_relations(self.q, self.choices, self.refs)
        self.assertFalse(derived.direct)

    def test_source_definition_operator_roles_and_conflicts(self):
        q = "What is the term for payload mass per unit container volume?"
        choices = ("Index Alpha", "Index Beta", "Index Gamma", "Index Delta")
        refs = (reference("Index Alpha is the ratio of payload mass to container volume.", "ratio"),
                reference("Index Beta is the ratio of container volume to payload mass.", "inverse"))
        proof = prove_reference_relations(q, choices, refs)
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 0)
        self.assertTrue(proof.direct)
        self.assertEqual(proof.law, "source_explicit_definition_relation")
        self.assertIn("ratio of payload mass to container volume", proof.trace[0])
        reverse = prove_reference_relations(q, choices[::-1], refs[::-1])
        self.assertEqual(reverse.index, 3)
        self.assertEqual(reverse.trace, proof.trace)
        self.assertIsNone(prove_reference_relations(q, choices, refs[1:]))
        self.assertIsNone(prove_reference_relations(q, choices, refs + (
            reference("Index Gamma is the ratio of payload mass to container volume.", "rival"),)))
        self.assertIsNone(prove_reference_relations(q, choices, refs + (
            reference("Index Alpha is not defined as ratio of payload mass to container volume.", "refute"),)))
        self.assertIsNone(prove_reference_relations(q, choices, (
            reference("Index Alpha is the ratio of payload mass to container volume when heated."),)))
        self.assertIsNone(prove_reference_relations(q, choices, (
            reference("Index Alpha is the ratio of payload mass to container volume.", title="Synthetic answer key"),)))

    def test_source_definition_via_standard_public_api(self):
        result = 判断({
            "問い": "What is the term for payload mass per unit container volume?",
            "候補": ["Index Alpha", "Index Beta", "Index Gamma", "Index Delta"],
            "資料": [
                {"識別子": "ratio", "本文": "Index Alpha is the ratio of payload mass to container volume."},
                {"識別子": "inverse", "本文": "Index Beta is the ratio of container volume to payload mass."},
            ],
        }, 科学モジュール=True)
        self.assertEqual(result["状態"], "COMMIT")
        self.assertEqual(result["採用"]["本文"], "Index Alpha")

    def test_ground_rule_closure_and_scope(self):
        q = "Which conclusion follows from the facts?"
        choices = ("Sample is conductive", "Sample is porous", "Sample is cold", "Sample is dry")
        rules = reference("If sample has ions and sample is molten, then sample is conductive.", "rule")
        ions = reference("Sample has ions.", "ions")
        molten = reference("Sample is molten.", "molten")
        proof = prove_reference_relations(q, choices, (rules, ions, molten))
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 0)
        self.assertEqual(proof.law, "source_explicit_ground_rule_closure")
        self.assertFalse(proof.direct)
        self.assertEqual(len(proof.trace), 3)
        reverse = prove_reference_relations(q, choices[::-1], (molten, ions, rules))
        self.assertEqual(reverse.index, 3)
        self.assertEqual(reverse.trace, proof.trace)
        self.assertIsNone(prove_reference_relations(q, choices, (rules, ions)))
        self.assertIsNone(prove_reference_relations(q, choices, (
            rules, ions, molten, reference("Sample is not molten.", "conflict"))))
        self.assertIsNone(prove_reference_relations(q, choices, (
            rules, ions, molten, reference("Sample is not conductive.", "refute"))))
        self.assertIsNone(prove_reference_relations(q, choices, (
            rules, ions, molten, reference("Sample is porous.", "rival"))))

    def test_ground_rule_via_public_api(self):
        result = 判断({
            "問い": "Which conclusion follows from the facts?",
            "候補": ["Sample is conductive", "Sample is porous", "Sample is cold", "Sample is dry"],
            "資料": [
                {"識別子": "rule", "本文": "If sample has ions and sample is molten, then sample is conductive."},
                {"識別子": "ions", "本文": "Sample has ions."},
                {"識別子": "molten", "本文": "Sample is molten."},
            ],
        }, 科学モジュール=True)
        self.assertEqual(result["状態"], "COMMIT")
        self.assertEqual(result["採用"]["本文"], "Sample is conductive")
        self.assertEqual(result["科学計算根拠"]["law"], "source_explicit_ground_rule_closure")

    def test_missing_ambiguous_and_conflicting_observations(self):
        self.assertIsNone(prove_reference_relations(self.q, self.choices, (reference("Copper is a metal."),)))
        self.assertIsNone(prove_reference_relations(self.q, self.choices, self.refs+(reference("Glass is a conductor.", "r2"),)))
        self.assertIsNone(prove_reference_relations(self.q, self.choices, self.refs+(reference("Copper is not a conductor.", "r2"),)))

    def test_source_boundary(self):
        for refs in (
            (reference(self.q+" Copper is a conductor."),),
            (reference("Copper is a conductor.", title="Example answer key"),),
            (reference("Copper is a conductor.", 時点="2025"),),
            (reference("Copper is a conductor.", id="x"), reference("Copper is a conductor.", id="x", origin="different")),
        ):
            self.assertIsNone(prove_reference_relations(self.q, self.choices, refs))

    def test_public_api_source_proof(self):
        result=判断({"問い":self.q,"候補":list(self.choices),"資料":[{"識別子":"ref","本文":self.refs[0].内容,"出典":"synthetic source"}]},科学モジュール=True)
        self.assertEqual(result["状態"], "COMMIT")
        self.assertEqual(result["採用"]["本文"], "Copper")
        self.assertEqual(result["科学計算根拠"]["value_kind"], "reference")
        self.assertTrue(result["科学計算根拠"]["law"].startswith("source_explicit_"))

    def test_live_api_prefers_verified_relation_over_overlap(self):
        class IndependentProvider:
            並列安全=False
            診断内再試行=True
            名称="synthetic-provider"
            def __init__(self, question):
                self.status=Counter()
                self.children=Counter()
                self.blocked=0
            def 検索診断(self, query, limit=8):
                self.status["取得"]+=1
                # Distractor mentions are not factual propositions.
                refs=(reference("Copper is a metal. All metals are conductors. "
                                "Glass ceramic cotton conductor. Glass ceramic cotton conductor."),)
                return refs, 参照取得診断(query,self.名称,"取得",1)
            def 検索(self, query, limit=8):
                return self.検索診断(query,limit)[0]
        with patch("nanodora.live_science.LiveScientificReferences",IndependentProvider):
            result=判断({"問い":self.q,"候補":list(self.choices)},科学モジュール=True,科学外部参照=True)
        self.assertEqual(result["状態"], "COMMIT")
        self.assertEqual(result["採用"]["本文"], "Copper")
        self.assertEqual(result["科学計算根拠"]["value_kind"], "reference")
        self.assertGreater(result["科学外部参照観測"]["final_refs"], 0)

class ScientificPerturbationReasoning(unittest.TestCase):
    q = "What happens to flow resistance if membrane pressure increases?"
    options = ("Flow resistance decreases", "Flow resistance increases",
               "Flow resistance remains unchanged")
    first = reference("An increase in membrane pressure leads to a decrease in valve opening.", "input")
    second = reference("A decrease in valve opening causes an increase in flow resistance.", "response")

    def test_signed_mechanism_join_and_order(self):
        proof = prove_reference_relations(self.q, self.options, (self.first, self.second))
        self.assertIsNotNone(proof)
        self.assertEqual(proof.index, 1)
        self.assertEqual(proof.law, "source_explicit_qualitative_perturbation")
        self.assertFalse(proof.direct)
        self.assertEqual(len(proof.trace), 2)
        self.assertIn("valve opening", proof.trace[0])
        r = prove_reference_relations(self.q, self.options[::-1], (self.second,self.first))
        self.assertEqual((r.conclusion,r.trace), (proof.conclusion,proof.trace))
        # Reversed perturbation, mismatched intermediate direction, and
        # missing intermediate evidence cannot establish the same conclusion.
        self.assertIsNone(prove_reference_relations(self.q.replace("increases?", "decreases?"),
                                                  self.options, (self.first,self.second)))
        self.assertIsNone(prove_reference_relations(self.q,self.options,(self.first,)))
        self.assertIsNone(prove_reference_relations(self.q,self.options,(self.first,
            reference("Increasing valve opening increases flow resistance.","other"))))

    def test_grammatical_paraphrases_and_response_fragments(self):
        q = "If coolant viscosity rises, what happens to pumping power?"
        choices = ("Increases", "Decreases", "Remains unchanged")
        samples = (
            "When coolant viscosity increases, pumping power increases.",
            "Pumping power rises if coolant viscosity increases.",
            "Increasing coolant viscosity increases pumping power.",
            "An increase in pumping power is caused by a rise in coolant viscosity.",
            "An increase in pumping power results from an increase in coolant viscosity.",
        )
        for s in samples:
            with self.subTest(s=s):
                proof=prove_reference_relations(q,choices,(reference(s),))
                self.assertIsNotNone(proof)
                self.assertEqual(proof.conclusion, "Increases")
                self.assertTrue(proof.direct)

    def test_denials_conflicts_and_scope_do_not_license_proof(self):
        for text in (
            "A decrease in valve opening causes a decrease in flow resistance.",
            "A decrease in valve opening does not cause an increase in flow resistance.",
            "If valve opening decreases, flow resistance does not increase.",
            "Increasing membrane pressure increases valve opening.",
        ):
            self.assertIsNone(prove_reference_relations(self.q,self.options,
                (self.first,self.second,reference(text,"conflict"))))
        for text in (
            "A decrease in valve opening is associated with an increase in flow resistance.",
            "A decrease in valve opening is required for an increase in flow resistance.",
            "A decrease in valve opening may cause an increase in flow resistance.",
            "When valve opening decreases, flow resistance increases only at high temperatures.",
            "Unless valve opening decreases, flow resistance increases.",
            "A decrease in valve opening causes an increase in flow resistance and temperature.",
        ):
            self.assertIsNone(prove_reference_relations(self.q,self.options,
                (self.first,reference(text,"not_proof"))))
        denied = reference("A decrease in valve opening does not cause an increase in flow resistance.")
        self.assertIsNone(prove_reference_relations(self.q,self.options,(self.first,denied)))
        self.assertIsNone(prove_reference_relations(self.q,self.options,(self.first,
            reference(self.second.内容,title="Synthetic answer key"))))

    def test_generalizes_to_independent_variables(self):
        q="What happens to expression of Z when activity of M decreases?"
        options=("Expression of Z increases","Expression of Z decreases",
                 "Expression of Z remains unchanged")
        p=prove_reference_relations(q,options,(
            reference("Decreasing activity of M increases abundance of R.","m"),
            reference("An increase in abundance of R reduces expression of Z.","r")))
        self.assertIsNotNone(p)
        self.assertEqual(p.conclusion,options[1])
        # Abundance, activity and expression remain distinct state variables.
        self.assertIsNone(prove_reference_relations(q,options,(
            reference("Decreasing activity of M increases abundance of R.","m"),
            reference("An increase in activity of R reduces expression of Z.","r"))))

    def test_perturbation_via_standard_public_api(self):
        result=判断({"問い":self.q,"候補":list(self.options),"資料":[
            {"識別子":r.識別子,"本文":r.内容,"出典":"synthetic source"}
            for r in (self.first,self.second)]},科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],self.options[1])
        self.assertEqual(result["科学計算根拠"]["law"],"source_explicit_qualitative_perturbation")

if __name__ == "__main__":
    unittest.main()
