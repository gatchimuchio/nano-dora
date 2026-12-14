# SPDX-License-Identifier: Apache-2.0

import unittest

from nanodora.residual_b_r3 import find_residual_b_r3


def _question(formula="C3H6", endpoint="is hydrolyzed and forms compound S"):
    return (
        f"Bromination of compound L ({formula}) yields M. "
        "M reacts with ethanolic potassium hydroxide, producing an alkyne and forms N. "
        "Heating N in a hot iron tube yields O. Nitration of O produces P. "
        "Iron filings and hydrochloric acid reduce P to give Q. "
        f"Nitrous acid reacts with Q and forms R. Finally R {endpoint}. "
        "Identify the false claim for this textbook sequence."
    )


_CHOICES = (
    "S produces a yellow colour on adding iron(III) chloride.",
    "O has 2 singlets in the proton NMR spectrum.",
    "N is a combustible gas.",
    "Q can be used in the synthesis of azo dyes.",
)


class TestResidualBR3(unittest.TestCase):
    def test_empirical_assay_and_order_invariance(self):
        (answer,) = find_residual_b_r3(_question(), _CHOICES)
        self.assertEqual(answer[:3], (0, "textbook_alkyne_arene_claim_consistency", "phenol_assay"))
        (permuted,) = find_residual_b_r3(_question(), _CHOICES[1:] + _CHOICES[:1])
        self.assertEqual((permuted[0], permuted[1:]), (3, answer[1:]))
        self.assertTrue(any("2 distinct" in line for line in answer[-1]))

    def test_same_symmetry_law_detects_false_nmr_in_ethylene_model(self):
        choices = ("S shows a violet color after adding FeCl3 solution.", *_CHOICES[1:])
        (answer,) = find_residual_b_r3(_question("C2H4"), choices)
        self.assertEqual((answer[0], answer[2]), (1, "trimer_nmr"))
        self.assertTrue(any("1 distinct" in line for line in answer[-1]))

    def test_nonunique_claims_and_cold_alkaline_step_abstain(self):
        self.assertEqual(find_residual_b_r3(_question("C2H4"), _CHOICES), ())
        self.assertEqual(find_residual_b_r3(_question(endpoint="is treated with cold sodium hydroxide to form S"),
                                           _CHOICES), ())

    def test_stage_link_and_negative_question_required(self):
        self.assertEqual(find_residual_b_r3(_question().replace("reacts with Q", "reacts with P"), _CHOICES), ())
        self.assertEqual(find_residual_b_r3(_question().replace("false claim", "correct claim"), _CHOICES), ())


if __name__ == "__main__":
    unittest.main()
