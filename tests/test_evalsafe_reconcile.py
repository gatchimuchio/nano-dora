"""Independent synthetic report snippets and counterfactuals."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class ReconcileTest(unittest.TestCase):
    def check(self, question, body, expected):
        choices = ("False: contradicted", "True: supported")
        for current in (choices, choices[::-1]):
            args = question, current, ({"本文": body},), "noul"
            result = propose(*args)
            if expected is None:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result, question)
            self.assertEqual(current[result.index].partition(":")[0], str(expected))
            self.assertTrue(verify(*args, result))
            self.assertFalse(verify(*args, replace(result, facts=("bad",))))

    def test_phone_scopes(self):
        body = ("For exam questions:\nPhone: (212) 555-0101\n\n"
                "For benefits questions:\nPhone: (212) 555-0102")
        q = "Does the FAQ list separate phone numbers for exam inquiries and benefits inquiries?"
        self.check(q, body, True)
        self.check(q, body.replace("0102", "0101"), False)
        self.check(q, body.replace("questions:\nPhone", "questions:\nOffice:\nPhone"), None)
        self.check(q.replace("separate", "no separate"), body, None)

    def test_month_units(self):
        body = "The eligible list is valid for eighteen (18) months."
        q = "The eligible list is valid for longer than one year."
        self.check(q, body, True)
        self.check(q.replace("one year", "two years"), body, False)
        self.check(q.replace("one year", "two days"), body, None)
        self.check(q, body.replace("18", "16"), None)
        self.check(q, body + "\nThe eligible list is valid for 6 months.", None)

    def test_variant_frequencies(self):
        body = ('Primary inconsistency affects the term "book-case" / "bookcase" / "book case" '
                'throughout chapter 9.\nFrequency: 9 instances total across the 2-page section. '
                'Breakdown: 5 hyphenated, 3 open form, 1 closed form.')
        q = "Most frequently occurring variant of the compound term appears at least five times."
        self.check(q, body, True)
        self.check(q.replace("at least", "more than"), body, False)
        self.check(q, body.replace("9 instances", "8 instances"), None)
        self.check(q, body.replace("book-case", "book-club"), None)
        self.check(q.replace("times", "times in footnotes"), body, None)

    def test_registration(self):
        body = ("Target specifications (manufacturer standard)\n"
                "Registration tolerance: ±0.3mm front edge, ±0.1mm side edge\n"
                "Adjustment settings applied - current session\nMeasured deviations from target\n"
                "Front edge registration: -0.3mm (within spec)\nSide edge registration: +0.2mm (out of spec)\n"
                "Previous calibration comparison (last session: 2026-07-12)")
        q = "Did the positioning accuracy measurements fall within manufacturer-specified tolerances?"
        self.check(q, body, False)
        self.check(q, body.replace("0.2mm (out of", "0.1mm (within"), True)
        self.check(q, body.replace("out of", "within"), None)
        self.check(q, body.replace("0.2mm", "0.2cm"), None)

    def test_single_spindle(self):
        body = "Op 12 - turning\nSpindle: 900 RPM\nFeed: 0.01 IPR rough, 0.008 IPR finish"
        q = "Spindle speed for finish turning is at least double the speed used for rough turning."
        self.check(q, body, False)
        self.check(q, body.replace("RPM", "RPM rough, 1900 RPM finish"), True)
        self.check(q, body.replace("RPM", "RPS"), None)
        self.check(q, body + "\nSpindle: 1900 RPM finish", None)
        self.check(q.replace("at least", "not quite"), body, None)

    def test_balances(self):
        body = ("Budget variance by training category\nBlue group\nAnnual budget allocation: $800\n"
                "Q1-Q2 projected: $400\nQ1-Q2 actual: $500\nVariance: +$100 (25% over budget)\n"
                "Participants: 10 vs. 5 projected\nGreen group\nAnnual budget allocation: $900\n"
                "Q1-Q2 projected: $500\nQ1-Q2 actual: $400\nVariance: -$100 (20% under budget)\n"
                "Participants: 5 vs. 10 projected\nRemaining budget availability\n"
                "Blue group: $300\nGreen group: $500\nTotal available: $800")
        q = "The per-participant cost for blue training is lower than its budgeted per-participant rate."
        self.check(q, body, True)
        self.check(q.replace("blue", "green"), body, False)
        self.check(q.replace("blue", "group"), body, None)
        self.check(q.replace("blue", "blue and green"), body, None)
        self.check(q, body.replace("$300", "$330"), None)
        self.check(q, body.replace("+$100", "-$100"), None)
        self.check(q, body.replace("10 vs.", "0 vs."), None)
        self.check("Blue training has spent a larger share of its annual budget by midyear than green has.",
                   body, True)
        self.check("At least half of the training categories are tracking within ±20% of budget.", body, True)
        self.check("At least half of the training categories are tracking within ±19% of budget.", body, False)

    def test_previous_month(self):
        body = ("Monthly marketing metrics report\nAcme - January 2025\n"
                "Organic visibility score: 12% (-6% MoM)")
        q = "Organic search visibility improved compared to December 2024."
        self.check(q, body, False)
        self.check(q.replace("December", "November"), body, None)
        self.check(q, body.replace("-6%", "+6%"), True)
        self.check(q, body.replace("MoM", "YoY"), None)
        self.check(q.replace("improved", "improved by 10%"), body, None)

    def test_platform_totals(self):
        body = ("Monthly marketing metrics report\nAcme - April 2025\n"
                "Total brand mentions: 13\nA: 8\nB: 5")
        q = "B accounted for the highest mention volume among all social platforms tracked."
        self.check(q, body, False)
        self.check(q.replace("highest", "lowest"), body, True)
        self.check(q, body.replace("13", "10"), None)
        self.check(q, body.replace("A:", "B:"), None)
        self.check(q, body.replace("A: 8", "A: 8\n\nOther:"), None)
