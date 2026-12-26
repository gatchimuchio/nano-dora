# SPDX-License-Identifier: Apache-2.0
import unittest
from nanodora.vector_physics_models import find_vector_sources as sources,find_lorentz_vectors as lorentz,find_four_momentum as four


class VectorPhysicsTest(unittest.TestCase):
    def proof(self,reader,q,c,expected):
        p=reader(q,c)
        self.assertEqual(len(p),1,(q,p))
        self.assertEqual(c[p[0][0]],expected,q)
        self.assertEqual(reader(q,c[::-1]),((len(c)-1-p[0][0],*p[0][1:]),))

    def test_coulomb(self):
        q="A configuration of point charges in vacuum has q1 = 1 uC at (-1,0,0) m; q2 = -1 uC at (1,0,0) m; observation point = (0,0,0) m. "
        self.proof(sources,q+"Find the electric potential.",["0 V","8988 V","17975 V","-17975 V"],"0 V")
        self.proof(sources,q+"Find the electric field x-component.",["17.98 kV/m","-17.98 kV/m","8.988 kV/m","0 V/m"],"17.98 kV/m")
        self.proof(sources,q+"Find the electric field magnitude.",["17.98 kV/m","-17.98 kV/m","8.988 kV/m","0 V/m"],"17.98 kV/m")
        q=q.replace("(0,0,0) m.","(0,0,0) m; test charge = -2 uC.")
        self.proof(sources,q+"Find the force on test charge x-component.",["-35.95 mN","35.95 mN","-17.98 mN","0 N"],"-35.95 mN")
        q="A point charge configuration in vacuum has q1 = 1 uC at (-1,0,0) m; q2 = -1 uC at (1,0,0) m. Find the total electrostatic potential energy."
        self.proof(sources,q,["-4.494 mJ","4.494 mJ","-8.988 mJ","0 J"],"-4.494 mJ")

    def test_wire_fields(self):
        q="A configuration of infinite straight wires parallel to the z axis in vacuum has I1 = 2 A at (-0.1,0) m; I2 = -2 A at (0.1,0) m; observation point = (0,0) m. "
        self.proof(sources,q+"Find the magnetic field y-component.",["8 uT","-8 uT","4 uT","0 T"],"8 uT")
        self.proof(sources,q+"Find the magnetic field x-component.",["0 T","8 uT","-8 uT","4 uT"],"0 T")

    def test_lorentz(self):
        q="A charged particle in instantaneous uniform electromagnetic fields has charge = -2 C; velocity = (3,0,0) m/s; electric field = (2,0,0) V/m; magnetic field = (0,0,4) T. "
        self.proof(lorentz,q+"Determine the Lorentz force y-component.",["24 N","-24 N","4 N","0 N"],"24 N")
        self.proof(lorentz,q+"Find the instantaneous power.",["-12 W","12 W","24 W","-24 W"],"-12 W")
        self.proof(lorentz,q+"Find the Lorentz force magnitude.",["24.33 N","22 N","4 N","28 N"],"24.33 N")

    def test_four_momenta(self):
        q="A collection of future-directed particle four-momenta in coordinate order (E/c, p_x, p_y, p_z) has p1 = (5,3,0,0) GeV/c; p2 = (5,-3,0,0) GeV/c. "
        self.proof(four,q+"Find the invariant mass.",["10 GeV/c^2","8 GeV/c^2","6 GeV/c^2","0 GeV/c^2"],"10 GeV/c^2")
        self.proof(four,q+"Find the center-of-mass energy in GeV.",["10","8","6","0"],"10")
        q=q.replace("(5,-3,0,0) GeV/c.","(5,-3,0,0) GeV/c; frame boost beta along x = 0.6.")
        self.proof(four,q+"Find the boosted total energy.",["12.5 GeV","10 GeV","8 GeV","6 GeV"],"12.5 GeV")
        self.proof(four,q+"Find the boosted x momentum.",["-7.5 GeV/c","7.5 GeV/c","0 GeV/c","12.5 GeV/c"],"-7.5 GeV/c")
        q="A collection of future-directed particle four-momenta in coordinate order (E/c, p_x, p_y, p_z) has p1 = (5,0,3,4) GeV/c; p2 = (5,0,-3,-4) GeV/c. Find the invariant mass."
        self.proof(four,q,["10 GeV/c^2","0 GeV/c^2","8 GeV/c^2","6 GeV/c^2"],"10 GeV/c^2")

    def test_reject(self):
        q="A point charge configuration in vacuum has q1 = 1 uC at (0,0,0) m; observation point = (0,0,0) m. Find the electric field magnitude."
        self.assertEqual(sources(q,["1 V/m","0 V/m","2 V/m","3 V/m"]),())
        q="A collection of future-directed particle four-momenta in coordinate order (E/c, p_x, p_y, p_z) has p1 = (3,5,0,0) GeV/c. Find the invariant mass."
        self.assertEqual(four(q,["1 GeV/c^2","0 GeV/c^2","5 GeV/c^2","3 GeV/c^2"]),())
        q="A collection of future-directed particle four-momenta in coordinate order (E/c, p_x, p_y, p_z) has p1 = (5,3,0,0) GeV/c; frame boost beta along x = 1.1. Find the boosted energy."
        self.assertEqual(four(q,["1 GeV","0 GeV","5 GeV","3 GeV"]),())
        q="A charged particle in instantaneous uniform electromagnetic fields has charge = 1 C; velocity = (1,0,0) m/s; electric field = (2,0,0) V/m. Find the Lorentz force magnitude."
        self.assertEqual(lorentz(q,["1 N","0 N","2 N","3 N"]),())


if __name__=="__main__":
    unittest.main()
