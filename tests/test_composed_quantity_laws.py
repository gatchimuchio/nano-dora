# SPDX-License-Identifier: Apache-2.0
import unittest
from fractions import Fraction as F
from nanodora.composed_quantity_laws import (
    find_composed_quantity_laws as find, observe_quantities, parse_unit,
)


class ComposedQuantityLawsTest(unittest.TestCase):
    def check(self, question, choices, expected, value=None):
        rows=find(question,choices)
        self.assertEqual(len(rows),1,(question,rows))
        idx,law,number,unit,trace=rows[0]
        self.assertEqual(choices[idx],expected)
        self.assertEqual(law,"composed_quantity_law")
        if value is not None:
            self.assertAlmostEqual(number,value)
        self.assertTrue(trace[0].startswith("explicit_model="))
        reverse=find(question,tuple(reversed(choices)))
        self.assertEqual(reverse,((len(choices)-1-idx,law,number,unit,trace),))

    def test_more_than_one_step_uniform_flow(self):
        q="A steady uniform fluid flow has speed = 3 m/s, area = 200 cm^2 and density = 800 kg/m^3. Calculate the mass flow rate."
        self.check(q,("24 kg/s","48 kg/s","0.048 kg/s","0.48 kg/s"),"48 kg/s",48)
        self.check(q.replace("3 m/s","6 m/s"),("24 kg/s","48 kg/s","96 kg/s","0.48 kg/s"),"96 kg/s",96)
        self.assertIsNone(next((v for v in observe_quantities(q.replace(" and density = 800 kg/m^3",""))),None))

    def test_bidirectional_electrical_laws(self):
        q="An ideal capacitor has charge = 80 uC and capacitance = 20 uF. Calculate the stored energy."
        self.check(q,("80 uJ","160 uJ","320 uJ","1 J"),"160 uJ",0.00016)
        q="An ideal resistor has resistance = 20 ohms and power = 80 W. What is the current?"
        self.check(q,("2 A","4 A","20 A","40 A"),"2 A",2)

    def test_thermal_specific_capacity_and_differences(self):
        q="A sample heated without phase change has mass = 2 kg, specific heat = 500 J/kg/K, and temperature rise = 20 °C. Find the heat supplied."
        self.check(q,("10 kJ","20 kJ","40 kJ","100 kJ"),"20 kJ",20000)

    def test_mass_concentration_including_si_conversion(self):
        q="A homogeneous solution has solute mass = 5 g, molar mass = 100 g/mol and volume = 250 mL. Calculate the molarity."
        self.check(q,("50 mM","100 mM","200 mM","400 mM"),"200 mM",200)

    def test_momentum_to_speed_and_energy(self):
        q="A classical particle has momentum = 12 kg m/s and mass = 3 kg. Determine the kinetic energy."
        self.check(q,("12 J","24 J","48 J","72 J"),"24 J",24)

    def test_radiation_to_nuclei(self):
        q="A single-isotope radioactive sample has half-life = 10 s and activity = 693.147 Bq. Find the number of undecayed nuclei."
        self.check(q,("1000","5000","10000","20000"),"10000")

    def test_kepler_inversion_cubic(self):
        q="A Newtonian circular test particle orbit has central mass = 5.972e24 kg and period = 6000 s. What is the radius?"
        from math import pi
        expected=(6.67430e-11*5.972e24*(6000/(2*pi))**2)**(1/3)
        self.check(q,("5700 km","7137 km","10000 km","14300 km"),"7137 km")
        self.assertAlmostEqual(float(observe_quantities(q)[0].value)/expected,1,places=12)

    def test_reject_unbound_and_conflicting_states(self):
        q="A steady uniform flow has speed = 3 m/s, area = 200 cm^2 and density = 800 kg/m^3. Calculate the mass flow rate."
        candidates=("24 kg/s","48 kg/s","0.048 kg/s","0.48 kg/s")
        cases=(q.replace("3 m/s","3 m/s and speed = 4 m/s"),
               q.replace(" and density = 800 kg/m^3",""),
               q.replace("3 m/s","3 m/s before acceleration"),
               q.replace("3 m/s","3 Pa"),
               q.replace("3 m/s","3e999 m/s"),
               q.replace("3 m/s","3 m/s and volume flow rate = 1 m^3/s"),
               q.replace("200 cm^2","200 mm"))
        for question in cases:
            with self.subTest(question=question):
                self.assertEqual(find(question,candidates),())
        self.assertEqual(find(q,("48 kg/s","48000 g/s","1 kg/s","2 kg/s")),())
        self.assertEqual(find(q,("48 kg/s","4","1 kg/s","2 kg/s")),())
        self.assertEqual(find(q,("47 kg/s","49 kg/s","1 kg/s","2 kg/s")),())

    def test_unit_dimensions(self):
        self.assertEqual(parse_unit("mM").scale,F(1))
        self.assertEqual(parse_unit("g/mol").scale,F("0.001"))
        self.assertIsNone(parse_unit("F*C/V"))

    def test_inconsistent_reference_does_not_trigger_fallback(self):
        from unittest.mock import patch
        from minidora.HDS構文化器_v1 import 公開HDSコンパイラ
        from nanodora.scientific import ScientificCore
        from nanodora.reference_reasoning import SourceProof
        question="A steady uniform fluid flow has speed = 3 m/s, area = 200 cm^2 and density = 800 kg/m^3. Calculate the mass flow rate."
        choices=("24 kg/s","48 kg/s","0.048 kg/s","0.48 kg/s")
        compiler=公開HDSコンパイラ()
        core=ScientificCore(HDSコンパイラ=compiler)
        kernel=compiler.問題コンパイル束(question,choices)
        witness=SourceProof(0,"synthetic-source","24 kg/s",("synthetic",))
        with patch("nanodora.reference_reasoning.prove_reference_relations",side_effect=(witness,None)):
            self.assertIsNone(core.module_action(kernel,question,choices,references=(object(),)))
        with patch("nanodora.reference_reasoning.prove_reference_relations",return_value=None):
            self.assertEqual(core.module_action(kernel,question,choices,references=(object(),)).index,1)

    def test_public_api_transparently_extends_existing_route(self):
        from nanodora import 判断
        question="A steady uniform fluid flow has speed = 3 m/s, area = 200 cm^2 and density = 800 kg/m^3. Calculate the mass flow rate."
        inp={"問い":question,"候補":["24 kg/s","48 kg/s","0.048 kg/s","0.48 kg/s"]}
        result=判断(inp,科学モジュール=True)
        self.assertEqual(result["状態"],"COMMIT")
        self.assertEqual(result["採用"]["本文"],"48 kg/s")
        self.assertEqual(result["科学計算根拠"]["law"],"composed_quantity_law")

if __name__=="__main__":
    unittest.main()
