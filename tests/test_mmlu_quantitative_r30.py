# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"benchmarks"/"mmlu-pro"))
from mmlu_probability_networks import infer as net
from mmlu_finite_mixed_games import infer as game
class QuantitativeR30(unittest.TestCase):
    def check(self,f,q,ans,*wrong):
        c=(ans,)+wrong;p=f(q,c)
        self.assertIsNotNone(p,q);self.assertEqual(p[0],0,(q,p))
        self.assertEqual(f(q,c[::-1])[0],len(c)-1)
        self.assertIsNone(f(q,(ans,ans,*wrong)))
    def test_network(self):
        s="Binary Bayesian network with lexicographic parent assignment order 0 before 1: a parents=[] probabilities=[1/2]; b parents=[a] probabilities=[1/5,4/5]. Find probability of "
        self.check(net,s+"a=1 and b=1","2/5","1/5","1/2")
        self.check(net,s+"a=true given b=true","4/5","2/5","1/2")
        self.check(net,s+"b=0","1/2","1/5","4/5")
        s="Binary Bayesian network with lexicographic parent assignment order 0 before 1: a parents=[] probabilities=[1/2]; b parents=[] probabilities=[1/3]; c parents=[a,b] probabilities=[0,1,1,1]. Find probability of "
        self.check(net,s+"c=1","2/3","1/3","1/2")
        self.check(net,s+"a=1 given c=1","3/4","1/2","1")
        bad=s.replace("a parents=[] probabilities=[1/2]","a parents=[c] probabilities=[0,1]")
        self.assertIsNone(net(bad+"c=1",("0","1")))
    def test_games(self):
        s="Mixed strategy game: payoff matrix (row,column)=[[(3,1),(0,2)],[(1,4),(2,0)]]. Find "
        self.check(game,s+"interior mixed nash probability of row action 1","4/5","1/2","1/5")
        self.check(game,s+"interior mixed nash probability of column action 1","1/2","1/4","3/4")
        self.check(game,s+"row player's expected payoff at interior mixed nash equilibrium","3/2","2","1")
        s="Two-player zero-sum game: row payoff matrix=[[3,-1],[0,2]]. Find "
        self.check(game,s+"minimax value","1","2","0")
        self.check(game,s+"optimal probability of row action 1","1/3","2/3","1/2")
        self.check(game,s+"optimal probability of column action 1","1/2","1/3","2/3")
