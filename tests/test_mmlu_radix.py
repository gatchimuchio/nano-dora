import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_radix import infer

class RadixProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"radix_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_base(self):
        q="A binary number system has how many digits."
        c=("2","8","10","16")
        self.check(q,c,0,"digit_count")
        self.check(q.replace("binary","octal"),c,1,"digit_count")
    def test_conversion(self):
        q="Which of the following is the hexadecimal representation of the decimal number 43_{10}?"
        c=("2B_{16}","2C_{16}","2D_{16}")
        self.check(q,c,0,"conversion")
        self.check(q.replace("43","45"),c,2,"conversion")
        self.assertIsNone(infer(q,c+("02B_{16}",)))
    def test_range(self):
        q="In which of the following representations of numbers by 4-bit words is the addition of the integers -7 and -1 within range? I. One's complement II. Two's complement III. Sign and magnitude"
        c=("II only","I, II, and III","I and III only")
        self.check(q,c,0,"signed_range")
        self.check(q.replace("-7","-5"),c,1,"signed_range")
    def test_round(self):
        q="Round .2586 to (a) 2 decimal places (b) 3 decimal places (c) 1 decimal place."
        c=("(a) .26 (b) .259 (c) .3","(a) .36 (b) .359 (c) .4","(a) .26 (b) .258 (c) .3")
        self.check(q,c,0,"decimal_rounding")
        self.check(q.replace(".2586",".3586"),c,1,"decimal_rounding")
    def test_complement(self):
        q="Obtain the 1's and 2's complements of the following binary numbers: a)101 b)000"
        c=("a) 1's complement: 010, 2's complement: 011; b) 1's complement: 111, 2's complement: 000","a) 1's complement: 011, 2's complement: 100; b) 1's complement: 111, 2's complement: 000")
        self.check(q,c,0,"complements")
        self.check(q.replace("101","100"),c,1,"complements")
    def test_walk(self):
        q="Find the entropy rate of the Markov chain associated with a random walk of a king on the 2 by 2 chessboard. Use base 2 logarithm and return the entropy rate in bits."
        c=("1.58","1.00","2.00")
        self.check(q,c,0,"king_entropy")
        self.check(q.replace("2 by 2","3 by 1"),("0.50","1.00","2.00"),0,"king_entropy")
