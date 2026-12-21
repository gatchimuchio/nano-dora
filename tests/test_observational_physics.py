# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.observational_physics import find_observational_physics

class ObservationalPhysicsTests(unittest.TestCase):
    def test_distance_sort_with_extinction_and_equal_distances(self):
        q=("Which sequence is ordered by their distance from the Sun? absorption with Rv value of 3.0.\n"
           "a) absolute V magnitude of 5 and observed magnitude of 5, E(B-V) = 0.0 mag\n"
           "b) absolute V magnitude of 5 and observed magnitude of 5, E(B-V) = 0.5 mag\n"
           "c) absolute V magnitude of 3 and observed magnitude of 4, E(B-V) = 0.0 mag")
        c=("a < b < c","b < a < c","c < a < b")
        self.assertEqual(find_observational_physics(q,c)[0][0],1)
        self.assertEqual(find_observational_physics(q.replace("0.5 mag","0.0 mag"),c),())

    def test_spin_energy_with_varied_couplings(self):
        q=("Three spins in an Ising triangular lattice. The spins can take values of ±1/2. "
           "The coupling constants are 2, 2 and 2. Assuming nearest neighbor interactions, "
           "what is the minimum possible energy?")
        c=("-1.5","-0.5","1.5","0.5")
        self.assertEqual(find_observational_physics(q,c)[0][0],0)
        self.assertEqual(find_observational_physics(q.replace("minimum","maximum"),c)[0][0],3)
        self.assertEqual(find_observational_physics(q,c[::-1])[0][0],3)

    def test_eclipse_parameter_change(self):
        q=("An eclipsing binary: star A has a radius of 2 Rsun and a temperature of 6000 K, "
           "star B has a radius of 1 Rsun and a temperature of 3000 K. The planet has a radius of "
           "0.5 Rsun. The planet does not emit light. Determine the maximum brightness to minimum brightness ratio.")
        c=("1.44","1.1","2.3")
        self.assertEqual(find_observational_physics(q,c)[0][0],0)
        self.assertFalse(find_observational_physics(q.replace("does not emit","does emit"),c))

    def test_repeated_survival(self):
        q=("A two-level system with Rabi frequency \\Omega starts in ground state. "
           "A projective measurement every \\tau (<< 1/\\Omega) gives survival exp(-pN). Find p.")
        c=("(\\tau^2\\Omega^2)/4","(\\tau\\Omega)/4","(\\tau^2\\Omega^2)/2")
        self.assertEqual(find_observational_physics(q,c)[0][0],0)
        self.assertFalse(find_observational_physics(q.replace("<<",">>"),c))

    def test_pendulum_ratio(self):
        q=("A pendulum has lagrangian given by 1/2*M*R*R*theta-dot*theta-dot - 2*M*g*R*(1-cos(theta)). "
           "The pendulum is released from rest. What period integral applies?")
        c=("sqrt(4*R/g)/sqrt(cos(theta)-cos(alpha))","sqrt(8*R/g)/sqrt(cos(theta)-cos(alpha))",
           "sqrt(4*R*R/g)/sqrt(cos(theta)-cos(alpha))")
        self.assertEqual(find_observational_physics(q,c)[0][0],0)
        self.assertEqual(find_observational_physics(q.replace("- 2*M","- 1*M"),c)[0][0],1)

    def test_stack_regime_and_power(self):
        q=("A stack of N optical layers separated by air gaps, light is incident normally. "
           "The optical thickness of each layer and each gap is a quarter of the wavelength. "
           "Find transmissivity if n^(2N) >> 1.")
        c=("4n^{-2N}","4n^{-N}","n^{-4N}")
        self.assertEqual(find_observational_physics(q,c)[0][0],0)
        self.assertFalse(find_observational_physics(q.replace(">>","<<"),c))

if __name__=="__main__":unittest.main()
