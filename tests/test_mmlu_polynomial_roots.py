import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_polynomial_roots import infer

class PolynomialRoots(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"roots_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_sum(self):
        q="For the equation 2x^3 - 8x^2 + 11x = 5, there are three roots. What is the sum of the roots using Newton-Raphson method."
        c=("4","2","-4")
        self.check(q,c,0,"sum")
        self.check(q.replace("8x","4x"),c,1,"sum")
        self.assertIsNone(infer(q.replace("three roots","two roots"),c))
        self.assertIsNone(infer(q,("4","4.0")))
    def test_reciprocal(self):
        q="Let a and b be the roots of the equation 4x^2 - 6x + 8 = 0. What is the value of 1/a + 1/b?"
        c=("3/4","3/2","-3/4")
        self.check(q,c,0,"reciprocal_sum")
        self.check(q.replace("+ 8","+ 4"),c,1,"reciprocal_sum")
        self.assertIsNone(infer(q.replace("+ 8","+ 0"),c))
    def test_monotone(self):
        q="How many real roots does the polynomial 3x^7 + 2x^3 + x - 19 have?"
        c=("0","1","3")
        self.check(q,c,1,"monotone")
        self.assertIsNone(infer(q.replace("+ x","- x"),c))
    def test_missing_coefficient(self):
        q="The polynomial x^3 - Bx + 12 has three real roots. Two of these roots sum to 4. What is |B|?"
        c=("13","14","16")
        self.check(q,c,0,"cubic_missing")
        self.check(q.replace("+ 12","+ 8"),c,1,"cubic_missing")
        self.assertIsNone(infer(q.replace("+ 12","- 80"),c))
    def test_equal_pair_products(self):
        q="If the quartic x^4 - 4x^3 + 10x^2 - 8x + B has roots a, b, c, and d such that ab = cd, find B."
        c=("4","9","16")
        self.check(q,c,0,"quartic_equal_products")
        self.check(q.replace("- 8x","- 12x"),c,1,"quartic_equal_products")
        self.assertIsNone(infer(q.replace("ab = cd","ab = ac"),c))
    def test_pair_products(self):
        # roots 1, 3, 2, 4; pair products 3 and 8; pair sums 4 and 6
        q="The product of two of the four roots of the quartic equation x^4 - 10x^3 +kx^2 - 50x + 24=0 is 3. Determine the value of k."
        c=("35","36","0")
        self.check(q,c,0,"quartic_pair_product")
        self.assertIsNone(infer(q.replace("is 3","is 0"),c))
    def test_symmetric_rational(self):
        q="Let x_1 and x_2 be the roots of the equation x^2 - 5x + 6 =0. Compute (x_1/(x_2 + 2))^2 + (x_2/(x_1 + 2))^2."
        c=("289/400","1/4","1")
        # roots 2, 3: (2/5)^2 + (3/4)^2 = 289/400.
        self.check(q,c,0,"symmetric_rational")
        self.assertIsNone(infer(q.replace("x_1 + 2","x_1 + 3"),c))
