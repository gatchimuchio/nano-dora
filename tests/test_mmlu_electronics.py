import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_electronics import infer

class ElectronicsProofs(unittest.TestCase):
    def test_rows(self):
        q="How many entries will be in the truth table of a 5 input NAND gate?"
        c=("16","32","64")
        self.assertEqual(infer(q,c)[0],1)
        self.assertEqual(infer(q.replace("5 input","6 input"),c)[0],2)
        self.assertEqual(infer(q.replace("5 input","4 input"),c[::-1])[0],2)
        self.assertIsNone(infer(q,c+("32.0",)))
    def test_toggle(self):
        q="In the toggle mode a JK flip-flop has"
        c=("J = 0, K = 0","J = 1, K = 0","J = 1, K = 1","J = 0, K = 1")
        self.assertEqual(infer(q,c)[0],2)
        self.assertEqual(infer(q,c[::-1])[0],1)
        self.assertIsNone(infer(q.replace("toggle","reset"),c))
