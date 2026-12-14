# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.stereochemical_inference import (_can_enol, _isomer_counts, _optical, _parse,
                                                find_stereochemical)


class StereochemicalInferenceTests(unittest.TestCase):
    def test_positional_and_graph_symmetry_change_counts(self):
        q='How many stereoisomers are there for the compound {}?'
        opts=('two','three','4 stereoisomers','8','16')
        cases=(('3-bromo-6-methylocta-3,6-dien-2-ol',3),
               ('2,3-dichlorobutane',1),('pent-2-ene',0),('hex-3-en-2-ol',2))
        for compound,index in cases:
            with self.subTest(compound=compound):
                hit,=find_stereochemical(q.format(compound),opts)
                self.assertEqual(hit[0],index)
        self.assertFalse(find_stereochemical(q.format('SMILES: CC=CC'),('two','2','three','4')))

    def test_mirror_comparison_and_configurations(self):
        self.assertEqual(_isomer_counts(_parse('butane-2,3-diol'))[:3],(3,2,True))
        self.assertFalse(_optical('(2R,3S)-butane-2,3-diol',False))
        self.assertTrue(_optical('(2S,3S)-butane-2,3-diol',False))
        self.assertIsNone(_optical('butane-2,3-diol',False))
        self.assertFalse(_optical('2,2-dichlorobutane',True))
        self.assertFalse(_optical('(E)-hex-3-ene',False))

    def test_optical_set_with_context_and_unique_support(self):
        q=('A structural isomer can differ in connectivity.\n'
           'Which of the following compounds show optical isomerism?\n'
           '1. pentan-2-ol\n2. pentan-3-ol\n3. 3-bromoheptane\n4. pent-2-ene')
        c=('1 only','2 and 4','1 and 3 only','1 and 3 and 4')
        self.assertEqual(find_stereochemical(q,c)[0][0],2)
        self.assertFalse(find_stereochemical(q,(*c,'compounds 1, 3')))

    def test_tautomerism_plus_optical_isomerism(self):
        q=('Among the given compounds (cyclopentanone & 2,2,4,4-tetramethylpentan-3-one) '
           'the compound that does not show tautomerism (A) and among ethyl 2-hydroxybutanoate and ethyl butanoate '
           'which one will show optical isomerism (B).')
        expected='2,2,4,4-tetramethylpentan-3-one; ethyl 2-hydroxybutanoate'
        c=('cyclopentanone; ethyl 2-hydroxybutanoate',expected,
           'cyclopentanone; ethyl butanoate','2,2,4,4-tetramethylpentan-3-one; ethyl butanoate')
        self.assertTrue(_can_enol('cyclopentanone'))
        self.assertFalse(_can_enol('2,2,4,4-tetramethylpentan-3-one'))
        self.assertEqual(find_stereochemical(q,c)[0][0],1)
        named='A: 2,2,4,4-tetramethylpentan-3-one. B: ethyl 2-hydroxybutanoate.'
        self.assertEqual(find_stereochemical(q,(c[0],named,*c[2:]))[0][0],1)

    def test_ideal_comparison_uses_symmetry_not_labels(self):
        q=('Reaction 1: (E)-hex-3-ene is treated with one equiv. of peracetic acid followed by aqueous acid.\n'
           'Reaction 2: (Z)-hex-3-ene is treated with peracetic acid followed by aqueous acid.\n'
           'The products are combined. Assuming ideal resolution in achiral and chiral HPLC, '
           'how many peaks appear in each chromatogram?')
        c=('1 for achiral, 3 for chiral','2 peaks in achiral and 3 peaks in chiral',
           '3 peaks in the achiral column and 3 peaks in the chiral column','2, 2')
        self.assertEqual(find_stereochemical(q,c)[0][0],1)
        self.assertFalse(find_stereochemical(q,(*c,'achiral: 2, chiral: 3')))
        self.assertFalse(find_stereochemical(q.replace('(Z)-hex-3-ene','(E)-hex-3-ene'),c))

    def test_independent_reduced_families(self):
        q=('Reaction I: (S)-6-methoxyoctan-3-one is treated with NaBH4.\n'
           'Reaction II: Heptane-2,6-dione is treated with NaBH4.\n'
           'The products are combined and observed in normal-phase HPLC and chiral HPLC. '
           'How many peaks are detected?')
        c=('achiral: 3, chiral: 4','achiral: 3, chiral: 5','achiral: 4, chiral: 5','achiral: 4, chiral: 4')
        self.assertEqual(find_stereochemical(q,c)[0][0],2)
        self.assertEqual(find_stereochemical(q.replace('Heptane-2,6-dione','Octan-2-one'),c)[0][0],0)

    def test_unsupported_forms_do_not_guess(self):
        self.assertFalse(find_stereochemical('How many stereoisomers are there for the compound C8H12O?',('2','3','4','8')))
        self.assertFalse(find_stereochemical('How many possible stereoisomers are there for the compound cyclodec-4-ene?',('1','2','4','8')))
