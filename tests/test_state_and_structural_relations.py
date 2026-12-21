# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.state_relations import find_state_relations, spin_expectation
from nanodora.structural_observations import (
    find_structural_observations, named_oxygen_graph, ring_spectrum,
    rooted_signature, adjacency,
)
from nanodora.physics_relations import find_physics_relations

class StateRelationTests(unittest.TestCase):
    def test_linkage_variable_order_and_interval(self):
        q=("For a three-point testcross, recombination mapping is given below:\n"
           "A - B - C\nA -> B: 12%\nB -> C: 8%\nA -> C: 16%\n"
           "Why is the sum greater than the outer interval?")
        c=("A double crossover event","Incorrect gene order","Independent segregation")
        p=find_state_relations(q,c)
        self.assertEqual(p[0][0],0)
        self.assertIn("0.02",p[0][2])
        self.assertEqual(find_state_relations(q,c[::-1])[0][0],2)
        self.assertIn("0.01",find_state_relations(q.replace("16%","18%"),c)[0][2])
        self.assertFalse(find_state_relations(q.replace("16%","20%"),c))

    def test_ensemble_calculation(self):
        self.assertAlmostEqual(spin_expectation([.5,.5],[(1+0j,0j),(0j,1+0j)],(1,2,3)),0)
        self.assertAlmostEqual(spin_expectation([1],[(2**-.5,2**-.5*1j)],(0,2,0)),2)
        with self.assertRaises(ValueError):spin_expectation([.4],[(1+0j,0j)],(0,0,1))

    def test_bound_tail(self):
        q="A trapped particle has E<V in a finite square well. What is the probability current density outside the well?"
        c=("positive","zero","imaginary")
        self.assertEqual(find_state_relations(q,c)[0][0],1)
        self.assertFalse(find_state_relations(q.replace("E<V","E>V"),c))

    def test_expansion_work(self):
        q="A particle in an infinite one-dimensional potential well has initial energy E. The wall moves slowly from x=a to x=2a. What is the work done?"
        c=("-3/4 E","-8/9 E","3/4 E")
        self.assertEqual(find_state_relations(q,c)[0][0],0)
        self.assertEqual(find_state_relations(q.replace("2a","3a"),c)[0][0],1)

    def test_shell_power(self):
        q="The spherically symmetric wave function has the same probability between distances 2*d1 and 3*d1 and between distances 3*d1 and 4*d1."
        c=("1/r","r^2","r","1/r^2")
        self.assertEqual(find_state_relations(q,c)[0][0],0)
        self.assertFalse(find_state_relations(q.replace("4*d1","5*d1"),c))

    def test_compact_support_whitespace(self):
        q="What is the expectation value of the momentum squared for a particle with wave function psi(x)=(b^2-x^2) for -b<x<b, psi(x)=0 outside?"
        c=("5/2 *(hbar/b)^2\n", "7/2 *(hbar/b)^2", "0")
        self.assertEqual(find_physics_relations(q,c)[0][0],0)

class StructuralRelationTests(unittest.TestCase):
    def test_ring_symmetry(self):
        # A doubly substituted ring with unlike substituents has label-preserving orbits.
        p=ring_spectrum(["methyl",None,None,"methoxy",None,None])
        self.assertEqual(sum(v*k[1] for k,v in p.items()),10)
        self.assertEqual(p[("ar",2,"d")],2)

    def test_aromatic_named_choices(self):
        q=("A tri-substituted aromatic ring compound has this complete 1H NMR spectrum: "
           "7.2 (1H,s), 6.9 (1H,d), 7.0 (1H,d), 3.8 (3H,s), 2.4 (3H,s). Identify the compound.")
        c=("2-chloro-6-methoxytoluene","2-bromo-4-methoxytoluene","3-bromo-5-methoxytoluene")
        self.assertEqual(find_structural_observations(q,c)[0][0],1)
        self.assertEqual(find_structural_observations(q,c[::-1])[0][0],1)
        self.assertFalse(find_structural_observations(q.replace("3.8","8.8"),c))

    def test_named_graph_and_binomial_coupling(self):
        q=("An unknown compound has chemical formula C6H10O. FTIR absorption peak at 1726 cm-1. "
           "The 1H NMR has a collection of 4 peaks in a 1:3:3:1 ratio at 5.4 ppm. Identify the compound.")
        c=("3-methyl-3-pentenal","4-methyl-3-pentenal","3-hexenal")
        self.assertEqual(find_structural_observations(q,c)[0][0],0)
        self.assertEqual(find_structural_observations(q,c[::-1])[0][0],2)

    def test_diketone_symmetry(self):
        p=named_oxygen_graph("2,5-dimethylhexane-3,4-dione")
        self.assertIsNotNone(p)
        adj=adjacency(p)
        groups={rooted_signature(p,adj,i,-1) for i,h in enumerate(p.hydrogens) if h}
        self.assertEqual(len(groups),2)

if __name__=="__main__":unittest.main()
