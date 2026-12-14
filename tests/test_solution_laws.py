# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.solution_laws import find_solution_laws


class SolutionLawsTests(unittest.TestCase):
    def result(self, question, choices):
        hits = find_solution_laws(question, choices)
        self.assertEqual(len(hits), 1)
        return hits[0]

    def test_concentration_binds_solute_and_volume(self):
        q = '0.025 mol of glucose is dissolved in water to make 125 mL of solution. What is the molarity of glucose?'
        choices = ('0.2 mol/L', '0.02 M', '0.1 M', '0.2 mol')
        hit = self.result(q, choices)
        self.assertEqual(hit[:2], (0, 'solution_molarity'))
        self.assertAlmostEqual(hit[2], .2)
        changed = self.result(q.replace('125 mL', '250 mL'), choices)
        self.assertEqual(changed[0], 2)
        self.assertEqual(find_solution_laws(q.replace('molarity of glucose', 'molarity of sucrose'), choices), ())
        self.assertEqual(find_solution_laws(q.replace('make 125 mL of solution', 'be mixed with 125 mL of solvent'), choices), ())

    def test_concentration_from_mass_uses_named_molar_mass(self):
        q = '18 g of glucose is dissolved to make 0.5 L of solution. Glucose has a molar mass of 180 g/mol. Find the concentration of glucose.'
        c = ('20 mM', '200 mmol/L', '360 g/L', '0.05 M')
        self.assertEqual(self.result(q, c)[0], 1)
        self.assertEqual(find_solution_laws(q.replace('Glucose has', 'Sucrose has'), c), ())

    def test_dilution_and_ambiguous_duplicates(self):
        q = 'A 25 mL aliquot of a 0.4 M glucose solution is diluted with water to a final volume of 100 mL. Calculate the final concentration of glucose.'
        c = ('0.3 M', '0.1 M', '0.1 mol', '400 mol/m3')
        h = self.result(q, c)
        self.assertEqual(h[0:2], (1, 'solution_dilution'))
        self.assertAlmostEqual(h[2], .1)
        self.assertEqual(find_solution_laws(q, c + ('100 mM',)), ())
        self.assertEqual(find_solution_laws(q.replace('100 mL', '100 mL/min'), c), ())
        self.assertEqual(find_solution_laws(q.replace('100 mL', '20 mL'), c), ())
        self.assertEqual(find_solution_laws(q.replace('is diluted with water', 'is mixed with another solution'), c), ())

    def test_structured_dilution_accepts_named_quantities(self):
        q = 'A solution of glucose has an initial concentration of 80 mM and an initial volume of 25 mL. It is diluted with water to 100 mL. Find the resulting molarity.'
        choices = ('20 mM', '30 mM', '0.5 M', '0.10 M')
        self.assertAlmostEqual(self.result(q, choices)[2], .02)
        self.assertEqual(find_solution_laws(q.replace('an initial volume of', 'the beaker has a volume of'), choices), ())
        self.assertEqual(find_solution_laws(q.replace('25 mL', '25 mL / min'), choices), ())

    def test_buffer_applies_shared_constant_to_ordered_concentrations(self):
        q = 'At 25 °C, an aqueous buffer contains 0.20 M weak acid and 0.10 M of its conjugate base. pKa = 4.76. What is the pH of the buffer?'
        c = ('pH 5.06', 'pH = 4.46', '4.46 M', '4.76')
        hit = self.result(q, c)
        self.assertEqual(hit[:2], (1, 'aqueous_buffer_ph'))
        self.assertAlmostEqual(hit[2], 4.76 - .30102999566)
        self.assertEqual(find_solution_laws(q.replace('conjugate base', 'separate solution'), c), ())
        self.assertEqual(find_solution_laws(q.replace('pKa = 4.76', 'pKa = 4.76 at 50 °C'), c), ())
        self.assertEqual(find_solution_laws(q.replace('pKa = 4.76', 'For glycine, pKa = 4.76'), c), ())
        self.assertEqual(find_solution_laws(q.replace('weak acid', 'strong acid'), c), ())
        self.assertEqual(find_solution_laws(q.replace('0.10 M', '0.10 mol'), c), ())
        self.assertEqual(find_solution_laws(q, c + ('4.46',)), ())

    def test_buffer_with_role_labels_ka_and_same_dimension(self):
        q = 'An aqueous buffer has acid amount = 0.20 mol and its conjugate base amount = 200 mmol. Ka = 1e-5. Find the pH.'
        self.assertEqual(self.result(q, ('3', '4.8', '5.00', '6'))[0], 2)

    def test_choice_display_form_not_a_different_unit_or_quantity(self):
        q = 'An aqueous solution of glucose contains 1 mmol in 5 L of solution. Find the molarity of glucose.'
        self.assertEqual(self.result(q, (r'\(2\times10^{-4}\mathrm{M}\)', '0 M', '0.002 M/L', '0.02 M'))[0], 0)
        self.assertEqual(find_solution_laws(q, ('0.2 mol/L', '0 M', '0.0002 mol', '0.02 M')), ())


if __name__ == '__main__':
    unittest.main()
