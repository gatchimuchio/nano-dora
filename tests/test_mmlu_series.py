# SPDX-License-Identifier: Apache-2.0
"""Conditional and order-independent checks for local analysis."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_series import infer


class SeriesTests(unittest.TestCase):
    def expect(self, q, answer, *others):
        evidence = None
        for c in permutations((answer, *others)):
            r = infer(q, c)
            self.assertIsNotNone(r, q)
            self.assertEqual(c[r[0]], answer)
            self.assertTrue(r[1].startswith("series_"))
            if evidence:
                self.assertEqual(r[1:], evidence)
            evidence = r[1:]

    def test_jet(self):
        self.expect("Let f(x)=x^3*ln(x). What is f''(x) when x=1?", "5", "6", "3")
        self.expect("Let y(x)=exp(sin(x)). What is y'''(x) when x=0?", "0", "1", "-1")
        self.expect("Let g(x)=1/(2+x^2). What is g'(x) when x=1?", "-2/9", "2/9", "1/3")
        for expr in ("ln(x)", "sqrt{x}", "1/x", "x/(x-x)", "x.__class__", "x***2", "unknown(x)"):
            self.assertIsNone(infer(f"Let h(x)={expr}. What is h'(x) when x=0?", ("0","1")))
        q = "Let f(x)=x^2. What is f'(x) when x=2?"
        self.assertIsNone(infer(q, ("4", "8/2")))
        self.assertIsNone(infer(q.replace("is", "is not"), ("4", "8")))

    def test_taylor_limit(self):
        self.expect(r"What is \lim_{x \to 0} \frac{sin(x)-x}{x^3}?", "-1/6", "0", "1/6")
        self.assertIsNone(infer(r"What is \lim_{x \to 0} \frac{sin(x)}{x^3}?", ("1", "0")))
        self.expect(r"What is \lim_{x \to 0} \frac{exp(x)-1-x}{x^2}?", "1/2", "-1/2", "1")

    def test_ode(self):
        q = ("Use Euler's method to find the solution to the differential equation dy/dx=x+y at x=1 "
             "with the initial condition y(0)=1 and step size h=0.5. What is y(1)?")
        self.expect(q, "2.5", "3", "2")
        self.expect(q.replace("0.5","1"), "2", "2.5", "3")
        self.assertIsNone(infer(q.replace("0.5","0.3"), ("2", "2.5")))
        self.assertIsNone(infer(q.replace("y(1)?","y(2)?"), ("2", "2.5")))
        self.expect("Use the Runge-Kutta method with h=0.25 to find approximate values for the solution "
                    "of y'=x^2 with y(0)=2 at x=1.", "7/3", "2", "1/3")

    def test_sequences(self):
        self.expect("Let (x_n) be a sequence defined by x_1=4 and x_{n+1}=2+8/(2+x_n). "
                    "If (x_n) converges, what must its limit be in decimals?", "3.464", "2.0", "-3.464")
        self.expect(r"Find the sum of \sum_{n=2}^{\infty} \frac{3}{n^2+3n+2}", "1", "2", "3")
        self.assertIsNone(infer(r"Find the sum of \sum_{n=0}^{\infty} \frac{2}{1^n}", ("0", "2")))
        self.expect(r"Find the sum of \sum_{n=2}^{\infty} \frac{3}{2^n}", "3/2", "3", "6")

    def test_integrals(self):
        q = r"Using n=4 approximate the value of \int_{0}^2 x^3 dx using the Simpson's rule."
        self.expect(q, "4", "2", "1")
        self.assertIsNone(infer(q.replace("n=4","n=3"), ("4","2")))
        self.expect(r"Find \int_{0}^3 (x^2-1) dx.", "6", "3", "9")
        self.expect(r"Compute the integral \iint_D x*y dA, where D is the rectangle defined by "
                    "1 <= x <= 3 and 0 <= y <= 2.", "8", "2", "4")

    def test_extremes(self):
        q = "Find the maximum of f(x,y)=3x+4y, subject to the constraint x^2+y^2=4."
        self.expect(q, "10", "5", "-10")
        self.expect(q.replace("maximum", "minimum"), "-10", "10", "-5")
        self.assertIsNone(infer(q.replace("+y^2", "-y^2"), ("10", "5")))
        self.expect(r"What is the domain of the function f(x)=\frac{x+2}{\sqrt{x^2-9}}?",
                    "(-inf, -3) U (3, inf)", "(-inf,-3] U [3,inf)", "(-3, 3)")
