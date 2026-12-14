# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.advanced_organic6 import find_advanced_organic6


class AdvancedOrganic6Test(unittest.TestCase):
    def test_fused_ring_connectivity_tracks_branch_migration(self):
        q = ('The aryl ether ((2-ethyl-2-methylbut-3-en-1-yl)oxy)benzene reacts with hydrogen bromide. '
             'Two products are detected. What are the structures of the products?')
        five = '3-ethyl-3-isopropyl-2,3-dihydrobenzofuran'
        six = '3-ethyl-3,4-dimethylchromane'
        other = '3-isopropyl-3-propyl-2,3-dihydrobenzofuran'
        c = (f'{other} and {six}', f'{five} and {six}', f'{five} and {other}')
        self.assertEqual(find_advanced_organic6(q, c)[0][0], 1)
        self.assertEqual(find_advanced_organic6(q, (c[0], f'{six} and {five}'))[0][0], 1)
        self.assertEqual(find_advanced_organic6(q.replace('hydrogen bromide', 'hydrogen bromide and peroxide'), c), ())
        self.assertEqual(find_advanced_organic6(q.replace('2-ethyl-2-methyl', '2,2-diethyl'), c), ())

    def test_temporary_ether_label_binding_and_ring_constitution(self):
        q = ('2-(hydroxymethyl)-5-(vinyl)cycloheptan-1-one is treated with potassium hydride and benzyl chloride, giving product 7. '
             '7 is treated with tosylhydrazide, giving product 8. '
             '8 is treated with butyllithium and aqueous workup, giving product 9. '
             '9 is stirred with palladium on carbon and hydrogen, giving product 10. '
             'What is the structure of product 10?')
        c = ('(3-ethylcycloheptyl)methanol', '(4-ethylcycloheptyl)methanol', '(4-isopropylcycloheptyl)methanol')
        self.assertEqual(find_advanced_organic6(q, c)[0][0], 1)
        self.assertEqual(find_advanced_organic6(q.replace('5-(vinyl)', '4-(vinyl)'), c)[0][0], 0)
        self.assertEqual(find_advanced_organic6(q.replace('8 is treated with butyllithium', '7 is treated with butyllithium'), c), ())

    def test_structure_uses_spectra_not_reagent_identity(self):
        q = ('A compound with the data below is treated with a reagent. Identify the resulting product.\n'
             'IR: 3350-2600 cm-1 and 1705 cm-1.\n'
             '1H NMR: 11.2 (bs, 1H), 7.9 (d, 2H), 7.4 (d, 2H), 2.8 (m, 1H), '
             '1.6 (m, 2H), 1.2 (d, 3H), 0.85 (t, 3H).')
        c = ('4-isobutylbenzoic acid', '4-sec-butylbenzoic acid', '1-(sec-butyl)-4-methylbenzene', '1-isobutyl-4-methylbenzene')
        self.assertEqual(find_advanced_organic6(q, c)[0][0], 2)
        self.assertEqual(find_advanced_organic6(q.replace('0.85 (t, 3H)', '0.85 (d, 3H)'), c), ())
        self.assertEqual(find_advanced_organic6(q.replace('7.4 (d, 2H)', '7.4 (m, 2H)'), c), ())
        self.assertEqual(find_advanced_organic6(q, (*c, '4-sec-butylbenzyl alcohol')), ())


if __name__ == '__main__':
    unittest.main()
