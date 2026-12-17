from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))

from modules.hle.candidate_verification import filter_candidates as verify_candidates
from modules.hle.choice_consensus import filter_candidates as consensus_candidates
from modules.hle.scientific_reasoning import DATASET_ID, activate
from modules.hle.question_context_candidate_gate import (
    MIN_QUESTION_CHARS,
    MODULE_ID as CONTEXT_GATE_ID,
    QUESTION_PROMPT as CONTEXT_GATE_PROMPT,
    gate_candidates,
)
from run_core_public import MODULES, run_one


def _commit(candidate: str, candidates: list[str]):
    index = candidates.index(candidate)
    return {
        "状態": "COMMIT",
        "採用": {"ラベル": chr(ord("A") + index), "本文": candidate},
    }


class HleChoiceConsensusTest(unittest.TestCase):
    def setUp(self):
        self.candidates = ["answer-k", "answer-c", "answer-h", "answer-a",
                           "answer-f", "answer-d", "answer-j", "answer-b",
                           "answer-e", "answer-i", "answer-g"]

    def test_stable_core_subdecisions_propose_original_indices(self):
        result = consensus_candidates(
            "Choose the best supported answer.",
            self.candidates,
            [],
            lambda request: _commit(min(request["候補"]), request["候補"]),
        )

        self.assertEqual(result.observation["status"], "PROPOSED_STABLE_FINALISTS")
        self.assertTrue(result.observation["all_candidates_seen"])
        self.assertLess(len(result.candidate_indices), len(self.candidates))
        self.assertIn(self.candidates.index("answer-a"), result.candidate_indices)
        self.assertEqual(tuple(sorted(result.candidate_indices)), result.candidate_indices)

    def test_candidate_permutation_preserves_proposed_candidate_texts(self):
        judge = lambda request: _commit(min(request["候補"]), request["候補"])
        first = consensus_candidates("Q", self.candidates, [], judge)
        permutation = list(reversed(self.candidates))
        second = consensus_candidates("Q", permutation, [], judge)

        self.assertEqual(first.observation["status"], "PROPOSED_STABLE_FINALISTS")
        self.assertEqual(second.observation["status"], "PROPOSED_STABLE_FINALISTS")
        first_texts = {self.candidates[index] for index in first.candidate_indices}
        second_texts = {permutation[index] for index in second.candidate_indices}
        self.assertEqual(first_texts, second_texts)

    def test_order_dependent_core_choice_fails_open(self):
        result = consensus_candidates(
            "Q",
            self.candidates,
            [],
            lambda request: _commit(request["候補"][0], request["候補"]),
        )

        self.assertEqual(result.observation["status"],
                         "FAIL_OPEN_CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER")
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))

    def test_core_suspend_fails_open(self):
        result = consensus_candidates(
            "Q",
            self.candidates,
            [],
            lambda _request: {"状態": "SUSPEND", "採用": None},
        )

        self.assertEqual(result.observation["status"], "FAIL_OPEN_CORE_DID_NOT_COMMIT")
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))

    def test_duplicate_choices_and_small_choice_sets_pass_through(self):
        duplicate = consensus_candidates("Q", [*self.candidates, "ANSWER-A"], [], lambda _r: {})
        small = consensus_candidates("Q", self.candidates[:5], [], lambda _r: {})

        self.assertEqual(duplicate.observation["status"], "FAIL_OPEN_DUPLICATE_CANDIDATES")
        self.assertEqual(small.observation["status"], "NO_CHANGE_BELOW_MINIMUM")
        self.assertEqual(duplicate.candidate_indices, tuple(range(len(self.candidates) + 1)))
        self.assertEqual(small.candidate_indices, tuple(range(5)))

    def test_registry_limits_module_to_hle(self):
        self.assertEqual(MODULES["hle.scientific_reasoning"]["dataset"], DATASET_ID)
        self.assertEqual(MODULES["hle.choice_consensus"]["dataset"], DATASET_ID)
        self.assertEqual(MODULES["hle.candidate_verification"]["dataset"], DATASET_ID)
        self.assertEqual(MODULES[CONTEXT_GATE_ID]["dataset"], DATASET_ID)
        activation = activate("question", ["A", "B", "C", "D", "E"], [])
        self.assertTrue(activation.enabled)
        self.assertFalse(activation.observation["gpqa_specific_module_imported"])
        self.assertFalse(activate("", ["A"], []).enabled)

        scientific_flags = []
        fake_core = type("FakeCore", (), {
            "判断": staticmethod(lambda request, 科学モジュール=False: (
                scientific_flags.append(科学モジュール) or {
                    "状態": "COMMIT",
                    "採用": {"ラベル": "A", "本文": request["候補"][0]},
                }
            ))
        })()
        when2call_item = {
            "request_id": "w2c-test",
            "kind": "choice",
            "question": "Q",
            "candidates": ["first", "second"],
            "materials": [],
        }
        with patch.dict(sys.modules, {"nanodora": fake_core}):
            skipped = run_one(when2call_item, ("hle.scientific_reasoning",))
            hle_item = {
                "request_id": "hle-0001",
                "kind": "choice",
                "question": "Q",
                "candidates": ["first", "second", "third", "fourth", "fifth"],
                "materials": [],
            }
            result = run_one(hle_item, ("hle.scientific_reasoning",))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(skipped["module_trace"][0]["status"], "SKIPPED_OUT_OF_SCOPE")
        self.assertEqual(scientific_flags, [False, True])
        self.assertEqual(result["module_trace"][0]["status"], "GENERAL_SCIENTIFIC_CORE_ENABLED")

    def test_runner_connects_choice_consensus_to_the_existing_core(self):
        candidates = [f"answer-{letter}" for letter in "kjhcfdbegia"]
        seen = []

        def judge(request, 科学モジュール=False):
            seen.append((request, 科学モジュール))
            return _commit(min(request["候補"]), request["候補"])

        with patch.dict(sys.modules, {"nanodora": type("FakeCore", (), {"判断": staticmethod(judge)})()}):
            result = run_one({
                "request_id": "hle-consensus-integration",
                "kind": "choice",
                "question": "Choose the best supported answer.",
                "candidates": candidates,
                "materials": [],
            }, ("hle.choice_consensus",))

        self.assertEqual(result["state"], "COMMIT")
        self.assertGreater(len(seen), 1)
        self.assertFalse(any(scientific for _, scientific in seen))
        self.assertEqual(result["module_trace"][0]["module"], "hle.choice_consensus")
        self.assertEqual(result["module_trace"][0]["status"], "PROPOSED_STABLE_FINALISTS")

    def test_runner_connects_candidate_verification_to_the_existing_core(self):
        candidates = HleCandidateVerificationTest.candidates

        def judge(request, 科学モジュール=False):
            del 科学モジュール
            return HleCandidateVerificationTest._binary_judge(request)

        with patch.dict(sys.modules, {"nanodora": type("FakeCore", (), {"判断": staticmethod(judge)})()}):
            result = run_one({
                "request_id": "hle-verification-integration",
                "kind": "choice",
                "question": "Original question",
                "candidates": candidates,
                "materials": [],
            }, ("hle.candidate_verification",))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], candidates.index("correct"))
        self.assertEqual(result["module_trace"][0]["module"], "hle.candidate_verification")
        self.assertEqual(result["module_trace"][0]["status"], "PROPOSED_STABLE_CANDIDATES")


class HleCandidateVerificationTest(unittest.TestCase):
    candidates = ["incorrect alpha", "correct", "incorrect gamma", "incorrect beta"]

    @staticmethod
    def _binary_judge(request):
        prompt = request["問い"]
        if "Proposed answer:\n<answer>\n" in prompt:
            proposed = prompt.split("Proposed answer:\n<answer>\n", 1)[1].split("\n</answer>", 1)[0]
            selected = "Yes" if proposed == "correct" else "No"
            options = request["候補"]
            return _commit(selected, options)
        options = request["候補"]
        selected = "correct" if "correct" in options else options[0]
        return _commit(selected, options)

    def test_stable_correct_candidate_is_verified_and_sent_to_final_core(self):
        result = verify_candidates("Original question", self.candidates, [], self._binary_judge)

        self.assertEqual(result.observation["status"], "PROPOSED_STABLE_CANDIDATES")
        self.assertEqual(result.observation["stable_yes_count"], 1)
        self.assertEqual(result.observation["stable_no_count"], 3)
        self.assertIn(self.candidates.index("correct"), result.candidate_indices)
        self.assertLess(len(result.candidate_indices), len(self.candidates))

    def test_candidate_permutation_keeps_same_semantic_finalists(self):
        first = verify_candidates("Original question", self.candidates, [], self._binary_judge)
        permutation = list(reversed(self.candidates))
        second = verify_candidates("Original question", permutation, [], self._binary_judge)

        first_texts = {self.candidates[index] for index in first.candidate_indices}
        second_texts = {permutation[index] for index in second.candidate_indices}
        self.assertEqual(first_texts, second_texts)

    def test_all_stable_no_verdicts_keep_every_candidate(self):
        def judge(request):
            if "Proposed answer:\n<answer>\n" in request["問い"]:
                return _commit("No", request["候補"])
            return {"状態": "SUSPEND", "採用": None}

        result = verify_candidates("Original question", self.candidates, [], judge)

        self.assertEqual(result.observation["status"], "NO_STABLE_POSITIVE_FAIL_OPEN")
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))

    def test_order_sensitive_binary_verdicts_keep_every_candidate(self):
        def judge(request):
            return _commit(request["候補"][0], request["候補"])

        result = verify_candidates("Original question", self.candidates, [], judge)

        self.assertEqual(result.observation["status"], "NO_STABLE_POSITIVE_FAIL_OPEN")
        self.assertEqual(result.observation["unresolved_count"], len(self.candidates))
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))

    def test_unstable_final_core_choice_keeps_every_candidate(self):
        def judge(request):
            if "Proposed answer:\n<answer>\n" in request["問い"]:
                proposed = request["問い"].split("Proposed answer:\n<answer>\n", 1)[1].split("\n</answer>", 1)[0]
                return _commit("Yes" if proposed == "correct" else "No", request["候補"])
            return _commit(request["候補"][0], request["候補"])

        result = verify_candidates("Original question", self.candidates, [], judge)

        self.assertEqual(result.observation["status"],
                         "FAIL_OPEN_FINAL_CORE_CHOICE_CHANGED_WITHIN_BATCH_ORDER")
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))


class HleQuestionContextCandidateGateTest(unittest.TestCase):
    question = "Complete HLE source question.\n" + ("source context. " * 100)
    candidates = ["answer wrong", "answer right", "I don't know"]

    def test_core_must_stably_select_and_verify_before_filtering(self):
        seen = []

        def judge(request, 科学モジュール=False):
            seen.append((request, 科学モジュール))
            if "Proposed answer JSON:" in request["問い"]:
                selected = "Yes"
            elif "answer right" in request["候補"]:
                selected = "answer right"
            else:
                selected = request["候補"][0]
            return _commit(selected, request["候補"])

        fake_core = type("FakeCore", (), {"判断": staticmethod(judge)})()
        with patch.dict(sys.modules, {"nanodora": fake_core}):
            result = run_one({
                "request_id": "hle-context-gate-test",
                "kind": "choice",
                "question": self.question,
                "candidates": self.candidates,
                "materials": [],
            }, (CONTEXT_GATE_ID,))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(result["selected_index"], 1)
        self.assertEqual(result["module_trace"][0]["status"], "QUESTION_CONTEXT_AND_ANSWER_VERIFIED")
        self.assertGreaterEqual(len(seen), 5)
        for request, scientific_modules in seen[:-1]:
            self.assertFalse(scientific_modules)
            if request["問い"] == CONTEXT_GATE_PROMPT:
                self.assertEqual(request["資料"][-1]["本文"], self.question)

    def test_failed_binary_verification_restores_original_input_and_candidates(self):
        seen = []

        def judge(request, 科学モジュール=False):
            seen.append(request)
            if "Proposed answer JSON:" in request["問い"]:
                selected = "No"
            elif "answer right" in request["候補"]:
                selected = "answer right"
            else:
                selected = request["候補"][0]
            return _commit(selected, request["候補"])

        fake_core = type("FakeCore", (), {"判断": staticmethod(judge)})()
        with patch.dict(sys.modules, {"nanodora": fake_core}):
            result = run_one({
                "request_id": "hle-context-gate-fail-open-test",
                "kind": "choice",
                "question": self.question,
                "candidates": self.candidates,
                "materials": [],
            }, (CONTEXT_GATE_ID,))

        self.assertEqual(result["state"], "COMMIT")
        self.assertEqual(seen[-1]["問い"], self.question)
        self.assertEqual(seen[-1]["資料"], [])
        self.assertEqual(seen[-1]["候補"], self.candidates)
        self.assertEqual(
            result["module_trace"][0]["status"],
            "FAIL_OPEN_VERIFICATION_CORE_REJECTED_PROPOSED_ANSWER",
        )

    def test_module_bypasses_context_rewrite_for_short_questions(self):
        result = gate_candidates("short", self.candidates, [], lambda _request: {})

        self.assertEqual(result.question, "short")
        self.assertEqual(result.materials, [])
        self.assertEqual(result.candidate_indices, tuple(range(len(self.candidates))))
        self.assertEqual(result.observation["status"], "NO_CHANGE_BELOW_LENGTH_THRESHOLD")
        self.assertGreater(MIN_QUESTION_CHARS, len("short"))


if __name__ == "__main__":
    unittest.main()
