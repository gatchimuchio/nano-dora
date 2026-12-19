import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks/mmlu-pro"))
from mmlu_dimensions import infer

class DimensionsTests(unittest.TestCase):
    def test_pressure(self):
        q="What is the dimensional formula of pressure?"
        a=["ML^-1T^-2","MLT^-2","ML^2T^-2"]
        self.assertEqual(infer(q,a)[0],0)
        self.assertEqual(infer(q,a[::-1])[0],2)
    def test_base_units(self):
        q="Determine the SI base units of electrical resistance"
        a=["kg*m^2*s^-3*A^-2","kg*m^2*s^-2*A^-1","kg*m/s^3"]
        self.assertEqual(infer(q,a)[0],0)
    def test_collision_and_scope(self):
        self.assertIsNone(infer("Find the dimensions of force",["MLT^-2","M*L/T^2"]))
        self.assertIsNone(infer("What are the dimensions of force?",["MLT^-2","unknown"]))
        self.assertIsNone(infer("What is the value of pressure?",["ML^-1T^-2","MLT^-2"]))
    def test_energy_vs_power(self):
        a=["ML^2T^-2","ML^2T^-3"]
        self.assertEqual(infer("Find the dimensions of energy",a)[0],0)
        self.assertEqual(infer("Find the dimensions of power",a)[0],1)
