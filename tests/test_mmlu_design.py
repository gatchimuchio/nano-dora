# SPDX-License-Identifier: Apache-2.0
"""Constructed exercises; alter the estimand, inputs and candidate order."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_design import infer


class DesignTests(unittest.TestCase):
    def check(self, q, winner, *others):
        options = (winner, *others)
        reference = None
        for order in permutations(options):
            p = infer(q, order)
            self.assertIsNotNone(p, (q, order))
            self.assertEqual(order[p[0]], winner)
            self.assertTrue(p[1].startswith("design_"))
            if reference:
                self.assertEqual(p[1:], reference)
            reference = p[1:]
        self.assertIsNone(infer("Which is not true? " + q, options))
        self.assertIsNone(infer(q, options+(winner,)))

    def test_estimates(self):
        q = "A sample n=40 has y=12 successes. For a proportion give a point estimate of p."
        self.check(q, "0.30", "0.12", "0.40")
        self.assertIsNone(infer(q.replace("40", "8"), ("1.5", "0.3")))
        self.assertIsNone(infer(q, ("0.3", "0.30")))
        q = ("For the proportions, 12 out of a random sample of 40 from group 2 and "
             "2 out of a random sample of 10 from group 1 agree. Give a point estimate of p_1-p_2.")
        self.check(q, "-0.1", "0.1", "0.3")
        self.check(q.replace("p_1-p_2", "p_2-p_1"), "0.1", "-0.1")
        self.assertIsNone(infer(q.replace("group 1", "group 2"), ("0.1", "-0.1")))

    def test_order(self):
        q = (r"Y_1 < Y_2 < Y_3 are the order statistics of a random sample "
             r"from a continuous law. Calculate P(Y_1 < \pi_{0.5} < Y_3).")
        self.check(q, "0.75", "0.25", "0.5")
        self.check(q.replace("P(Y_1", "P(Y_2"), "0.375", "0.75")
        self.assertIsNone(infer(q.replace("continuous", "discrete"), ("0.75", "0.5")))
        self.assertIsNone(infer(q.replace("random sample", "dependent sample"), ("0.75", "0.5")))
        q = (r"Y_1 < Y_2 are the order statistics of independent observations from a continuous law. "
             r"The 25th percentile is \pi_{0.25}=4. Find P(Y_2<4).")
        self.check(q, "0.0625", "0.25")
        self.assertIsNone(infer(q.replace("Y_2<4", "Y_2<5"), ("0.25", "0.0625")))

    def test_score(self):
        q = ("A score of 40 on the music test and a score of 60 on the drawing test. "
             "Means and standard deviations are respectively 50 and 10 for the drawing test, "
             "20 and 5 for the music test. Performance was best on which test?")
        self.check(q, "Music", "Drawing")
        self.check(q.replace("best", "worst"), "Drawing", "Music")
        for x in ("20", "0"):
            self.assertIsNone(infer(q.replace("and 5 for", f"and {x} for"), ("music", "drawing")))

    def test_residual(self):
        q = "Regression line y = −1 + 3x. Point x = 2, y = 3. What is the residual for this point?"
        self.check(q, "-2", "2", "5")
        self.check(q.replace("y = 3", "y = 7"), "2", "-2")
        for replacement in ("standardized residual", "absolute residual"):
            self.assertIsNone(infer(q.replace("residual", replacement), ("-2", "2")))
        self.assertIsNone(infer(q.replace("3x", "3x^2"), ("-2", "2")))

    def test_roles(self):
        q = ("In regression, what are alternative names for the independent variable? "
             "(i) The response variable (ii) The predictor (iii) The regressand")
        self.check(q, "(ii)", "(i) and (iii)", "(iii)")
        self.check(q.replace("independent", "dependent"), "(i) and (iii)", "(ii)")
        self.assertIsNone(infer(q.replace("predictor", "intercept"), ("(ii)", "(i) and (iii)")))

    def test_correlation(self):
        q = "A correlation between sales and costs is ____. About 36% of variance in costs is explained by sales."
        self.check(q, "0.6", "0.36", "0.16")
        self.assertIsNone(infer(q, ("0.6", "-0.6")))
        q = "Sales and costs have a correlation of -0.6. Which statement follows?"
        a = "36% of the variation in costs is explained by sales."
        self.check(q, a, a.replace("36", "60"), a.replace("sales", "paint"))
        self.assertIsNone(infer(q.replace("correlation", "rank correlation"), (a, "0.6")))
        q = ("The correlation between length and height is -0.3. If the lengths are converted "
             "from centimeters to inches, what will the correlation be?")
        self.check(q, "-0.3", "0.3")
        self.assertIsNone(infer(q.replace("centimeters", "negative centimeters"), ("-0.3", "0.3")))

    def test_descriptive(self):
        q = "Data 2, 2, 3, 5. Find measures of central tendency and the range of the data."
        a = "mean: 3, median: 2.5, mode: 2, range: 3"
        self.check(q, a, a.replace("2.5", "3"))
        self.assertIsNone(infer(q.replace("3, 5", "5, 5"), (a, "3")))
        q = "What is the sign of skewness for measurements 1 cm, 1 cm, 2 cm, 12 cm?"
        self.check(q, "Positively skewed", "Negatively skewed")
        self.check(q.replace("1 cm, 1 cm", "12 cm, 12 cm"), "Negatively skewed", "Positively skewed")
        self.assertIsNone(infer(q.replace("2 cm", "2 meters"), ("Positively skewed", "Negatively skewed")))

    def test_sampling(self):
        q = "Types of non-probability samples include:"
        a, b = "quota and snowball samples", "cluster and stratified samples"
        self.check(q, a, b, "snowball and cluster samples")
        self.check(q.replace("non-", ""), b, a)
        self.assertIsNone(infer(q, (a, "convenience and quota samples")))
        q = "A survey of village musicians to measure interest in concerts. What is the population of interest?"
        self.check(q, "All village musicians", "All musicians", "All village musicians playing concerts")
        q = "An experiment examines effects of ink on quality. Observations were split into groups by region."
        self.check(q, "Region is a blocking factor", "Ink is a blocking factor")
        self.assertIsNone(infer(q.replace("by region", "by ink"),
                                ("Region is a blocking factor", "Ink is a blocking factor")))

    def test_measurement(self):
        a = "The instrument measures what it aims to measure."
        b = "The instrument yields consistent results."
        d = "The instrument measures an underlying trait."
        self.check("What is validity?", a, b, d)
        self.check("What is reliability?", b, a, d)
        self.check("What is construct validity?", d, a, b)
        self.assertIsNone(infer("What is predictive validity?", (a, b, d)))
        q = "Weeks later I give the same test to the same subjects and correlate two sets of scores."
        self.check(q, "test-retest reliability", "internal consistency")
        self.assertIsNone(infer(q, ("test-retest reliability", "stability")))
        self.assertIsNone(infer(q.replace("same subjects", "other subjects"),
                                ("test-retest reliability", "internal consistency")))

    def test_autocorrelation(self):
        q = "The Durbin-Watson statistic is close to four. What is the first order autocorrelation?"
        self.check(q, "Near minus one", "Near plus one")
        self.check(q.replace("four", "two"), "Near zero", "Near minus one")
        self.assertIsNone(infer(q.replace("first", "second"), ("Near zero", "Near minus one")))


    def test_lag_one_against_differences(self):
        from fractions import Fraction
        n = 400
        runs = (1,) * (n // 2) + (-1,) * (n // 2)
        alternating = (1, -1) * (n // 2)
        # Both sequences are centered. Compute the two statistics independently.
        for errors, limit, sign in ((runs, 0, 1), (alternating, 4, -1)):
            self.assertEqual(sum(errors), 0)
            energy = sum(x*x for x in errors)
            pairs = list(zip(errors, errors[1:]))
            dw = Fraction(sum((a-b)**2 for a,b in pairs), energy)
            lag = Fraction(sum(a*b for a,b in pairs), energy)
            self.assertLess(abs(dw - limit), Fraction(1, 50))
            self.assertLess(abs(lag - sign), Fraction(1, 50))
            self.assertEqual(dw, 2 - 2*lag - Fraction(errors[0]**2 + errors[-1]**2, energy))
            q = f"Durbin-Watson statistic is near {limit}. Estimate first-order autocorrelation."
            self.check(q, f"Near {sign}", f"Near {-sign}", f"Exactly {sign}")

    def test_lag_estimate_bounds_and_aliases(self):
        q = "The Durbin Watson statistic is near 1.5. Estimate the first-order autocorrelation."
        self.check(q, "Near 0.25", "Near -0.25")
        self.assertIsNone(infer(q, ("Near 0.25", "Close to +0.250")))
        self.assertIsNone(infer(q.replace("1.5", "5"), ("Near -1.5", "Near 1.5")))
        self.assertIsNone(infer(q + " Instead give the second lag.", ("Near 0.25", "Near -0.25")))


if __name__ == "__main__":
    unittest.main()
