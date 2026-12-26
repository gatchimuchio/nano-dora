# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic physics scenarios and direction-law boundaries."""
import math
import unittest
from nanodora.advanced_dynamics_models import find_advanced_dynamics_models as dyn
from nanodora.electromagnetic_material_models import find_electromagnetic_material_models as em
from nanodora.qualitative_physics_models import find_qualitative_physics_models as qual,_LAWS
from nanodora.scientific import _expansion_proof

G=6.67430e-11; c=299792458.;R=8.31446261815324;k=1.380649e-23; e=1.602176634e-19
eps=8.8541878188e-12;mu=1.25663706127e-6;sig=5.670374419e-8

class ExtendedAdvancedPhysics(unittest.TestCase):
    def numeric(self,reader,q,expected):
        values=[expected*.7,expected,expected*1.3] if expected else [-1.,0.,1.]
        choices=[f"{v:.9g}" for v in values]
        p=reader(q,choices)
        self.assertEqual(len(p),1,(q,choices,p))
        self.assertEqual(p[0][0],1)
        self.assertTrue(math.isclose(p[0][2],expected,rel_tol=1e-8,abs_tol=1e-30),(q,p,expected))
        self.assertEqual(reader(q,choices[::-1]),((1,*p[0][1:]),))
        self.assertEqual(reader(q,[choices[1],choices[1],choices[0]]),())
        proof=_expansion_proof(q,tuple(choices),readers=((reader,"advanced"),),verify_order=True)
        self.assertIsNotNone(proof)

    def test_dynamics(self):
        cases=[
         ("An ideal simple pendulum with finite amplitude has L=1 m, g=10 m/s^2, angular amplitude=0 rad. Find period in s.",2*math.pi/math.sqrt(10)),
         ("An ideal simple pendulum with finite amplitude has L=1 m, g=10 m/s^2, angular amplitude=90 deg. Find period in s.",4*1.8540746773013719/math.sqrt(10)),
         ("A rigid body rolling without slipping down a fixed incline with m=1 kg, I=0.5 kg m^2, r=1 m, angle=30 deg, g=10 m/s^2. Find downhill acceleration in m/s^2.",10/3),
         ("A rigid body rolling without slipping on horizontal surface with m=2 kg, I=1 kg m^2, r=1 m, v=2 m/s. Find total kinetic energy in J.",6),
         ("A rapidly spinning ideal gyroscope under steady transverse torque with I=1 kg m^2, omega=100 rad/s, tau=10 N m. Find precession angular frequency in rad/s.",.1),
         ("A small angle physical pendulum with I=2 kg m^2, m=2 kg, g=10 m/s^2, d=0.5 m. Find period in s.",2*math.pi*math.sqrt(.2)),
         ("A parallel axis rigid body model with Icm=1 kg m^2, m=2 kg, d=3 m. Find displaced axis moment of inertia in kg m^2.",19),
         ("An ideal Newtonian Hohmann orbit transfer with M=5e24 kg, r1=1e7 m, r2=2e7 m. Find transfer time in s.",math.pi*math.sqrt((1.5e7)**3/(G*5e24))),
         ("An ideal nonrelativistic rocket with constant exhaust speed has m1=4 kg, m2=2 kg, ve=1000 m/s. Find velocity increment in m/s.",1000*math.log(2)),
         ("An ideal relativistic rocket initially at rest has m1=4 kg, m2=2 kg, ve=1e8 m/s. Find final speed in m/s.",c*math.tanh(1e8*math.log(2)/c)),
         ("A Newtonian circular synchronous orbit has M=5e24 kg, T=1000 s. Find radius in m.",(G*5e24*1e6/(4*math.pi**2))**(1/3)),
         ("A Newtonian point mass tidal gradient has M=5e24 kg, r=1e7 m, ell=1 m. Find tidal acceleration in m/s^2.",2*G*5e24/1e21),
         ("Consider a stationary normal shock in calorically perfect ideal gas. Upstream Mach number is 2 and a heat capacity ratio of 1.4. What is the pressure ratio?",4.5),
         ("A rectangular channel hydraulic jump with v1=4 m/s, h1=1 m, g=10 m/s^2. Find downstream depth in m.",(.5*(math.sqrt(1+8*16/10)-1))),
         ("A rectangular open channel critical flow with q=10 m^2/s, g=10 m/s^2. Find critical depth in m.",10**(1/3)),
         ("A Torricelli tank emptying with small outlet with A=1 m^2, a=0.01 m^2, h=5 m, g=10 m/s^2. Find emptying time in s.",100),
         ("An isolated thermal contact between two bodies with C1=100 J/K, C2=200 J/K, T1=300 K, T2=600 K. Find equilibrium temperature in K.",500),
         ("An ideal Stirling engine with perfect regeneration with n=1 mol, Th=600 K, Tc=300 K, Vmin=1 L, Vmax=2 L. Find work output in J.",R*300*math.log(2)),
         ("A low temperature Debye solid with T=10 K, TD=200 K, n=2 mol. Find heat capacity in J/K.",12*math.pi**4/5*2*R*(.05)**3),
         ("A classical Maxwell Boltzmann gas speed distribution with T=300 K, m=5e-26 kg. Find mean speed in m/s.",math.sqrt(8*k*300/(math.pi*5e-26))),
         ("A classical Rutherford scattering from a fixed repulsive center has coupling=4e-21 J m, E=1e-18 J, scattering angle=180 deg. Find differential cross section in m^2.",1e-6),
        ]
        for q,v in cases:
            with self.subTest(q=q):self.numeric(dyn,q,v)

    def test_electromagnetic_material(self):
        cases=[
         ("A single carrier Hall bar with n=1e20 m^-3, q=-1e-19 C, I=2 A, B=1 T, t=0.01 m. Find Hall voltage in V.",-20),
         ("A single carrier Drude DC transport model with n=1e20 m^-3, q=1e-19 C, m=1e-30 kg, tau=1e-12 s. Find conductivity in S/m.",1),
         ("A single carrier Drude AC transport model with n=1e20 m^-3, q=1e-19 C, m=1e-30 kg, tau=1e-12 s, omega=1e12 rad/s. Find real conductivity in S/m.",.5),
         ("A lossless homogeneous dielectric coaxial transmission line with a=1 mm, b=2 mm, relative permittivity=4, relative permeability=1. Find characteristic impedance in ohm.",math.sqrt(mu/eps/4)*math.log(2)/(2*math.pi)),
         ("Consider a lossless transmission line with distributed parameters. It has 100 pF/m capacitance per unit length and an inductance per unit length of 400 nH/m. What is the characteristic impedance in ohm?",math.sqrt(400e-9/100e-12)),
         ("A lossless line with real resistive termination with Z0=50 ohm, ZL=150 ohm. Find voltage standing wave ratio.",3),
         ("A lossless quarter wave impedance transformer with Z0=50 ohm, ZL=200 ohm. Find transformer impedance in ohm.",100),
         ("A classical skin effect in a good conductor with frequency=1 MHz, relative permeability=1, conductivity=5.8e7 S/m. Find skin depth in m.",math.sqrt(2/(2*math.pi*1e6*mu*5.8e7))),
         ("An ideal mathematical electric point dipole in vacuum with p=1e-9 C m, r=1 m, polar angle=0 rad. Find potential in V.",1e-9/(4*math.pi*eps)),
         ("An ideal fully dielectric filled parallel plate capacitor with A=1 m^2, d=1 mm, relative permittivity=2, V=10 V. Find stored energy in J.",eps*2*100/(2*.001)),
         ("A sinusoidal plane electromagnetic wave in vacuum with E0=100 V/m. Find average intensity in W/m^2.",eps*c*10000/2),
         ("A normally incident radiation on opaque surface with intensity=300 W/m^2, reflectance=0.5. Find radiation pressure in Pa.",450/c),
         ("A diffuse gray surface in black radiative enclosure with emissivity=0.8, A=1 m^2, T=400 K, Ts=300 K. Find net outward radiative power in W.",.8*sig*(400**4-300**4)),
         ("An open circuit constant Seebeck coefficient thermoelectric model with S=1e-5 V/K, T1=300 K, T2=400 K. Find signed thermoelectric voltage in V.",.001),
         ("A degenerate electron Wiedemann Franz model with conductivity=1e6 S/m, T=300 K. Find electronic thermal conductivity in W/m/K.",math.pi**2/3*(k/e)**2*1e6*300),
         ("A single carrier uniform current drift model with n=1e20 m^-3, q=-1e-19 C, A=1 m^2, I=2 A. Find signed drift velocity in m/s.",-.2),
         ("A linear temperature coefficient resistance model with R1=10 ohm, T1=300 K, T2=350 K, alpha=0.002 K^-1. Find final resistance in ohm.",11),
         ("A crossed uniform perpendicular electric magnetic velocity selector with E=1000 V/m, B=0.1 T. Find selected speed in m/s.",10000),
        ]
        for q,v in cases:
            with self.subTest(q=q):self.numeric(em,q,v)

    def test_all_qualitative_laws(self):
        options=["increases","decreases","unchanged","cannot be determined"]
        for name,scope,formula,fields in _LAWS:
            # Exact generic independent law exponent sign, also invert from
            # target x1 to source x0; distinct target labels are mandatory.
            for target,source in ((0,1),(1,0)):
                a,b=fields[target][0][0],fields[source][0][0]
                q=f"For {scope.split('|')[0]}, what happens to {a} if {b} is doubled, while all other independent inputs remain fixed?"
                expect=0 if fields[target][1]*fields[source][1]<0 else 1
                p=qual(q,options)
                self.assertEqual(len(p),1,(q,p))
                self.assertEqual(p[0][0],expect,(q,p))
                self.assertEqual(qual(q,options[::-1]),((3-expect,*p[0][1:]),))
                self.assertEqual(qual(q,[options[expect],options[expect]]),())
        q="For an ideal gas law, if volume is doubled and temperature is doubled while all other independent quantities are fixed, how does pressure change?"
        self.assertEqual(qual(q,options)[0][0],2)
        q="For an ideal gas law, what happens to pressure when temperature increases and volume increases with all other parameters constant?"
        self.assertEqual(qual(q,options)[0][0],3)
        q="For an ideal gas law, what happens to pressure if volume increases by 50% and temperature increases by 50% while all other inputs unchanged?"
        self.assertEqual(qual(q,options)[0][0],2)
        q="For a Newtonian circular test particle orbit, what happens to orbital period if central mass is multiplied by 8 and orbital radius doubles while everything else remains fixed?"
        self.assertEqual(qual(q,options)[0][0],2)
        p=_expansion_proof(q,tuple(options),readers=((qual,"qualitative"),),verify_order=True)
        self.assertIsNotNone(p)

    def test_reject(self):
        cases=[
          (dyn,"A rectangular channel hydraulic jump with v1=1 m/s, h1=1 m, g=10 m/s^2. Find downstream depth in m."),
          (dyn,"A stationary normal shock in calorically perfect ideal gas with upstream Mach number=0.5, heat capacity ratio=1.4. Find temperature ratio."),
          (dyn,"A low temperature Debye solid with T=150 K, TD=200 K, n=2 mol. Find heat capacity in J/K."),
          (dyn,"A Newtonian point mass tidal gradient with M=5e24 kg, r=1e7 m, ell=1e7 m. Find tidal acceleration in m/s^2."),
          (dyn,"A Torricelli tank emptying with small outlet with A=1 m^2, a=0.5 m^2, h=5 m, g=10 m/s^2. Find emptying time in s."),
          (em,"A single carrier Hall bar with n=1e20 m^-3, q=0 C, I=2 A, B=1 T, t=0.01 m. Find Hall voltage in V."),
          (em,"A lossless homogeneous dielectric coaxial transmission line with a=2 mm, b=1 mm, relative permittivity=4, relative permeability=1. Find characteristic impedance in ohm."),
          (em,"A diffuse gray surface in black radiative enclosure with emissivity=1.5, A=1 m^2, T=400 K, Ts=300 K. Find net outward radiative power in W."),
          (em,"A crossed uniform perpendicular electric magnetic velocity selector with E=1e12 V/m, B=0.1 T. Find selected speed in m/s."),
        ]
        for f,q in cases:
            with self.subTest(q=q):self.assertEqual(f(q,["0","1","10"]),())
        options=["increases","decreases","unchanged","cannot be determined"]
        template="For an ideal gas law, what happens to pressure if volume doubles, while all other independent inputs remain fixed?"
        for q in (template.replace(", while all other independent inputs remain fixed",""),
                  template.replace("volume doubles","pressure doubles"),
                  template.replace("volume doubles","volume doubles and volume halves"),
                  template.replace("volume doubles","unknown quantity doubles"),
                  template.replace("volume doubles","volume decreases by 120%"),
                  template.replace("volume doubles","volume doubles unless heated")):
            self.assertEqual(qual(q,options),(),q)
if __name__=="__main__":unittest.main()
