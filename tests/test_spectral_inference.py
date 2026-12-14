# SPDX-License-Identifier: Apache-2.0

import unittest

from nanodora.spectral_inference import find_spectral


class Spectroscopy(unittest.TestCase):
    def check(self, stem, choices, n):
        proofs = find_spectral(stem, tuple(choices))
        self.assertEqual(len(proofs), 1, proofs)
        self.assertEqual(proofs[0][0], n, proofs)
        reversed_proofs = find_spectral(stem, tuple(reversed(choices)))
        self.assertEqual(reversed_proofs[0][0], len(choices)-1-n)

    def test_joint_aromatic_name_and_amine(self):
        stem = ('Determine the structure with molecular formula C9H11NO2. '
                'IR spectroscopy records 3381, 3296 and a strong 1712 cm−1. '
                '1H NMR: δ 1.4 (3H, t), 3.95 (2H, bs), 4.25 (2H, q), '
                '6.84 (2H, d), 7.91 (2H, d).')
        self.check(stem, ['ethyl 2-aminobenzoate', 'ethyl 4-aminobenzoate',
                          'methyl 4-aminomethylbenzoate', 'propyl benzoate'], 1)

    def test_vinyl_coupling_and_integrals(self):
        shell = ('Assign the structure consistent with this proton NMR: '
                 '6.53 ppm (1H, d, J = {} Hz), 5.44 ppm (dq, 1H, J = {} Hz), '
                 '2.09 (s, 3H), 1.76 (3H, d).')
        options = ['(E)-butenyl acetate', '(Z)-propenyl acetate', '(E)-propenyl acetate', '(Z)-butenyl acetate']
        self.check(shell.format(15.3,15.3), options, 2)
        self.check(shell.format(8.1,8.1), options, 1)
        self.assertEqual(find_spectral(shell.format(11.1,11.1),tuple(options)), ())

    def test_atom_count_and_minimum_degree_of_unsaturation(self):
        stem = ('Select the molecular formula consistent with these measurements. '
                'FTIR: very broad absorption at 2920 cm^-1; intense peak at 1714 cm^-1. '
                'The NMR has clear signals attributed to vinylic protons.')
        self.check(stem, ['C7H12O', 'C7H14O2', 'C7H12O2', 'C7H14O'], 2)

    def test_aromatic_mixture_symmetry(self):
        stem = ('Which two compounds are present in a 1:1 mixture? Shared molecular formula C10H14. '
                '1H NMR: two singlets around 6.8 ppm in a 1:1 ratio and four singlets around '
                '2.3 ppm in a 4:2:1:1 ratio.')
        pairs = ['1,2,4,5-tetramethylbenzene and 1,2,3,4-tetramethylbenzene',
                 '1,2,4,5-tetramethylbenzene and 1,2,3,5-tetramethylbenzene',
                 '1,2,4,5-tetramethylbenzene and 1,4-diethylbenzene']
        self.check(stem, pairs, 1)

    def test_vary_aryl_formula_and_nominal_mass(self):
        shell = ('Identify this aromatic structure. Mass spectrometry detects a molecular ion '
                 'at m/z = {} (100%) and a peak at m/z = {} (32%). IR: broad peak 3320-2650 cm-1, '
                 'strong band at 1692 cm-1. 1H NMR: 8.1 ppm (d, 2H), 7.5 ppm (d, 2H), '
                 '11.4 ppm (bs, 1H).')
        options=['4-bromobenzoic acid', '2-chlorobenzoic acid', '4-chlorobenzoic acid', '4-fluorobenzoic acid']
        self.check(shell.format(156,158), options, 2)
        self.assertEqual(find_spectral(shell.format(142,144), tuple(options)), ())

    def test_methine_neighbors_in_condensed_chain(self):
        stem=('Determine the structure. FTIR: very broad band around 3000 wavenumbers '
              'and a sharp band at 1724 wavenumbers. Proton NMR: no vinyl proton signals. '
              'A methine has a triplet of triplets of quartets and another has a triplet of triplets of triplets.')
        options=['CH3CH2C(H)(CH3)CH2C(H)(C2H5)CH2COOH',
                 'CH3CH2C(H)(CH3)CH2C(H)(CH3)CH2COOH',
                 'CH3C(H)(CH3)CH2C(H)(C2H5)CH2COOH']
        self.check(stem, options, 0)
        self.assertEqual(find_spectral(stem,tuple(options+[options[0]])), ())

    def test_validate_aromatic_spectrum_candidates(self):
        stem=('Select proton NMR data compatible with a disubstituted benzene having '
              'eight carbon atoms. IR shows both a carbonyl group and an aromatic-halogen bond.')
        options=['9.52 (1H,s), 7.26 (2H,d), 7.92 (2H,d), 3.34 (2H,s)',
                 '7.87 (2H,d), 7.36 (2H,d), 2.63 (3H,s)',
                 '6.24 (1H,s), 5.30 (2H,d), 5.40 (2H,d), 1.60 (2H,s)']
        self.check(stem, options, 1)
        self.assertEqual(find_spectral(stem, tuple(options+[options[1]])), ())

    def test_unparsed_conflict_and_process_are_not_admitted(self):
        stem=('Identify the structure. FTIR: broad band 3000 and strong peak 1710 cm-1. '
              '1H NMR: 0.8 (t, 3H), 2.3 (q, 2H), 11.7 (bs, 1H).')
        self.check(stem, ['propanal', 'propanoic acid'], 1)
        self.assertEqual(find_spectral(stem, ('propanal', 'propanoic acid','unknown name')), ())
        self.assertEqual(find_spectral(stem+' It is then treated with an unknown reagent.', ('propanal','propanoic acid')), ())
        self.assertEqual(find_spectral(stem, ('propanal', 'propanoic acid','propanoic acid')), ())


if __name__ == '__main__':
    unittest.main()
