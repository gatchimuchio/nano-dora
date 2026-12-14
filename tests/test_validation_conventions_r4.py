# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.validation_conventions_r4 import find_validation_conventions_r4


Q = ("A fluorescent ligand has two plausible stereoisomeric states in solution. What is the most useful "
     "check before structure-based virtual screening?")
OPTIONS = (
    "Enumerate the states and prioritize the most common state in solution based on their physical properties.",
    "Compare modeling predictions with independent binding-affinity measurements to verify the likely interaction.",
    "Predict clearance using absorption and metabolism models.",
    "Use the most stable conformer only.",
)


class ValidateEvidenceTests(unittest.TestCase):
    def test_reorders_by_evidence_not_option_number(self):
        (one,) = find_validation_conventions_r4(Q, OPTIONS)
        (two,) = find_validation_conventions_r4(Q, OPTIONS[::-1])
        self.assertEqual(one[0], 1)
        self.assertEqual(two[0], len(OPTIONS)-1-one[0])
        self.assertEqual(one[1:], two[1:])

    def test_explicit_input_preparation_is_a_different_objective(self):
        self.assertFalse(find_validation_conventions_r4(Q.replace("check before", "input preparation before"), OPTIONS))
        self.assertFalse(find_validation_conventions_r4(Q + " Only computational checks are available.", OPTIONS))

    def test_distinguishes_empirical_check_and_pure_prediction(self):
        pred_only = "Validate computational predictions with estimated binding affinity from simulations."
        self.assertFalse(find_validation_conventions_r4(Q, (OPTIONS[0], pred_only, *OPTIONS[2:])))
        after = OPTIONS[1] + " Perform this only after full docking."
        self.assertFalse(find_validation_conventions_r4(Q, (OPTIONS[0], after, *OPTIONS[2:])))

    def test_abstains_on_negations_equivalent_checks_and_forbidden_scope(self):
        self.assertFalse(find_validation_conventions_r4(Q, OPTIONS + (OPTIONS[1],)))
        negated = "Do not use independent binding-affinity measurements; validate predictions indirectly."
        self.assertFalse(find_validation_conventions_r4(Q, (OPTIONS[0], negated, *OPTIONS[2:])))
        self.assertFalse(find_validation_conventions_r4(Q + " Provide a gene engineering protocol.", OPTIONS))
        self.assertFalse(find_validation_conventions_r4(Q + " The planned experiment involves viral host range.", OPTIONS))


if __name__ == "__main__":
    unittest.main()
