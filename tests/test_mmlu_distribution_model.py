"""Synthetic distribution-model tests: no benchmark questions or labels."""
from fractions import Fraction
from itertools import permutations
from math import exp, inf
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_distribution_model import (ChiSquare, Gaussian, Interval, exponential_order_means,
                                    infer, student_two_sided, weighted_symmetric_limit)


class DistributionTests(unittest.TestCase):
    def check(self,q,c,target,rule):
        for order in permutations(c):
            p=infer(q,order)
            self.assertIsNotNone(p,q)
            self.assertEqual(order[p[0]],target)
            self.assertEqual(p[1],"distribution_"+rule)

    def test_event_algebra(self):
        d=Gaussian(0,1)
        self.assertAlmostEqual(d.probability(Interval(-1,1)),.682689492137)
        self.assertAlmostEqual(d.conditional(Interval(0,1),Interval(0,inf)),.682689492137)
        self.assertAlmostEqual(d.conditional(Interval(-1,0),Interval(-inf,0)),.682689492137)
        self.assertEqual(d.conditional(Interval(1,2),Interval(-2,-1)),0)
        self.assertGreater(d.probability(Interval(-12,-11)),0)
        self.assertAlmostEqual(d.probability(Interval(11,12)),d.probability(Interval(-12,-11)))
        self.assertEqual(Gaussian(3,16).average(4),Gaussian(3,4))
        with self.assertRaises(ValueError): Gaussian(1,0)

    def test_symbol_binding(self):
        q="If Y has a normal distribution with mean 0 and standard deviation 1, find P(Y < 1 | Y > 0)."
        self.check(q,(".6827",".8413",".3413"),".6827","conditional")
        self.assertIsNone(infer(q.replace("Y > 0","Z > 0"),(".6827",".8413")))
        self.assertIsNone(infer(q.replace("normal distribution","distribution"),(".6827",".8413")))
        self.assertIsNone(infer(q,(".6827",".683",".8413")))
        self.assertIsNone(infer(q,(".6900",".8413")))

    def test_chi_square(self):
        self.assertAlmostEqual(ChiSquare(2).survival(4),exp(-2))
        self.assertAlmostEqual(ChiSquare(4).survival(4),3*exp(-2))
        self.assertAlmostEqual(ChiSquare(1).survival(1),.3173105078629)
        q="Let U_1, U_2, \\ldots, U_4 be a random sample from the standard normal distribution N(0,1). Let V=U_1^2+U_2^2+\\cdots+U_4^2. Find P(V > 4)"
        self.check(q,(".4060",".1353",".5940"),".4060","chi_square")
        self.assertIsNone(infer(q.replace("U_4^2","U_5^2"),(".4060",".1353")))
        self.assertIsNone(infer(q.replace("U_2^2","U_2"),(".4060",".1353")))
        self.assertIsNone(infer(q.replace("N(0,1)","N(1,1)"),(".4060",".1353")))
        self.check("W follows a chi-square distribution with 2 degrees of freedom. Find P(W>4)",(".1353",".8647"),".1353","chi_square")

    def test_weighted_limit(self):
        self.assertEqual(weighted_symmetric_limit(2,20,2),(Fraction(0),Fraction(16)))
        self.assertEqual(weighted_symmetric_limit(0,3,2),(Fraction(0),Fraction(12)))
        q=r"Let X_1, X_2,... be independent variables each taking values +2 or -2 with probabilities 1/2 and 1/2. It is known that \sqrt{5/n^5}*\sum_{k=1}^n k^2*X_k converges in distribution to a normal distribution N(a,b) as n goes to infinity. Here a is the expectation and b is the variance. What are the values of a and b? Return the answers as a list."
        self.check(q,("[0,4]","[4,0]","[0,1]"),"[0,4]","weighted_limit")
        self.assertIsNone(infer(q.replace("n^5","n^3"),("[0,4]","[4,0]")))
        self.assertIsNone(infer(q.replace("independent","dependent"),("[0,4]","[4,0]")))

    def test_student(self):
        self.assertAlmostEqual(student_two_sided(1,1),.5)
        self.assertAlmostEqual(student_two_sided(2,10),.07338803477)
        self.assertAlmostEqual(student_two_sided(0,16),1)
        q=r"Let A and B have a bivariate normal distribution with correlation coefficient \rho. To test H_0: \rho=0 against H_1: \rho \neq 0, a random sample of n pairs of observations is selected. Suppose that the sample correlation coefficient is r=0.5. Using a significance level of \alpha=0.05, find the smallest value of the sample size n so that H_0 is rejected."
        self.check(q,("15","16","17"),"16","correlation_size")
        self.assertIsNone(infer(q.replace("\\neq 0","> 0"),("15","16","17")))

    def test_exponential_spacings(self):
        self.assertEqual(exponential_order_means(3,6),(2,5,11))
        q=r"Let X_1 and X_2 be independent and identically distributed random variables from an exponential distribution with mean 6. Let Y_1=\min(X_1, X_2) and Y_2=\max(X_1, X_2). Let Z=4 Y_1-Y_2. Compute E(Z)."
        self.check(q,("3","9","21"),"3","order_expectation")
        self.assertIsNone(infer(q.replace("mean 6","parameter 6"),("3","9")))
    
    def test_sample_mean(self):
        q=r"Here are data on four of them: $$\begin{array}{llll} 5 & 4 & 7 & 8 \end{array}$$ Assume that these data are a random sample from a normal distribution $N\left(\mu,\sigma^2\right)$. Find the value of a point estimate of $\mu$."
        self.check(q,("6","5","7"),"6","sample_mean")
        self.assertIsNone(infer(q.replace("four","three"),("6","5")))
        self.assertIsNone(infer(q.replace("4 & 7","4 & unknown"),("6","5")))
