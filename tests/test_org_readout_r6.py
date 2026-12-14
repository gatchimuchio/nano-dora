# SPDX-License-Identifier: Apache-2.0
import unittest
from itertools import permutations

from nanodora.org_readout_r6 import find_org_readout_r6


_ENONE = ("Assign the final product. 4-Hydroxycyclopent-2-en-1-one, TBSCl; "
          "Me2CuLi, ethyl bromide; LDA under kinetic control, benzyl bromide; TBAF.")
_KETONES = ("2-benzyl-5-ethyl-4-hydroxy-3-methylcyclopentan-1-one",
            "2-benzyl-2-ethyl-4-hydroxy-3-methylcyclopentan-1-one",
            "5-benzyl-2-ethyl-4-hydroxy-3-methylcyclopentan-1-one")
_ALDOL = ("What is the final product? Cyclopentanone, LDA, benzaldehyde, "
          "then excess DAST.")
_ADDUCTS = ("((S)-((S)-2,2-difluorocyclopentyl)fluoromethyl)benzene",
            "((R)-((S)-2,2-difluorocyclopentyl)fluoromethyl)benzene",
            "2-benzylcyclopentan-1-one")
_FUSED = ("Choose product Z. 5-chloro-3a-methyldecahydrocyclopenta[1,4]cyclobuta[1,2]benzene "
          "+ water → U; U + PCC → V; V + Ph3P=CH2 → W; W + pTsOH → Z")
_FACES = ("3a,4-dimethyloctahydrocyclopenta[1,4]cyclobuta[1,2]benzene",
          "3a,4-dimethyloctahydrocyclopenta[c]pentalene",
          "3a,4,5-trimethyloctahydrocyclopenta[c]pentalene",
          "3a,4-dimethyldecahydrocyclopenta[c]pentalene")


class OrganicReadoutTests(unittest.TestCase):
    def check_order(self, question, options, expected):
        proof, = find_org_readout_r6(question, options)
        self.assertEqual(options[proof[0]], expected)
        for order in permutations(options):
            trial, = find_org_readout_r6(question, order)
            self.assertEqual(order[trial[0]], expected)
            self.assertEqual(trial[1:], proof[1:])

    def test_alpha_sites_and_alternative_numbering(self):
        self.check_order(_ENONE, _KETONES, _KETONES[2])
        shifted = _ENONE.replace("4-Hydroxy", "3-Hydroxy")
        self.assertFalse(find_org_readout_r6(shifted, _KETONES))
        alternative = "2-benzyl-5-ethyl-3-hydroxy-4-methylcyclopentan-1-one"
        self.check_order(_ENONE, (*_KETONES[:2], alternative), alternative)
        self.assertFalse(find_org_readout_r6(_ENONE, (*_KETONES, alternative)))

    def test_enone_requires_kinetic_and_constitutional_resolution(self):
        self.assertFalse(find_org_readout_r6(_ENONE.replace("kinetic", "thermodynamic"), _KETONES))
        stereos = tuple(f"(2{x})-" + _KETONES[2] for x in ("S", "R"))
        self.assertFalse(find_org_readout_r6(_ENONE, stereos))
        self.assertFalse(find_org_readout_r6(_ENONE.replace("TBAF", "none"), _KETONES))

    def test_aldol_relative_configuration_assumptions(self):
        self.check_order(_ALDOL, _ADDUCTS, _ADDUCTS[0])
        self.check_order(_ALDOL + " Assume a syn adduct.", _ADDUCTS, _ADDUCTS[1])
        self.check_order(_ALDOL + " Assume retention.", _ADDUCTS, _ADDUCTS[1])
        self.assertFalse(find_org_readout_r6(_ALDOL + " Both syn and anti adducts undergo epimerization.", _ADDUCTS))

    def test_aldol_does_not_choose_between_mirror_images(self):
        mirror = _ADDUCTS[0].replace("(S)", "(R)")
        self.assertFalse(find_org_readout_r6(_ALDOL, (*_ADDUCTS, mirror)))
        self.assertFalse(find_org_readout_r6(_ALDOL.replace("excess", "limited"), _ADDUCTS))

    def test_fused_faces_inventory_and_chain_continuity(self):
        self.check_order(_FUSED, _FACES, _FACES[1])
        self.check_order(_FUSED.replace("3a-methyl", "3a,4a-dimethyl"), _FACES, _FACES[2])
        self.assertFalse(find_org_readout_r6(_FUSED.replace("→ V", "→ Q"), _FACES))
        self.assertFalse(find_org_readout_r6(_FUSED.replace("product Z", "product W"), _FACES))
        self.assertFalse(find_org_readout_r6(_FUSED, (*_FACES, "unreadable")))

    def test_guard_negation_and_intermediate(self):
        self.assertFalse(find_org_readout_r6("Not the final product. " + _ENONE, _KETONES))
        self.assertFalse(find_org_readout_r6(_ALDOL + " Product 2. Identify product 1.", _ADDUCTS))


if __name__ == "__main__":
    unittest.main()
