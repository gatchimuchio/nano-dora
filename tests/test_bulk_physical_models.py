# SPDX-License-Identifier: Apache-2.0
"""Independent synthetic oracle checks, no benchmark questions or diagnostics."""
import math
import unittest

from nanodora.thermodynamic_process_models import find_thermodynamic_process_models
from nanodora.quantum_statistical_models import find_quantum_statistical_models
from nanodora.advanced_wave_plasma_models import find_advanced_wave_plasma_models
from nanodora.multi_state_dynamics import find_multi_state_dynamics
from nanodora.scientific import _expansion_proof

R=8.31446261815324
k=1.380649e-23
h=6.62607015e-34
c=299792458.
e=1.602176634e-19
me=9.1093837139e-31
eps=8.8541878188e-12
hbar=h/(2*math.pi)

class BulkPhysicalModels(unittest.TestCase):
    def check(self,reader,question,expected,display_scale=1.):
        # Generate numerical distractors independently of the solver. Test
        # permutation invariance and trace provenance for every model scenario.
        v=expected/display_scale
        vals=[v*.65,v,v*1.35] if v else [-1.,0.,1.]
        choices=[f"{n:.10g}" for n in vals]
        got=reader(question,choices)
        self.assertEqual(len(got),1,(question,choices,got))
        self.assertEqual(got[0][0],1,(question,got))
        self.assertTrue(math.isclose(got[0][2],expected,rel_tol=1e-8,abs_tol=1e-30),(question,got,expected))
        self.assertGreaterEqual(len(got[0][-1]),3)
        proof=_expansion_proof(question,tuple(choices),readers=((reader,"bulk-scientific"),),verify_order=True)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index,proof.law,proof.value,proof.unit),got[0][:4])
        got2=reader(question,[choices[1],choices[2],choices[0]])
        self.assertEqual(len(got2),1,(question,got2))
        self.assertEqual(got2[0][0],0)
        self.assertEqual(got2[0][1:4],got[0][1:4])
        self.assertEqual(reader(question,[choices[1],choices[1],choices[0]]),())

    def test_thermo_processes(self):
        f=find_thermodynamic_process_models
        cases=[
         ("A reversible isothermal ideal gas process with n=1 mol, T=300 K, V1=10 L, V2=20 L. Find work done by gas in J.",R*300*math.log(2)),
         ("A reversible isothermal ideal gas process with n=1 mol, T=300 K, V1=20 L, V2=10 L. Find heat into gas in J.",-R*300*math.log(2)),
         ("A reversible isothermal ideal gas process with n=2 mol, T=250 K, V1=10 L, V2=20 L. Find entropy change in J/K.",2*R*math.log(2)),
         ("An isochoric ideal gas process with n=2 mol, Cv=12 J/mol/K, T1=300 K, T2=350 K. Find heat into gas in J.",1200.),
         ("An isochoric ideal gas process with n=2 mol, Cv=12 J/mol/K, T1=300 K, T2=350 K. Find work done by gas in J.",0.),
         ("An isobaric ideal gas process with n=2 mol, Cv=12 J/mol/K, T1=350 K, T2=300 K. Find heat into gas in J.",-100*(12+R)),
         ("An isobaric ideal gas process with n=1 mol, Cv=20 J/mol/K, T1=100 K, T2=200 K. Find entropy change in J/K.",(20+R)*math.log(2)),
         ("A reversible adiabatic ideal gas process with n=2 mol, gamma=1.5, T1=300 K, V1=4 L, V2=1 L. Find final temperature in K.",600.),
         ("A reversible adiabatic ideal gas process with n=2 mol, gamma=1.5, T1=300 K, V1=4 L, V2=1 L. Find work done by gas in J.",-1200*R),
         ("A polytropic gas process with P1=100 kPa, V1=1 L, V2=2 L, k=2. Find work done by gas in J.",50.),
         ("A polytropic gas process with P1=100 kPa, V1=1 L, V2=2 L, k=1. Find work done by gas in J.",100*math.log(2)),
         ("A Carnot engine with Th=600 K, Tc=300 K. Find efficiency.",.5),
         ("A Carnot refrigerator with Th=400 K, Tc=300 K. Find COP.",3.),
         ("A Carnot heat pump with Th=400 K, Tc=300 K. Find COP.",4.),
         ("An ideal Otto cycle with r=4, gamma=1.5. Find efficiency.",.5),
         ("An ideal Diesel cycle with r=16, gamma=1.5, rho=4. Find efficiency.",1-7/18),
         ("An ideal Brayton cycle with rp=8, gamma=1.5. Find efficiency.",.5),
         ("A van der Waals gas with n=1 mol, T=300 K, V=10 L, a=0.36 Pa m^6/mol^2, b=0.00004 m^3/mol. Find pressure in Pa.",R*300/.00996-3600),
         ("A Clausius-Clapeyron vapor equilibrium with P1=100 kPa, T1=300 K, T2=400 K, H=8.31446261815324 kJ/mol. Find final vapor pressure in Pa.",1e5*math.exp(1000*(1/300-1/400))),
         ("A binary ideal gas mixture with n1=1 mol, n2=3 mol, T=300 K, V=2 L. Find total pressure in Pa.",4*R*300/.002),
         ("A binary ideal gas mixture with n1=1 mol, n2=3 mol, T=300 K, V=2 L. Find first mole fraction.",.25),
        ]
        for question,result in cases:
            with self.subTest(question=question):self.check(f,question,result)

    def test_quantum_statistical(self):
        f=find_quantum_statistical_models
        pf=hbar*(3*math.pi**2*1e28)**(1/3)
        ef=pf**2/(2*me)
        mu=e*hbar/(2*me)
        reduced=me/(1+me/1.67e-27)
        hyd=-reduced*e**4/(2*(4*math.pi*eps*hbar)**2)
        x=h*1e13/(k*300)
        cases=[
         ("An LS coupling spin orbit model has L=1, S=0.5, J=0.5, A=2 eV. Find spin orbit energy in eV.",-2*e,e),
         ("An LS-coupled atomic level has L=1, S=0.5, J=1.5. Find Lande factor.",4/3),
         ("An LS-coupled atomic level has L=1, S=0.5, J=1.5. Find magnetic degeneracy.",4.),
         ("A weak field LS Zeeman model has L=1, S=0.5, J=1.5, mJ=-0.5, B=1 T. Find energy shift in J.",-2*mu/3),
         ("A nonrelativistic zero temperature spin one-half Fermi gas with n=1e28 m^-3, m=9.1093837139e-31 kg. Find Fermi energy in J.",ef),
         ("A nonrelativistic zero temperature spin one-half Fermi gas with n=1e28 m^-3, m=9.1093837139e-31 kg. Find pressure in Pa.",.4*1e28*ef),
         ("A Fermi-Dirac occupation model has E=0.2 eV, mu=0.2 eV, T=100 K. Find occupation.",.5),
         ("A Bose-Einstein occupation model has E=0.01 eV, mu=0 eV, T=300 K. Find mean occupation.",1/math.expm1(.01*e/(k*300))),
         ("A thermal photon mode has f=1e13 Hz, T=300 K. Find mean photon number.",1/math.expm1(x)),
         ("A blackbody photon gas has T=300 K. Find radiation pressure in Pa.",math.pi**2/45*(k*300)**4/(hbar*c)**3),
         ("A reduced mass hydrogenic ion model with Z=1, M=1.67e-27 kg, n=2. Find level energy in J.",hyd/4),
         ("A hydrogenic reduced mass transition with Z=1, M=1.67e-27 kg, ni=3, nf=2. Find photon wavelength in m.",h*c/abs(hyd/9-hyd/4)),
         ("A quantum harmonic oscillator level with f=1e12 Hz, n=3. Find level energy in J.",3.5*h*1e12),
         ("An Einstein solid heat capacity model with f=1e13 Hz, T=300 K, N=100. Find heat capacity in J/K.",300*k*x*x*math.exp(-x)/(1-math.exp(-x))**2),
         ("A noninteracting spin one-half paramagnet with mu=9.274e-24 A m^2, B=2 T, T=1 K, n=1e20 m^-3. Find spin polarization.",math.tanh(9.274e-24*2/k)),
        ]
        for question,result,*scale in cases:
            with self.subTest(question=question):self.check(f,question,result,*scale)

    def test_wave_plasma_elastic(self):
        f=find_advanced_wave_plasma_models
        wp=math.sqrt(1e16*e*e/(eps*me))
        cases=[
         ("An oblique incidence diffraction grating in vacuum with wavelength=250 nm, grating spacing=1 um, m=1, incidence angle=30 deg. Find diffraction angle in deg.",math.asin(.75),math.pi/180),
         ("A diffraction limited circular aperture with wavelength=500 nm, D=1 m. Find angular resolution in rad.",1.22*500e-9),
         ("A normal incidence thin film with one phase reversal has n=1.5, wavelength=600 nm, m=0. Find constructive thickness in nm.",100e-9,1e-9),
         ("A thin film with equal reflection phases has n=1.5, wavelength=600 nm, m=1. Find constructive thickness in nm.",200e-9,1e-9),
         ("A lossless Fabry-Perot cavity has n=1.5, L=0.1 m, R=0.8. Find free spectral range in Hz.",c/.3),
         ("A lossless Fabry-Perot cavity has n=1.5, L=0.1 m, R=0.8. Find finesse.",math.pi/(2*math.asin(.2/(2*math.sqrt(.8))))),
         ("An electron Debye screening with n=1e16 m^-3, T=300 K. Find Debye length in m.",math.sqrt(eps*k*300/(1e16*e*e))),
         ("A cold unmagnetized electron plasma with n=1e16 m^-3. Find plasma frequency in Hz.",wp/(2*math.pi)),
         ("A cold plasma electromagnetic wave with n=1e16 m^-3, f=2e9 Hz. Find group velocity in m/s.",c*math.sqrt(1-(wp/(2*math.pi*2e9))**2)),
         ("A relativistic charged particle magnetic helix with m=2e-26 kg, q=1.6e-19 C, B=1 T, v_perp=89937737.4 m/s, v_parallel=119916983.2 m/s. Find helix radius in m.",89937737.4*2e-26/(1.6e-19*math.sqrt(.75))),
         ("A Compton scattering on a stationary electron with wavelength=0.01 nm, scattering angle=90 deg. Find scattered wavelength in m.",1e-11+h/(me*c)),
         ("A photoelectric surface model with wavelength=400 nm, work function=2 eV. Find stopping potential in V.",h*c/(400e-9)/e-2),
         ("A circular capillary equilibrium with rho=1000 kg/m^3, r=1 mm, gamma=0.072 N/m, theta=60 deg, g=10 m/s^2. Find height in m.",.0072),
         ("A spherical droplet Laplace pressure with r=1 mm, gamma=0.072 N/m. Find overpressure in Pa.",144.),
         ("A spherical soap bubble Laplace pressure with r=1 mm, gamma=0.072 N/m. Find overpressure in Pa.",288.),
         ("An isotropic elastic wave medium with rho=1000 kg/m^3, K=6 MPa, G=3 MPa. Find P wave speed in m/s.",100.),
         ("An Euler elastic column buckling model with E=200 GPa, I=1e-8 m^4, K=1, L=2 m. Find critical load in N.",math.pi**2*500),
         ("A two masses with wall springs and coupling spring with m1=1 kg, m2=1 kg, k1=4 N/m, k2=4 N/m, kc=6 N/m. Find upper angular frequency in rad/s.",4.),
         ("A two masses with wall springs and coupling spring with m1=1 kg, m2=1 kg, k1=4 N/m, k2=4 N/m, kc=6 N/m. Find lower angular frequency in rad/s.",2.),
        ]
        for question,result,*scale in cases:
            with self.subTest(question=question):self.check(f,question,result,*scale)

    def test_states(self):
        f=find_multi_state_dynamics
        cases=[
         ("A linear autonomous state model has rate matrix in 1/s=[[-1,1],[0,-1]]; source vector in 1/s=[0,0]; initial state=[0,1]; elapsed time=1 s. Find component 1.",math.exp(-1)),
         ("A linear autonomous state model has rate matrix in 1/s=[[-2]]; source vector in 1/s=[4]; initial state=[0]; elapsed time=1 s. Find component 1.",2*(1-math.exp(-2))),
         ("A linear autonomous state model has rate matrix in 1/s=[[0]]; source vector in 1/s=[3]; initial state=[2]; elapsed time=2 s. Find component 1.",8.),
         ("An affine linear discrete state model has transition matrix=[[2]]; source vector=[1]; initial state=[1]; steps=3. Find component 1.",15.),
         ("A finite discrete Markov chain has transition matrix=[[0.5,0.5],[0.25,0.75]]; initial distribution=[1,0]; steps=2. Find probability of state 1.",.375),
         ("A finite continuous-time Markov chain has generator matrix in 1/s=[[-2,2],[1,-1]]; initial distribution=[1,0]; elapsed time=1 s. Find probability of state 2.",(2/3)*(1-math.exp(-3))),
         ("A finite continuous-time Markov chain has generator matrix in 1/s=[[-2,2],[1,-1]]; initial distribution=[1,0]; elapsed time=0 s. Find probability of state 2.",0.),
        ]
        for question,result in cases:
            with self.subTest(question=question):self.check(f,question,result)

    def test_adversarial_rejection(self):
        cases=[
         (find_thermodynamic_process_models,"A Carnot engine with Th=300 K, Tc=600 K. Find efficiency."),
         (find_thermodynamic_process_models,"A Carnot engine with Th=300 K, Tc=300 K. Find efficiency."),
         (find_thermodynamic_process_models,"An ideal Diesel cycle with r=4, gamma=1.5, rho=5. Find efficiency."),
         (find_thermodynamic_process_models,"A reversible adiabatic ideal gas process with n=2 mol, gamma=1, T1=300 K, V1=4 L, V2=1 L. Find heat into gas in J."),
         (find_thermodynamic_process_models,"A Carnot engine with Th=600 K, Tc=300 K, Th=500 K. Find efficiency."),
         (find_quantum_statistical_models,"An LS-coupled atomic level has L=1, S=0.5, J=2.5. Find Lande factor."),
         (find_quantum_statistical_models,"An LS-coupled atomic level has L=0, S=0, J=0. Find Lande factor."),
         (find_quantum_statistical_models,"A Bose-Einstein occupation model has E=0 eV, mu=0 eV, T=300 K. Find mean occupation."),
         (find_quantum_statistical_models,"A quantum harmonic oscillator level with f=1e12 Hz, n=0.25. Find level energy in J."),
         (find_advanced_wave_plasma_models,"An oblique incidence diffraction grating in vacuum with wavelength=500 nm, grating spacing=100 nm, m=1, incidence angle=0 deg. Find diffraction angle in rad."),
         (find_advanced_wave_plasma_models,"A normal incidence thin film with one phase reversal has n=1.5, wavelength=600 nm, m=0.5. Find constructive thickness in nm."),
         (find_advanced_wave_plasma_models,"A cold plasma electromagnetic wave with n=1e16 m^-3, f=1 Hz. Find group velocity in m/s."),
         (find_advanced_wave_plasma_models,"A photoelectric surface model with wavelength=1000 nm, work function=2 eV. Find stopping potential in V."),
         (find_multi_state_dynamics,"A finite discrete Markov chain has transition matrix=[[0.5,0.7],[0.25,0.75]]; initial distribution=[1,0]; steps=2. Find probability of state 1."),
         (find_multi_state_dynamics,"A finite continuous-time Markov chain has generator matrix in 1/s=[[-2,2],[-1,1]]; initial distribution=[1,0]; elapsed time=1 s. Find probability of state 2."),
         (find_multi_state_dynamics,"A linear autonomous state model has rate matrix in 1/s=[[1,2],[0,1]]; source vector in 1/s=[0,0]; initial state=[1]; elapsed time=1 s. Find component 1."),
         (find_multi_state_dynamics,"An affine linear discrete state model has transition matrix=[[1]]; source vector=[1]; initial state=[1]; steps=-3. Find component 1."),
         (find_multi_state_dynamics,"A linear autonomous state model has rate matrix in 1/s=[[NaN]]; source vector in 1/s=[0]; initial state=[1]; elapsed time=1 s. Find component 1."),
         (find_multi_state_dynamics,"A linear autonomous state model has rate matrix in 1/s=[[1]]; source vector in 1/s=[0]; initial state=[1]; elapsed time=100 s. Find component 1."),
        ]
        for f,question in cases:
            with self.subTest(question=question):self.assertEqual(f(question,["0","0.5","1","2"]),())

if __name__=="__main__":unittest.main()
