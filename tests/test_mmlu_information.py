import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_information import infer

class Information(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"information_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_rgb(self):
        q="The color of a pixel can be represented using the RGB (Red, Green, Blue) color model, which stores values for red, green, and blue, each ranging from 0 to 15. How many bits (binary digits) would be needed to represent a color in the RGB model?"
        c=("12","24","9")
        self.check(q,c,0,"rgb_bits")
        self.check(q.replace("15","7"),c,2,"rgb_bits")
        self.assertIsNone(infer(q.replace("15","9"),c))
    def test_growth(self):
        q="An online store uses 4-bit binary sequences to identify each unique item for sale. The store plans to increase the number of items it sells and is considering using 6-bit binary sequences. Which of the following best describes the result of using 6-bit sequences instead of 4-bit sequences?"
        c=tuple(f"{n} times as many items can be uniquely identified." for n in (2,4,8))
        self.check(q,c,1,"identifier_growth")
        self.check(q.replace("6-bit","7-bit"),c,2,"identifier_growth")
    def test_cache(self):
        q="A 4-way, set-associative cache is"
        c=tuple(f"one in which each main memory word can be stored at any of {n} cache locations" for n in (3,4,5))
        self.check(q,c,1,"cache_ways")
        self.check(q.replace("4-way","5-way"),c,2,"cache_ways")
    def test_achromatic(self):
        q="Given 2 Colors whose RGB representations are given as follows: Color 1: (0.1, 0.1, 0.1), Color 2: (0.2, 0.3, 0.4), Which Color does not carry chrominance (Color) Information? Answer with 1 or 2."
        c=("1","2","Neither")
        self.check(q,c,0,"achromatic")
        self.check(q.replace("(0.1, 0.1, 0.1)","(0.2, 0.3, 0.4)").replace("Color 2: (0.2, 0.3, 0.4)","Color 2: (0.2, 0.2, 0.2)"),c,1,"achromatic")
    def test_z_channel(self):
        q="Consider the discrete memoryless channel Y=XZ where X and Z are independent binary random variables that take on values 0 and 1. Let P(Z=1)=0.8. Find the capacity of this channel in bits."
        c=("0.618","0.322","0.5")
        self.check(q,c,0,"z_channel")
        self.check(q.replace("0.8","0.5"),c,1,"z_channel")
        self.assertIsNone(infer(q.replace("0.8","1.5"),c))
    def test_dyadic(self):
        q="For the zero-memory information source described by the table, find the average length (L_avg) of binary code needed to encode the symbols. Source symbol Symbol probability P_i s_1 (1 / 2) s_2 (1 / 4) s_3 (1 / 4)"
        c=("1.5 bits/symbol","3 bits/symbol","4 bits/symbol")
        self.check(q,c,0,"dyadic_entropy")
        self.assertIsNone(infer(q.replace("1 / 2","1 / 3"),c))
