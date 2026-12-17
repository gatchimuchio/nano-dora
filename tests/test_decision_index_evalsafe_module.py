import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.evalsafe.large_candidate_bracketing import MODULE_ID, propose_candidates


def candidate(number):
    return f"candidate-{number:02d}"


def ranked_judge(request, seen=None):
    choices = request["候補"]
    if seen is not None:
        seen.extend(choices)
    index = max(range(len(choices)), key=lambda i: int(choices[i].split("-")[-1]))
    return {
        "状態": "COMMIT",
        "採用": {"ラベル": chr(ord("A") + index), "本文": choices[index]},
    }


class EvalSafeLargeCandidateBracketingTest(unittest.TestCase):
    def test_every_candidate_is_seen_and_original_index_is_preserved(self):
        candidates = [candidate(i) for i in range(35)]
        seen = []
        result = propose_candidates(
            "Select the answer supported by the supplied document.",
            candidates,
            [],
            lambda request: ranked_judge(request, seen),
        )
        self.assertEqual(result.observation["module"], MODULE_ID)
        self.assertEqual(result.observation["status"], "PROPOSED_STABLE_FINALISTS")
        self.assertEqual(result.observation["candidate_coverage_count"], 35)
        self.assertTrue(result.observation["all_candidates_seen"])
        self.assertIn(34, result.candidate_indices)
        self.assertLessEqual(len(result.candidate_indices), 26)
        self.assertEqual(tuple(sorted(result.candidate_indices)), result.candidate_indices)
        self.assertTrue(set(candidates).issubset(set(seen)))

    def test_core_choice_sensitive_to_batch_order_fails_open(self):
        candidates = [candidate(i) for i in range(31)]

        def order_sensitive_judge(request):
            choices = request["候補"]
            return {
                "状態": "COMMIT",
                "採用": {"ラベル": "A", "本文": choices[0]},
            }

        result = propose_candidates("Choose.", candidates, [], order_sensitive_judge)
        self.assertEqual(result.candidate_indices, tuple(range(31)))
        self.assertEqual(result.observation["status"], "FAIL_OPEN_CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER")

    def test_unresolved_subgroup_fails_open(self):
        candidates = [candidate(i) for i in range(31)]

        def suspended_judge(_request):
            return {"状態": "SUSPEND", "採用": None}

        result = propose_candidates("Choose.", candidates, [], suspended_judge)
        self.assertEqual(result.candidate_indices, tuple(range(31)))
        self.assertEqual(result.observation["status"], "FAIL_OPEN_CORE_DID_NOT_COMMIT")

    def test_small_candidate_set_does_not_call_core_from_module(self):
        candidates = [candidate(i) for i in range(4)]

        def unexpected_judge(_request):
            raise AssertionError("small sets must use the normal core call only")

        result = propose_candidates("Choose.", candidates, [], unexpected_judge)
        self.assertEqual(result.candidate_indices, tuple(range(4)))
        self.assertEqual(result.observation["status"], "NO_CHANGE_WITHIN_CORE_LIMIT")

    def test_future_candidate_count_above_supported_range_fails_open(self):
        candidates = [candidate(i) for i in range(36)]

        def unexpected_judge(_request):
            raise AssertionError("unsupported input must not be partitioned")

        result = propose_candidates("Choose.", candidates, [], unexpected_judge)
        self.assertEqual(result.candidate_indices, tuple(range(36)))
        self.assertEqual(result.observation["status"], "FAIL_OPEN_UNSUPPORTED_CANDIDATE_COUNT")

    def test_runner_connects_evalsafe_module_and_maps_original_index(self):
        from run_core_public import run_one

        candidates = [candidate(i) for i in range(35)]
        calls = []

        def judge(request, 科学モジュール=False):
            calls.append(len(request["候補"]))
            return ranked_judge(request)

        fake_core = SimpleNamespace(判断=judge)
        item = {
            "request_id": "evs-public-synthetic-large-choice",
            "question": "Select the answer supported by the document.",
            "candidates": candidates,
            "materials": [],
        }
        with patch.dict(sys.modules, {"nanodora": fake_core}):
            result = run_one(item, (MODULE_ID,))
        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 34)
        self.assertLessEqual(max(calls), 26)
        self.assertEqual(result["module_trace"][0]["scope"], "evalsafe-public-agreement-6611")
        self.assertEqual(result["module_trace"][0]["status"], "PROPOSED_STABLE_FINALISTS")


if __name__ == "__main__":
    unittest.main()
