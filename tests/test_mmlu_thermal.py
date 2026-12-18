# SPDX-License-Identifier: Apache-2.0
"""Generated temperature, closed-state and calorimetry checks."""
from itertools import permutations
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_thermal import infer


class ThermalTests(unittest.TestCase):
    def expect(self, q, answer, *others):
        evidence = None
        for opts in permutations((answer,*others)):
            hit = infer(q,opts)
            self.assertIsNotNone(hit,(q,opts))
            self.assertEqual(opts[hit[0]],answer)
            self.assertTrue(hit[1].startswith("thermal_"))
            if evidence:
                self.assertEqual(hit[1:], evidence)
            evidence = hit[1:]

    def test_scales(self):
        for temp in (-40, 0, 20, 100):
            self.expect(f"The temperature of a given gas is {temp}°C. What are the equivalent Fahrenheit "
                        "and absolute Kelvin scales?", f"{32+1.8*temp:g}°F and {273.15+temp:g} K",
                        "20°F and 100 K", "0°F and 1 K")
        self.expect("Calculate the absolute pressure for a system, given a gauge pressure of 2 MPa "
                    "and a barometric pressure (atmospheric pressure) of 90 kPa.",
                    "2090 kPa", "2.09 mPa", "1910 kPa")

    def test_closed_gas(self):
        q = ("A sample of a gas exhibiting ideal behavior occupies a volume of 500 ml at 250 K and "
             "3 atm. Determine its volume at 500 K and 1 atm.")
        self.expect(q,"3 L","3 m^3","300 mL")
        self.assertIsNone(infer(q, ("3 L", "3000 ml")))
        self.assertIsNone(infer(q.replace("250 K","0 K"), ("3 L","0 L")))
        self.assertIsNone(infer(q+" Assume the vessel leaks.", ("3 L", "300 ml")))
        self.expect("A certain quantity of a gas has a volume of 2 liters at 300 K. "
                    "What is its volume at 450 K if its pressure remains constant?",
                    "3000 cm^3","4 L","1.5 L")
        self.expect("A sealed glass bulb contained argon at a pressure of 200 kPa and 400 K. "
                    "The bulb was packed in dry ice at 200 K. What was the resultant pressure of the argon?",
                    "100 kPa","200 kPa","400 kPa")

    def test_composition(self):
        self.expect("A sealed, rigid container contains three gases: 4 g of helium, 80 g of argon, "
                    "and 28 g of nitrogen. If the total pressure exerted by the gases is 4 atm, "
                    "what is the partial pressure of the argon?", "2 atm", "1 atm", "4 atm")
        self.expect("If 4.2 g of oxygen gas occupies 2 liters, calculate the density of oxygen gas "
                    "in grams per milliliter.", "0.0021 g/ml", "2.1 g/ml", "0.0021 g")
        self.expect("A gas at 300 K and 2 atm has a molar volume 5 percent larger than that calculated "
                    "from the perfect gas law. Calculate the compression factor under these conditions.",
                    "1.05", "0.95", "5%")

    def test_heat_exchange(self):
        self.expect("How many calories of heat are required to raise 200 grams of water from 25°C to 65°C?",
                    "8 kcal", "8 cal", "8000 J")
        self.expect("How many Btu are required to raise the temperature of 3 pounds of water from 40°F to 80°F?",
                    "120 Btu", "120 calories", "240 Btu")
        self.expect("What weight of ice could be melted at 0°C by the heat liberated by condensing 40 g of "
                    "steam at 100°C to liquid. Heat of vaporization=540 cal/g, heat of fusion=80 cal/g.",
                    "270 g", "90 g", "270 kg")
        self.expect("100 g of ice at 0°C is mixed with 200 g of water at 25°C, What is the final temperature "
                    "after equilibrium has been established? Heat of fusion of H_2O = 80 cal/g, "
                    "specific heat = 1 cal/g-°C.", "0°C","10°C","-10°C")
        self.expect(r"Calculate the heat transferred when 80J of work is done by a system consisting of 1 mole "
                    r"of an ideal gas. At constant temperature, \DeltaE=0 for the expansion of an ideal gas.",
                    "80 J","-80 J")
