# SPDX-License-Identifier: Apache-2.0
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "benchmarks" / "mmlu-pro"))
from mmlu_circuits import infer


class CircuitTests(unittest.TestCase):
    def expect(self, q, answer, *other):
        evidence = None
        for opts in permutations((answer, *other)):
            hit = infer(q, opts)
            self.assertIsNotNone(hit, (q, opts))
            self.assertEqual(opts[hit[0]], answer)
            self.assertTrue(hit[1].startswith("circuits_"))
            if evidence:
                self.assertEqual(evidence, hit[1:])
            evidence = hit[1:]

    def test_prefixes_and_units(self):
        for omega in ("Ω", "Ω", r"\Omega"):
            for prefix, ans in (("m", "6 μV"), ("M", "6 kV")):
                self.expect(f"A 2-{prefix}{omega} resistor carries 3 mA. The voltage across the resistor is",
                            ans, "6 V", "6 A")
        q = "A 3-Ω resistor carries 7 A. The voltage across the resistor is"
        self.assertIsNone(infer(q, ("21 V", "21000 mV")))
        self.assertIsNone(infer(q.replace("7 A", "7 W"), ("21 V", "7 V")))

    def test_banks(self):
        q = "Three resistors of 10, 20, and 20 ohms are connected in parallel. Calculate the joint resistance."
        self.expect(q, "5 Ω", "50 Ω", "5 A")
        self.expect(q.replace("parallel", "series"), "50 Ω", "5 Ω")
        self.assertIsNone(infer(q.replace("Three", "Four"), ("5 Ω", "50 Ω")))
        self.assertIsNone(infer(q.replace("10,", "0,"), ("0 Ω", "40 Ω")))
        self.expect("Two capacitors of 2 and 6 µF are connected in series. Calculate the equivalent capacitance.",
                    "1.5 µF", "8 µF")

    def test_power_and_storage(self):
        self.expect("How many amperes will a 900-watt heater take from a 100-volt line?", "9 A", "90 A")
        self.expect("A resistor in a circuit dissipates energy at a rate of 2 W. If the current through "
                    "the resistor is tripled, what will be the new rate of energy dissipation?", "18 W", "6 W")
        q = "A 20 mF capacitor has 4 millicoulombs of charge on each plate. The energy stored in the capacitor is"
        self.expect(q, "0.4 mJ", "0.4 J")
        self.expect(q.replace("mF", "µF"), "0.4 J", "0.4 mJ")
        self.expect("A 1-microfarad capacitor is connected in parallel with a 3-microfarad capacitor. "
                    "When a 100-volt potential difference is applied across this combination, the total "
                    "energy stored in the two capacitors is", "20 mJ", "10 mJ")

    def test_ordered_outputs(self):
        q = "What is the impedance of a 2-henry inductor at angular frequencies of 3, 5 and 9 rad/sec?"
        self.expect(q, "6 Ω, 10 Ω, 18 Ω", "10 Ω, 18 Ω, 6 Ω")
        self.assertIsNone(infer(q.replace("rad/sec", "Hz"), ("6 Ω, 10 Ω, 18 Ω", "2 Ω, 3 Ω, 9 Ω")))
        self.expect("What is the impedance of a circuit if 20∠0° V causes a current 2 - j2 A?",
                    "5 + j5 Ω", "5 - j5 Ω")
        self.expect(r"Find the input impedance of a 75-ohm line terminated in -j20 ohms, "
                    r"for a line length such that \betal = \pi radian.", "-20j ohms", "20j ohms")

    def test_lumped_laws(self):
        self.expect("If a series circuit has a capacitor of C=10^-6 F and an inductor of L=1 H, "
                    "find the resistance R so that the circuit is critically damped.", "2 kΩ", "1 kΩ")
        self.expect("What inductance is required to resonate at 1 MHz with a capacitance of 1 nF?",
                    "25.33 μH", "25.33 mH")
        self.expect("A magnetic field is directed perpendicular to the plane of a circular coil of area 0.1 m^2 "
                    "and 10 turns. If the magnetic field is decreased from 5 T to 2 T during a time interval of "
                    "0.5 s, the average induced EMF in the coil is", "6 V", "3 V")
        self.expect(r"The current through an inductor with inductance L=1 henry is given as i_L(t)=3 sin 4t. "
                    "Find the voltage V_L(t) across this inductor.", "12 cos 4t", "12 sin 4t", "12 cos 3t")
