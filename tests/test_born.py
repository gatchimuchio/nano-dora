# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora import 判断
from nanodora.born import find_born
from nanodora.scientific import verified_calculation


class BornTest(unittest.TestCase):
    state = "The state is a column matrix having elements (1, 2, 3)."
    op_p = "Operator P has first row as (1,0,0), second row as (0,2,0), third row as (0,0,3)."
    op_q = "Operator Q has first row as (4,0,0), second row as (0,5,0), third row as (0,0,6)."
    single = "What is the probability of a measurement getting 2 for P?"
    joint = "For measurement of P then Q, what is the probability of getting 2 for P and 5 for Q?"
    choices = ("1/4", "2/7", "1", "0.03")

    def test_public_verifiable_probability(self):
        q = " ".join((self.state, self.op_p, self.single))
        proof = verified_calculation(q, self.choices)
        self.assertEqual(proof.value_kind, "probability")
        self.assertAlmostEqual(proof.value, 2/7)
        with_module = 判断({"問い": q, "候補": list(self.choices)}, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(with_module["採用"]["本文"], "2/7")

    def test_joint_and_scope(self):
        q = " ".join((self.state, self.op_p, self.op_q, self.joint))
        self.assertEqual(find_born(q, self.choices)[1], "sequential_projective_measurement_3x3")
        self.assertIsNone(find_born(q.replace("P then Q", "Q then P"), self.choices))
        self.assertIsNone(find_born(q.replace("P then Q", "both operators"), self.choices))

    def test_duplicate_nonhermitian_and_wrong_form_do_not_support(self):
        q = " ".join((self.state, self.op_p, self.single))
        self.assertIsNone(find_born(q, ("0.286", "2/7", "0.75", "0.03")))
        self.assertIsNone(find_born(q, ("2/7 wrong quantity", "0.06", "0.3", "0.03")))
        self.assertIsNone(find_born(q.replace("(0,2,0)", "(1,2,0)"), self.choices))
