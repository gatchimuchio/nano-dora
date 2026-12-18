"""Changed clocks, totals, appointments, rubric keys and responsible staff."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.service_log import propose


CLEAN = """Lobby cleaning log
Date: 4/23/2026  Shift: AM (7:00-3:00)  Clerk: Porter, T.
Task Checklist - Initial upon completion
[X] 7:10am - Swept (TP)
[X] 8:15am - Mopped w/ soap (TP)
[X] 9:00am - Wiped tables and chairs (TP)
[X] 2:32pm - Swept (AP)
Supply notes:
- Brooms in stock
"""

DISH = """Dishwashing tally sheet
Date: May 6, 2026   Shift: Lunch   Attendant: Lee Park
Start Time: 10:00 AM  End Time: 2:00 PM
Activity Time Log:
10:00 - Arrival
11:00 - Lunch orders
2:00 - Handoff complete
Source breakdown:
Cafe service
Supply notes:
10:45 - Glasses down to 7 clean
11:30 - Plates adequate
1:00 - Bowls running low in service area - restocked from storage reserve
Notes: No breakage. Dishwasher ran normally all shift.
"""

RECEIPT = """Service History Receipt
Date of Service: February 14, 2025
Time: 11:00 AM - 1:30 PM (2 hrs 30 min)
Stylist: Mia Frost
Services Rendered:
Haircut $40.00
Toner $10.00
Products used:
None
Charges:
Subtotal: $50.00
Sales Tax (7%): $3.50
Total: $53.50
Gratuity (12%): $6.00
Grand Total: $59.50
Payment method: Card
Transaction #: ABC-9
Authorization code: OK-8
Payment Approved: 1:33 PM
"""

BOOK = """Client consultation
Date: January 25, 2025
Next Appointment:
• Cut: Schedule for February 1, 2025 (1 week)
• Trim & Style service: Schedule for February 15, 2025 (3 weeks)
• Allow 2-hour appointment window
Ongoing Schedule:
Appointments only
"""

BARBER = """Appointment Entry - Barber
Time: 3:00 PM - 3:40 PM (40 min)
Service Price: $22.00
Barber: A. Bell (Station 5)
Appointment Status: Confirmed
Payment Method: Card on file
Billing Status: Pending completion
"""


class ServiceLogTests(unittest.TestCase):
    def check(self, q, doc, expected, kind="noul", opts=("True: yes", "False: no")):
        facts = None
        for order in permutations(opts):
            p = propose(q, order, [{"本文": doc}], kind)
            if expected is None:
                self.assertIsNone(p)
            else:
                self.assertIsNotNone(p, q)
                self.assertEqual(order[p.index].partition(":")[0], str(expected))
                if facts is not None:
                    self.assertEqual(p.facts, facts)
                facts = p.facts

    def test_cleaning_entry_count(self):
        q = "Does the number of cleaning tasks exceed four entries?"
        self.check(q, CLEAN, False)
        self.check(q.replace("four", "three"), CLEAN, True)
        self.check(q, CLEAN.replace("[X]", "[ ]", 1), None)
        self.check(q, CLEAN.replace("8:15am", "8:15pm"), None)
        self.check(q, CLEAN + "Correction: one added", None)

    def test_first_half(self):
        q = "Were all cleaning tasks handled by the same employee in the first half?"
        self.check(q, CLEAN, True)
        self.check(q, CLEAN.replace("9:00am", "11:00am"), None)
        self.check(q, CLEAN.replace("chairs (TP)", "chairs (SM)"), False)

    def test_timestamps(self):
        self.check("Are completion times recorded for mopping?", CLEAN, True)
        self.check("Any shorthand in cleaning tasks?", CLEAN, True)
        self.check("Did any cleaning task remain incomplete?", CLEAN, False)
        self.check("Did any cleaning task remain incomplete?", CLEAN + "Missed one", None)
        self.check("Were tables wiped throughout at intervals of two hours or less?", CLEAN, False)

    def test_stock_checks(self):
        q = "Was dishware inventory tracked at three or more distinct times?"
        self.check(q, DISH, True)
        self.check(q, DISH.replace("11:30", "10:45"), False)
        self.check(q, DISH.replace("10:45", "8:30"), None)
        self.check("Did shortages trigger use of backup stock in storage?", DISH, True)

    def test_machine_record(self):
        q = "Was the dishwashing machine operating normally for the entire shift?"
        self.check(q, DISH, True)
        self.check(q, DISH + "It stopped at 11", None)
        self.check("Do notes show dishwashing equipment was not fully operational?", DISH, False)
        q = "Was a breakage incident tied to a specific item?"
        self.check(q, DISH, False)
        self.check(q, DISH + "One broke", None)

    def test_shift_staff(self):
        q = "Can we verify staff member activities against the assigned shift?"
        opts = ("8: Staff and shift with handoff", "9: Staff alone", "2: Staff with incomplete shift and handoff")
        self.check(q, DISH, 8, "score", opts)
        self.check(q, DISH.replace("11:00", "4:00"), None, "score", opts)
        self.check(q, DISH, None, "score", opts+("5: Staff member shift and handoff details",))

    def test_duration_and_approval(self):
        q = "Does the service duration exceed two hours?"
        self.check(q, RECEIPT, True)
        self.check(q.replace("two hours", "150 minutes"), RECEIPT, False)
        self.check(q, RECEIPT.replace("1:30 PM", "1:50 PM"), None)
        self.check(q, RECEIPT.replace("11:00 AM", "11:00 PM"), None)
        self.check(q, RECEIPT.replace("1:33 PM", "4:10 PM"), True)

    def test_amounts(self):
        q = "Does the itemized receipt list at least two separate services with prices?"
        self.check(q, RECEIPT, True)
        self.check(q.replace("two", "three"), RECEIPT, False)
        self.check("Does the record state the tax rate?", RECEIPT, True)
        self.check("Is toner among the itemized services?", RECEIPT, True)
        for a, b in [("7%", "8%"), ("40.00", "45.00"), ("6.00", "0.00"), ("59.50", "59.51")]:
            self.check(q, RECEIPT.replace(a,b), None)
        self.check(q, RECEIPT + "Grand total: $59.50", None)

    def test_provider(self):
        q = "Who performed these services?"
        c = ("Solo: One professional identified", "Team: Many providers")
        self.check(q, RECEIPT, "Solo", "choice", c)
        self.check(q, RECEIPT + "Stylist: Tom Jones", None, "choice", c)

    def test_payment(self):
        q = "Do pricing and payment fields verify the bill?"
        c = ("4: Itemized subtotal with tax, gratuity and amount", "7: Only total")
        self.check(q, RECEIPT, 4, "score", c)
        self.check(q, RECEIPT + "Refund issued", None, "score", c)
        self.check(q, RECEIPT.replace("1:33 PM", "1:29 PM"), None, "score", c)

    def test_followup(self):
        q = "Is a follow-up appointment within one week of initial service?"
        self.check(q, BOOK, True)
        self.check(q.replace("within", "less than"), BOOK, False)
        self.check(q, BOOK.replace("February 1,", "February 3,"), None)
        q = "Does scheduling include at least two service components in the same visit?"
        self.check(q, BOOK, True)
        self.check(q, BOOK.replace("Trim & Style", "Trim"), False)

    def test_barber(self):
        q = "Are the workstation logistics specified?"
        c = ("-2: Both barber and station assigned", "0: No staff details")
        self.check(q, BARBER, -2, "score", c)
        self.check(q, BARBER.replace("Confirmed", "Cancelled"), None, "score", c)
        self.check(q, BARBER.replace("Station 5", "Station TBD"), None, "score", c)
