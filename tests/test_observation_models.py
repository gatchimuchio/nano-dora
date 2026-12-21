# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.observation_models import find_observation_models
from nanodora.descriptive_biology import find_descriptive_biology,edit_distance

class ObservationModelTests(unittest.TestCase):
    def test_meridian_airmass_changes_with_latitude(self):
        q=("At an observatory at 30 degrees north latitude, which star provides optimal airmass?\n"
           "Star1: RA=20 deg, Dec=-25 deg\nStar2: RA=40 deg, Dec=32 deg\nStar3: RA=0 deg, Dec=0 deg")
        c=("Star1","Star2","Star3")
        self.assertEqual(find_observation_models(q,c)[0][0],1)
        self.assertEqual(find_observation_models(q.replace("north","south"),c)[0][0],0)
        self.assertEqual(find_observation_models(q,c[::-1])[0][0],1)

    def test_redshift_band_invariant_derived_evidence(self):
        q='For H-alpha emission we have spectral coverage of the "i" Sloan band. The linearly approximated distances are given.'
        c=("Galaxy at 800 Mpc","Galaxy at 8 Mpc","Galaxy at 80 Mpc")
        a=find_observation_models(q,c)[0]
        b=find_observation_models(q,c[::-1])[0]
        self.assertEqual((a[0],b[0]),(0,2))
        self.assertEqual(a[1:],b[1:])

    def test_nernst_ligand_activity(self):
        q=("At 25°C, the concentration of Fe(III) ion is 0.02 M and concentration of Fe(II) ion is 0.01 M. "
           "The E0 for the Fe(III)/Fe(II) system is 0.77 V. The complex formation constant for the Fe(III)-L complex is 1000. "
           "The equilibrium concentration of L ions is 0.1 M. What is the redox potential?")
        c=("0.67 V","0.77 V","0.9 V")
        self.assertEqual(find_observation_models(q,c)[0][0],0)
        self.assertFalse(find_observation_models(q.replace("equilibrium concentration","total concentration"),c))

    def test_chromatin_mechanism(self):
        q="What is the mechanistic reason chromatin compartments alter cell fate?"
        c=("Loss of all DNA","Differential accessibility to transcription factors","Mechanical breakdown")
        self.assertEqual(find_descriptive_biology(q,c)[0][0],1)
        self.assertFalse(find_descriptive_biology(q.replace("cell fate","cell volume"),c))

    def test_statolith_signal(self):
        q="What is the main mechanism of plant statoliths sensing gravity?"
        c=("Transport of auxin changes with statolith movement, causing differential growth",
           "Sensors directly push the root","Gravity is irrelevant")
        self.assertEqual(find_descriptive_biology(q,c)[0][0],0)
        self.assertFalse(find_descriptive_biology(q.replace("statoliths","ribosomes"),c))

    def test_enhancer_two_true_options_abstain(self):
        q="Which is the correct statement about enhancers in pluripotent cells?"
        c=("Polycomb complexes can mediate long-range contacts between poised enhancers and promoters",
           "All enhancers operate only in other compartments",
           "Active enhancers carry H3K27ac and H3K4me1")
        self.assertFalse(find_descriptive_biology(q,c))
        self.assertEqual(find_descriptive_biology(q,c[:2])[0][0],0)

    def test_sequence_edit_and_partial_roster(self):
        self.assertEqual(edit_distance("AACCTT","AACTT"),1)
        q=("For plants, observed chloroplast sequences indicate which evolutionary relationship?\n"
           "Species 1: 5'-AACCGGTTAACC-3'\nSpecies 2: 5'-AACCGGTTAACG-3'\n"
           "Species 3: 5'-AACCGGTTAGGG-3'")
        c=("Species 1 -> Species 2 -> Species 3","Species 2 -> Species 1 -> Species 3")
        self.assertEqual(find_descriptive_biology(q,c)[0][0],0)
        self.assertEqual(find_descriptive_biology(q,c[::-1])[0][0],1)

if __name__=='__main__':unittest.main()
