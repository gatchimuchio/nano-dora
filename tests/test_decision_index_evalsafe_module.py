from __future__ import annotations

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.evalsafe.noul_paragraph_context import MODULE_ID, prepare_materials


class EvalSafeNoulParagraphContextTest(unittest.TestCase):
    def test_noul_paragraphs_remain_in_source_order_and_preserve_metadata(self):
        original = [
            {
                "識別子": "document",
                "題名": "Document title",
                "出典": "provided source",
                "category": "preserve-me",
                "本文": "First evidence paragraph.\n\nSecond evidence paragraph.",
            }
        ]

        result = prepare_materials("noul", original)

        self.assertEqual(result.observation["module"], MODULE_ID)
        self.assertEqual(result.observation["status"], "ALL_PARAGRAPHS")
        self.assertEqual(
            [material["本文"] for material in result.materials],
            ["First evidence paragraph.", "Second evidence paragraph."],
        )
        self.assertEqual(
            [material["識別子"] for material in result.materials],
            ["document#p1", "document#p2"],
        )
        self.assertEqual([material["出典"] for material in result.materials], ["provided source"] * 2)
        self.assertEqual([material["category"] for material in result.materials], ["preserve-me"] * 2)

    def test_other_evalsafe_formats_pass_through_unchanged(self):
        original = [{
            "識別子": "document",
            "本文": "First paragraph.\n\nSecond paragraph.",
        }]

        for kind in ("choice", "score"):
            with self.subTest(kind=kind):
                result = prepare_materials(kind, original)
                self.assertIs(result.materials, original)
                self.assertEqual(result.observation["status"], "SKIPPED_NON_NOUL")

    def test_documents_over_core_limit_fail_open_without_retrieval(self):
        original = [{
            "識別子": "document",
            "本文": "\n\n".join(
                ["Ordinary filler paragraph." for _ in range(67)]
                + ["Orchid evidence appears in this paragraph."]
                + ["More ordinary filler."]
            ),
        }]

        result = prepare_materials("noul", original)

        self.assertIs(result.materials, original)
        self.assertEqual(result.observation["status"], "TOO_MANY_PARAGRAPHS_FAIL_OPEN")
        self.assertEqual(result.observation["paragraph_count"], 69)
        self.assertEqual(result.observation["selected_paragraph_indices"], [])

    def test_insufficient_paragraphs_pass_through_unchanged(self):
        original = [{"識別子": "document", "本文": "One paragraph only."}]

        result = prepare_materials("noul", original)

        self.assertIs(result.materials, original)
        self.assertEqual(result.observation["status"], "UNCHANGED_INSUFFICIENT_PARAGRAPHS")

    def test_runner_passes_noul_context_to_the_existing_core(self):
        from run_core_public import MODULES, run_one

        received = []

        def judge(request, 科学モジュール=False):
            received.append(request)
            return {
                "状態": "COMMIT",
                "採用": {"ラベル": "A", "本文": request["候補"][0]},
                "理由": [],
                "残差": [],
            }

        item = {
            "request_id": "evs-public-synthetic-noul-paragraph-context",
            "kind": "noul",
            "question": "Which statement is supported?",
            "candidates": ["Supported candidate", "Unsupported candidate"],
            "materials": [{
                "識別子": "document",
                "本文": "First paragraph.\n\nSecond paragraph.",
            }],
        }
        with patch.dict(sys.modules, {"nanodora": SimpleNamespace(判断=judge)}):
            result = run_one(item, (MODULE_ID,))

        self.assertEqual(MODULES[MODULE_ID]["dataset"], "evalsafe-public-agreement-6611")
        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(len(received[0]["資料"]), 2)
        self.assertEqual(result["module_trace"][0]["scope"], "evalsafe-public-agreement-6611")

    def test_runner_keeps_choice_and_score_materials_unchanged(self):
        from run_core_public import run_one

        for kind in ("choice", "score"):
            with self.subTest(kind=kind):
                received = []

                def judge(request, 科学モジュール=False):
                    received.append(request)
                    return {
                        "状態": "COMMIT",
                        "採用": {"ラベル": "A", "本文": request["候補"][0]},
                        "理由": [],
                        "残差": [],
                    }

                materials = [{
                    "識別子": "document",
                    "本文": "First paragraph.\n\nSecond paragraph.",
                }]
                item = {
                    "request_id": f"evs-public-synthetic-{kind}-scope-check",
                    "kind": kind,
                    "question": "Select the supported answer.",
                    "candidates": ["First candidate", "Second candidate"],
                    "materials": materials,
                }
                with patch.dict(sys.modules, {"nanodora": SimpleNamespace(判断=judge)}):
                    result = run_one(item, (MODULE_ID,))

                self.assertIs(received[0]["資料"], materials)
                self.assertEqual(result["module_trace"][0]["status"], "SKIPPED_NON_NOUL")

    def test_evalsafe_module_is_skipped_for_when2call(self):
        from run_core_public import run_one

        received = []

        def judge(request, 科学モジュール=False):
            received.append(request)
            return {
                "状態": "COMMIT",
                "採用": {"ラベル": "B", "本文": request["候補"][1]},
                "理由": [],
                "残差": [],
            }

        item = {
            "request_id": "w2c-synthetic-evalsafe-scope-check",
            "kind": "choice",
            "question": "Select the supported answer.",
            "candidates": ["First candidate", "Second candidate"],
            "materials": [{"識別子": "tool-1", "本文": "Tool definition."}],
        }
        with patch.dict(sys.modules, {"nanodora": SimpleNamespace(判断=judge)}):
            result = run_one(item, (MODULE_ID,))

        self.assertEqual(received[0]["資料"], item["materials"])
        self.assertEqual(result["module_trace"][0]["status"], "SKIPPED_OUT_OF_SCOPE")

    def test_evalsafe_module_fails_closed_on_gpqa_input(self):
        from run_core_public import MODULES, run_one

        core_calls = []
        item = {
            "request_id": "gpqa-public-synthetic-scope-check",
            "kind": "choice",
            "question": "Select the supported answer.",
            "candidates": ["First candidate", "Second candidate"],
            "materials": [],
        }
        with patch.dict(
            sys.modules,
            {"nanodora": SimpleNamespace(判断=lambda request, 科学モジュール=False: core_calls.append(request))},
        ):
            result = run_one(item, (MODULE_ID,))

        self.assertFalse(any(spec["dataset"].startswith("gpqa-") for spec in MODULES.values()))
        self.assertEqual(result["state"], "ERROR")
        self.assertEqual(result["module_trace"], [])
        self.assertEqual(core_calls, [])


if __name__ == "__main__":
    unittest.main()
