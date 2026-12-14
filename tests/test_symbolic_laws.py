# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.symbolic_laws import find_symbolic_laws


class SymbolicLawsTest(unittest.TestCase):
    pauli = (r"The Hamiltonian H = \epsilon (\hat{n}\cdot \vec{\sigma}), where n is a unit vector "
             r"and sigma is the vector of Pauli matrices. Find the eigenvalues of H.")
    pauli_choices = ("0 and epsilon", "-epsilon and +epsilon", "±2 epsilon", "epsilon")
    reciprocity = ("X is positive. The probability density of X is proportional to x^2. "
                   "Y = 1/X. What is the density of Y proportional to?")
    reciprocal_choices = ("y^2", "1/y^2", "1/y^4", "y^4")

    def test_pauli_bound_named_direction_and_symmetric_pair(self):
        result, = find_symbolic_laws(self.pauli, self.pauli_choices)
        self.assertEqual(result[:3], (1, "pauli_direction_spectrum", "spectrum(h)={-epsilon,+epsilon}"))
        self.assertIn("n is a real unit vector", result[3])
        other = self.pauli.replace("n is a unit vector", "n = (3/5, 0, 4/5)")
        result, = find_symbolic_laws(other, self.pauli_choices[::-1])
        self.assertEqual(result[0], 2)

    def test_pauli_rejects_different_target_and_unproven_spectrum(self):
        for question in (
            self.pauli.replace("eigenvalues of H", "eigenvalues of Q"),
            self.pauli.replace("n is a unit vector", "m is a unit vector"),
            self.pauli.replace("n is a unit vector", "n = (2, 0, 1)"),
            self.pauli.replace("n is a unit vector", "n is a unit vector, n = (2, 0, 1)"),
            self.pauli.replace("n is a unit vector", "n is a complex unit vector"),
            self.pauli.replace(r"\vec{\sigma})", r"\vec{\sigma}) + b I"),
            self.pauli.replace("sigma is the vector of Pauli matrices", "sigma is a different matrix"),
        ):
            with self.subTest(question=question):
                self.assertEqual(find_symbolic_laws(question, self.pauli_choices), ())

    def test_pauli_rejects_duplicate_and_partial_answer_expressions(self):
        self.assertEqual(find_symbolic_laws(self.pauli, ("±ε", "-epsilon and +epsilon", "0")), ())
        self.assertEqual(find_symbolic_laws(self.pauli, ("approximately ±ε", "ε, ε", "±2 ε", "±ε when B=0")), ())

    def test_density_jacobian_power_varies_with_source(self):
        point, = find_symbolic_laws(self.reciprocity, self.reciprocal_choices)
        self.assertEqual(point[:3], (2, "reciprocal_density_jacobian", "f_y(y)∝y^-4"))
        other = self.reciprocity.replace("x^2", "x⁻⁵").replace("1/X", "X^{-1}")
        point, = find_symbolic_laws(other, ("y^6", "y^3", "y^-4", "y^5"))
        self.assertEqual(point[:3], (1, "reciprocal_density_jacobian", "f_y(y)∝y^3"))
        uniform = ("A is uniformly distributed on a bounded positive interval. B = 1/A. "
                   "Determine the density scaling of B.")
        point, = find_symbolic_laws(uniform, ("b", r"\frac{1}{b^{2}}", "b^2", "1/b"))
        self.assertEqual(point[:3], (1, "reciprocal_density_jacobian", "f_b(b)∝b^-2"))

    def test_density_rejects_unbound_targets_and_multiple_expressions(self):
        self.assertEqual(find_symbolic_laws(self.reciprocity, ("y^-4", "1 / y^4", "y")), ())
        self.assertEqual(find_symbolic_laws(self.reciprocity, ("y^-4", "3*y^-4", "y")), ())
        self.assertEqual(find_symbolic_laws(self.reciprocity, ("1/y^4 approximately", "y^-2", "y^3")), ())
        for question in (
            self.reciprocity.replace("density of Y", "density of Z"),
            self.reciprocity.replace("1/X", "1/W"),
            self.reciprocity.replace("X is positive. ", ""),
            self.reciprocity.replace("X is positive. ", "X is positive. X is negative. "),
            self.reciprocity.replace("1/X.", "1/X + 3."),
            self.reciprocity.replace("density of X", "density of W"),
        ):
            self.assertEqual(find_symbolic_laws(question, self.reciprocal_choices), ())
