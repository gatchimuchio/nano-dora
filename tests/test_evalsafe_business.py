"""Synthetic, counterfactual work records. No evaluation rows or IDs."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class BusinessRecords(unittest.TestCase):
    def check(self, q, body, expected):
        options = ("True: holds", "False: contradicted")
        for order in (options, options[::-1]):
            args = q, order, ({"本文": body},), "noul"
            p = propose(*args)
            if expected is None:
                self.assertIsNone(p)
                continue
            self.assertIsNotNone(p, q)
            self.assertTrue(verify(*args, p))
            self.assertEqual(order[p.index].partition(":")[0], str(expected))
            self.assertFalse(verify(*args, replace(p, facts=())))

    def test_review_reconciles_severity_before_presence(self):
        doc = ("Total errors found: 9\nMinor errors: 3\nModerate errors: 5\nCritical errors: 1")
        q = "Were any critical errors identified?"
        self.check(q, doc, True)
        self.check(q, doc.replace("9", "8").replace("1", "0"), False)
        self.check(q, doc.replace("1", "0"), None)
        self.check(q, doc + "\nMajor errors: 3", None)
        self.check(q, doc + "\nCritical errors: 1", None)

    def test_scoped_error_count(self):
        q = "Were more than three grammar errors identified?"
        doc = "☒ Grammar check — Completed\nErrors found: 4"
        self.check(q, doc, True)
        self.check(q, doc.replace("4", "3"), False)
        self.check(q, doc.replace("Grammar", "Spelling"), None)
        self.check(q, doc.replace("☒", "☐"), None)

    def test_booking(self):
        q = "Does the appointment window span 40 minutes or less?"
        text = "Time: 11:50 AM - 12:30 PM (40 min)"
        self.check(q, text, True)
        self.check(q.replace("40", "39"), text, False)
        self.check(q, text.replace("40", "39"), None)
        self.check(q, text + "\n" + text, None)
        self.check("The service price exceeds ten dollars.", "Service price: $10.01", True)
        self.check("The service price exceeds ten dollars.", "Gratuity: $11", None)
        self.check("This client typically tips above 10%?", "Usually tips 10%.", False)

    def test_hold_duration(self):
        q = "Does the holding period extend beyond two days from the discovery date?"
        doc = "Date found: 2024-02-28\nHold until: 2024-03-02 (3-day retention)"
        self.check(q, doc, True)
        self.check(q.replace("two", "three"), doc, False)
        self.check(q, doc.replace("2024", "2023"), None)

    def test_inventory_consistent_variants(self):
        q = "Rice supply falls short of the established minimum."
        doc = "Item On hand Par\nWhite rice 2 bags 3\nBrown rice 4 bags 5"
        self.check(q, doc, True)
        self.check(q, doc.replace("4 bags", "9 bags"), None)
        self.check(q.replace("Rice", "Corn"), doc, None)
        self.check("White rice stock is recorded as being below par value.", doc, True)

    def test_checked_status(self):
        q = 'The checklist indicates the floor is currently in the "dry" stage rather than "wet."'
        doc = "Floor Status: ☒ Wet - stay out\n☐ Dry - clear"
        self.check(q, doc, False)
        self.check(q, doc.replace("☐", "☑"), None)
        self.check(q, doc.replace("☒", "☐"), None)
        self.check("The cleaning work involved scrubbing rather than sweeping.",
                   "Floor swept with plain water", False)

    def test_choices(self):
        q = "The cleaning method was selected from at least three alternative processing options."
        doc = "Cleaning method: ☑ Hand wash\n☐ Dry-clean\n☐ Wet wash"
        self.check(q, doc, True)
        self.check(q.replace("three", "four"), doc, False)
        self.check(q, doc.replace("☐ Dry", "☑ Dry"), None)
        self.check(q, doc.replace("Dry-clean", "Wet wash"), None)

    def test_hours(self):
        q = "Did any employee exceed 15 hours of regular time during this pay period?"
        doc = "Pay period total: 21 hrs (Regular: 17 / OT: 4)"
        self.check(q, doc, True)
        self.check(q, doc.replace("21", "22"), None)
        self.check(q.replace("15", "18"), doc, None)

    def test_si_prefix_case_and_mixed_units(self):
        q = "Were the insulation resistance values recorded in megohms?"
        doc = "Insulation resistance: 1,050 MΩ (Phase A), 950 MΩ (Phase B) - PASS"
        self.check(q, doc, True)
        self.check(q, doc.replace("Ω", "Ω"), True)
        self.check(q, doc.replace("MΩ", "mΩ"), False)
        self.check(q, doc.replace("MΩ", "mΩ", 1), None)
        self.check(q, doc.replace("MΩ", "mω"), None)
        phase = "Phase A showed higher insulation resistance than phase B during testing."
        self.check(phase, doc.replace("MΩ", "mΩ", 1), None)

    def test_phase_comparison(self):
        q = "Phase A showed higher insulation resistance than phase B during testing."
        doc = "Insulation resistance: 30 megohms (Phase A), 15 megohms (Phase B)"
        self.check(q, doc, True)
        self.check(q.replace("higher", "lower"), doc, False)
        self.check(q, doc.replace("15 megohms", "15 ohms"), None)
        self.check(q, doc.replace("Phase A", "Phase B"), None)
