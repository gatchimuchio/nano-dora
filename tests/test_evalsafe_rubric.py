"""Synthetic ledgers and labelled records. No benchmark answers."""
from dataclasses import replace
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.rubric import propose, verify

SHEET = """Employee: A
Mon 03/01 0815-1115 3 hrs (Sales)
Tue 03/02 1015-1315 3 hrs (Sales)
Wed 03/03 SICK LEAVE 3 hrs PTO Code: S
Employee: B
Mon 03/01 0900-1800 8.5 hrs (Office)
Tue 03/02 ABSENT - UNEXCUSED
Wed 03/03 VACATION 3 hrs PTO Code: V
Report: unexcused absence on 03/02"""


class LedgerTests(unittest.TestCase):
    def check(self, q, options, text, expected, kind="choice"):
        for order in permutations(options):
            inputs = q, order, ({"本文": text},), kind
            proof = propose(*inputs)
            self.assertIsNotNone(proof)
            self.assertEqual(order[proof.index], expected)
            self.assertTrue(verify(*inputs, proof))
            self.assertFalse(verify(*inputs, replace(proof, facts=())))
            self.assertFalse(verify(q, order, ({"本文": text + "\n"},), kind, proof))

    def test_absence_counts_records_once(self):
        q = "Count unexcused absences across all employees."
        options = ("One unexcused absence: exactly one", "Two unexcused absences: exactly two")
        self.check(q, options, SHEET, options[0])
        for doc in (SHEET.replace("ABSENT - UNEXCUSED", "ABSENT"), SHEET.replace("Tue 03/02", "Tue 03/01")):
            self.assertIsNone(propose(q, options, ({"本文": doc},), "choice"))

    def test_shift_headcount_is_not_total_hours(self):
        q = "Which station had the highest number of employee-shifts?"
        options = ("Office station: office had most", "Sales station: sales had most")
        self.check(q, options, SHEET, options[1])
        for doc in (SHEET.replace("Tue 03/02 1015-1315 3 hrs (Sales)", "Tue 03/02 OFF"),
                    SHEET.replace("(Sales)", "unknown"), SHEET.replace("Tue 03/02", "Tue 03/01")):
            self.assertIsNone(propose(q, options, ({"本文": doc},), "choice"))
        self.assertIsNone(propose(q.replace("employee-shifts", "hours"), options, ({"本文": SHEET},), "choice"))

    def test_ordinal_criterion_not_label_magnitude(self):
        options = ("1: Consistent codes distinguish sick leave and vacation.",
                   "4: Inconsistent codes leave vacation ambiguous.")
        q = "Rate paid time off coding."
        self.check(q, options, SHEET, options[0], "score")
        conflict = SHEET.replace("Code: V", "Code: S")
        self.assertIsNone(propose(q, options, ({"本文": conflict},), "score"))

    def test_report_period_is_not_submission_period(self):
        q = "Which quarter and year does the staff report cover?"
        doc = "Document Title: Staff Report — Q3 2027\nSubmitted: February 2028"
        options = ("5: The staff report covers the third quarter of 2028.",
                   "2: The staff report covers the third quarter of 2027.")
        self.check(q, options, doc, options[1], "score")
        for bad in (doc + "\nPeriod: Q1 2027", doc.replace("Q3 2027", "Q3"), doc.replace("Staff", "Sales")):
            self.assertIsNone(propose(q, options, ({"本文": bad},), "score"))

    def test_count_attended_sessions_requires_evidence(self):
        q = "How many class sessions were held?"
        doc = "Student | 4/1 | 4/8 | 4/15\nA | P | A | P\nB | P | P | A"
        options = ("Two sessions: two meetings", "3 sessions: three meetings")
        self.check(q, options, doc, options[1])
        for bad in (doc.replace("4/15", "4/1"), doc.replace("4/1 ", "4/31 "),
                    doc.replace("B | P | P", "B | P | A"), doc + "\nOne class canceled"):
            self.assertIsNone(propose(q, options, ({"本文": bad},), "choice"))

    def test_fields_must_bind_the_requested_quantity(self):
        q = "What is the payment method?"
        options = ("Cash: settled in currency", "Card: settled electronically")
        self.check(q, options, "Payment method: Cash", options[0])
        self.check("What is the credit risk?", ("High: high risk", "Low: low risk"),
                   "Credit risk: Low", "Low: low risk")
        for bad in ("Payment method: Cash\nPayment method: Card", "Payment method: not cash",
                    "Old payment method: Card", "Payment status: Cash"):
            self.assertIsNone(propose(q, options, ({"本文": bad},), "choice"))
        labels = ("By specific calendar date: a date", "Later: unknown")
        self.check("What is the completion deadline?", labels, "Completion deadline: July 2, 2026", labels[0])
        self.assertIsNone(propose("What is the completion deadline?", labels,
                                  ({"本文": "Completion deadline: June 31, 2025"},), "choice"))

    def test_person_role_and_count_are_explicit(self):
        q = "Who referred this customer?"
        labels = ("Staff referral: an employee", "Former customer referral: former customer")
        text = "Referred by J. Doe (staff)."
        self.check(q, labels, text, labels[0])
        self.assertIsNone(propose(q, labels, ({"本文": text + "\n" + text},), "choice"))
        q = "How many workers were exposed to heat during the water disruption?"
        labels = ("Crew (1-3 workers): small", "Group (4-9 workers): medium")
        text = "Six workers were without water during peak heat."
        self.check(q, labels, text, labels[1])
        self.assertIsNone(propose(q, labels, ({"本文": text.replace("Six", "Several")},), "choice"))

    def test_rate_scoped_by_facility_and_unit(self):
        q = "What interest rate applies under the XYZ credit facility?"
        labels = ("Fixed rate between 1% and 3% per annum: lower", "Fixed rate between 3% and 7% per annum: upper")
        text = "The XYZ facility bears interest at a fixed rate of 2.4% per annum."
        self.check(q, labels, text, labels[0])
        for bad in (text.replace("XYZ", "ABC"), text.replace("2.4", "3"), text.replace("annum", "month"),
                    text.replace("XYZ", "proposed XYZ")):
            self.assertIsNone(propose(q, labels, ({"本文": bad},), "choice"))

    def test_timestamp_and_duration(self):
        q = "Find when the condition started and how long it is expected to last on the sign."
        labels = ("6: start time only", "2: start time and expected duration in labeled fields for verification")
        text = "Start time: 9:23 AM | Date: May 21, 2025\nExpected duration: 3 hours"
        self.check(q, labels, text, labels[1], "score")
        for bad in (text.replace("9:23", "9:88"), text.replace("May 21", "May 33"), text.replace("3 hours", "TBD")):
            self.assertIsNone(propose(q, labels, ({"本文": bad},), "score"))

    def test_fault_voltage_compared_with_local_spec(self):
        q = "What electrical condition does the freeze frame show during the fault?"
        labels = ("Low or unstable voltage condition: low", "Overvoltage condition: high")
        text = "Freeze frame data: record\nVoltage at time of fault: 6V (spec: 7-9V)"
        self.check(q, labels, text, labels[0])
        self.check(q, labels, text.replace("6V", "10V"), labels[1])
        self.assertIsNone(propose(q, labels, ({"本文": text.replace("6V", "6mV")},), "choice"))

    def test_receipt_requires_both_time_and_late_policy(self):
        q = "When must a proposal be received under the submission deadline?"
        labels = ("Postmark deadline: by mail", "Hard receipt deadline with time: receipt by specific time")
        text = "Proposals must be received no later than 10:30 AM on April 6, 2027."
        self.check(q, labels, text + "\nLate submissions will be rejected.", labels[1])
        self.assertIsNone(propose(q, labels, ({"本文": text},), "choice"))
