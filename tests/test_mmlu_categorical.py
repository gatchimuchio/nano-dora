import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_categorical import infer

class TestCategorical(unittest.TestCase):
    def check(self,q,c,k):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[0],k)
        r=infer(q,c[::-1])
        self.assertEqual((r[0],r[1],r[3]),(len(c)-1-k,p[1],p[3]))

    def test_transitivity(self):
        self.check("Assume all cats are mammals; all mammals are animals. Which of the following conclusions necessarily follows?",
                   ("All animals are cats","Some cats are animals","All cats are animals","No cats are animals"),2)
    def test_existential(self):
        self.check("Premises: All cats are mammals; some cats are animals. Which of the following statements logically follows?",
                   ("All animals are cats","Some mammals are animals","No mammals are animals","All mammals are cats"),1)
    def test_invalid_import(self):
        self.check("Determine whether the following categorical argument is valid: All cats are mammals; therefore, some cats are mammals.",
                   ("Valid","Invalid"),1)
    def test_refuse_unbound_or_duplicate(self):
        q="Assume all cats are mammals; all mammals are animals. Which of the following conclusions necessarily follows?"
        self.assertIsNone(infer(q,("All cats are animals","All cats are mammals")))
        self.assertIsNone(infer(q,("All cats are animals","Some cats are reptiles")))
        self.assertIsNone(infer(q,("All cats are animals","Maybe all animals are cats")))
