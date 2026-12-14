# SPDX-License-Identifier: Apache-2.0

import unittest

from nanodora.dimensional_laws import find_dimensional_laws


class DimensionalLawsTest(unittest.TestCase):
    def test_solves_coefficient_on_either_side(self):
        q = "Given F has dimensions of force and x has dimensions of length; use F = k*x. What are the dimensions of k?"
        choices = ("M T^-2", "M L T^-2", "L T^-2", "1")
        approved = find_dimensional_laws(q, choices)[0]
        self.assertEqual(approved[:4], (0, "explicit_coefficient_dimensions", "M^1 T^-2", None))
        self.assertIn("solved=k", approved[4])
        reverse = find_dimensional_laws(q.replace("F = k*x", "F/k = x"), choices[::-1])[0]
        self.assertEqual(reverse[0],3)
        self.assertEqual(reverse[2], approved[2])

    def test_chained_known_premises_and_square_root(self):
        q = "A has units of m^2; v has units of m/s; sqrt(A) = a * v. Find the dimensions of a?"
        self.assertEqual(find_dimensional_laws(q, ("T", "T^-1", "M", "L"))[0][:3],
                         (0, "explicit_coefficient_dimensions", "T^1"))
        self.assertEqual(find_dimensional_laws(q.replace("sqrt(A)", "A^(1/2)"), ("T", "T^-1", "M", "L"))[0][0], 0)

    def test_ordinary_length_not_liter_in_base_dimensions(self):
        q = "x has dimensions of L; x = a. Determine the dimensions of a."
        self.assertEqual(find_dimensional_laws(q, ("L", "L^3", "M", "T"))[0][0], 0)
        self.assertFalse(find_dimensional_laws(q, ("L", "m", "T", "1")))
        q = "F has units of N; B has units of L; F = a*B. Determine the units of a."
        self.assertEqual(find_dimensional_laws(q, ("N/m", "N/L", "N", "J"))[0][0], 1)

    def test_natural_units_mass_exponents_are_not_mixed_with_si(self):
        q = "Assume natural units; x has mass dimension -1; y has a mass dimension of 2; y = b*x^3. What is the mass dimension of b?"
        self.assertEqual(find_dimensional_laws(q, ("4", "5", "1", "1/2"))[0][:3],
                         (1, "explicit_coefficient_dimensions", "5"))
        self.assertFalse(find_dimensional_laws(q.replace("x has mass dimension -1", "x has units m"), ("4", "5", "1", "1/2")))

    def test_which_equation_requires_full_dimensional_classification(self):
        q = ("Given E is energy, m is mass, and v is velocity. "
             "Which of the following equations is dimensionally consistent?")
        candidates = ("E=m+v^2", "E=m*v^2", "E=m/v^2", "E=v^2")
        self.assertEqual(find_dimensional_laws(q, candidates)[0][0], 1)
        self.assertFalse(find_dimensional_laws(q, (*candidates, "E=x()")))
        self.assertFalse(find_dimensional_laws(q, (*candidates, "E=0")))
        self.assertFalse(find_dimensional_laws(q, (*candidates, "E=(1/2)*m*v^2")))

    def test_refuses_conflicting_premises_undeclared_symbol_and_duplicate_units(self):
        q = "F has dimensions of force; x has dimensions of length; F = k*x. What are the dimensions of k?"
        candidates = ("M T^-2", "M L T^-2", "L T^-2", "1")
        self.assertFalse(find_dimensional_laws(q.replace("F = k*x", "F = k*x; k = F"),candidates))
        self.assertFalse(find_dimensional_laws(q.replace("k*x", "k*x*y"),candidates))
        self.assertFalse(find_dimensional_laws(q.replace("k*x", "k*x + x"),candidates))
        self.assertFalse(find_dimensional_laws(q.replace("k*x", "k*x + x*x*x"),candidates))
        self.assertFalse(find_dimensional_laws(q, (*candidates,"N/m")))
