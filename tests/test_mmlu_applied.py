"""Synthetic tests for typed economic quantities and their admissible scope."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_applied import infer


class AppliedTest(unittest.TestCase):
    def choose(self, q, wanted, *others):
        reason = None
        for choices in permutations((wanted, *others)):
            proof = infer(q, choices)
            self.assertIsNotNone(proof, q)
            self.assertEqual(choices[proof[0]], wanted)
            self.assertTrue(proof[1].startswith("applied_"))
            reason = reason or proof[1:]
            self.assertEqual(reason, proof[1:])

    def test_account_balances(self):
        self.choose("Lamplight has current assets of $18,000, current liabilities of $3,000, and capital of $90,000. "
                    "What is its current ratio?", "6", "30", "5")
        self.choose("Findings Co shows total assets of $800 and liabilities of $200. "
                    "If the company has 12 shares of stock outstanding, what is the book value per share?",
                    "$50 per share", "$40 per share", "$60 per share")
        self.choose("Zeta has a 12 percent return on total assets of $40,000 and a net profit margin of 8 percent. "
                    "What are its sales?", "$60,000", "$70,000", "$40,000")

    def test_gdp_duality(self):
        for real in (120, 250, 580):
            for index in (80, 100, 120):
                nominal = real*index//100
                self.choose(f"If nominal GDP equals ${nominal} and real GDP equals ${real} then the GDP deflator equals",
                            str(index), str(index+1))
                self.choose(f"If real GDP = ${real} and the price index = {index} nominal GDP is",
                            f"${nominal}", f"${nominal+1}")
                self.choose(f"If nominal GDP equals ${nominal} and the GDP deflator equals {index} then real GDP equals",
                            f"${real}", f"${real+1}")

    def test_gdp_expenditure(self):
        q = ("Calculate GDP using the total expenditure approach: Exports | $70 billion Government Expenditures | "
             "$80 billion Wages and salaries | $995 billion Imports | $20 billion Investments Expenditures | "
             "$50 billion Consumption Expenditures | $750 billion What is the GDP (in billions)?")
        self.choose(q, "930", "970", "1925")
        self.assertIsNone(infer(q.replace("Imports", "Exports"), ("930", "970")))

    def test_bank(self):
        self.choose("Suppose a bank has $100 in deposits, and $2 in excess reserves. "
                    "If the required reserve ratio is 15%, what are the bank's actual reserves?", "$17", "$15")
        self.choose("Suppose the reserve ratio is 0.25. If a bank gets $600 in deposits what is the maximum amount it can lend?",
                    "$450", "$150", "$2400")
        self.choose("If $1500 is deposited into a checking account and excess reserves increase by $900 the reserve ratio must be:",
                    "40%", "60%", "90%")

    def test_mpc_and_velocity(self):
        self.choose("If the marginal propensity to consume is 0.6 what is the largest total increase in GDP "
                    "that can result from $2 million of new spending?", "$5 million", "$6 million", "$3 million")
        self.choose("If GNP = $900 billion and the velocity of money is 3, what is the money supply?",
                    "$300 billion", "$3 billion", "$600 billion")
        self.choose("By how much must investment rise to bring about a $30M change in income if MPC = 0.80.",
                    "$6M", "$9M", "$12M")

    def test_valuation(self):
        self.choose("An investment will pay out $9 annually forever. What is that investment worth "
                    "if the market discount rate is 5%?", "$180", "$200")
        self.choose("What is the price of a two-year bond (face value $121) that pays no coupons, if its yield is 10%?",
                    "$100", "$110", "$121")
        self.choose("What is the price of a three-year bond (face value $300), paying 4% coupons, with a yield of 4%?",
                    "$300", "$275", "$312")
        self.choose("A bond yielding 2% interest pays annual interest of $12. What is the face value of the bond?",
                    "$600", "$60")

    def test_salaries(self):
        self.choose("Jade receives a 3% commission on all sales. If her sales for the month are $900, "
                    "how much commission does she earn?", "$27", "$21", "$33")
        self.choose("Find the total earnings of an employee who worked 36 hours and earns $9 per hour with time "
                    "and a half for more than 30 hours per week.", "$351", "$324", "$378")
        self.choose("Find the total earnings of an employee who earns $8 per hour with time and a half for more "
                    "than 6 hours per day if she worked 5 hours on Monday and 7 hours on Tuesday.", "$100", "$96")

    def test_discount_and_markup(self):
        self.choose("What is the net amount obtained from $80 successively discounted at 50% and 12(1/2)%?",
                    "$35", "$30", "$40")
        self.choose("A store has a list price of $50 and the seller is offering a $7 trade discount. "
                    "What is the percentage of the discount?", "14%", "12%", "16%")
        self.choose("A vendor wishes to sell a lamp that cost him $15 at a 25% markup based on the selling price. "
                    "What is his selling price?", "$20", "$18.75")
        self.choose("A stock was sold at a gain of 2.5 percent on its original cost. "
                    "Find the percent the selling price is of the original cost.", "102.5%", "97.5%")

    def test_assets(self):
        self.choose("An oven cost $800. It has an expected life of 1000 hours after which it will have a scrap "
                    "value of $100. What is the depreciation charge for a month in which it was used 20 hours?",
                    "$14", "$16")
        self.choose("A shop bought a vehicle for $2600. Depreciation was charged at the rate of 10% of the "
                    "declining balance. Find the book value at the end of 2 years.", "$2106", "$2080", "$2340")
        self.choose("What is the property tax on a house with an assessed value of $20,000 "
                    "if the tax rate charged is 2%?", "$400", "$450")

    def test_ambiguity(self):
        q = "Suppose the reserve ratio is 0.25. If a bank gets $600 in deposits what is the maximum amount it can lend?"
        for bad in (q.replace("0.25", "1.20"), q.replace("$600", "$6,00"), q.replace("gets", "never gets"),
                    q.replace("a bank", "the banking system"), q+" Include $100 from savings.",
                    q.replace("$600", "-$600"), q.replace("$600", "€600"), q.replace("$600", "@")):
            self.assertIsNone(infer(bad, ("$450", "$150")), bad)
        for choices in (("$450", "$450.00"), ("$450", "450%"), ("$450", "445 euros"), ("$450",)):
            self.assertIsNone(infer(q, choices))
        q = "You are told an investment will generate income that grows at 5% p.a. forever when the market discount "
        q += "rate is 5%. If the investment's next payout is $20, what is the value of the investment?"
        self.assertIsNone(infer(q, ("$0", "$400")))
