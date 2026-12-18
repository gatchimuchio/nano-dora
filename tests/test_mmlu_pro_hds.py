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

    def test_mmlu_adapter_does_not_reference_gpqa_scientific_module(self):
        source = (MODULE_DIR / "mmlu_pro_hds.py").read_text("utf-8")
        self.assertNotIn("nanodora.scientific", source)
        self.assertNotIn("from .scientific", source)


if __name__ == "__main__":
    unittest.main()
