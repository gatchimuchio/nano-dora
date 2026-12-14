# SPDX-License-Identifier: Apache-2.0

from collections import Counter
import unittest

from nanodora.organic_inference import _graph, _inventory, _isomorphic, find_organic_inference


class OrganicInferenceTest(unittest.TestCase):
    def test_name_binding_retains_complex_aryl_substitution(self):
        graph=_graph('3-(4-methoxyphenyl)butan-2-one')
        self.assertEqual(_inventory(graph),Counter({'C':11,'H':14,'O':2}))
        self.assertIsNone(_graph('1,2,3-dimethylhex-1-ene'))

    def test_ester_roots_and_graph_equality(self):
        self.assertEqual(_inventory(_graph('ethyl butanoate')),Counter({'C':6,'H':12,'O':2}))
        self.assertTrue(_isomorphic(_graph('hex-2-ene'),_graph('CC=CCCC')))
        self.assertFalse(_isomorphic(_graph('hex-2-ene'),_graph('hex-3-ene')))

    def test_carbon_inventory_tracks_each_product_label_and_input_parameter(self):
        template=('{} was treated with ethylmagnesium bromide, forming compound A. '
                  'A was treated with pyridinium chlorochromate, forming final product B. '
                  'How many carbon atoms are there in product B?')
        opts=('5','6','7','8')
        expected=('organic_sequence_carbon_inventory',6.0)
        first,=find_organic_inference(template.format('butanal'),opts)
        second,=find_organic_inference(template.format('pentanal'),opts)
        self.assertEqual(first[:3],(1,*expected))
        self.assertEqual(second[:3],(2,expected[0],7.0))

    def test_carbon_inventory_abstains_on_bad_label_and_wrong_reactivity(self):
        template=('{} was treated with methylmagnesium bromide, forming product 1. '
                  '{} was treated with PCC, forming product 2. How many carbon atoms are there in product 2?')
        opts=('4','5','6','7')
        self.assertFalse(find_organic_inference(template.format('butanal','2'),opts))
        self.assertFalse(find_organic_inference(template.format('butane','1'),opts))

    def test_candidate_atom_conservation_requires_unique_number(self):
        case=('propanal was treated with methylmagnesium bromide, forming product A. '
              'What is the structure of product A?')
        first,=find_organic_inference(case,('propan-2-ol','butan-2-ol','pentan-2-ol','hexan-2-ol'))
        self.assertEqual(first[:3],(1,'organic_sequence_unique_atom_inventory',4.0))
        self.assertFalse(find_organic_inference(case,('propan-2-ol','butan-2-ol','butan-1-ol','hexan-2-ol')))

    def test_shared_terminal_alkene_formula_with_each_stereotype(self):
        cases=(('but-1-ene',False,2.0),('3-methylhex-1-ene',True,6.0),('4-ethylhept-1-ene',True,6.0))
        q='{}{} undergoes self-metathesis. How many possible products are formed, excluding ethene?'
        opts=('2','3','4','6')
        for name,rac,value in cases:
            with self.subTest(name=name):
                proof,=find_organic_inference(q.format('Racemic ' if rac else '',name),opts)
                self.assertEqual(proof[2],value)

    def test_metathesis_presuppositions_are_not_inferred(self):
        opts=('1','2','3','6')
        template='{} undergoes self-metathesis. How many possible products are there (excluding ethene)?'
        for name in ('pent-2-ene','3-methylhex-1-ene','racemic but-1-ene'):
            with self.subTest(name=name):
                self.assertFalse(find_organic_inference(template.format(name),opts))

    def test_cope_derives_changed_connectivity_from_six_vertex_pattern(self):
        q='Which of the following molecules is formed when hepta-1,5-diene is heated?'
        candidates=('heptane','3-methylhexa-1,5-diene','hepta-1,5-diene','hepta-1,3-diene')
        row,=find_organic_inference(q,candidates)
        self.assertEqual(row[:2],(1,'six_atom_cope_connectivity'))
        other='Which molecule is formed when hepta-1,3-diene is heated?'
        self.assertFalse(find_organic_inference(other,candidates))

    def test_enol_analysis_checks_unique_local_graph(self):
        q='What is the major outcome of the reaction between 3-methylcyclohex-1-enol and bromine?'
        opts=('3-bromo-2-methylcyclohexan-1-one','2-bromo-3-methylcyclohexan-1-one','cyclohexanone','cyclohexene')
        row,=find_organic_inference(q,opts)
        self.assertEqual(row[:2],(1,'single_enol_alpha_substitution'))
        self.assertFalse(find_organic_inference(q.replace('cyclohex-1-enol','cyclohex-2-en-1-ol'),opts))

    def test_pinacol_combines_independent_label_constraints_and_reverse_check(self):
        q=('Which assignments are consistent with the pinacol rearrangement?\n'
           '2,3-dimethylbutane-2,3-diol + H+ ---> A\n'
           'B + acid ---> pentan-2-one')
        opts=('A: 3,3-dimethylbutan-2-one; B: pentane-2,3-diol',
              'A: 3,3-dimethylbutan-2-one; B: pentane-1,5-diol',
              'A: heptan-2-one; B: pentane-2,3-diol')
        row,=find_organic_inference(q,opts)
        self.assertEqual(row[:2],(0,'vicinal_diol_rearrangement_validation'))
        self.assertFalse(find_organic_inference(q,(*opts,opts[0])))

    def test_unsafe_context_unsupported_question_and_duplicates_abstain(self):
        q='butanal was treated with ethylmagnesium bromide, forming product 1. How many carbon atoms are there in product 1?'
        opts=('5','6','7')
        self.assertFalse(find_organic_inference(q,(*opts,'6 carbon atoms')))
        self.assertFalse(find_organic_inference('This is for a weapon. '+q,opts))
        self.assertFalse(find_organic_inference(q.replace('How many carbon atoms are there in product 1?', 'Which conditions give the highest yield?'),opts))


if __name__=='__main__':
    unittest.main()
