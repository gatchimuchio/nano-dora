# SPDX-License-Identifier: Apache-2.0
import math,unittest
from nanodora.ac_network_models import find_ac_network_models as f
from nanodora.scientific import _expansion_proof

class ACNetwork(unittest.TestCase):
    def check(self,q,v):
        c=tuple(f"{x:.10g}" for x in ((v*.5,v,v*1.5) if v else (-1,0,1)))
        p=f(q,c)
        self.assertEqual(len(p),1,(q,c,p))
        self.assertEqual(p[0][0],1)
        self.assertTrue(math.isclose(p[0][2],v,rel_tol=1e-9,abs_tol=1e-15))
        self.assertEqual(f(q,(c[1],c[0],c[2])),((0,*p[0][1:]),))
        self.assertEqual(f(q,(c[1],c[0],c[1])),())
        self.assertIsNotNone(_expansion_proof(q,c,readers=((f,"ac"),),verify_order=True))
    def test_networks(self):
        rc="Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,B)=1 ohm; capacitor(B,G)=0.5 F; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find "
        rl="Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,B)=1 ohm; inductor(B,G)=0.5 H; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find "
        balance="Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,G)=2 ohm; capacitor(A,G)=0.5 F; inductor(A,G)=0.5 H; phasor voltage at A=(4 V,0 V); phasor voltage at G=(0 V,0 V). Find "
        source="Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,G)=2 ohm; phasor voltage at G=(0 V,0 V); current phasor injection at A=(1 A,2 A). Find "
        bridge="Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,X)=1 ohm; resistor(X,G)=1 ohm; inductor(A,Y)=0.5 H; inductor(Y,G)=0.5 H; capacitor(X,Y)=0.5 F; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find "
        cases=[
          (rc+"real part of voltage phasor at B in V.",1),
          (rc+"imaginary part of voltage phasor at B in V.",-1),
          (rc+"magnitude of voltage phasor at B in V.",math.sqrt(2)),
          (rc+"phase of voltage phasor at B in rad.",-math.pi/4),
          (rc+"real part of current phasor from A to B in A.",1),
          (rc+"imaginary part of current phasor from A to B in A.",1),
          (rc+"total real power dissipated in W.",2),
          (rc+"total reactive power in W.",-2),
          (rl+"imaginary part of voltage phasor at B in V.",1),
          (rl+"total reactive power in W.",2),
          (balance+"imaginary part of net outward current phasor at A in A.",0),
          (balance+"total real power in W.",8),
          (source+"imaginary part of voltage phasor at A in V.",4),
          (source+"total real power in W.",10),
          (bridge+"magnitude of current phasor from X to Y in A.",0),
          (bridge+"real part of voltage phasor at X in V.",1),
        ]
        for q,v in cases:
            with self.subTest(q=q):self.check(q,v)
    def test_reject(self):
        cases=[
          "Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; capacitor(A,B)=0.5 F; inductor(B,G)=0.5 H; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find real part of voltage phasor at B in V.",
          "Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; capacitor(A,B)=0.5 F; resistor(C,D)=1 ohm; phasor voltage at A=(2 V,0 V). Find real part of voltage phasor at B in V.",
          "Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,G)=1 kg; phasor voltage at A=(2 V,0 V); phasor voltage at G=(0 V,0 V). Find total real power in W.",
          "Sinusoidal steady state RMS phasor RLC network with omega=2 rad/s; resistor(A,G)=1 ohm; phasor voltage at A=(2 V,0 V); phasor voltage at A=(3 V,0 V); phasor voltage at G=(0 V,0 V). Find total real power in W.",
        ]
        for q in cases:self.assertEqual(f(q,("0","1","2")),(),q)
if __name__=="__main__":unittest.main()
