# SPDX-License-Identifier: Apache-2.0
"""Synthetic prose-to-existing-model tests; no benchmark dataset inputs."""
import math
import unittest

from nanodora.scientific_prose_adapter import find_scientific_prose_adapter as solve
from nanodora.scientific import _expansion_proof

class ScientificProseAdapterTests(unittest.TestCase):
    def check(self,q,c,expected,law=None):
        p=solve(q,c)
        self.assertEqual(len(p),1,(q,p))
        self.assertEqual(c[p[0][0]],expected)
        self.assertEqual(solve(q,c[::-1]),((len(c)-1-p[0][0],*p[0][1:]),))
        self.assertEqual(solve(q,[expected,expected]),())
        self.assertIn("canonical=",p[0][-1][1])
        if law:self.assertIn(law,p[0][1])
        proof=_expansion_proof(q,tuple(c),readers=((solve,"prose-adapter"),),verify_order=True)
        self.assertIsNotNone(proof)
        self.assertEqual((proof.index,proof.law,proof.value,proof.unit),p[0][:4])

    def test_temporal_endpoints_shared_units(self):
        q="Consider a reversible isothermal ideal gas process. It has 1 mol amount of gas with a constant temperature of 300 K. The volume increases from 10 to 20 L. What is the value of the work done by the gas, expressed in J?"
        self.check(q,["1729","300","5000"],"1729","ideal_gas_isothermal")
        q="Consider a reversible isothermal ideal gas process. It contains 1 mol of gas. Its temperature is 300 K. The volume decreases from 20 L to 10 L. How much work is done by the gas in J?"
        self.check(q,["-1729","1729","300"],"-1729","ideal_gas_isothermal")
        q="Consider an isochoric ideal gas process. A molar Cv of 12 J/(mol K) and 2 mol amount of gas. The initial and final temperatures are 300 and 350 K, respectively. How much heat is added to the gas, reported in J?"
        self.check(q,["1200","600","2400"],"1200","ideal_gas_isochoric")
        q="Given a reversible adiabatic ideal gas process. A heat capacity ratio of 1.5, 2 mol amount of gas and an initial temperature of 300 K. The volume is 4 L initially and 1 L finally. What will the final temperature be?"
        self.check(q,["600 K","300 K","150 K"],"600 K","ideal_gas_reversible_adiabatic")

    def test_reversed_and_parenthesized_named_values(self):
        q="Consider a Carnot engine. The hot temperature (Th) equals 600 K and a 300 K cold temperature. What will its efficiency be?"
        self.check(q,["0.5","1","2"],"0.5","carnot_engine")
        q="Consider a homogeneous static liquid column. It has 1000 kg/m^3 density, 10 m/s^2 gravitational acceleration, a 100 kPa surface pressure and a depth of 3 m. What is the absolute pressure (in kPa)?"
        # The explicit label and parenthesized symbol must agree.
        self.check(q,["130","100","70"],"130","hydrostatic")
        q="Consider an LS-coupled atomic level. An orbital quantum number (L) of 1, spin quantum number (S) of 0.5, and a total quantum number (J) of 1.5. Find the value of Lande factor."
        self.check(q,["1.333","0.667","2"],"1.333","ls_lande_factor")
        q="Consider a single photon photoelectric emission model. Its wavelength measures 400 nm and the 2 eV work function. Determine the stopping potential, measured in V."
        self.check(q,["1.100","3.100","0"],"1.100","photoemission")

    def test_non_thermodynamic_registries(self):
        q="Consider an unbiased isotropic free Brownian diffusion. Its diffusivity equals 2 m^2/s and a spatial dimension of 3, while elapsed time is 3 s. What is the rms displacement, expressed in m?"
        self.check(q,["6","12","36"],"6","brownian")
        q="Consider a diffraction limited circular aperture. A wavelength of 500 nm with a 1 m diameter. How large is the angular resolution?"
        self.check(q,["6.1e-7 rad","5e-7 rad","9e-7 rad"],"6.1e-7 rad","rayleigh")
        q="Consider a Fermi-Dirac occupation model. The energy is set to 0.2 eV and its chemical potential is 0.2 eV. Its temperature is maintained at 100 K. What is the value of the occupation?"
        self.check(q,["0.1","0.5","2"],"0.5","fermi_dirac")
        q="Consider an ideal RC circuit charging from zero voltage. Its source voltage is 10 V and the resistance is 100 Ω. The capacitance is 1 mF. The elapsed time is 0.1 s. What is the capacitor voltage?"
        self.check(q,["6.321 V","3.679 V","10 V"],"6.321 V","rc_charging")
        q="Consider a resonant two-level system initially in the ground state. It has an angular Rabi frequency of 2 rad/s and lasts for 0.5 s. Find the excited-state probability."
        self.check(q,["0.2298",".5","1"],"0.2298","resonant_rabi")
        q="Consider an ideal thin lens with positive real object distance. A 10 cm focal length and 30 cm real object distance. What is the image distance in cm?"
        self.check(q,["15","10","30"],"15","signed_thin_lens")

    def test_reject_unconsumed_or_ambiguous_prose(self):
        q="Consider a reversible isothermal ideal gas process. It has 1 mol amount of gas, a constant temperature of 300 K. The volume increases from 10 to 20 L. Find work done by gas in J."
        cases=[
            q.replace("reversible isothermal","isothermal"), # missing reversible scope
            q.replace("volume increases","volume decreases"), # contradictory verb
            q.replace("from 10 to 20 L","from 10 L to 20 K"), # mixed dimensions
            q.replace("a constant temperature of 300 K","not a constant temperature of 300 K"),
            q.replace("a constant temperature of 300 K","a constant temperature of 300 K and temperature of 400 K"),
            q.replace("a constant temperature of 300 K","300 K"),
            q.replace("constant temperature of","constant temperature (P) of"),
            q.replace("The volume increases","Due to unknown heat loss, the volume increases"),
            q.replace("Find work done","Find magnitude of work done"),
            q.replace("Find work done by gas in J.","Find work done by gas in K."),
            q.replace("from 10 to 20 L","from 10 to 20 L unless the pressure changes"),
            q.replace("Find work done by gas in J.","Find work done by gas in J and entropy."),
            q.replace("1 mol amount of gas","1 mol amount of gas or 2 mol amount of gas"),
            q.replace("1 mol amount of gas","1 mol amount of gas (possibly 2 mol)"),
        ]
        for x in cases:
            with self.subTest(question=x):self.assertEqual(solve(x,["1729","1000","0"]),())

if __name__=="__main__":unittest.main()
