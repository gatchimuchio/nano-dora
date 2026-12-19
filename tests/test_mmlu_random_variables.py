import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_random_variables import infer

class RandomVariables(unittest.TestCase):
    def check(self,q,c,i,tag):
        p=infer(q,c)
        self.assertIsNotNone(p)
        self.assertEqual(p[:2],(i,"random_"+tag))
        self.assertEqual(infer(q,c[::-1]),(len(c)-1-i,*p[1:]))
    def test_groups(self):
        q="Suppose 2 different integers are randomly chosen from between 10 and 21, inclusive. What is the probability that they each have a different tens digit?"
        c=("10/33","1/3","5/11")
        self.check(q,c,0,"distinct_tens")
        self.check(q.replace("21","24"),("1/3","10/21","1/2"),1,"distinct_tens")
    def test_moments(self):
        q="Given the probability distribution of the random variable X in the table below, compute E(X) and Var(X). x_i Pr(X = x_i) 0 (1/2) 2 (1/2)"
        c=("E(X)=1, Var(X)=1","E(X)=2, Var(X)=4","E(X)=1, Var(X)=2")
        self.check(q,c,0,"finite_moments")
        self.check(q.replace("2 (1/2)","4 (1/2)"),c,1,"finite_moments")
        self.assertIsNone(infer(q.replace("0 (1/2)","0 (1/3)"),c))
    def test_entropy(self):
        q="If four messages having probabilities (1/4), (1/4), (1/4) and (1/4) can be accommodated in a single communication system, determine the entropy"
        c=("2.00 bits/message","1.50 bits/message","1.00 bits/message")
        self.check(q,c,0,"message_entropy")
        self.assertIsNone(infer(q.replace("four","five"),c))
    def test_urn(self):
        q="A box contains 4 red, 4 white, and 8 black balls. What is the probability of your drawing at random one red ball? One black ball?"
        c=("P(R)=1/4, P(B)=1/2","P(R)=1/2, P(B)=1/4")
        self.check(q,c,0,"color_marginals")
        self.check(q.replace("4 red","8 red").replace("8 black","4 black"),c,1,"color_marginals")
    def test_coin(self):
        q="Let X be the random variable denoting the result of the single toss of a fair coin. If the toss is heads, X=3. If the toss results in tails, X=2. What is the probability distribution of X?"
        c=("f(2)=(1/2) and f(3)=(1/2)","f(2)=(1/4) and f(3)=(3/4)")
        self.check(q,c,0,"fair_coin")
        self.assertIsNone(infer(q.replace("fair","biased"),c))
    def test_limsup(self):
        q=r"Suppose ${X_n:n\geq 1}$ be independent and exponentially distributed with parameter 2. what is the probability $P(\limsup _{n \rightarrow infty} X_n/\log(n)=1/2)$? Return a numeric value."
        c=("0","1","1/2")
        self.check(q,c,1,"exponential_limsup")
        self.check(q.replace("parameter 2","parameter 3"),c,0,"exponential_limsup")
