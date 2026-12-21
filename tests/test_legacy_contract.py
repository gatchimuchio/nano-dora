# SPDX-License-Identifier: Apache-2.0
import unittest
from unittest.mock import patch

from nanodora import 判断
from nanodora._legacy80 import 科学専門能力 as original
from nanodora.legacy_contract import LEGACY80, legacy_result


class LegacyContractTest(unittest.TestCase):
    request = {
        "問い": "A magnetic moment with gyromagnetic ratio gamma sits in a uniform field B. Find its oscillation frequency.",
        "候補": ["gamma * B", "gamma / B", "gamma + B", "B / gamma"],
    }

    def test_restores_canonical_expression_and_uses_hds(self):
        q, choices = self.request["問い"], tuple(self.request["候補"])
        old = original.科学専門能力解決(q, choices)
        self.assertEqual((old.index, old.value), (0, "gamma B"))
        self.assertEqual(legacy_result(q, choices)[:4], (0, old.solver, old.value, "legacy-expression"))
        on = 判断(self.request, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(on["状態"], "COMMIT")
        self.assertEqual(on["採用"]["本文"], choices[0])
        self.assertIn(f"MINIDORA80:{LEGACY80}", on["科学計算根拠"]["trace"])

    def test_supplement_cannot_displace_canonical_decision(self):
        with patch("nanodora.scientific.verified_calculation") as later:
            result = 判断(self.request, 科学モジュール=True, 科学プロファイル="development")
        later.assert_not_called()
        self.assertEqual(result["採用"]["ラベル"], "A")

    def test_family_disagreement_does_not_approve(self):
        q, c = self.request["問い"], tuple(self.request["候補"])
        conflict = original.科学専門能力結果(1, "synthetic_other_family", .995, "different assertion")
        with patch.object(original._行列, "解決", return_value=conflict):
            self.assertIsNone(legacy_result(q, c))

    def test_no_effect_for_unrelated_fallback(self):
        request = {"問い": "Which pump moves water?", "候補": ["Pump A", "Pump B"],
                   "資料": [{"識別子": "workshop", "本文": "Pump B moves water."}]}
        enabled = 判断(request, 科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(enabled.pop("科学計算根拠"))
        self.assertEqual(enabled, 判断(request))
