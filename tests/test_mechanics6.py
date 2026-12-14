# SPDX-License-Identifier: Apache-2.0
import math
import unittest

from nanodora.mechanics6 import _airy_zeros, find_mechanics6


class Mechanics6Test(unittest.TestCase):
    def test_circular_aperture_can_move_between_higher_zero_orders(self):
        q = ("For a circular aperture of diameter D, a beam of wavelength w forms a Fraunhofer pattern. "
             "What is the small-angle width between the second and third minima?")
        choices = (r"\frac{0.75 w}{D}", "1.22 w / D", "1.007 w/D", "0.507 w / D")
        row = find_mechanics6(q, choices)[0]
        j2, j3 = _airy_zeros(3)[1:]
        self.assertEqual(row[0], 2)
        self.assertAlmostEqual(row[2], (j3 - j2) / math.pi, places=10)
        self.assertEqual(find_mechanics6(q.replace("circular aperture", "square aperture"), choices), ())
        self.assertEqual(find_mechanics6(q, (*choices, choices[2])), ())

    def test_circular_aperture_uses_diameter_for_opposite_first_rings(self):
        q = ("A circular aperture with radius r has a Fraunhofer pattern for wavelength w. "
             "In the small-angle approximation, what is the separation of the first minima on opposite sides?")
        self.assertEqual(find_mechanics6(q, ("1.220 w/r", "0.610 w/r", "0.507 w/r"))[0][0], 0)

    def test_at_least_constraint_uses_coarsest_adequate_scale(self):
        q = ("A test particle has a proper lifetime of 10 ps. Its total energy is 5 GeV and its rest mass is 3 GeV/c^2. "
             "Find the coarsest spatial resolution to observe at least 50% of the decays.")
        choices = ("1 mm", "3 mm", "2.6 mm", "4 mm")
        self.assertEqual(find_mechanics6(q, choices)[0][0], 2)
        self.assertEqual(find_mechanics6(q.replace("50%", "70%"), choices)[0][0], 0)
        self.assertEqual(find_mechanics6(q.replace("total energy", "kinetic energy"), choices), ())

    def test_beam_energy_distinguishes_kinetic_and_total(self):
        q = "In the ion beam, what is the total energy of the particle when its speed is 0.60c? Its rest energy is 5 GeV."
        choices = ("6.250 GeV", "1.250 GeV", "8.333 GeV", "5.000 GeV")
        self.assertEqual(find_mechanics6(q, choices)[0][0], 0)
        self.assertEqual(find_mechanics6(q.replace("total energy", "kinetic energy"), choices)[0][0], 1)
        self.assertEqual(find_mechanics6(q.replace("total energy", "energy per nucleon"), choices), ())

    def test_finite_velocity_precision_can_enclose_unique_energy(self):
        q = "What is the energy of a test particle in an accelerator if its speed is 0.75c and its rest energy is 8 GeV?"
        choices = ("11.5 GeV", "12.15 GeV", "12.5 GeV", "5 GeV")
        self.assertEqual(find_mechanics6(q, choices)[0][0], 1)
        self.assertEqual(find_mechanics6(q.replace("is 0.75c", "is exactly 0.75c"), choices), ())
        self.assertEqual(find_mechanics6(q, (*choices, "12.12 GeV")), ())

    def test_pair_threshold_moves_as_parent_mass_changes(self):
        q = "A neutral scalar has diagonal Yukawa couplings. Its scalar mass is 1 GeV. Which decays are kinematically allowed at tree level?"
        choices = (r"u\bar{u}, e^+e^-,\mu^+\mu^-,\tau^+\tau^-", r"u\bar{u},e^+e^-,\mu^+\mu^-", r"\tau^+\tau^-", r"e^+e^-,\mu^+\mu^-")
        self.assertEqual(find_mechanics6(q, choices)[0][0], 1)
        self.assertEqual(find_mechanics6(q.replace("1 GeV", "4 GeV"), choices)[0][0], 0)
        self.assertEqual(find_mechanics6(q.replace("diagonal", "off-diagonal"), choices), ())

    def test_flat_direction_supertrace_checks_dimensions_and_multiplicities(self):
        q = ("The Standard Model is extended by an inert scalar doublet, a singlet scalar and Majorana singlets. "
             "The squared flat-direction VEV is = (p^2+z^2). Find the one-loop mass of the dilaton.")
        form = (r"M_{dilaton}^{2}=\frac{1}{8\pi^{2}(z^{2}+p^{2})}"
                r"(M_{h_1}^{4}+3 M_{Z}^{4}+6 M_{W}^{4}-12 M_{t}^{4}+2 M_{S^+}^{4}"
                r"+M_{S^0}^{4}+M_A^{4}-2\sum M_{N_i}^{4})").replace("M_A", "M_{A}")
        choices = (form.replace("+M_{A}^{4}", ""), form.replace("-12", "+12"),
                   form.replace("+6", "+4"), form)
        self.assertEqual(find_mechanics6(q, choices)[0][0], 3)
        self.assertEqual(find_mechanics6(q.replace("p^2+z^2", "x^2+z^2"), choices), ())


if __name__ == "__main__":
    unittest.main()
