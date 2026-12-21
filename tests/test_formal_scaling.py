# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.formal_laurent import polynomial
from nanodora.scaling_models import find_scaling_models

class FormalScalingTests(unittest.TestCase):
    def test_exact_symbolic_equivalence_and_difference(self):
        variables=('R','z')
        a=polynomial(r'\frac{1}{R}\left(1-\frac{z^{2}}{2R^{2}}\right)',variables)
        self.assertEqual(a,polynomial('1/R-z^2/(2*R^3)',variables))
        self.assertNotEqual(a,polynomial('1/R-z^2/(4*R^3)',variables))
        self.assertEqual(polynomial('sqrt(R)*sqrt(R)',variables),polynomial('R',variables))
        self.assertEqual(polynomial('R^0',variables),polynomial('1',variables))

    def test_parser_bounds_and_unknown_symbols(self):
        with self.assertRaises(ValueError):polynomial('R^999',('R',))
        with self.assertRaises(ValueError):polynomial('R/((R+1))',('R',))
        with self.assertRaises(ValueError):polynomial('foo(R)',('R',))

    def test_ring_potential_representational_variants(self):
        q=(r'A uniformly charged ring has electrostatic potential V(z)=q/(4*pi*eps0*sqrt(R^2+z^2)) . '
           r'Calculate the lowest non-zero power of z using Taylor expansion for z<<R.')
        c=('q/(4*pi*eps0*R)*(1-z^2/(4*R^2))','q/(4*pi*eps0*R)-q*z^2/(8*pi*eps0*R^3)','0')
        self.assertEqual(find_scaling_models(q,c)[0][0],1)
        self.assertEqual(find_scaling_models(q,c[::-1])[0][0],1)
        self.assertFalse(find_scaling_models(q.replace("z<<R","z>>R"),c))

    def test_hydrostatic_scaling_candidate_order(self):
        q="A gas in a spherical cloud of uniform mass density is compensated by gravitational pressure in equilibrium. What is pressure scaling?"
        c=("M/R^2","M^2/R^4","M/R^4")
        self.assertEqual(find_scaling_models(q,c)[0][0],1)
        self.assertFalse(find_scaling_models(q.replace("uniform mass density","unknown density profile"),c))

    def test_roton_two_branches(self):
        q=r'Rotons have E(p) = \Delta + b(p-p0)^2. Select density of states.'
        c=('V/(2*pi^2*hbar^3)*(p0^2+(E-Delta)/b)/sqrt(b*(E-Delta))',
           'V/(4*pi^2*hbar^3)*(p0^2+(E-Delta)/b)/sqrt(b*(E-Delta))')
        self.assertEqual(find_scaling_models(q,c)[0][0],0)
        self.assertEqual(find_scaling_models(q,c[::-1])[0][0],1)

if __name__=='__main__':unittest.main()
