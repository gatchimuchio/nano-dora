# SPDX-License-Identifier: Apache-2.0
"""Independently authored generic thermal, optical and static networks."""
import math,unittest
from nanodora.thermal_network_models import find_thermal_network_models as thermal
from nanodora.paraxial_ray_models import find_paraxial_ray_models as optical
from nanodora.planar_truss_models import find_planar_truss_models as truss
from nanodora.scientific import _expansion_proof

class ThermalOpticalTruss(unittest.TestCase):
    def check(self,reader,q,v):
        c=tuple(f"{x:.11g}" for x in ((v*.7,v,v*1.3) if v else (-1,0,1)))
        p=reader(q,c)
        self.assertEqual(len(p),1,(q,c,p))
        self.assertEqual(p[0][0],1)
        self.assertTrue(math.isclose(p[0][2],v,rel_tol=1e-9,abs_tol=1e-15))
        self.assertEqual(reader(q,(c[1],c[0],c[2])),((0,*p[0][1:]),))
        self.assertEqual(reader(q,(c[1],c[0],c[1])),())
        self.assertIsNotNone(_expansion_proof(q,c,readers=((reader,"synthetic"),),verify_order=True))
    def test_thermal(self):
        layered="Steady linear thermal resistance network with uniform slab(A,B)=(0.1 m,1 m^2,0.5 W/m/K); thermal resistance(B,C)=0.3 K/W; temperature at A=400 K; temperature at C=300 K. Find "
        network="Steady conductive thermal network with thermal conductance(A,B)=2 W/K; thermal conductance(B,C)=2 W/K; thermal conductance(A,C)=3 W/K. Find "
        injection="Steady heat conduction network with thermal conductance(A,B)=2 W/K; thermal conductance(B,C)=2 W/K; heat injection at B=20 W; temperature at A=300 K; temperature at C=300 K. Find "
        for q,v in (
          (layered+"temperature at B in K.",360),
          (layered+"heat flow from A to B in W.",200),
          (layered+"net outward heat flow at C in W.",-200),
          (network+"equivalent thermal conductance between A and C in W/K.",4),
          (network+"equivalent thermal resistance between A and C in K/W.",0.25),
          (injection+"temperature at B in K.",305),
          (injection+"net outward heat flow at B in W.",20),
        ):
            with self.subTest(q=q):self.check(thermal,q,v)

    def test_optical(self):
        train="Ordered paraxial optical ray transfer system in one uniform medium with free space segment length=0.1 m; thin lens focal length=0.2 m; free space segment length=0.2 m"
        lens="Paraxial ABCD optical system in one medium with thin lens focal length=0.2 m; free space segment length=0.1 m; thin lens focal length=0.3 m. Find "
        for q,v in (
          (train+"; initial ray height=0.01 m; initial ray angle=0.02 rad. Find final ray height in m.",0.004),
          (train+"; initial ray height=0.01 m; initial ray angle=0.02 rad. Find final ray angle in rad.",-0.04),
          (train+". Find matrix A.",0),
          (train+". Find matrix B in m.",0.2),
          (train+". Find matrix C in m^-1.",-5),
          (train+". Find matrix D.",0.5),
          (lens+"effective focal length in m.",0.15),
          (lens+"signed back focal distance in m.",0.075),
          (lens+"optical power in m^-1.",20/3),
        ):
            with self.subTest(q=q):self.check(optical,q,v)

    def test_truss(self):
        frame="Complete statically determinate planar pin-jointed truss with joint A=(0 m,0 m); joint B=(4 m,0 m); joint C=(2 m,3 m); member(A,B); member(A,C); member(B,C); x support reaction at A; y support reaction at A; y support reaction at B; applied force at C=(0 N,-6 N). Find "
        for q,v in (
          (frame+"signed tension of member(A,B) in N.",2),
          (frame+"signed tension of member(A,C) in N.",-math.sqrt(13)),
          (frame+"axial force magnitude of member(B,C) in N.",math.sqrt(13)),
          (frame+"x support reaction at A in N.",0),
          (frame+"y support reaction at A in N.",3),
          (frame+"y support reaction at B in N.",3),
        ):
            with self.subTest(q=q):self.check(truss,q,v)
    def test_rejections(self):
        cases=(
         (thermal,"Steady heat conduction network with thermal conductance(A,B)=2 W/K; thermal conductance(C,D)=2 W/K; temperature at A=300 K. Find temperature at B in K."),
         (thermal,"Steady heat conduction network with thermal resistance(A,B)=-2 K/W; temperature at A=300 K. Find temperature at B in K."),
         (thermal,"Steady heat conduction network with thermal conductance(A,B)=2 W/K; temperature at A=5 K; heat injection at B=-20 W. Find temperature at B in K."),
         (optical,"Paraxial ABCD optical system in one medium with thin lens focal length=0 m. Find matrix A."),
         (optical,"Paraxial ABCD optical system in one medium with thin lens focal length=1 m; initial ray height=0.01 m; initial ray angle=0.2 rad. Find final ray angle in rad."),
         (optical,"Paraxial ABCD optical system in one medium with free space segment length=1 m. Find effective focal length in m."),
         (truss,"Complete statically determinate planar pin-jointed truss with joint A=(0 m,0 m); joint B=(4 m,0 m); member(A,B); x support reaction at A; y support reaction at A; x support reaction at B. Find signed tension of member(A,B) in N."),
         (truss,"Complete statically determinate planar pin-jointed truss with joint A=(0 m,0 m); joint B=(4 m,0 m); joint C=(2 m,0 m); member(A,B); member(A,C); member(B,C); x support reaction at A; y support reaction at A; y support reaction at B; applied force at C=(0 N,-6 N). Find signed tension of member(A,B) in N."),
        )
        for reader,q in cases:self.assertEqual(reader(q,("0","1","2")),(),q)
if __name__=="__main__":unittest.main()

class PublicGeneralSystemsR27(unittest.TestCase):
    def test_api(self):
        from nanodora import 判断
        cases=[
          ("Steady conductive thermal network with thermal conductance(A,B)=2 W/K; thermal conductance(B,C)=2 W/K; thermal conductance(A,C)=3 W/K. Find equivalent thermal resistance between A and C in K/W.",("0.25","0.5","4")),
          ("Paraxial ABCD optical system in one medium with thin lens focal length=0.2 m; free space segment length=0.1 m; thin lens focal length=0.3 m. Find effective focal length in m.",("0.15","0.075","0.5")),
          ("Complete statically determinate planar pin-jointed truss with joint A=(0 m,0 m); joint B=(4 m,0 m); joint C=(2 m,3 m); member(A,B); member(A,C); member(B,C); x support reaction at A; y support reaction at A; y support reaction at B; applied force at C=(0 N,-6 N). Find y support reaction at A in N.",("3","6","0")),
          ("Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,B)=1 ohm; capacitor(B,G)=0.5 F; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find real part of voltage phasor at B in V.",("1","2","0")),
          ("Explicit rooted phylogenetic tree: tree=((A:1,B:2):3,(C:4,D:5):6). Find patristic distance between A and B.",("3","4","9")),
          ("Abstract binary cellular state model: input states=X=1,Y=0; node rules=A=AND(X,Y); B=OR(A,X); C=NOT(B). Find state of B.",("active","inactive")),
          ("Standard state reaction energy balance model: species=[A,B,C]; reaction vectors=[-1,1,0;0,-1,1;-1,0,1]; reaction energies=[1 kJ/mol,3 kJ/mol,4 kJ/mol]; target vector=[-2,0,2]; energy kind=enthalpy. Find target standard enthalpy change in kJ/mol.",("8","4","2")),
        ]
        for q,c in cases:
            with self.subTest(q=q):
                for choices in (c,c[::-1]):
                    result=判断({"問い":q,"候補":list(choices)},科学モジュール=True)
                    self.assertEqual(result["状態"],"COMMIT",result)
                    self.assertEqual(result["採用"]["本文"],c[0],result)
