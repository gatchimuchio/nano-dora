"""Synthetic finite models, independent of benchmark IDs and answers."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))

from mmlu_counting import infer


class CountingTest(unittest.TestCase):
    def check(self, q, correct, *others):
        trace = None
        for choices in permutations((correct, *others)):
            p = infer(q, choices)
            self.assertIsNotNone(p, q)
            self.assertEqual(choices[p[0]], correct)
            self.assertTrue(p[1].startswith("count_"))
            trace = trace or p[1:]
            self.assertEqual(p[1:], trace)

    def test_cycles_are_not_set_partitions(self):
        stem = "How many ways are there to partition a set of 4 elements into 2 non-empty "
        self.check(stem + "cycles?", "11", "14", "7")
        self.check(stem + "ordered subsets?", "36", "14", "7", "11")
        self.check(stem.replace("2 non-empty ", "an ordered family of 2 non-empty ") +
                   "subsets?", "14", "36", "7", "11")
        self.check(stem + "subsets?", "7", "11", "14")
        self.check("In how many ways can 4 people be seated at 2 identical round tables? "
                   "Each table must have at least one person seated.", "11", "22")

    def test_minimum_sizes(self):
        self.check("In how many ways can a set of 5 distinct letters be partitioned into "
                   "2 nonempty groups if each group must contain at least 2 letters?", "10", "15")
        self.check("How many ways are there to distribute 5 identical balls into 3 distinct boxes "
                   "if no box can be left empty?", "6", "21")
        self.check("In how many ways can 5 distinct balls be placed into 2 identical boxes "
                   "if each box must have at least 2 balls?", "10", "20")

    def test_arrangements(self):
        self.check("How many ways can we form a 4-digit number using the digits 0, 0, 2, 3?",
                   "6", "12")
        self.check("How many ways are there to arrange 3 pairs of parentheses such that "
                   "they are balanced?", "5", "20")
        self.check("How many ways are there to arrange 4 people in a line such that no one "
                   "is standing in their correct position?", "9", "24")
        self.check("How many ways are there to color the faces of a cube with 2 colors, "
                   "up to rotation?", "10", "64")

    def test_quotas(self):
        self.check("How many ways can a committee of 2 men and 2 women be selected from "
                   "a group of 4 men and 5 women?", "60", "90")
        q = ("A box contains 2 red, 1 yellow, and 3 blue balls. Balls are {}. "
             "In how many ways can we choose 2 balls, if at least 1 are blue?")
        self.check(q.format("distinct even with the same color"), "12", "3")
        self.check(q.format("identical except for their colors"), "3", "12")
        self.check("How many ways can 2 students be selected from a class of 5?", "10", "20")

    def test_uniform_outcomes(self):
        self.check("What is the probability of exactly two tails in three flips of a fair coin?",
                   "37.5 percent", "1/4")
        self.check("Two fair dice are rolled. What is the probability that the sum is 2 or 12?",
                   r"$\frac{1}{18}$", "2/12")
        self.check("Two 4-sided dice are rolled. What is the probability that one of the dice "
                   "show prime numbers and the rest show composite numbers?", "1/4", "1/2")
        self.check("If I roll 2 standard 4-sided dice and multiply the number on the face of "
                   "each die, what is the probability that the result is a composite number?",
                   "11 / 16", "12 / 16")
        self.check("Sam rolls 2 fair 5-sided dice and each of the dice has faces numbered "
                   "from 1 to 5. What is the probability that exactly 1 of the dice show "
                   "an odd number?", "12/25", "1/2")
        self.check("A box has 3 red and 2 green balls. A ball is selected and not replaced, "
                   "then a second is selected. Find the probability that both are the same color?",
                   "2/5", "1/2")

    def test_unsupported_conditions_and_options(self):
        q = "What is the probability of exactly two heads in three flips of a fair coin?"
        for bad in ("0.375", "3/0", "0.3²", "3/8 or 1/4", "2,51"):
            self.assertIsNone(infer(q, ("3/8", bad)))
        for variant in (q + " Unless the first is tails.", q.replace("fair", "biased"),
                        q.replace("three", "100000"), q.replace("exactly", "at most")):
            self.assertIsNone(infer(variant, ("3/8", "1/2")))
        self.assertIsNone(infer(q, ("0.38", "0.37")))
