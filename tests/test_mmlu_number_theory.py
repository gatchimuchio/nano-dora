import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_number_theory import infer

class NumberTheoryProofs(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"number_theory_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_prime_digit_sum(self):
        q="Let $n$ be the product of the two smallest 2-digit prime numbers. Find the sum of the digits of $n$."
        self.check(q,("8","9","6"),0,"prime_digit_sum")  # 11*13=143
        self.check(q.replace("2-digit","1-digit"),("8","9","6"),2,"prime_digit_sum")
    def test_valuation(self):
        q=r"A number $x$ factors as $5\cdot7^3$, and $5$ and $7$ are primes. What is the exponent of $7$ in the prime factorization of $x^{4}$?"
        c=("3","12","4")
        self.check(q,c,1,"power_valuation")
        self.check(q.replace("exponent of $7$","exponent of $5$"),c,2,"power_valuation")
    def test_ratio(self):
        q="When the least common multiple of two positive integers is divided by their greatest common divisor, the result is 15. If one integer is 12, what is the smallest possible value of the other integer?"
        self.check(q,("20","60","12"),0,"lcm_gcd_ratio")
    def test_powerful(self):
        q="A positive integer n is called “powerful” if, for every prime factor p of n, p^2 is also a factor of n. An example of a powerful number is"
        self.check(q,("12","72","18"),1,"powerful")
        self.assertIsNone(infer(q,("72","36","18")))
    def test_group(self):
        q="In the group G = {3,6,9,12} under multiplication modulo 15, the identity element is"
        self.check(q,("3","6","9","12"),1,"modular_identity")
        self.assertIsNone(infer(q.replace("3,6,9,12","3,6,9"),("3","6","9")))
    def test_complement(self):
        q=r"Given that $P(A \cup B)=0.75$ and $P\left(A \cup B^{\prime}\right)=0.6$, find $P(A)$."
        self.check(q,("0.35","0.65","0.45"),0,"union_complement")
        self.assertIsNone(infer(q.replace("0.75","0.25"),("0.35","0.65","0.45")))
    def test_bits(self):
        q="Let S be the set of integers between 1 and 2^4 that contain two 1’s when written in base 2. What is the probability that a random integer from S is divisible by 3?"
        self.check(q,("0.6667","0.3333","0.5"),0,"two_bits")

if __name__=="__main__":
    unittest.main()
