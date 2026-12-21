# SPDX-License-Identifier: Apache-2.0
import unittest
from unittest.mock import patch

from nanodora import 判断
from nanodora.scientific import verified_calculation


class ScientificModulesTest(unittest.TestCase):
    ideal = "An ideal gas has amount = 3 mol, temperature = 400 K and pressure = 2 atm. Calculate the volume."
    choices = ("54 L", "49.2 L", "48 mL", "6 L")

    def test_opt_in_and_core_adopts_proof(self):
        request = {"問い": self.ideal, "候補": list(self.choices)}
        off = 判断(request)
        on = 判断(request, 科学モジュール=True, 科学プロファイル="development")
        self.assertEqual(off["状態"], "SUSPEND")
        self.assertEqual(on["状態"], "COMMIT")
        self.assertEqual(on["採用"]["本文"], "49.2 L")
        self.assertEqual(on["科学計算根拠"]["law"], "ideal_gas_volume")
        self.assertAlmostEqual(on["科学計算根拠"]["value"], 49.234419648)

    def test_amount_changes_calculation(self):
        choices = ("16.4 L", "32.8 L", "49.2 L", "98.5 L")
        p = verified_calculation(self.ideal.replace("3 mol", "6 mol"), choices)
        self.assertEqual(p.index, 3)
        self.assertAlmostEqual(p.value, 98.468839296)

    def test_absent_equivalent_or_duplicate_is_not_guessed(self):
        self.assertIsNone(verified_calculation(self.ideal, ("40 L", "50 L/s", "49.2 mL", "8 L")))
        self.assertIsNone(verified_calculation(self.ideal, ("49.2 L", "0.0492 m3", "544 L", "8 L")))

    def test_candidate_order_does_not_change_outcome_identity(self):
        reordered = self.choices[::-1]
        p = verified_calculation(self.ideal, reordered)
        self.assertEqual(reordered[p.index], "49.2 L")

    def test_unrelated_input_transparent(self):
        r = {
            "問い": "Which pump moves water?", "候補": ["Pump A", "Pump B"],
            "資料": [{"識別子": "workshop", "本文": "Pump B moves water."}],
        }
        off, on = 判断(r), 判断(r, 科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(on.pop("科学計算根拠"))
        self.assertEqual(off, on)

    def test_solver_conflict_is_not_a_vote(self):
        def other(_):
            return "different", 54.0, "L", {"l":1.0}
        from nanodora import scientific
        with patch.object(scientific, "_GENERAL", (*scientific._GENERAL, other)):
            self.assertIsNone(verified_calculation(self.ideal, self.choices))

    def test_changed_proof_returns_to_core(self):
        r = {"問い": self.ideal, "候補": list(self.choices)}
        proof = verified_calculation(self.ideal, self.choices)
        with patch("nanodora.scientific.verified_calculation", side_effect=((proof,), ())):
            on = 判断(r, 科学モジュール=True, 科学プロファイル="development")
        self.assertIsNone(on.pop("科学計算根拠"))
        self.assertEqual(判断(r), on)

    def test_state_subject_target_and_nonfinite_guard(self):
        cases = (
            (self.ideal.replace("2 atm", "2 atm and pressure = 4 atm"), self.choices),
            (self.ideal.replace("2 atm", "2 atm before pressure was revised to 4 atm"), self.choices),
            ("The enthalpy change is 20 kJ/mol and entropy change is 80 J/mol/K. Temperature = 300 K. Do not calculate Gibbs free energy. Calculate the enthalpy at this state.",
             ("-4 kJ/mol", "20 kJ/mol", "15 kJ/mol", "22 kJ/mol")),
            ("Two resistors in parallel are 120 ohms and 60 ohms. A spare 120 ohms resistor is excluded. Find the equivalent resistance.",
             ("30 ohms", "40 ohms", "20 ohms", "180 ohms")),
            ("Two resistors in parallel are 1e999 ohms and 2e999 ohms. Find the equivalent resistance.",
             ("30 ohms", "40 ohms", "20 ohms", "180 ohms")),
        )
        for question, answers in cases:
            with self.subTest(question=question):
                self.assertIsNone(verified_calculation(question, answers))
                on = 判断({"問い": question, "候補": list(answers)}, 科学モジュール=True, 科学プロファイル="development")
                self.assertIsNone(on["科学計算根拠"])

    def test_three_other_laws(self):
        for q, c, law in (
            ("A photon has wavelength = 500 nm. Find the energy.", ("2.48 eV","1 eV","7 eV","10 eV"), "planck_photon_energy"),
            ("The enthalpy change is 20 kJ/mol and entropy change is 80 J/mol/K. Temperature = 300 K. Calculate Gibbs free energy.",
             ("-4 kJ/mol","4 kJ/mol","240 kJ/mol","2 kJ/mol"),"gibbs_free_energy"),
            ("Two resistors connected in parallel are 120 ohms and 60 ohms. Find the equivalent resistance.",
             ("40 ohms","80 ohms","180 ohms","260 ohms"),"resistance_parallel"),
        ):
            with self.subTest(law=law):
                result = verified_calculation(q,c)
                self.assertEqual(result.law,law)
                self.assertEqual(result.index,0)
