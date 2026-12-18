"""Only document evidence can license the comparison. Use generated records."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


class ServiceRecords(unittest.TestCase):
    def check(self, q, record, options, expected=None):
        for k in range(len(options)):
            ordered = options[k:] + options[:k]
            args = q, ordered, ({"本文": record},), "choice"
            result = propose(*args)
            if expected is None:
                self.assertIsNone(result)
                continue
            self.assertIsNotNone(result)
            self.assertEqual(ordered[result.index], expected)
            self.assertTrue(verify(*args, result))
            self.assertFalse(verify(*args, replace(result, facts=("unsupported",))))
            self.assertFalse(verify(q, ordered, ({"本文": record + "\nUpdated"},), "choice", result))

    def test_spacing(self):
        q = "Using the visit cadence, which follow-up interval fits?"
        doc = ("Date: Saturday, March 16, 2024\nAppointment Status: CONFIRMED\n"
               "Service: Cut\nNotes: Last cut 2/29/24.")
        choices = ["1 week: Around one week", "2 weeks: Roughly two weeks", "17 days: Exactly seventeen"]
        self.check(q, doc, choices, choices[1])
        self.check(q, doc.replace("Saturday, March 16", "March 17"), choices, choices[2])
        self.check(q, doc.replace("2/29/24", "March 9, 2024"), choices, choices[0])
        for other in (doc.replace("2/29", "2/30"), doc.replace("2/29", "3/2"),
                      doc.replace("2/29", "3/19"), doc.replace("Saturday", "Sunday"),
                      doc.replace("Last cut", "Last trim"), doc.replace("Last", "Not last"),
                      doc + "\nStatus: canceled", doc + "\nPrevious cut 2024-03-09",
                      doc + "\nDate: unknown", doc.replace("CONFIRMED", "TENTATIVE")):
            self.check(q, other, choices)
        self.check(q, doc, [c.replace("Roughly", "Exactly") for c in choices])
        self.check(q, doc, choices + ["15 days: Observed interval", "15 days: Another interval"])

    def test_qa_report(self):
        q = "Which sensory evidence supports the rejection?"
        doc = ("Aroma: Unacceptable - musty instead of expected fresh lemon.\n"
               "Flavor: Failed - bitter attack, expected mild sweetness.")
        choices = ["Detailed: Aroma and flavor descriptors linked to criteria",
                   "Unsupported: The report includes only a preference"]
        self.check(q, doc, choices, choices[0])
        for variant in (doc.replace("bitter", "not bitter"), doc.replace("musty", "off"),
                        doc.replace("expected", "noted"), doc + "\nTaste: passed",
                        doc.replace("mild sweetness", "not sweet"), doc + "\nRejection reversed"):
            self.check(q, variant, choices)
        self.check(q, doc, choices + ["Alternate: " + choices[0].split(": ")[1]])

    def test_recovery(self):
        q = "How clearly does the report specify whether the repair is billable?"
        doc = "Client Notification: Pending\nCost Recovery: Billable to client under clause 2.4."
        choices = ["Complete: Identifies the clause, recovery status (billable or otherwise) and notification state",
                   "Partial: A clause is identified but payment responsibility is unclear"]
        self.check(q, doc, choices, choices[0])
        self.check(q, doc.replace("Billable", "Non-billable"), choices, choices[0])
        for variant in (doc.replace("Pending", "unknown"), doc.replace("clause", "estimate"),
                        doc + " Absorbed internally.", doc + "\nClient notification: completed",
                        doc + " Conditional.", doc + "\nRevised: Non-billable"):
            self.check(q, variant, choices)
        self.check(q, doc, ["Same: " + c for c in choices])
        self.check(q, doc, choices + [choices[0]])
