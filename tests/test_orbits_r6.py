# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.orbits_r6 import _orbit_sizes, find_orbits_r6

HISTORY = ("7-tert-butoxynorbornadiene and two equivalents of "
           "1,2-bis(dibromomethyl)benzene with NaI yield product W. "
           "W undergoes deprotection, forming X. X is oxidized, giving Y. "
           "Y undergoes thermal decarbonylation, yielding Z. ")


class OrbitTest(unittest.TestCase):
    def test_orbit_partition(self):
        for rings in range(1, 11):
            self.assertEqual(sum(_orbit_sizes(rings)), 2*rings + 4)
        self.assertEqual(_orbit_sizes(1), (6,))
        self.assertEqual(_orbit_sizes(2), (4, 4))
        self.assertEqual(_orbit_sizes(3), (2, 4, 4))
        self.assertEqual(_orbit_sizes(6), (4, 4, 4, 4))

    def test_explicit_and_ambiguous(self):
        question = "Count distinct proton environments in anthracene."
        choices = ("2", "3", "9")
        self.assertEqual(find_orbits_r6(question, choices)[0][2], 3)
        self.assertFalse(find_orbits_r6(question, choices + ("3",)))
        self.assertFalse(find_orbits_r6(question.replace("anthracene", "phenanthrene"), choices))
        self.assertFalse(find_orbits_r6(question.replace("distinct", "all"), choices))

    def test_fragment_model_and_stage_binding(self):
        question = HISTORY + "Count inequivalent protons of Z."
        choices = ("5", "4", "3")
        for order in (choices, choices[1:] + choices[:1]):
            (proof,) = find_orbits_r6(question, order)
            self.assertEqual(int(order[proof[0]]), len(_orbit_sizes(5)))
            self.assertIn("conditional", proof[4][0])
        for invalid in ("of Y.", "of W."):
            self.assertFalse(find_orbits_r6(question.replace("of Z.", invalid), choices))
        self.assertFalse(find_orbits_r6(question.replace("X is", "W is"), choices))
        self.assertFalse(find_orbits_r6(question.replace("two equivalents", "one equivalent"), choices))
