"""Pinned-runtime smoke tests for MMLU-Pro module admission through HDS."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from pathlib import Path


MODULE_DIR = Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"
sys.path.insert(0, str(MODULE_DIR))

from minidora.HDS選択継承循環 import 回答成果名
from minidora.HDS駆動コア import HDS駆動コア
from nanodora import 公開HDSコンパイラ
from mmlu_pro_hds import MMLUProCore
from mmlu_pro_proof import find_proof


class MMLUProHDSTests(unittest.TestCase):
    def setUp(self):
        self.question = "What is 17 × 19?"
        self.choices = ("310", "323", "340")
        self.compiler = 公開HDSコンパイラ()
        self.kernel = self.compiler.問題コンパイル束(self.question, self.choices)
        self.core = MMLUProCore(HDSコンパイラ=self.compiler, 最大作用回数=40)

    def test_unique_mmlu_proof_is_rechecked_and_committed_by_hds(self):
        result = self.core.module_only(self.question, self.choices, カーネル正本=self.kernel)
        self.assertIsNotNone(result)
        self.assertEqual(result.終端.value, "COMMIT")
        self.assertEqual(result.状態.成果辞書().get(回答成果名), "B")

    def test_public_core_path_uses_the_verified_mmlu_module_candidate(self):
        result = self.core.選択実行(self.question, self.choices)
        self.assertEqual(result.終端.value, "COMMIT")
        self.assertEqual(result.状態.成果辞書().get(回答成果名), "B")

    def test_symbolic_math_candidate_is_rechecked_by_hds(self):
        question = "Find the derivative of f(x) = x^3 + 2x^2 - 4x + 1 with respect to x."
        choices = ("3x^2 + 4x - 4", "3x^2 + 2x - 4", "x^3 + 4x - 4")
        compiler = 公開HDSコンパイラ()
        kernel = compiler.問題コンパイル束(question, choices)
        core = MMLUProCore(HDSコンパイラ=compiler, 最大作用回数=40)
        result = core.module_only(question, choices, カーネル正本=kernel)
        self.assertIsNotNone(result)
        self.assertEqual(result.終端.value, "COMMIT")
        self.assertEqual(result.状態.成果辞書().get(回答成果名), "A")

    def test_modified_proof_is_not_committed(self):
        proof = find_proof(self.question, self.choices)
        self.assertIsNotNone(proof)
        altered_index = (proof.index + 1) % len(self.choices)
        result = self.core._execute_with_mmlu_proof(
            self.question, self.choices, replace(proof, index=altered_index), self.kernel
        )
        self.assertNotEqual(result.終端.value, "COMMIT")

    def test_unsupported_problem_returns_no_module_result(self):
        question = "Which concept best explains this biological process?"
        choices = ("A membrane", "An enzyme", "A receptor")
        compiler = 公開HDSコンパイラ()
        kernel = compiler.問題コンパイル束(question, choices)
        core = MMLUProCore(HDSコンパイラ=compiler, 最大作用回数=40)
        self.assertIsNone(core.module_only(question, choices, カーネル正本=kernel))

    def test_non_firing_default_path_matches_the_unmodified_hds_core(self):
        question = "Which concept best explains this biological process?"
        choices = ("A membrane", "An enzyme", "A receptor")
        compiler = 公開HDSコンパイラ()
        module_core = MMLUProCore(HDSコンパイラ=compiler, 最大作用回数=40)
        plain_core = HDS駆動コア(HDSコンパイラ=公開HDSコンパイラ(), 最大作用回数=40)
        module_result = module_core.選択実行(question, choices)
        plain_result = plain_core.選択実行(question, choices)
        self.assertEqual(module_result.終端, plain_result.終端)
        self.assertEqual(module_result.状態.成果辞書().get(回答成果名), plain_result.状態.成果辞書().get(回答成果名))
        self.assertEqual(module_result.状態.残差, plain_result.状態.残差)

    def test_single_shift_preserves_an_auditable_endpoint(self):
        from mmlu_pro_hds import TRANSITION_STATE
        from minidora.HDS選択継承循環 import 入力残差影成果名

        q = ("What happens to equilibrium if the aggregate demand curve shifts to the left? "
             "Assume a vertical aggregate supply curve.")
        c = ("Price rises and quantity falls", "Price falls and quantity remains unchanged",
             "Price rises and quantity remains unchanged")
        for options in (c, c[1:] + c[:1]):
            k = self.compiler.問題コンパイル束(q, options)
            old = k.コア入力.残差
            result = self.core.module_only(q, options, カーネル正本=k)
            self.assertEqual(result.終端.value, "COMMIT")
            data = result.状態.成果辞書()
            self.assertEqual(options[ord(data[回答成果名])-65], c[1])
            self.assertEqual(data[入力残差影成果名], ())
            original_id, original, premise, model, start, end, formula = data[TRANSITION_STATE]
            self.assertEqual(original_id, old[0].ID)
            self.assertEqual(original, old[0].原文)
            self.assertIn("demand", premise)
            self.assertEqual((model, start, end), ("vertical", ("equilibrium", 0, 0),
                                                    ("price-output-signs", -1, 0)))
            self.assertIn("q=d-a*p", formula)
            self.assertEqual(k.コア入力.残差, old)

    def test_transition_requires_an_explicit_slope_and_known_alternatives(self):
        from mmlu_pro_hds import TRANSITION_STATE
        q = "What happens to equilibrium if the aggregate supply curve shifts to the right?"
        c = ("Price falls and quantity rises", "Price rises and quantity rises")
        for text, choices in ((q, c), (q + " Assume an upward sloping aggregate supply curve.", c + ("Other",))):
            result = self.core.module_only(text, choices)
            self.assertIsNotNone(result)
            self.assertEqual(result.終端.value, "SUSPEND")
            self.assertNotIn(TRANSITION_STATE, result.状態.成果辞書())
            self.assertTrue(any("未閉包状態遷移" in r for r in result.状態.残差))

    def test_transition_does_not_clear_ambiguous_or_referenced_edges(self):
        from mmlu_pro_hds import _market_binding
        q = ("What happens to equilibrium if the aggregate supply curve shifts to the right? "
             "Assume an upward sloping aggregate supply curve.")
        c = ("Price rises and quantity falls", "Price falls and quantity rises")
        k = self.compiler.問題コンパイル束(q, c)
        p = find_proof(q, c)
        binding = _market_binding(k, q, c, p)
        self.assertIsNotNone(binding)
        self.assertEqual(binding[1][-2], ("price-output-signs", -1, 1))
        residual, = k.コア入力.残差
        for pending in ((replace(residual, 影響参照=("選択肢:A",)),),
                        (residual, replace(residual, ID="another-edge")),
                        (replace(residual, 原文="? -> another"),), ()):
            altered = replace(k, コア入力=replace(k.コア入力, 残差=pending))
            self.assertIsNone(_market_binding(altered, q, c, p))
        self.assertIsNone(_market_binding(k, q.replace("right", "left"), c, p))
        self.assertIsNone(_market_binding(k, q, c, replace(p, value="(1, 1)")))
        self.assertIsNone(_market_binding(k, q, c, replace(p, index=0)))
        self.assertIsNone(_market_binding(k, q, c + (c[1],), p))

    def test_mmlu_adapter_does_not_reference_gpqa_scientific_module(self):
        source = (MODULE_DIR / "mmlu_pro_hds.py").read_text("utf-8")
        self.assertNotIn("nanodora.scientific", source)
        self.assertNotIn("from .scientific", source)


if __name__ == "__main__":
    unittest.main()
