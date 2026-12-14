# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
import unittest

from nanodora.arene_r6 import _ketone_ring, _next_rings, find_arene_r6

PROMPT = "Choose the route to {} starting from benzene."
PATHS = (
    "i) CH3COCl/AlCl3 ii) Br2/FeBr3 iii) HNO3/H2SO4 iv) Fe/HCl",
    "i) Br2/FeBr3 ii) CH3COCl/AlCl3 iii) HNO3/H2SO4 iv) Fe/HCl",
    "i) HNO3/H2SO4 ii) CH3COCl/AlCl3 iii) Fe/HCl iv) Br2/FeBr3",
)


class AreneTest(unittest.TestCase):
    def test_positional_isomers_and_choice_order(self):
        for target, path in (("3-amino-5-bromoacetophenone", PATHS[0]),
                             ("1-(4-bromo-3-aminophenyl)ethan-1-one", PATHS[1])):
            for choices in permutations(PATHS):
                (p,) = find_arene_r6(PROMPT.format(target), choices)
                self.assertEqual(choices[p[0]], path)
                self.assertIn("connectivity", p[1])

    def test_ambiguous_or_unknown(self):
        q = PROMPT.format("3-bromo-5-aminoacetophenone")
        self.assertFalse(find_arene_r6(q, PATHS + PATHS[:1]))
        self.assertFalse(find_arene_r6(q, PATHS + ("unspecified",)))
        self.assertFalse(find_arene_r6(q.replace("route", "incorrect route"), PATHS))
        self.assertIsNone(_ketone_ring(PROMPT.format("2-amino-2-bromoacetophenone").lower()))
        self.assertFalse(find_arene_r6(PROMPT.format("3-aminoacetophenone"), PATHS))

    def test_disappearing_director_and_model_disagreement(self):
        path = ("i) CH3COCl/AlCl3 ii) HNO3/H2SO4 iii) Fe/HCl iv) HNO3/H2SO4 "
                "v) NaNO2/HCl vi) H3PO2")
        choices = PATHS[:2] + (path,)
        (proof,) = find_arene_r6(PROMPT.format("3-nitroacetophenone"), choices)
        self.assertEqual(choices[proof[0]], path)
        self.assertFalse(find_arene_r6(PROMPT.format("4-nitroacetophenone"), choices))

    def test_alternative_directors_and_compatibility(self):
        amine = ("amino", None, None, None, None, None)
        for protonated, expected in ((True, {2, 4}), (False, {1, 3, 5})):
            states = tuple(_next_rings(amine, "hno3/h2so4", protonated))
            self.assertEqual({s.index("nitro") for s in states}, expected)
            self.assertTrue(all(s[0] == "amino" for s in states))
            self.assertFalse(tuple(_next_rings(amine, "ch3cocl/alcl3", protonated)))

    def test_formal_director_distinct_from_chemical_compatibility(self):
        from nanodora.arene_r6 import _temporary_director
        init = ("hno3/h2so4","fe/hcl")
        remove = ("nano2/hcl","h3po2")
        steps = ("br2/febr3","ch3cocl/alcl3","hno3/h2so4")
        paths = (init+remove+steps,init+steps+remove)
        target = _ketone_ring(PROMPT.format("3-nitro-5-bromoacetophenone").lower())
        self.assertEqual(_temporary_director(paths,target),[1])
        self.assertEqual(_temporary_director(paths[::-1],target),[0])
        alt = _ketone_ring(PROMPT.format("2-nitro-5-bromoacetophenone").lower())
        self.assertFalse(_temporary_director(paths,alt))
