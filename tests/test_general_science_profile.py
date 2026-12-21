# SPDX-License-Identifier: Apache-2.0
"""Synthetic, evaluation-data-independent competence and isolation tests."""
import itertools
import json
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from unittest.mock import patch
from nanodora import 判断, 入力不正
from nanodora.general_chemistry import atoms, observe, match
from nanodora.general_science import VERSION

class GeneralScienceTest(unittest.TestCase):
    def test_general_profile_does_not_import_historical_dispatcher(self):
        code = """
import sys
from nanodora import 判断
q={'問い':'A steady DC load has voltage = 12 V and current = 3 A. Calculate the electric power.','候補':['36 W','4 W','15 W','9 W']}
r=判断(q,科学モジュール=True)
assert r['科学計算根拠']['law']=='steady_electrical_power'
assert r['採用']['本文']=='36 W'
assert 'nanodora.scientific' not in sys.modules
assert 'nanodora.legacy_contract' not in sys.modules
assert not any(m.startswith('nanodora._legacy80') for m in sys.modules)
"""
        subprocess.run([sys.executable,"-c",code],check=True,timeout=60)

    def test_quantity_metamorphic(self):
        for mass,acceleration in ((7,3),(11,2),(13,5),(17,4)):
            q=f"A constant-mass body has mass = {mass} kg and acceleration = {acceleration} m/s^2. Calculate the net force."
            valid=f"{mass*acceleration} N"
            for opts in itertools.permutations([valid,"1 N","999 N","3 N"]):
                r=判断({"問い":q,"候補":list(opts)},科学モジュール=True)
                self.assertEqual(r["採用"]["本文"], valid)
                self.assertEqual(Fraction(r["科学計算根拠"]["value"]), mass*acceleration)
                self.assertEqual(r["科学計算根拠"]["module_version"], VERSION)

    def test_inverse_quantity_and_unit_conversion(self):
        cases=(
            ("A homogeneous solution has amount of solute = 0.25 mol and solution volume = 500 mL. Calculate the molar concentration.",["0.5 mol/L","0.8 mol/L","1 mol/L","4 mol/L"],"0.5 mol/L"),
            ("A steady DC load has electric power = 3 kW and voltage = 120 V. Calculate the electric current.",["25 A","0.025 A","4 A","360 A"],"25 A"),
            ("A periodic oscillator has frequency = 5 Hz. Calculate the period.",["0.2 s","2 s","5 s","10 s"],"0.2 s"),
        )
        for q,c,e in cases:
            r=判断({"問い":q,"候補":c},科学モジュール=True)
            self.assertEqual(r["採用"]["本文"],e)

    def test_chemical_conservation(self):
        self.assertEqual(atoms("Ca(OH)2"), {"Ca":1,"O":2,"H":2})
        self.assertIsNone(atoms("Ca(OH"))
        self.assertEqual(observe("Balance the equation: Al + O2 -> Al2O3")[0],(4,3,2))
        self.assertEqual(observe("Balance the equation: C3H8 + O2 -> CO2 + H2O")[0],(1,5,3,4))
        self.assertIsNone(observe("Balance the equation: C + O2 -> CO + CO2")) # underdetermined
        self.assertIsNone(observe("Balance the equation: H2 -> H2O")) # infeasible
        q="Balance the equation: Fe + O2 -> Fe2O3"
        c=["4,3,2","1,1,1","2,3,1","3,2,1"]
        for order in (c,c[::-1]):
            r=判断({"問い":q,"候補":order},科学モジュール=True)
            self.assertEqual(r["採用"]["本文"],"4,3,2")
            self.assertEqual(r["科学計算根拠"]["law"],"atom_conservation_nullspace")
        self.assertIsNone(match(q,["4,3,2","4Fe + 3O2 -> 2Fe2O3","1,1,1"]))

    def test_external_equation_network(self):
        q="Given mass = 6 kg, acceleration = 2 m/s^2. Calculate force in N."
        r=判断({"問い":q,"候補":["12 N","3 N","8 N","4 N"],"資料":[
            {"識別子":"independent-law","本文":"F = m*a\nF: force [N]\nm: mass [kg]\na: acceleration [m/s^2]","出典":"synthetic equation record"}
        ]},科学モジュール=True)
        self.assertEqual(r["採用"]["本文"],"12 N")
        self.assertEqual(r["科学計算根拠"]["law"],"source_equation_network")

    def test_composed_request_premises_and_definition_sources(self):
        q="Copper is a metal. All metals are conductors. Which object is a conductor?"
        c=["Ceramic","Copper","Cotton","Glass"]
        r=判断({"問い":q,"候補":c},科学モジュール=True)
        self.assertEqual(r["採用"]["本文"],"Copper")
        self.assertTrue(all("current request" in t for t in r["科学計算根拠"]["trace"]))
        # Unsupported context cannot be silently discarded into a simpler query.
        r=判断({"問い":"Suppose this is fictional. "+q,"候補":c},科学モジュール=True)
        self.assertIsNone(r["科学計算根拠"])
        q="What is the term for the change of liquid into gas?"
        c=["melting","freezing","vaporization","condensation"]
        refs=[{"識別子":"independent-source","本文":"Vaporization is the change of liquid into gas."}]
        r=判断({"問い":q,"候補":c,"資料":refs},科学モジュール=True)
        self.assertEqual(r["採用"]["本文"],"vaporization")
        self.assertEqual(r["科学計算根拠"]["law"],"source_explicit_definition_closure")

    def test_missing_conditions_and_duplicate_answers_do_not_license_proof(self):
        for q,c in (
            ("A constant-mass body has mass = 7 kg. Calculate the net force.",["21 N","3 N","4 N"]),
            ("A constant-mass body has mass = 7 kg and acceleration = 3 m/s^2. Calculate the net force.",["21 N","0.021 kN","4 N"]),
        ):
            r=判断({"問い":q,"候補":c},科学モジュール=True)
            self.assertIsNone(r["科学計算根拠"])
        with self.assertRaises(入力不正):
            判断({"問い":"Test?","候補":["a","b"]},科学プロファイル="development")

if __name__=="__main__":
    unittest.main()
