# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.isotope_readout_r3 import _nominal_extrema, find_isotope_readout_r3

Q=("A common organic chemistry reductant contains a heavier isotope. The same number of protons and neutrons "
   "is observed in the isotopic gas, and the hydrate’s melting point is 276.97 K. An oxo-carboxylic acid "
   "product contains 2 oxygen atoms. Find the sum of atomic masses of the lightest and heaviest elements.")

class IsotopeReadoutTests(unittest.TestCase):
    def test_extrema_use_multiplicity_only_of_extreme_elements(self):
        self.assertEqual(_nominal_extrema({1:(2,2,2,2),11:(23,),13:(27,)}),35)
        self.assertEqual(_nominal_extrema({1:(1,2,2),6:(12,12,12),8:(16,16)}),37)

    def test_scoped_theory_and_permutation(self):
        p,=find_isotope_readout_r3(Q,("33 u","35 u","31 u"))
        self.assertEqual(p[:4],(1,"nominal_extrema_deuterated_carbonyl_reductant_model",35.0,"u"))
        self.assertEqual(find_isotope_readout_r3(Q,("35 u","33 u","31 u"))[0][0],0)

    def test_needed_constraints_and_safety_scope(self):
        for q in (Q.replace("276.97","273.15"), Q.replace("2 oxygen","3 oxygen"), Q+" Weapon design."):
            self.assertFalse(find_isotope_readout_r3(q,("35","31")))
        self.assertFalse(find_isotope_readout_r3(Q,("35","35 u")))
