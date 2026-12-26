# SPDX-License-Identifier: Apache-2.0
from test_mmlu_r31q_first import QuantCases
from mmlu_r31q_rotation_energy import infer as rot
from mmlu_r31q_elastic_failure import infer as elastic
from mmlu_r31q_ideal_cycles import infer as cycle
from mmlu_r31q_thermal_radiation import infer as rad
from mmlu_r31q_acoustic_field import infer as acoustic
from mmlu_r31q_spacetime import infer as relat
from mmlu_r31q_optical_system import infer as light
from mmlu_r31q_electrostatic_layers import infer as electro
from mmlu_r31q_magnetic_circuit import infer as mag
from mmlu_r31q_crystal_composite import infer as crystal

class SecondQuantWave(QuantCases):
    def test_rotation(self):
        q="Rigid assembly of point masses rotating about a fixed axis: point masses in kilograms=[2,3];perpendicular distances from axis in meters=[1,2];signed angular velocity=2 rad/s. Find "
        self.check(rot,q+"moment of inertia in kilogram square meters","14","8","28")
        self.check(rot,q+"angular momentum about the axis in kilogram square meters per second","28","14","56")
        self.check(rot,q+"rotational kinetic energy in joules","28 J","14 J","56 J")
        self.check(rot,"Parallel axis theorem for a rigid body and a shifted parallel axis: centroidal moment of inertia=2 kg m^2;mass=3 kg;axis separation=2 m. Find shifted moment of inertia in kilogram square meters","14","8","12")
        q="Rigid body rolling without slipping from rest down a lossless height drop: mass=2 kg;rolling radius=1 m;central moment of inertia=2 kg m^2;vertical drop=4 m;gravitational acceleration=4 m/s^2. Find "
        self.check(rot,q+"final translational speed","4 m/s","8 m/s","2 m/s")
        self.check(rot,q+"final angular speed","4 rad/s","8 rad/s","2 rad/s")
        q="Fixed-axis rigid body accelerated by constant net torque: moment of inertia=2 kg m^2;initial signed angular velocity=1 rad/s;signed torque=4 n m;elapsed time=3 s. Find "
        self.check(rot,q+"final signed angular velocity","7 rad/s","6 rad/s","4 rad/s")
        self.check(rot,q+"net rotational work","48 J","24 J","49 J")
    def test_elastic(self):
        self.check(elastic,"Ideal slender elastic column governed by Euler buckling: Young's modulus=100 pa;second moment of area=1 m^4;column length=2 m;effective length factor=1. Find critical buckling load in newtons","246.74 N","25 N","157.08 N")
        self.check(elastic,"Linear modified Goodman fatigue criterion for tensile mean stress: alternating stress=100 MPa;mean stress=100 MPa;endurance strength=200 MPa;ultimate tensile strength=400 MPa. Find fatigue safety factor","4/3","2","3/4")
        self.check(elastic,"Linear Soderberg fatigue criterion for tensile mean stress: alternating stress=100 MPa;mean stress=100 MPa;endurance strength=200 MPa;yield strength=300 MPa. Find fatigue safety factor","6/5","2","5/6")
        self.check(elastic,"Ideal linear elastic mode I crack with specified geometric correction: fracture toughness=10 MPa sqrt(m);remote tensile stress=20 MPa;geometry factor=1. Find critical crack half-length in meters","0.07958 m","0.25 m","0.0250 m")
    def test_cycle(self):
        self.check(cycle,"Cold-air-standard ideal Otto cycle with constant specific heats: compression ratio=4;gamma=2. Find thermal efficiency","75%","50%","25%")
        self.check(cycle,"Cold-air-standard ideal Diesel cycle with constant specific heats: compression ratio=4;cutoff ratio=2;gamma=2. Find thermal efficiency","62.5%","75%","50%")
        self.check(cycle,"Simple ideal Brayton cycle with constant specific heats: pressure ratio=4;gamma=2. Find thermal efficiency","50%","75%","25%")
        q="Reversible refrigerator and heat pump operating between fixed absolute-temperature reservoirs: cold temperature=300 K;hot temperature=400 K. Find "
        self.check(cycle,q+"refrigerator coefficient of performance","3","4","1/4")
        self.check(cycle,q+"heat pump coefficient of performance","4","3","1/4")
    def test_radiation(self):
        q="Small diffuse gray surface entirely surrounded by a black isothermal enclosure: emissivity=50%;Stefan-Boltzmann constant in watts per square meter per kelvin to fourth=0.00000005;surface area=2 m^2;surface temperature=400 K;enclosure temperature=300 K. Find signed net outward thermal radiation power"
        self.check(rad,q,"875 W","1750 W","437.5 W")
        q="Two large parallel diffuse gray plates with unit view factor: first plate emissivity=50%;second plate emissivity=50%;Stefan-Boltzmann constant in watts per square meter per kelvin to fourth=0.00000005;plate area=2 m^2;first plate temperature=400 K;second plate temperature=300 K. Find signed net radiation power from first to second plate"
        self.check(rad,q,"1750/3 W","875 W","1750 W")
        self.check(rad,"Wien displacement relation for a blackbody spectrum per unit wavelength: displacement constant in micrometer kelvin=3000;absolute temperature=300 K. Find peak wavelength in micrometers","10 micrometers","100 micrometers","1 micrometers")
    def test_acoustic(self):
        q="Diffuse room acoustics model using Sabine reverberation: boundary areas in square meters=[10,20];boundary absorption coefficients=[1/5,1/2];room volume=120 m^3;Sabine constant in seconds per meter=0.16. Find "
        self.check(acoustic,q+"equivalent absorption area in square meters","12","30","5")
        self.check(acoustic,q+"RT60 reverberation decay time","1.6 seconds","2 seconds","0.8 seconds")
        self.check(acoustic,"Mutually incoherent sources with sound intensity levels relative to the same reference: sound intensity levels in decibels=[60,60]. Find combined sound intensity level","63.01 dB","120 dB","60 dB")
        q="Ideal isotropic sound source in free field without attenuation: acoustic power=100 W;target distance=2 m;reference distance=1 m. Find "
        self.check(acoustic,q+"sound intensity in watts per square meter at target distance","1.9894","3.9789","7.9577")
        self.check(acoustic,q+"sound intensity level change from reference to target distance","-6.0206 dB","-3.0103 dB","6.0206 dB")
    def test_spacetime(self):
        q="Special-relativistic Lorentz boost along positive x in units with c equal to one: initial time coordinate=5;initial spatial coordinate=3;signed boost speed as fraction of c=3/5. Find "
        self.check(relat,q+"transformed time coordinate","4","5","3")
        self.check(relat,q+"transformed spatial coordinate","0","3","4")
        self.check(relat,q+"invariant spacetime interval squared using time-positive signature","16","8","34")
        self.check(relat,"Collinear relativistic velocity transformation to a moving observer: particle velocity as signed fraction of c=4/5;observer velocity as signed fraction of c=3/5. Find observed velocity as signed fraction of c","5/13","1/5","1/2")
        q="Massive particle special-relativistic energy-momentum ratios: signed speed as fraction of c=3/5. Find "
        self.check(relat,q+"gamma","5/4","4/5","3/5")
        self.check(relat,q+"kinetic energy divided by rest energy","1/4","5/4","3/4")
        self.check(relat,q+"signed momentum multiplied by c divided by rest energy","3/4","5/4","1/4")
        self.assertIsNone(relat(q.replace("3/5","1")+"gamma",("1","2")))
    def test_optical(self):
        q="Ideal sequential linear polarizers with initially unpolarized light: incident irradiance=100;polarizer axis angles in degrees in traversal order=[0,45,90]. Find transmitted irradiance"
        self.check(light,q,"12.5","25","0")
        self.check(light,q.replace("initially unpolarized light","incident polarization aligned to first axis"),"25","12.5","0")
        q="Bragg diffraction from parallel planes at specified order: diffraction order=1;wavelength in nanometers=1;plane spacing in nanometers=1. Find "
        self.check(light,q+"glancing Bragg angle in degrees","30 degrees","60 degrees","90 degrees")
        self.check(light,q+"detector scattering angle in degrees","60 degrees","30 degrees","90 degrees")
        self.check(light,"Michelson interferometer in vacuum with a single translating mirror: counted fringes=20;wavelength in nanometers=500. Find mirror displacement in nanometers","5000 nanometers","10000 nanometers","20000 nanometers")
    def test_electrostatic(self):
        q="Parallel plate capacitor with uniform-area dielectric layers stacked in field direction and negligible fringing: plate area=1 m^2;layer thicknesses in meters=[1,2];layer absolute permittivities in farads per meter=[1,2];applied voltage=4 V. Find "
        self.check(electro,q+"equivalent capacitance in farads","1/2 farads","2 farads","4 farads")
        self.check(electro,q+"plate charge in coulombs","2 coulombs","4 coulombs","8 coulombs")
        self.check(electro,q+"electrostatic energy in joules","4 joules","8 joules","2 joules")
        self.check(electro,q+"individual layer voltage drops in field direction","[2,2]","[1,3]","[3,1]")
        q="Ideal disconnected capacitor fully filled afterward with a linear dielectric: initial capacitance=2 F;initial voltage magnitude=4 V;dielectric relative permittivity=4. Find "
        self.check(electro,q+"final voltage magnitude","1 V","2 V","4 V")
        self.check(electro,q+"final stored energy","4 J","16 J","64 J")
        q="Ideal capacitor held at constant voltage and fully filled afterward with a linear dielectric: initial capacitance=2 F;voltage magnitude=4 V;dielectric relative permittivity=4. Find "
        self.check(electro,q+"final stored energy","64 J","16 J","4 J")
        self.check(electro,q+"final charge magnitude","32 coulombs","8 coulombs","4 coulombs")
    def test_magnetic(self):
        q="Linear series magnetic circuit with uniform flux and negligible leakage and fringing: segment lengths in meters=[1,2];segment areas in square meters=[1,2];segment absolute permeabilities in henries per meter=[1,1];coil turns=4;coil current=2 A. Find "
        self.check(mag,q+"total magnetic reluctance","2","1","4")
        self.check(mag,q+"magnetic flux in webers","4 webers","8 webers","2 webers")
        self.check(mag,q+"coil inductance in henries","8 henries","4 henries","16 henries")
        self.check(mag,q+"stored magnetic field energy","16 joules","8 joules","4 joules")
        self.check(mag,q+"segment flux densities in tesla","[4,2]","[2,4]","[4,4]")
        q="Lossless ideal transformer with primary measurements and no magnetizing current: primary turns=100;secondary turns=50;primary RMS voltage=100 V;primary RMS current=2 A. Find "
        self.check(mag,q+"secondary RMS voltage","50 V","200 V","100 V")
        self.check(mag,q+"secondary RMS current","4 A","1 A","2 A")
    def test_crystal(self):
        self.check(crystal,"Cubic crystal with given lattice parameter and Miller indices: lattice parameter in nanometers=3;Miller h=2;Miller k=2;Miller l=1. Find interplanar spacing in nanometers","1 nanometers","3 nanometers","1/3 nanometers")
        self.check(crystal,"Cubic crystal density with cell mass computed from molar mass: cell edge in nanometers=0.4;formula units per cell=4;molar mass in grams per mole=60;Avogadro constant in units of 10^23 per mole=6. Find theoretical density in grams per cubic centimeter","6.25","3.125","62.5")
        q="Ideal multiphase composite with prescribed phase volume fractions and moduli: phase volume fractions=[1/2,1/2];phase Young moduli in gigapascals=[3,6]. Find "
        self.check(crystal,q+"Voigt isostrain modulus in gigapascals","4.5 gigapascals","4 gigapascals","6 gigapascals")
        self.check(crystal,q+"Reuss isostress modulus in gigapascals","4 gigapascals","4.5 gigapascals","6 gigapascals")
        self.check(crystal,"Composite phase mass fractions from volume fractions and densities: phase volume fractions=[1/4,3/4];phase densities in common units=[4,2];target phase index starting at one=1. Find target phase mass fraction","40%","25%","60%")
if __name__=="__main__":
    import unittest;unittest.main()
