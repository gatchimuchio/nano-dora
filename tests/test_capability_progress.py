"""Audit the published counts without loading private inputs or answer keys."""
from pathlib import Path
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CapabilityProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = [(ROOT / name).read_text(encoding="utf-8") for name in ("README.md", "README.en.md")]
        paths = [re.search(r"\((benchmarks/capability-progress-\d+\.json)\)", s) for s in cls.docs]
        if not all(paths) or paths[0][1] != paths[1][1]:
            raise AssertionError("Both READMEs must reference the same benchmark snapshot")
        cls.data = json.loads((ROOT / paths[0][1]).read_bytes())

    def test_full_populations_and_impacts(self):
        for name in ("when2call", "mmlu_pro", "evalsafe"):
            row = self.data[name]
            impact = row["impact"]
            self.assertEqual(row["net_correct"], impact["gain"] - impact["regression"])
            self.assertLessEqual(impact["adopted_correct"], impact["adopted"])
            self.assertLessEqual(impact["adopted"], impact["proposed"])
            if "local_coverage" in row:
                c = row["local_coverage"]
                self.assertEqual(c["denominator"], row["rows"])
                self.assertEqual(c["known_correct"] + c["known_noncorrect"] + c["unmeasured"], row["rows"])
                self.assertEqual(c["max_possible_correct"], c["known_correct"] + c["unmeasured"])
            if "on" not in row:
                continue
            for side in ("off", "on"):
                v = row[side]
                self.assertEqual(v["correct"] + v["wrong_answers"] + v["unanswered"], row["rows"])
                self.assertAlmostEqual(v["accuracy"], v["correct"] / row["rows"])
            self.assertEqual(row["net_correct"], row["on"]["correct"] - row["off"]["correct"])

    def test_when2call_breakdown_in_both_languages(self):
        row = self.data["when2call"]
        groups = row["post_scoring_only_by_target_kind"].values()
        fields = ("rows", "baseline_correct", "on_correct", "wrong", "suspended")
        totals = [row["rows"], row["off"]["correct"], row["on"]["correct"],
                  row["on"]["wrong_answers"], row["on"]["unanswered"]]
        self.assertEqual([sum(g[k] for g in groups) for k in fields], totals)
        for doc in self.docs:
            text = doc.replace("**", "")
            for values in [totals, *([g[k] for k in fields] for g in groups)]:
                self.assertIn("| " + " | ".join(f"{v:,}" for v in values) + " |", text)
            self.assertIn(f'{row["on"]["accuracy"]:.2%}', doc)
            self.assertIn(f'{row["on"]["decision_score"]:.4f}', doc)

    def test_proposals_and_partial_results(self):
        combined = self.data["combined_proposal_check"]
        w, e = self.data["when2call"], self.data["evalsafe"]
        self.assertEqual(combined["rows"], w["rows"] + e["rows"])
        self.assertEqual(combined["proposals"], w["impact"]["proposed"] + e["impact"]["proposed"])
        self.assertEqual(combined["disagreements"], 0)
        impact = e["impact"]
        self.assertEqual(e["net_correct"],
                         impact["on_correct_on_proposed"] - impact["off_correct_on_proposed"])
        if e["mode"] == "impact":
            self.assertEqual(e["local_coverage"]["unmeasured"], impact["not_executed_unchanged"])
            self.assertEqual(e["rows"], impact["proposed"] + e["unresolved_candidate_limit_errors"]
                             + e["local_coverage"]["unmeasured"])

    def test_other_scores_in_both_languages(self):
        m = self.data["mmlu_pro"]
        e = self.data["evalsafe"]
        rows = {
            "[MMLU-Pro]": (m["rows"], m["on"]["correct"], m["on"]["wrong_answers"],
                            m["on"]["unanswered"], f'{m["on"]["accuracy"]:.2%}'),
            "[EvalSafe-O*NET-AA]": (e["rows"], e["impact"]["adopted"], e["impact"]["adopted_correct"],
                                   e["unresolved_candidate_limit_errors"], e["local_coverage"]["unmeasured"],
                                   e["impact"]["off_correct_on_proposed"], e["net_correct"]),
        }
        for doc in self.docs:
            for label, expected in rows.items():
                lines = [s for s in doc.splitlines() if s.startswith("| " + label + "(")]
                self.assertEqual(len(lines), 1)
                tokens = re.findall(r"(?<![0-9.,])\d[0-9,]*(?:\.\d+%)?", lines[0].split("|", 2)[2])
                tokens = {v.rstrip(",") for v in tokens}
                for value in expected:
                    self.assertIn(value if isinstance(value, str) else f"{value:,}", tokens)
