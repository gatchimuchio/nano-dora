# SPDX-License-Identifier: Apache-2.0
"""Synthetic bookkeeping and finance exercises, including boundary cases."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_commerce import infer


class CommerceTests(unittest.TestCase):
    def check(self, q, expected, *others):
        first = None
        for c in permutations((expected, *others)):
            proof = infer(q, c)
            self.assertIsNotNone(proof, (q, c))
            self.assertEqual(c[proof[0]], expected)
            self.assertTrue(proof[1].startswith("commerce_"))
            if first:
                self.assertEqual(proof[1:], first)
            first = proof[1:]

    def test_declining_and_book_value(self):
        q = "A machine cost $1200. Use declining balance at 20%. Find book value after 2 years."
        self.check(q, "$768", "$720", "$960")
        self.assertIsNone(infer(q.replace("20%", "150%"), ("$300", "$1200")))
        self.assertIsNone(infer(q, ("$768", "$768.00")))
        self.check("A van cost $700. It will last 3 years and has a residual value of $100. "
                   "Find book value after the first two years using the sum of the years' digits method.",
                   "$200", "$100", "$300")

    def test_depreciation_schedule(self):
        q = ("A server costing $600 will last 3 years and then be worthless. "
             "Find depreciation for the first three years using sum-of-the-years-digits.")
        self.check(q, "$300, $200, $100", "$100, $200, $300", "$200, $200, $200")
        self.assertIsNone(infer(q.replace("worthless", "resold"), ("$300, $200, $100", "$200, $200, $200")))

    def test_inventory_flow(self):
        q = ("Opening inventory of $1500, purchases totaled $600 and sales were $2000. "
             "Margin on sales was 25%. Find final inventory.")
        self.check(q, "$600", "$100", "$700")
        self.check(q.replace("25%", "50%"), "$1100", "$600")
        self.assertIsNone(infer(q.replace("on sales", "on cost"), ("$600", "$100")))

    def test_coverage_limits_and_participation(self):
        q = ("A building worth $120000 has $60000 fire insurance with a 75% coinsurance clause. "
             "Loss is $6000. What should the insurance company pay?")
        self.check(q, "$4000", "$4500", "$6000")
        self.check(q.replace("Loss is $6000", "Loss is $120000"), "$60000", "$80000")
        self.assertIsNone(infer(q.replace("clause", "clause and a deductible"), ("$4000", "$4500")))

    def test_budget_commission_and_tax(self):
        self.check("A worker receives a salary of $125 a week with 2% commission on sales of $3000 "
                   "over a three week period. Find earnings.", "$435", "$185")
        self.check("A district needs $25000. The assessed valuation is $500000. Find tax rate.",
                   "5%", "20%")
        self.check("A building has a market value of $50000. It is assessed at 50%. "
                   "Tax rate is $3 per $100. Find the tax.", "$750", "$1500")

    def test_discount_deadline(self):
        q = ("On June 1 a store purchased goods for $900, terms 4/10, n/30. "
             "The invoice was paid on June 11. Find amount due.")
        self.check(q, "$864", "$900", "$810")
        self.check(q.replace("June 11", "June 12"), "$900", "$864")
        self.assertIsNone(infer(q.replace("June 11", "July 25"), ("$864", "$900")))
        self.assertIsNone(infer(q.replace("June 1 ", "June 35 "), ("$864", "$900")))

    def test_two_outputs_and_distinct_denominators(self):
        q = ("A shop sells for $120; it pays $90. Find the markup based on the cost "
             "and also based on the selling price.")
        self.check(q, "33.33%, 25.00%", "25.00%, 33.33%", "30.00%, 25.00%")
        self.check("A supplier offers a discount of $50. Discount rate 25%. "
                   "Find the list price and the net price.",
                   "List price: $200, Net price: $150", "List price: $125, Net price: $75")

    def test_weighted_cost_and_portfolio(self):
        q = ("Funding is 60% common equity and debt 40%. Cost of common equity is 10%, "
             "pretax cost of debt is 5%, tax rate is 25%. Find weighted-average cost of capital.")
        self.check(q,"7.50%","8.00%")
        self.assertIsNone(infer(q.replace("40%", "35%"), ("7.31%", "8.00%")))
        q = ("Securities R, S and T have an expected return of 10%, 8% and 6%. "
             "Find the expected return of an equal weighted portfolio composed of securities R and S.")
        self.check(q,"9%","8%")
        self.check(q.replace("R and S", "S and T"), "7%", "9%")
        self.assertIsNone(infer(q.replace("R and S","R and Q"),("9%","8%")))

    def test_cash_timing(self):
        self.check("I want $121 in my account after 2 years, compounded annually at 10%. "
                   "How much must I invest now?", "$100", "$110")
        self.check("An investment costing $200 today generates profits of $121 in year one and year two. "
                   "At a discount rate of 10%, find NPV.", "$10", "$42")
        self.assertIsNone(infer("A loan of $600 for 9 months at 8%. Find the interest.", ("$36","$48")))

    def test_unit_cost_and_tip(self):
        self.check("A clerk paid $40 for 8 bags of rice. Find unit rate per bag.", "$5", "$320")
        self.check("A haircut costs $60 plus a 5% tip. Find the final cost.", "$63", "$57")
        self.assertIsNone(infer("A haircut costs $60 plus tax and a 5% tip. Find the final cost.",
                                ("$63", "$57")))
        self.assertIsNone(infer("A clerk paid $40 for 0 bags. Find unit rate.", ("$0", "$40")))


if __name__ == "__main__":
    unittest.main()
