# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.functional_classes_r6 import find_functional_classes_r6 as solve


class FunctionalTests(unittest.TestCase):
    ask = ("Choose reagents for the equations:\n"
           "propanenitrile + X (H2O) -> propanoic acid\n"
           "pentanenitrile + Z (H2O) -> pentanoic acid")
    pairs = ("X=HCl, Z=HCOOH","Z=HBr; X=HCl", "X=HCOOH, Z=CH3COOH")

    def test_two_hydrolyses(self):
        self.assertEqual(solve(self.ask,self.pairs)[0][0],1)
        self.assertEqual(solve(self.ask,self.pairs[1:])[0][0],0)
        self.assertFalse(solve(self.ask,self.pairs+("Z=HCl, X=HBr",)))

    def test_scope(self):
        self.assertFalse(solve(self.ask.replace("pentanoic","hexanoic"),self.pairs))
        self.assertFalse(solve(self.ask.replace("X (","Z ("),self.pairs))
        self.assertFalse(solve(self.ask.replace("Choose","Avoid"),self.pairs))
        self.assertFalse(solve(self.ask,self.pairs+("Z=unknown, X=HCl",)))
