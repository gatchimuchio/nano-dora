# SPDX-License-Identifier: Apache-2.0
import math
import unittest

from nanodora.electromagnetic_models import find_electromagnetic_models as em
from nanodora.optical_astro_models import find_optical_astro_models as oa
from nanodora.quantum_dynamics_models import find_quantum_dynamics_models as qm
from nanodora.resistive_network import find_resistive_network as nodes


class ExtendedPhysicsTests(unittest.TestCase):
    def prove(self,reader,q,choices,expected):
        proposals=reader(q,tuple(choices))
        self.assertEqual(len(proposals),1,(q,proposals))
        proof=proposals[0]
        self.assertEqual(choices[proof[0]],expected,q)
        self.assertEqual(reader(q,tuple(reversed(choices))),((len(choices)-1-proof[0],*proof[1:]),))
        self.assertTrue(proof[4],q)

    def test_rlc_and_resonance(self):
        q="A series RLC circuit in sinusoidal steady state has resistance = 3 Ω, inductance = 0.01 H, capacitance = 0.001 F, frequency = 50 Hz and rms voltage = 12 V. "
        self.prove(em,q+"Calculate the impedance magnitude.",["2 Ω","4 Ω","3.0003 Ω","6 Ω"],"3.0003 Ω")
        self.prove(em,q+"Find the rms current.",["2 A","4.00 A","3 A","5 A"],"4.00 A")
        q="An ideal LC oscillator with inductance of 1 H and capacitance of 0.01 F. Determine the resonant frequency in Hz."
        self.prove(em,q,["1.592","10","20","6"],"1.592")

    def test_rc_rl_response(self):
        q="An ideal RC circuit charging from zero voltage has resistance = 2 Ω, capacitance = 1 F, elapsed time = 2 s and source voltage = 10 V. "
        for target,choices,expected in (
            ("capacitor voltage",["6.32 V","3.68 V","10 V","0 V"],"6.32 V"),
            ("signed charging current",["5 A","1.84 A","3.16 A","-1.84 A"],"1.84 A"),
            ("time constant",["2 s","1 s","0.5 s","4 s"],"2 s")):
            self.prove(em,q+"Find the "+target+".",choices,expected)
        q="An ideal RC discharge through a resistor has resistance = 2 Ω, capacitance = 1 F, duration = 2 s and initial voltage = 10 V. Find the signed current."
        self.prove(em,q,["-1.84 A","1.84 A","3.16 A","-3.16 A"],"-1.84 A")
        q="An ideal series RL circuit starting from zero current has resistance = 2 Ω, inductance = 4 H, time = 2 s and voltage = 10 V. Calculate the current."
        self.prove(em,q,["1.84 A","5 A","3.16 A","10 A"],"3.16 A")

    def test_flux_and_cyclotron(self):
        q="A flat coil in a uniform magnetic field has magnetic field = 2 T, turn area = 0.1 m^2, angle with area normal = 60 deg and turns = 10. Find the flux linkage."
        self.prove(em,q,["1 Wb","2 Wb","0.1 Wb","0 Wb"],"1 Wb")
        q="A coil with a change in flux per turn has turns = 10, flux change = -30 mWb and time interval = 0.1 s. Find the signed average induced emf."
        self.prove(em,q,["3 V","-3 V","30 V","0.3 V"],"3 V")
        q="A nonrelativistic charged particle in perpendicular uniform magnetic field has charge = -2 C, mass = 1 kg, speed = 6 m/s and magnetic field = 3 T. Calculate the cyclotron radius."
        self.prove(em,q,["2 m","1 m","0.5 m","6 m"],"1 m")

    def test_thin_lens_and_interfaces(self):
        q="A thin lens using real-is-positive sign convention has focal length = -10 cm and object distance = 30 cm. Find the signed image distance."
        self.prove(oa,q,["-7.5 cm","7.5 cm","-15 cm","15 cm"],"-7.5 cm")
        q="A normal-incidence interface between lossless nonmagnetic media has incident index = 1, transmitted index = 1.5. Find the reflected fraction."
        self.prove(oa,q,["4%","20%","96%","40%"],"4%")
        q="A lossless nonmagnetic dielectric interface has incident index = 2 and transmitted index = 1. Find the critical angle."
        self.prove(oa,q,["30°","60°","0°","90°"],"30°")

    def test_interference_diffraction_waveguide(self):
        q="A double-slit interference in the small-angle approximation has wavelength = 600 nm, slit separation = 0.3 mm and screen distance = 2 m. Find the fringe spacing."
        self.prove(oa,q,["2 mm","4 mm","1 mm","6 mm"],"4 mm")
        q="A normally illuminated diffraction grating in vacuum has wavelength = 500 nm, grating spacing = 2 um and diffraction order = -2. Find the signed diffraction angle."
        self.prove(oa,q,["-30 deg","30 deg","-60 deg","60 deg"],"-30 deg")
        q="A vacuum-filled rectangular waveguide TE mode has width = 30 mm, height = 15 mm, mode index m = 1 and mode index n = 0. Calculate the cutoff frequency."
        self.prove(oa,q,["5.0 GHz","10 GHz","2.5 GHz","15 GHz"],"5.0 GHz")
        q=q.replace("n = 0.","n = 0, operating frequency = 10 GHz.").replace("cutoff frequency","group velocity")
        self.prove(oa,q,["2.60e8 m/s","3.46e8 m/s","1.5e8 m/s","3.0e8 m/s"],"2.60e8 m/s")

    def test_orbits_and_redshift(self):
        q="A Newtonian elliptical test-particle orbit has central mass = 1 M_sun, periapsis distance = 1 AU and apoapsis distance = 3 AU. "
        self.prove(oa,q+"Find the eccentricity.",["0.25","0.5","0.75","1"],"0.5")
        self.prove(oa,q+"Find the orbital period.",["1 yr","2.828 yr","2 yr","4 yr"],"2.828 yr")
        q="A Newtonian bound Kepler orbit has central mass = 1 M_sun, semimajor axis = 1 AU and orbital radius = 1 AU. Find the orbital speed."
        self.prove(oa,q,["14.9 km/s","29.8 km/s","59.6 km/s","42.1 km/s"],"29.8 km/s")
        q="A static photon emitter outside a Schwarzschild mass observed at infinity has mass = 1e30 kg, emission radius = 3000 m and local frequency = 1 MHz. Find the observed frequency."
        self.prove(oa,q,["710.6 kHz","1000 kHz","1418 kHz","800 kHz"],"710.6 kHz")
        q="A relativistic longitudinal Doppler shift with positive recession velocity has recession velocity = 179875474.8 m/s and emitted frequency = 8 GHz. Find the observed frequency."
        self.prove(oa,q,["2 GHz","4 GHz","8 GHz","16 GHz"],"4 GHz")

    def test_blackbody_radiation(self):
        q="A spherical blackbody radiating star has stellar radius = 1e6 m, temperature = 1000 K and distance = 1e9 m. Find the observed bolometric flux."
        self.prove(oa,q,["0.0567 W/m^2","5.67 W/m^2","56.7 W/m^2","0.567 W/m^2"],"0.0567 W/m^2")

    def test_quantum_rabi_and_well(self):
        q="A resonant two-level system initially in the ground state has Rabi angular frequency = 2 rad/s and duration = 1.57079632679 s. Find the excited-state probability."
        self.prove(qm,q,["100%","0%","50%","25%"],"100%")
        q="A detuned two-level system initially in the ground state in the rotating-wave approximation has Rabi angular frequency = 3 rad/s, angular detuning = 4 rad/s and interaction time = 0.628318530718 s. Find the excitation probability."
        self.prove(qm,q,["36%","64%","100%","0%"],"36%")
        q="A particle in a one-dimensional infinite square well has mass = 9.1093837e-31 kg, well width = 1 nm and quantum number = 2. Find the state energy."
        self.prove(qm,q,["1.504 eV","0.376 eV","6.016 eV","3.008 eV"],"1.504 eV")
        q="A particle transition in a one-dimensional infinite square well has mass = 9.1093837e-31 kg, well width = 1 nm, initial quantum number = 1 and final quantum number = 2. Find the photon energy."
        self.prove(qm,q,["1.128 eV","0.376 eV","1.504 eV","3.008 eV"],"1.128 eV")

    def test_tunneling_and_gaussian(self):
        q="A nonrelativistic quantum particle tunneling through a rectangular barrier has mass = 9.1093837e-31 kg, barrier width = 0.1 nm, kinetic energy = 1 eV and barrier height = 2 eV. Find the transmission probability."
        self.prove(qm,q,["77.75%","22.25%","36.0%","64.0%"],"77.75%")
        q="A nonrelativistic quantum particle incident above a rectangular barrier has mass = 9.1093837e-31 kg, barrier width = 0.1 nm, kinetic energy = 2 eV and barrier height = 1 eV. Find the transmission probability."
        self.prove(qm,q,["97.1%","2.9%","77.75%","22.25%"],"97.1%")
        q="A free nonrelativistic minimum-uncertainty Gaussian wave packet initially uncorrelated has mass = 1e-30 kg, duration = 1e-12 s and initial rms width = 1e-9 m. Find the final rms width."
        self.prove(qm,q,["52.74 nm","1 nm","2 nm","0.0527 nm"],"52.74 nm")

    def test_network_nodal(self):
        q="A passive resistor network has R(A,B)=2 Ω; R(B,D)=2 Ω; R(A,C)=4 Ω; R(C,D)=4 Ω; R(B,C)=3 Ω. "
        self.prove(nodes,q+"Find the equivalent resistance between A and D.",["8/3 Ω","4 Ω","12 Ω","3 Ω"],"8/3 Ω")
        q=q.replace("3 Ω.","3 Ω; voltage at A=12 V; voltage at D=0 V.")
        self.prove(nodes,q+"Find the voltage at B.",["6 V","12 V","3 V","4 V"],"6 V")
        self.prove(nodes,q+"Find the current from B to C.",["0 A","2 A","-2 A","4 A"],"0 A")
        self.prove(nodes,q+"Find the net current from A.",["4.5 A","9 A","6 A","12 A"],"4.5 A")
        self.prove(nodes,q+"Find the total dissipated power.",["54 W","27 W","108 W","36 W"],"54 W")
        q="A DC resistor network has R(A,B)=3 Ω; R(A,B)=6 Ω. Find the equivalent resistance between A and B."
        self.prove(nodes,q,["2 Ω","9 Ω","3 Ω","6 Ω"],"2 Ω")

    def test_rejection(self):
        c=["1 Ω","2 Ω","3 Ω","4 Ω"]
        for q in (
            "A passive resistor network has R(A,B)=-4 Ω. Find the equivalent resistance between A and B.",
            "A passive resistor network has R(A,B)=2 Ω; R(C,D)=4 Ω. Find the equivalent resistance between A and D.",
            "A passive resistor network has R(A,B)=2 Ω; voltage at A=3 V. Find the equivalent resistance between A and B.",
            "A passive resistor network has R(A,B)=2 Ω; R(A,B)=6 Ω; voltage at A=3 V; voltage at B=0 V. Find the current from A to B.",
        ):
            self.assertEqual(nodes(q,c),(),q)
        q="An ideal LC oscillator with inductance of 1 H and capacitance of 0.01 F. Determine the resonant frequency in Hz."
        for bad in (q.replace("1 H","1 A"),q.replace("1 H","-1 H"),q.replace("0.01 F","0.01 F and voltage = 10 V"),
                    q.replace("1 H","1 H and 2 H"),q.replace("oscillator","oscillator with losses")):
            self.assertEqual(em(bad,["1.592","10","20","6"]),(),bad)
        self.assertEqual(em(q,["1.592","1.59","20","6"]),())
        q="A lossless nonmagnetic dielectric interface has incident index = 1 and transmitted index = 2. Find the critical angle."
        self.assertEqual(oa(q,["30°","60°","0°","90°"]),())
        q="A resonant two-level system initially in the ground state has Rabi angular frequency = 2 Hz and duration = 1.57079632679 s. Find the excitation probability."
        self.assertEqual(qm(q,["100%","0%","50%","25%"]),())

    def test_public_api(self):
        from nanodora import 判断
        cases=(
            ("A coil with a change in flux per turn has turns = 10, flux change = -30 mWb and time interval = 0.1 s. Find the signed average induced emf.",
              ["3 V","-3 V","30 V","0.3 V"],"3 V"),
            ("A thin lens using real-is-positive sign convention has focal length = -10 cm and object distance = 30 cm. Find the signed image distance.",
              ["-7.5 cm","7.5 cm","-15 cm","15 cm"],"-7.5 cm"),
            ("A particle transition in a one-dimensional infinite square well has mass = 9.1093837e-31 kg, well width = 1 nm, initial quantum number = 1 and final quantum number = 2. Find the photon energy.",
              ["1.128 eV","0.376 eV","1.504 eV","3.008 eV"],"1.128 eV"),
            ("A passive resistor network has R(A,B)=3 Ω; R(A,B)=6 Ω. Find the equivalent resistance between A and B.",
              ["2 Ω","9 Ω","3 Ω","6 Ω"],"2 Ω"),
        )
        for q,options,expected in cases:
            result=判断({"問い":q,"候補":options},科学モジュール=True)
            self.assertEqual(result["状態"],"COMMIT",q)
            self.assertEqual(result["採用"]["本文"],expected,q)


if __name__=="__main__":
    unittest.main()
