# SPDX-License-Identifier: Apache-2.0
"""Sampling and inference exercises with constructed parameters."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_inference import infer


class InferenceTests(unittest.TestCase):
    def check(self, q, winner, *others):
        reference = None
        options = (winner, *others)
        for order in permutations(options):
            result = infer(q, order)
            self.assertIsNotNone(result, (q, order))
            self.assertEqual(order[result[0]], winner)
            self.assertTrue(result[1].startswith("inference_"))
            if reference is not None:
                self.assertEqual(result[1:], reference)
            reference = result[1:]
        self.assertIsNone(infer("Which statement is not supported? " + q, options))
        self.assertIsNone(infer(q, options + (winner,)))

    def test_conditional_probability(self):
        q = ("A value is normally distributed with a mean of 20 and standard deviation of 2. "
             "Suppose the value is under 20. What is the probability it is greater than 18?")
        self.check(q, "0.6827", "0.3413", "0.3173")
        self.check(q.replace("greater than", "less than"), "0.3173", "0.6827", "0.3413")
        self.assertIsNone(infer(q.replace("normally", "uniformly"), ("0.6827", "0.50")))
        self.assertIsNone(infer(q.replace("than 18", "than 21"), ("0.6827", "0.3173")))

    def test_central_interval(self):
        q = ("Durations are normally distributed with a mean of 100 and a standard deviation of 10. "
             "What is the middle 90 percent?")
        self.check(q, "(83.55, 116.45)", "(90, 110)", "(80, 120)")
        self.assertIsNone(infer(q.replace("90 percent", "120 percent"), ("(90, 110)", "(80, 120)")))

    def test_quartile(self):
        q = ("Scores are normally distributed with a mean of 40. The third quartile of scores "
             "is 53.49. What is the standard deviation?")
        self.check(q, "20", "10", "30")
        self.assertIsNone(infer(q.replace("third", "first"), ("20", "10")))

    def test_sample_spread(self):
        q = "Find the variance of the sample of observations 3, 6, 9."
        self.check(q, "9", "6", "3")
        self.check(q.replace("variance", "standard deviation"), "3", "6", "9")
        self.check("Find the mean, median, and mode. 3, 3, 6", "Mean: 4, median: 3, mode: 3",
                   "Mean: 3, median: 3, mode: 6")

    def test_quantiles(self):
        q = ("Times are normally distributed. 50% last over 12 hours and 84.13% last less than 14 hours. "
             "Find the mean and standard deviation.")
        self.check(q, "μ = 12; σ = 2", "μ = 12; σ = 1", "μ = 14; σ = 2")
        self.assertIsNone(infer(q.replace("14 hours", "14 minutes"), ("μ = 12; σ = 2", "μ = 14; σ = 2")))

    def test_sample_mean(self):
        q = ("The process has μ=8 and σ=2. A random sample of size n=64 is taken. "
             "Find the probability the sample mean is greater than 8.25.")
        self.check(q, "0.1587", "0.8413", "0.50")
        self.check(q.replace("greater", "less"), "0.8413", "0.1587")
        self.assertIsNone(infer(q.replace("n=64", "n=4"), ("0.1587", "0.8413")))
        q = ("Let xbar be the mean of a random sample of size 100 from an exponential distribution "
             "with mean 10. Approximate P(9 <= xbar <= 11).")
        self.check(q, "0.6827", "0.1587", "0.8413")

    def test_precision_planning(self):
        q = "For a proportion, what sample size yields a 95% confidence interval with width of at most 0.10?"
        self.check(q, "385", "384", "97")
        self.check(q.replace("width", "margin of error"), "97", "385", "96")
        self.assertIsNone(infer(q.replace("95%", "one-sided 95%"), ("385", "384")))

    def test_power_and_direction(self):
        q = ("H0: μ = 10 Ha: μ > 10. Which significance level and sample size "
             "produce the highest power when μ = 11?")
        good = "α = 0.03, n = 42"
        self.check(q, good, "α = 0.03, n = 40", "α = 0.01, n = 42")
        self.assertIsNone(infer(q, ("α = 0.03, n = 40", "α = 0.01, n = 42")))
        self.assertIsNone(infer(q.replace("> 10", "< 10"), (good, "α = 0.01, n = 42")))

    def test_t_and_df(self):
        q = ("H0: μ = 78 Ha: μ < 78. Data are normally distributed. A random sample of 25 "
             "has a mean of 76 grams and a standard deviation of 5 grams. Give the p-value.")
        tails = ("P(t < -2) with 24 degrees of freedom", "P(t > -2) with 24 degrees of freedom")
        self.check(q, *tails, "P(t < -2) with 25 degrees of freedom")
        self.check(q.replace("< 78", "> 78"), *tails[::-1])
        self.assertIsNone(infer(q.replace("a standard", "a population standard"), tails))

    def test_coverage(self):
        q = "Which definition describes an 87% confidence interval?"
        self.check(q, "87% in repeated samples the interval will contain the true value of the parameter",
                   "87% in repeated samples the interval will contain the estimated value of the parameter",
                   "13% in repeated samples the interval will contain the true value of the parameter")

    def test_random_sums(self):
        q = ("Two readings have a standard deviation of 3 and a standard deviation of 4 respectively. "
             "Assuming independence, find the standard deviation of the total.")
        self.check(q, "5", "7", "25")
        self.assertIsNone(infer(q.replace("independence", "positive correlation"), ("5", "7")))

    def test_null_and_procedure(self):
        q = ('A random sample of 14 seniors and a separate random sample of 19 juniors. '
             'Answers categorized as "yes" or "no". State the null hypothesis.')
        self.check(q, 'The proportion of "yes" seniors is equal to the proportion of "yes" juniors.',
                   'The proportion of "yes" seniors is equal to the proportion of "no" juniors.')
        self.check("One variable is dichotomous and the other is interval and continuous. "
                   "Which correlation is appropriate?", "Point-biserial", "Biserial")

    def test_event_partition(self):
        q = ("There is a 20% probability of frost and no snow. Given a 45% probability of no frost, "
             "the probability of both frost and snow is")
        self.check(q, "0.35", "0.45", "0.65")
        self.assertIsNone(infer(q.replace("45%", "95%"), ("0.35", "0.45")))

    def test_finite(self):
        self.check("Roll two fair two-sided dice. What is the expected value of the larger of the two?",
                   "7/4", "3/2", "5/4")
        q = ("Three bags are assigned to three boxes, one to each. If assigned randomly, what is the "
             "probability that exactly one of them are assigned to the correct boxes?")
        self.check(q, "1/2", "1/3", "1/6")
        self.check(q.replace("exactly one", "exactly three"), "1/6", "1/2")
        q = ("Three digits are drawn at random with replacement from 0 to 4. "
             "Any permutation qualifies. Find the probability if you select 1,1,2.")
        self.check(q, "0.024", "0.048", "0.008")
        self.assertIsNone(infer(q.replace("with replacement", "without replacement"), ("0.024", "0.048")))

    def test_inclusion_exclusion(self):
        q = ("Robin and Dell both play. The probability that at least one of them scores is 0.63. "
             "The probability that they both score is 0.14. The probability that Robin scores today is 0.37. "
             "What is the probability that Dell scores today?")
        self.check(q, "0.40", "0.37", "0.26")
        self.assertIsNone(infer(q.replace("0.14", "0.45"), ("0.71", "0.26")))

    def test_binomial(self):
        q = ("Let Y be the number of defectives in a box of 4 units. Each unit is defective "
             "with probability 0.5. Find the probability that Y=0,1, or 2 by using the binomial distribution.")
        self.check(q, "0.6875", "0.75", "0.3125")
        self.assertIsNone(infer(q.replace("box of 4", "box of 1"), ("0.6875", "0.3125")))
