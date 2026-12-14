# SPDX-License-Identifier: Apache-2.0

import unittest

from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
from nanodora.quantity_laws import find_quantity_laws


class QuantityLawsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.compiler = 公開HDSコンパイラ()

    def resolve(self, question, choices):
        kernel = self.compiler.問題コンパイル束(question, choices)
        result = find_quantity_laws(kernel, question, choices)
        if result:
            self.assertEqual(len({r[0] for r in result}), 1)
            self.assertIn("inverse_substitution=exact", result[0][4])
        return result

    def test_ideal_gas_uses_all_slots_and_solves_backwards(self):
        question = ("An ideal gas sample has a pressure of 100 kPa, a volume of 2 L, "
                    "and a temperature of 300 K. Find the amount of substance.")
        choices = ("0.080 mol", "8 mol", "0.8 mmol", "80 mol")
        result = self.resolve(question, choices)[0]
        self.assertEqual(result[:2], (0, "ideal_gas_equation"))
        self.assertAlmostEqual(result[2], .08018157)
        self.assertEqual(result[3], "mol")
        self.assertTrue(any(x.startswith("p=100000 Pa@") for x in result[4]))
        self.assertEqual(self.resolve(question, choices[::-1])[0][0], 3)

    def test_same_gas_law_target_pressure_and_celsius(self):
        question = ("For an ideal gas with volume = 2 liters, temperature = 26.85 °C, "
                    "and amount of substance = 0.08 mol, calculate its pressure in kPa.")
        choices = ("1.0", "99.8", "10.0", "600.0")
        result = self.resolve(question, choices)[0]
        self.assertEqual(result[0], 1)
        self.assertAlmostEqual(result[2], 99773.55142, places=5)
        self.assertEqual(result[3], "Pa")

    def test_exact_si_conversions_and_ambiguity(self):
        question = "A homogeneous sample has mass of 12 g and volume of 3 cm³. Find its density."
        self.assertEqual(self.resolve(question, ("4 g/cm³", "8 g/cm³", "12 g/cm³", "1 g/cm³"))[0][:4],
                         (0, "mass_density_relation", 4000, "kg/m^3"))
        self.assertFalse(self.resolve(question, ("4 g/cm³", "4000 kg/m^3", "12 g/cm³", "1 g/cm³")))
        self.assertFalse(self.resolve(question, ("4 cm³/g", "8 g/cm³", "12 g/cm³", "1 g/cm³")))

    def test_photon_law_preserves_the_medium(self):
        question = "A photon has a frequency of 500 THz. What is its energy?"
        self.assertEqual(self.resolve(question, ("2.068 eV", "2.1 kJ", "0.568 eV", "1 eV"))[0][0], 0)
        question = "A photon in vacuum has a wavelength of 500 nm. What is its energy?"
        self.assertEqual(self.resolve(question, ("2.48 eV", "2.48 keV", "1 eV", "100 eV"))[0][0], 0)
        self.assertFalse(self.resolve(question.replace("vacuum", "glass"), ("2.48 eV", "1 eV")))

    def test_two_optical_laws_must_agree(self):
        question = "A photon in vacuum has a wavelength of 500 nm and a frequency of 599.58 THz. Find its energy."
        result = self.resolve(question, ("2.480 eV", "3.2 eV", "1.0 eV"))
        self.assertEqual(len(result), 2)
        self.assertFalse(self.resolve(question.replace("599.58", "400"), ("2.48 eV", "1.65 eV")))

    def test_ohmic_scope_and_same_candidates(self):
        question = "An ohmic resistor has a voltage drop of 12 V and resistance of 2 kΩ. Find the current through the resistor."
        self.assertEqual(self.resolve(question,("12 mA", "6 mA", "24 mA"))[0][:4], (1, "ohm_law", .006, "A"))
        self.assertFalse(self.resolve(question.replace("ohmic resistor", "diode"),("12 mA", "6 mA", "24 mA")))

    def test_rejects_another_subject_duplicate_unknown_and_wrong_unit(self):
        def check(q):
            self.assertFalse(self.resolve(q, ("0.1 mol", "1 mol", "2 mol", "3 mol")))
        check("An ideal gas has pressure of 100 kPa and temperature 300 K. A different sample has volume 3 L. Find the amount.")
        check("An ideal gas has pressure of 100 kPa, pressure of 600 kPa, temperature 300 K and volume 3 L. Find the amount.")
        check("An ideal gas has pressure of 100 kPa, temperature 300 K and volume 3 V. Find the amount.")
        check("An ideal gas has pressure of 0 kPa, temperature 300 K and volume 3 L. Find the amount.")
        check("An ideal gas has pressure of 100 kPa and temperature 300 K. Find the amount.")
        check("An ideal gas has pressure of 100 kPa, temperature 300 K and volume 3 L. Find the amount of another gas.")

    def test_does_not_apply_proof_to_other_kernel(self):
        question = "An ideal gas has pressure of 100 kPa, temperature 300 K and volume 3 L. Find the amount."
        choices = ("0.12 mol", "1.2 mol", "12 mol", "3 mol")
        self.assertTrue(self.resolve(question, choices))
        kernel = self.compiler.問題コンパイル束(question.replace("3 L", "30 L"), choices)
        self.assertFalse(find_quantity_laws(kernel, question, choices))
