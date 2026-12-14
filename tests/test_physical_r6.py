# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import math
import unittest

from nanodora.physical_r6 import find_physical_r6


class PhysicalReadoutTests(unittest.TestCase):
    def check_selection(self, question, choices, text):
        first, = find_physical_r6(question, choices)
        self.assertEqual(choices[first[0]], text)
        for candidate_order in permutations(choices):
            result, = find_physical_r6(question, candidate_order)
            self.assertEqual(candidate_order[result[0]], text)
            self.assertEqual(result[1:], first[1:])
        return first

    def test_multiplicity_units_and_speed(self):
        q = (r"Annihilation at rest: p + \bar p -> X^+ + X^-. "
             r"m_X c² = 0.2 GeV. Find the speed of X.")
        options = ("0.77c", "0.92c", "0.98c")
        self.check_selection(q, options, "0.98c")
        six = q.replace("X^+ + X^-", "3X^+ + 3X^-")
        row = self.check_selection(six, options, "0.77c")
        self.assertAlmostEqual(row[2], math.sqrt(1-(600/938.27208943)**2))
        self.assertIn("conditional", row[-1][-1])
        self.assertFalse(find_physical_r6(six.replace("3X^-", "2X^-"), options))
        self.assertFalse(find_physical_r6(six.replace("0.2", "0.5"), options))
        self.assertFalse(find_physical_r6(six.replace("speed", "maximum speed"), options))
        self.assertFalse(find_physical_r6(six, ("0.77c", "0.770c")))

    def test_angular_normalization_requires_correct_frequency_power(self):
        q = ("Oscillating axial electric quadrupole in the far field. Which fraction of maximum "
             "power per solid angle at θ = 45° and which wavelength dependence?")
        options = ("1/2, λ^-4", "1, λ^-4", "1, λ^-6")
        self.check_selection(q, options, "1, λ^-6")
        dipole = q.replace("quadrupole", "dipole")
        self.check_selection(dipole, options, "1/2, λ^-4")
        self.assertFalse(find_physical_r6(q.replace("45°", "45 rad"), options))
        self.assertFalse(find_physical_r6(q.replace("45°", "90°"), options))
        self.assertFalse(find_physical_r6(q.replace("quadrupole", "multipole"), options))

    def test_shell_scaling_pair_count_and_constraints(self):
        q = ("5 identical charges each of charge 1e. 4 of the particles are constrained to remain "
             "at 50 cm from point O. The remaining particle is fixed at O. "
             "Find the minimum energy in joules.")
        options = ("3.541e-27 J", "7.082e-27 J", "1.4164 × 10^-26 J")
        row = self.check_selection(q, options, options[0])
        expected = 2.30707755e-28 * (4 + 6 / math.sqrt(8/3)) / .5
        self.assertTrue(math.isclose(row[2], expected, rel_tol=1e-7))
        self.check_selection(q.replace("50 cm", "25 cm"), options, options[1])
        self.check_selection(q.replace("1e", "-2e"), options, options[2])
        self.assertFalse(find_physical_r6(q.replace("5 identical", "7 identical"), options))
        self.assertFalse(find_physical_r6(q.replace("at O", "at X"), options))
        self.assertFalse(find_physical_r6(q.replace("50 cm", "0 cm"), options))


if __name__ == "__main__":
    unittest.main()
