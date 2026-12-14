# SPDX-License-Identifier: Apache-2.0
import unittest

from nanodora.molecular_observation_laws import find_molecular_observations


class MolecularObservationTest(unittest.TestCase):
    def test_exact_orbit_counts_on_changed_structure(self):
        for name,wanted in (("pentane",3),("2-methylbutane",4),("2,2-dimethylpropane",2)):
            q=f"How many distinct 13C NMR signals are expected for {name}?"
            choices=("2","3","4","5")
            with self.subTest(name=name):
                result,=find_molecular_observations(q,choices)
                self.assertEqual(choices[result[0]],str(wanted))

    def test_identify_structure_requires_every_candidate_to_be_parsed(self):
        q="Which compound gives two distinct 13C NMR signals?"
        c=("pentane","2-methylbutane","2,2-dimethylpropane")
        self.assertEqual(find_molecular_observations(q,c)[0][0],2)
        self.assertEqual(find_molecular_observations(q,(*c,"unknown compound")),())

    def test_formula_and_duplicate_formula(self):
        q="What is the molecular formula of propan-2-ol?"
        self.assertEqual(find_molecular_observations(q,("C3H8O","C3H6O","C3H8"))[0][0],0)
        self.assertEqual(find_molecular_observations(q,("C3H8O","H8C3O","C3H6O")),())

    def test_uncertain_stereochemistry_and_dual_numeric_spelling(self):
        q="How many distinct 13C NMR signals are expected for "; c=("2","3","4","5")
        self.assertEqual(find_molecular_observations(q+"butan-2-ol?",c),())
        self.assertEqual(find_molecular_observations(q+"pentane?",("3","three","4")),())

    def test_constitutional_isomer_ignores_alternate_names_for_same_graph(self):
        q="Which compound is a constitutional isomer of propan-2-ol?"
        c=("isopropanol","propan-1-ol","2-methylpropan-2-ol")
        self.assertEqual(find_molecular_observations(q,c)[0][0],1)
        self.assertEqual(find_molecular_observations(q,(*c,"1-propanol")),())
