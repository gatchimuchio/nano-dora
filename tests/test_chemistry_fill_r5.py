# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.chemistry_fill_r5 import find_chemistry_fill_r5


_LACTONE = """Choose the two starting materials for the reactions.
C + BH3·THF + H+ -> (R)-4-methyloxan-2-one
D + LiBH4 + H+ -> (S)-4-methyloxan-2-one"""
_CHOICES_L = (
    "C = (S)-3-methyl-5-methoxy-5-oxopentanoic acid, D = (R)-3-methyl-5-methoxy-5-oxopentanoic acid",
    "C = (R)-3-methyl-5-methoxy-5-oxopentanoic acid, D = (S)-3-methyl-5-methoxy-5-oxopentanoic acid",
    "C = (R)-3-methyl-5-methoxy-5-oxopentanoic acid, D = (R)-3-methyl-5-methoxy-5-oxopentanoic acid",
)
_CONNECTIVITY = """Identify compound Z from these observations.
Compound X, compared against an unknown phosphorus ylide derivative, forms 2,3-dimethyl-1-(butan-2-ylidene)cyclobutane.
The IR spectrum of compound X exhibits a peak at around 1780 cm⁻¹, and the IR spectrum of compound Z shows 1751 cm⁻¹."""
_CHOICES_C = (
    "2,2-dimethylcyclopentan-1-one",
    "3,4-dimethylcyclopentan-1-one",
    "2,3-dimethylcyclobutan-1-one",
    "4-methylcyclohexan-1-one",
)


class ChemistryFillR5Tests(unittest.TestCase):
    def test_priority_switch_is_not_an_inversion_and_choices_can_move(self):
        proof, = find_chemistry_fill_r5(_LACTONE,_CHOICES_L)
        self.assertEqual(proof[:2],(2,"retained_stereocenter_lactone_cip_priority_switch"))
        reverse, = find_chemistry_fill_r5(_LACTONE,_CHOICES_L[::-1])
        self.assertEqual(reverse,(0,*proof[1:]))
        changed, = find_chemistry_fill_r5(_LACTONE.replace("(S)-4","(R)-4"),_CHOICES_L)
        self.assertEqual(changed[0],1)

    def test_reject_unmatched_constitution_and_epimerization(self):
        self.assertFalse(find_chemistry_fill_r5(_LACTONE+". Epimerization occurs.",_CHOICES_L))
        self.assertFalse(find_chemistry_fill_r5(_LACTONE.replace("methyloxan","ethyloxan"),_CHOICES_L))
        self.assertFalse(find_chemistry_fill_r5(_LACTONE,_CHOICES_L+(_CHOICES_L[2],)))

    def test_ir_and_reversal_consistency_for_different_ring_size(self):
        proof, = find_chemistry_fill_r5(_CONNECTIVITY,_CHOICES_C)
        self.assertEqual(proof[:4],(1,"carbonyl_ir_and_retained_ring_connectivity",5.0,"ring atoms"))
        self.assertEqual(find_chemistry_fill_r5(_CONNECTIVITY,_CHOICES_C[::-1]),((2,*proof[1:]),))

    def test_ambiguous_or_incompatible_ring_readout_abstains(self):
        self.assertFalse(find_chemistry_fill_r5(_CONNECTIVITY,_CHOICES_C+("2,3-dimethylcyclopentan-1-one",)))
        self.assertFalse(find_chemistry_fill_r5(_CONNECTIVITY.replace("1751","1715"),_CHOICES_C))
        self.assertFalse(find_chemistry_fill_r5(_CONNECTIVITY.replace("1-(butan","2-(butan"),_CHOICES_C))


if __name__=="__main__":
    unittest.main()
