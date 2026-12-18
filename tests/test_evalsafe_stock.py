"""Synthetic inventory records with changing values and candidate order."""
from pathlib import Path
import sys
import unittest
from dataclasses import replace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.evalsafe.proof import propose, verify

TABLE = """Stock check
Date: 4/22/2025 Time: 9:15 am Shift: morning
Item           On hand   Par    Notes
-----------------------------------------
Red apples     3 bags    10     exp 4/22
Mint           4 btl     5
Green apples   2 bags    7      exp 4/24
Restock from walk-in: red app, mint"""

SUPPLY = """Store
Date: May 14, 2025
Current Inventory Status:
Brushes - 5 on hand
Supplies requested
Brushes - 4
Equipment status:
West floor scrubber - Needs maintenance - worn belt. Reported to Support (Work order #352).
Floor buffer - Good working condition.
Notes:
Need delivery on brushes by Sunday 5/18 to maintain scheduled cleaning of east hall beginning Tuesday."""

SALES = """Inventory reconciliation:
Packs:
Beginning count: 25 cups (10 blue, 15 white)
Distributed to customers: 16 cups
Ending count: 7 cups
Damaged/unsalvageable: 2 cups
(Spillage at 1:15 pm)
Handouts:
Beginning count: 12 cards
Distributed to customers: 4 cards
Ending count: 8 cards
Damaged/unsalvageable: 0
Display equipment:
Total sales: 4 units = $15.00
Conversion rate: 4 units sold / 16 samples distributed = 25.0%
Peak traffic periods: 9:00 am - 10:00 am, 1:00 pm - 2:00 pm"""


class StockTests(unittest.TestCase):
    def check(self, q, doc, truth=None, choices=None):
        kind = "score" if choices else "noul"
        choices = choices or ("True: Yes", "False: No")
        for order in (choices, choices[::-1]):
            args = q, order, ({"本文": doc},), kind
            evidence = propose(*args)
            if truth is None:
                self.assertIsNone(evidence)
                continue
            self.assertIsNotNone(evidence)
            self.assertTrue(evidence.rule.startswith("evalsafe.stock."))
            self.assertEqual(order[evidence.index].split(":")[0], str(truth))
            self.assertTrue(verify(*args, evidence))
            self.assertFalse(verify(*args, replace(evidence, facts=())))

    def test_columns(self):
        q = "Every item has a count and a par level in the same row."
        self.check(q, TABLE, True)
        self.check(q, TABLE.replace("10 ", "-- "), False)
        self.check(q, TABLE.replace("10 ", "unknown "))
        self.check(q, TABLE.replace("Mint", "Red apples"))

    def test_date(self):
        q = "Does the inventory list any items with expiry dates that already passed?"
        self.check(q, TABLE, False)
        self.check(q, TABLE.replace("exp 4/22", "exp 4/21"), True)
        self.check(q, TABLE.replace("exp 4/22", "exp 4/08"))
        self.check(q, TABLE.replace("exp 4/22", "exp 4/31"))

    def test_retrieval(self):
        q = "The sheet states that green apples needs to be taken from the walk-in."
        self.check(q, TABLE, False)
        self.check(q, TABLE.replace("red app", "green app"), True)
        self.check(q, TABLE.replace("red app", "app"))
        self.check(q, TABLE + "\nRestock from freezer: green app")

    def test_time_window(self):
        q = "Delivery of requested supplies must occur within 100 hours."
        self.check(q, SUPPLY)
        self.check(q.replace("100", "48"), SUPPLY, False)
        self.check(q.replace("100", "125"), SUPPLY, True)
        self.check(q.replace("100 hours", "four days"), SUPPLY, True)
        self.check(q.replace("100", "125"), SUPPLY.replace("Sunday", "Monday"))

    def test_trace(self):
        q = "Check whether maintenance issues are linked to documented work orders."
        options = ("0: Issues and references cannot be matched",
                   "1: Every maintenance issue has a work order for tracking")
        self.check(q, SUPPLY, 1, options)
        self.check(q, SUPPLY.replace("#352", "pending"), None, options)
        self.check(q, SUPPLY, None, options + ("2: All maintenance issues have work orders for tracking",))

    def test_conversion(self):
        q = "The document reports purchasing behavior relative to sampling activity."
        self.check(q, SALES, True)
        for record in (SALES.replace("25.0%", "25.2%"), SALES.replace("16 cups", "15 cups"),
                       SALES.replace("8 cards", "9 cards"), SALES.replace("15 white", "14 white"),
                       SALES.replace("7 cups", "7 boxes"), SALES.replace("4 units =", "6 units =")):
            self.check(q, record)
        q = "Traffic observations are listed by time periods at the event."
        self.check(q, SALES, True)
        self.check(q, SALES.replace("1:00 pm", "9:30 am"))

    def test_retrieval_requires_an_unambiguous_list(self):
        q = "The document includes action items directing retrieval of items from the walk-in."
        self.check(q, TABLE, True)
        for invalid in ("none", "no items", "unlisted", "app", "red app, red app"):
            self.check(q, TABLE.replace("red app, mint", invalid))
        self.check("Action items state where items should be retrieved from.", TABLE, True)
        self.check("The sheet states that green apples needs to be taken from the walk-in.",
                   TABLE.replace("exp 4/24", "Collect from walk-in."))

    def test_completed_area_requires_a_positive_assertion(self):
        q = "Was the floor area cleaned more than 600 square feet?"
        self.check(q, SUPPLY + "\nCompleted cleaning of East hall (780 sq ft).", True)
        for text in ("Not completed", "Never completed", "If completed", "Almost completed"):
            self.check(q, SUPPLY + "\n" + text + " cleaning of East hall (780 sq ft).")

    def test_negated_tracking_or_loss_report(self):
        q = "Check whether maintenance issues are linked to documented work orders."
        for text in ("has no work order", "lacks a work order", "is missing a work order"):
            self.check(q, SUPPLY, None, (f"9: Every maintenance issue {text} for tracking",
                                         "4: Each job is linked to a numbered ticket"))
        q = "Does the report explain one instance of loss and explain how the loss occurred during the shift?"
        self.check(q, SALES, True)
        self.check(q, SALES.replace("Spillage at", "Spillage was ruled out at"))
