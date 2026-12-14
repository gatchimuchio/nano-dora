# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora.pointgroup_r6 import find_pointgroup_r6


class PerimeterTest(unittest.TestCase):
    side = "3,4,7,8,11,12-hexafluorotriphenylene"
    central = "2,3,6,7,10,11-hexafluorotriphenylene"
    cage = "1-azabicyclo[2.2.2]octane"
    ester = "triethyl borate"

    def test_orbits(self):
        for target, winner in (("C₃ₕ", self.side), ("D3h", self.central), ("C_{3v}", self.cage)):
            ask = f"Which compound belongs to the point group {target}?"
            for options in permutations((self.side, self.central, self.cage, self.ester)):
                proof, = find_pointgroup_r6(ask, options)
                self.assertEqual(options[proof[0]], winner)
                self.assertIn("flexible", proof[-1][-1])

    def test_fusion_edges(self):
        ask = "Which molecule exhibits D3h symmetry?"
        fused = "triphenyleno[2,3-c:6,7-c′:10,11-c″]trifuran-1,3,6,8,11,13-hexaone"
        result, = find_pointgroup_r6(ask, (self.side, fused))
        self.assertEqual(result[2], "d3h")
        self.assertIn("mirrors=3", result[4][2])
        for malformed in (fused.replace("2,3", "1,3"), fused.replace("11,13", "10,13"),
                          fused.replace("10,11", "9,10"), fused.replace("c′", "c")):
            self.assertFalse(find_pointgroup_r6(ask, (self.side, malformed)))

    def test_conflicts(self):
        ask = "Which molecule exhibits C3h symmetry?"
        options = (self.side, self.central)
        self.assertTrue(find_pointgroup_r6(ask + "\n" + "\n".join(options[::-1]), options))
        self.assertFalse(find_pointgroup_r6(ask + "\n" + self.cage, options))
        for extra in ("unknown compound", "1,5,9-trichlorotriphenylene", self.side):
            self.assertFalse(find_pointgroup_r6(ask, (*options, extra)))
        self.assertFalse(find_pointgroup_r6(ask, (self.ester, self.cage)))
