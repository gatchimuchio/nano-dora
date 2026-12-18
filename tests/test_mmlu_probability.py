# SPDX-License-Identifier: Apache-2.0
"""Synthetic probability tasks and failures of the underlying assumptions."""
from itertools import permutations
from pathlib import Path
from fractions import Fraction as F
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_probability import infer


class ProbabilityTests(unittest.TestCase):
    def expect(self, q, answer, *others):
        witness = None
        for c in permutations((answer, *others)):
            hit = infer(q, c)
            self.assertIsNotNone(hit, (q,c))
            self.assertEqual(c[hit[0]], answer)
            self.assertTrue(hit[1].startswith("probability_"))
            if witness:
                self.assertEqual(witness, hit[1:])
            witness = hit[1:]

    def test_description(self):
        self.expect("Use the list of numbers: 1, 4, 2, 4, 1. What is the mode?", "4 and 1", "4 only", "No mode")
        self.expect("Find the mode or modes of the sample 4, 6, 9.", "No mode", "6", "9")
        self.expect("What is the value of the median for the numbers 1, 7, 6, 2?", "4", "6", "3")
        self.expect("Sam's exam scores were 80, 88 and 96. What was their mean score?", "88", "84")
        self.expect("Find the mean weight of the sample of boxes that weighed 2 kg, 3 kg, and 7 kg.",
                    "4 kg", "4 lbs", "5 kg")
        self.expect("In a group of 8 scores, the smallest score is decreased by 24 points. "
                    "What will happen to the mean?", "It will decrease by 3 points.", "It will increase by 3 points.")

    def test_events(self):
        self.expect("Given the probabilities P(A)=0.6 and P(B)=0.1, what is the probability of the union "
                    "P(A ∪ B) if A and B are mutually exclusive? If A and B are independent? If B is a subset of A?",
                    ".7, .64, .6", ".6, .7, .64")
        self.expect("Suppose that A, B, and C are mutually independent events and that P(A)=0.2, P(B)=0.5, "
                    "and P(C)=0.3. Find the probability that all three events occur?", "0.03", "0.06")
        self.expect("A point (x, y) is randomly picked from inside the rectangle with vertices "
                    "(0,0), (5,0), (5,1), and (0,1). What is the probability that x > y?", "9/10", "1/10")
        self.expect("If a real number x is chosen at random in the interval [0, 2] and a real number y is "
                    "chosen at random in the interval [0, 5], what is the probability that x < y?", "4/5", "1/5")

    def test_countable_spaces(self):
        for n in range(2, 8):
            q = f"We roll a fair {n}-sided die 3 times. What is the probability that we get a 1 in exactly 1 of the rolls?"
            self.expect(q, str(F(3*(n-1)**2, n**3)), "0", "1")
        self.expect("A coin is tossed 4 times. What is the probability that there will be 2 heads and 2 tails?",
                    "3/8", "1/4", "1/2")
        self.expect("There are 10 toys, 4 of which are broken. Two toys are selected at random. "
                    "What is the probability that exactly 1 are broken?", "8/15", "1/3", "2/5")
        self.expect("Find the probability of a full house in a standard five-card poker hand.",
                    "3744/2598960", "1/624", "624/2598960")

    def test_sampling_design(self):
        q = ("An urn contains three blue and two white balls. The balls are drawn from the urn at random, "
             "one at a time. Find the probability that the second blue ball is the third ball drawn "
             "if the sampling is done {} replacement.")
        self.expect(q.format("with"), "36/125", "3/10")
        self.expect(q.format("without"), "2/5", "36/125")
        self.expect("An urn contains five colored balls: three green and two gray. Two balls are selected at "
                    "random without replacement, and you are told that at least one of them is green. "
                    "What is the probability that the other ball is also green?", "1/3", "3/10")

    def test_tail_bounds(self):
        intro = "If X is a random variable with mean 5 and variance 2, use Chebyshev's inequality to find "
        self.expect(intro + "a lower bound for P(1 < X < 9).", ".875", ".125")
        self.expect(intro + r"an upper bound for $P(|X-5| \geq 4)$.", ".125", ".875")
        self.assertIsNone(infer(intro + "a lower bound for P(0 < X < 9).", (".875", ".125")))
        q = "If the distribution of Y is b(n, 0.5), give a lower bound for P(|Y/n-0.5|<0.1) when n=100."
        self.expect(q, ".75", ".25")
        self.assertIsNone(infer(q.replace("0.1)", "0.0)"), (".75", ".25")))

    def test_normal_and_poisson(self):
        self.expect("Let X and Y be independent with distributions N(3,1) and N(3,4), respectively. "
                    "Evaluate P(X>Y)=P(X-Y>0).", "0.5", "0.4")
        self.expect("You need to construct a 95% confidence interval for a population proportion. What is "
                    "the upper critical value of z to be used in constructing this interval?", "1.96", "1.64")
        q = (r"Let {N(t), t=[0, \infty]} be a Poisson process with rate $\lambda = 1$. "
             "Find the probability of no arrivals in [2, 4)")
        self.expect(q, "0.1353", "0.13", "0.8647")
        self.assertIsNone(infer(q, ("0.1353", "0.14")))
        self.expect("Determine the constant c such that f(x)= c x^2(1-x)^2, 0 < x < 1 is a pdf.", "30", "60")

    def test_rejection(self):
        q = "What is the probability of getting a 3 on each of two successive rolls of a balanced die?"
        self.expect(q, "1/36", "1/6")
        self.assertIsNone(infer(q, ("1/36", "2/72")))
        for stem in (q.replace("balanced","loaded"), q.replace("3","7"), q + " The rolls are dependent.",
                     "A coin is tossed 6 times. What is the probability there will be 2 heads and 1 tail?",
                     "Let X and Y be dependent with distributions N(5,1) and N(5,2), respectively. "
                     "Evaluate P(X>Y)=P(X-Y>0)."):
            self.assertIsNone(infer(stem, ("1/36", "1/2", "3/8")))
