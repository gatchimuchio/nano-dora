"""Independent counterfactuals for typed record witnesses."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.records import propose, verify


class RecordTest(unittest.TestCase):
    def check(self, q, text, expected):
        options = ("False: does not hold", "True: holds")
        materials = ({"本文": text},)
        args = q, options, materials, "noul"
        p = propose(*args)
        if expected is None:
            self.assertIsNone(p)
            return
        self.assertIsNotNone(p, q)
        self.assertEqual(options[p.index].split(":")[0], str(expected))
        self.assertTrue(verify(*args, p))
        self.assertFalse(verify(*args, replace(p, index=True)))
        self.assertFalse(verify(*args, replace(p, facts=("forged",))))
        self.assertFalse(verify(q, options, ({"本文": text + " "},), "noul", p))
        self.assertFalse(verify(q, options, materials, "choice", p))
        self.assertIsNone(propose(q, options, materials*2, "noul"))

    def test_subject_and_units(self):
        q = "The estimated correction time exceeds two hours."
        for value, result in (("120 minutes", False), ("2 hours 1 minute", True),
                              ("2 m", None), ("3 days", True), ("2.001 hours", True)):
            self.check(q, f"Elapsed time: 4 hours\nEstimated correction time: {value}", result)
        self.check(q, "Estimated correction time: 2 hours\nEstimated correction time: 3 hours", None)
        self.check(q, "The contractor didn't share a time.", None)
        self.check(q.replace("exceeds", "does not exceed"), "Estimated correction time: 7 hours", None)

    def test_dates_and_time_zones(self):
        q = "Does the follow-up appointment fall within two days of the service date?"
        t = "Date of service: 2024-02-28\nNext appointment scheduled:\nDate: March 1, 2024 at 12:15 PM"
        self.check(q, t, True)
        self.check(q, t.replace("March 1", "March 2"), False)
        self.check(q, t.replace("March 1", "March 32"), None)
        self.check(q, t.replace("2024-02-28", "03/02/2024"), None)
        q = "The total planned downtime duration is 4 hours."
        t = "Planned downtime\nStart: 11:15 AM PST\nEnd: 3:15 PM PST"
        self.check(q, t, True)
        self.check(q, t.replace("PM PST", "PM GMT"), None)
        self.check(q, t.replace("3:15 PM", "3:15 AM"), None)

    def test_weekday_consistency(self):
        q = "The scheduled appointment date falls on a weekend."
        self.check(q, "Appointment\nDate: Saturday, January 1, 2000", True)
        self.check(q, "Appointment\nDate: Sunday, January 1, 2000", None)
        self.check(q, "Appointment\nDate: January 3, 2000", False)
        self.check(q, "Meeting\nDate: January 3, 2000", None)

    def test_time_under_alternative_readings(self):
        q = "The average session duration exceeded 60 seconds."
        self.check(q, "Avg. session duration: 1:20", True)
        self.check(q, "Avg. session duration: 0:30", None)

    def test_structured_rate_and_conflicts(self):
        q = "Was the webinar attendance rate (attendees as percentage of registrants) above 25% for the April sessions?"
        t = "Webinar Series: Accounting (Apr 4, 18)\nRegistration: 80 total\nAttendance: 20 (25% attendance rate)"
        self.check(q, t, False)
        self.check(q.replace("above", "at least"), t, True)
        self.check(q, t.replace("25%", "35%"), None)
        self.check(q, t.replace("Apr", "Feb"), None)
        self.check(q, t.replace("80 total", "0 total"), None)

    def test_deposit_and_balance(self):
        q = "The total guaranteed compensation exceeds ten thousand dollars."
        t = "Performance fee: $10,000.01\nDeposit: $3000\nBalance: $7,000.01"
        self.check(q, t, True)
        self.check(q, t.replace(".01", ".00"), False)
        self.check(q, t.replace("3000", "2000"), None)

    def test_counting_roster_and_normalized_range(self):
        t = ("No. | Name | Emp ID | Department | Role\n01 | Lea | 99 | A | QA\n02 | Ben | 89 | B | QA\n"
             "Total participants: 2\nNo. | Name | Proof | Total Score | Status\n"
             "01 | Lea | 3/6 | 3/6 | Pass\n02 | Ben | 5/6 | 5/6 | Pass")
        q = "The difference between the highest and lowest individual assessment scores spans more than 33 percentage points."
        self.check(q, t, True)
        self.check(q.replace("33", "34"), t, False)
        self.check(q, t.replace("89", "99"), None)
        self.check(q, t.replace("participants: 2", "participants: 3"), None)
        self.check(q, t.replace("5/6", "5/8"), None)

    def test_opposed_predicates_require_a_record(self):
        q = "The passenger's boarding pass displayed a PreCheck indicator at the time of screening."
        positive = "The boarding pass displayed a PreCheck indicator."
        negative = "The boarding pass did not display a PreCheck indicator."
        self.check(q, positive, True)
        self.check(q, negative, False)
        self.check(q, positive + "\n" + negative, None)
        self.check(q, "The passenger displayed a card.", None)
        self.check(q, "A PreCheck indicator was discussed.", None)

    def test_exact_category_and_actor(self):
        q = "The service status is shown as “Approved.”"
        self.check(q, "Service Status: Approved", True)
        self.check(q, "Service Status: Rejected", False)
        self.check(q, "Service Status: Deferred", None)
        self.check(q, "Payment Status: Approved", None)
        q = "Dale Reed's porosity is documented as high or damaged."
        self.check(q, "Client: Dale Reed\nPorosity: High", True)
        self.check(q, "Client: Xena Lane\nPorosity: High", None)

    def test_inconsistent_epoch(self):
        q = "Does the cache TTL for search results exceed 60 seconds?"
        self.check(q, "Search\nRedis lookup with 1min TTL\nTTL: 60 seconds", False)
        self.check(q, "Search\nRedis lookup with 1min TTL\nTTL: 61 seconds", None)

    def test_direct_label_and_call(self):
        q = "The unit price is listed per meter rather than per yard."
        self.check(q, "Retail price: $8/yard", False)
        self.check(q, "Retail price: $1.25/meter", True)
        self.check(q, "Retail price: $3/foot", None)
        q = "The customer's preferred follow-up method is email rather than phone."
        self.check(q, "Confirmed callback number (mobile – prefers call btwn 2-6 pm)", False)
        self.check(q, "Phone number: 100\nAddress: example", None)
