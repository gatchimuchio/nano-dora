# SPDX-License-Identifier: Apache-2.0
"""Synthetic checks of general physical and finite systems, never corpus rows."""
import math,unittest
from nanodora.engineering_system_models import find_engineering_system_models as eng
from nanodora.finite_system_models import find_finite_system_models as fs
from nanodora.scientific import _expansion_proof

class EngineeringAndFiniteSystems(unittest.TestCase):
    def check(self,f,q,x):
        vals=(x*.6,x,x*1.4) if x else (-1.,0.,1.)
        c=tuple(f"{a:.11g}" for a in vals)
        p=f(q,c)
        self.assertEqual(len(p),1,(q,c,p))
        self.assertEqual(p[0][0],1)
        self.assertTrue(math.isclose(p[0][2],x,rel_tol=1e-9,abs_tol=1e-30),(q,p,x))
        self.assertEqual(f(q,(c[1],c[0],c[2])),((0,*p[0][1:]),))
        self.assertEqual(f(q,(c[1],c[1],c[0])),())
        self.assertIsNotNone(_expansion_proof(q,c,readers=((f,"synthetic"),),verify_order=True))

    def test_engineering(self):
        cases=[
          ("Ideal first order RC low pass filter with R=1 kohm, C=1 uF, f=100 Hz. Find gain.",1/math.hypot(1,.2*math.pi)),
          ("Ideal first order RC high pass filter with R=1 kohm, C=1 uF, f=100 Hz. Find phase shift in rad.",math.atan2(1,.2*math.pi)),
          ("Ideal first order RL low pass filter with R=100 ohm, L=0.1 H, f=100 Hz. Find voltage gain.",1/math.hypot(1,.2*math.pi)),
          ("Ideal first order RL high pass filter with R=100 ohm, L=0.1 H, f=100 Hz. Find voltage gain.",.2*math.pi/math.hypot(1,.2*math.pi)),
          ("Ideal series RLC band pass filter output across resistor with R=10 ohm, L=0.1 H, C=100 uF, f=50 Hz. Find gain.",10/math.hypot(10,10*math.pi-100/math.pi)),
          ("Ideal series RLC resistive-response bandwidth with R=10 ohm, L=0.1 H, C=100 uF. Find bandwidth in Hz.",50/math.pi),
          ("Ideal unsaturated inverting op amp with Rin=10 kohm, Rf=30 kohm, Vin=1 V. Find output voltage in V.",-3),
          ("Ideal unsaturated noninverting op amp with Rg=10 kohm, Rf=30 kohm, Vin=1 V. Find output voltage in V.",4),
          ("Ideal transformer with resistive secondary load with Np=100, Ns=50, Vp=20 V, R=10 ohm. Find reflected primary resistance in ohm.",40),
          ("Static scalar negative feedback with no dynamic elements with A=10, beta=0.2. Find voltage gain.",10/3),
          ("Voltage amplitude ratio in decibels with ratio=100. Find decibel gain.",40),
          ("Matched Johnson thermal noise power with T=300 K, B=1 MHz. Find noise power in W.",1.380649e-23*300*1e6),
          ("Steady sinusoidally driven linear viscously damped mechanical oscillator with m=1 kg, k=10 N/m, b=2 N s/m, omega=2 rad/s, F0=1 N. Find response amplitude in m.",1/math.sqrt(52)),
          ("Mass spring damper displacement resonance with m=1 kg, k=10 N/m, b=2 N s/m. Find resonant angular frequency in rad/s.",math.sqrt(8)),
          ("Canonical unity gain underdamped second order unit step response with zeta=0.5, omega_n=2 rad/s. Find overshoot fraction.",math.exp(-math.pi/math.sqrt(3))),
          ("Uniform cantilever beam with transverse tip point load with E=10 Pa, I=2 m^4, L=3 m, F=4 N. Find tip deflection in m.",1.8),
          ("Uniform small deflection simply supported beam midpoint point load with E=10 Pa, I=2 m^4, L=3 m, F=4 N. Find midpoint deflection in m.",.1125),
          ("Elementary pure beam bending model with I=2 m^4, M=6 N m, c=5 m. Find outer fiber stress magnitude in Pa.",15),
          ("Solid round shaft Saint Venant torsion with T=2 N m, r=1 m, L=3 m, G=4 Pa. Find twist angle in rad.",3/math.pi),
          ("Steady incompressible flow hydraulic head power with rho=1000 kg/m^3, g=10 m/s^2, h=5 m, Q=0.01 m^3/s. Find hydraulic power in W.",500),
          ("Steady pump hydraulic efficiency model with rho=1000 kg/m^3, g=10 m/s^2, h=5 m, Q=0.01 m^3/s, eta=0.5. Find shaft input power in W.",1000),
          ("Darcy Weisbach major head loss in straight uniform pipe with f=0.02, L=20 m, D=0.1 m, v=2 m/s, g=10 m/s^2. Find head loss in m.",.8),
          ("Malus law for ideal linear polarizer with I=20 W/m^2, angle=60 deg. Find output intensity in W/m^2.",5),
          ("Two perfectly coherent equal polarization optical beams with I1=1 W/m^2, I2=4 W/m^2, phi=180 deg. Find resultant intensity in W/m^2.",1),
          ("Paraxial TEM00 Gaussian beam in vacuum with w0=1 mm, lambda=500 nm, z=0 m. Find beam radius in m.",.001),
        ]
        for q,x in cases:
            with self.subTest(q=q):self.check(eng,q,x)
    def test_finite_systems(self):
        cases=[
          ("Finite linear state space controllability model with state matrix=[0,1;0,0]; input matrix=[0;1]. Find controllability rank.",2),
          ("Finite linear state space observability model with state matrix=[0,1;0,0]; output matrix=[0,1]. Find unobservable state dimension.",1),
          ("Discrete time affine state space evolution with state matrix=[1,1;0,1]; initial state=[0,1]; constant additive state increment=[1,0]; step count=3. Find final state component 1.",6),
          ("Real continuous time characteristic polynomial with coefficients in descending powers=[1,6,11,6]. Find number of right half plane roots.",0),
          ("Real continuous time characteristic polynomial with coefficients in descending powers=[1,1,-2]. Find number of right half plane roots.",1),
          ("Continuous time rational transfer function frequency response with numerator coefficients in descending powers=[2]; denominator coefficients in descending powers=[1,1]; angular frequency in radians per second=1. Find imaginary part.",-1),
          ("Causal linear discrete time filter with zero initial conditions with numerator coefficients in increasing delay order=[1]; denominator coefficients in increasing delay order=[1,-0.5]; input samples=[1,1,1]. Find output sample 2.",1.75),
          ("Unnormalized forward discrete Fourier transform with time samples=[0,1,0,-1]; frequency bin=1. Find imaginary part.",-2),
          ("Finite real aperiodic signal cross correlation with first signal samples=[1,2,3]; second signal samples=[4,5,6]; signed lag=1. Find cross correlation sum.",17),
          ("Uniform sampled time signal finite difference with sample values=[0,1,4,9]; sample interval=1; sample index=2. Find central second difference derivative.",2),
        ]
        for q,x in cases:
            with self.subTest(q=q):self.check(fs,q,x)
    def test_refusals(self):
        for f,q in (
          (eng,"Ideal first order RC low pass filter with R=1 kg, C=1 uF, f=100 Hz. Find gain."),
          (eng,"Ideal first order RC low pass filter with R=10 ohm, C=1 uF, f=100 Hz, f=200 Hz. Find gain."),
          (eng,"Canonical unity gain underdamped second order unit step response with zeta=1.5, omega_n=2 rad/s. Find overshoot fraction."),
          (eng,"Mass spring damper displacement resonance with m=1 kg, k=1 N/m, b=10 N s/m. Find resonant angular frequency in rad/s."),
          (eng,"Steady pump hydraulic efficiency model with rho=1000 kg/m^3, g=10 m/s^2, h=5 m, Q=0.01 m^3/s, eta=0. Find shaft input power in W."),
          (fs,"Finite linear state space controllability model with state matrix=[0,1;0,0]; input matrix=[1]. Find controllability rank."),
          (fs,"Real continuous time characteristic polynomial with coefficients in descending powers=[1,0,1]. Find number of right half plane roots."),
          (fs,"Real continuous time characteristic polynomial with coefficients in descending powers=[1,0,0]. Find number of right half plane roots."),
          (fs,"Causal linear discrete time filter with zero initial conditions with numerator coefficients in increasing delay order=[1]; denominator coefficients in increasing delay order=[0,1]; input samples=[1,1,1]. Find output sample 2."),
          (fs,"Unnormalized forward discrete Fourier transform with time samples=[0,1,0,-1]; frequency bin=9. Find imaginary part."),
        ):self.assertEqual(f(q,("0","1","2")),(),q)
if __name__=="__main__":unittest.main()

class PublicEngineeringR26(unittest.TestCase):
    def test_public_api(self):
        from nanodora import 判断
        cases=[
        ("Ideal unsaturated inverting op amp with Rin=10 kohm, Rf=30 kohm, Vin=1 V. Find output voltage in V.",("-3","-2","3")),
        ("Finite linear state space controllability model with state matrix=[0,1;0,0]; input matrix=[0;1]. Find controllability rank.",("2","1","0")),
        ("Cohort life table: ages=[0,2], survivorship=[1,0.5], fecundity=[0,4]. Find net reproductive rate.",("2","1","4")),
        ("Reaction energy landscape: state free energies=[1 kJ/mol,3 kJ/mol,-1 kJ/mol]; transition state free energies=[5 kJ/mol,7 kJ/mol]. Find number of intermediates.",("1","2","3")),
        ]
        for q,c in cases:
            with self.subTest(q=q):
                for choices in (c,c[::-1]):
                    result=判断({"問い":q,"候補":list(choices)},科学モジュール=True)
                    self.assertEqual(result["状態"],"COMMIT",result)
                    self.assertEqual(result["採用"]["本文"],c[0],result)
