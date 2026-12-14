# SPDX-License-Identifier: Apache-2.0
from collections import Counter
from itertools import permutations
import unittest

from nanodora.molecular_graph import parse_molecule


class MoleculeGraphTest(unittest.TestCase):
    def assert_same_graph(self, a, b):
        self.assertIsNotNone(a)
        self.assertIsNotNone(b)
        self.assertEqual(len(a.atoms), len(b.atoms))
        for p in permutations(range(len(a.atoms))):
            if any(a.atoms[i] != b.atoms[j] or a.hydrogens[i] != b.hydrogens[j]
                   for i, j in enumerate(p)):
                continue
            edges = {(*sorted((p[i], p[j])), o) for i, j, o in a.bonds}
            if edges == set(b.bonds):
                return
        self.fail("graphs are not isomorphic")

    def test_ethanol_public_graph_contract(self):
        g = parse_molecule("SMILES: CCO")
        self.assertEqual(g.atoms, ("C", "C", "O"))
        self.assertEqual(g.bonds, ((0, 1, 1), (1, 2, 1)))
        self.assertEqual(g.hydrogens, (3, 2, 1))
        self.assert_same_graph(g, parse_molecule("ethanol"))
        self.assertFalse(g.possible_stereochemistry)

    def test_chain_series_is_not_a_dictionary(self):
        chains = ("methane", "ethane", "propane", "butane", "pentane", "hexane", "heptane")
        for n, name in enumerate(chains, 1):
            g = parse_molecule(name)
            self.assertEqual(g.atoms, ("C",) * n)
            self.assertEqual(len(g.bonds), n - 1)
            self.assertEqual(sum(g.hydrogens), 2*n + 2)

    def test_alcohol_ketone_and_acid_have_different_oxygen_connectivity(self):
        propanol = parse_molecule("propan-2-ol")
        propanone = parse_molecule("propanone")
        acid = parse_molecule("ethanoic acid")
        self.assertEqual(propanol, parse_molecule("2-propanol"))
        self.assert_same_graph(propanol, parse_molecule("isopropyl alcohol"))
        self.assertIn((1, 3, 1), propanol.bonds)
        self.assertIn((1, 3, 2), propanone.bonds)
        self.assertEqual(Counter(acid.atoms), {"C": 2, "O": 2})
        self.assertEqual(sum(acid.hydrogens), 4)

    def test_branched_and_cyclic_graphs(self):
        for name, num_c, num_bonds, num_h in (
            ("2,2-dimethylpropane", 5, 4, 12),
            ("3-ethyl-2-methylhexane", 9, 8, 20),
            ("methylcyclohexane", 7, 7, 14),
            ("1-methylcyclohexane", 7, 7, 14),
            ("cyclohex-1-ene", 6, 6, 10),
        ):
            g = parse_molecule(name)
            self.assertEqual(g.atoms.count("C"), num_c)
            self.assertEqual(len(g.bonds), num_bonds)
            self.assertEqual(sum(g.hydrogens), num_h)
        self.assertEqual(parse_molecule("C1CCCCC1"), parse_molecule("cyclohexane"))

    def test_ether_locations_are_preserved(self):
        self.assert_same_graph(parse_molecule("methoxyethane"), parse_molecule("CCOC"))
        self.assert_same_graph(parse_molecule("2-methoxypropane"), parse_molecule("CC(C)OC"))
        self.assertIsNone(parse_molecule("methoxypropane"))

    def test_stereochemical_uncertainty_is_not_assigned(self):
        self.assertTrue(parse_molecule("but-2-ene").possible_stereochemistry)
        self.assertTrue(parse_molecule("butan-2-ol").possible_stereochemistry)
        self.assertFalse(parse_molecule("but-1-ene").possible_stereochemistry)
        self.assertFalse(parse_molecule("propan-2-ol").possible_stereochemistry)
        for text in ("(E)-but-2-ene", "C/C=C/C", "(2R)-butan-2-ol", "C[C@H](O)CC"):
            self.assertIsNone(parse_molecule(text))

    def test_ambiguity_and_outside_scope(self):
        for text in (
            "C3H8O", "propanol", "butene", "butanone", "2,3-methylpentane",
            "3-methylbutan-3-one", "propan-1-one", "2,2,2,2-tetramethylpropane",
            "C()C", "C=()", "CC.CC", "CC[O-]", "NC", "c1ccccc1",
            "C12CC1CC2", "C11", "C1CC", "C=1=CC-1", "COOC", "C"*15,
            "starting from a molecule of ethanol", "SMILES: CC O",
        ):
            with self.subTest(text=text):
                self.assertIsNone(parse_molecule(text))
