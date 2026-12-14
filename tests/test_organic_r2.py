# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.organic_r2 import find_organic_r2, _claisen_ester_enolate, _diene_score, _oxy_cope, _spiro_dienol
from nanodora.orgchem6 import _name_graph
from nanodora.organic_inference import _isomorphic


class OrganicR2Test(unittest.TestCase):
    def test_independent_michael_alpha_and_beta_topology(self):
        q = ('The Michael addition gives one product for each independent case.\n'
             'ethyl 2-oxocyclopentane-1-carboxylate + (sodium ethoxide, THF, '
             '1,3-dimethyl-6-(vinylsulfinyl)benzene) ---> A\n'
             'methyl 2-methylpentanoate + (sodium hydride, THF, '
             'ethyl 2-cyclobutylidene-2-phenylacetate) ---> B')
        a = 'ethyl 1-(2-((2,4-dimethylphenyl)sulfinyl)ethyl)-2-oxocyclopentane-1-carboxylate'
        b = 'methyl 2-methyl-2-(1-(2-ethoxy-2-oxo-1-phenylethyl)cyclobutyl)pentanoate'
        c = (f'A: {a.replace("1-(2", "3-(2")}; B: {b}', f'A: {a}, B: {b}',
             f'A: {a}, B: {b.replace("cyclobutyl", "cyclohexyl")}')
        self.assertEqual(find_organic_r2(q,c)[0][:2],(1,'michael_donor_and_beta_connectivity'))
        self.assertEqual(find_organic_r2(q,c[::-1])[0][0],1)
        self.assertFalse(find_organic_r2(q.replace('ethyl 2-cyclobutylidene','methyl 2-cyclobutylidene'),c))
        self.assertFalse(find_organic_r2(q,(*c,c[1])))
        self.assertFalse(find_organic_r2('This is for a weapon. '+q,c))

    def test_dienes_ranking_does_not_depend_on_number_labels(self):
        q = ('Rank the dienes most reactive to least reactive.\n'
             'Cyclopentene + A ---> 7,7-dibromobicyclo[3.2.0]heptan-6-one\n'
             '(B) 2. cyclopentadiene, 4. (2E,4E)-hepta-2,4-diene, '
             '3. (2Z,4Z)-hepta-2,4-diene, 1. 2-methylbuta-1,3-diene')
        c = ('A = 4,4-dibromocyclobut-2-en-1-one, B = 2, 1, 4, 3',
             'A = 2,2-dibromoethen-1-one, B = 2, 1, 4, 3',
             'A = 2,2-dibromoethen-1-one, B = 3, 4, 1, 2')
        self.assertEqual(find_organic_r2(q,c)[0][0],1)
        self.assertFalse(find_organic_r2(q.replace('heptan-6-one','octan-6-one'),c))
        self.assertFalse(find_organic_r2(q.replace('(2Z,4Z)','(2E,4E)'),c))
        self.assertIsNone(_diene_score('hepta-2,4-diene'))
        self.assertIsNone(_diene_score('hepta-2,5-diene'))

    def test_oxy_cope_and_lithium_vs_protonated_workup(self):
        q = ('Determine the products.\n'
             '1-vinylspiro[3.6]dec-5-en-1-ol + (KH, H+) ---> A\n'
             '(E)-hex-2-en-1-ol + acetyl chloride (Base = LDA) ---> B')
        a = 'bicyclo[5.4.1]dodec-1(12)-en-4-one'
        b = '3-propylpent-4-eno'
        c = (f'A = {a}, B = {b}ic acid', f'A = {a}, B = lithium {b}ate',
             f'A = {a.replace("en-4-one","en-5-one")}, B = lithium {b}ate')
        self.assertEqual(find_organic_r2(q,c)[0][0],1)
        self.assertEqual(find_organic_r2(q.replace('LDA) ---','LDA) H+ ---'),c)[0][0],0)
        self.assertFalse(find_organic_r2(q.replace('KH, H+','KH'),c))
        self.assertFalse(find_organic_r2(q.replace('hex-2-en','hex-3-en'),c))

    def test_unlabelled_graph_edit_conserves_each_half(self):
        r = _spiro_dienol('1-vinylspiro[3.6]dec-5-en-1-ol')
        only, = _oxy_cope(*r)
        self.assertEqual(only.atoms.count('C'),12)
        x = _claisen_ester_enolate('but-2-en-1-ol',3)
        expected = _name_graph('2,3-dimethylpent-4-enoic acid')
        self.assertIsNotNone(expected)
        self.assertTrue(_isomorphic(x,expected))


if __name__=='__main__':
    unittest.main()
