# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.structure_laws import find_structure_laws


class StructureLawsTest(unittest.TestCase):
    def test_same_skeleton_vary_metal_and_charge(self):
        for formula, count, state in (("[Fe(H2O)6]2+", 6, 2), ("[Fe(H2O)6]3+", 5, 3),
                                      ("[Co(NH3)6]3+", 6, 3), ("[NiCl4]2-", 8, 2)):
            with self.subTest(formula=formula):
                choices = tuple(f"d^{n}" for n in (4, 5, 6, 8))
                d, = find_structure_laws(f"How many d-electrons are on the center in {formula}?", choices)
                self.assertEqual(choices[d[0]], f"d^{count}")
                self.assertEqual(d[2], count)
                ox, = find_structure_laws(f"What is the oxidation state of the metal in {formula}?", ("III", "II", "+4", "0"))
                self.assertEqual(ox[2], state)

    def test_unicode_latex_and_permutation(self):
        spellings = ("[Fe(H₂O)₆]²⁺", r"\(\mathrm{[Fe(H_2O)_6]^{2+}}\)", "[Fe(H2O)6]+2")
        for spelling in spellings:
            options = ("18 valence electrons", "16", "14", "20")
            for choices in options, options[::-1]:
                proof, = find_structure_laws(f"What is the valence electron count for {spelling}?", choices)
                self.assertEqual(choices[proof[0]], "18 valence electrons")
                self.assertIn("d-count=6", proof[4])

    def test_ionic_charge_can_increase_or_decrease_electrons(self):
        choices = ("10 electrons", "18 electrons", "20 electrons", "17 electrons")
        for formula, count in (("Ca2+", 18), ("F⁻", 10), ("Cl^-", 18), ("K+", 18)):
            with self.subTest(formula=formula):
                proof, = find_structure_laws(f"How many electrons are present in a {formula} ion?", choices)
                self.assertEqual(proof[2], count)

    def test_complex_total_electrons_are_not_valence_electrons(self):
        q = "How many total electrons are present in the coordination ion [Fe(H2O)6]2+?"
        proof, = find_structure_laws(q, ("18", "26", "84 electrons", "6"))
        self.assertEqual(proof[2], 84)
        self.assertEqual(proof[1], "coordination_total_electrons")

    def test_orbital_regime_changes_the_answer(self):
        hs = "What is the number of unpaired electrons in high-spin octahedral [Fe(H2O)6]2+?"
        ls = hs.replace("high-spin", "low-spin").replace("H2O", "NH3")
        options = ("0 electrons", "2 unpaired electrons", "4", "6")
        h, = find_structure_laws(hs, options)
        l, = find_structure_laws(ls, options)
        self.assertEqual((h[2], l[2]), (4, 0))
        self.assertFalse(find_structure_laws(hs.replace("high-spin ", ""), options))
        self.assertFalse(find_structure_laws(hs.replace("octahedral", "tetrahedral"), options))

    def test_magnetic_mode_quantity_and_units(self):
        q = "What is the spin-only magnetic moment of high-spin octahedral [Fe(H2O)6]2+?"
        proof, = find_structure_laws(q, ("4.90 BM", "2.83 BM", "0 BM", "4.90 J"))
        self.assertEqual(proof[0], 0)
        self.assertEqual(proof[3], "μB")
        self.assertFalse(find_structure_laws(q, ("4.90 J", "2.83 BM", "0 BM", "1 BM")))
        self.assertFalse(find_structure_laws(q.replace("spin-only ", ""), ("4.90 BM", "2.83 BM", "0 BM")))
        self.assertFalse(find_structure_laws(q, ("4.90 BM", "4.9 μB", "0 BM")))
        self.assertFalse(find_structure_laws(q, ("4.90 BM", "sqrt(24) μB", "0 BM")))
        self.assertFalse(find_structure_laws(q, ("4.94 BM", "1 μB", "0 BM")))
        q = "What is the spin multiplicity of the high-spin octahedral [Fe(H2O)6]2+ ion?"
        proof, = find_structure_laws(q, ("quartet", "quintet", "3", "singlet"))
        self.assertEqual(proof[2], 5)

    def test_binary_charge_requires_unambiguous_model(self):
        q = "For the oxide Fe2O3, what is the oxidation state of iron?"
        proof, = find_structure_laws(q, ("+2", "III", "IV", "0"))
        self.assertEqual(proof[2], 3)
        self.assertFalse(find_structure_laws(q.replace("oxide", "peroxide"), ("+2", "III", "IV", "0")))
        self.assertFalse(find_structure_laws(q.replace("Fe2O3", "Fe3O4"), ("8/3", "III", "IV", "0")))
        avg, = find_structure_laws(q.replace("Fe2O3", "Fe3O4").replace("oxidation state", "average oxidation state"), ("8/3", "III", "IV", "0"))
        self.assertAlmostEqual(avg[2], 8/3)

    def test_does_not_bind_to_a_different_center_or_guess_ligand(self):
        q = "What is the oxidation state of iron in [Co(NH3)6]3+?"
        options = ("0", "1", "III", "4")
        self.assertFalse(find_structure_laws(q, options))
        self.assertFalse(find_structure_laws(q.replace("iron", "cobalt").replace("NH3", "L"), options))
        self.assertFalse(find_structure_laws(q.replace("iron", "cobalt").replace("in", "in [Fe(H2O)6]2+ and"), options))
        self.assertFalse(find_structure_laws(q.replace("iron", "cobalt"), ("0", "3+", "III", "4")))

    def test_charge_suffix_cannot_be_ignored_or_wrong_shell_matched(self):
        q = "How many d-electrons does the central metal in [Co(NH3)6]3+ have?"
        proof, = find_structure_laws(q, ("4d6", "3d^6", "2", "3"))
        self.assertEqual(proof[0], 1)
        self.assertFalse(find_structure_laws(q, ("3d6", "d^6", "2", "3")))
        self.assertFalse(find_structure_laws(q.replace("3+", "^0-"), ("d^9", "7", "2", "3")))
