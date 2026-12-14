# SPDX-License-Identifier: Apache-2.0
import math
import unittest

from nanodora.chemical_inference import _Hydrocarbon, find_chemical


class AqueousChargeBalanceTests(unittest.TestCase):
    def test_strong_and_weak_acids_leave_stoichiometric_hydroxide(self):
        q = ("What is the pH after mixing 100 mL of 0.1 M HCl, "
             "150 mL of 0.2 M NaOH, and 100 mL of 0.1 M acetic acid?")
        solved, = find_chemical(q, ("12.456", "14.002", "13.106", "2.623"))
        self.assertEqual((solved[0], solved[1]), (0, "aqueous_charge_balance_mixture"))
        expected = 14 + math.log10(0.01 / .35)
        self.assertAlmostEqual(solved[2], expected, places=6)
        self.assertEqual(find_chemical(q, ("12.456", "pH 12.46", "4.7", "2.62")), ())

    def test_acid_base_in_multiple_volume_units(self):
        q = "Calculate the pH when 0.08 L of 0.15 M HCl and 20 cm³ of 400 mM KOH are mixed."
        solved, = find_chemical(q, ("6.4", "1.398", "11.9", "1.032"))
        self.assertEqual(solved[0], 1)
        self.assertAlmostEqual(solved[2], -math.log10(.04), places=9)

    def test_neutral_titration_includes_temperature_and_identity(self):
        q = ("We dilute 10.0 cm³ 0.1 M formic acid with 10.0 cm³ water, then titrate "
             "the resulting solution with 0.1M KOH (25 °C). What will be the value "
             "of pH at 50% titration and at the equivalence point? "
             "The Ka of formic acid is 1.60×10^{-4}.")
        options = ("3.80 and 8.16", "4.02 and 8.62", "3.8 and 6.2", "2 and 7")
        rows = find_chemical(q, options)
        self.assertEqual(rows[0][0], 0)
        self.assertEqual(find_chemical(q.replace("The Ka of formic acid", "The Ka of acetic acid"), options), ())
        self.assertEqual(find_chemical(q.replace("25 °C", "47 °C"), options), ())

    def test_unaccounted_solutions_and_concentrations_are_not_ignored(self):
        q = "Find the pH after mixing 15 mL of 0.2 M HCl with 20 mL of 0.3 M NaOH."
        c = ("12.93", "1.07", "5.29", "8.71")
        self.assertEqual(find_chemical(q,c)[0][0], 0)
        self.assertEqual(find_chemical(q.replace("NaOH.", "NaOH and 10 mL of 0.5 M NH4Cl."),c), ())
        self.assertEqual(find_chemical(q.replace("mixed", "treated separately").replace("mixing", "separately treating"),c), ())


class ThermochemistryTests(unittest.TestCase):
    base = ("Calculate the enthalpy of formation of CH3CH=CHCH3. Given, "
            "Enthalpy of atomization of carbon = 700 kJ/mol. "
            "Bond energy of H-H = 440 kJ/mol. Bond energy of C-C = 360 kJ/mol. "
            "Bond energy of C=C = 600 kJ/mol. Bond energy of C-H = 410 kJ/mol.")

    def test_sums_bond_orders_and_respects_units(self):
        q = self.base
        solved, = find_chemical(q, ("-40000 J/mol", "-40000 kJ/mol", "-40000 J", "40 kJ/mol"))
        self.assertEqual(solved[0], 0)
        self.assertEqual(solved[2], -40.)
        self.assertEqual(find_chemical(q, ("-40 kJ/mol", "-40000 J/mol", "40 kJ/mol")), ())

    def test_change_connectivity_atom_count_and_bond_order(self):
        q = self.base.replace("CH3CH=CHCH3", "(CH3)2CHCH2CH3")
        # C5H12: 5*700 + 6*440 - 4*360 - 12*410.
        solved, = find_chemical(q, ("-220 kJ/mol", "-40 kJ/mol", "-55 J/mol", "220 kJ/mol"))
        self.assertEqual(solved[0], 0)
        self.assertEqual(solved[2], -220.)

    def test_repeat_groups_require_connected_graph_and_valid_valence(self):
        self.assertEqual(_Hydrocarbon.counts("CH3(CH2)4CH3"), (6, 14, {1: 5}))
        self.assertEqual(_Hydrocarbon.counts("CH3-C≡C-CH3"), (4, 6, {1: 2, 3: 1}))
        self.assertIsNone(_Hydrocarbon.counts("C6H14"))
        self.assertIsNone(_Hydrocarbon.counts("CH3CH3CH3"))
        self.assertIsNone(_Hydrocarbon.counts("CH3(CH3)4"))

    def test_scope_no_missing_bond_energies_or_unstated_phase(self):
        c = ("-40 kJ/mol", "40 kJ/mol", "0")
        self.assertEqual(find_chemical(self.base.replace("Bond energy of C=C = 600 kJ/mol.", ""),c), ())
        self.assertEqual(find_chemical(self.base + " The product is liquid.", c), ())


class SolidHydroxideTests(unittest.TestCase):
    def test_explicit_solubility_and_charge_equations(self):
        q = ("Dissolve 0.60 g Fe(OH)3 in 300 cm3 total volume at 25 °C. "
             "Ksp = 6.0e-39. What is the minimum volume of a 0.25 M "
             "monoprotic strong acid and what is the pH of the resulting solution?")
        c = ("88.0 mL, pH 1.833", "84.5 mL, pH 3.836", "0.0842 L, pH 1.835")
        n = .60 / (55.845 + 3*17.007)
        oh = (6e-39*.30/n)**(1/3)
        h = 1e-14/oh
        v = (3*n + .30*(h-oh))/.25
        correct = f"pH {-math.log10(h):.4f}, volume = {v*1000:.4f} mL"
        result, = find_chemical(q, (*c,correct))
        self.assertEqual((result[0],result[1]),(3,"solid_hydroxide_dissolution"))

    def test_missing_ksp_permits_only_unique_necessary_charge_constraint(self):
        q = ("Dissolve 0.60 g Mg(OH)2 in 300 mL total volume at 25 °C. What is "
             "the minimum volume of a 0.25 M monobasic strong acid and what is the pH?")
        c = ("10.0 mL, pH 1.0", "0.084 L, pH 2.5", "1000 mL, pH 2.7", "5.0 mL, pH 1.8")
        result, = find_chemical(q,c)
        self.assertEqual((result[0],result[1]),(1,"acid_dissolution_choice_feasibility"))
        self.assertEqual(find_chemical(q, (*c,"83.0 mL, pH 2.8")), ())


if __name__ == "__main__":
    unittest.main()
