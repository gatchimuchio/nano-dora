# SPDX-License-Identifier: Apache-2.0

import unittest
from dataclasses import replace
from unittest.mock import patch

from nanodora import 判断
from nanodora.scientific import ScientificCore
from minidora.HDSコア入力 import HDSコア残差
from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from minidora.HDS選択継承循環 import 入力残差影成果名


class TypedCoreTest(unittest.TestCase):
    def test_symbolic_proof_is_a_core_commit_and_not_an_adapter_override(self):
        r = {"問い": "Which result is correct?", "候補": ["first", "second"]}
        out = ((1, "synthetic_symbolic_law", "t^-2", ("Jacobian",)),)
        with patch("nanodora.scientific.find_symbolic_laws", return_value=out):
            state = 判断(r, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(state["状態"], "COMMIT")
        self.assertEqual(state["採用"]["本文"], "second")
        self.assertEqual(state["科学計算根拠"]["value_kind"], "symbolic")
        self.assertEqual(state["科学計算根拠"]["trace"], ("Jacobian",))

    def test_symbolic_numeric_disagreement_returns_to_normal_judgment(self):
        r = {"問い": "An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume.",
             "候補": ["54 L", "49.2 L", "48 mL", "6 L"]}
        with patch("nanodora.scientific.find_symbolic_laws", return_value=((0, "other", "q", ()),)):
            state = 判断(r, 科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(state.pop("科学計算根拠"))
        self.assertEqual(state, 判断(r))

    def test_shadow_only_unbound_coreference_and_no_other_residue(self):
        q = "An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume."
        choices = ("54 L", "49.2 L", "48 mL", "6 L")
        compiler = 公開HDSコンパイラ()
        k = compiler.問題コンパイル束(q, choices)
        residual = HDSコア残差("synthetic-residual", "未解共参照", "unrelated", "it")
        fallback = object()
        for item, should_commit in ((residual, True),
                (replace(residual, 影響参照=("選択肢:B",)), False),
                (replace(residual, 種別="矛盾"), False)):
            with self.subTest(residual=item):
                k1 = replace(k, コア入力=replace(k.コア入力, 残差=(item,)))
                result = ScientificCore(HDSコンパイラ=compiler).選択実行(q, choices, カーネル正本=k1, _同入力基準=fallback)
                if should_commit:
                    self.assertEqual(result.終端.value, "COMMIT")
                    self.assertEqual(result.状態.成果辞書()[入力残差影成果名], ("HDS残差:未解共参照:unrelated",))
                else:
                    self.assertIs(result, fallback)
