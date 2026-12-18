"""Synthetic tests of direction, units, precision and order in MMLU statistics."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_stats import infer


class StatisticsTest(unittest.TestCase):
    normal = "X is normally distributed with mean 40 and standard deviation 2. "

    def check(self, question, choices, expected, rule):
        for order in permutations(choices):
            proof = infer(question, order)
            self.assertIsNotNone(proof, question)
            self.assertEqual(order[proof[0]], expected)
            self.assertEqual(proof[1], "stats_" + rule)
            self.assertTrue(proof[2] and proof[3])

    def test_variance_divisor(self):
        choices = ("4", "8/3", "2")
        for scope, answer in (("sample", "4"), ("population", "8/3")):
            self.check(f"Calculate the {scope} variance of 0, 2, 4", choices, answer, scope + "_variance")
        self.check("Find the standard deviation of the sample 0, 2, 4", choices, "2", "sample_sd")
        self.assertIsNone(infer("Find the variance of 0, 2, 4", choices))
        self.assertIsNone(infer("Find the sample variance of the population 0, 2, 4", choices))

    def test_mode_and_range(self):
        self.check("Find the mode of 1, 7, 7, 6", ("no mode", "7", "6"), "7", "mode")
        self.check("Find the mode of 1, 6, 7", ("no mode", "7"), "no mode", "mode")
        self.assertIsNone(infer("Find the mode of 1, 1, 7, 7", ("1", "7", "no mode")))
        self.check("Determine the range of -10, 8, 3", ("-2", "18"), "18", "range")

    def test_uniform_and_discrete(self):
        self.check("Compute the variance of a random variable X uniformly distributed on [-1, 1].",
                   ("(1/3)", "1/2", "1"), "(1/3)", "uniform_variance")
        base = ("Find the variance of the random variable with probability distribution: "
                "x Pr(X = x) -1 (1/2) 3 (1/2)")
        self.check(base, ("3", "4", "5"), "4", "pmf_variance")
        for invalid in (base.replace("1/2", "1/4"), base.replace("3 (", "-1 ("), base.replace("1/2", "1/0")):
            self.assertIsNone(infer(invalid, ("3", "4", "5")))

    def test_interval_and_non_normal(self):
        task = "Find P(38 < X <= 42)."
        choices = (".6827", ".1587", ".8413")
        self.check(self.normal + task, choices, ".6827", "normal_interval")
        self.check(self.normal + "Find P(X > 42)", choices, ".1587", "normal_tail")
        self.check(self.normal + "Find the probability that X is below 42.", choices, ".8413", "normal_tail")
        for wrong in ("Find P(42 < X < 38)", "Find P(38 < Y < 42)", "Find P(X > 42) given X > 40"):
            self.assertIsNone(infer(self.normal + wrong, choices))
        self.assertIsNone(infer("X has mean 40 and standard deviation 2. " + task, choices))
        self.assertIsNone(infer(self.normal.replace("deviation 2", "deviation 0") + task, choices))

    def test_no_nearest_guess_or_rounding_tie(self):
        q = self.normal + "Find P(38 < X < 42)"
        for choices in ((".68", "0.683"), (".681", ".689"), (".7", ".9"), (".6827", ".6827")):
            self.assertIsNone(infer(q, choices))
        tie = self.normal.replace("deviation 2", "deviation 4") + "Find the z-score for a raw score of 41"
        self.assertIsNone(infer(tie, (".2", ".3")))

    def test_ordered_z_scores(self):
        q = self.normal + "What z-scores correspond to raw scores of 44, 37, and 40?"
        self.check(q, ("2, -1.5, 0", "2, 0, -1.5", "-2, 1.5, 0"), "2, -1.5, 0", "z_scores")

    def test_quantile_direction_and_units(self):
        q = ("The probability is .1 that a value drawn from a normal distribution with "
             "mean 10 and standard deviation 2 will be below what value?")
        self.check(q, ("7.44", "12.56"), "7.44", "normal_quantile")
        self.check(q.replace("below", "above"), ("7.44", "12.56"), "12.56", "normal_quantile")
        q = ("The lengths of rods are normally distributed with a mean of 10 cm and a standard deviation of 2 cm. "
             "What length of rod is the 10th percentile of the lengths of all the rods?")
        self.check(q, ("7.44 cm", "12.56 cm"), "7.44 cm", "normal_quantile")
        self.assertIsNone(infer(q, ("7.44 mm", "12.56 mm")))
        self.assertIsNone(infer(q.replace("2 cm", "2 mm"), ("7.44 cm", "12.56 cm")))

    def test_percent_scope(self):
        q = ("The mean number of hours in contracts is 120 with a standard deviation of 6. "
             "If the number of hours per contract is normally distributed, "
             "what percentage of contracts have less than 114 hours?")
        self.check(q, ("15.87%", "84.13%"), "15.87%", "normal_percent")
        self.assertIsNone(infer(q.replace("114 hours", "114 minutes"), ("15.87%", "84.13%")))
        self.assertIsNone(infer(q, ("15.87", "84.13")))
