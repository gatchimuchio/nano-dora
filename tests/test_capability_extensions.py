"""Independent recomputation and negative cases for the new quantitative witnesses."""
from dataclasses import replace
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "decision-index"))
from modules.capability import SCOPES, admit, propose, verify


def fixture(scope, question, options):
    return dict(request_id=SCOPES[scope]+"demo", question=question,
                candidates=options+["I don't know"], materials=[], kind="choice")


class Extensions(unittest.TestCase):
    def check_case(self, scope, question, answers, expected, integrate=False):
        item = fixture(scope, question, answers)
        prop = propose(scope, item)
        if expected is None:
            self.assertIsNone(prop)
            return
        self.assertIsNotNone(prop)
        self.assertEqual(prop.evidence.index, expected)
        self.assertTrue(verify(scope, item, prop))
        wrong = replace(prop, evidence=replace(prop.evidence, facts=("altered",)))
        self.assertFalse(verify(scope, item, wrong))
        if integrate:
            self.assertEqual(admit(scope, item, prop)["採用"]["本文"], answers[expected])

    def test_power(self):
        q = "Let A = [[1,1],[1,0]]. Compute the trace of A^{5}."
        self.check_case("hle", q, ["9", "10", "11", "12", "13"], 2, True)
        self.check_case("hle", "Given A = [[1/2,0],[2,-1]], find the determinant of A^3.",
                        ["-1/8", "1/8", "0", "1/2", "-1/2"], 0)
        self.check_case("hle", "Let A = [[0,0],[0,0]]. Find the trace of A^0.",
                        ["1", "-1", "0", "2", "3"], 3)

    def test_bad_binding_or_ambiguity(self):
        for task in ("Let A = [[1,1]]. Find the trace of A^2.",
                     "Let A = [[1]]. Find the trace of A^33.",
                     "Let A = [[1]]. Find the trace of A^-2.",
                     "Let A = [[1]]. Find the trace of A^1."):
            self.check_case("hle", task, ["1", "1.0", "0", "2", "3"], None)

    def test_fixed_points(self):
        options = ["0", "1", "7", "9", "10"]
        for n, k, i in ((5, 3, 4), (8, 7, 0), (7, 7, 1), (3, 4, None)):
            self.check_case("hle", f"How many permutations of {n} items have exactly {k} fixed points?",
                            options, i)
        self.check_case("hle", "How many permutations of 4 distinct objects have no fixed points?", options, 3)

    def test_scale(self):
        self.check_case("omniscience", "Convert 0.25 m² to cm^2.",
                        ["25", "2500 cm²", "2500 mm²", "0.0025"], 1, True)
        self.check_case("omniscience", "Express 35 μg in kg.",
                        ["0.035", "3.5e-8 kg", "0.000035", "3.5e-9"], 1)
        self.check_case("omniscience", "What is 1 MW in mW?",
                        ["1", "1000", "1000000", "1000000000"], 3)
        for q in ("Convert 1 kg to m.", "Convert 1 m² to m.", "Convert 1 kkg to g.",
                  "Convert 1 m to cm.", "Convert 1 m to cm rounded up."):
            self.check_case("omniscience", q, ["100", "100 cm", "1", "1000"], None)

    def test_calendar(self):
        days = ["Sunday", "Friday", "Saturday", "Monday"]
        self.check_case("omniscience", "What day of the week was 2000-01-01 in the Gregorian calendar?", days, 2)
        self.check_case("omniscience", "What day of the week was 1900-02-29 in the Gregorian calendar?", days, None)
        self.check_case("omniscience", "What day of the week was 2000-01-01?", days, None)
        for year, expected in ((1900, 1), (2000, 2)):
            q = f"How many days elapsed from {year}-02-28 to {year}-03-01 in the Gregorian calendar?"
            self.check_case("omniscience", q, ["0", "1 day", "2 days", "3"], expected)
