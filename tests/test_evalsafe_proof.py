"""Synthetic records only, no reference decisions."""

from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify


BOOL = ("True: The claim holds.", "False: The claim fails.")


def inputs(question, text, labels=BOOL, kind="noul"):
    return question, labels, ({"識別子": "document", "本文": text},), kind


class EvalSafeEvidenceTest(unittest.TestCase):
    def assert_selects(self, args, selection):
        q, choices, materials, kind = args
        for order in permutations(choices):
            case = q, order, materials, kind
            result = propose(*case)
            self.assertIsNotNone(result)
            self.assertEqual(order[result.index], selection)
            self.assertTrue(verify(*case, result))
            self.assertFalse(verify(*case, replace(result, facts=())))
            self.assertFalse(verify(*case, replace(result, index=(result.index+1) % len(choices))))

    def test_quantity_preserves_field_operator_and_units(self):
        doc = "Turnaround: 2.40 hours\nInspection: 3 hours"
        self.assert_selects(inputs("Is turnaround at least 2.4 hours?", doc), BOOL[0])
        self.assert_selects(inputs("Was the turnaround more than 2.4 hours?", doc), BOOL[1])
        self.assert_selects(inputs("Is inspection more than 2.4 hours?", doc), BOOL[0])
        for text in ("Turnaround: 3 minutes", "Turnaround: 3 hours or more",
                     "Turnaround: 3 hours\nTurnaround: 2 hours", "Delay: 3 hours"):
            self.assertIsNone(propose(*inputs("Is turnaround at least 2.4 hours?", text)))

    def test_presence_is_a_text_claim_and_not_event_truth(self):
        doc = "An inspection was not completed."
        self.assert_selects(inputs('Does the document contain the phrase "not completed"?', doc), BOOL[0])
        self.assert_selects(inputs('Does this document mention the word "complete"?', doc), BOOL[1])
        self.assertIsNone(propose(*inputs("Was the inspection completed?", doc)))

    def test_identity_requires_role_and_unambiguous_record(self):
        question = "Was Josie Bell the supervisor named on this form?"
        self.assert_selects(inputs(question, "Supervisor: Josie Bell"), BOOL[0])
        for body in ("Client: Josie Bell", "Supervisor: J. Bell", "Supervisor: Josie Bell\nSupervisor: Kai Lin"):
            self.assertIsNone(propose(*inputs(question, body)))

    def test_numeric_level_value_not_position(self):
        levels = ("2: Acceptable", "0: Insufficient", "4: Excellent")
        question = "What was the recorded readiness score?"
        self.assert_selects(inputs(question, "Readiness score: 0", levels, "score"), levels[1])
        for text in ("Readiness score: 1", "Quality score: 0", "Readiness score: 2\nReadiness score: 0"):
            self.assertIsNone(propose(*inputs(question, text, levels, "score")))

    def test_named_option_with_scope(self):
        choices = ("Metal shop: Repairs metal.", "Paint shop: Handles coating repair orders.")
        q = "Which shop handles coating repair orders?"
        self.assert_selects(inputs(q, "Paint shop handles coating repair orders.", choices, "choice"), choices[1])
        for text in ("Paint shop handles tool rentals.", "Paint shop does not handle coating repair orders.",
                     "Paint shop and Metal shop handle coating repair orders."):
            self.assertIsNone(propose(*inputs(q, text, choices, "choice")))

    def test_absence_of_words_does_not_support_a_negative_decision(self):
        q = "Does the report explicitly mention warranty exclusions?"
        labels = ("False: Warranty exclusions are not mentioned.", "True: Warranty exclusions are listed.")
        self.assertIsNone(propose(*inputs(q, "Review of transport routes and logistics plans for the next quarter.", labels)))

    def test_identifier_requires_positive_criterion_and_matching_label(self):
        q = "Is the serial number recorded in the report?"
        labels = ("True: A serial number is present.", "False: Serial number is absent.")
        args = inputs(q, "• Serial #: A15-628", labels)
        self.assert_selects(args, labels[0])
        for body in ("Ticket #: A15-628", "Serial #: unknown", "Serial #: 1234\nSerial #: 2354", "Serial #: N/A"):
            self.assertIsNone(propose(*inputs(q, body, labels)))
        self.assertIsNone(propose(*inputs(q.replace("recorded", "not recorded"), "Serial #: A15-628", labels)))

    def test_identifier_format_excludes_separators(self):
        q = "The item number contains at least six alphanumeric characters."
        self.assert_selects(inputs(q, "- Item #: 001-A19"), BOOL[0])
        self.assert_selects(inputs(q, "- Item #: 00-1-92"), BOOL[1])
        self.assertIsNone(propose(*inputs(q, "Invoice #: 001-A19")))

    def test_calendar_date_and_ambiguity(self):
        q = "The delivery date precedes the year 2025."
        self.assert_selects(inputs(q, "• Delivery date: February 29, 2024"), BOOL[0])
        self.assert_selects(inputs(q, "Delivery date: 2025-01-01"), BOOL[1])
        for body in ("Delivery date: 2023-02-29", "Delivery date: 02/03/2024", "Order date: 2024-01-02"):
            self.assertIsNone(propose(*inputs(q, body)))

    def test_measurement_alias_and_conversion(self):
        self.assert_selects(inputs("The fuel volume is greater than 18 liters.", "- Fuel quantity: 19 litres"), BOOL[0])
        self.assert_selects(inputs("Does gross mass exceed 100 kilograms?", "Gross mass: 200 lbs"), BOOL[1])
        self.assertIsNone(propose(*inputs("Does gross mass exceed 100 kilograms?", "Net mass: 200 kg")))

    def test_malformed_candidate_and_documents(self):
        q = "What is the listed status?"
        for choices in (("A: Set", "a: Unclear"), ("A: Set", "Missing")):
            self.assertIsNone(propose(*inputs(q, "Status: A", choices, "choice")))
        self.assertIsNone(propose(q, BOOL, (), "noul"))
        self.assertIsNone(propose(q, BOOL, ({"本文": " "},), "noul"))
        self.assertIsNone(propose(*inputs(q, "Status: A", BOOL, "other")))
        self.assertFalse(verify(*inputs(q, "Status: A"), None))

    def test_local_clock_and_elapsed_bounds(self):
        data = "Start Time: 11:30 AM    End Time: 1:30 PM"
        self.assert_selects(inputs("Is the start time before 12:00 PM?", data), BOOL[0])
        self.assert_selects(inputs("The duration exceeds two hours.", data), BOOL[1])
        for body in ("Start: 23:30\nEnd: 01:00", "Start: 09:00 EST\nEnd: 14:30 PST",
                     "Start: 10:21 AM\nEnd: 18:71", data + "\nEnd: 6:00 PM", data + "\nNext day"):
            self.assertIsNone(propose(*inputs("The duration exceeds two hours.", body)))

    def test_calendar_and_prefix(self):
        self.assert_selects(inputs("The workshop was held on a weekend.",
                                   "Workshop date: 2024-03-16"), BOOL[0])
        self.assert_selects(inputs("The workshop date falls in the month of April.",
                                   "Workshop date: 2024-03-16"), BOOL[1])
        q = 'The sample code starts with "0A-".'
        self.assert_selects(inputs(q, "Sample code: 0A-10"), BOOL[0])
        self.assert_selects(inputs(q, "Sample code: A-10"), BOOL[1])
        self.assertIsNone(propose(*inputs(q, "Sample code: pending")))

    def test_typed_price_and_year(self):
        q = "Is the courier service priced above thirty dollars?"
        data = "Courier service\nService price: $30.01"
        self.assert_selects(inputs(q, data), BOOL[0])
        self.assert_selects(inputs(q, data.replace("30.01", "30.00")), BOOL[1])
        for body in (data.replace("$", "€"), data.replace("Courier", "Towing"),
                     data + "\nService price: $25"):
            self.assertIsNone(propose(*inputs(q, body)))
        self.assert_selects(inputs("The model year is 2023 or older.", "Model year: 2023"), BOOL[0])

    def test_polarity_and_enumerated_fields(self):
        q = "Is the permit required?"
        self.assert_selects(inputs(q, "Permit required: No"), BOOL[1])
        self.assert_selects(inputs("Is the permit not required?", "Permit required: No"), BOOL[0])
        self.assertIsNone(propose(*inputs(q, "Permit required: Unknown")))
        q = "The form lists at least three reviewers."
        self.assert_selects(inputs(q, "Reviewers: Park; West; Jones"), BOOL[0])
        self.assert_selects(inputs(q, "Reviewers: Park; West"), BOOL[1])
        self.assertIsNone(propose(*inputs(q, "Reviewers: Park; West; etc.")))
