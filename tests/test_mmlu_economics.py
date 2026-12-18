# SPDX-License-Identifier: Apache-2.0
"""Synthetic perturbations of elementary commercial and economic laws."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_economics import infer


class EconomicsTests(unittest.TestCase):
    def verify(self, q, expected, *others):
        first = None
        for choices in permutations((expected, *others)):
            result = infer(q, choices)
            self.assertIsNotNone(result, (q, choices))
            self.assertEqual(choices[result[0]], expected, (q, result))
            self.assertTrue(result[1].startswith("economics_"))
            if first:
                self.assertEqual(first, result[1:])
            first = result[1:]

    def test_month_end_and_leap_year(self):
        q = "What is the maturity date of a one-month note dated January 31, 2024?"
        self.verify(q, "February 29", "March 1", "February 28")
        self.verify(q.replace("2024", "2025"), "February 28", "February 29")
        self.verify("How many days are in a loan from December 15 until January 1?", "17 days", "16 days")
        self.assertIsNone(infer(q.replace("31", "32"), ("February 28", "February 29")))

    def test_remaining_interval_and_bank_discount(self):
        q = ("A 90-day note for $2000 dated April 1 was discounted on May 1 at 6%. "
             "Find the proceeds.")
        self.verify(q, "$1980", "$1970", "$1990")
        self.verify(q.replace("May 1", "May 31"), "$1990", "$1980")
        self.verify(q.replace("6%", "6% with a 1% collection fee"), "$1960", "$1980")
        for bad in ("a 1% service charge", "an unknown fee", "a 1% commission"):
            self.assertIsNone(infer(q.replace("6%", "6% with "+bad), ("$1980", "$1960")))
        for bad in (q.replace("May 1", "August 1"), q.replace("6%", "-6%"),
                    q.replace("$2000", "$20,00"), q.replace("6%", "6% per month")):
            self.assertIsNone(infer(bad, ("$1980", "$1970")))

    def test_coupon_on_face_discount_on_maturity(self):
        q = ("A 180-day note for $1000 bearing interest at 10% was discounted "
             "30 days before maturity at 12%. Find the proceeds.")
        self.verify(q, "$1039.50", "$1040", "$990")
        self.assertIsNone(infer(q, ("$1039.50", "$1039.5")))
        self.assertIsNone(infer("At a 10% discount, a 180-day note for $1000 bearing "
                                "interest at 12% was sold 30 days before maturity. Find the proceeds.",
                                ("$1039.50", "$1040")))

    def test_sales_and_advertising(self):
        self.verify("Find the equivalent single discount for a chain discount of 20-10%.",
                    "28%", "30%", "72%")
        self.verify("A printer sells for $250. It costs the store $200. Find the percent "
                    "markup based on the selling price.", "20%", "25%")
        self.verify("An ad costs $9000. Circulation is 600,000. Find cost per thousand.",
                    "$15", "$150", "$1.50")
        self.verify("A $240 item bought for $60 down and 10 monthly payments of $21. "
                    "Find the finance charge.", "$30", "$210")
        self.verify("Fixed costs of $600. We make books at a cost of $5 each and sell "
                    "them for $8. What profit if we sell 400 books?", "$600", "$1200")
        self.verify("Find the yield of a stock selling for $120 with annual dividend of $2.",
                    "1(2/3)%", "1(1/3)%")

    def test_deposit_multiplier_and_open_market_operations(self):
        self.verify("The reserve ratio is 25%. A bank receives $120 in deposits. "
                    "What is the maximum amount it can lend?", "$90", "$480")
        q = ("The reserve ratio is 20%. The Fed sells $3 million in an open market operation. "
             "What is the potential impact on the money supply?")
        self.verify(q, "Decrease by $15 million", "Increase by $15 million", "Decrease by $3 million")
        self.verify(q.replace("sells", "buys"), "$15,000,000 increase", "$15,000,000 reduction")
        self.assertIsNone(infer(q.replace("20%", "0%"), ("Increase by $0", "Decrease by $0")))

    def test_elasticity_and_income(self):
        q = "When the cross-price elasticity of demand is positive, goods are"
        self.verify(q, "substitutes", "complements")
        self.verify(q.replace("positive", "negative"), "complements", "substitutes")
        self.verify("Income elasticity of demand is 1.5. Demand is increasing at a rate of "
                    "3% per year. Find the growth rate of real income.", "2% per year", "4.5% per year")
        self.verify("In which of the following situations would there be elastic demand?",
                    "A 1% price increase results in a 3% decrease in the quantity demanded.",
                    "A 5% price increase results in a 2% decrease in the quantity demanded.")

    def test_policy_direction_and_column_order(self):
        q = "What happens with expansionary monetary policy? Output   Nominal interest rate"
        self.verify(q, "Increase Decrease", "Decrease Increase")
        self.verify(q.replace("expansionary", "contractionary"), "Decrease Increase", "Increase Decrease")
        self.verify(q.replace("Output   Nominal interest rate", "Nominal interest rate   Output"),
                    "Decrease Increase", "Increase Decrease")
        self.assertIsNone(infer(q.replace("Output", "Other"), ("Increase Decrease", "Decrease Increase")))
        self.assertIsNone(infer(q.replace("happens", "happens in a liquidity trap"),
                                ("Increase Decrease", "Decrease Increase")))

    def test_no_implicit_interest_or_missing_bases(self):
        self.assertIsNone(infer("I borrowed $500 for 90 days at 8%. How much is interest?",
                                ("$10", "$40")))
        self.assertIsNone(infer("A product was originally priced at $30 and marked up to $40. "
                                "Find the percent of the markup.", ("25%", "33%")))
        self.assertIsNone(infer("If the CPI goes from 100 to 120 then prices have",
                                ("risen 20 percent", "risen 20.0 percent")))


if __name__ == "__main__":
    unittest.main()
