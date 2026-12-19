import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'benchmarks'/'mmlu-pro'))
from mmlu_calorimetry import infer

class Calorimetry(unittest.TestCase):
    def test_molar(self):
        q='Assume all gases are perfect unless stated otherwise. Unless otherwise stated, thermodynamic data are for 298.15 K. When 120 J of energy is supplied as heat to 2 mol He(g) at constant pressure, the temperature of the sample increases by 3 K. Calculate the molar heat capacity at constant pressure of the gas.'
        c=('20 J K^-1 mol^-1','12 J K^-1 mol^-1','40 J K^-1 mol^-1')
        p=infer(q,c)
        self.assertEqual(p[:2],(0,'calorimetry_molar'))
        self.assertEqual(infer(q,c[::-1]),(2,*p[1:]))
        self.assertEqual(infer(q.replace('constant pressure of the gas','constant volume of the gas'),c)[0],1)
        self.assertEqual(infer(q.replace('120 J','240 J'),c)[0],2)
        self.assertIsNone(infer(q.replace('2 mol','0 mol'),c))
