from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.hle.question_context_material import (
    DATASET_ID,
    MIN_QUESTION_CHARS,
    MODULE_ID,
    QUESTION_PROMPT,
    prepare,
)
from run_core_public import MODULES, run_one


class HleQuestionContextMaterialTest(unittest.TestCase):
    def test_short_question_remains_unchanged(self):
        question = "Choose the best answer."
        materials = [{"識別子": "source", "題名": "Source", "本文": "context"}]

        result = prepare(question, materials)

        self.assertEqual(result.question, question)
        self.assertEqual(result.materials, materials)
        self.assertEqual(result.observation["status"], "NO_CHANGE_BELOW_LENGTH_THRESHOLD")
        self.assertFalse(result.observation["original_question_preserved_in_material"])

    def test_long_question_is_preserved_exactly_as_material(self):
        question = "Question with full context.\n" + ("context line. " * 100)

        result = prepare(question, [])

        self.assertGreaterEqual(len(question), MIN_QUESTION_CHARS)
        self.assertEqual(result.question, QUESTION_PROMPT)
        self.assertEqual(result.materials[-1]["本文"], question)
        self.assertEqual(result.observation["status"], "QUESTION_PRESERVED_AS_SOURCE_MATERIAL")
        self.assertTrue(result.observation["original_question_preserved_in_material"])

    def test_material_limit_fails_open(self):
        question = "Q" * MIN_QUESTION_CHARS
        materials = [{"識別子": str(index), "題名": "M", "本文": "x"} for index in range(64)]

        result = prepare(question, materials)

        self.assertEqual(result.question, question)
        self.assertEqual(result.materials, materials)
        self.assertEqual(result.observation["status"], "MATERIAL_LIMIT_FAIL_OPEN")

    def test_registry_scopes_module_to_hle(self):
        self.assertEqual(MODULES[MODULE_ID]["dataset"], DATASET_ID)

        def judge(request, 科学モジュール=False):
            return {
                "状態": "COMMIT",
                "採用": {"ラベル": "A", "本文": request["候補"][0]},
                "理由": [],
                "残差": [],
            }

        with patch.dict(sys.modules, {"nanodora": type("FakeCore", (), {"判断": staticmethod(judge)})()}):
            result = run_one({
                "request_id": "w2c-context-module-scope-test",
                "kind": "choice",
                "question": "Q" * (MIN_QUESTION_CHARS + 1),
                "candidates": ["first", "second"],
                "materials": [],
            }, (MODULE_ID,))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 0)
        self.assertEqual(result["module_trace"][0]["status"], "SKIPPED_OUT_OF_SCOPE")

    def test_runner_sends_complete_question_as_material_to_same_core(self):
        question = "Complete source question.\n" + ("context line. " * 100)
        seen = []

        def judge(request, 科学モジュール=False):
            seen.append((request, 科学モジュール))
            return {
                "状態": "COMMIT",
                "採用": {"ラベル": "A", "本文": request["候補"][0]},
                "理由": [],
                "残差": [],
            }

        with patch.dict(sys.modules, {"nanodora": type("FakeCore", (), {"判断": staticmethod(judge)})()}):
            result = run_one({
                "request_id": "hle-context-module-test",
                "kind": "choice",
                "question": question,
                "candidates": ["answer one", "answer two", "I don't know"],
                "materials": [],
            }, (MODULE_ID,))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 0)
        self.assertEqual(len(seen), 1)
        request, scientific_modules = seen[0]
        self.assertEqual(request["問い"], QUESTION_PROMPT)
        self.assertEqual(request["資料"][-1]["本文"], question)
        self.assertFalse(scientific_modules)
        self.assertEqual(
            result["module_trace"][0]["status"],
            "QUESTION_PRESERVED_AS_SOURCE_MATERIAL",
        )


if __name__ == "__main__":
    unittest.main()
