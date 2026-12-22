# SPDX-License-Identifier: Apache-2.0
"""Synthetic aggregate-only tests; never touch the benchmark data."""
import copy
import importlib.util
from pathlib import Path
import re
import textwrap
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("aggregate_main_partitions",
                                               ROOT/"benchmarks/gpqa/aggregate_main_partitions.py")
AGG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(AGG)


def counts(n, correct):
    return dict(completed=n, correct=correct, core_correct=0, answered=n, suspended=0,
                paired_gain=correct, paired_regression=0, with_final_references=n)


def report(segment, completed=112, wrong=0, state="COMPLETED", failures=0):
    expected = list(range(segment, AGG.TOTAL, AGG.PARTITIONS))
    diamond = min(completed, 50 if segment < 2 else 49)
    non_diamond = completed - diamond
    diamond_wrong = max(0, wrong-non_diamond)
    non_diamond_wrong = wrong-diamond_wrong
    score = counts(completed, completed-wrong)
    return dict(benchmark="GPQA Main", state=state, requested=448, segment=segment,
                segment_count=4, segment_requested=112, completed=completed,
                correct=completed-wrong, core_correct=0, failures=failures,
                expected_index_sha256=AGG.digest(expected),
                completed_index_sha256=AGG.digest(expected[:completed]),
                ledger_sha256=AGG.digest({"synthetic_partition": segment}),
                module_version="science-synthetic", workers=12, shuffle_seed=0,
                execution="fresh_direct_e2e", public_entrypoint="nanodora.判断",
                cpu_only=True, external_ai=False, prior_run_reuse=False,
                dataset_sha256=AGG.DATASET, diamond_dataset_sha256=AGG.DIAMOND,
                source_commit="a"*40, run_id="1", run_attempt="1", input_sha256="b"*64,
                source_files_sha256={"synthetic.py": "c"*64}, wall_seconds=100.25,
                totals=score, by_domain={"synthetic domain": score},
                by_cohort={"diamond-members": counts(diamond, diamond-diamond_wrong),
                           "main-non-diamond": counts(non_diamond, non_diamond-non_diamond_wrong)},
                provider_status={"synthetic": completed}, live_queries={"取得": completed},
                adopted_module_laws={})


class FreshPartitionAggregationTests(unittest.TestCase):
    def combine(self, records):
        return AGG.combine(records, source_commit="a"*40, run_id="1", run_attempt="1")

    def test_full_and_nonperfect(self):
        parts = [report(i) for i in range(4)]
        out = self.combine(parts)
        self.assertEqual((out["state"], out["completed"], out["correct"]), ("COMPLETED", 448, 448))
        self.assertTrue(out["target_448_correct_reached"])
        self.assertEqual(out["accuracy_percent"], 100)
        self.assertEqual(out["wall_seconds"], 401.0)
        self.assertEqual(out["by_cohort"]["diamond-members"]["completed"], 198)
        self.assertEqual(out["provider_status"]["synthetic"], 448)
        self.assertEqual(out["ledger_sha256"], self.combine(list(reversed(parts)))["ledger_sha256"])
        parts[1] = report(1, wrong=1)
        other = self.combine(parts)
        self.assertEqual((other["state"], other["completed"], other["correct"]), ("COMPLETED", 448, 447))
        self.assertFalse(other["target_448_correct_reached"])

    def test_missing_or_incomplete_is_not_a_full_score(self):
        for parts, n in (([report(0), report(1)], 224),
                         ([report(0), report(1, completed=20, state="INCOMPLETE", failures=1)], 132)):
            out = self.combine(parts)
            self.assertEqual(out["state"], "INCOMPLETE")
            self.assertEqual(out["completed"], n)
            self.assertIsNone(out["accuracy_percent"])
            self.assertFalse(out["target_448_correct_reached"])

    def test_duplicate_wrong_revision_attempt_and_coverage_rejected(self):
        base = [report(i) for i in range(4)]
        with self.assertRaises(ValueError):
            self.combine([base[0], base[0]])
        for field, value in (("source_commit", "e"*40), ("run_id", "2"), ("run_attempt", "2"),
                             ("input_sha256", "d"*64), ("source_files_sha256", {"synthetic.py": "d"*64}),
                             ("expected_index_sha256", "e"*64), ("completed_index_sha256", "e"*64),
                             ("prior_run_reuse", True), ("segment_requested", 111)):
            parts = copy.deepcopy(base)
            parts[3][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.combine(parts)

    def test_false_seal_and_broken_score_counters_rejected(self):
        parts = [report(0, completed=111)]
        with self.assertRaises(ValueError):
            self.combine(parts)
        parts = [report(0)]
        parts[0]["by_domain"] = {}
        with self.assertRaises(ValueError):
            self.combine(parts)
        parts = [report(0)]
        parts[0]["totals"]["paired_gain"] = 999
        with self.assertRaises(ValueError):
            self.combine(parts)

    def test_workflow_keeps_four_sequential_fresh_partitions(self):
        main = (ROOT/".github/workflows/gpqa-main.yml").read_text()
        segment = (ROOT/".github/workflows/gpqa-main-segment.yml").read_text()
        for i in range(4):
            self.assertRegex(main, rf"(?m)^  segment-{i}:\n" +
                             (rf"    needs: segment-{i-1}\n" if i else "") +
                             rf"    uses: \./\.github/workflows/gpqa-main-segment\.yml\n"
                             rf"    with:\n      segment: {i}\n")
        self.assertIn("cancel-in-progress: false", main)
        self.assertIn("r['index'] % 4 == segment", segment)
        self.assertIn("indexes == expected and not failed", segment)
        self.assertIn("prior_run_reuse=False", segment)
        self.assertIn("GPQA_SEGMENT=\"$GPQA_SEGMENT\"", segment)
        self.assertIn("inputs.predecessor != ''", segment)
        self.assertIn("gpqa-main-transport-", segment)
        self.assertNotIn("resume-from", segment)
        # Compile every shell-embedded Python script without executing it.
        for workflow in (main, segment):
            scripts = re.findall(r"(?ms)^          (?:python [^\n]*|cat [^\n]*)<<'PY'\n(.*?)^          PY$", workflow)
            self.assertTrue(scripts)
            for script in scripts:
                compile(textwrap.dedent(script), "embedded_ci_script", "exec")


if __name__ == "__main__":
    unittest.main()
