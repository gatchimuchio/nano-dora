# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.ring_constraints import find_ring_constraints


class RingConstraintsTest(unittest.TestCase):
    def test_binds_groups_and_suffix_by_structure(self):
        q=('A benzene ring has a carboxylic acid and a hydroxyl para to each other. '
           'Ortho to the carboxylic acid is a chloro group. '
           'What is the correct IUPAC name for this molecule?')
        c=('3-chloro-4-hydroxybenzoic acid','2-chloro-4-hydroxybenzoic acid','2-chloro-3-hydroxybenzoic acid')
        self.assertEqual(find_ring_constraints(q,c)[0][0],1)
        self.assertEqual(find_ring_constraints(q.replace('Ortho','Meta'),c)[0][0],0)
        self.assertEqual(find_ring_constraints(q,(*c,c[1])),())

    def test_multiple_models_hold_even_if_one_candidate_matches(self):
        q=('A benzene ring has a carboxylic acid and a methyl group meta to each other. '
           'The carboxylic acid is ortho to the chloro. '
           'What is the correct IUPAC name for this molecule?')
        self.assertEqual(find_ring_constraints(q,('2-chloro-3-methylbenzoic acid','benzoic acid')),())
