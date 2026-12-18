"""Oversized choice sets must keep every original competitor."""
import sys
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.capability import propose, admit_wide, verify
from run_capabilities import evaluate


def example():
    choices = [f"Increase of {n}-{n+1}%: The rate is strictly inside that band." for n in range(54)]
    return dict(request_id="evs-public-synthetic", question="What is the percentage increase in premium?",
                kind="choice", candidates=choices,
                materials=[{"識別子":"document", "本文":"Current monthly premium: $200\nNew monthly premium: $293"}])


class FieldTest(TestCase):
    def test_global_selection_covers_every_competitor_including_tail(self):
        row = example()
        p = propose("evalsafe", row)
        self.assertEqual(p.evidence.index, 46)
        self.assertTrue(verify("evalsafe", row, p))
        result = evaluate(("evalsafe", row, False))
        self.assertEqual(result["off"]["state"], "ERROR")
        self.assertTrue(result["adopted"])
        self.assertEqual(result["on"]["selected_index"], 46)
        windows = result["on"]["windows"]
        self.assertEqual(len(windows), 3)
        self.assertTrue(all(46 in w and 2 <= len(w) <= 26 for w in windows))
        self.assertEqual(set().union(*windows), set(range(54)))
        reverse = dict(row, candidates=row["candidates"][::-1])
        self.assertEqual(propose("evalsafe", reverse).evidence.index, 7)
        self.assertFalse(verify("evalsafe", reverse, p))

    def test_local_failure_cannot_confirm_global_claim(self):
        row = example()
        p = propose("evalsafe", row)
        candidate = row["candidates"][46]
        good = {"状態":"COMMIT", "採用":{"ラベル":"Z", "本文":candidate}}
        with patch("modules.capability._admit_window", side_effect=(good, None)) as call:
            self.assertIsNone(admit_wide(row, p))
            self.assertEqual(call.call_count, 2)
        with patch("modules.capability._admit_window", return_value=None):
            result = evaluate(("evalsafe", row, False))
            self.assertEqual(result["off"], result["on"])
            self.assertFalse(result["adopted"])

    def test_cross_window_overlap_boundary_and_period(self):
        row = example()
        choices = list(row["candidates"])
        choices[-1] = "Income increase of 46–48%: Fits the same numerical band."
        self.assertIsNone(propose("evalsafe", dict(row, candidates=choices)))
        text = row["materials"][0]["本文"]
        for changed in (text.replace("$293", "$294"), text.replace("monthly", "annual", 1),
                        text+"\nNew monthly premium: $282", text.replace("$200", "$0")):
            self.assertIsNone(propose("evalsafe", dict(row, materials=[{"識別子": "document", "本文": changed}])))

    def test_criterion_changes(self):
        cases = [
            ("Which interval is used for course alignment?", "Every 3rd course = alignment check",
             ["Every second course", "Every third course"]),
            ("Which starting physical principle begins the derivation?", "Starting from energy conservation:",
             ["Hydrostatic equilibrium", "Energy conservation"]),
            ("Which tool stock transaction is recorded?", "☒ Sharpened and reinstalled",
             ["New tool issued from stock", "Tool returned to service after sharpening"]),
            ("How is the job number provided?", "Job Number: QA-75",
             ["Numeric-only job number", "Dedicated field with alphanumeric reference"]),
            ("Who should I contact for benefits enrollment?", "For benefits questions:\nBenefits Team",
             ["Payroll team", "Benefits office"]),
        ]
        for q, evidence, choices in cases:
            with self.subTest(question=q):
                r = dict(example(), question=q, candidates=[v + ": Checked against the form." for v in choices],
                         materials=[{"識別子":"document","本文":evidence}])
                p = propose("evalsafe", r)
                self.assertEqual(p.evidence.index, 1)
                self.assertTrue(verify("evalsafe", r, p))
                self.assertFalse(verify("evalsafe", dict(r, question=q+"?"), p))
