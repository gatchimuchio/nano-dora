# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.organic_laws import find_organic_laws


class OrganicLawsTest(unittest.TestCase):
    empirical = ('A compound has the following mass composition: '
                 '40.002% C, 6.714% H, and 53.284% O. Find its empirical formula.')
    molecular = ('An organic compound contains 40.002% carbon, 6.714% hydrogen, '
                 'and 53.284% oxygen by mass. It has a molar mass of 120.104 g/mol. '
                 'What is its molecular formula?')
    simple_formula = ('A compound contains by mass 52.144% C and 13.128% H and 34.728% O. '
                      'Find the empirical formula.')

    def test_unsaturation_with_precise_formula_and_title(self):
        question = 'What is the degree of unsaturation of a compound with molecular formula C8H9NO2?'
        ((index, law, value, unit, evidence),) = find_organic_laws(question, ('3', '4', 'DBE=5', '6'))
        self.assertEqual((index, law, value, unit), (2, 'organic_unsaturation_index', 5, None))
        self.assertIn('formula=C8H9NO2', evidence)
        self.assertFalse(find_organic_laws(question, ('4', 'DBE=5', '5 degrees of unsaturation')))

    def test_unsaturation_halogen_unicode_and_latex(self):
        question = 'A compound has formula C₇H₅ClBrN. Determine the index of hydrogen deficiency.'
        choices = ('4', '5', '6', '7')
        results = find_organic_laws(question, choices)
        self.assertEqual(results[0][0], 1)
        self.assertIn('halogens=2', results[0][4])
        self.assertEqual(find_organic_laws(question.replace('C₇H₅ClBrN', r'\(\mathrm{C_{7}H_{5}ClBrN}\)'), choices), results)

    def test_unsaturation_rejects_ambiguous_or_out_of_scope_formulas(self):
        choices = ('1', '2', '3', '4', '5')
        for formula in ('C8H9NO2+', 'C8H9NO2 radical', 'C8H9NO2 and C5H5N', 'C8H9NOS',
                        'C0H2O', 'C2H3Br2N2', 'C2H8', 'C2H5O', 'C1000H2'):
            with self.subTest(formula=formula):
                q = f'What is the degree of unsaturation of {formula}?'
                self.assertFalse(find_organic_laws(q, choices))

    def test_empirical_formula_is_primitive_and_independent_of_choice_order(self):
        options = ('C2H4O2', 'C2H6O', 'CH2O', 'CH3O')
        ((index, law, value, unit, evidence),) = find_organic_laws(self.empirical, options)
        self.assertEqual((index, law, value, unit), (2, 'organic_empirical_formula_from_composition', 'CH2O', None))
        self.assertIn('mass_balance=all_elements_within_stated_rounding', evidence)
        self.assertEqual(find_organic_laws(self.empirical, options[::-1])[0][0], 1)
        self.assertFalse(find_organic_laws(self.empirical, (*options, 'H2CO')))
        self.assertEqual(find_organic_laws(self.simple_formula, options)[0][0], 1)

    def test_molecular_formula_uses_gross_molar_mass(self):
        options = ('C4H8O4', 'C2H4O2', 'CH2O', 'C6H12O6')
        ((index, law, value, _, evidence),) = find_organic_laws(self.molecular, options)
        self.assertEqual((index, law, value), (0, 'organic_molecular_formula_from_composition', 'C4H8O4'))
        self.assertIn('molar_mass=within_stated_rounding', evidence)
        self.assertFalse(find_organic_laws(self.molecular, (*options, 'C4(H2O)4')))
        self.assertFalse(find_organic_laws(self.molecular.replace('120.104', '130.000'), options))
        self.assertEqual(find_organic_laws(self.molecular.replace('molecular formula', 'empirical formula'), options)[0][0], 2)

    def test_composition_holds_on_conflicting_or_unspecified_conditions(self):
        choices = ('C4H8O4', 'C2H4O2', 'CH2O', 'C6H12O6')
        broken = (
            self.molecular.replace('by mass', 'by volume'), self.molecular.replace('by mass', ''),
            self.molecular.replace('34.728', '30.018').replace('53.284', '50.000'),
            self.molecular.replace('oxygen', 'carbon'),
            self.molecular.replace('It has a molar mass of 120.104 g/mol. ', ''),
            self.molecular.replace('It has a', 'A separate sample has a'),
            self.molecular.replace('An organic compound', 'A mixture'),
        )
        for question in broken:
            with self.subTest(question=question):
                self.assertFalse(find_organic_laws(question, choices))

    def test_nominal_mass_does_not_select_average_numeric_match(self):
        q = 'Calculate the nominal molecular mass of C2H4Cl2.'
        ((index, law, value, unit, _trace),) = find_organic_laws(q, ('98.95 Da', '98 Da', '97 Da', '100 Da'))
        self.assertEqual((index, law, value, unit), (1, 'chemistry_nominal_molecular_mass', 98, 'Da'))
        self.assertFalse(find_organic_laws(q.replace('nominal', 'average'), ('98.95 Da', '98 Da')))


if __name__ == '__main__':
    unittest.main()
