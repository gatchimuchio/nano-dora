# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.physics_fill_r5 import find_physics_fill_r5


class PhysicsFillTests(unittest.TestCase):
    def test_pauli_axes_transfer(self):
        q = ("A spin-1/2 system has its x-component represented by matrix Jx, a 2×2 matrix. "
             "The first row of its matrix is [0, 1]; the second row is [1, 0]. "
             "Which statement about its eigenvectors is true?")
        choices = (
            "An eigenstate of Jx can also be an eigenstate of J^2, but not of Jy.",
            "An eigenstate of Jx can also be an eigenstate of Jy, but not of J^2.",
            "An eigenstate of Jx can also be an eigenstate of J^2, but not of Jx.",
        )
        a, = find_physics_fill_r5(q, choices)
        self.assertEqual(a[:2], (0, "spin_half_total_square_but_not_perpendicular_component"))
        b, = find_physics_fill_r5(q, choices[::-1])
        self.assertEqual(b, (2, *a[1:]))
        self.assertFalse(find_physics_fill_r5(q.replace("[1, 0]", "[0, 1]"), choices))
        self.assertFalse(find_physics_fill_r5(q.replace("is true", "is false"), choices))

    def test_lyalpha_default_and_explicit_blue_edge(self):
        q = ("Neutral hydrogen absorbs Lyman-alpha at 121.6 nm. What is the minimum redshift "
             "for an ordinary ground-based optical telescope?")
        choices = ("2.5", "1.9", "2.1", "1.5")
        a, = find_physics_fill_r5(q, choices)
        self.assertEqual(a[:2], (1, "ground_optical_lyalpha_redshift_limit"))
        self.assertAlmostEqual(a[2], 3500 / 1216 - 1)
        self.assertTrue(any("not a universal" in s for s in a[-1]))
        b, = find_physics_fill_r5(q + " Its shortest detectable wavelength is 300 nm.", choices)
        self.assertEqual(b[0], 3)
        self.assertAlmostEqual(b[2], 3000 / 1216 - 1)

    def test_optical_inputs_reject_ambiguous_unsupported_conditions(self):
        q = ("Neutral hydrogen absorbs Lyman-alpha at 121.6 nm. What is the lower limit on "
             "redshift for this ground-based optical spectrograph?")
        cs = ("1.9", "2.0", "2.5")
        self.assertFalse(find_physics_fill_r5(q.replace("optical", "infrared"), cs))
        self.assertFalse(find_physics_fill_r5(q + " Its blue edge is listed but unknown.", cs))
        self.assertFalse(find_physics_fill_r5(q + " Its blue edge is 350 nm; wavelength cutoff is 5000 Å.", cs))
        self.assertFalse(find_physics_fill_r5(q, ("1.85", "1.9", "2.5")))
