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

if __name__ == "__main__":
    unittest.main()
