import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_dimensions import infer
class Dimensions(unittest.TestCase):
    def test_dimensions(self):
        q="What is the dimensional formula of pressure?"
        c=("M L^-1 T^-2","M L T^-2","M L^2 T^-2")
        p=infer(q,c)
        self.assertEqual(p[:2],(0,"dimensions_exponents"))
        self.assertEqual(infer(q,c[::-1]),(2,*p[1:]))
        self.assertEqual(infer(q.replace("pressure","force"),c)[0],1)
    def test_units(self):
        q="What is the SI unit of electrical resistance?"
        c=("volt","ohm","farad")
        self.assertEqual(infer(q,c)[0],1)
        self.assertEqual(infer(q.replace("electrical resistance","capacitance"),c)[0],2)
        self.assertIsNone(infer(q,c+("V/A",)))
        self.assertIsNone(infer("What is the unit of electrical resistance?",c))
    def test_no_conflation(self):
        self.assertIsNone(infer("What is the SI unit of torque?",("J","N m","W")))
        self.assertIsNone(infer("What is the dimensional formula of an unknown quantity?",("M","L")))
