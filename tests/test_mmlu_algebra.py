# SPDX-License-Identifier: Apache-2.0
"""Tests use changed operands, duplicate denotations and out-of-grammar inputs."""
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_algebra import infer


class AlgebraTests(unittest.TestCase):
    def expect(self, stem, answer, *others):
        evidence = None
        for options in permutations((answer, *others)):
            result = infer(stem, options)
            self.assertIsNotNone(result, (stem, options))
            self.assertEqual(options[result[0]], answer)
            self.assertTrue(result[1].startswith("algebra_"))
            if evidence is not None:
                self.assertEqual(result[1:], evidence)
            evidence = result[1:]

    def test_exact_arithmetic(self):
        for a in range(2, 8):
            for b in range(3, 10):
                q = f"Find 1 over {a} + 1 over {b}."
                self.expect(q, str(Fraction(1, a) + Fraction(1, b)), "0", "2")
        self.expect("What is -3^2 + 2^3^2?", "503", "521", "55")
        self.expect("Divide. 3,143 ÷ 7", "449", "448 R6", "448 R7")
        self.expect("Subtract. 100.01 − 0.1", "99.91", "100", "99.9")
        self.expect(r"Find $\frac{\frac{9}{4}}{-\frac{3}{2}}$.", "-1.5", "-3", "3/2")

    def test_polynomials(self):
        self.expect("Simplify 2(a+b)-3(a-b).", "5b-a", "5b+a", "b-a")
        self.expect("Simplify 2x(5-1).", "8x", "8", "6x")
        self.expect("Which expression is equivalent to (x-y)^2?", "y^2-2xy+x^2", "x^2-y^2")
        self.expect("What is the coefficient of x^3y^2 in (x-3y)^5?", "90", "-90", "30")
        self.expect("What is the inverse of f(x)=3x-4?", "(x+4)/3", "3x+4", "x/3-4")
        self.expect("If g(z)=3z^3-4, find the value of g(-2).", "-28", "20")
        self.expect("Calculate (1/a)^2 * a^2 when a=7.", "1", "49")
        self.expect("What value of x makes 2(x+1) = 3x true?", "2", "-2")
        self.expect("If 2x+3y=8 and x-y=-1, what is the value of x*y?", "2", "4")
        self.expect("Find the number that makes the statement 6 over 7 = 12 over ? true.", "14", "2")

    def test_integers(self):
        for n in (3, 12, 3456, 100000):
            self.expect(f"Find the remainder when 37^{n} is divided by 19.",
                        str(pow(37, n, 19)), "-1", "19")
        self.expect("Find the GCD of 36 and 54.", "18", "108")
        self.expect("Compute the product in the given ring. (7)(-3) in Z_8", "3", "5")
        self.expect("What is the order of the element 3 in U_7?", "6", "7")
        self.expect("The element (3, 5) of Z_9 x Z_10 has order", "6", "9")
        self.expect("Find the maximum possible order for some element of Z_14 x Z_21.", "42", "294")
        self.expect("Find the maximum possible order for an element of S_n for n = 7.", "12", "7")
        self.expect("Find the degree for the given field extension Q(sqrt(5), sqrt(20)) over Q.", "2", "4")
        self.expect("Find the degree for the given field extension Q(sqrt(5), sqrt(7)) over Q.", "4", "2")
        self.expect("Find which digit is at 8th place after the decimal point in the decimal "
                    "expansion of the fraction 1/3.", "3", "0")
        self.expect("Find the sum of all positive integers less than 9 and relatively prime to 8.", "16", "20")
        self.expect("What is the largest factor of 121 that is less than 121?", "11", "1")

    def test_counting(self):
        self.expect(r"Compute $\binom{12}{10}$.", "66", "132")
        self.expect("How many different 4-letter arrangements can be made from the letters in the word POOL?",
                    "12", "4", "24")
        self.expect("In how many ways can 4 people be seated at 2 identical round tables? "
                    "Each table must have at least one person seated.", "11", "12")
        self.expect(r"Let A and B be independent events with P(A)=0.5 and P(B)=0.4. Compute P(A \cup B)",
                    "0.7", "0.9")
        self.expect(r"If P(A)=0.5, P(B)=0.4 and P(A \cap B)=0.1. What is P(A \cup B)?", "0.8", "0.7")
        self.expect("How many diagonals are in a regular nonagon?", "27", "36")

    def test_sequences_and_units(self):
        self.expect("Which list of numbers is ordered from least to greatest?",
                    "3,010, 3,100, 5,000", "3,040, 3,004, 3,080")
        self.expect("Order the numbers 3, 2, 2 from greatest to least.", "3, 2, 2", "3, 2", "2, 2, 3")
        self.expect("Find the median in the set of data $12, $2, $1, $4.", "$3", "$4")
        self.expect("Find the number that makes the statement true: 2.3 km = _ cm.", "230000", "2300")
        self.expect("Pencils come in packages of 6. If you need 38 pencils, how many packages should you buy?",
                    "7", "6")

    def test_bounded_literal_algebra(self):
        self.expect("Let n = 5. What is n << 2 in Python 3?", "20", "10")
        self.expect("In Python 3, what is [3,4,5][::-1]?", "[5, 4, 3]", "[3,4,5]")
        self.expect("What is the output of 'XY' * 2 in Python?", "XYXY", "xyxy")
        self.expect("In Python 3, what is set([3,3,8])?", "{8,3}", "{8,3,3}")
        self.expect("What is the value of this python expression: 3 + 7 % 5?", "5", "0")

    def test_decline(self):
        for q in ("Find 2/0.", "Find 0^0.", "Find 2^999999.", "Find 1 0 + 1.",
                  "Solve x-x=0.", "Find the GCD of 5 and 2 if they are odd.",
                  "Simplify x/x.", "Simplify 2/3x.", "Find 1 + 1 subject to constraints.",
                  "What is the order of the element 2 in U_4?",
                  "If x+y=1 and 2x+2y=2, what is the value of x?",
                  "What is 1 << 200 in Python 3?", "What is len('a'.upper()) in Python 3?",
                  "What is __import__('os') in Python 3?", "In Python 3, what is (lambda: 1)()?",
                  "In Python 3, what is [1][3]?", "What is 2 ** 100000 in Python 3?"):
            self.assertIsNone(infer(q, ("0", "1", "2", "10")), q)
        self.assertIsNone(infer("Find 3 ÷ 2.", ("1.5", "3/2", "2")))
        self.assertIsNone(infer("Simplify 2(x+y).", ("2x+2y", "2y+2x")))
        self.assertIsNone(infer("Find 3 + 1.", ["4", "5"]))
        self.assertIsNone(infer(None, ("4", "5")))
