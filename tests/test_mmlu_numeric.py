# SPDX-License-Identifier: Apache-2.0
"""Counterfactual checks for elementary quantities and place values."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_numeric import infer


class NumericTests(unittest.TestCase):
    def expect(self, question, answer, *others):
        evidence = None
        for options in permutations((answer, *others)):
            result = infer(question, options)
            self.assertIsNotNone(result, question)
            i, tag, trace, value = result
            self.assertTrue(tag.startswith("numeric_") and trace and value)
            self.assertEqual(options[i], answer)
            if evidence:
                self.assertEqual(evidence, result[1:])
            evidence = result[1:]

    def test_explicit_operator_keeps_its_canonical_rule(self):
        from mmlu_pro_proof import find_proof, verify_proof
        choices = ("7", "42", "6")
        for symbol in ("×", "÷"):
            text = "What is 6 × 7?" if symbol == "×" else "What is 42 ÷ 7?"
            self.assertIsNone(infer(text, choices))
            proof = find_proof(text, choices)
            self.assertEqual(proof.rule, "explicit_arithmetic")
            self.assertTrue(verify_proof(text, choices, proof))
        self.assertIsNotNone(infer("Find the product of 1.5(8).", ("7", "12", "18")))

    def test_rates(self):
        q = "A printer takes 20 minutes to print 25 posters. At this rate how many posters will it print in 2 hours?"
        self.expect(q, "150 posters", "100 posters", "60 posters")
        self.assertIsNone(infer(q.replace("2 hours", "2 meters"), ("150", "100")))
        self.assertIsNone(infer(q.replace("20 minutes", "0 minutes"), ("150", "0")))
        self.assertIsNone(infer(q.replace("At this rate", "At twice this rate"), ("150", "300")))
        self.assertIsNone(infer(q.replace("how many", "how many more"), ("150", "125")))
        self.expect("A worker builds 12 chairs in 2 hours. At this rate how long to build 15 chairs?",
                    "2 hours 30 minutes", "2 hours 5 minutes", "30 minutes")
        self.expect("Kai paid $4.80 for 6 notebooks. At that rate how much would it cost to buy 20 notebooks?",
                    "$16", "16 cents", "$12")

    def test_units(self):
        q = "Change 3 feet 4 inches to inches."
        self.expect(q, "40 inches", "40 feet", "4 inches")
        self.assertIsNone(infer(q, ("40 inches", "1 yard 4 inches", "3 inches")))
        self.assertIsNone(infer("Change 3 feet 4 days to inches.", ("40 inches", "4 inches")))
        self.expect("Write the ratio of 6 cups to 2 quarts as a fraction in simplest form.",
                    "3 over 4", "6 over 8", "4 over 3")

    def test_rounding(self):
        for value, expected in [("8.545", "8.55"), ("8.544", "8.54")]:
            self.expect(f"What is {value} rounded to the nearest hundredth?", expected, "8.5", "9")
        self.expect("Rounded to the nearest hundred, the count was 3,400. Which number could be the actual count?",
                    "3,350", "3,349", "3,450")
        self.expect("What expression can be used to show 81,307 written in expanded form?",
                    "80000 + 1000 + 300 + 7", "81000 + 307", "80000 + 1300 + 7")
        self.expect("Solve 2 dol over n gal = 3 dol over 5 gal. Round to the nearest hundredth.",
                    "3.33", "3.34", "7.50")

    def test_ambiguity(self):
        self.assertIsNone(infer("Estimate 70 + 12. The sum is between which numbers?",
                                ("50 and 90", "60 and 85")))
        self.assertIsNone(infer("Which of the following is the best estimate for 39 × 5?",
                                ("200", "190")))
        self.assertIsNone(infer("Which number is a multiple of 8?", ("24", "32")))
        self.assertIsNone(infer("A child has 6 wagons. Each box has 8 wheels. What is the total number of wheels?",
                                ("48", "8")))
        self.assertIsNone(infer("What is 3 × 4 rounded to the nearest hundred?", ("3", "4")))
        self.assertIsNone(infer("What is the product of 5 × 3 minus 2?", ("15", "13")))

    def test_counts(self):
        self.expect("A child has 6 wagons. Each wagon has 8 wheels. What is the total number of wheels?",
                    "48", "42", "14")
        self.expect("There are 41 guests at dinner. What is the least number of tables needed to seat "
                    "all the guests if each table seats exactly 6 people?", "7", "6", "5")
        self.expect("Lee has 41 posters and must put 6 posters in each bundle. How many bundles can Lee make?",
                    "6 bundles", "7 bundles", "35 bundles")
        self.expect("A club sold 24 tickets, which was 30% of its capacity. What was the total number of seats?",
                    "80", "16", "24")
        self.expect("What is the 6th term in a sequence in which the first term is 3 and each subsequent term "
                    "is -2 multiplied by the preceding term?", "-96", "96", "-192")

    def test_equations_and_units(self):
        self.expect("An example number sentence follows. 90 ÷ k = 6 Which number sentence shows another way?",
                    "k × 6 = 90", "k × 90 = 6", "k - 6 = 90")
        self.expect("The rectangular prism has a length of 5 meters, a width of 3 meters, and a height of "
                    "2 meters. Find the surface area in square meters.", "62", "30", "31")
        self.expect("A circle has a diameter of 10 cm. Which option is closest to the circumference?",
                    "31.4 cm", "15.7 cm", "3.14 cm")
        self.expect("Trains begin at 11:45 a.m. One comes every 8 minutes, one every 12 minutes. "
                    "What is the next time both arrive at the same time?", "12:09 p.m.", "12:05 p.m.", "12:09 a.m.")
