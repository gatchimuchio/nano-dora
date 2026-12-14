# SPDX-License-Identifier: Apache-2.0
"""Small synthetic connectivity and nominal-inventory exercises."""

from itertools import permutations
import unittest

from nanodora.rearrangement_r6 import find_rearrangement_r6

_STEM = """Compare the products of an ether migration and a Cope rearrangement.
(((but-2-en-1-yl)oxy)methyl)benzene + n-BuLi, H+ -> Q
2,5-dimethylene-1,2,5,6-tetrahydro-benzo[a]benzene + heat -> X"""
_RIGHT = "1-phenylpent-3-en-1-ol"
_SHIFT = "2-methyl-1-phenylbut-3-en-1-ol"
_OTHER = "1-phenylpent-2-en-1-ol"
_DI = "2,5-dihydro-benzo[ab]indene"
_TETRA = "1,2,5,6-tetrahydro-benzo[ab]indene"


def _pairs(first, second, ring_a=_DI, ring_b=_TETRA):
    return tuple(f"X = {r}, Q = {g}" for r in (ring_a, ring_b) for g in (first, second))


class RearrangementTests(unittest.TestCase):
    def test_unique_connectivity_and_nominal_pi_count(self):
        choices = _pairs(_OTHER, _RIGHT)
        for perm in permutations(choices):
            proof, = find_rearrangement_r6(_STEM, perm)
            self.assertEqual(perm[proof[0]], choices[1])
            self.assertIn("matched the carbon inventory", proof[4])

    def test_remote_migration_is_supported(self):
        proof, = find_rearrangement_r6(_STEM, _pairs(_SHIFT, _OTHER))
        self.assertEqual(proof[0], 0)
        self.assertFalse(find_rearrangement_r6(_STEM, _pairs(_RIGHT, _SHIFT)))

    def test_no_inventory_or_unsupported_pair(self):
        choices = _pairs(_RIGHT, _OTHER)
        self.assertFalse(find_rearrangement_r6(_STEM, [s.replace("[ab]", "[a]") for s in choices]))
        self.assertFalse(find_rearrangement_r6(_STEM.replace("2,5-dimethylene", "2-methylene"), choices))
        self.assertFalse(find_rearrangement_r6(_STEM.replace("Q", "Y"), choices))
        self.assertFalse(find_rearrangement_r6(_STEM.replace("but-2", "pent-2"), choices))
        self.assertFalse(find_rearrangement_r6(_STEM, choices + (choices[0],)))

    def test_conditional_reading_discloses_shared_typo_and_inventory_issue(self):
        di = _DI.replace("[ab]", "[a]")
        tetra = _TETRA.replace("[ab]indene", "[a]indine")
        proof, = find_rearrangement_r6(_STEM, _pairs(_OTHER, _RIGHT, tetra, di))
        self.assertEqual(proof[0], 3)
        self.assertIn("common carbon discrepancy (+1)", proof[4][-1])
        self.assertFalse(find_rearrangement_r6(_STEM, _pairs(_OTHER, _RIGHT, tetra, di.replace("indene", "indine"))))


if __name__ == "__main__":
    unittest.main()
