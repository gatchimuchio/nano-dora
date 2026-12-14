# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora.symmetry_r6 import find_symmetry_r6


class PointGroupTest(unittest.TestCase):
    question = ("4-chlorobenzaldehyde reacts with propanone and KOH, giving compound L. "
                "Identify the point group of compound L?")

    def test_frame_and_permutations(self):
        for choices in permutations(("Cₛ", "C₄ᵥ", "D₂", "Cᵢ")):
            row, = find_symmetry_r6(self.question, choices)
            self.assertEqual(choices[row[0]], "Cₛ")
            self.assertEqual(row[2], "cs")
            self.assertIn("conditional planar", " ".join(row[4]))

    def test_distinct_and_equivalent_arms(self):
        ask = "Determine the point group of a planar ketone with two distinct arms."
        choices = ("C_2", "C_{2v}", "C1", "Cs")
        self.assertEqual(find_symmetry_r6(ask, choices)[0][2], "cs")
        other = ask.replace("distinct", "symmetry-equivalent")
        self.assertEqual(find_symmetry_r6(other, choices)[0][2], "c2v")
        self.assertFalse(find_symmetry_r6(other, ("C2", "Cs")))

    def test_ambiguity_and_unparsed_options(self):
        for competitor in ("C2v", "C1", "C2", "C1h", "unrecognized"):
            self.assertFalse(find_symmetry_r6(self.question, ("Cs", competitor)))
        self.assertFalse(find_symmetry_r6(self.question, ("Ci", "D3d")))

    def test_linked_intermediate_and_target(self):
        q = ("Methylbenzene reacts with HNO3/H2SO4 to give compound A. "
             "A reacts with manganese dioxide and sulphuric acid to give B. "
             "Compound B reacts with KOH and propanone to give compound F. "
             "Find the symmetry group of F.")
        choices = ("C4h", "C1h", "S6")
        self.assertTrue(find_symmetry_r6(q, choices))
        for lost in (q.replace("B reacts", "A reacts"), q.replace("of F", "of B"),
                     q.replace("propanone", "propane"), q.replace("Find", "Do not find")):
            self.assertFalse(find_symmetry_r6(lost, choices))

    def test_abstract_equivalence_is_not_exact_symmetry(self):
        from nanodora.symmetry_r6 import _paired_frame
        self.assertFalse(_paired_frame(("c2v","c2h","c3"), ()))
        self.assertFalse(_paired_frame(("d2h","cs","c4"), ()))
        for options in permutations(("c2h","cs","d2h")):
            p, = _paired_frame(options, ())
            self.assertEqual(options[p[0]],"c2h")
            self.assertIn("NOT a molecular", " ".join(p[-1]))
