"""Independent synthetic time-value examples, with no benchmark records."""

import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_interest import infer


class InterestTests(unittest.TestCase):
    def check_result(self, q, choices, expected, rule):
        evidence = None
        for order in itertools.permutations(choices):
            proof = infer(q, order)
            self.assertIsNotNone(proof)
            self.assertEqual(order[proof[0]], expected)
            self.assertEqual(proof[1], "interest_" + rule)
            if evidence is None:
                evidence = proof[1:]
            self.assertEqual(evidence, proof[1:])

    def test_simple_term_and_annual_rate(self):
        q = "Calculate the simple interest on $750 at 12% per year for 8 months."
        self.check_result(q, ("$60", "$90", "$810"), "$60", "simple")
        self.assertIsNone(infer(q.replace("months", "days"), ("$2", "$60")))

    def test_principal_interest_and_discount_are_separate(self):
        choices = ("$440.00", "$2,000.00", "$2,440.00", "$2,420.00")
        self.check_result("Find the future value of $2,000 at 10% compounded annually for 2 years.",
                          choices, "$2,420.00", "balance")
        self.check_result("Find the compound interest on $2,000 at 10% compounded annually for 2 years.",
                          ("$420", "$2,420"), "$420", "earned")
        self.check_result("Find the present value of $2,420 due in 2 years at 10% compounded annually.",
                          choices, "$2,000.00", "present")

    def test_effective_rate_units_and_rounding(self):
        q = "Find the effective annual rate for 10% compounded semiannually?"
        self.check_result(q, ("0.10", "0.1025", "0.11"), "0.1025", "effective")
        self.check_result(q, ("10.25%", "10.00%"), "10.25%", "effective")
        self.assertIsNone(infer(q, ("10.25%", "0.1025")))
        self.assertIsNone(infer(q, ("0.1024", "0.1026")))
        self.assertIsNone(infer(q, ("10.25%", "10.250%")))
        self.assertIsNone(infer(q.replace("for", "(between 0 and 1) for"), ("10.25%", "10%")))

    def test_annuity_timing_at_positive_and_zero_rate(self):
        q = "Find the future value of an ordinary annuity of $100 per year for 2 years at 10%."
        choices = ("200", "210", "231")
        self.check_result(q, choices, "210", "cash_flows")
        self.check_result(q.replace("ordinary annuity", "annuity due"), choices, "231", "cash_flows")
        self.check_result(q.replace("10%", "0%"), choices, "200", "cash_flows")
        self.assertIsNone(infer(q.replace("ordinary ", ""), choices))

    def test_delayed_and_net_present_values(self):
        q = ("For 2 payments of $1,331 each end-of-year, with 10% rate of return, "
             "what is the present value if the first payment is made at the end of the second year?")
        self.check_result(q, ("2100", "2310"), "2100", "cash_flows")
        q = ("Given a 10% discount rate with cash inflows of $121 at the end of each year "
             "for two years and an initial investment of $230, what is the net present value?")
        self.check_result(q, ("$210", "-$20", "$20"), "-$20", "cash_flows")

    def test_regression_unknown_terms_and_malformed_amounts(self):
        q = "Find the future value of $500 at 20% compounded annually for one year."
        for invalid in (q + " Subtract fees.", q.replace("500", "5,00"),
                        q.replace("one", "100000"), q.replace("annually", "daily"),
                        q.replace("20%", "20% per month"), q.replace("future", "net future"),
                        q.replace("one", "²"), q.replace("20%", "-20%")):
            self.assertIsNone(infer(invalid, ("600", "500")))
        self.assertIsNone(infer(q, ("$600", "500")))
        self.assertIsNone(infer(q, ("600%", "500%")))
        self.assertIsNone(infer(q, ("600", "6" * 999)))


if __name__ == "__main__":
    unittest.main()
