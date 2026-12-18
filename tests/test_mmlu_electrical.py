# SPDX-License-Identifier: Apache-2.0
"""Perturbations of independent textbook examples, including ambiguous options."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_electrical import infer


class ElectricalTest(unittest.TestCase):
    def check(self, question, answer, *wrong):
        evidence = None
        for choices in permutations((answer, *wrong)):
            hit = infer(question,choices)
            self.assertIsNotNone(hit, question)
            self.assertEqual(choices[hit[0]],answer)
            self.assertTrue(hit[1].startswith("electrical_"))
            if evidence:
                self.assertEqual(hit[1:],evidence)
            evidence=hit[1:]
            self.assertIsNone(infer("Which is incorrect? " + question,choices))
            self.assertIsNone(infer(question+" And the power?",choices))

    def test_measured_force(self):
        q = ("A particle of charge -8 nC is acted on by an upward electrostatic force of 16 μN. "
             "Find the magnitude of the electric field.")
        self.check(q,"2000 V/m","2 N/C","2000 V")
        self.check(q.replace("μN","nN"),"2 N/C","2000 N/C")
        self.assertIsNone(infer(q,("2000 V/m","2 × 10^3 N/C")))
        self.assertIsNone(infer(q.replace("electrostatic","gravitational"),("2000 N/C","2 N/C")))

    def test_sphere(self):
        q = ("An unknown charge lies on a conducting sphere of radius 8 cm. "
             "If the electric field 30 cm from the center of the sphere has magnitude 100 N/C "
             "and is directed radially outward, find the net charge on the sphere.")
        self.check(q,"1 nC","-1 nC","1 μC")
        self.check(q.replace("outward","inward"),"-1 nC","1 nC")
        self.assertIsNone(infer(q.replace("30 cm","3 cm"),("0 C","1 nC")))

    def test_dipole(self):
        q = ("An electric dipole consists of charges of magnitude 6 nC separated by 4 μm. "
             "Determine the dipole moment.")
        self.check(q,"2.4 × 10^-14 C*m","0 C*m","24 C*m")
        self.check(q.replace("μm","mm"),"2.4 × 10^-11 C*m","2.4 × 10^-14 C*m")
        self.assertIsNone(infer(q,("24 nC","2.4 × 10^-14 C/m")))

    def test_rotor(self):
        q = ("An induction motor has a rotor current per phase of 5 A until the slip is 4%. "
             "If the rotor effective resistance is 0.4 Ω per phase, calculate the internal "
             "power developed per phase.")
        self.check(q,"240 W","250 W","720 W")
        self.check(q.replace("4%","20%"),"40 W","50 W")
        self.assertIsNone(infer(q.replace("4%","0%"),("0 W","240 W")))
        self.assertIsNone(infer(q.replace("per phase","total"),("240 W","720 W")))

    def test_speed_and_paths(self):
        q = "Find the synchronous speed of a four-pole motor at 50 Hz."
        self.check(q,"1500 rpm","3000 rpm")
        self.check(q.replace("four","two"),"3000 rpm","1500 rpm")
        self.assertIsNone(infer(q.replace("four","three"),("2000 rpm","1500 rpm")))
        q = "In a DC machine 8 pole wave winding is used. Number of parallel paths is?"
        self.check(q,"2","8")
        self.check(q.replace("wave","lap"),"8","2")

    def test_internal_resistance(self):
        q = ("A coil with a resistance of 2 Ω is connected to a cell that develops an emf of 9 V. "
             "Determine the current flowing if the internal resistance of the cell is "
             "(a) 1 Ω, and (b) 4 Ω.")
        self.check(q,"3 A and 1.5 A","3 A and 2 A","1.5 A and 3 A")
        self.assertIsNone(infer(q,("3 A","1.5 A")))
        self.assertIsNone(infer(q.replace("2 Ω","2 F"),("3 A and 1.5 A","3 A and 2 A")))

    def test_phasor(self):
        q = ("A voltage of 10∠0° V is applied to an impedance of 3 + j4 Ω. "
             "Find the current in both rectangular and polar forms.")
        good = "2∠-53.13° A in polar form and 1.2 - j1.6 A in rectangular form"
        wrong = good.replace("1.2 -","1.2 +")
        self.check(q,good,wrong,good.replace("-53.13","53.13"))
        self.check(q.replace("+ j","- j"),wrong.replace("-53.13","53.13"),good)
        self.assertIsNone(infer(q,(good.replace("° A","° V"),wrong)))

    def test_propagation(self):
        q = ("An electromagnetic wave of 200 kHz is radiated by an antenna. "
             "Determine the time taken by the wave to reach a point 30 km away.")
        self.check(q,"0.1 ms","1 ms","100 s")
        self.check(q.replace("30 km","30 m"),"100 ns","100 μs")
        self.assertIsNone(infer(q.replace("away","away in glass"),("0.1 ms","0.2 ms")))

    def test_mega_is_not_milli(self):
        from mmlu_electrical import _text, _value
        for dimension, unit in (("force", "N"), ("magnetic", "T"), ("length", "m"),
                                ("energy", "J"), ("time", "s"), ("linear", "C/m"), ("charge", "C")):
            for prefix, scale in (("M", 1e6), ("m", 1e-3)):
                self.assertAlmostEqual(float(_value(_text("1 "+prefix+unit), dimension)), scale)
        q = ("An electromagnetic wave of 3 MHz is radiated by an antenna. "
             "Find the time taken by the wave to reach a point 3 Mm away.")
        self.check(q, "0.01 s", "10 ps")
        self.check(q.replace("3 Mm", "3 mm"), "10 ps", "0.01 s")

    def test_field_strength_does_not_determine_sign(self):
        q = ("A point charge creates an electric field with a magnitude of 8990 V/m "
             "at a point 1 m away from the particle. Find the particle's charge.")
        self.assertIsNone(infer(q, ("1 μC", "-1 μC")))
        self.check(q.replace("the particle's", "the magnitude of the particle's"),
                   "1 μC", "-1 μC", "2 μC")

    def test_wave_option_with_unrelated_units(self):
        q = ("VSWR on a 50 Ω transmission line is 3. The distance between successive "
             "voltage minima is 20 cm while the distance from the load to the first minima is 5 cm. "
             "Find the reflection coefficient and load impedance.")
        self.check(q, r"\gamma_l=[(-j)/2], z_l=30 - 40j ohm", "0", "10 V")
