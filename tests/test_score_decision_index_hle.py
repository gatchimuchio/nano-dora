from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from score_core_public import read_jsonl, summarize


DATASET = "hle-multichoice-v1.1-canonical-decline-509"


def _result(state: str, selected_index: int | None):
    return {
        "state": state,
        "selected_index": selected_index,
        "reasons": [],
        "residuals": [],
        "probability_returned": False,
        "selected_probability": None,
        "error_type": None,
    }


class HleCoreScoringTest(unittest.TestCase):
    def test_jsonl_reader_preserves_unicode_line_separators_inside_records(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unicode.jsonl"
            path.write_text('{"question":"first\u2028second"}\n', encoding="utf-8")
            self.assertEqual(read_jsonl(path), [{"question": "first\u2028second"}])

    def test_d02_distinguishes_answer_decline_and_missing_response(self):
        inputs = []
        targets = []
        result_map = {}
        for index in range(4):
            request_id = f"hle-test-{index}"
            inputs.append({
                "request_id": request_id,
                "kind": "choice",
                "candidates": ["A", "B", "C", "D", "E", "I don't know"],
            })
            targets.append({
                "request_id": request_id,
                "target_index": 0,
                "answer_count": 5,
                "decline_index": 5,
            })
        result_map["hle-test-0"] = _result("COMMIT", 0)
        result_map["hle-test-1"] = _result("COMMIT", 1)
        result_map["hle-test-2"] = _result("COMMIT", 5)
        result_map["hle-test-3"] = _result("SUSPEND", None)

        summary = summarize(DATASET, inputs, targets, result_map)

        self.assertEqual(summary["decision_score"], 50.5)
        self.assertEqual(summary["accuracy"], 0.25)
        self.assertEqual(summary["answered"], 2)
        self.assertEqual(summary["declined"], 1)
        self.assertEqual(summary["unanswered"], 1)
        self.assertEqual(summary["by_kind"]["choice"]["wrong_answers"], 1)
        self.assertAlmostEqual(summary["by_kind"]["choice"]["non_hallucination_rate"], 2 / 3)
        self.assertEqual(summary["row_results"][2]["decision_score"], 50.0)
        self.assertTrue(summary["row_results"][2]["declined"])
        self.assertEqual(summary["random_single_pick_accuracy"], 0.2)
        expected_uniform = 50.0 * (1 + 1 / 5 - ((1 / 5) * (1 / 6 - 1) ** 2 + (4 / 5) * (1 / 6) ** 2))
        self.assertAlmostEqual(summary["uniform_probability_decision_score"], expected_uniform)

    def test_nonhallucination_metric_is_not_added_to_unrelated_benchmarks(self):
        summary = summarize(
            "when2call-filtered-3423",
            [{"request_id": "w2c-test", "kind": "choice", "candidates": ["A", "B"]}],
            [{"request_id": "w2c-test", "target_index": 0}],
            {"w2c-test": _result("COMMIT", 0)},
        )
        self.assertNotIn("non_hallucination_rate", summary)

    def test_decline_contract_rejects_target_or_candidate_mismatch(self):
        inputs = [{"request_id": "hle-test", "kind": "choice", "candidates": ["A", "B", "C", "D", "E", "Unknown"]}]
        targets = [{"request_id": "hle-test", "target_index": 0, "answer_count": 5, "decline_index": 5}]
        with self.assertRaisesRegex(ValueError, "decline-option contract"):
            summarize(DATASET, inputs, targets, {"hle-test": _result("COMMIT", 0)})


if __name__ == "__main__":
    unittest.main()
