import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_computing import infer

class ComputingProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"computing_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_hamming(self):
        q="Calculate the Hamming pairwise distances and determine the minimum Hamming distance among the following codewords: 000,111,100"
        self.check(q,("1","2","3"),0,"hamming")
        self.check(q.replace("100","101"),("1","2","3"),0,"hamming")
        self.assertIsNone(infer(q.replace("100","10"),("1","2","3")))
    def test_parity(self):
        q="Calculate the number of parity bits required in order to code an information consisting of one binary bit on each input line, into the Hamming code, if each input information has: a) 3 bits, and, b) 11 bits."
        c=("a) 3 parity bits, b) 4 parity bits","a) 2 parity bits, b) 4 parity bits","a) 3 parity bits, b) 5 parity bits")
        self.check(q,c,0,"parity")
        self.check(q.replace("11 bits","12 bits"),c,2,"parity")
    def test_complement(self):
        q="Obtain the 1's and 2's complements of the following binary numbers: a)101 b)000"
        c=("a) 1's complement: 010, 2's complement: 011; b) 1's complement: 111, 2's complement: 000","a) 1's complement: 010, 2's complement: 011; b) 1's complement: 111, 2's complement: 100")
        self.check(q,c,0,"complement")
        self.assertIsNone(infer(q,(c[1],)))
    def test_overflow(self):
        q="Which of the following pairs of 4-bit, two's-complement numbers will result in overflow when the members of the pairs are added?"
        c=("0111, 0001","1111, 0001","1000, 0111")
        self.check(q,c,0,"overflow")
        self.assertIsNone(infer(q,("0111, 0001","1000, 1111")))
    def test_search(self):
        q="A sorted list of numbers contains 32 elements. Which of the following is closest to the maximum number of list elements that will be examined when performing a binary search for a value in the list?"
        self.check(q,("5","6","4"),1,"search_closest")
        self.check(q.replace("32","31"),("5","6","4"),0,"search_closest")
    def test_growth(self):
        self.check("Which is the largest asymptotically?",("O(n!)","O(2^n)","O(n^10)"),0,"growth_order")
        self.assertIsNone(infer("Which is the smallest asymptotically?",("O(sqrt(n))","O(n^1/2)","O(n)")))
    def test_csma(self):
        q="In a CSMA/CD network with a data rate of 100 Mbps, the minimum frame size is found to be 400 bits for the correct operation of the collision detection process. What should be the minimum frame size (in bits) if we increase the data rate to 1 Gbps?"
        self.check(q,("40000","400","4000"),2,"collision_window")
        self.check(q.replace("1 Gbps","10 Gbps"),("40000","400","4000"),0,"collision_window")
    def test_occupancy(self):
        q="A particular disk unit uses a bit string to record the occupancy or vacancy of its tracks, with O denoting vacant and 1 denoting occupied. A 8-bit segment of this string has the hexadecimal value 0F. The percentage of occupied tracks for the corresponding part of the disk, to the nearest percent, is"
        self.check(q,("0%","50%","100%"),1,"occupancy")
        self.check(q.replace("0F","FF"),("0%","50%","100%"),2,"occupancy")

if __name__=="__main__":
    unittest.main()
